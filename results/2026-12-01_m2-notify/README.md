# m2-notify

- 날짜: 2026-12-01 06:16:50, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #12 SMP Tue Dec  1 06:07:54 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 1e8cb81
- 측정 명령: `bench/notify_perf.sh`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 409초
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
1: B1 B0 C 
2: B0 B1 C 
3: B1 C B0 
4: C B0 B1 
5: C B0 B1 
6: B1 C B0 
7: B0 C B1 
8: C B1 B0 
9: B1 B0 C 
10: B0 C B1 
```

## 메모

M2 정식 측정. 통합 커널(auto-sync 0001·0002 + filter-cache 0001~0007), 권민찬 VM(UTM arm64, 4 vCPU). 방향 ①만 구현된 상태에서 C 10.62µs, B0 25.09µs로 2.4배 빠름. 10회 모두 C 최대(15.15)가 B0 최소(24.84)보다 작음. 감독 프로그램 수정 없음. selftest는 auto_sync=0, 3 모두 pass 99/fail 0/skip 12
