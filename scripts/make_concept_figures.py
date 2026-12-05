#!/usr/bin/env python3
"""발표용 개념 그림 7개를 SVG로 만들고 PNG로도 바꾼다.

사용법 (저장소 맨 위에서):
    python3 scripts/make_concept_figures.py          # 모두
    python3 scripts/make_concept_figures.py f3 f5    # 고른 그림만

결과: docs/figures/fN-이름.svg (편집 가능한 원본), fN-이름.png (1920px).
SVG는 Inkscape, Figma, 브라우저에서 열어 글자·상자를 그대로 고칠 수 있다.
PNG 변환에는 rsvg-convert(librsvg2-bin)가 필요하고, 없으면 SVG만 만든다.

색: 우리가 바꾼 부분 = 주황(#f47230), 나머지 = 회색. 그래프와 같은 색 규칙.
"""

import os
import shutil
import subprocess
import sys
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "figures")

W, H = 1600, 900
FONT = "NanumGothic, 'Noto Sans CJK KR', 'Apple SD Gothic Neo', sans-serif"
INK, INK2 = "#191919", "#5c5c5c"
ORANGE, ORANGE_BG = "#f47230", "#fde6d9"
GRAY, GRAY_BG, LINE = "#858585", "#f2f2f2", "#9a9a9a"
BLUE = "#257de0"


class SVG:
    def __init__(self, title, subtitle=None):
        self.parts = []
        self.text(60, 78, title, size=44, weight=700)
        if subtitle:
            self.text(60, 122, subtitle, size=24, color=INK2)

    # ---- 기본 도형
    def text(self, x, y, s, size=26, color=INK, weight=400, anchor="start",
             lh=1.3):
        lines = s.split("\n")
        tsp = "".join(
            f'<tspan x="{x}" dy="{0 if i == 0 else size * lh:.1f}">{escape(t)}</tspan>'
            for i, t in enumerate(lines))
        self.parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{tsp}</text>')

    def rect(self, x, y, w, h, fill=GRAY_BG, stroke=GRAY, sw=2, r=14,
             dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def box(self, x, y, w, h, s, ours=False, size=26, weight=400, fill=None,
            stroke=None, color=INK, dash=None):
        self.rect(x, y, w, h, fill=fill or (ORANGE_BG if ours else GRAY_BG),
                  stroke=stroke or (ORANGE if ours else GRAY),
                  sw=3 if ours else 2, dash=dash)
        n = s.count("\n") + 1
        top = y + h / 2 - (n - 1) * size * 1.3 / 2 + size * 0.35
        self.text(x + w / 2, top, s, size=size, anchor="middle", color=color,
                  weight=weight)

    def pill(self, x, y, s, size=22, fill=ORANGE, color="white"):
        w = len(s) * size * 0.78 + 28
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{size + 16}" '
            f'rx="{(size + 16) / 2}" fill="{fill}"/>')
        self.text(x + w / 2, y + size + 2, s, size=size, color=color,
                  weight=700, anchor="middle")
        return w

    def line(self, pts, color=LINE, sw=3, arrow=True, dash=None):
        d = " ".join(f"{'M' if i == 0 else 'L'}{x},{y}"
                     for i, (x, y) in enumerate(pts))
        mk = ' marker-end="url(#ah-%s)"' % color.strip("#") if arrow else ""
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linejoin="round"{mk}{ds}/>')

    def curve(self, d, color=LINE, sw=3, arrow=True, dash=None):
        mk = ' marker-end="url(#ah-%s)"' % color.strip("#") if arrow else ""
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<path d="{d}" fill="none" stroke="{color}" '
                          f'stroke-width="{sw}"{mk}{ds}/>')

    def raw(self, s):
        self.parts.append(s)

    def save(self, name):
        markers = "".join(
            f'<marker id="ah-{c.strip("#")}" viewBox="0 0 10 10" refX="9" '
            f'refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
            for c in (LINE, ORANGE, INK, GRAY, BLUE))
        hatch = ('<pattern id="hatch" width="12" height="12" patternUnits="userSpaceOnUse" '
                 'patternTransform="rotate(45)"><rect width="12" height="12" fill="#ececec"/>'
                 '<line x1="0" y1="0" x2="0" y2="12" stroke="#d2d2d2" stroke-width="4"/></pattern>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
               f'viewBox="0 0 {W} {H}" font-family="{FONT}">'
               f'<defs>{markers}{hatch}</defs>'
               f'<rect width="{W}" height="{H}" fill="white"/>'
               + "\n".join(self.parts) + "</svg>\n")
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, name + ".svg")
        with open(path, "w") as f:
            f.write(svg)
        conv = shutil.which("rsvg-convert")
        if conv:
            subprocess.run([conv, "-w", "1920", "-b", "white", "-o",
                            os.path.join(OUT, name + ".png"), path], check=True)
        print("저장:", os.path.relpath(path, ROOT), "(+ png)" if conv else "")


