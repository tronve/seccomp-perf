#!/usr/bin/env python3
"""발표용 데이터 그래프를 results/의 bench.csv에서 바로 그린다.

사용법 (저장소 맨 위에서):
    python3 scripts/make_figures.py                 # 데이터가 있는 그래프 모두
    python3 scripts/make_figures.py g2 g3           # 고른 그래프만

결과는 docs/figures/에 gN-이름.png와 gN-이름.svg로 저장한다.
필요한 것: python3, matplotlib, 한글 글꼴(나눔고딕. 없으면 Noto Sans CJK KR).

규칙 (발표 그림·그래프 제작 요청서):
- B0 일반 깨우기 = 회색, B1 항상 직통 = 파랑, C 자동 직통(우리 패치) = 주황
- 막대 = 10회 중앙값, 가는 선 = 최소~최대, 막대 위에 중앙값
- 값 차이가 10배 넘는 그래프만 로그 축
"""

import argparse
import csv
import glob
import logging
import os
import statistics
import sys
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results")
OUT = os.path.join(ROOT, "docs", "figures")
FINAL = "2026-12-05_final-"

# 색: B0 회색(기준선), B1 파랑, C 주황. 파랑·주황은 dataviz 검증기로 색맹 구분 통과.
GRAY, BLUE, ORANGE = "#858585", "#257de0", "#f47230"
COLOR = {"B0": GRAY, "B1": BLUE, "C": ORANGE,
         "F0": GRAY, "F1": BLUE, "F2": ORANGE}
NAME = {"B0": "B0 일반 깨우기", "B1": "B1 항상 직통", "C": "C 자동 직통 (우리)",
        "F0": "F0 캐시 없음", "F1": "F1 허용 캐시만 (현재 리눅스)",
        "F2": "F2 허용+거부 캐시 (우리)"}
INK, INK2, GRID = "#191919", "#5c5c5c", "#e4e4e4"

W, H, DPI = 16, 9, 120  # 1920 x 1080


def setup_fonts():
    found = []
    for fam in ("NanumGothic", "Noto Sans CJK KR", "Noto Sans CJK JP"):
        try:
            font_manager.findfont(fam, fallback_to_default=False)
            found.append(fam)
        except ValueError:
            continue
    if not found:
        print("경고: 한글 글꼴이 없어 글자가 깨질 수 있습니다 (fonts-nanum 설치)",
              file=sys.stderr)
    # 나눔고딕에 없는 µ 같은 글자는 DejaVu Sans로 채운다
    plt.rcParams["font.family"] = found[:1] + ["DejaVu Sans"]
    plt.rcParams.update({
        "axes.unicode_minus": False,
        "font.size": 20,
        "axes.titlesize": 30,
        "axes.titleweight": 600,
        "axes.titlepad": 18,
        "axes.labelsize": 22,
        "axes.labelcolor": INK,
        "axes.edgecolor": "#9a9a9a",
        "axes.linewidth": 1.0,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.labelsize": 19,
        "ytick.labelsize": 19,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "legend.fontsize": 19,
        "legend.frameon": False,
        "svg.fonttype": "none",  # SVG 글자를 글자로 남겨 편집할 수 있게
    })


# ---------------------------------------------------------------- 데이터

def read(folder):
    """results/<folder>/bench.csv -> {condition: {metric: [values]}}"""
    path = os.path.join(RESULTS, folder, "bench.csv")
    data = defaultdict(lambda: defaultdict(list))
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            data[row["condition"]][row["metric"]].append(float(row["value"]))
    return data


def stat(values):
    return statistics.median(values), min(values), max(values)


def notify(case, cond, suffix=""):
    """알림 경로 한 경우의 (중앙값, 최소, 최대), 단위 µs."""
    return stat(read(FINAL + case + suffix)[cond]["usecs_per_op"])


# ---------------------------------------------------------------- 그리기 도구

def new_fig(**kw):
    fig = plt.figure(figsize=(W, H), dpi=DPI, **kw)
    return fig


