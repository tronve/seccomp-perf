#!/usr/bin/env bash
# 알림 왕복의 시점별 지연을 커널 추적 지점으로 모아 "지표,값" 줄로 낸다 (scripts/run_bench.sh용).
# 측정 1회를 돌리는 동안 kernel.seccomp.notif_timing을 켜고
# seccomp:seccomp_notify_roundtrip, seccomp:seccomp_notify_recv 이벤트를 읽는다.
#
# 사용법:
#   bench/notify_timing.sh [perf 인자...]       perf bench sched seccomp-notify를 감싼다
#       예: bench/notify_timing.sh --sync-mode
#   bench/notify_timing.sh -- <명령> [인자...]  아무 측정 명령이나 감싼다
#       예: bench/notify_timing.sh -- bench/cpu_contend.sh --hogs 1 --listener-cpu 1 \
#               --svc-us 100 -w 1 -l 20000
#           bench/notify_timing.sh -- /tmp/seccomp-perf-bench/notify_concurrent -w 2 -l 50000
#       감싼 명령은 sudo 전의 사용자로 돌고, 그 명령의 "지표,값" 줄을 먼저 그대로 낸다.
#       왕복 횟수는 명령의 인자(-l 등)로 정하며, 추적 버퍼에 다 들어가는 크기여야 한다.
#       run_bench.sh가 붙이는 조건 인자(--sync-mode 등)는 감싼 명령의 끝에 붙는다.
#   PERF=경로      perf 실행 파일 (기본: perf, perf 모드만)
#   LOOPS=횟수     왕복 횟수 (기본: 100000, perf 모드만). 추적 버퍼에 다 들어가는 크기여야 한다
#   BUF_KB=크기    CPU당 추적 버퍼 크기 (기본: 32768)
#
# 지표 (시간은 ns, p50은 중앙값):
#   post_ns   게시 → 감독이 받으러 깨어남      (방향 ① 지연, L1)
#   svc_ns    감독이 받음 → 응답               (감독 처리 시간, S)
#   reply_ns  응답 → 대상이 깨어남             (방향 ② 지연, L2)
#   rt_ns     게시 → 대상이 깨어남             (왕복 전체)
#   gap_ns    응답 → 감독이 다음 받기로 돌아옴 (복귀 시간, G)
#   same_cpu_post_pct / same_cpu_reply_pct  깨운 쪽과 깨어난 쪽의 CPU가 같았던 비율
#   sync_post_pct / sync_reply_pct  자동 직통 모드 정책이 같은 CPU 깨우기를 고른 비율
#                                   (감독이 직접 플래그를 켠 B1에서는 0)
#   elig_post_pct / elig_reply_pct  정책이 결정할 때 그 깨우기가 적격이었던 비율
#   state_post_<상태>_pct / state_reply_<상태>_pct
#       정책이 결정한 상태별 비율. 상태는 off, probe, on, backoff와
#       none(정책이 결정하지 않음: 그 방향이 꺼졌거나 감독이 플래그를 켬). 다섯 개의 합은 100
#   fail_post_<e1~e4>_pct / fail_reply_<e2~e5>_pct
#       정책이 결정할 때 그 조건이 깨져 있던 비율 (한 번에 여러 조건이 깨질 수 있어 합은 100이 아님).
#       방향 ① 적격 = E1 ∧ E2 ∧ (E3 ∨ E4), 방향 ② 적격 = E2 ∨ E4 (auto-sync 0008).
#       E2는 RECV를 기다리는 알림 수(requests): 방향 ①은 이번 알림 하나뿐, 방향 ②는 0개.
#       방향 ②의 E3·E5는 판정에 안 쓰고 추적에만 남는다
#   직통을 고르지 않은 이유: 적격이 아니면 조건 탈락, 적격인데 off·backoff면 상태 기계,
#   적격이고 probe·on인데 sync가 아니면 탐색용 일반 깨우기(auto_sync_explore번에 한 번)
#   post_sync_ns_* / post_norm_ns_* / reply_sync_ns_* / reply_norm_ns_*
#       방향별 지연을 정책이 같은 CPU 깨우기를 고른 왕복(sync)과 아닌 왕복(norm)으로 나눈 분포.
#       _n 표본 수, _mean 평균, _p99 (가장 가까운 순위), _max 최대. 표본이 없으면 _n만 0으로 낸다.
#       정책의 직통·일반 평균(μ[1]·μ[0])이 튀는 표본에 끌려가는지 볼 때 쓴다.
#       B1은 정책이 고른 직통이 아니라서(sync 비트 0) 모두 norm으로 들어간다
#   reply_sync_stay_ns_* / reply_sync_pull_ns_*
#       reply_sync_ns를 작업자가 이미 감독 CPU에 있던 왕복(stay: cpu_post == cpu_send)과
#       다른 CPU에서 감독 CPU로 끌려온 왕복(pull)으로 다시 나눈 분포. 지표 모양은 위와 같다.
#       직통 응답의 꼬리가 작업자를 옮기는 비용에서 오는지 볼 때 쓴다
#
# 추적 자체의 비용이 섞이므로 usecs_per_op는 계측을 끈 측정(bench/notify_perf.sh)보다 크다.
set -euo pipefail