# ---------------------------------------------------------------- 그림 1

def f1():
    g = SVG("seccomp의 두 검사 경로",
            "시스템 호출마다 커널의 BPF 필터가 결과를 정한다. 우리가 고친 곳은 주황")
    g.box(50, 400, 250, 130, "프로그램\n(작업자)", size=30, weight=700)
    g.rect(385, 170, 755, 680, fill="#fafafa", stroke=LINE, dash="10 8", r=20)
    g.text(410, 215, "커널", size=30, weight=700, color=INK2)
    g.box(430, 400, 250, 130, "seccomp\nBPF 필터", size=30, weight=700)
    g.line([(300, 465), (422, 465)], color=INK)
    g.text(300, 440, "시스템 호출", size=19, color=INK2)

    g.box(790, 230, 330, 110, "허용 → 그대로 실행", size=26)
    g.box(790, 410, 330, 110, "거부 → 에러 반환", size=26, ours=True)
    g.box(790, 610, 330, 150, "알림 → 작업자는 멈추고\n감독 프로그램에 전달", size=24,
          ours=True)
    for y in (285, 465, 685):
        g.line([(680, 465), (730, 465), (730, y), (782, y)], color=GRAY)
    g.pill(805, 365, "개선 1: 거부 캐시")
    g.pill(805, 565, "개선 2: 자동 직통")

    g.box(1240, 590, 320, 200, "감독 프로그램\n(커널 밖 별도 프로세스,\n예: syd)\n판단해서 응답", size=24,
          weight=400)
    g.line([(1120, 660), (1232, 660)], color=INK)
    g.text(1186, 645, "알림", size=19, anchor="middle", color=INK2)
    g.line([(1240, 720), (1128, 720)], color=INK)
    g.text(1190, 752, "응답", size=19, anchor="middle", color=INK2)
    g.text(1240, 830, "응답을 받으면 작업자가 다시 깨어난다", size=19, color=INK2)
    g.save("f1-paths")


# ---------------------------------------------------------------- 그림 2

