"""Drunken Goddess Reflux 분석 글의 기본 게임 흐름도.

데이터가 없는 개념도입니다. 사용자가 플레이하며 정리한 흐름을 단순화해 그렸고,
상자 위치와 크기는 보기 좋게 정한 값입니다. 게임의 모든 분기를 담지 않았습니다.
실행: python draw_game_flow.py <출력 폴더>
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Polygon

# Noto Sans CJK KR이 없으면 Windows에 깔린 Noto Sans KR 파일을 직접 등록합니다.
_names = {f.name for f in font_manager.fontManager.ttflist}
if "Noto Sans CJK KR" in _names:
    plt.rcParams["font.family"] = "Noto Sans CJK KR"
else:
    for p in ("C:/Windows/Fonts/NotoSansKR-Regular.ttf", "C:/Windows/Fonts/NotoSansKR-Bold.ttf"):
        if Path(p).exists():
            font_manager.fontManager.addfont(p)
    plt.rcParams["font.family"] = "Noto Sans KR"

BG = "#f2f2f2"
BOX = "#ffffff"
EDGE = "#9a9a9a"
TEXT = "#333333"
SUB = "#666666"
ACCENT = "#d6336c"  # 판이 끝나는 곳 (엔딩, 게임 오버)

W, H = 2.2, 1.0


def box(ax, cx, cy, title, body="", hot=False, w=W, h=H):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=BOX, ec=ACCENT if hot else EDGE, lw=2.4 if hot else 1.4))
    if body:
        ax.text(cx, cy + 0.17, title, ha="center", va="center", fontsize=13,
                fontweight="bold", color=ACCENT if hot else TEXT)
        ax.text(cx, cy - 0.22, body, ha="center", va="center", fontsize=9.5, color=SUB)
    else:
        ax.text(cx, cy, title, ha="center", va="center", fontsize=13,
                fontweight="bold", color=ACCENT if hot else TEXT)


def diamond(ax, cx, cy, text, w=2.2, h=1.3):
    ax.add_patch(Polygon([(cx - w / 2, cy), (cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2)],
                         closed=True, fc=BOX, ec=EDGE, lw=1.4))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=11, color=TEXT, linespacing=1.3)


def path(ax, pts, label=None, at=None, ha="center"):
    """pts를 꺾은선으로 잇고 마지막 칸에 화살촉을 답니다."""
    for (x1, y1), (x2, y2) in zip(pts[:-2], pts[1:-1]):
        ax.plot([x1, x2], [y1, y2], color=EDGE, lw=1.6, solid_capstyle="round")
    ax.annotate("", xy=pts[-1], xytext=pts[-2],
                arrowprops=dict(arrowstyle="-|>", lw=1.6, color=EDGE, mutation_scale=15,
                                shrinkA=0, shrinkB=0))
    if label:
        ax.text(*at, label, ha=ha, va="center", fontsize=10, color=SUB,
                bbox=dict(fc=BG, ec="none", pad=1.5))


def draw(out):
    fig, ax = plt.subplots(figsize=(13, 8.4), dpi=150)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 13.6)
    ax.set_ylim(0.2, 8.6)
    ax.axis("off")
    ax.set_title("팜과 한 라운드씩 겨루고, 4라운드를 넘기면 엔딩, 초가 다 떨어지면 게임 오버입니다 (단순화한 흐름도)",
                 fontsize=14, fontweight="bold", color=TEXT, loc="left", pad=10)

    my = 4.5  # 가운데 줄
    A, B, C, D, E = 1.3, 3.9, 6.5, 9.1, 11.8
    box(ax, A, my, "팜과 대결", "라운드 시작 (1\u20134라운드)")
    box(ax, B, my, "술 선택", "고른 술에 따라 카드 획득")
    box(ax, C, my, "카드 사용", "속임수 카드로 확률 조정")
    box(ax, D, my, "마시기", "남은 잔은 팜이 마심")
    diamond(ax, E, my, "누가 먼저\n토했나?")
    for x1, x2 in ((A, B), (B, C), (C, D)):
        path(ax, [(x1 + W / 2, my), (x2 - W / 2, my)])
    path(ax, [(D + W / 2, my), (E - 1.1, my)])

    # 아무도 안 토하면 다음 턴
    ly = 3.55
    path(ax, [(D, my - H / 2), (D, ly), (B, ly), (B, my - H / 2)],
         "아무도 안 토하면 다음 턴", at=((B + D) / 2, ly))

    # 위쪽: 승리
    uy = 6.3
    box(ax, E, uy, "승리", "팜이 먼저 토함")
    path(ax, [(E, my + 0.65), (E, uy - H / 2)])
    F = 8.4
    diamond(ax, F, uy, "4라운드\n였나?")
    path(ax, [(E - W / 2, uy), (F + 1.1, uy)])
    box(ax, F, 7.9, "엔딩", "조건에 따라 특수 엔딩", hot=True)
    path(ax, [(F, uy + 0.65), (F, 7.9 - H / 2)], "예", at=(F + 0.25, 7.05), ha="left")
    path(ax, [(F - 1.1, uy), (A, uy), (A, my + H / 2)], "아니오: 다음 라운드", at=(4.6, uy))

    # 아래쪽: 패배
    dy = 2.4
    box(ax, E, dy, "패배", "내가 먼저 토함")
    path(ax, [(E, my - 0.65), (E, dy + H / 2)])
    G = 8.4
    diamond(ax, G, dy, "초가\n남았나?")
    path(ax, [(E - W / 2, dy), (G + 1.1, dy)])
    T = 4.6
    box(ax, T, dy, "화장실")
    path(ax, [(G - 1.1, dy), (T + W / 2, dy)], "남음", at=((G - 1.1 + T + W / 2) / 2, dy))
    path(ax, [(T - W / 2, dy), (A, dy), (A, my - H / 2)], "같은 라운드 다시", at=(A + 0.1, 3.3), ha="left")
    box(ax, G, 0.85, "게임 오버", "", hot=True)
    path(ax, [(G, dy - 0.65), (G, 0.85 + H / 2)], "0개", at=(G + 0.25, 1.6), ha="left")

    fig.savefig(out / "06_game_flow.png", facecolor=BG, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "fig")
    out.mkdir(parents=True, exist_ok=True)
    draw(out)
