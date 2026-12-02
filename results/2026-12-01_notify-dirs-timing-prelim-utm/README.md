# notify-dirs-timing-prelim

- 날짜: 2026-12-01 15:48:25, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #13 SMP Tue Dec  1 14:58:59 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 2543b52 (커밋 안 된 변경 있음)
- 측정 명령: `bench/notify_timing.sh`
- 반복: 3회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 90초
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
1: B1 C2 C B0 C1 
2: B1 C1 C C2 B0 
3: B0 C2 C1 B1 C 
```

## 메모

- 목적: m2-notify-dirs에서 C가 C1보다 느린 원인 확인. 정책이 실제로 직통을 고른 비율(sync_*_pct)을 봄. 예비 3회, 권민찬 VM(UTM arm64).
- 같은 이름의 폴더(임대철 VM, #50)와 구분하려고 -utm을 붙임.
- 직통 비율: C1 방향 ① 27.9%, C2 방향 ② 8.9%, C 방향 ① 0.6% / 방향 ② 9.0%. 방향 ②를 켜면 방향 ① 직통이 거의 사라짐.
- 추적을 켠 측정이라 usecs_per_op는 정식 결과와 비교하지 않음.
