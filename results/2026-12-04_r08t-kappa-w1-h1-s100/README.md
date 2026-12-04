# r08t-kappa-w1-h1-s100

- 날짜: 2026-12-04 07:19:46, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #17 SMP Fri Dec  4 05:20:08 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: dd75e87
- 측정 명령: `bench/notify_timing.sh -- bench/cpu_contend.sh --hogs 1 --listener-cpu 1 --svc-us 100 -w 1 -l 20000`
- 반복: 5회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 189초
- 요약: summary.txt (n, 평균, 중앙값, 최소, 최대)

## 조건 (notify-kappa.conds)

```
# 판단 기준 κ 비교 (방향 ② 상태 기계). 형식은 notify.conds와 같다.
# kernel.seccomp.auto_sync_kappa: 직통 평균 + κ×편차 < 일반 평균이면 직통이 빠르다고 본다 (기본 1)
B0   kernel.seccomp.auto_sync=0,kernel.seccomp.auto_sync_kappa=1
B1   kernel.seccomp.auto_sync=0,kernel.seccomp.auto_sync_kappa=1 --sync-mode
C2k1 kernel.seccomp.auto_sync=2,kernel.seccomp.auto_sync_kappa=1
C2k0 kernel.seccomp.auto_sync=2,kernel.seccomp.auto_sync_kappa=0
Ck0  kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_kappa=0
```

## 회차별 순서

```
1: Ck0 B1 C2k0 B0 C2k1 
2: Ck0 B1 B0 C2k1 C2k0 
3: C2k0 Ck0 C2k1 B1 B0 
4: B0 C2k1 C2k0 Ck0 B1 
5: C2k0 B0 C2k1 Ck0 B1 
```

## 메모

- 목적: r08(#86)에서 남은 두 가지를 notify_timing.sh 명령 감싸기(#88)로 추적. 커널 #17(auto-sync 0001~0008). 예비(3회, kappa는 5회), 추적을 켜서 usecs_per_op는 추적 끈 r08과 비교하지 않는다. 4개 폴더(r08t-*)를 함께 본다.
- 방향 ① 작업자 2명(conc-w2, 고정 없음): C1 적격 50.9%, 탈락은 대부분 E2(46.2%, 다른 작업자 알림이 이미 대기). 적격과 탈락이 섞여 OFF -> PROBE에 필요한 연속 8회(n_on)를 못 채워 OFF 97.7%. C(①+②)에서는 ②가 E2 52% 탈락에도 E4로 적격 100%, ON 100%라 C 1.32us(B1 1.26)로 실제 손해 없음. 작업자 1명(conc-w1)은 C1 ON 73.6%(6.76us).
- 방향 ② 작업자 1명 바쁜 감독 CPU 일 100us(w1-h1-s100): C2 적격 100%(E2 통과, E3·E4는 100% 탈락)인데 상태가 ON 39.5% / BACKOFF 49% / PROBE 6.6% / OFF 3.3%로 오가고 직통은 46%. 응답 지연 중앙값은 직통 0.54us(B1) vs 일반 14.3us(B0).
- κ 비교(kappa-w1-h1-s100, bench/conds/notify-kappa.conds, 5회): µs/op B0 239.2 / B1 205.4 / C2 κ1 235.4 / C2 κ0 237.7 / C κ0 235.5. κ=0에서도 BACKOFF 49.4%, ON 42.2% -> 편차 항(κ)은 원인이 아님.
- 유력한 설명(확인 전): 평균이 1/8 이득의 지수 평균이라, 바쁜 작업 차례에 걸려 ms 단위로 기다린 직통 표본 하나만으로 직통 평균이 일반 평균(약 14us)을 넘어 다음 재비교에서 BACKOFF. 직통·일반으로 나눈 응답 지연 평균·p99·최대가 있어야 확인 가능(notify_timing.sh는 섞어서 p50·p90만 냄). 직통을 40% 넘게 쓰는데 결과가 B0 수준인 것도 아직 설명 못 함.
- 한계: 추적 켬, 예비 3~5회, 감독 일은 벽시계 기준 바쁜 대기(--svc-us).
