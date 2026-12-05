# syd-find-h0

- 날짜: 2026-12-05 12:48:25, 측정한 사람: Minchan Kwon
- 커널: 6.18.0-seccomp+ #22 SMP Sat Dec  5 11:11:45 UTC 2026
- 기계: aarch64, 4 CPU
- 저장소: 19cf11d
- 측정 명령: `bench/syd_bench.sh --work find --hogs 0`
- 반복: 10회 (예열 1회 제외), 매 회 조건 순서를 무작위로 섞음. 걸린 시간 13초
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
1: B0 B1 C 
2: C B0 B1 
3: B0 B1 C 
4: C B0 B1 
5: B0 B1 C 
6: C B1 B0 
7: C B1 B0 
8: C B1 B0 
9: C B1 B0 
10: B0 C B1 
```

## 메모

- 목적: 실제 샌드박스 syd 3.48.7(수정 없음, aarch64 static 빌드)에서 B0/B1/C 비교. syd는 3.37.6부터 직통 플래그(trace/sync_seccomp)를 기본으로 켠다. B0와 C는 sync_seccomp:0, B1은 sync_seccomp:1. 커널 #22, 0010 기본값.
- 측정: bench/syd_bench.sh. tar = 커널 소스 kernel/, fs/를 tar로 묶어 파이프로 읽음(133MB), find = kernel/, fs/, net/에서 1KiB 넘는 파일 수(stat 위주), true = syd 시작만. paludis 프로파일 + 커널 소스 읽기 허용. allow_unsafe_noxom:1은 syd의 자기 보호(XOM)가 aarch64 static 빌드에서 SIGSEGV를 내서 끔. 작업 결과가 syd 없이 돌린 결과와 같은지 매번 확인.
- 결과(중앙값 ms, B0 / B1 / C, C가 얻은 B1 이득): tar 부하 0 868.6 / 290.0 / 313.3(96%), 부하 2 488.7 / 293.5 / 291.7(100%), 부하 4 916.5 / 360.3 / 409.8(91%). find 부하 0 626.3 / 296.9 / 298.2(99.6%), 부하 2 329.3 / 291.8 / 291.6(100%). 시작만 319.0 / 319.4 / 318.5.
- syd에서는 B1이 B0보다 느린 경우가 없었다. 부하 4개(VM CPU 전부)에서도 B1이 가장 빠르다.
- 부하 4개에서 C가 91%에 그친 원인(syd-tar-trace/bench.csv의 C-h4): 방향 ② 적격 100%인데 상태 BACKOFF 85.9%. 직통 응답 평균 27.4us, 일반 9.3us, 감독 CPU로 끌려온 직통 30건 평균 253us. 알려진 한계 ①과 같은 모양(끌려온 작업자가 바쁜 CPU 뒤에서 기다림). 방향별로는 직통이 느렸지만 전체 시간은 B1이 짧다. 비교용 B1 추적은 syd-tar-trace/bench.csv의 B1-h4.
- 시작만 측정이 B1 tar(290ms)보다 길어서, 전체에서 시작 비용을 빼는 계산은 하지 않는다. 직통 플래그는 syd 시작 시간에 영향이 없다.
- 튄 값: tar 부하 0의 C 10회 중 1회 623ms(평균 344.6). tar 부하 2의 B0는 287~618ms로 넓게 퍼짐. 원인은 보지 않았고 중앙값을 쓴다.
