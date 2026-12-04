# r08-w1-h1-s100-prelim-x86

- 날짜: 2026-12-04 15:24:54, 측정한 사람: limdaecheol
- 커널: 6.18.0-seccomp-dev #9 SMP PREEMPT_DYNAMIC Fri Dec  4 14:46:08 UTC 2026
- 기계: x86_64, 3 CPU
- 저장소: df219ad
- 측정 명령: `bench/cpu_contend.sh --hogs 1 --listener-cpu 1 --svc-us 100 -w 1 -l 20000`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 1019초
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
1: C1 B1 B0 C2 C 
2: B0 C C2 C1 B1 
3: C C1 B1 B0 C2 
4: B0 C2 C1 B1 C 
5: B0 C1 B1 C C2 
6: C2 B0 C1 C B1 
7: B1 C C2 C1 B0 
8: C2 C B1 C1 B0 
9: C1 C2 B0 B1 C 
10: C1 B1 C2 C B0 
```

## 메모

- 목적: 0008 확인을 x86에서 예비로 (권민찬 요청, 이슈 #108). 이름·명령·조건(notify-dirs.conds)·10회는 민찬 r08과 같음. 4개 폴더(r08-*-prelim-x86)를 함께 본다.
- 커널 #9: v6.18 + auto-sync 0001~0008 → filter-cache 0001~0007 (v2 1장 = CI 순서), `cache_mode` 2(기본). 민찬 r08(#17)도 같은 패치(filter-cache 포함, 순서만 auto-sync 0001·0002 → filter-cache → auto-sync 0003~0008, 결과 코드는 같음).
- 기계: x86_64 VirtualBox, vCPU 3, RAM 3.8GB. 예비 결과라 정식 결과와 수치로 비교하지 않는다(측정 규칙). 이 VM은 다른 CPU로 깨우는 비용이 크고 회차마다 흔들림(B0 최소~최대가 넓음). conc-w4는 작업자 4명이 vCPU 3개보다 많음.
- 고정 없음, 감독 일 0 (중앙값 us, B0 / B1 / C1 / C2 / C): w1 47.88 / 7.39 / 7.98 / 9.59 / 7.72, w2 95.97 / 8.09 / 37.75 / 18.35 / 11.50, w4 48.15 / 7.58 / 23.93 / 10.51 / 8.32. C는 세 경우 모두 B0보다 훨씬 빠르고 B1에 가까움(w1은 B1과 4% 차이). 작업자 여럿에서도 꺼지지 않음.
- 이 VM에서는 방향 ①(C1)도 작업자 여럿일 때 B0보다 빠름(w2 37.75, w4 23.93). 다만 C2보다 느리고 흔들림이 큼(w2 C1 20.8~59.5).
- 작업자 1명 바쁜 감독 일 100us (중앙값 us, B0 / B1 / C1 / C2 / C): 1225.6 / 446.5 / 1303.4 / 753.6 / 727.0. C2·C는 B0보다 빠르지만 B1에 못 미침. 회차 흔들림이 큼(C2 247~1087, B1 245~701).
- 한계: 추적 없음. CPU 고정 없는 측정은 이 VM의 다른 CPU 깨우기 비용 흔들림을 그대로 받음.
