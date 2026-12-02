# 자동 직통 모드 정책 명세서 v1

- 작성: 이준원 (C, 정책) · 2026-12-02
- 기준: Linux v6.18 + `patches/auto-sync/` 0001~0003 (develop `2543b52`)
- 상태: **구현 반영본.** v0(`auto-sync-policy-v0.md`)의 설계를 실제 코드에 맞춰 고치고, 3차 회의 결정과 M2 측정 결과를 반영했다. 4차 회의(12/2) 안건은 9장에 모았다.

## v0에서 바뀐 것

| 항목 | v0 | v1 (구현) | 근거 |
| --- | --- | --- | --- |
| E1 | `recv_sleepers > 0` | **`recv_sleepers == 1`** | RECV 대기는 비배타적이라 자는 감독이 전부 깨어난다. 같은 CPU로 깨우면 모두 한 CPU로 몰린다 (`notify-path-analysis.md` 4장 6번) |
| 시각 기록 조건 | 정책용 기록은 따로 | 계측(`notif_timing`) **또는** 정책(`auto_sync`)이 켜져 있으면 기록 (`seccomp_notif_timestamps()`) | 0001의 기록을 정책이 그대로 쓴다 |
| sysctl 이름 | `kernel.seccomp_auto_sync`(가칭) | **`kernel.seccomp.auto_sync`** + 튜닝값 `kernel.seccomp.auto_sync_*` | `cache_mode`와 같은 디렉터리 (3차 회의 미정 2) |
| sysctl 위치 | | 표 **맨 앞** | filter-cache 0005가 표 끝을 고쳐서 겹치지 않게 |
| BACKOFF 길이 | `backoff` 필드에 초깃값 | `backoff = 0`이면 초깃값 `B`를 씀 | `notification`이 `kzalloc`으로 0 초기화되므로 따로 초기화하지 않아도 OFF·이력 없음에서 시작 |
| `T_SVC`, `T_GAP` | 미정 | **50µs** (넉넉한 초깃값) | 관찰값(S 중앙값 0.6~0.9µs, G 1.8~7.5µs)보다 훨씬 커서 지금은 사실상 걸러내지 않는다. 9장 |
| 담당 | | E1~E4 이준원, E5 임대철 | 3차 회의 결정 8 |

## 0. 요약

- 알림 왕복의 두 깨우기, 방향 ①(대상 → 감독)과 방향 ②(감독 → 대상)마다 정책 상태를 따로 둔다.
- 깨우기마다 **적격 조건**으로 "둘이 번갈아 일하는 중인가"를 보고, 방향별 **상태 기계**가 같은 CPU로 깨울지 정한다. 부적격이면 언제나 일반 깨우기다.
- 같은 CPU 깨우기가 실제로 빠른지는 커널이 잰 지연으로 판단한다: `μ(같은 CPU) + κ·σ(같은 CPU) < μ(일반)`.
- 감독이 `SECCOMP_USER_NOTIF_FD_SYNC_WAKE_UP`을 켰으면 지금 리눅스처럼 항상 같은 CPU로 깨우고, 정책은 관여하지 않는다.
- **M2 정식 측정(권민찬 VM, 10회)에서 방향 ①만으로 C 10.62µs, B0 25.09µs, B1 1.00µs.** 감독 프로그램 수정 없이 B0보다 2.4배 빠르고, 10회 모두 C의 최댓값이 B0의 최솟값보다 작다.

## 1. 패치 구성

| 패치 | 담당 | 내용 |
| --- | --- | --- |
| 0001 | 임대철 | 다섯 시점 시각과 CPU 번호 기록, `kernel.seccomp.notif_timing`, 추적 이벤트 `seccomp_notify_roundtrip`·`seccomp_notify_recv` |
| 0002 | 이준원 | 공통 틀(상태 기계, 적응형 기준, E2·E3), 방향 ①(E1·E4, 결정, 표본), `kernel.seccomp.auto_sync`와 튜닝값 |
| 0003 | 임대철 | 방향 ②(E5, 결정, 표본), 추적 이벤트에 `sync_post`·`sync_reply` |

통합 순서는 auto-sync 0001~0003 → filter-cache 0001~0007이다. CI가 이 순서로 적용, checkpatch, 컴파일(`-Werror`)을 확인한다.

## 2. 훅 지점 (함수 기준)

행 번호는 패치마다 바뀌어서 함수 이름으로 적는다. v6.18 원본의 행 번호는 v0 1장에 있다.

