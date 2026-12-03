# r06-l-h1-g100

- 날짜: 2026-12-03 13:53:42, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #16 SMP Thu Dec  3 13:39:27 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 55a4b95
- 측정 명령: `bench/cpu_contend.sh --hogs 1 --listener-cpu 1 --gap-us 100 -w 1 -l 20000`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 260초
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
1: B0 C1 C2 C B1 
2: C1 C B0 C2 B1 
3: C1 C B1 C2 B0 
4: C2 B1 C1 B0 C 
5: C2 B1 C1 C B0 
6: C B0 C2 C1 B1 
7: C1 C C2 B0 B1 
8: B1 C2 B0 C C1 
9: B1 C1 C B0 C2 
10: C B0 B1 C1 C2 
```

## 메모

- 목적: 0006(방향 ② E2 ∧ (E3 ∨ E5), PR #79) 효과 확인. 커널 #16(auto-sync 0001~0006, 0006은 PR 브랜치에서 적용). 감독 CPU 1 고정, 바쁜 작업은 감독 CPU. 교차 10회, -w 1 -l 20000. 5개 폴더(r06-*)를 함께 본다.
- C2 0006 전 -> 후(us): 한가함 0/0 4.26~5.33 -> 1.13(B1 0.99), 바쁨 0/0 34.8 -> 6.11(B1 2.21), 바쁨 gap 10 45.0 -> 24.6(B1 22.2), 바쁨 gap 100 209.0 -> 205.2(B1 201.8), 바쁨 감독 일 100 235.6 -> 239.3(B1 202.6). 0006 전 값은 cc-l-*, gap-l-*.
- gap이 짧으면 바쁜 감독 CPU에서도 E5가 통과해 C2가 B1 근처로 내려옴.
- 바쁜 감독 CPU + 감독 일 100us는 감독이 응답 뒤 바쁜 작업에게 CPU를 뺏겨 gap이 길어지고 E3·E5가 함께 깨져 꺼짐. 그때도 B1이 15% 빠름 -> 방향 ②에서 E5를 뺄지 v2(0008)에서 판단.
- 감독 일은 벽시계 기준 바쁜 대기(--svc-us).
