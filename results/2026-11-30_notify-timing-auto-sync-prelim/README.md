# notify-timing-auto-sync-prelim

- 날짜: 2026-11-30 16:56:57, 측정한 사람: jwlee
- 커널: 6.18.0-seccomp+ #2 SMP Mon Nov 30 16:44:37 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 16a00d0
- 측정 명령: `bench/notify_timing.sh`
- 반복: 3회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 38초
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
2: B1 B0 C 
3: B0 B1 C 
```

## 메모

예비 측정. C에서 방향 ① 같은 CPU 비율 67.9%, 게시→받음 중앙값 0.79µs(B0 6.17µs). 방향 ②는 미구현이라 B0 수준. 나머지 약 30%는 부적격 판정으로 보임: 방향 ② 일반 깨우기로 대상이 감독보다 먼저 실행되면 E1·E3이 실패하고, M_OFF=2로 OFF 복귀가 잦음.
