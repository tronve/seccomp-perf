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

- 목적: 알려진 한계 ①(작업자 1명 바쁜 감독 CPU 감독 일 100us)을 방향 ② 확인 간격을 이기는 동안 늘리는 적응형 explore(0011 실험, 브랜치 feat/116-adapt-explore, 머지 안 함)로 줄일 수 있는지. r11은 0011 v1(직통이 kappa+1 편차로 이길 때만 늘림, 커널 #19), r12는 0011 v2(이기면 늘림, 커널 #20). 둘 다 0010 기본값에 explore 256, notify-adapt.conds(C = explore_max 0, Ca1k·Ca4k = 상한 1024·4096, Cx1k = explore 1024 고정), 교차 10회. 10개 폴더(r11-*, r12-*)를 함께 본다.
- 남은 한계(us, B0 / B1 / C / Ca1k / Ca4k / Cx1k): r11 236.1 / 202.5 / 220.3 / 218.4 / 215.7 / 207.8, r12 235.9 / 202.5 / 218.5 / 212.8 / 208.3 / 206.9. v1은 왕복 표본의 편차가 커서 거의 안 늘어남. v2 Ca4k는 B1 이득의 83%(C는 52%).
- ⑦ 작업자 고정 바쁜 CPU 감독 일 30us, 10회 중 60us 넘은 횟수(B0 0, B1 10): C 3·0, Ca1k 5·6, Ca4k 5·6, Cx1k 6·4(r11·r12). 20회 합계 C 3 / Ca1k 11 / Ca4k 11 / Cx1k 10. 적응형도 1024 고정처럼 ⑦ 손해를 부름.
- 작업자 1·4명 바쁜 감독 계산 100us, ⑦ 감독 일 100us: 모든 C 조건이 B0와 2~4% 안(작업자 4명은 B0 포함 모든 조건에 가끔 튀는 회차).
- 해석(확인 전): 방향 ②만 늘렸는데도 ⑦이 나빠짐 -> "⑦ 손해는 방향 ①에만 있다"는 0011의 가정이 틀림. 방향 ② 왕복 표본(응답 -> 다음 받음)에는 감독이 일하는 시간(받음 -> 응답)이 빠져, 감독이 바쁜 CPU에서 느리게 일하는 ⑦ 손해를 못 보고 계속 이긴다고 판단하는 것으로 추정. 방향 ②가 감독 위치에 어떤 경로로 영향을 주는지는 모름.
- 결론: 0011은 채택하지 않음. 확인 간격을 늘리는 방법은 고정(r10)이든 적응형이든 알려진 한계 ①을 풀지만 ⑦ 손해를 부름. 다음 후보는 방향 ② 표본에 감독이 일하는 시간까지 넣는 것.
- 한계: 추적 없음, 감독 일·작업자 계산은 벽시계 기준 바쁜 대기, ⑦ 감독 일 30은 회차마다 갈려 횟수로 비교.
