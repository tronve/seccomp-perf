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

- 목적: v2 10장 1번. 직통 응답 꼬리가 다른 CPU에서 끌려온 작업자에서 오는지(r08p, #99 지표), 방향 ② 상태 기계를 ON에 묶으면 B1이 되는지(r08x, notify-explore.conds, explore 최대). 작업자 1명 바쁜 감독 CPU 감독 일 100us, 커널 #17, 추적 켬, 예비 5회. 2개 폴더(r08p, r08x)를 함께 본다.
- r08p(중앙값): C2 직통 응답 stay(작업자가 이미 감독 CPU) n 6791 평균 54.4us p99 2455us, pull(다른 CPU에서 끌려옴) n 159 평균 163us p99 5036us. B1 평균 1.32us p99 0.88us. 꼬리 대부분이 stay에 있어 옮기는 그 한 번의 비용만은 아님.
- r08x: C2x(explore 2147483647) ON 99.9%, 직통 stay 평균 1.23us p99 1.13us, 202.9 -> 203.0us/op로 B1(202.9)과 같음. 같은 조건의 C2(explore 64)는 ON 34% / BACKOFF 55%, 233.1us.
- 결론: 응답 쪽 직통만으로 B1의 이득이 다 나온다. C2가 느린 것은 작업자를 감독 CPU 밖으로 보냈다가(탐색용 일반 깨우기 64번에 1번, BACKOFF) 다시 끌어오는 일이 그 뒤 직통 응답들에 ms 단위 대기를 만들고, 그 표본이 다시 BACKOFF를 부르는 악순환. r08s의 직통 평균 > 일반 평균은 이 악순환의 결과.
- 고칠 방향: 표본 정의((다) 응답 -> 다음 받음)가 아니라 상태 기계. 후보는 ON에서 한 번의 재비교로 물러나지 않기(히스테리시스), 끌어온 직후 직통 표본 몇 개를 평균에서 빼기, 탐색 깨우기 줄이기. 상태 기계는 두 방향이 같이 쓰므로 방향 ①의 진짜 손해(⑦ 작업자 고정 바쁜 CPU 감독 일 30·100us)를 계속 피하는지 함께 확인해야 함.
- 주의: C2x는 정책이 아니라 진단용(ON에서 재비교를 끈 것). 탐색 깨우기와 BACKOFF 중 어느 쪽이 꼬리를 더 만드는지는 나누지 않음.
- 한계: 추적 켬, 예비 5회, 감독 일은 벽시계 기준 바쁜 대기(--svc-us).
