"""디자인 원칙 글의 그림. 예시 팝업의 배치 값은 popup.html과 같습니다. 실행: python3 figs.py"""
import os

import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

for p in ["C:/Windows/Fonts/NotoSansKR-Regular.ttf", "C:/Windows/Fonts/NotoSansKR-Bold.ttf"]:
    if os.path.exists(p):
        fm.fontManager.addfont(p)
installed = {f.name for f in fm.fontManager.ttflist}
plt.rcParams["font.family"] = [f for f in ["Noto Sans KR", "Noto Sans CJK KR", "Noto Sans CJK JP", "Malgun Gothic"]
                               if f in installed]

OUT = "fig"
os.makedirs(OUT, exist_ok=True)
BG, INK, SUB = "#eceef1", "#2b2f36", "#5d6470"
PANEL, SOFT, WHITE, ACCENT, GUIDE = "#262a36", "#b9bfcc", "#ffffff", "#f2b04a", "#6fb1ff"
DIM, EDGE = "#8b91a0", "#5b6172"

ROWS = ["폭풍의 장검", "전설 등급 한손검", "공격력", "치명타 확률", "공격 속도", "적중 시 번개가 튕깁니다.", "버튼"]
VALUES = {2: "128", 3: "12%", 4: "1.4"}
BEFORE = [46, 8, 30, 4, 64, 26, 18]  # 테두리 여백 5px을 뺀 줄별 시작 위치(px)
AFTER = [0] * 7
PAD_BEFORE, PAD_AFTER = 5, 24


def canvas(w, h, title):
    fig = plt.figure(figsize=(w / 100, h / 100), facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.axis("off")
    ax.text(50, 52, title, fontsize=17, weight="bold", color=INK, va="center")
    return fig, ax


def box(ax, x, y, w, h, fc, ec="none", r=8, lw=1.2, z=1):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, zorder=z))


def text(ax, x, y, s, size=12, color=INK, ha="left", weight="normal", back=None):
    bbox = dict(facecolor=back, edgecolor="none", pad=3) if back else None  # 점선이 글자를 가리지 않게 한다
    ax.text(x, y, s, fontsize=size, color=color, ha=ha, va="center", weight=weight, zorder=5, bbox=bbox)


def save(fig, name):
    fig.savefig(f"{OUT}/{name}", dpi=150, facecolor=BG)
    plt.close(fig)


n0, n1 = len(set(BEFORE)), len(set(AFTER))
print(f"시작선: {n0}개 → {n1}개")

# 1. 시작선
fig, ax = canvas(1200, 640, f"시작선을 {n0}개에서 {n1}개로 줄이면 위에서 아래로 읽힌다")
for x0, label, starts, pad in ((50, f"정렬 전: 시작선 {n0}개", BEFORE, PAD_BEFORE), (630, f"정렬 후: 시작선 {n1}개", AFTER, PAD_AFTER)):
    text(ax, x0, 108, label, 14, INK, weight="bold")
    k = 1.55  # 그림에서 보기 쉽게 확대한 배율
    box(ax, x0, 135, 520, 455, PANEL, r=14)
    for sx in sorted(set(starts)):
        gx = x0 + (pad + sx) * k
        ax.plot([gx, gx], [147, 578], color=GUIDE, lw=1.1, ls=(0, (4, 3)), alpha=.55, zorder=2)
    for i, (row, sx) in enumerate(zip(ROWS, starts)):
        y, tx = 180 + i * 60, x0 + (pad + sx) * k + 8
        if row == "버튼":
            ax.plot([tx - 8] * 2, [y - 18, y + 18], color=GUIDE, lw=3.2, zorder=6)
            for j, b in enumerate(("분해", "강화", "장착")):
                box(ax, tx + j * 112, y - 19, 104, 38, PANEL, EDGE, z=3)
                text(ax, tx + j * 112 + 52, y, b, 13, SOFT, "center")
            continue
        ax.plot([tx - 8] * 2, [y - 18, y + 18], color=GUIDE, lw=3.2, zorder=6)
        text(ax, tx, y, row, 14, WHITE, back=PANEL)
        if i in VALUES:
            text(ax, x0 + 480 if starts is AFTER else tx + 118, y, VALUES[i], 14, SOFT, "right" if starts is AFTER else "left")
save(fig, "01_start_lines.png")

# 2. 여백
SCALE = [4, 8, 12, 16, 24, 32]
fig, ax = canvas(1200, 520, "간격은 4의 배수 몇 개만 정해 두고 골라 쓴다")
for i, v in enumerate(SCALE):
    x = 60 + i * 185
    s = v * 4  # 4배 확대
    box(ax, x, 270 - s, s, s, ACCENT if v in (8, 24) else "#aab1be", r=2)
    text(ax, x, 305, f"{v}px", 16, INK, weight="bold")
for x, v, s in ((60 + 185, 8, "그룹 안 간격"), (60 + 185 * 4, 24, "그룹 사이, 테두리 여백")):
    text(ax, x, 338, s, 12, SUB)
text(ax, 60, 430, "네모는 실제 크기의 4배입니다. 노란색은 이 글의 예시 팝업에서 쓴 값입니다.", 12, SUB)
save(fig, "02_spacing_scale.png")

# 3. 반복
fig, ax = canvas(1200, 430, "같은 종류의 정보는 같은 모양이어야 한 묶음으로 보인다")
for x0, label, same in ((50, "줄마다 다른 스타일", False), (630, "하나의 스타일을 반복", True)):
    text(ax, x0, 108, label, 14, INK, weight="bold")
    box(ax, x0, 135, 520, 245, PANEL, r=14)
    for i, (n, v) in enumerate((("공격력", "128"), ("치명타 확률", "12%"), ("공격 속도", "1.4"))):
        y = 190 + i * 68
        if same or i == 0:
            text(ax, x0 + 36, y, n, 15, SOFT)
            text(ax, x0 + 484, y, v, 15, WHITE, "right", "bold")
        elif i == 1:
            box(ax, x0 + 26, y - 26, 468, 52, PANEL, EDGE, r=24, z=2)
            text(ax, x0 + 50, y, n, 20, ACCENT, weight="bold")
            text(ax, x0 + 470, y, v, 13, SOFT, "right")
        else:
            text(ax, x0 + 260, y, f"[ {n} : {v} ]", 12, "#8fd0a5", "center")
save(fig, "03_repetition.png")

# 4. 강조의 한계
fig, ax = canvas(1200, 400, "네 개를 모두 강조하면 아무것도 강조되지 않는다")
for x0, label, only in ((50, "강조 버튼 4개", None), (630, "강조 버튼 1개", 3)):
    text(ax, x0, 108, label, 14, INK, weight="bold")
    box(ax, x0, 135, 520, 215, PANEL, r=14)
    for i, b in enumerate(("분해", "강화", "잠금", "장착")):
        x, y = x0 + 28 + (i % 2) * 238, 160 + (i // 2) * 88
        on = only is None or i == only
        box(ax, x, y, 226, 72, ACCENT if on else PANEL, ACCENT if on else EDGE, r=12, z=2)
        text(ax, x + 113, y + 36, b, 16, "#1b1404" if on else SOFT, "center", "bold" if on else "normal")
save(fig, "04_one_accent.png")