| 지점 | 함수 | 하는 일 | 잠금 |
| --- | --- | --- | --- |
| 게시 + 깨우기 ① | `seccomp_do_user_notification()` | `inflight++`, `t_post` 기록, 방향 ① 결정(`sap_decide`) | `notify_lock` |
| 대상 깨어남 | 같은 함수의 `do … while` 뒤 | `t_wake`는 잠금 전에 찍고, 잠금 안에서 방향 ② 표본(`sap_observe`) | 다시 잡은 `notify_lock` |
| 알림 목록에서 제거 | 같은 함수 끝 | `inflight--` (`match->notif`가 있을 때만) | `notify_lock` |
| 감독 받기 대기 | `recv_wait_event()` | `schedule()` 앞뒤로 `recv_sleepers` 올리고 내림 | 없음 (`atomic_t`) |
| 감독 받음 | `seccomp_notify_recv()` | `t_recv` 기록, 방향 ① 표본, G 갱신(E5) | `notify_lock` |
| 응답 + 깨우기 ② | `seccomp_notify_send()` | `t_send` 기록, S 갱신(E4), 방향 ② 결정 | `notify_lock` |
| 스위치 | `seccomp_sysctl_table` 맨 앞 | `auto_sync`, `auto_sync_*`, `notif_timing` | |

정책 상태는 모두 `notify_lock` 안에서만 바뀐다. 잠금 밖에서 바뀌는 것은 `recv_sleepers`뿐이라 `atomic_t`로 둔다.

## 3. 데이터

**`struct seccomp_knotif`** (알림 하나)

| 필드 | 패치 | 뜻 |
| --- | --- | --- |
| `t_post`, `t_recv`, `t_send` | 0001 | 게시, 받음, 응답 시각 (`ktime_get_ns()`, 0이면 안 찍힘) |
| `cpu_post`, `cpu_recv`, `cpu_send` | 0001 | 그때의 CPU (`raw_smp_processor_id()`) |
| `elig[2]`, `sync[2]` | 0002 | 방향별: 결정 당시 적격이었나, 같은 CPU로 깨웠나 |

**`struct notification`** (감독 리스너 하나, `kzalloc`)

| 필드 | 패치 | 뜻 |
| --- | --- | --- |
| `last_send` | 0001 | 직전 응답 시각 |
| `inflight` | 0002 | 게시됐고 아직 목록에 있는 알림 수 (E2) |
| `recv_sleepers` | 0002 | RECV에서 자는 감독 수 (E1). poll/epoll 대기자는 세지 않는다 |
| `svc`, `gap` | 0002 | 감독 처리 시간 S(E4), 복귀 시간 G(E5)의 이동 평균 |
| `dir[2]` | 0002 | 방향별 정책 상태 (`struct sap_dir`) |

정책 상태가 리스너마다 따로 생기므로, 측정을 다시 돌리면 매번 OFF·이력 없음에서 시작한다. 스위치를 바꿀 때 상태를 따로 초기화하지 않는다(v0 열린 질문 4 해소).

## 4. 1층: 적격 조건 (구현)

| 조건 | 판정 | 방향 | 이유 |
| --- | --- | --- | --- |
| E1 | `recv_sleepers == 1` | ① | 감독 하나가 RECV에서 자고 있어야 바로 받는다 |
| E2 | `inflight == 1` | ①② | 처리 중 알림이 여럿이면 둘이 동시에 일하는 상황 |
| E3 | `single_task_running()` | ①② | 깨우는 CPU에 다른 작업이 있으면 그 뒤에 줄을 선다 (순간 값이라 힌트로만 씀) |
| E4 | 표본이 없거나 `svc.mu < T_SVC` | ① | 감독 처리가 길면 같은 CPU의 이득이 상대적으로 작다 |
| E5 | 표본이 없거나 `gap.mu < T_GAP` | ② | 감독이 곧 RECV로 돌아와 잠들어야 대상이 그 CPU를 바로 쓴다 |

- 방향 ① 적격 = E1 ∧ E2 ∧ E3 ∧ E4 (`sap_eligible_post()`)
- 방향 ② 적격 = E2 ∧ E3 ∧ E5 (`sap_eligible_reply()`)
- 공통 부분 E2 ∧ E3은 `sap_eligible_common()`이다.
- **4차 회의 안건**: 방향 ①을 E1 ∧ E2 ∧ (E3 ∨ E4)로 완화 (9장 1번).

## 5. 2층: 방향별 상태 기계

