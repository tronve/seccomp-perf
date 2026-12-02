# notify-moff-prelim

- 날짜: 2026-12-02 07:31:26, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #13 SMP Tue Dec  1 14:58:59 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: e8d8a0a
- 측정 명령: `bench/notify_timing.sh`
- 반복: 3회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 137초
- 요약: summary.txt (n, 평균, 중앙값, 최소, 최대)

## 조건 (notify-moff.conds)

```
# M_OFF(연속 부적격 몇 번이면 직통을 끌지) 비교. 정책 명세서 v1 9장 안건 3
B0      kernel.seccomp.auto_sync=0
B1      kernel.seccomp.auto_sync=0 --sync-mode
C1-m2   kernel.seccomp.auto_sync=1,kernel.seccomp.auto_sync_m_off=2
C1-m8   kernel.seccomp.auto_sync=1,kernel.seccomp.auto_sync_m_off=8
C1-m1000 kernel.seccomp.auto_sync=1,kernel.seccomp.auto_sync_m_off=1000
C-m2    kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_m_off=2
C-m8    kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_m_off=8
C-m1000 kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_m_off=1000
```

## 회차별 순서

```
1: C-m8 C-m2 C1-m8 B0 C1-m1000 C-m1000 C1-m2 B1 
2: C-m8 C1-m8 B1 C-m1000 B0 C1-m2 C-m2 C1-m1000 
3: C1-m1000 C-m8 C1-m2 C-m1000 C-m2 B1 C1-m8 B0 
```

## 메모

- 목적: C(①+②)가 C1보다 느린 원인 확인. 가설은 M_OFF=2(정책 명세서 v1 9장 안건 3). 예비 3회, 추적 켬.
- 결과(usecs_per_op 중앙값): B0 26.6, B1 1.13us. C1 m_off 2/8/1000 = 14.0/7.0/7.3us, C 2/8/1000 = 15.8/6.1/6.9us.
- m_off=8이면 C가 15.8 -> 6.1us(2.6배), 왕복 p50 0.96us로 B1과 같은 수준. 보내기 같은 CPU 비율 43.6 -> 83.7%.
- 직통 선택 비율(sync_post_pct)은 m_off=8에서도 0.9%로 낮음. 한 번 같은 CPU에 모이면 일반 깨우기도 같은 CPU에서 일어나는 것으로 보임. m_off=2에서는 부적격 두 번에 OFF로 돌아가 이 상태가 유지되지 않음.
- p90은 m_off를 올려도 12~24us로 남음(가끔 다른 CPU 깨우기).
- 추적을 켠 측정이라 usecs_per_op는 이 표 안에서만 비교. 기본값을 정한 뒤 notify-dirs.conds로 정식(추적 끔) 재측정.
