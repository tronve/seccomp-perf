# syd-phash-p4-pin1

- 날짜: 2026-12-07 10:02:20, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #22 SMP Sat Dec  5 11:11:45 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: afbc74c
- 측정 명령: `bench/syd_bench.sh --work phash --par 4 --pin-supervisor 1`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 190초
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
2: B0 C B1 
3: B1 C B0 
4: B1 C B0 
5: C B0 B1 
6: C B1 B0 
7: C B1 B0 
8: B0 C B1 
9: B0 B1 C 
10: B0 C B1 
```

## 메모

(측정 목적, 눈에 띈 점, 다른 작업을 끄지 못한 것 등을 적는다)