def source(fig, text):
    fig.text(0.012, 0.012, "출처: " + text, fontsize=14, color=INK2,
             ha="left", va="bottom")


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=DPI,
                    facecolor="white")
    plt.close(fig)
    print("저장:", os.path.relpath(os.path.join(OUT, name + ".png"), ROOT))


def fmt_us(v):
    if v >= 100:
        return f"{v:.0f}"
    if v >= 10:
        return f"{v:.1f}"
    return f"{v:.2f}"


def log_axis(ax, lo, hi):
    ax.set_yscale("log")
    ax.set_ylim(lo, hi)
    ax.yaxis.set_major_locator(LogLocator(base=10, subs=(1, 2, 5)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_minor_formatter(NullFormatter())


def grid(ax, axis="y"):
    ax.grid(axis=axis, color=GRID, linewidth=1, zorder=0)
    ax.set_axisbelow(True)


def grouped_bars(ax, cases, conds, get, width=0.26, label_fn=None,
                 label_size=17):
    """cases x conds 묶음 막대. get(case, cond) -> (med, lo, hi)."""
    n = len(conds)
    out = {}
    for j, cond in enumerate(conds):
        xs, meds, los, his = [], [], [], []
        for i, case in enumerate(cases):
            med, lo, hi = get(case, cond)
            xs.append(i + (j - (n - 1) / 2) * (width + 0.02))
            meds.append(med)
            los.append(med - lo)
            his.append(hi - med)
            out[(case, cond)] = (med, lo, hi)
        ax.bar(xs, meds, width=width, color=COLOR[cond], label=NAME[cond],
               zorder=2, edgecolor="white", linewidth=2)
        ax.errorbar(xs, meds, yerr=[los, his], fmt="none", ecolor=INK,
                    elinewidth=1.4, capsize=0, zorder=3)
        for x, (case, m, hi_off) in zip(xs, zip(cases, meds, his)):
            text = label_fn(case, cond, m) if label_fn else fmt_us(m)
            ax.annotate(text, (x, m + hi_off), xytext=(0, 6),
                        textcoords="offset points", ha="center", va="bottom",
                        fontsize=label_size, color=INK, zorder=4,
                        linespacing=1.1)
    ax.set_xticks(range(len(cases)))
    return out


# ---------------------------------------------------------------- 그래프 1

FILTER_N = [0, 7, 107, 507, 1007, 2007, 4007]


def g1():
    d = read(FINAL + "filter-modes")
    fig = new_fig()
    gs = fig.add_gridspec(1, 2, width_ratios=[3.2, 1], wspace=0.28,
                          left=0.08, right=0.97, top=0.8, bottom=0.14)
    ax = fig.add_subplot(gs[0])
    xs = list(range(len(FILTER_N)))
    for cond in ("F0", "F1", "F2"):
        st = [stat(d[cond][f"deny_ns@{n}"]) for n in FILTER_N]
        meds = [s[0] for s in st]
        ax.fill_between(xs, [s[1] for s in st], [s[2] for s in st],
                        color=COLOR[cond], alpha=0.15, linewidth=0, zorder=1)
        ax.plot(xs, meds, color=COLOR[cond], linewidth=3, marker="o",
                markersize=9, label=NAME[cond], zorder=3)
        dy = {"F0": -14, "F1": 14, "F2": 0}[cond]  # F0·F1 끝값이 겹치지 않게
        ax.annotate(f"{meds[-1]:.0f}", (xs[-1], meds[-1]), xytext=(12, dy),
                    textcoords="offset points", va="center", fontsize=18,
                    color=INK)
    ax.set_xticks(xs, [str(n) for n in FILTER_N])
    ax.set_xlim(-0.3, len(xs) - 0.4)
    ax.set_ylim(0, None)
    ax.set_xlabel("필터 길이 (BPF 명령 수)")
    ax.set_ylabel("거부 검사 시간 (ns)")
    grid(ax)
    ax.legend(loc="upper left", bbox_to_anchor=(0, 1.0))

    bx = fig.add_subplot(gs[1])
    conds = ["F0", "F1", "F2"]
    st = [stat(d[c]["docker_deny_ns"]) for c in conds]
    meds = [s[0] for s in st]
    bx.bar(range(3), meds, color=[COLOR[c] for c in conds], width=0.62,
           edgecolor="white", linewidth=2, zorder=2)
    bx.errorbar(range(3), meds, yerr=[[m - s[1] for m, s in zip(meds, st)],
                                      [s[2] - m for m, s in zip(meds, st)]],
                fmt="none", ecolor=INK, elinewidth=1.4, zorder=3)
    for i, (m, s) in enumerate(zip(meds, st)):
        bx.annotate(f"{m:.0f}", (i, s[2]), xytext=(0, 6),
                    textcoords="offset points", ha="center", fontsize=18)
    bx.set_xticks(range(3), conds)
    bx.set_ylim(0, max(s[2] for s in st) * 1.2)
    bx.set_ylabel("거부 검사 시간 (ns)")
    bx.set_title("docker 기본 필터", loc="left", fontsize=24)
    grid(bx)

    f1, f2 = stat(d["F1"]["deny_ns@4007"])[0], stat(d["F2"]["deny_ns@4007"])[0]
    fig.suptitle(f"필터가 길어도 거부 검사는 그대로  (명령 4007개: {f1:.0f} → {f2:.0f} ns)",
                 x=0.08, y=0.95, ha="left", fontsize=30, fontweight=600)
    source(fig, f"results/{FINAL}filter-modes (#127), 10회 중앙값, 띠·선 = 최소~최대")
    save(fig, "g1-deny")


# ---------------------------------------------------------------- 그래프 2

G2_CASES = [("conc-w1", "작업자 1명"), ("conc-w2", "작업자 2명"),
            ("conc-w4", "작업자 4명"),
            ("wp-h0-s0", "작업자 고정\n감독 CPU 한가"),
            ("wp-h1-s0", "작업자 고정\n감독 CPU 바쁨")]


def g2():
    fig = new_fig()
    ax = fig.add_axes([0.08, 0.17, 0.9, 0.66])
    cases = [c for c, _ in G2_CASES]
    b0 = {c: notify(c, "B0")[0] for c in cases}

    def label(case, cond, m):
        if cond == "B0":
            return fmt_us(m)
        return f"{fmt_us(m)}\n{b0[case] / m:.0f}배"

    grouped_bars(ax, cases, ["B0", "B1", "C"], notify, label_fn=label,
                 label_size=16)
    ax.set_xticklabels([n for _, n in G2_CASES])
    log_axis(ax, 0.5, 120)
    ax.set_ylabel("알림 왕복 1회 (µs, 로그 축)")
    grid(ax)
    ax.legend(loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.13))
    fig.suptitle("얻는 것: 프로그램을 안 고쳐도 직통만큼 빨라진다",
                 x=0.08, y=0.965, ha="left", fontsize=30, fontweight=600)
    source(fig, f"results/{FINAL}" + "{conc-w1,conc-w2,conc-w4,wp-h0-s0,wp-h1-s0} (#127), "
           "막대 = 10회 중앙값, 선 = 최소~최대, 배수 = B0 ÷ 해당 조건")
    save(fig, "g2-gain")


# ---------------------------------------------------------------- 그래프 3

G3_CASES = [
    ("conc-w1", "작업자 1명"),
    ("conc-w2", "작업자 2명"),
    ("conc-w4", "작업자 4명"),
    ("wp-h0-s0", "작업자 고정, 감독 CPU 한가, 감독 일 0"),
    ("wp-h1-s0", "작업자 고정, 감독 CPU 바쁨, 감독 일 0"),
    ("wp-h0-s30", "작업자 고정, 감독 CPU 한가, 감독 일 30µs"),
    ("w1-h0-wk30", "작업자 1명, 작업자 계산 30µs"),
    ("w1-h0-wk100", "작업자 1명, 작업자 계산 100µs"),
    ("w1-h1-s100", "작업자 1명, 감독 CPU 바쁨, 감독 일 100µs (한계 ①)"),
    ("wp-h1-s100", "작업자 고정, 감독 CPU 바쁨, 감독 일 100µs"),
    ("wp-h1-s30", "작업자 고정, 감독 CPU 바쁨, 감독 일 30µs (한계 ②)"),
    ("w4-h0-wk30", "작업자 4명, 작업자 계산 30µs"),
    ("w4-h1-wk100", "작업자 4명, 감독 CPU 바쁨, 작업자 계산 100µs"),
    ("w1-h1-wk100", "작업자 1명, 감독 CPU 바쁨, 작업자 계산 100µs"),
    ("w4-h0-wk100", "작업자 4명, 작업자 계산 100µs"),
]


def pct(case, cond):
    b0 = notify(case, "B0")[0]
    return (notify(case, cond)[0] / b0 - 1) * 100


def g3():
    rows = [(case, name, pct(case, "B1"), pct(case, "C"))
            for case, name in G3_CASES]
    worst_b1 = max(range(len(rows)), key=lambda i: rows[i][2])
    worst_c = max(range(len(rows)), key=lambda i: rows[i][3])
    fig = new_fig()
    ax = fig.add_axes([0.36, 0.14, 0.62, 0.7])
    h = 0.38
    ys = list(range(len(rows)))[::-1]  # 위에서부터 표 순서대로
    for i, (y, (_, _, b1, c)) in enumerate(zip(ys, rows)):
        for v, yy, color, worst, who in (
                (b1, y + h / 2 + 0.01, BLUE, i == worst_b1, "B1"),
                (c, y - h / 2 - 0.01, ORANGE, i == worst_c, "C")):
            ax.barh(yy, v, height=h, color=color, zorder=2,
                    edgecolor="white", linewidth=1.5)
            text = f"{v:+.1f}%" + (f"  ← {who} 최악" if worst else "")
            ax.annotate(text, (v, yy), xytext=(6 if v >= 0 else -6, 0),
                        textcoords="offset points", va="center",
                        ha="left" if v >= 0 else "right",
                        fontsize=17 if worst else 13,
                        fontweight=600 if worst else "normal", color=INK)
    ax.axvline(0, color=INK, linewidth=1.6, zorder=3)
    ax.set_xticks([-100, -50, 0, 50, 100, 150, 200])
    ax.set_yticks(ys, [n for _, n, _, _ in rows], fontsize=15, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(-140, 245)
    ax.set_ylim(-0.7, len(rows) - 0.3)
    ax.set_xlabel("B0(일반 깨우기) 대비 변화 (%)    ← 빨라짐  |  느려짐 →",
                  fontsize=20)
    grid(ax, "x")
    ax.spines["left"].set_visible(False)

    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=BLUE, label=NAME["B1"]),
                        Patch(color=ORANGE, label=NAME["C"])],
               loc="upper left", bbox_to_anchor=(0.37, 0.905), ncol=2,
               fontsize=19)
    fig.suptitle("잃지 않는 것: B1이 지는 곳에서 C는 B0와 거의 같다",
                 x=0.02, y=0.965, ha="left", fontsize=30, fontweight=600)
    source(fig, f"results/{FINAL}* 15개 (filter-modes, -prelim-x86 제외, #127), "
           "10회 중앙값 기준 (해당 조건 ÷ B0 − 1)")
    save(fig, "g3-no-loss")