def f2():
    g = SVG("거부 캐시 동작",
            "결과가 시스템 호출 번호만으로 정해지면, 필터를 돌리지 않고 표에서 바로 답한다")
    # 위: 붙일 때
    g.text(60, 200, "① 필터를 붙일 때 (한 번만)", size=28, weight=700)
    g.box(60, 230, 230, 110, "필터", size=26)
    g.box(360, 230, 360, 110, "번호마다 필터를\n흉내 실행", size=24)
    g.box(790, 230, 320, 110, "번호만으로\n결과가 정해지나?", size=24)
    g.line([(290, 285), (352, 285)], color=INK)
    g.line([(720, 285), (782, 285)], color=INK)
    g.box(1210, 175, 330, 70, "허용이면 → 허용 표", size=22)
    g.box(1210, 255, 330, 70, "거부면 → 거부 표 (추가)", size=22, ours=True)
    g.box(1210, 335, 330, 70, "인자에 따라 다르면 → 안 적음", size=20)
    for y in (210, 290, 370):
        g.line([(1110, 285), (1160, 285), (1160, y), (1202, y)], color=GRAY)
    g.text(1375, 160, "현재 리눅스에는 허용 표만 있다", size=19, color=INK2,
           anchor="middle")

    # 아래: 호출마다
    g.text(60, 495, "② 시스템 호출마다", size=28, weight=700)
    g.box(60, 535, 230, 110, "시스템 호출\n번호", size=24)
    g.box(360, 535, 280, 110, "허용 표에\n있나?", size=24)
    g.box(760, 535, 280, 110, "거부 표에\n있나?", size=24, ours=True)
    g.box(1160, 535, 380, 110, "필터 전체 실행 (원래대로)", size=24)
    g.line([(290, 590), (352, 590)], color=INK)
    g.line([(640, 590), (752, 590)], color=INK)
    g.text(696, 575, "없음", size=20, anchor="middle", color=INK2)
    g.line([(1040, 590), (1152, 590)], color=INK)
    g.text(1096, 575, "없음", size=20, anchor="middle", color=INK2)
    g.box(360, 715, 280, 90, "허용\n(필터 안 돌림)", size=22)
    g.box(760, 715, 280, 90, "거부 반환\n(필터 안 돌림)", size=22, ours=True)
    g.line([(500, 645), (500, 707)], color=INK)
    g.text(515, 685, "있음", size=20, color=INK2)
    g.line([(900, 645), (900, 707)], color=ORANGE)
    g.text(915, 685, "있음", size=20, color=INK2)

    g.text(60, 865, "필터는 붙인 뒤 바뀌지 않으므로 표를 다시 만들 필요가 없다.",
           size=22, color=INK2)
    g.save("f2-deny-cache")


# ---------------------------------------------------------------- 그림 3

def f3():
    g = SVG("알림 왕복과 방향 ①②",
            "작업자가 요청 → 감독이 처리·응답 → 작업자가 이어서 실행. 깨우기는 두 번 일어난다")
    x0 = 230

    def lanes(y, title, rt):
        g.text(60, y - 30, title, size=28, weight=700)
        g.text(1540, y - 30, rt, size=26, weight=700, anchor="end")
        for k, cpu in enumerate(("CPU A", "CPU B")):
            yy = y + k * 110
            g.text(60, yy + 52, cpu, size=24, color=INK2)
            g.line([(x0, yy + 95), (1540, yy + 95)], color="#e0e0e0", sw=2,
                   arrow=False)

    def seg(x, w, y, s, ours=False, worker=True):
        g.box(x, y + 18, w, 66, s, size=22,
              fill="#e4eefb" if worker else GRAY_BG,
              stroke=BLUE if worker else GRAY)

    def wake(x1, x2, y, s, ours):
        color = ORANGE if ours else GRAY
        if ours:
            g.rect(x1, y + 30, x2 - x1, 42, fill=ORANGE_BG, stroke=ORANGE,
                   sw=2, r=8)
        else:
            g.raw(f'<rect x="{x1}" y="{y + 30}" width="{x2 - x1}" height="42" '
                  f'rx="8" fill="url(#hatch)" stroke="{GRAY}" stroke-width="2"/>')
        g.text((x1 + x2) / 2, y + 60, s, size=21, anchor="middle",
               color=INK, weight=700)
        return color

    # 위: 일반 깨우기 (B0)
    ya, yb = 220, 330
    lanes(ya, "일반 깨우기 (B0): 서로 다른 CPU를 깨운다", "왕복 25.8 µs")
    seg(x0, 220, ya, "작업자 실행")
    g.text(x0 + 225, ya + 12, "요청", size=19, color=INK2)
    wake(x0 + 220, x0 + 520, yb, "① 감독 깨움 (다른 CPU)", False)
    g.line([(x0 + 220, ya + 84), (x0 + 220, yb + 30)], color=GRAY, sw=2)
    seg(x0 + 520, 220, yb, "감독 처리", worker=False)
    g.text(x0 + 745, yb + 12, "응답", size=19, color=INK2)
    wake(x0 + 740, x0 + 1040, ya, "② 작업자 깨움 (다른 CPU)", False)
    g.line([(x0 + 740, yb + 18), (x0 + 740, ya + 72)], color=GRAY, sw=2)
    seg(x0 + 1040, 220, ya, "작업자 실행")

    # 아래: 직통
    ya, yb = 560, 670
    lanes(ya, "직통 (B1, 또는 C가 고를 때): 한 CPU에서 이어서 처리", "왕복 1.1 µs")
    seg(x0, 220, ya, "작업자 실행")
    wake(x0 + 220, x0 + 300, ya, "①", True)
    seg(x0 + 300, 220, ya, "감독 처리", worker=False)
    wake(x0 + 520, x0 + 600, ya, "②", True)
    seg(x0 + 600, 220, ya, "작업자 실행")
    g.text(x0 + 830, ya + 60, "← 깨우기 간격이 짧다", size=22, color=ORANGE,
           weight=700)
    g.text(x0 + 300, yb + 58, "(쓰지 않음)", size=22, color=INK2)

    g.text(60, 865, "왕복 시간: 작업자 1명, 고정 없음, 10회 중앙값 (results/2026-12-05_final-conc-w1, C 기준 1.09 µs). "
           "가로 길이는 개념용이며 실제 비율이 아니다.", size=18, color=INK2)
    g.save("f3-roundtrip")


