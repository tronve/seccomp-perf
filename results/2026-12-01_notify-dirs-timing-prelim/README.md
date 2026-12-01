# notify-dirs-timing-prelim

- 날짜: 2026-12-01 12:06:00, 측정한 사람: limdaecheol
- 커널: 6.18.0-seccomp-dev #3 SMP PREEMPT_DYNAMIC Tue Dec  1 11:48:47 UTC 2026
- 기계: x86_64, 3 CPU
- 저장소: cdb6031 (커밋 안 된 변경 있음)
- 측정 명령: `bench/notify_timing.sh`
- 반복: 3회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 461초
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
1: C1 C B1 B0 C2 
2: B1 C2 C1 B0 C 
3: C1 B1 C2 B0 C 
```

## 메모

- 목적: 방향 ② 패치(#49, auto-sync 0003)가 도는지 확인하는 예비 측정과 방향별 제거 실험(C1 = 방향 ①만, C2 = 방향 ②만, C = 둘 다). 수치는 다른 결과와 비교하지 않는다.
- VM: VirtualBox x86_64, 3 vCPU, 3.8GB. 커널은 v6.18 + auto-sync 0001~0003 (filter-cache 패치 없음).
- `sync_post_pct`, `sync_reply_pct`는 정책이 같은 CPU 깨우기를 고른 비율이다. C2와 C에서 `sync_reply_pct`가 0이 아니고(1.6%, 2.5%), B0·B1·C1에서는 0이다. 방향 ②의 결정이 `auto_sync` 비트 1을 따른다.
- 이 VM에서는 일반 깨우기도 대부분 같은 CPU에서 깨어나서(B0 87.6%) 시점별 중앙값이 모든 조건에서 같다(응답→깨어남 약 2.45µs). 그래서 정책은 "같은 CPU가 더 빠르지 않다"고 보고 대부분 BACKOFF에 머문다(같은 CPU 선택 2~3%).
- 그런데도 `usecs_per_op`는 B0 126µs(110~172) → C2 17.8µs(9.7~67.5) → C1 8.4µs, C 8.4µs, B1 7.1µs다. 가끔 넣는 같은 CPU 깨우기가 두 태스크를 한 CPU에 다시 모아, B0를 느리게 만드는 드문 다른 CPU 깨우기(이 VM에서 한 번에 약 150µs)를 없애기 때문으로 보인다. `same_cpu_reply_pct`가 87.6% → 99.0%(C2), 99.9%(C)로 오른다.
- `usecs_per_op`는 추적을 켠 상태의 값이다.
- 측정 중 커널 로그에 soft lockup 경고가 3번 찍혔다(awk 종료 2번, 유휴 CPU 1번). seccomp 코드와 무관한 위치이고, 패치 없는 `6.18.0-seccomp`로 부팅했을 때도 같은 경고가 있었다. VM의 vCPU가 호스트에서 한동안 실행되지 못한 것으로 보인다.
