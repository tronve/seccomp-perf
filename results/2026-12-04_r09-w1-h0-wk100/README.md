# r09-w1-h0-wk100

- 날짜: 2026-12-04 16:34:39, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #18 SMP Fri Dec  4 16:20:10 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: edd21a6
- 측정 명령: `bench/cpu_contend.sh --hogs 0 --listener-cpu 1 --work-us 100 -w 1 -l 20000`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 170초
- 요약: summary.txt (n, 평균, 중앙값, 최소, 최대)

## 조건 (notify-0009.conds)

```
# auto-sync 0009 비교. 형식은 notify.conds와 같다.
# 0009 기본값: auto_sync_reply_round=1, auto_sync_k_slow=4, auto_sync_warmup=4
# C8은 세 가지를 모두 꺼서 0008과 같은 동작, Cr은 왕복 표본만, Ch는 히스테리시스·워밍업만 켠 것
B0 kernel.seccomp.auto_sync=0
B1 kernel.seccomp.auto_sync=0 --sync-mode
C8 kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_reply_round=0,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0
Cr kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0
Ch kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_reply_round=0,kernel.seccomp.auto_sync_k_slow=4,kernel.seccomp.auto_sync_warmup=4
C  kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=4,kernel.seccomp.auto_sync_warmup=4
# C2_8·C2_9는 방향 ②만 켠 0008·0009 동작 (왕복 표본에 방향 ① 선택이 섞이지 않게, r08x·r08w의 C2와 비교)
C2_8 kernel.seccomp.auto_sync=2,kernel.seccomp.auto_sync_reply_round=0,kernel.seccomp.auto_sync_k_slow=1,kernel.seccomp.auto_sync_warmup=0
C2_9 kernel.seccomp.auto_sync=2,kernel.seccomp.auto_sync_reply_round=1,kernel.seccomp.auto_sync_k_slow=4,kernel.seccomp.auto_sync_warmup=4
```

## 회차별 순서

```
1: B0 C2_9 Cr C2_8 B1 C8 C Ch 
2: Cr B1 C8 C2_8 Ch B0 C C2_9 
3: C2_9 Ch C8 Cr B1 B0 C C2_8 
4: C8 Ch B1 C C2_9 B0 Cr C2_8 
5: B0 C2_8 C Cr B1 C8 C2_9 Ch 
6: Cr C2_8 C Ch B0 C8 C2_9 B1 
7: B0 Ch Cr C2_8 C C8 B1 C2_9 
8: B1 C8 C2_9 C Cr C2_8 Ch B0 
9: C2_8 C2_9 C B1 Cr Ch C8 B0 
10: C8 B1 Cr B0 Ch C C2_8 C2_9 
```

## 메모

(측정 목적, 눈에 띈 점, 다른 작업을 끄지 못한 것 등을 적는다)