# ---------------------------------------------------------------- 그림 4

def f4():
    g = SVG("적격 조건: 직통 후보인가",
            "깨우기 직전에 커널이 바로 확인할 수 있는 조건만 쓴다 (docs/design/auto-sync-policy-v2.md 4장)")
    cols = [(60, 120, "조건"), (180, 720, "뜻"),
            (900, 320, "방향 ①\n요청 → 감독"), (1220, 320, "방향 ②\n응답 → 작업자")]
    y0, rh = 160, 80
    for x, w, s in cols:
        g.rect(x, y0, w, 90, fill="#e9e9e9", stroke="white", sw=3, r=0)
        g.text(x + w / 2, y0 + 38 if "\n" in s else y0 + 55, s, size=24,
               weight=700, anchor="middle")
    rows = [
        ("E1", "RECV에서 기다리는 감독이 정확히 하나", "판정", None),
        ("E2", "RECV를 기다리는 다른 알림이 없음", "판정", "판정"),
        ("E3", "깨우는 CPU에 다른 일이 없음", "판정", "추적만"),
        ("E4", "감독 처리가 짧음 (평균 50µs 미만)", "판정", "판정"),
        ("E5", "감독이 RECV로 빨리 돌아옴 (평균 50µs 미만)", None, "추적만"),
    ]
    for i, (e, mean, d1, d2) in enumerate(rows):
        y = y0 + 90 + i * rh
        bg = "white" if i % 2 else "#fafafa"
        g.rect(60, y, 1480, rh, fill=bg, stroke="#e6e6e6", sw=1, r=0)
        g.text(120, y + 50, e, size=28, weight=700, anchor="middle")
        g.text(200, y + 50, mean, size=25)
        for x, v in ((1060, d1), (1380, d2)):
            if v == "판정":
                g.pill(x - 52, y + 20, "판정", size=22)
            elif v == "추적만":
                g.pill(x - 64, y + 20, "추적만", size=22, fill="#e2e2e2",
                       color=INK2)
            else:
                g.text(x, y + 50, "—", size=26, anchor="middle", color=INK2)

    yf = y0 + 90 + 5 * rh + 30
    g.rect(60, yf, 720, 120, fill=ORANGE_BG, stroke=ORANGE, sw=3)
    g.text(90, yf + 48, "방향 ① 직통 후보", size=24, weight=700)
    g.text(90, yf + 94, "E1 그리고 E2 그리고 (E3 또는 E4)", size=28, weight=700)
    g.rect(820, yf, 720, 120, fill=ORANGE_BG, stroke=ORANGE, sw=3)
    g.text(850, yf + 48, "방향 ② 직통 후보", size=24, weight=700)
    g.text(850, yf + 94, "E2 또는 E4", size=28, weight=700)
    g.text(60, yf + 150, "E2는 방향 ①에서 \"이번 알림 하나뿐\", 방향 ②에서 \"0개\"를 뜻한다. "
           "E4·E5는 아직 표본이 없으면 통과로 본다.\n"
           "후보가 된 깨우기를 실제로 직통으로 할지는 상태 기계가 정한다(그림 5).",
           size=19, color=INK2)
    g.save("f4-eligibility")


