# syd-tar-trace

bench/notify_timing.sh로 syd_bench.sh --work tar를 한 번씩 감싼 추적 결과. bench.csv의 condition으로 나눈다(run은 모두 1).

- C-h0, C-h4: auto_sync=3, CPU 부하 0개와 4개
- B1-h4: auto_sync=0 + sync_seccomp:1, CPU 부하 4개 (C-h4와 비교용)

해석은 같은 날짜 syd-*-h* 폴더 README의 메모를 본다.
