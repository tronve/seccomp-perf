# notify-auto-sync-prelim

- 날짜: 2026-11-30 16:54:38, 측정한 사람: jwlee
- 커널: 6.18.0-seccomp+ #2 SMP Mon Nov 30 16:44:37 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 16a00d0
- 측정 명령: `bench/notify_perf.sh`
- 반복: 3회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 80초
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
1: B0 C B1 
2: C B0 B1 
3: C B1 B0 
```

## 메모

예비 측정 (준원 VM, UTM arm64 4 vCPU). 커널은 v6.18 + auto-sync 0001·0002. 방향 ①만 구현된 상태에서 C 6.63µs로 B0(14.42µs)보다 약 2.2배 빠름. B1은 1.03µs.