# ---------------------------------------------------------------- 그래프 4

def g4():
    case = "w4-h0-wk100"
    fig = new_fig()
    ax = fig.add_axes([0.1, 0.12, 0.86, 0.7])
    conds = ["B0", "B1", "C"]
    st = [notify(case, c) for c in conds]
    meds = [s[0] for s in st]
    ax.bar(range(3), meds, color=[COLOR[c] for c in conds], width=0.55,
           edgecolor="white", linewidth=2, zorder=2)
    ax.errorbar(range(3), meds, yerr=[[m - s[1] for m, s in zip(meds, st)],
                                      [s[2] - m for m, s in zip(meds, st)]],
                fmt="none", ecolor=INK, elinewidth=1.6, zorder=3)
    b0 = meds[0]
    for i, (m, s) in enumerate(zip(meds, st)):
        extra = "" if i == 0 else f"\nB0의 {m / b0:.2f}배"
        ax.annotate(f"{m:.1f} µs{extra}", (i, s[2]), xytext=(0, 8),
                    textcoords="offset points", ha="center", fontsize=22,
                    linespacing=1.2)
    ax.set_xticks(range(3), [NAME[c] for c in conds], fontsize=22, color=INK)
    ax.set_ylim(0, max(s[2] for s in st) * 1.25)
    ax.set_ylabel("알림 왕복 1회 (µs)")
    grid(ax)
    fig.suptitle("작업자 4명이 시스템 호출 사이에 100µs씩 계산할 때",
                 x=0.1, y=0.95, ha="left", fontsize=30, fontweight=600)
    fig.text(0.1, 0.875, "항상 직통은 작업자가 감독 CPU 하나에 몰려 2.6배 느려지고, C는 이를 피한다",
             fontsize=21, color=INK2)
    source(fig, f"results/{FINAL}{case} (#127), 막대 = 10회 중앙값, 선 = 최소~최대")
    save(fig, "g4-b1-loss")


