# conc-w1

- 날짜: 2026-12-03 05:06:21, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #15 SMP Wed Dec  2 09:57:29 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 917b4fd
- 측정 명령: `/tmp/nc-e2 -w 1 -l 100000`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 60초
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
1: C B0 B1 C1 C2 
2: B1 C1 C B0 C2 
3: C1 B0 B1 C C2 
4: B0 C2 C B1 C1 
5: B1 C B0 C2 C1 
6: B1 C2 C B0 C1 
7: C2 C1 B1 C B0 
8: C C1 C2 B0 B1 
9: B1 C2 B0 C1 C 
10: C C2 B1 B0 C1 
```

## 메모

- 목적: E2(처리 중인 알림이 하나) 유지 여부 판단용 작업자 수 비교(4차 회의, 이준원 요청). 커널 #15(auto-sync 0001~0005, M_OFF 8). notify_concurrent -w 1/2/4, 총 호출 10만 회, 고정 없음, 바쁜 작업 없음. 세 폴더(conc-w1/w2/w4)를 함께 본다.
- 결과(중앙값, us): w1 B0 24.9 / B1 0.98 / C1 6.79 / C2 5.36 / C 6.83. w2 B0 23.6 / B1 1.03 / C1 23.6 / C2 23.4 / C 23.5. w4 B0 15.1 / B1 0.99 / C1 14.6 / C2 14.5 / C 14.7.
- 작업자가 2명 이상이면 알림이 동시에 여러 개라 E2가 깨져 C1·C2·C 모두 B0와 같아짐. 그때도 B1은 B0보다 15~23배 빠름. 감독이 하나라 어차피 한 줄로 처리되므로 같은 CPU로 모아도 손해가 없음. E2를 빼거나 완화할 근거.
- 작업자가 2명 이상이면 usecs_per_op는 처리량의 역수(총 시간 / 총 호출 수)라 같은 작업자 수끼리만 비교.
- 한계: 바쁜 작업 없음, 작업자 고정 없음. 작업자 여러 명 + 바쁜 CPU는 E2 변경 후 확인.
