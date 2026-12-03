# gap-l-h0-g100

- 날짜: 2026-12-03 07:44:26, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #15 SMP Wed Dec  2 09:57:29 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 5f9680b
- 측정 명령: `bench/cpu_contend.sh --hogs 0 --listener-cpu 1 --gap-us 100 -w 1 -l 20000`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 105초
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
1: B0 B1 C1 C2 C 
2: C C1 B0 B1 C2 
3: B0 C C2 B1 C1 
4: B1 B0 C2 C1 C 
5: C1 C2 C B0 B1 
6: C1 B0 B1 C2 C 
7: C2 C1 B0 C B1 
8: C B0 C2 C1 B1 
9: C C2 B0 C1 B1 
10: C1 C2 C B0 B1 
```

## 메모

- 목적: T_GAP(E5 기준) 판단용. 감독이 응답 뒤 다음 RECV 전에 일하는 시간(--gap-us, #75)에 따른 B0/B1/C1/C2/C. 커널 #15(auto-sync 0001~0005, M_OFF 8). 교차 10회, -w 1 -l 20000, 고정 CPU와 바쁜 작업은 CPU 1. 12개 폴더를 함께 본다.
- 폴더 이름: gap-<고정>-h<바쁜 작업 수>-g<gap us>. l = 감독 고정(방향 ② 시험), w = 작업자 고정(방향 ① 시험).
- 감독 고정(중앙값 us, B0 / B1 / C2): 바쁜 작업 없음 g0 25.1/0.99/5.33, g10 26.2/11.2/11.6, g30 33.5/31.3/31.3, g100 103.0/101.1/103.1. 감독 CPU 바쁨 g0 36.8/2.28/35.8, g10 45.2/22.0/45.0, g30 65.5/61.9/65.3, g100 205.9/203.6/209.0.
- gap이 길면 직통의 이득이 사라질 뿐 손해로 바뀌지 않음. 감독 고정 조합에서 B1(사실상 응답 쪽 직통만)은 모든 경우 B0와 같거나 빠름. 감독 CPU가 바쁘면 C2가 E3로 꺼져 g0·g10에서 B1보다 크게 느림(0006 E3 ∨ E5로 풀릴 대상).
- 작업자 고정(B0 / B1 / C): 바쁜 작업 없음 g10 25.8/11.1/11.2, g100 102.9/101.1/103.0. 작업자 CPU 바쁨 g10 19.7/20.3/19.7, g100 106.0/107.3/105.7. B1이 B0보다 느린 건 최대 3%. g100에서 C1이 B0와 같음: gap 동안 다음 알림이 먼저 와서 감독이 RECV에서 자지 않아 E1에 걸리는 것으로 보임(깨울 대상이 없으니 해 없음).
- 처음 돌린 gap-l-h0-g0은 sudo 입력 문제로 중간에 멈춰 다시 측정함.
