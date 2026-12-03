# notify-dirs-diag-prelim

- 날짜: 2026-12-02 10:04:02, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #15 SMP Wed Dec  2 09:57:29 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 917b4fd
- 측정 명령: `bench/notify_timing.sh`
- 반복: 3회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 128초
- 요약: summary.txt (n, 평균, 중앙값, 최소, 최대)

## 조건 (notify-dirs.conds)

```
# 알림 경로, 방향별 제거 실험. 형식은 notify.conds와 같다.
# kernel.seccomp.auto_sync: 0 끔, 1 방향 ①만, 2 방향 ②만, 3 둘 다
B0 kernel.seccomp.auto_sync=0
B1 kernel.seccomp.auto_sync=0 --sync-mode
C1 kernel.seccomp.auto_sync=1
C2 kernel.seccomp.auto_sync=2
C  kernel.seccomp.auto_sync=3
```

## 회차별 순서

```
1: C1 B1 C B0 C2 
2: C1 B0 C2 B1 C 
3: C2 B1 B0 C1 C 
```

## 메모

- 목적: 0005(추적에 적격 여부·정책 상태, #66)로 방향별 정책 동작 진단. 특히 정식 측정(m2-notify-dirs-0004)에서 C2가 C보다 빠른 이유. 커널 #15(auto-sync 0001~0005), 예비 3회, 추적 켬.
- 방향 ①: C1은 적격 43.6%, ON 93.1%, 직통 42.4%. C(①+②)는 적격 43.0%로 같지만 OFF·PROBE가 6.9% -> 33.5%로 늘어 직통 34.0%. 방향 ②가 ①의 상태 기계를 조금 흐림(m_off 2 때 직통 0.6%보다는 크게 나아짐).
- 방향 ②: 적격 33.7%(C2) / 40.8%(C), ON 0.9% / 0.1%, 직통 11.8% / 3.6%. PROBE 표본이 모이기 전에 부적격이 이어져 OFF로 떨어지는 것으로 보임. C2가 빠른 것은 ② 직통 덕이 아니라 같은 CPU에 모여 있어서(78%).
- 두 방향 모두 절반 넘게 부적격인데, 추적에 어느 조건(E1~E5)에서 떨어졌는지는 없어 원인 미확인. 방향 ①의 E1 탈락(감독이 아직 RECV로 안 돌아옴)은 깨울 대상이 없으니 해가 없을 수 있음.
- 추적을 켠 측정이라 usecs_per_op(C 7.2 / C1 7.6 / C2 7.4us)는 정식 결과와 비교하지 않음.
