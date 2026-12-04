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

- 목적: 남은 한계(작업자 1명 바쁜 감독 CPU 감독 일 100us, B1보다 15% 느림)를 확인 간격(explore)을 늘려 줄일 수 있는지, 그때 작업자 계산 손해와 ⑦ 진짜 손해를 계속 피하는지. 0009 Cr(reply_round=1, k_slow=1, warmup=0)에 explore 64/256/1024. 커널 #18, notify-explore2.conds, 교차 10회. 5개 폴더(r10-*)를 함께 본다.
- 결과(중앙값 us, B0 / B1 / Cr64 / Cr256 / Cr1024): 남은 한계 236.2 / 202.6 / 235.4 / 221.2 / 207.6. 작업자 1명 바쁜 감독 + 계산 100 126.7 / 215.2 / 130.2 / 129.7 / 129.6. 작업자 4명 바쁜 감독 + 계산 100 50.2 / 81.3 / 51.8 / 51.2 / 54.6. ⑦ 감독 일 30 56.2 / 67.2 / 62.3 / 55.0 / 65.7. ⑦ 감독 일 100 126.9 / 216.6 / 127.3 / 126.9 / 126.9.
- explore 1024는 남은 한계를 거의 풂(B1보다 2.5% 느림, 10회 205~216)이지만 ⑦ 감독 일 30에서 10회 중 8회가 B1 수준(B0보다 17% 느림), 작업자 4명 계산에서 9% 느림. 확인을 드물게 하면 진짜 손해를 늦게 알아챔.
- explore 256은 이번 다섯 경우 모두 64와 같거나 나음. 남은 한계 235 -> 221(B1 이득의 약 40%), 다른 경우는 B0와 2% 안.
- ⑦ 감독 일 30은 모든 C가 회차마다 약 50us 또는 약 66us(B1 수준)로 갈림. r09의 C8(0008 동작)도 10회 중 5회가 약 66. 감독 일 30us가 E4 기준(50us) 아래라 직통 후보가 되고, B1이 지는 정도(20%)가 작아 상태 기계 판단이 회차마다 갈리는 것으로 추정. 중앙값 비교는 운에 좌우되므로 64와 256의 차이는 단정하지 않음.
- 제안: 0009 기본값을 reply_round=1, k_slow=1, warmup=0, explore=256으로. 남은 한계는 B1 이득의 일부만 얻는 것으로, ⑦ 감독 일 30의 갈림은 0008부터 있던 것으로 알려진 한계에 적음.
- 한계: 추적 없음, 감독 일·작업자 계산은 벽시계 기준 바쁜 대기.
