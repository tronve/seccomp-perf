# final-filter-modes

- 날짜: 2026-12-05 11:15:04, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #22 SMP Sat Dec  5 11:11:45 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 4c182ea
- 측정 명령: `bench/filter_bench.sh`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 82초
- 요약: summary.txt (n, 평균, 중앙값, 최소, 최대)

## 조건 (filter.conds)

```
# 필터 경로 (거부 캐시). 형식: 이름 sysctl목록(쉼표로 여러 개, 없으면 -) [측정 명령에 붙일 인자...]
F0 kernel.seccomp.cache_mode=0
F1 kernel.seccomp.cache_mode=1
F2 kernel.seccomp.cache_mode=2
```

## 회차별 순서

```
1: F1 F2 F0 
2: F0 F2 F1 
3: F1 F0 F2 
4: F0 F2 F1 
5: F1 F2 F0 
6: F1 F0 F2 
7: F0 F2 F1 
8: F0 F1 F2 
9: F0 F1 F2 
10: F2 F0 F1 
```

## 메모

(측정 목적, 눈에 띈 점, 다른 작업을 끄지 못한 것 등을 적는다)
