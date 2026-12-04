# r08t-kappa-w1-h1-s100

- 날짜: 2026-12-04 07:19:46, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #17 SMP Fri Dec  4 05:20:08 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: dd75e87
- 측정 명령: `bench/notify_timing.sh -- bench/cpu_contend.sh --hogs 1 --listener-cpu 1 --svc-us 100 -w 1 -l 20000`
- 반복: 5회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 189초
- 요약: summary.txt (n, 평균, 중앙값, 최소, 최대)

## 조건 (notify-kappa.conds)

```
# 판단 기준 κ 비교 (방향 ② 상태 기계). 형식은 notify.conds와 같다.
# kernel.seccomp.auto_sync_kappa: 직통 평균 + κ×편차 < 일반 평균이면 직통이 빠르다고 본다 (기본 1)
B0   kernel.seccomp.auto_sync=0,kernel.seccomp.auto_sync_kappa=1
B1   kernel.seccomp.auto_sync=0,kernel.seccomp.auto_sync_kappa=1 --sync-mode
C2k1 kernel.seccomp.auto_sync=2,kernel.seccomp.auto_sync_kappa=1
C2k0 kernel.seccomp.auto_sync=2,kernel.seccomp.auto_sync_kappa=0
Ck0  kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_kappa=0
```

## 회차별 순서

```
1: Ck0 B1 C2k0 B0 C2k1 
2: Ck0 B1 B0 C2k1 C2k0 
3: C2k0 Ck0 C2k1 B1 B0 
4: B0 C2k1 C2k0 Ck0 B1 
5: C2k0 B0 C2k1 Ck0 B1 
```

## 메모

(측정 목적, 눈에 띈 점, 다른 작업을 끄지 못한 것 등을 적는다)