# ---------------------------------------------------------------- 그래프 5 (syd 추적)

SYD_TRACE = "2026-12-05_syd-tar-trace"


def trace_metrics(cond):
    """results/<SYD_TRACE>/bench.csv에서 한 조건의 notify_timing.sh 지표 -> {지표: 값}

    추적은 조건마다 1회라 회차가 하나다. 여러 회차면 중앙값을 쓴다.
    """
    d = read(SYD_TRACE)
    if cond not in d:
        return None
    return {k: statistics.median(v) for k, v in d[cond].items()}


def choice_split(m, d):
    """방향 d("post" 또는 "reply")의 깨우기를 칸으로 나눈다 (모두 %).

    추적 지표는 방향별 합계라, 적격인데 일반으로 간 몫을 상태로 나누려면
    모든 깨우기가 적격이어야 한다(그러면 상태 비율이 곧 적격 깨우기의 비율).
    기록되는 상태는 결정 뒤의 상태이고, OFF·BACKOFF에서는 일반으로 깨운다.
    """
    sync, elig = m[f"sync_{d}_pct"], m[f"elig_{d}_pct"]
    rest = max(elig - sync, 0.0)
    if elig >= 99.95:
        hold = sum(m.get(f"state_{d}_{s}_pct", 0) for s in ("none", "off", "backoff"))
        hold = min(hold, rest)
        return {"sync": sync, "hold": hold, "explore": rest - hold,
                "inelig": 100 - elig}
    return {"sync": sync, "mixed": rest, "inelig": 100 - elig}


