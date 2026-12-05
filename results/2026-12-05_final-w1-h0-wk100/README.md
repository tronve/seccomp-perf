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

- 목적: 발표용 최종 측정. 커널 #22(auto-sync 0001~0010 + filter-cache 0001~0007, 최종 기본값 reply_round 1 · k_slow 1 · warmup 0 · explore 256). notify-dirs.conds(B0 B1 C1 C2 C) 15개 경우 + filter.conds(거부 캐시). 교차 10회, 추적 끔. 16개 폴더(final-*, -prelim-x86 제외)를 함께 본다. conc-w1/2/4는 첫 실행에서 /tmp/seccomp-perf-bench/notify_concurrent가 아직 없어(재부팅으로 /tmp 비워짐, 빌드는 cpu_contend.sh가 함) 실패해 다시 잼.
- 이득 경우(중앙값 us, B0 / B1 / C, B0 대비): 고정 없는 작업자 1·2·4명 25.84 / 1.00 / 1.09(24배), 23.38 / 1.08 / 1.16(20배), 14.40 / 1.01 / 1.11(13배). 작업자 고정 한가한 CPU 감독 일 0 25.86 / 1.06 / 1.19(22배), 바쁜 CPU 감독 일 0 33.41 / 2.24 / 2.91(11배), 한가한 CPU 감독 일 30 56.36 / 31.09 / 31.17. 작업자 1명 계산 30·100 56.97 / 31.11 / 31.19, 127.41 / 101.12 / 101.20.
- B1이 지는 경우(C는 B0 대비): 작업자 4명 계산 30·100(바쁜 작업 없음) 18.25 / 30.34 / 18.46(+1.2%), 36.34 / 96.06 / 37.82(+4.1%, 범위 36.3~38.9). 바쁜 감독 CPU 계산 100 작업자 1·4명 127.46 / 215.89 / 130.55(+2.4%), 49.56 / 81.46 / 50.44(+1.8%). ⑦ 작업자 고정 바쁜 CPU 감독 일 100 127.26 / 215.41 / 127.76(+0.4%).
- 알려진 한계 ①(작업자 1명 바쁜 감독 CPU 감독 일 100): 235.05 / 202.57 / 219.63, B1 이득의 47%. 알려진 한계 ②(⑦ 감독 일 30): 56.67 / 67.44 / 57.39(평균 58.57, B0 대비 +3.5%), 10회 중 3회가 약 66us.
- 거부 캐시(filter.conds, 중앙값 ns, F0 끔 / F1 허용 캐시 / F2 허용+거부 캐시): 명령 4007개 필터 거부 585.1 / 595.1 / 89.8, 허용 595.9 / 101.6 / 101.8. Docker 기본 필터 거부 111.1 / 121.7 / 90.0, 허용 112.8 / 101.6 / 101.7. 11/27 filter-modes-p7과 같은 수준.
- 한계: 감독 일·작업자 계산은 벽시계 기준 바쁜 대기, 권민찬 VM(UTM arm64 4 vCPU) 하나.
