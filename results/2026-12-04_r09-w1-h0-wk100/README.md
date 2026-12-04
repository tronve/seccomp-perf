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

- 목적: 0009(#107) 확인. 커널 #18(auto-sync 0001~0009 + filter-cache 0001~0007). notify-0009.conds 8개 조건(B0, B1, C8 = 0008 동작, Cr = 왕복 표본만, Ch = 히스테리시스·워밍업만, C = 0009 기본, C2_8·C2_9 = 방향 ②만), 교차 10회, 추적 끔. 12개 폴더(r09-*)를 함께 본다.
- 작업자 1명 바쁜 감독 CPU 감독 일 100us(r08x 경우, us): B0 235.6 / B1 202.5 / C8 233.6 / Cr 235.6 / Ch 221.1 / C 229.5 / C2_9 228.2. 히스테리시스·워밍업이 6% 줄이지만 B1에 못 미침. 왕복 표본만으로는 변화 없음.
- 작업자 1명 바쁜 감독 CPU 작업자 계산 100us(r08w 손해 경우): B0 127.4 / B1 215.6 / C8 141.3(+11%) / Cr 129.9(+2%, 범위 128~131) / Ch 155.4(+22%) / C 156.5(+23%) / C2_8 137.9 / C2_9 151.6. 왕복 표본이 손해를 고치고, 히스테리시스·워밍업은 손해를 키움.
- 작업자 4명 바쁜 감독 CPU 계산 100us: B0 49.8 / C8 50.9 / Cr 52.0 / Ch 50.9 / C 56.1(+13%, 범위 50.6~69.5). 작업자 4명 바쁜 작업 없음 계산 30·100us는 모든 C가 B0와 0~6% 차이로 범위가 겹침.
- ⑦ 작업자 고정 바쁜 CPU 감독 일 30·100us: 모든 C가 B0 수준(s100 B0 126.9 / B1 215.5 / C 128.0). 방향 ①의 진짜 손해는 계속 피함.
- 고정 없는 작업자 1·2·4명(감독 일 0): 모든 C가 1.19~1.32us로 B1(1.01~1.09) 근처, B0(14.6~27.5)보다 12~23배 빠름.
- 결론: 0009 기본값(C)은 0008 동작(C8)보다 나쁨. 왕복 표본(reply_round=1)만 켜고 k_slow=1, warmup=0으로 두면(Cr) 측정한 모든 경우에서 B0보다 많아야 약 2~6%(범위 겹침) 느리고, 작업자 계산 손해(v2 10장 3번)가 해결됨. 작업자 1명 바쁜 감독 일 100us(B1보다 15% 느림, B0와 같음)는 알려진 한계로 남기는 안을 5차 회의에 제안.
- 한계: 추적 없음, 감독 일·작업자 계산은 벽시계 기준 바쁜 대기.