SEG = [("sync", "직통", ORANGE, None),
       ("hold", "상태 기계 보류 (OFF·BACKOFF)", "#5c5c5c", None),
       ("explore", "탐색용 일반 깨우기", "#f8b48f", None),
       ("mixed", "보류 또는 탐색 (나눌 수 없음)", "#9a9a9a", "//"),
       ("inelig", "조건 탈락 (적격 아님)", "#d6d6d6", None)]


def g5():
    loads = [("C-h0", "CPU 부하 0"), ("C-h4", "CPU 부하 4개")]
    if not os.path.exists(os.path.join(RESULTS, SYD_TRACE, "bench.csv")):
        print(f"g5 건너뜀: results/{SYD_TRACE}/bench.csv가 없습니다")
        return
    metrics = {c: trace_metrics(c) for c, _ in loads}
    if any(m is None for m in metrics.values()):
        print(f"g5 건너뜀: results/{SYD_TRACE}/bench.csv에 C-h0, C-h4 조건이 없습니다")
        return
    fig = new_fig()
    ax = fig.add_axes([0.08, 0.17, 0.52, 0.64])
    xs, ticks, used = [], [], set()
    pos = 0
    for k, (cond, load) in enumerate(loads):
        m = metrics[cond]
        for d, dname in (("post", "방향 ①\n요청 → 감독"),
                         ("reply", "방향 ②\n응답 → 작업자")):
            split = choice_split(m, d)
            bottom = 0.0
            for key, label, color, hatch in SEG:
                v = split.get(key)
                if v is None:
                    continue
                used.add(key)
                ax.bar(pos, v, bottom=bottom, width=0.7, color=color,
                       hatch=hatch, edgecolor="white", linewidth=2, zorder=2)
                if v >= 5:
                    dark = color in ("#5c5c5c",)
                    ax.text(pos, bottom + v / 2, f"{v:.1f}%", ha="center",
                            va="center", fontsize=18,
                            color="white" if dark else INK, zorder=3)
                bottom += v
            xs.append(pos)
            ticks.append(dname)
            pos += 1
        pos += 0.6
        ax.text((xs[-1] + xs[-2]) / 2, 102, load, ha="center", va="bottom",
                fontsize=21, fontweight=600, color=INK)
    ax.set_xticks(xs, ticks, fontsize=17, color=INK)
    ax.set_ylim(0, 100)
    ax.set_ylabel("C의 깨우기 중 비율 (%)")
    ax.spines["left"].set_visible(True)
    grid(ax)

    from matplotlib.patches import Patch
    handles = [Patch(facecolor=c, hatch=h, edgecolor="white", label=l)
               for key, l, c, h in SEG if key in used][::-1]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(1.03, 1.0),
              fontsize=17, handlelength=2.2, handleheight=1.4)
    m0, m4 = metrics["C-h0"], metrics["C-h4"]
    notes = [
        "부하 0",
        f"· 방향 ② 직통 {m0['sync_reply_pct']:.1f}% (상태 ON {m0['state_reply_on_pct']:.1f}%)",
        f"· 방향 ① 탈락은 대부분 E1:",
        f"  감독이 RECV에서 자고 있지 않음 {m0['fail_post_e1_pct']:.1f}%",
        "",
        "부하 4개",
        f"· 방향 ②가 BACKOFF {m4['state_reply_backoff_pct']:.1f}%로 물러남",
        "  (알려진 한계 ①과 같은 원인)",
    ]
    fig.text(0.64, 0.4, "\n".join(notes), fontsize=17, color=INK,
             va="top", linespacing=1.45)
    fig.suptitle("커널이 고른 것: 실제 샌드박스 syd(tar)에서 C의 선택",
                 x=0.08, y=0.965, ha="left", fontsize=30, fontweight=600)
    source(fig, f"results/{SYD_TRACE}/bench.csv의 C-h0, C-h4 (notify_timing.sh, PR #130). "
           "빗금 칸: 적격 비율이 100%가 아니면 보류와 탐색을 나눌 수 없어 합쳐 그림")
    save(fig, "g5-choice")