T=/sys/kernel/tracing
INST=$T/instances/seccomp_timing
CTL=/proc/sys/kernel/seccomp/notif_timing
PERF=${PERF:-perf}
LOOPS=${LOOPS:-100000}
BUF_KB=${BUF_KB:-32768}
WRAP=0
if [ "${1:-}" = "--" ]; then
	WRAP=1
	[ $# -ge 2 ] || { echo "사용법: $0 -- <명령> [인자...]" >&2; exit 2; }
fi

# 추적 버퍼와 sysctl을 만지므로 root가 필요하다. run_bench.sh는 일반 사용자로 부르므로 스스로 올린다.
[ "$(id -u)" -eq 0 ] || exec sudo PERF="$PERF" LOOPS="$LOOPS" BUF_KB="$BUF_KB" "$0" "$@"
[ -e "$CTL" ] || { echo "$CTL 없음: 계측 패치가 들어간 커널이 아니다" >&2; exit 1; }
[ -d "$T/events/seccomp" ] || { echo "seccomp 추적 지점 없음" >&2; exit 1; }

old=$(cat "$CTL")
tmp=$(mktemp -d)
cleanup() {
	echo "$old" > "$CTL"
	if [ -d "$INST" ]; then
		echo 0 > "$INST/events/seccomp/enable" 2>/dev/null || true
		rmdir "$INST" 2>/dev/null || true
	fi
	rm -rf "$tmp"
}
trap cleanup EXIT

[ -d "$INST" ] && rmdir "$INST"
mkdir "$INST"
echo "$BUF_KB" > "$INST/buffer_size_kb"
echo 1 > "$INST/events/seccomp/enable"
echo 1 > "$CTL"

if [ "$WRAP" -eq 1 ]; then
	shift
	# 측정 명령은 root가 아니어도 되고, root로 돌리면 빌드 산출물이 root 소유가 된다.
	if [ -n "${SUDO_USER:-}" ] && [ "$SUDO_USER" != root ]; then
		sudo -u "$SUDO_USER" -- "$@" > "$tmp/cmd.out"
	else
		"$@" > "$tmp/cmd.out"
	fi
else
	"$PERF" bench sched seccomp-notify -l "$LOOPS" "$@" > "$tmp/perf.out"
fi

echo 0 > "$INST/events/seccomp/enable"
echo "$old" > "$CTL"
cat "$INST/trace" > "$tmp/trace"
lost=$(cat "$INST"/per_cpu/cpu*/stats | awk '/^overrun:|^dropped events:/ { s += $NF } END { print s + 0 }')

if [ "$WRAP" -eq 1 ]; then
	cat "$tmp/cmd.out"
else
	awk '/usecs\/op/ { print "usecs_per_op," $1 }' "$tmp/perf.out"
fi

# 이벤트 줄에서 이름=값 쌍을 뽑아 지표별 파일로 나눈다.
awk -v d="$tmp" '
	function val(key,    i, kv) {
		for (i = 1; i <= NF; i++) {
			split($i, kv, "=")
			if (kv[1] == key)
				return kv[2]
		}
		return ""
	}
	/seccomp_notify_roundtrip:/ {
		p = val("post_ns"); s = val("svc_ns"); r = val("reply_ns")
		print p > (d "/post_ns")
		print s > (d "/svc_ns")
		print r > (d "/reply_ns")
		print p + s + r > (d "/rt_ns")
		print p > (d (val("sync_post") == 1 ? "/post_sync_ns" : "/post_norm_ns"))
		print r > (d (val("sync_reply") == 1 ? "/reply_sync_ns" : "/reply_norm_ns"))
		if (val("sync_reply") == 1)
			print r > (d (val("cpu_post") == val("cpu_send") ? "/reply_sync_stay_ns" : "/reply_sync_pull_ns"))
		n++
		if (val("cpu_post") == val("cpu_recv")) sp++
		if (val("cpu_send") == val("cpu_wake")) sr++
		if (val("sync_post") == 1) yp++
		if (val("sync_reply") == 1) yr++
		if (val("elig_post") == 1) ep++
		if (val("elig_reply") == 1) er++
		stp[val("state_post")]++
		str[val("state_reply")]++
		fp = val("fail_post"); fr = val("fail_reply")
		for (i = 1; i <= 5; i++) {
			if (index(fp, "E" i)) ffp[i]++
			if (index(fr, "E" i)) ffr[i]++
		}
	}
	/seccomp_notify_recv:/ {
		g = val("gap_ns")
		if (g > 0)
			print g > (d "/gap_ns")
	}
	END {
		print "samples," n + 0
		if (n) {
			printf "same_cpu_post_pct,%.1f\n", 100 * sp / n
			printf "same_cpu_reply_pct,%.1f\n", 100 * sr / n
			printf "sync_post_pct,%.1f\n", 100 * yp / n
			printf "sync_reply_pct,%.1f\n", 100 * yr / n
			printf "elig_post_pct,%.1f\n", 100 * ep / n
			printf "elig_reply_pct,%.1f\n", 100 * er / n
			split("none off probe on backoff", st, " ")
			for (i = 1; i <= 5; i++)
				printf "state_post_%s_pct,%.1f\n", st[i], 100 * stp[st[i]] / n
			for (i = 1; i <= 5; i++)
				printf "state_reply_%s_pct,%.1f\n", st[i], 100 * str[st[i]] / n
			for (i = 1; i <= 4; i++)
				printf "fail_post_e%d_pct,%.1f\n", i, 100 * ffp[i] / n
			for (i = 2; i <= 5; i++)
				printf "fail_reply_e%d_pct,%.1f\n", i, 100 * ffr[i] / n
		}
	}' "$tmp/trace"
echo "events_lost,$lost"
if [ "$lost" -ne 0 ]; then
	echo "경고: 추적 이벤트 $lost개를 잃어 백분위가 치우칠 수 있다. BUF_KB를 키우거나 LOOPS를 줄일 것" >&2
fi

# 정렬한 값에서 중앙값(p50)과 p90을 낸다.
for m in post_ns svc_ns reply_ns rt_ns gap_ns; do
	[ -s "$tmp/$m" ] || continue
	sort -n "$tmp/$m" | awk -v m="$m" '
		{ v[NR] = $1 }
		END {
			print m "_p50," v[int((NR + 1) / 2)]
			i = int(NR * 0.9); if (i < 1) i = 1
			print m "_p90," v[i]
		}'
done

# 직통·일반으로 나눈 방향별 지연: 표본 수, 평균, p99, 최대.
for m in post_sync_ns post_norm_ns reply_sync_ns reply_norm_ns reply_sync_stay_ns reply_sync_pull_ns; do
	if [ ! -s "$tmp/$m" ]; then
		echo "${m}_n,0"
		continue
	fi
	sort -n "$tmp/$m" | awk -v m="$m" '
		{ v[NR] = $1; s += $1 }
		END {
			print m "_n," NR
			printf "%s_mean,%.1f\n", m, s / NR
			i = int(NR * 0.99); if (i < NR * 0.99) i++; if (i < 1) i = 1
			print m "_p99," v[i]
			print m "_max," v[NR]
		}'
done
