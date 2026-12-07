#!/usr/bin/env bash
# 실제 샌드박스 syd 안에서 실제 작업 하나를 돌려 걸린 시간을 "지표,값" 줄로 낸다 (scripts/run_bench.sh용).
# syd는 기본으로 직통 플래그(trace/sync_seccomp)를 켠다. 여기서는 기본을 끄고
# --sync-mode가 붙을 때만 켜서, bench/conds/notify.conds의 B0/B1/C를 그대로 쓴다.
#
# 사용법: bench/syd_bench.sh [--work tar|find|phash|true] [--par N] [--hogs N]
#                            [--pin-supervisor CPU] [--sync-mode]
#   --work tar   커널 소스 kernel/, fs/를 tar로 묶어 파이프로 넘긴다 (파일 내용 읽기 위주, 기본)
#          find  커널 소스 kernel/, fs/, net/에서 1KiB 넘는 파일 수를 센다 (stat 위주)
#          phash 커널 소스의 .c/.h 파일을 sha256sum 프로세스 N개가 동시에 해시한다
#                (작업자 여럿이 동시에 알림을 보내고 호출 사이에 계산이 있는 작업)
#          true  아무 일도 안 한다 (syd 시작 비용만)
#   --par N      phash의 동시 작업 수 (기본 4)
#   --hogs N     측정하는 동안 CPU를 계속 쓰는 프로세스 N개를 CPU 고정 없이 띄운다 (기본 0)
#   --pin-supervisor CPU  syd(감독)의 스레드만 CPU 하나에 고정한다. 작업 프로세스는 고정하지 않는다.
#   SYD=경로     syd 실행 파일 (기본: ~/syd-bin/syd-3.48.7-aarch64-unknown-linux-gnueabi/bin/syd)
#   KSRC=경로    커널 소스 (기본: ~/proj/linux-6.18)
#
# 지표: elapsed_ms  syd를 띄운 순간부터 끝날 때까지 벽시계 시간
#
# 작업 결과(바이트 수, 파일 수)가 syd 없이 돌린 결과와 다르면 실패로 끝낸다.
# 샌드박스가 파일을 막아 작업이 일찍 끝난 측정을 걸러 내기 위해서다.
# tar는 출력이 /dev/null이면 파일을 읽지 않으므로 반드시 파이프로 넘긴다.
set -euo pipefail

REPO=$(cd "$(dirname "$0")/.." && pwd)
BIN=${TMPDIR:-/tmp}/seccomp-perf-bench
SYD=${SYD:-$HOME/syd-bin/syd-3.48.7-aarch64-unknown-linux-gnueabi/bin/syd}
KSRC=${KSRC:-$HOME/proj/linux-6.18}
WORK=tar
HOGS=0
PAR=4
PIN=
SYNC=0
PIDS=()

usage()
{
	sed -n '6,18p' "$0" >&2
	exit 2
}

while (($#)); do
	case "$1" in
	--work)
		(($# >= 2)) || usage
		WORK=$2
		shift 2
		;;
	--hogs)
		(($# >= 2)) || usage
		HOGS=$2
		shift 2
		;;
	--par)
		(($# >= 2)) || usage
		PAR=$2
		shift 2
		;;
	--pin-supervisor)
		(($# >= 2)) || usage
		PIN=$2
		shift 2
		;;
	--sync-mode)
		SYNC=1
		shift
		;;
	*)
		usage
		;;
	esac
done

case "$WORK" in
tar)	W="tar -C $KSRC -cf - kernel fs | wc -c" ;;
find)	W="find $KSRC/kernel $KSRC/fs $KSRC/net -type f -size +1k | wc -l" ;;
phash)	W="find $KSRC -name '*.[ch]' -print0 | xargs -0 -P$PAR -n16 sha256sum | wc -l" ;;
true)	W="echo 0" ;;
*)	usage ;;
esac
[[ $HOGS =~ ^[0-9]+$ ]] || usage
[[ $PAR =~ ^[1-9][0-9]*$ ]] || usage
[[ -z $PIN || $PIN =~ ^[0-9]+$ ]] || usage
[ -x "$SYD" ] || { echo "syd 없음: $SYD" >&2; exit 1; }
[ -d "$KSRC/kernel" ] || { echo "커널 소스 없음: $KSRC" >&2; exit 1; }

cleanup()
{
	if ((${#PIDS[@]})); then
		kill "${PIDS[@]}" 2>/dev/null || true
		wait "${PIDS[@]}" 2>/dev/null || true
	fi
	rm -f "$ERR" "$OUT"
}
ERR=$(mktemp)
OUT=$(mktemp)
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# syd 없이 돌린 결과를 기준값으로 삼는다. 페이지 캐시도 같이 데워진다.
want=$(sh -c "$W")

if ((HOGS > 0)); then
	mkdir -p "$BIN"
	if [[ ! -x $BIN/cpu_hog || $REPO/bench/cpu_hog.c -nt $BIN/cpu_hog ]]; then
		gcc -O2 -Wall -Wextra -Werror -o "$BIN/cpu_hog" "$REPO/bench/cpu_hog.c"
	fi
	for _ in $(seq "$HOGS"); do
		"$BIN/cpu_hog" &
		PIDS+=("$!")
	done
	sleep 0.5
fi

# allow_unsafe_noxom: syd 3.48.0부터 자기 코드 영역을 실행 전용으로 바꾸는데,
# aarch64 static 빌드는 그 영역 안의 상수를 읽다가 SIGSEGV로 죽는다. 측정과는 무관한 보호 기능이다.
# paludis 프로파일은 패키지 빌드용이라 홈 아래를 막으므로 커널 소스 읽기만 허용한다.
start=$(date +%s%N)
if [ -z "$PIN" ]; then
	got=$("$SYD" -m trace/allow_unsafe_noxom:1 -p paludis \
		-m "allow/lpath,rpath+$KSRC/***" -m "trace/sync_seccomp:$SYNC" \
		-- sh -c "$W" 2>"$ERR")
else
	# 감독만 고정하려면 syd가 작업 프로세스를 띄운 뒤에 고정해야 한다.
	# 먼저 고정하면 작업 프로세스도 CPU 고정을 물려받는다.
	"$SYD" -m trace/allow_unsafe_noxom:1 -p paludis \
		-m "allow/lpath,rpath+$KSRC/***" -m "trace/sync_seccomp:$SYNC" \
		-- sh -c "$W" >"$OUT" 2>"$ERR" &
	sp=$!
	for _ in $(seq 400); do
		pgrep -P "$sp" >/dev/null && break
		sleep 0.005
	done
	taskset -a -p -c "$PIN" "$sp" >/dev/null
	mask=$(taskset -p "$sp" | awk '{print $NF}')
	if [ "$mask" != "$(printf '%x' $((1 << PIN)))" ]; then
		echo "syd를 CPU $PIN에 고정하지 못함 (mask=$mask)" >&2
		exit 1
	fi
	wait "$sp"
	got=$(cat "$OUT")
fi
end=$(date +%s%N)

if [ "$got" != "$want" ]; then
	echo "작업 결과가 다름 (syd: '$got', 기준: '$want'). syd 출력 끝부분:" >&2
	tail -5 "$ERR" >&2
	exit 1
fi
awk -v ns=$((end - start)) 'BEGIN { printf "elapsed_ms,%.3f\n", ns / 1e6 }'