# ---------------------------------------------------------------- 그래프 6 (syd)

G6_CASES = [("syd-tar-h0", "tar\n부하 0"), ("syd-tar-h2", "tar\n부하 2개"),
            ("syd-tar-h4", "tar\n부하 4개"), ("syd-find-h0", "find\n부하 0"),
            ("syd-find-h2", "find\n부하 2개")]
G6_START = ("syd-true-h0", "syd 시작만\n(true)")
SYD_DATE = "2026-12-05_"


def g6():
    names = [c for c, _ in G6_CASES] + [G6_START[0]]
    if not all(os.path.isdir(os.path.join(RESULTS, SYD_DATE + n)) for n in names):
        print("g6 건너뜀: results/2026-12-05_syd-* 폴더가 없습니다 (PR #130)")
        return
    data = {n: read(SYD_DATE + n) for n in names}

    def get(case, cond):
        return stat(data[case][cond]["elapsed_ms"])

    fig = new_fig()
    ax = fig.add_axes([0.08, 0.16, 0.9, 0.68])
    cases = [c for c, _ in G6_CASES]
    grouped_bars(ax, cases, ["B0", "B1", "C"], get,
                 label_fn=lambda k, c, m: f"{m:.0f}", label_size=16)
    # 시작만은 오른쪽에 따로 한 묶음
    sx = len(cases) + 0.5
    n = 3
    for j, cond in enumerate(["B0", "B1", "C"]):
        med, lo, hi = get(G6_START[0], cond)
        x = sx + (j - (n - 1) / 2) * 0.28
        ax.bar(x, med, width=0.26, color=COLOR[cond], edgecolor="white",
               linewidth=2, zorder=2)
        ax.errorbar([x], [med], yerr=[[med - lo], [hi - med]], fmt="none",
                    ecolor=INK, elinewidth=1.4, zorder=3)
        ax.annotate(f"{med:.0f}", (x, hi), xytext=(0, 6),
                    textcoords="offset points", ha="center", fontsize=16)
    ax.axvline(len(cases) - 0.25, color=INK2, linestyle=":", linewidth=1.5)
    ax.set_xticks(list(range(len(cases))) + [sx],
                  [n for _, n in G6_CASES] + [G6_START[1]])
    ax.set_xlim(-0.6, sx + 0.6)
    ax.set_ylim(0, 1050)
    ax.set_ylabel("걸린 시간 (ms)")
    grid(ax)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=COLOR[c], label=NAME[c])
                       for c in ("B0", "B1", "C")],
              loc="upper center", ncol=3, bbox_to_anchor=(0.45, 1.12))
    fig.suptitle("실제 샌드박스 syd: 작업 하나가 끝날 때까지 걸린 시간",
                 x=0.08, y=0.965, ha="left", fontsize=30, fontweight=600)
    source(fig, "results/2026-12-05_syd-{tar,find}-h*, syd-true-h0 (PR #130), "
           "막대 = 10회 중앙값, 선 = 최소~최대. 시작만은 syd를 띄우고 바로 끝낸 시간(따로 비교)")
    save(fig, "g6-syd")


