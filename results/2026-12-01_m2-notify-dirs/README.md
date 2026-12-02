# m2-notify-dirs

- 날짜: 2026-12-01 15:42:47, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #13 SMP Tue Dec  1 14:58:59 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 2543b52
- 측정 명령: `bench/notify_perf.sh`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 745초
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
1: C1 C B0 C2 B1 
2: B1 C B0 C2 C1 
3: B0 C1 C2 B1 C 
4: C2 B0 C1 C B1 
5: B0 C B1 C1 C2 
6: C1 B1 B0 C C2 
7: C1 B0 B1 C C2 
8: B1 C1 C B0 C2 
9: B1 B0 C2 C1 C 
10: B0 C C1 B1 C2 
```

## 메모

- 목적: 방향 ②(#50, auto-sync/0003)가 들어간 커널에서 방향별 제거 실험 정식 측정. M2 조건 "방향 ②" 확인.
- 커널: auto-sync 0001~0003 + filter-cache 0001~0007 (#13). selftest는 auto_sync=0, 3 모두 pass 99 / fail 0 / skip 12.
- 결과(중앙값): B0 24.9, C1 13.6, C2 16.1, C 16.1, B1 1.00us. C는 B0보다 1.5배 빠르고 범위가 겹치지 않음(C 최대 16.6 < B0 최소 24.5).
- 예상과 다름: C(①+②)가 C1(①만)보다 느림. 원인은 M_OFF=2로 확인(2026-12-02_notify-moff-prelim).
- C1이 M2 때(10.6us, 0001·0002 커널)보다 느림(13.6us). C1은 원래 흔들림이 큼(M2 범위 9.0~15.2).
- 추적을 끈 측정이라 usecs_per_op는 다른 정식 결과와 비교 가능.
