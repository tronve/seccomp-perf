# final-w1-h1-s100-prelim-x86

- 날짜: 2026-12-05 08:08:51, 측정한 사람: limdaecheol
- 커널: 6.18.0-seccomp-dev #11 SMP PREEMPT_DYNAMIC Sat Dec  5 07:43:05 UTC 2026
- 기계: x86_64, 3 CPU
- 저장소: 82fb570
- 측정 명령: `bench/cpu_contend.sh --hogs 1 --listener-cpu 1 --svc-us 100 -w 1 -l 20000`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 763초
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
1: C2 B0 C C1 B1 
2: B0 C1 C C2 B1 
3: B1 C1 C2 B0 C 
4: B0 C2 B1 C C1 
5: C2 C B1 C1 B0 
6: C2 C1 B0 C B1 
7: B1 C C2 C1 B0 
8: C2 B0 C1 B1 C 
9: B1 B0 C C2 C1 
10: C1 C2 B0 B1 C 
```

## 메모

- 목적: 최종 기본값(0010: reply_round 1, k_slow 1, warmup 0, explore 256) x86 예비 확인 (권민찬 요청). 조건 notify-dirs.conds, 10회. conc-w1/2/4와 작업자 1명 바쁜 감독 일 100us는 r08-*-prelim-x86과 같은 명령, ⑦ 감독 일 30us는 r10-wp-h1-s30과 같은 명령. 5개 폴더(final-*-prelim-x86)를 함께 본다.
- 커널 #11: v6.18 + auto-sync 0001~0010 → filter-cache 0001~0007 (CI 순서), `cache_mode` 2. sysctl 기본값 확인함. selftest auto_sync 0~3 모두 111/111.
- 기계: x86_64 VirtualBox, vCPU 3, RAM 3.8GB. 예비 결과라 정식 결과와 수치로 비교하지 않는다(측정 규칙). 이 VM은 다른 CPU로 깨우는 비용이 크고 회차마다 흔들림(B0 최소~최대가 넓음). conc-w4는 작업자 4명이 vCPU 3개보다 많음.
- 결과 (중앙값 us, B0 / B1 / C1 / C2 / C, 괄호는 r08-prelim-x86의 C):
  - conc-w1: 62.98 / 7.04 / 8.31 / 11.86 / 8.11 (7.72)
  - conc-w2: 123.59 / 7.64 / 69.36 / 14.55 / 9.03 (11.50)
  - conc-w4: 49.00 / 7.27 / 24.28 / 8.81 / 11.21 (8.32)
  - 작업자 1명 바쁜 감독 일 100: 1280.0 / 252.6 / 1279.6 / 273.1 / 278.1 (727.0)
  - ⑦ 감독 일 30: 1033.0 / 104.3 / 121.8 / 1011.6 / 125.3
- C는 다섯 경우 모두 중앙값으로 B0보다 훨씬 빠름(4.4~13.7배). conc-w1의 B0는 6.23~250.6으로 흔들려, 가장 빠른 B0 회차는 C 범위(6.91~9.70)보다 빨랐음.
- 작업자 1명 바쁜 감독 일 100: C가 B1보다 10% 느림(r08 x86에서는 63%). 이번에는 B1도 r08(446.5)보다 빨라 VM 상태 차이가 섞여 있음. C 범위 253~365, r08의 339~933보다 좁음.
- conc-w4: C가 r08보다 느리고(8.32 → 11.21) C2(8.81)보다도 느림. C 범위 7.0~15.5로 흔들림이 큼. 원인은 확인하지 않음(추적 없음).
- ⑦ 감독 일 30: 이 VM에서는 B1이 B0보다 10배 빠름(다른 CPU 깨우기 비용이 감독 일보다 훨씬 큼). 그래서 arm의 "B1이 지는 경우"가 아니며, 알려진 한계 ②(회차마다 갈림)는 이 VM에서 확인할 수 없음. C는 방향 ①(C1)로 이득을 얻고 B1보다 20% 느림.
- 한계: 추적 없음. CPU 고정 없는 측정은 이 VM의 다른 CPU 깨우기 비용 흔들림을 그대로 받음.