# ---------------------------------------------------------------- 그래프 7

G7_CASES = [("conc-w1", "작업자\n1명"), ("conc-w2", "작업자\n2명"),
            ("conc-w4", "작업자\n4명"),
            ("w1-h1-s100", "한계 ①\n작업자 1명\n바쁜 감독"),
            ("wp-h1-s30", "한계 ②\n작업자 고정\n감독 일 30")]


def g7():
    fig = new_fig()
    cases = [c for c, _ in G7_CASES]
    panels = [("aarch64 (UTM, 4 vCPU) — 정식", "", 0.5, 400),
              ("x86_64 (VirtualBox, 3 vCPU) — 예비", "-prelim-x86", 3, 3000)]
    for k, (title, suf, lo, hi) in enumerate(panels):
        ax = fig.add_axes([0.07 + k * 0.48, 0.2, 0.43, 0.6])
        grouped_bars(ax, cases, ["B0", "B1", "C"],
                     lambda c, cond, s=suf: notify(c, cond, s),
                     width=0.27, label_size=12)
        ax.set_xticklabels([n for _, n in G7_CASES], fontsize=15)
        log_axis(ax, lo, hi)
        ax.set_title(title, loc="left", fontsize=22)
        if k == 0:
            ax.set_ylabel("알림 왕복 1회 (µs, 로그 축)")
        grid(ax)
    fig.axes[0].legend(loc="upper left", ncol=3, bbox_to_anchor=(0, 1.2),
                       fontsize=18)
    fig.suptitle("x86에서도 같은가", x=0.07, y=0.965, ha="left", fontsize=30,
                 fontweight=600)
    fig.text(0.07, 0.03 + 0.02, "두 VM은 환경이 달라 숫자끼리 비교하지 않는다. x86 B0는 회차 차이가 크다 (선 = 최소~최대).",
             fontsize=15, color=INK2)
    source(fig, f"results/{FINAL}<경우> (#127), {FINAL}<경우>-prelim-x86 (#118), 10회 중앙값")
    save(fig, "g7-x86")


# ---------------------------------------------------------------- 그래프 8

