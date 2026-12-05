# r14-wp-h1-s100

- 날짜: 2026-12-05 10:32:41, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #21 SMP Sat Dec  5 09:39:46 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 5fa637b
- 측정 명령: `bench/cpu_contend.sh --hogs 1 --worker-cpu 1 --svc-us 100 -w 1 -l 20000`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 1150초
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
1: Ca3 C1a3 C B0 Ca1 C1 B1 
2: C1 Ca3 B0 C1a3 Ca1 B1 C 
3: B1 B0 C1 Ca1 Ca3 C1a3 C 
4: C B0 B1 Ca1 C1 C1a3 Ca3 
5: C1a3 Ca3 C1 B0 B1 Ca1 C 
6: B0 B1 C1 Ca3 C C1a3 Ca1 
7: C C1a3 C1 Ca3 Ca1 B0 B1 
8: Ca3 B1 C C1 Ca1 C1a3 B0 
9: Ca1 Ca3 B1 B0 C1 C1a3 C 
10: C1 C1a3 B0 Ca3 C B1 Ca1 
```

## 메모

(측정 목적, 눈에 띈 점, 다른 작업을 끄지 못한 것 등을 적는다)
