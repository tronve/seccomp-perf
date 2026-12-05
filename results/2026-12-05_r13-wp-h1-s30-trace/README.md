# r13-wp-h1-s30-trace

- 날짜: 2026-12-05 09:34:23, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #20 SMP Sat Dec  5 08:18:19 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 19c254f
- 측정 명령: `bench/notify_timing.sh -- bench/cpu_contend.sh --hogs 1 --worker-cpu 1 --svc-us 30 -w 1 -l 20000`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 208초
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
1: C1 B0 C2 C B1 
2: B0 C B1 C2 C1 
3: C1 C2 C B0 B1 
4: B0 B1 C2 C C1 
5: C C2 B0 B1 C1 
6: C1 B1 C B0 C2 
7: C B1 C1 C2 B0 
8: B0 C1 C B1 C2 
9: C1 B0 B1 C2 C 
10: C B0 C2 C1 B1 
```

## 메모

- 목적: 알려진 한계 ②(⑦ 작업자 고정 바쁜 CPU 감독 일 30us에서 C가 회차마다 약 55us / 약 66us로 갈림)의 원인 확인. 커널 #20(0011 기본 꺼짐이라 0010과 같음), notify-dirs.conds, notify_timing.sh로 추적 켬, 10회. 회차별로 bench.csv를 본다.
- 방향 ①은 판정까지 가지 못함: C·C1 모두 ① ON 0~0.7%, BACKOFF 0%. E1(감독이 RECV에서 잠)이 87~93% 깨져 적격 7~13%, PROBE에 들어가도 직통 표본 16개 전에 부적격 8번 연속(M_OFF)으로 OFF.
- 그 사이 PROBE의 직통 깨우기(전체의 1~2%)가 감독을 작업자의 바쁜 CPU로 끌어오고, 이후 일반 깨우기도 그 CPU에서 일어나 감독이 머묾: 같은 CPU C·C1 88~93%, B0 0%, B1 99.4%.
- 방향 ①을 끈 C2는 10회 모두 54~59us로 B0(55~62)와 같고 갈리지 않음(같은 CPU 0%). r09 C2_8·C2_9도 55~58. 갈림을 일으키는 것은 끝나지 않는 PROBE의 직통 깨우기.
- 느린 회차(C 65~66us, 5회)는 적격 13%·직통 1.6%·같은 CPU 88.5%, 빠른 회차(55~58us)는 적격 7~8%·직통 0.9%·같은 CPU 93%. 감독이 바쁜 CPU에 있는 회차 중 어느 쪽이 느려지는지는 확인 못 함(스케줄러 쪽으로 추정).
- 고칠 후보(측정 안 함): 판정 전에 OFF로 끝난 PROBE가 반복되면 BACKOFF로 보내기.
- 한계: 추적 켬(us/op는 이 표 안에서만 비교), 감독 일은 벽시계 기준 바쁜 대기.