def g8():
    fig = new_fig()
    # 왼쪽: 한계 ①
    ax = fig.add_axes([0.07, 0.14, 0.38, 0.66])
    case = "w1-h1-s100"
    conds = ["B0", "B1", "C"]
    st = [notify(case, c) for c in conds]
    meds = [s[0] for s in st]
    ax.bar(range(3), meds, color=[COLOR[c] for c in conds], width=0.6,
           edgecolor="white", linewidth=2, zorder=2)
    ax.errorbar(range(3), meds, yerr=[[m - s[1] for m, s in zip(meds, st)],
                                      [s[2] - m for m, s in zip(meds, st)]],
                fmt="none", ecolor=INK, elinewidth=1.4, zorder=3)
    for i, (m, s) in enumerate(zip(meds, st)):
        ax.annotate(f"{m:.1f}", (i, s[2]), xytext=(0, 6),
                    textcoords="offset points", ha="center", fontsize=19)
    share = (meds[0] - meds[2]) / (meds[0] - meds[1]) * 100
    ax.set_xticks(range(3), conds, fontsize=21, color=INK)
    ax.set_ylim(0, max(s[2] for s in st) * 1.18)
    ax.set_ylabel("알림 왕복 1회 (µs)")
    ax.set_title("① 작업자 1명, 감독 CPU 바쁨, 감독 일 100µs", loc="left",
                 fontsize=21)
    ax.text(0.5, -0.13, f"C는 B1 이득의 {share:.0f}%만 얻는다 (B0보다 느리지는 않음)",
            transform=ax.transAxes, ha="center", fontsize=18, color=INK)
    grid(ax)

    # 오른쪽: 한계 ② 10회 점
    bx = fig.add_axes([0.57, 0.14, 0.4, 0.66])
    d = read(FINAL + "wp-h1-s30")
    for i, c in enumerate(conds):
        vals = d[c]["usecs_per_op"]  # 회차 순서 그대로
        # 같은 값이 겹치지 않게 회차마다 고정된 가로 위치 (무작위 아님)
        offs = [-0.15, 0.1, -0.05, 0.18, -0.18, 0.02, 0.14, -0.1, 0.06, -0.02]
        jit = [offs[k % len(offs)] for k in range(len(vals))]
        bx.scatter([i + j for j in jit], vals, s=140, color=COLOR[c],
                   edgecolor="white", linewidth=2, zorder=3)
        med = statistics.median(vals)
        bx.plot([i - 0.28, i + 0.28], [med, med], color=INK, linewidth=2.2,
                zorder=4)
        bx.annotate(f"중앙값 {med:.1f}", (i + 0.3, med), xytext=(4, 0),
                    textcoords="offset points", va="center", fontsize=15,
                    color=INK)
    cv = d["C"]["usecs_per_op"]
    b1_lo = min(d["B1"]["usecs_per_op"])
    slow = sum(1 for v in cv if v >= b1_lo)  # B1 회차 범위에 든 C 회차
    bx.set_xticks(range(3), conds, fontsize=21, color=INK)
    bx.set_xlim(-0.5, 2.9)
    bx.set_ylabel("알림 왕복 1회 (µs), 점 = 회차")
    bx.set_title("② 작업자 고정, 감독 CPU 바쁨, 감독 일 30µs", loc="left",
                 fontsize=21)
    bx.text(0.5, -0.13, f"C가 회차마다 갈린다: 10회 중 {slow}회가 B1 수준(약 66µs)",
            transform=bx.transAxes, ha="center", fontsize=18, color=INK)
    grid(bx)

    fig.suptitle("알려진 한계 두 개", x=0.07, y=0.95, ha="left", fontsize=30,
                 fontweight=600)
    source(fig, f"results/{FINAL}w1-h1-s100, {FINAL}wp-h1-s30 (#127), 왼쪽 막대 = 10회 중앙값, 선 = 최소~최대")
    save(fig, "g8-limits")


# ---------------------------------------------------------------- 실행

ALL = {"g1": g1, "g2": g2, "g3": g3, "g4": g4, "g5": g5, "g6": g6, "g7": g7,
       "g8": g8}


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("which", nargs="*", help="g1~g8 중 고를 것 (기본: 모두)")
    args = ap.parse_args()
    setup_fonts()
    for name in args.which or list(ALL):
        if name not in ALL:
            sys.exit(f"모르는 그래프: {name}")
        ALL[name]()


if __name__ == "__main__":
    main()