# ---------------------------------------------------------------- 그림 5

def f5():
    g = SVG("상태 기계: 직통이 실제로 빠른지 재 보고 고른다",
            "방향 ①과 ② 각각 따로 돈다. 직통 표본과 일반 표본의 평균을 비교한다")
    B = {"OFF": (100, 360), "PROBE": (610, 200), "ON": (1100, 360),
         "BACKOFF": (610, 570)}
    bw, bh = 320, 150
    desc = {"OFF": "일반 깨우기만", "PROBE": "적격이면 직통,\n직통 표본 16개 모음",
            "ON": "적격이면 직통", "BACKOFF": "일반 깨우기로 쉼"}
    for k, (x, y) in B.items():
        ours = k in ("PROBE", "ON")
        g.rect(x, y, bw, bh, fill=ORANGE_BG if ours else GRAY_BG,
               stroke=ORANGE if ours else GRAY, sw=3 if ours else 2, r=20)
        g.text(x + bw / 2, y + 55, k, size=32, weight=700, anchor="middle")
        g.text(x + bw / 2, y + 98, desc[k], size=22, anchor="middle",
               color=INK2)

    def mid(k, side):
        x, y = B[k]
        return {"l": (x, y + bh / 2), "r": (x + bw, y + bh / 2),
                "t": (x + bw / 2, y), "b": (x + bw / 2, y + bh)}[side]

    # OFF -> PROBE
    (x1, y1), (x2, y2) = mid("OFF", "t"), mid("PROBE", "l")
    g.curve(f"M{x1},{y1 - 4} C{x1},{y2} {x1 + 120},{y2} {x2 - 8},{y2}", color=INK)
    g.text(x1 - 10, y2 - 20, "적격 8번 연속", size=22, weight=700)
    # PROBE -> ON
    (x1, y1), (x2, y2) = mid("PROBE", "r"), mid("ON", "t")
    g.curve(f"M{x1 + 4},{y1} C{x2 - 120},{y1} {x2},{y1} {x2},{y2 - 8}",
            color=ORANGE)
    g.text(x1 + 30, y1 - 20, "16개 모이면 비교: 직통이 빠름", size=22, weight=700)
    # PROBE -> BACKOFF
    (x1, y1), (x2, y2) = mid("PROBE", "b"), mid("BACKOFF", "t")
    g.line([(x1, y1 + 4), (x2, y2 - 8)], color=INK)
    g.text(x1 + 15, (y1 + y2) / 2 + 40, "직통이 안 빠름", size=22, weight=700)
    # ON -> BACKOFF
    (x1, y1), (x2, y2) = mid("ON", "b"), mid("BACKOFF", "r")
    g.curve(f"M{x1},{y1 + 4} C{x1},{y2} {x1 - 120},{y2} {x2 + 8},{y2}", color=INK)
    g.text(x1 - 60, y2 + 50, "재확인에서 안 빠름", size=22, weight=700,
           anchor="middle")
    # ON self loop
    x, y = B["ON"]
    g.curve(f"M{x + bw - 60},{y - 2} C{x + bw - 40},{y - 110} {x + bw + 90},{y - 40} "
            f"{x + bw + 4},{y + 30}", color=ORANGE)
    g.text(x + bw + 18, y + 85, "256번에 한 번\n일반 깨우기로\n재확인", size=20,
           color=INK)
    # BACKOFF -> OFF
    (x1, y1), (x2, y2) = mid("BACKOFF", "l"), mid("OFF", "b")
    g.curve(f"M{x1 - 4},{y1} C{x2 + 120},{y1} {x2},{y1} {x2},{y2 + 8}", color=INK)
    g.text(x2 - 50, y1 + 60, "쉬는 기간 끝\n(64 → 128 → … → 4096번, 두 배씩)", size=20)
    # PROBE/ON -> OFF (부적격)
    # PROBE·ON -> OFF (부적격 8번 연속)
    xo, yo = mid("OFF", "r")
    xp, yp = B["PROBE"]
    g.line([(xp, yp + bh - 25), (xo + 8, yo - 30)], color=GRAY, sw=2.5,
           dash="9 7")
    xn, yn = B["ON"]
    g.line([(xn, yn + bh / 2 + 25), (xo + 8, yo + 25)], color=GRAY, sw=2.5,
           dash="9 7")
    g.text(xo + 30, yo + 62, "부적격 8번 연속", size=20, weight=700, color=INK2)
    g.text(60, 830, "점선: PROBE·ON에서 적격 아닌 깨우기가 8번 연속이면 OFF로. "
           "일반 표본은 OFF·BACKOFF·탐색 때 모은다.", size=19, color=INK2)

    g.text(60, 870, "0010 기본값:  reply_round 1  ·  k_slow 1  ·  warmup 0  ·  explore 256"
           "      (n_on 8 · probe 16 · m_off 8)", size=21, color=INK2)
    g.save("f5-state-machine")