```mermaid
stateDiagram-v2
    [*] --> OFF
    OFF --> PROBE: 연속 적격 N_ON번
    PROBE --> ON: 같은 CPU 표본 P개, 빠름
    PROBE --> BACKOFF: 같은 CPU 표본 P개, 빠르지 않음
    PROBE --> OFF: 연속 부적격 M_OFF번
    ON --> OFF: 연속 부적격 M_OFF번
    ON --> BACKOFF: 새 일반 표본으로 다시 쟀더니 빠르지 않음
    BACKOFF --> OFF: 깨우기 B번 동안 쉼
```

| 상태 | 적격일 때 깨우기 | 나가는 조건 |
| --- | --- | --- |
| OFF | 일반 | 연속 적격 `N_ON`번 → PROBE |
| PROBE | 같은 CPU (`explore`번째마다 일반) | 같은 CPU 표본 `P`개가 모이면 빠른지 판단 → ON 또는 BACKOFF / 연속 부적격 `M_OFF`번 → OFF |
| ON | 같은 CPU (`explore`번째마다 일반) | 연속 부적격 `M_OFF`번 → OFF / 탐색으로 새 일반 표본이 들어와 다시 쟀더니 빠르지 않음 → BACKOFF |
| BACKOFF | 일반 | 깨우기 `B`번 → OFF. 들어올 때마다 다음 길이를 두 배로(`B_MAX`까지), ON에 가면 초깃값으로 |

PROBE에 들어갈 때 같은 CPU 표본(`st[1]`)을 비운다. 표본은 결정 당시 적격이었던 깨우기만 넣는다.

## 6. 3층: 적응형 기준

방향마다 일반(`st[0]`)과 같은 CPU(`st[1]`)의 지연을 TCP의 SRTT·RTTVAR(RFC 6298)처럼 관리한다.

- 첫 표본: `μ = x`, `σ = x/2`
- 이후: `err = x − μ`, `μ += err/8`, `σ += (|err| − σ)/4` (비트 이동)
- 판단: `μ[1] + κ·σ[1] < μ[0]`일 때만 "빠르다". 둘 중 하나라도 표본이 없으면 "빠르지 않다".
- 방향 ① 지연 = `t_recv − t_post`, 방향 ② 지연 = `t_wake − t_send`

## 7. 스위치와 파라미터

| sysctl (`kernel.seccomp.`) | 기본값 | 범위 | 뜻 |
| --- | --- | --- | --- |
| `auto_sync` | 0 | 0~3 | 0 끔, 1 방향 ①만, 2 방향 ②만, 3 둘 다 |
| `auto_sync_n_on` | 8 | 1~1000 | OFF → PROBE에 필요한 연속 적격 수 |
| `auto_sync_probe` | 16 | 1~1000 | PROBE에서 모을 같은 CPU 표본 수 (P) |
| `auto_sync_kappa` | 1 | 0~100 | 판단 기준의 κ |
| `auto_sync_m_off` | 2 | 1~1000 | PROBE·ON → OFF에 필요한 연속 부적격 수 |
| `auto_sync_explore` | 64 | 1~ | 이 횟수마다 한 번 일반 깨우기 (K, 약 1.6%) |
| `auto_sync_backoff` | 64 | 1~ | 첫 BACKOFF 길이 (B) |
| `auto_sync_backoff_max` | 4096 | 1~ | BACKOFF 최대 길이 |
| `auto_sync_t_svc_ns` | 50000 | 0~ | E4 기준 (ns) |
| `auto_sync_t_gap_ns` | 50000 | 0~ | E5 기준 (ns) |
| `notif_timing` | 0 | 0~1 | 시각 기록과 추적 이벤트 (0001) |

측정 조건 파일: `bench/conds/notify.conds`(B0, B1, C), `bench/conds/notify-dirs.conds`(B0, B1, C1, C2, C).

## 8. 3차 회의 결정 반영

| 결정 | 반영 |
| --- | --- |
| 2. 시각 필드 이름·위치·패치 순서 | 3장 표대로 구현 (0001 → 0002 → 0003) |
| 3. CPU 번호 기록 | `cpu_post`, `cpu_recv`, `cpu_send`, `cpu_wake` |
| 5. epoll 감독의 받기 진입 시각 | 방향만 정함(락 잡기 전 시각), 구현은 5주차. 지금 epoll 감독은 방향 ①이 E1에서 부적격이라 정책이 켜지지 않는다(손해 없음) |
| 6. fd를 넣으며 응답하는 경로 | 정책 범위 밖(지금 리눅스도 동기 모드를 쓰지 않음). `t_send`가 0이라 표본과 추적에서 빠진다. 측정은 A가 함 |
| 8. E1~E4 이준원, E5 임대철 | 1장 표대로 |

