# m2-notify-timing

- 날짜: 2026-12-01 06:19:33, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #12 SMP Tue Dec  1 06:07:54 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 1e8cb81
- 측정 명령: `bench/notify_timing.sh`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 138초
- 요약: summary.txt (n, 평균, 중앙값, 최소, 최대)

## 조건 (notify.conds)

```
# 알림 경로. 형식: 이름 sysctl목록(쉼표로 여러 개, 없으면 -) [측정 명령에 붙일 인자...]
# kernel.seccomp.auto_sync: 0 끔, 1 방향 ①만, 2 방향 ②만, 3 둘 다 (방향 ②는 B의 패치가 들어간 뒤 동작)
B0 kernel.seccomp.auto_sync=0
B1 kernel.seccomp.auto_sync=0 --sync-mode
C  kernel.seccomp.auto_sync=3
```

## 회차별 순서

```
1: C B1 B0 
2: C B0 B1 
3: B1 B0 C 
4: C B1 B0 
5: B0 C B1 
6: C B0 B1 
7: B0 C B1 
8: B0 C B1 
9: C B1 B0 
10: C B1 B0 
```

## 메모

M2 정식 측정, 같은 커널. C의 개선은 방향 ①에서 나옴: post 11.75 → 0.79µs(같은 CPU 73%). 방향 ②는 아직 일반 깨우기라 reply 11.98 → 11.77µs로 B0과 같음. 추적 비용이 섞여 usecs_per_op는 m2-notify보다 큼. 왕복 비교는 m2-notify 사용
