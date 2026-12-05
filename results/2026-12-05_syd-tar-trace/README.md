# syd-tar-trace

bench/notify_timing.sh로 syd_bench.sh --work tar를 한 번씩 감싼 추적 결과 (지표,값 형식).

- C-h0.csv, C-h4.csv: auto_sync=3, 부하 0개와 4개
- B1-h4.csv: auto_sync=0 + sync_seccomp:1, 부하 4개 (C-h4와 비교용)

해석은 같은 날짜 syd-*-h* 폴더 README의 메모를 본다.
