#!/usr/bin/env bash
# Run one notify_concurrent measurement with 0, 1, or 4 CPU hogs.
# Standard output is reserved for metric,value lines.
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
BIN=$(mktemp -d)

cleanup()
{
    if ((${#PIDS[@]})); then
        kill "${PIDS[@]}" 2>/dev/null || true
        wait "${PIDS[@]}" 2>/dev/null || true
    fi
    rm -rf "$BIN"
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

usage()
{
    echo "usage: $0 --hogs 0|1|4 --worker-cpu N [notify_concurrent options]" >&2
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

[[ $HOGS == 0 || $HOGS == 1 || $HOGS == 4 ]] || usage
[[ $WORKER_CPU =~ ^[0-9]+$ ]] || usage

gcc -O2 -Wall -Wextra -Werror \
    -o "$BIN/cpu_hog" \
    "$REPO/bench/cpu_hog.c"

gcc -O2 -Wall -Wextra -Werror \
    -o "$BIN/notify_concurrent" \
    "$REPO/bench/notify_concurrent.c"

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
4)
    command -v taskset >/dev/null ||
        { echo "taskset is required" >&2; exit 1; }
    for cpu in 0 1 2 3; do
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
