# m2-notify-dirs-0004

- 날짜: 2026-12-02 08:12:50, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #14 SMP Wed Dec  2 08:03:22 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 672ac2a
- 측정 명령: `bench/notify_perf.sh`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 478초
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
1: C1 B1 B0 C2 C 
2: B0 B1 C C1 C2 
3: B0 C2 C B1 C1 
4: B1 C1 C2 B0 C 
5: B1 C2 C1 C B0 
6: B0 C B1 C1 C2 
7: C2 C B1 B0 C1 
8: C2 B1 C1 B0 C 
9: B0 C1 C2 B1 C 
10: C2 C1 B0 C B1 
```

## 메모

- 목적: 0004(방향 ① E3∨E4, M_OFF 기본값 8, #59) 반영 후 방향별 제거 실험 정식 재측정. M2 조건(C가 C1보다 느리지 않음) 확인.
- 커널: auto-sync 0001~0004 + filter-cache 0001~0007 (#14). auto_sync_m_off = 8. selftest는 auto_sync=0, 3 모두 pass 99 / fail 0 / skip 12.
- 결과(중앙값): B0 26.5, C1 7.13, C2 3.66, C 6.76, B1 1.01us. C는 B0보다 3.9배 빠름. 0004 전(m2-notify-dirs) C 16.1us에서 2.4배 개선.
- M2 조건 충족: C(6.08~7.88)가 C1(6.69~7.94)보다 느리지 않음(범위 겹침).
- 새로 본 점: C2(②만)가 C(①+②)보다 빠름. ②로 같은 CPU에 모인 상태를 ①이 가끔 깨는 것으로 추정. 추적 확장(적격 여부·상태) 후 확인.
- 추적을 끈 측정이라 usecs_per_op는 다른 정식 결과와 비교 가능.
