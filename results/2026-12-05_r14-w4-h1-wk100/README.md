# r14-w4-h1-wk100

- 날짜: 2026-12-05 09:54:59, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #21 SMP Sat Dec  5 09:39:46 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 5fa637b
- 측정 명령: `bench/cpu_contend.sh --hogs 1 --listener-cpu 1 --work-us 100 -w 4 -l 5000`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 150초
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
1: C1a3 Ca1 C1 B1 Ca3 C B0 
2: C Ca1 C1a3 B0 Ca3 C1 B1 
3: B1 Ca3 C1a3 C Ca1 C1 B0 
4: Ca3 B1 C1 C1a3 B0 C Ca1 
5: Ca3 B1 Ca1 C B0 C1 C1a3 
6: B0 C C1a3 Ca3 B1 C1 Ca1 
7: Ca3 C C1a3 C1 Ca1 B0 B1 
8: B0 Ca1 Ca3 C1a3 C1 C B1 
9: B1 C Ca1 C1 Ca3 C1a3 B0 
10: C1a3 C1 Ca1 B0 B1 Ca3 C 
```

## 메모

(측정 목적, 눈에 띈 점, 다른 작업을 끄지 못한 것 등을 적는다)
