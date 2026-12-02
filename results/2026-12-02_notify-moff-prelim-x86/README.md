# notify-moff-prelim-x86

- 날짜: 2026-12-02 08:24:55, 측정한 사람: limdaecheol
- 커널: 6.18.0-seccomp-dev #3 SMP PREEMPT_DYNAMIC Tue Dec  1 11:48:47 UTC 2026
- 기계: x86_64, 3 CPU
- 저장소: 672ac2a
- 측정 명령: `bench/notify_timing.sh`
- 반복: 3회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 770초
- 요약: summary.txt (n, 평균, 중앙값, 최소, 최대)

## 조건 (notify-moff.conds)

```
# M_OFF(연속 부적격 몇 번이면 직통을 끌지) 비교. 정책 명세서 v1 9장 안건 3
B0      kernel.seccomp.auto_sync=0
B1      kernel.seccomp.auto_sync=0 --sync-mode
C1-m2   kernel.seccomp.auto_sync=1,kernel.seccomp.auto_sync_m_off=2
C1-m8   kernel.seccomp.auto_sync=1,kernel.seccomp.auto_sync_m_off=8
C1-m1000 kernel.seccomp.auto_sync=1,kernel.seccomp.auto_sync_m_off=1000
C-m2    kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_m_off=2
C-m8    kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_m_off=8
C-m1000 kernel.seccomp.auto_sync=3,kernel.seccomp.auto_sync_m_off=1000
```

## 회차별 순서

```
1: B0 C-m1000 B1 C-m2 C1-m2 C1-m1000 C1-m8 C-m8 
2: C-m1000 C-m2 C1-m2 C1-m8 C1-m1000 B0 B1 C-m8 
3: C1-m1000 B1 C-m2 B0 C-m8 C1-m2 C1-m8 C-m1000 
```

## 메모

- 목적: 4차 회의 결정 7. 다른 CPU 깨우기가 싼 x86 VM에서도 `auto_sync_m_off`를 올렸을 때 손해가 없는지 예비 확인 (#65). 민찬 VM 결과 `2026-12-02_notify-moff-prelim`과 같은 조건 파일.
- 환경: VirtualBox x86_64, **3 vCPU** (팀 기준 4 vCPU와 다름). 커널은 auto-sync 0001~0003 (#3, 0004 없음)이라 방향 ① 조건은 E3 ∧ E4 그대로이고 m_off만 sysctl로 바꿨다. 추적을 켠 측정이라 usecs_per_op는 이 표 안에서만 비교.
- 결과(usecs_per_op 중앙값): B0 131.6 (12.2~194.2), B1 7.48us. C1 m_off 2/8/1000 = 8.34/9.12/8.45us, C 2/8/1000 = 8.80/12.97/7.76us.
- 모든 C 조건이 B1에 가깝고 B0보다 훨씬 빠르다. m_off를 올린 쪽이 손해라는 뚜렷한 신호는 없다. C-m8이 조금 느리지만 범위(11.2~16.5)가 C-m2(8.0~11.1)와 붙어 있고 3회뿐이다.
- 왕복 중앙값(rt_ns_p50)은 모든 조건이 약 6.1us로 같다. 차이는 드문 느린 왕복에서만 난다 (B0 rt_ns_p90 0.9ms, 다른 조건 7~10us).
- 이 VM은 일반 깨우기도 같은 CPU 비율이 87.7%(B0)이고 C 조건은 99.6~100%라, 민찬 VM처럼 m_off에 따라 같은 CPU 비율이 갈리는 모습(43.6 -> 83.7%)은 보이지 않는다. 직통 선택 비율은 ① 1~3%, ② 1.5~4%.
- 측정 중 커널 로그에 soft lockup 경고 2번 (유휴 CPU `pv_native_safe_halt`, 24~26초). 패치 없는 커널에서도 나던 VM 현상으로 보이며, B0와 C-m8의 흔들림에 섞였을 수 있다. 측정 시작 3분 전 VM이 한 번 비정상 종료 후 재부팅됨.

