#!/usr/bin/env bash
# Run one notify_concurrent measurement with CPU hogs: none, one on the
# worker CPU, or one on every online CPU.
# Standard output is reserved for metric,value lines.
#
# Binaries are built once in ${TMPDIR:-/tmp}/seccomp-perf-bench/ and rebuilt
# when the source changes.
#
# Example:
# scripts/run_bench.sh bench/conds/notify.conds cpu-contend-h1 -- \
#   bench/cpu_contend.sh --hogs 1 --worker-cpu 1 -w 1
set -euo pipefail

REPO=$(cd "$(dirname "$0")/.." && pwd)
HOGS=
WORKER_CPU=
BENCH_ARGS=()
PIDS=()
BIN=${TMPDIR:-/tmp}/seccomp-perf-bench

cleanup()
{
	if ((${#PIDS[@]})); then
		kill "${PIDS[@]}" 2>/dev/null || true
		wait "${PIDS[@]}" 2>/dev/null || true
	fi
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

usage()
{
	echo "usage: $0 --hogs 0|1|all --worker-cpu N [notify_concurrent options]" >&2
	exit 2
}

while (($#)); do
	case "$1" in
	--hogs)
		(($# >= 2)) || usage
		HOGS=$2
		shift 2
		;;
	--worker-cpu)
		(($# >= 2)) || usage
		WORKER_CPU=$2
		BENCH_ARGS+=("$1" "$2")
		shift 2
		;;
	*)
		BENCH_ARGS+=("$1")
		shift
		;;
	esac
done

[[ $HOGS == 0 || $HOGS == 1 || $HOGS == all ]] || usage
[[ $WORKER_CPU =~ ^[0-9]+$ ]] || usage

mkdir -p "$BIN"
for b in cpu_hog notify_concurrent; do
	if [[ ! -x $BIN/$b || $REPO/bench/$b.c -nt $BIN/$b ]]; then
		gcc -O2 -Wall -Wextra -Werror \
			-o "$BIN/$b" "$REPO/bench/$b.c"
	fi
done

start_hog()
{
	local cpu=$1

	taskset -c "$cpu" "$BIN/cpu_hog" &
	PIDS+=("$!")
}

case "$HOGS" in
0)
	;;
1)
	command -v taskset >/dev/null ||
		{ echo "taskset is required" >&2; exit 1; }
	start_hog "$WORKER_CPU"
	;;
all)
	command -v taskset >/dev/null ||
		{ echo "taskset is required" >&2; exit 1; }
	for cpu in $(seq 0 $(($(nproc) - 1))); do
		start_hog "$cpu"
	done
	;;
esac

if ((${#PIDS[@]})); then
	sleep 1
	for pid in "${PIDS[@]}"; do
		kill -0 "$pid" 2>/dev/null ||
			{ echo "CPU hog failed to start" >&2; exit 1; }
	done
fi

"$BIN/notify_concurrent" "${BENCH_ARGS[@]}"
