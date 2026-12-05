# r14-w1-h1-wk100

- 날짜: 2026-12-05 09:52:29, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #21 SMP Sat Dec  5 09:39:46 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 5fa637b
- 측정 명령: `bench/cpu_contend.sh --hogs 1 --listener-cpu 1 --work-us 100 -w 1 -l 20000`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 275초
- 요약: summary.txt (n, 평균, 중앙값, 최소, 최대)

## 조건 (notify-abort.conds)

```
# 판정 없이 끝나는 PROBE를 BACKOFF로 보내는 0011 비교. 모두 0010 기본값, probe_aborts만 바꿈 (0 = 0010과 같음)
B0 kernel.seccomp.auto_sync=0
B1 kernel.seccomp.auto_sync=0 --sync-mode
C kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0,kernel.seccomp.auto_sync_explore=256,kernel.seccomp.auto_sync_probe_aborts=0
Ca1 kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0,kernel.seccomp.auto_sync_explore=256,kernel.seccomp.auto_sync_probe_aborts=1
Ca3 kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0,kernel.seccomp.auto_sync_explore=256,kernel.seccomp.auto_sync_probe_aborts=3
C1 kernel.seccomp.auto_sync=1,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0,kernel.seccomp.auto_sync_explore=256,kernel.seccomp.auto_sync_probe_aborts=0
C1a3 kernel.seccomp.auto_sync=1,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0,kernel.seccomp.auto_sync_explore=256,kernel.seccomp.auto_sync_probe_aborts=3
```

## 회차별 순서

```
1: B0 B1 C1a3 C C1 Ca3 Ca1 
2: B1 C C1a3 Ca3 C1 Ca1 B0 
3: Ca3 B1 Ca1 C1 C C1a3 B0 
4: Ca1 C C1 B1 B0 Ca3 C1a3 
5: Ca3 C Ca1 B0 B1 C1 C1a3 
6: Ca1 B1 C B0 Ca3 C1 C1a3 
7: B1 C1 Ca1 C1a3 Ca3 C B0 
8: C1a3 B0 C Ca3 C1 B1 Ca1 
9: C1a3 C Ca1 B0 Ca3 B1 C1 
10: Ca3 C1a3 C1 B0 Ca1 C B1 
```

## 메모

- 목적: 알려진 한계 ②(r13: 판정 없이 끝나는 방향 ① PROBE의 직통 깨우기)를 고치는 실험. 연속 probe_aborts번 PROBE가 판정 전에 OFF로 끝나면 BACKOFF로 보내는 패치(브랜치 feat/125-probe-abort, 머지 안 함), 커널 #21. notify-abort.conds(모두 0010 기본값, C = probe_aborts 0으로 0010과 같음, Ca1·Ca3 = 1·3, C1·C1a3 = 방향 ①만 0·3), 교차 10회, 추적 끔. 10개 폴더(r14-*)를 함께 본다.
- ⑦ 작업자 고정 바쁜 CPU 감독 일 30(목표, 평균 / 범위 us): B0 55.9 / 53.7~56.7, B1 67.4, C 58.5 / 49.6~65.9(62us 넘은 회차 4), Ca1 58.2 / 56.9~60.3(0), Ca3 59.2 / 57.0~62.2(1). 갈림은 사라지지만 50us대 회차도 같이 사라져 평균은 그대로(B0보다 4~6% 느림).
- 방향 ① 이득 경우(작업자 고정, 평균 us, B0 / B1 / C / Ca1 / Ca3): 바쁜 CPU 감독 일 0 32.0 / 2.23 / 2.96 / 15.2 / 3.77, 한가한 CPU 감독 일 0 26.0 / 1.00 / 1.18 / 4.34(회차 최대 13.5) / 1.15, 한가한 CPU 감독 일 30 56.2 / 31.1 / 31.2 / 31.2 / 31.2. 좋은 경우에도 PROBE가 가끔 판정 전에 끝나, Ca1은 이득 대부분을 잃고 Ca3도 바쁜 CPU에서 27% 느려짐.
- 다른 경우(중앙값 us, B0 / B1 / C / Ca1 / Ca3): 한계 ① 경우 235.9 / 202.6 / 216.1 / 220.9 / 220.9(C 범위 213~230). 작업자 1명 바쁜 감독 계산 100 128.6 / 215.1 / 131.9 / 131.1 / 133.5. 작업자 4명 같은 조건 49.6 / 81.6 / 52.2 / 51.2 / 50.9. ⑦ 감독 일 100 모두 B0 수준. 고정 없는 작업자 1·2명 C·Ca1·Ca3 1.17~1.20(B1 1.07~1.08). 방향 ①만 켠 고정 없는 작업자 1명 C1 8.37 / C1a3 8.07.
- 결론: 채택하지 않음. 한계 ②의 평균은 그대로이고 변동만 줄이는데, 방향 ①이 큰 이득을 내는 경우(작업자 고정 + 감독 일 0)를 27%~5배 깎음. 한계 ②는 원인(r13)과 시도(r14)를 남기고 알려진 한계로 둔다.
- 참고: 첫 커밋 메시지가 "0011 v2(이기면 늘림) 비교 r14"로 잘못 찍혔음(스크립트 복사 때 문구를 못 바꿈). 결과는 notify-abort.conds로 잰 것이 맞음.
- 한계: 추적 없음, 감독 일은 벽시계 기준 바쁜 대기.
