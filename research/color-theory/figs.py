"""색 이론 글의 그림. 색과 수치는 calc.py에서 가져옵니다. 실행: python3 figs.py"""
import os

import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

from calc import BARS, PANEL, contrast, gray, hsl, to_srgb

for p in ["C:/Windows/Fonts/NotoSansKR-Regular.ttf", "C:/Windows/Fonts/NotoSansKR-Bold.ttf"]:
    if os.path.exists(p):
        fm.fontManager.addfont(p)
installed = {f.name for f in fm.fontManager.ttflist}
plt.rcParams["font.family"] = [f for f in ["Noto Sans KR", "Noto Sans CJK KR", "Noto Sans CJK JP", "Malgun Gothic"]
                               if f in installed]

OUT = "fig"
os.makedirs(OUT, exist_ok=True)
BG = "#eceef1"
INK = "#2b2f36"
SUB = "#5d6470"


def c(rgb):
    return tuple(v / 255 for v in rgb)


def canvas(w, h, title):
    fig = plt.figure(figsize=(w, h), facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    ax.text(0.5, h - 0.55, title, fontsize=17, weight="bold", color=INK, va="center")
    return fig, ax


def box(ax, x, y, w, h, fc, r=0.12):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec="none"))


def save(fig, name):
    fig.savefig(f"{OUT}/{name}", dpi=150, facecolor=BG)
    plt.close(fig)


# 1. 흑백 테스트
fig, ax = canvas(12, 6.2, "색상만 다르면 흑백에서 같은 회색이 된다")
for col, (name, label) in enumerate((("A", "A. 색상만 다름"), ("B", "B. 밝기까지 다름"))):
    x = 0.5 + col * 5.6
    ax.text(x, 4.98, label, fontsize=14, color=INK, va="center", weight="bold")
    for row, (is_gray, tag) in enumerate(((False, "컬러"), (True, "흑백"))):
        y = 2.72 - row * 2.3
        box(ax, x, y, 5.4, 2.0, c((gray(PANEL),) * 3 if is_gray else PANEL))
        ax.text(x + 5.2, y + 1.78, tag, fontsize=10, color="#c9ccd4", ha="right", va="center")
        for i, (bar, rgb) in enumerate(BARS[name].items()):
            by = y + 1.24 - i * 0.5
            ax.text(x + 0.25, by + 0.15, bar, fontsize=12, color="#efefef", va="center")
            v = gray(rgb)
            box(ax, x + 0.95, by, 3.4, 0.3, c((v, v, v) if is_gray else rgb), r=0.05)
            if is_gray:
                ax.text(x + 4.5, by + 0.15, f"{v}", fontsize=12, color="#efefef", va="center")
save(fig, "01_grayscale.png")

# 2. 색상, 채도, 명도
fig, ax = canvas(12, 5.2, "색 하나를 세 방향으로 움직인다 (가운데가 기준색)")
rows = (
    ("색상", "종류가 바뀐다", [hsl(250 + d, 65, 58) for d in (-120, -80, -40, 0, 40, 80, 120)]),
    ("채도", "선명함이 바뀐다", [hsl(250, s, 58) for s in (5, 25, 45, 65, 77, 89, 100)]),
    ("명도", "밝기가 바뀐다", [hsl(250, 65, l) for l in (16, 30, 44, 58, 69, 80, 91)]),
)
for r, (name, desc, colors) in enumerate(rows):
    y = 3.2 - r * 1.35
    ax.text(0.5, y + 0.68, name, fontsize=15, weight="bold", color=INK, va="center")
    ax.text(0.5, y + 0.3, desc, fontsize=11, color=SUB, va="center")
    for i, rgb in enumerate(colors):
        x = 2.5 + i * 1.3
        if i == 3:
            box(ax, x - 0.07, y - 0.07, 1.29, 1.14, INK, r=0.16)
        box(ax, x, y, 1.15, 1.0, c(rgb))
save(fig, "02_hsl.png")

# 3. HSL 명도의 한계
fig, ax = canvas(12, 4.6, "HSL 명도는 똑같이 50%인데 대비는 8배 차이 난다")
for i, (name, h) in enumerate((("노랑", 60), ("초록", 120), ("빨강", 0), ("파랑", 240))):
    x = 0.5 + i * 2.8
    rgb = hsl(h, 100, 50)
    box(ax, x, 1.0, 2.6, 2.5, c(PANEL))
    ax.text(x + 1.3, 2.45, "공격력 128", fontsize=18, weight="bold", color=c(rgb), ha="center", va="center")
    ax.text(x + 1.3, 1.55, f"대비 {contrast(rgb, PANEL):.1f}:1", fontsize=13, color="#efefef", ha="center", va="center")
    ax.text(x + 1.3, 0.62, name, fontsize=13, color=INK, ha="center", va="center")
save(fig, "03_hsl_limit.png")

# 4. sRGB와 선형 색 공간
fig, ax = canvas(12, 4.6, "변환 없이 255로 나누면 의도보다 밝고 흐려진다")
want = (239, 159, 39)
got = tuple(to_srgb(v / 255) for v in want)
for i, (label, rgb, sub) in enumerate((("의도한 색", want, "sRGB → 선형 변환을 한 경우"),
                                       ("화면에 나오는 색", got, "255로 나누기만 한 경우"))):
    x = 0.5 + i * 5.6
    box(ax, x, 1.15, 5.4, 2.3, c(rgb))
    ax.text(x + 2.7, 2.5, label, fontsize=17, weight="bold", color="#111111", ha="center", va="center")
    ax.text(x + 2.7, 1.95, "#%02X%02X%02X" % rgb, fontsize=14, color="#111111", ha="center", va="center")
    ax.text(x + 2.7, 0.75, sub, fontsize=12, color=SUB, ha="center", va="center")
save(fig, "04_srgb_linear.png")
