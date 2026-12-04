# r08s-w1-h1-s100

- 날짜: 2026-12-04 08:41:41, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #17 SMP Fri Dec  4 05:20:08 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 29d3a6e
- 측정 명령: `bench/notify_timing.sh -- bench/cpu_contend.sh --hogs 1 --listener-cpu 1 --svc-us 100 -w 1 -l 20000`
- 반복: 5회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 195초
- 요약: summary.txt (n, 평균, 중앙값, 최소, 최대)

## 조건 (notify-dirs.conds)

```
# 알림 경로, 방향별 제거 실험. 형식은 notify.conds와 같다.
# kernel.seccomp.auto_sync: 0 끔, 1 방향 ①만, 2 방향 ②만, 3 둘 다
B0 kernel.seccomp.auto_sync=0
B1 kernel.seccomp.auto_sync=0 --sync-mode
C1 kernel.seccomp.auto_sync=1
C2 kernel.seccomp.auto_sync=2
C  kernel.seccomp.auto_sync=3
```

## 회차별 순서

```
1: B1 C1 C B0 C2 
2: C C1 B0 B1 C2 
3: B1 C1 B0 C2 C 
4: B1 C B0 C2 C1 
5: C1 C B0 B1 C2 
```

## 메모

- 목적: v2 10장 1번 판단. #93 지표(직통·일반으로 나눈 지연 평균·p99·최대)로 작업자 1명 바쁜 감독 CPU 감독 일 100us를 재추적. 커널 #17. 추적 켬, 예비 5회.
- 응답 지연(t_wake - t_send) 평균 / p99 / 최대(us, 중앙값): B0 18.0 / 67.9 / 1513, B1 1.47 / 3.7 / 5960, C2 직통 58.3 / 2576 / 6060(표본 44%), C2 일반 17.1 / 56.0 / 473. B1은 정책 직통이 아니라 모두 norm으로 집계됨.
- C2 안에서 직통 평균 > 일반 평균 -> 정책의 지수 평균은 C2가 겪은 직통 비용을 맞게 봄(v2 10장 1번의 두 번째 경우). 다만 같은 직통 응답이 B1에서는 평균 1.47us, p99 3.7us라 직통 응답 자체가 비싼 것은 아님. B1의 이득(약 38us/op)은 응답(약 16us)과 보내기(약 19us) 평균 차이로 대부분 설명돼 응답 지연 바깥의 이득이라고 보기 어려움.
- 유력한 설명(확인 전): C2가 ON과 BACKOFF를 오갈 때마다 다른 CPU에 있던 작업자를 바쁜 감독 CPU로 다시 끌어오고, 옮겨 온 작업자가 바쁜 작업 차례 뒤로 밀려 ms 단위로 기다림(직통 표본 1% 이상이 2.5ms 이상). 그 비용이 다시 BACKOFF를 부름. 직통 응답 표본을 작업자가 이미 감독 CPU에 있던 경우와 끌려온 경우로 나눠 확인 필요.
- 보내기 지연(t_recv - t_post)은 모든 모드에서 평균 100~120us, p99 약 5ms: 감독이 바쁜 작업과 CPU 1을 같이 써서 깨어날 때 자주 기다림. 이 경우 왕복의 대부분.
- 한계: 추적 켬, 예비 5회, 감독 일은 벽시계 기준 바쁜 대기(--svc-us).
