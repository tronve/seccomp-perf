# cc-l-h1-s100

- 날짜: 2026-12-02 08:47:44, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #14 SMP Wed Dec  2 08:03:22 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 951258d
- 측정 명령: `bench/cpu_contend.sh --hogs 1 --listener-cpu 1 --svc-us 100 -w 1 -l 20000`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 286초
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
2: B1 C B0 C2 C1 
3: C1 B0 C B1 C2 
4: C2 B1 B0 C C1 
5: C2 B1 C B0 C1 
6: C2 B1 B0 C C1 
7: B0 B1 C C2 C1 
8: B1 B0 C2 C C1 
9: C C2 B0 C1 B1 
10: C2 C B1 C1 B0 
```

## 메모

- 목적: ⑦ CPU 경쟁 × 감독 일 시간 정식 측정(4차 회의 결정 4·5). 커널 #14(auto-sync 0001~0004, M_OFF 8), 도구 #61. 교차 10회, -w 1 -l 20000, 고정 CPU와 바쁜 작업은 CPU 1.
- 폴더 이름: cc-<고정>-h<바쁜 작업 수>-s<감독 일 us>. w = 작업자 고정(감독 자유), l = 감독 고정(작업자 자유). 12개 폴더를 함께 본다.
- 작업자 고정 8개: 모든 조합에서 C가 B0·B1 중 빠른 쪽과 같음(차이 0.7us 이내). B1은 바쁜 CPU + 감독 일 30us에서 21%, 100us에서 70% 느림. 30us는 E4(50us)를 통과하지만 상태 기계가 물러나 C가 B0 수준을 지킴.
- 감독 고정 4개: 감독이 고정돼 방향 ①은 효과 없음(C1 = B0). 감독 CPU가 바쁘면 C2·C가 E3에 걸려 꺼지고 B1보다 느림(감독 일 0: 34.8 vs 2.1us, 100us: 235.6 vs 202.5us). 방향 ②에 E2 ∧ (E3 ∨ E5)를 쓰는 근거.
- 감독 일은 벽시계 기준 바쁜 대기(--svc-us)라 CPU 경쟁 비용이 실제 일보다 작게 잡힘.