## 9. 4차 회의(12/2) 안건과 v2 계획

### 측정으로 알게 된 것

| 측정 | 결과 |
| --- | --- |
| M2 정식 (권민찬, UTM arm64 4 vCPU, 10회, 0001·0002) | B0 25.09µs / **C 10.62µs** / B1 1.00µs. C의 개선은 방향 ①에서 나옴: 게시→받음 11.75 → 0.79µs, 같은 CPU 73% |
| 예비 (이준원, UTM arm64, 3회, 0001·0002) | B0 14.42 / C 6.63 / B1 1.03µs. 방향 ① 같은 CPU 68% |
| 예비 (임대철, VirtualBox x86_64 3 vCPU, 3회, 0001~0003, 추적 켬) | B0 126µs / C2 17.8 / C1 8.4 / **C 8.4** / B1 7.1µs. 정책은 대부분 BACKOFF(같은 CPU 선택 2~3%) |
| CPU 경쟁 예비 (권민찬, A의 도구) | 바쁜 CPU만: B1이 B0보다 15배 이상 빠른데 C는 E2·E3에 걸려 B0 수준. 바쁜 CPU + 감독 처리 100µs: B1이 B0보다 69% 느림 |

### 안건

1. **E3 완화 (권민찬 제안)**: 손해는 "바쁜 CPU와 긴 감독 처리가 겹칠 때"만 났다. 방향 ①을 E1 ∧ E2 ∧ **(E3 ∨ E4)**로 바꾼다. 남는 손해는 3층(PROBE → BACKOFF)이 거른다. 방향 ②에 같은 규칙(E2 ∧ (E3 ∨ E5))을 쓰는 것은 CPU 경쟁 상황에서 C2를 재 보고 정한다.
2. **E2가 CPU 경쟁 실험에서 걸린 이유**: 실험 도구가 알림을 동시에 여러 개 만드는지 확인한다. 그렇다면 E2는 "번갈아 패턴이 아님"을 맞게 잡은 것이다.
3. **`M_OFF = 2`가 예민함**: 방향 ①만 켰을 때 같은 CPU 비율이 68~73%에 그친 원인으로 보인다. 방향 ② 일반 깨우기로 대상이 감독보다 먼저 실행되면 E1·E3이 부적격이 되고, 두 번 연속이면 OFF로 돌아가 다시 켜지는 데 깨우기 24번 이상이 든다. 부적격 깨우기는 상태와 관계없이 일반 깨우기이므로 ON에 머물러도 손해가 없다. `M_OFF` {2, 8, 1000}을 비교한다. 방향 ②가 들어간 지금은 이 현상이 줄었을 수 있다.
4. **평균 기준이 꼬리 지연 이득을 놓침**: 임대철 VM에서는 일반 깨우기도 대부분 같은 CPU라 평균이 같아 정책이 BACKOFF에 머물지만, 드문 다른 CPU 깨우기(한 번에 약 150µs)를 없애는 이득이 커서 C가 B0보다 15배 빠르다. 판단 기준에 일반 쪽 흔들림을 넣는 방식(예: `μ[1] + κσ[1] < μ[0] + σ[0]`)이나 κ = 0을 검토한다.
5. **`T_SVC`, `T_GAP`**: 관찰값 S 0.6~0.9µs, G 1.8µs(UTM)~7.5µs(x86). 1번이 채택되면 E4가 "바쁜 CPU에서의 안전장치" 역할을 하므로, 민찬 실험의 손해 경계(감독 처리 100µs)를 보고 정한다.

### v2 관찰 계획

| 실험 | 조건 | 보는 지표 |
| --- | --- | --- |
| 방향별 제거 (정식) | `notify-dirs.conds` | `usecs_per_op`, `sync_*_pct`, `same_cpu_*_pct` |
| `M_OFF` 비교 | C, `auto_sync_m_off` = 2 / 8 / 1000 | `sync_post_pct`, `usecs_per_op` |
| κ 비교 | C, `auto_sync_kappa` = 0 / 1 / 2 | 임대철 VM처럼 평균이 같은 환경에서의 `usecs_per_op` |
| CPU 경쟁 × 감독 처리 시간 | A의 도구, B0 / B1 / C / C(E3∨E4) | 손해가 나는 경계와 C가 그걸 피하는지 |
| `T_SVC` 경계 | 감독 처리 10 / 50 / 100 / 200µs | E4가 꺼 주는 지점 |

결과로 기본값과 E3 규칙을 정해 v2로 확정한다.
