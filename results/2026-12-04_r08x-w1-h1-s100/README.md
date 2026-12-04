# r08x-w1-h1-s100

- 날짜: 2026-12-04 10:18:09, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #17 SMP Fri Dec  4 05:20:08 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 48776fe
- 측정 명령: `bench/notify_timing.sh -- bench/cpu_contend.sh --hogs 1 --listener-cpu 1 --svc-us 100 -w 1 -l 20000`
- 반복: 5회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 154초
- 요약: summary.txt (n, 평균, 중앙값, 최소, 최대)

## 조건 (notify-explore.conds)

```
# 방향 ② 상태 기계를 ON에 묶어 두는 비교. 형식은 notify.conds와 같다.
# kernel.seccomp.auto_sync_explore를 최대로 두면 ON에서 일반 표본이 안 들어와 재비교 없이 ON에 머문다
B0  kernel.seccomp.auto_sync=0,kernel.seccomp.auto_sync_explore=64
B1  kernel.seccomp.auto_sync=0,kernel.seccomp.auto_sync_explore=64 --sync-mode
C2  kernel.seccomp.auto_sync=2,kernel.seccomp.auto_sync_explore=64
C2x kernel.seccomp.auto_sync=2,kernel.seccomp.auto_sync_explore=2147483647
```

## 회차별 순서

```
1: C2x B1 C2 B0 
2: B1 C2x B0 C2 
3: C2 B0 C2x B1 
4: B0 B1 C2x C2 
5: C2x B0 B1 C2 
```

## 메모

(측정 목적, 눈에 띈 점, 다른 작업을 끄지 못한 것 등을 적는다)
