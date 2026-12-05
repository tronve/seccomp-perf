# final-w1-h0-wk100

- 날짜: 2026-12-05 11:22:18, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #22 SMP Sat Dec  5 11:11:45 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 4c182ea
- 측정 명령: `bench/cpu_contend.sh --hogs 0 --listener-cpu 1 --work-us 100 -w 1 -l 20000`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 114초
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
1: C2 C1 B0 B1 C 
2: B0 B1 C1 C2 C 
3: C C1 C2 B1 B0 
4: C2 C C1 B1 B0 
5: B1 B0 C1 C2 C 
6: C C1 B1 C2 B0 
7: B0 C B1 C1 C2 
8: C C2 C1 B1 B0 
9: C1 B1 C B0 C2 
10: B0 C1 C2 B1 C 
```

## 메모

(측정 목적, 눈에 띈 점, 다른 작업을 끄지 못한 것 등을 적는다)
