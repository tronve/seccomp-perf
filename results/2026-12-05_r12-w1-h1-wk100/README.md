# r12-w1-h1-wk100

- 날짜: 2026-12-05 08:45:37, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #20 SMP Sat Dec  5 08:18:19 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: c026389
- 측정 명령: `bench/cpu_contend.sh --hogs 1 --listener-cpu 1 --work-us 100 -w 1 -l 20000`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 1265초
- 요약: summary.txt (n, 평균, 중앙값, 최소, 최대)

## 조건 (notify-adapt.conds)

```
# 0011 적응형 explore 비교. 모두 0010 기본(왕복 표본, k_slow 1, warmup 0)에 explore 256
# C = 0010 그대로(explore_max 0), Ca1k·Ca4k = 적응형 상한 1024·4096, Cx1k = explore 1024 고정(r10 참고)
B0 kernel.seccomp.auto_sync=0
B1 kernel.seccomp.auto_sync=0 --sync-mode
C kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0,kernel.seccomp.auto_sync_explore=256,kernel.seccomp.auto_sync_explore_max=0
Ca1k kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0,kernel.seccomp.auto_sync_explore=256,kernel.seccomp.auto_sync_explore_max=1024
Ca4k kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0,kernel.seccomp.auto_sync_explore=256,kernel.seccomp.auto_sync_explore_max=4096
Cx1k kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0,kernel.seccomp.auto_sync_explore=1024,kernel.seccomp.auto_sync_explore_max=0
```

## 회차별 순서

```
1: B0 Ca4k B1 Cx1k C Ca1k 
2: Cx1k B1 Ca1k B0 C Ca4k 
3: B1 C B0 Ca4k Ca1k Cx1k 
4: B0 Ca4k B1 C Ca1k Cx1k 
5: Cx1k B1 Ca1k C B0 Ca4k 
6: C B0 B1 Cx1k Ca4k Ca1k 
7: B0 Cx1k Ca4k Ca1k B1 C 
8: B0 Cx1k Ca4k Ca1k C B1 
9: C Ca4k B1 B0 Ca1k Cx1k 
10: C Ca1k B1 Cx1k Ca4k B0 
```

## 메모

(측정 목적, 눈에 띈 점, 다른 작업을 끄지 못한 것 등을 적는다)