# ---------------------------------------------------------------- 그림 6

PATCHES = [
    ("0001", "임대철", "어디서 느린지 안 보임", "다섯 시점 시각과 추적"),
    ("0002", "이준원", "플래그를 켜야만 직통", "커널이 스스로 고름 (방향 ①)"),
    ("0003", "임대철", "응답 쪽은 그대로", "방향 ② 추가"),
    ("0004", "이준원", "바쁜 CPU면 너무 쉽게 꺼짐", "E3 또는 E4, M_OFF 8"),
    ("0005", "임대철", "왜 안 골랐는지 모름", "추적에 적격·상태"),
    ("0006", "임대철", "감독 CPU 바쁘면 ② 꺼짐", "② E3 또는 E5"),
    ("0007", "임대철", "어느 조건이 깨졌는지 모름", "실패 조건 비트"),
    ("0008", "이준원", "작업자 여럿이면 E2로 꺼짐", "E2 = RECV 대기 수,\n② E2 또는 E4"),
    ("0009", "이준원", "작업자 계산 손해를 못 봄", "왕복 표본\n(응답 → 다음 받음)"),
    ("0010", "이준원", "히스테리시스·워밍업 역효과", "최종 기본값\n(explore 256)"),
]


def f6():
    g = SVG("패치 타임라인: 측정이 막힌 점 → 고친 것",
            "patches/auto-sync 0001~0010. 회색은 시도했다가 채택하지 않은 실험")
    x0, x1, y = 150, 1400, 400
    g.line([(x0 - 40, y), (x1 + 110, y)], color=INK, sw=4)
    step = (x1 - x0) / (len(PATCHES) - 1)
    for i, (num, who, block, fix) in enumerate(PATCHES):
        x = x0 + i * step
        g.raw(f'<circle cx="{x}" cy="{y}" r="15" fill="{ORANGE}" stroke="white" stroke-width="4"/>')
        up = i % 2 == 0
        ty = y - 225 if up else y + 50
        g.line([(x, y - 18 if up else y + 18), (x, ty + 175 if up else ty)],
               color="#cfcfcf", sw=2, arrow=False)
        g.text(x, ty + 30, num, size=26, weight=700, anchor="middle")
        g.text(x, ty + 56, who, size=17, anchor="middle", color=INK2)
        g.text(x, ty + 92, block, size=18, anchor="middle", color=INK2)
        g.text(x, ty + 118, "→ " + fix, size=18, anchor="middle", color=INK,
               weight=700, lh=1.25)

    # 옆가지
    xb = x0 + 9 * step
    g.line([(xb + 140, y), (xb + 140, y + 330), (1310, y + 330)], color=GRAY,
           sw=2, dash="8 6", arrow=False)
    g.box(770, y + 285, 540, 90, "0011 적응형 확인 간격 (채택 안 함)\n이득은 늘지만 진짜 손해를 늦게 알아챔",
          size=19, fill="#f7f7f7", stroke="#bdbdbd", color=INK2, dash="8 6")
    g.box(190, y + 285, 540, 90, "probe-abort (채택 안 함)\n갈림은 줄지만 평균은 그대로, 이득만 깎임",
          size=19, fill="#f7f7f7", stroke="#bdbdbd", color=INK2, dash="8 6")
    g.line([(770, y + 330), (730, y + 330)], color=GRAY, sw=2, dash="8 6",
           arrow=False)
    g.text(xb + 128, y + 250, "0010 뒤 실험", size=17, color=INK2, anchor="end")
    g.text(60, 870, "각 줄은 patches/auto-sync/의 커밋 메시지에서 요약. 0011은 브랜치 feat/116-adapt-explore, "
           "probe-abort는 feat/125-probe-abort에 기록.", size=18, color=INK2)
    g.save("f6-timeline")


