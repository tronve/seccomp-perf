# r10-w1-h1-wk100

- 날짜: 2026-12-04 17:08:10, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #18 SMP Fri Dec  4 16:20:10 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: a02e396
- 측정 명령: `bench/cpu_contend.sh --hogs 1 --listener-cpu 1 --work-us 100 -w 1 -l 20000`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 201초
- 요약: summary.txt (n, 평균, 중앙값, 최소, 최대)

## 조건 (notify-explore2.conds)

```
# 확인 간격(explore) 비교. 0009에서 왕복 표본만 켠 Cr(reply_round=1, k_slow=1, warmup=0)에 explore만 바꾼다
B0 kernel.seccomp.auto_sync=0,kernel.seccomp.auto_sync_explore=64
B1 kernel.seccomp.auto_sync=0,kernel.seccomp.auto_sync_explore=64 --sync-mode
Cr64 kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0,kernel.seccomp.auto_sync_explore=64
Cr256 kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0,kernel.seccomp.auto_sync_explore=256
Cr1024 kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0,kernel.seccomp.auto_sync_explore=1024
```

## 회차별 순서

```
1: Cr256 Cr64 B1 Cr1024 B0 
2: B0 Cr256 B1 Cr64 Cr1024 
3: Cr256 B1 Cr1024 Cr64 B0 
4: Cr256 Cr1024 B1 Cr64 B0 
5: Cr1024 Cr256 Cr64 B1 B0 
6: B1 B0 Cr1024 Cr256 Cr64 
7: Cr64 B0 Cr256 B1 Cr1024 
8: B0 B1 Cr256 Cr64 Cr1024 
9: Cr1024 Cr256 B0 B1 Cr64 
10: Cr256 Cr1024 B0 B1 Cr64 
```

## 메모

(측정 목적, 눈에 띈 점, 다른 작업을 끄지 못한 것 등을 적는다)
