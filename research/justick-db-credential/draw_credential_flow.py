"""[딱대] DB 자격증명 평문 커밋 글의 수정 전/후 구조도.

데이터가 없는 개념도입니다. 상자 위치와 크기는 보기 좋게 정한 값이고 실제 배포 구성의 비율과는 관계없습니다.
실행: python draw_credential_flow.py <출력 폴더>
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams["font.family"] = "Noto Sans CJK KR"

BG = "#f2f2f2"
BOX = "#ffffff"
EDGE = "#9a9a9a"
TEXT = "#333333"
ACCENT = "#e0662b"  # 자격증명이 평문으로 들어 있는 곳


def box(ax, x, y, w, h, title, body, hot=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=BOX, ec=ACCENT if hot else EDGE, lw=2.6 if hot else 1.4))
    ax.text(x + w / 2, y + h - 0.32, title, ha="center", va="top", fontsize=13,
            fontweight="bold", color=ACCENT if hot else TEXT)
    ax.text(x + w / 2, y + h - 0.85, body, ha="center", va="top", fontsize=10.5,
            color=TEXT, family="monospace" if body.startswith(("password", "url", "${", "SPRING", "DB_")) else None,
            linespacing=1.6)


def arrow(ax, x1, y1, x2, y2, label, hot=False):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=1.8, color=ACCENT if hot else EDGE,
                                mutation_scale=16))
    ax.text((x1 + x2) / 2 - 0.1, (y1 + y2) / 2 + (0.42 if y2 >= y1 else -0.42), label,
            ha="center", va="center", fontsize=10, color=ACCENT if hot else "#666666")


def canvas(title):
    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=150)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.set_title(title, fontsize=15, fontweight="bold", color=TEXT, loc="left", pad=12)
    return fig, ax


def before(out):
    fig, ax = canvas("수정 전: 공개 저장소의 application.yml에 DB 계정이 평문으로 들어 있었습니다")
    box(ax, 0.3, 1.5, 3.3, 2.4, "GitHub (공개 저장소)",
        "application.yml\nusername: root\npassword: 12345", hot=True)
    box(ax, 4.6, 3.0, 3.4, 1.7, "아무나", "clone · fork · 캐시\n→ 값을 그대로 가져감", hot=True)
    box(ax, 4.6, 0.4, 3.4, 2.0, "운영 서버", ".env의 SPRING_DATASOURCE_*가\nyml 값을 덮어씀")
    box(ax, 8.6, 0.4, 2.2, 2.0, "MySQL", "network_mode: host\n3306 포트")
    arrow(ax, 3.6, 3.2, 4.6, 3.8, "공개", hot=True)
    arrow(ax, 3.6, 2.0, 4.6, 1.4, "git pull")
    ax.annotate("", xy=(8.6, 1.4), xytext=(8.0, 1.4), arrowprops=dict(arrowstyle="-|>", lw=1.8, color=EDGE, mutation_scale=16))
    fig.savefig(out / "01_before.png", facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def after(out):
    fig, ax = canvas("수정 후: 저장소에는 변수 이름만 남고, 값은 각 환경이 따로 넣습니다")
    box(ax, 0.3, 1.5, 3.3, 2.4, "GitHub (공개 저장소)",
        "application.yml\nurl: ${DB_URL}\npassword: ${DB_PASSWORD}")
    box(ax, 4.6, 3.0, 3.4, 1.7, "로컬 PC", "application-local.yml에 값\n(.gitignore, 커밋 안 됨)")
    box(ax, 4.6, 0.4, 3.4, 2.0, "운영 서버", ".env → 환경변수로 값\n(서버에만 존재)")
    box(ax, 8.6, 1.5, 2.2, 2.2, "값이 없으면", "기동 단계에서\n바로 실패\n(기본값 없음)")
    arrow(ax, 3.6, 3.2, 4.6, 3.8, "clone")
    arrow(ax, 3.6, 2.0, 4.6, 1.4, "git pull")
    ax.plot([8.0, 8.3, 8.3, 8.0], [3.85, 3.85, 1.4, 1.4], color=EDGE, lw=1.4)
    ax.annotate("", xy=(8.6, 2.6), xytext=(8.3, 2.6), arrowprops=dict(arrowstyle="-|>", lw=1.8, color=EDGE, mutation_scale=16))
    fig.savefig(out / "02_after.png", facecolor=BG, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "fig")
    out.mkdir(parents=True, exist_ok=True)
    before(out)
    after(out)