# ---------------------------------------------------------------- 그림 7

def f7():
    g = SVG("측정 구성", "모든 숫자는 결과 폴더의 bench.csv에서 바로 읽는다")
    g.box(60, 230, 330, 200, "run_bench.sh\n\n조건 순서를 매 회 섞어\n10회 반복", size=23)
    g.box(60, 170, 330, 50, "*.conds (B0, B1, C …)", size=20, fill="white",
          stroke="#cfcfcf")
    g.box(480, 200, 480, 260, "측정 명령\n\ncpu_contend.sh + notify_concurrent\nfilter_bench.sh (거부 캐시)\nsyd_bench.sh (실제 샌드박스)",
          size=23)
    g.box(1050, 230, 230, 200, "결과 폴더\n\nbench.csv\nsummary.txt", size=23)
    g.line([(390, 330), (472, 330)], color=INK)
    g.line([(960, 330), (1042, 330)], color=INK)

    g.box(480, 560, 800, 150, "notify_timing.sh\n커널 추적 지점으로 방향별 지연과 정책 결정을 모음\n(시간 측정과는 따로 돌림)",
          size=22, dash="8 6")
    g.line([(720, 460), (720, 552)], color=GRAY, dash="6 6")

    g.rect(1330, 170, 230, 540, fill="#fafafa", stroke=LINE, dash="10 8", r=16)
    g.text(1445, 215, "측정 환경", size=24, weight=700, anchor="middle")
    g.box(1350, 245, 190, 170, "aarch64 VM\n4코어 (UTM)\n정식 측정", size=21)
    g.box(1350, 430, 190, 170, "x86 VM\n3코어\n(VirtualBox)\n보조", size=21)
    g.box(1350, 615, 190, 80, "둘 다 커널 6.18\n+ 우리 패치", size=19, ours=True)
    g.text(60, 870, "x86 VM 결과는 폴더 이름에 -prelim-x86을 붙인다. "
           "두 VM의 숫자끼리는 비교하지 않는다.", size=19, color=INK2)
    g.save("f7-setup")


ALL = {"f1": f1, "f2": f2, "f3": f3, "f4": f4, "f5": f5, "f6": f6, "f7": f7}

if __name__ == "__main__":
    names = sys.argv[1:] or list(ALL)
    for n in names:
        if n not in ALL:
            sys.exit(f"모르는 그림: {n}")
        ALL[n]()
