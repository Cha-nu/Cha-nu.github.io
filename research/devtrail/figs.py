# devtrail 프로젝트 페이지 그림: 01 시스템 구조, 02 메시지 하나가 처리되는 순서
# 데이터가 없는 개념도다. 내용은 devtrail 0.8.0 코드를 따른다. 결과는 fig/ 에 생긴다.
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
plt.rcParams["font.family"] = ["Noto Sans CJK KR", "Malgun Gothic"]; plt.rcParams["axes.unicode_minus"] = False
os.makedirs("fig", exist_ok=True)
ACC = "#1a75ad"; INK = "#222"; BG = "#f2f2f2"; LINE = "#9a9a9a"


def box(ax, x, y, w, h, title, sub=None, accent=False, fs=13):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc="white", ec=ACC if accent else LINE, lw=2.2 if accent else 1.3, zorder=3))
    ax.text(x + w / 2, y + h / 2 + (0.19 if sub else 0), title, ha="center", va="center", fontsize=fs,
            fontweight="bold", color=ACC if accent else INK, zorder=4)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 0.22, sub, ha="center", va="center", fontsize=10.5, color="#555", zorder=4)


def arrow(ax, p, q, label=None, at=None, ha="center", both=False, color=INK):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="<|-|>" if both else "-|>", mutation_scale=15,
                                 color=color, lw=1.5, zorder=5, shrinkA=2, shrinkB=2))
    if label:
        ax.text(*at, label, ha=ha, va="center", fontsize=10.5, color="#444", zorder=6)


def region(ax, x, y, w, h, label):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.18", fc=BG, ec="none", zorder=1))
    ax.text(x + 0.18, y + h - 0.14, label, ha="left", va="top", fontsize=11.5, color="#666", fontweight="bold")


# 01 시스템 구조 -------------------------------------------------------------
fig, ax = plt.subplots(figsize=(13, 7.2), dpi=130)
ax.set_xlim(0, 13); ax.set_ylim(0, 7.2); ax.axis("off")
region(ax, 0.1, 3.6, 2.9, 3.4, "화면")
box(ax, 0.35, 4.75, 2.4, 1.15, "대화창", "칸마다 프로젝트 하나")
region(ax, 4.0, 3.6, 4.5, 3.4, "devtrail")
box(ax, 4.25, 5.35, 4.0, 1.0, "대화와 대기열", "로컬 서버 (127.0.0.1)", accent=True)
box(ax, 4.25, 3.85, 4.0, 1.0, "기록 · 인계 · 그림 · 할 일", "명령줄 도구", accent=True)
region(ax, 9.9, 3.6, 3.0, 3.4, "에이전트")
box(ax, 10.15, 5.35, 2.5, 1.0, "Claude Code")
box(ax, 10.15, 3.85, 2.5, 1.0, "Codex")
region(ax, 0.1, 0.15, 12.8, 2.35, "프로젝트 폴더")
box(ax, 0.6, 0.45, 3.0, 1.15, "화면 찍기 명령", "프로젝트가 정한다")
box(ax, 4.25, 0.45, 4.0, 1.15, ".devtrail/", "요청 · 기록 · 메모 · 할 일 · 대화", accent=True)
box(ax, 10.15, 0.45, 2.5, 1.15, "게임 파일", "코드 · 에셋 · 설정")
arrow(ax, (2.75, 5.6), (4.25, 5.8), "HTTP", (3.5, 5.98), both=True)
arrow(ax, (8.25, 5.85), (9.9, 5.85), "실행 · 답", (9.2, 6.1), both=True)
arrow(ax, (8.25, 4.35), (9.9, 4.35), "훅 · 명령", (9.2, 4.6), both=True)
arrow(ax, (6.25, 3.85), (6.25, 1.6), "읽고 쓴다", (6.4, 3.0), "left", both=True)
arrow(ax, (11.4, 3.6), (11.4, 1.6), "고친다", (11.55, 3.0), "left")
arrow(ax, (4.4, 3.6), (2.6, 1.6), "작업 전후에 실행", (3.25, 3.0), "right")
fig.suptitle("에이전트와 엔진이 바뀌어도 기록은 프로젝트 폴더에 남는다", fontsize=15, fontweight="bold", y=0.96)
fig.savefig("fig/01_architecture.png", facecolor="white", bbox_inches="tight"); plt.close(fig)

# 02 메시지 하나가 처리되는 순서 ------------------------------------------------
fig, ax = plt.subplots(figsize=(13, 4.6), dpi=130)
ax.set_xlim(0, 13); ax.set_ylim(0, 4.6); ax.axis("off")
steps = [("대기열", "맨 앞 메시지"), ("작업 전 화면", "바뀐 것이 없으면 재사용"), ("에이전트 작업", "고치고 답한다"),
         ("작업 후 화면", "같은 장면"), ("AI 판정", "요청과 맞는지")]
w, h, gap, y = 2.2, 1.15, 0.45, 2.75
xs = [0.1 + i * (w + gap) for i in range(5)]
for i, (t, s) in enumerate(steps):
    box(ax, xs[i], y, w, h, t, s, accent=i in (0,), fs=12.5)
    if i:
        arrow(ax, (xs[i] - gap, y + h / 2), (xs[i], y + h / 2))
box(ax, xs[2], 0.35, xs[4] + w - xs[2], 1.0, "대기열을 멈추고 이유를 보여 준다", accent=True, fs=12.5)
for i, t in ((2, "오류 · 권한 없음"), (3, "촬영 실패"), (4, "요청과 다름")):
    cx = xs[i] + w / 2
    arrow(ax, (cx, y), (cx, 1.35), t, (cx + 0.12, 2.05), "left")
# 문제가 없으면 처음으로
ax.plot([xs[4] + w / 2, xs[4] + w / 2, xs[0] + w / 2], [y + h, 4.3, 4.3], color=ACC, lw=1.5)
arrow(ax, (xs[0] + w / 2, 4.3), (xs[0] + w / 2, y + h), color=ACC)
ax.text(6.4, 4.42, "문제가 없으면 다음 메시지", ha="center", va="bottom", fontsize=10.5, color=ACC)
fig.suptitle("제대로 끝난 것을 확인해야 다음 메시지를 보낸다", fontsize=15, fontweight="bold", y=1.06)
fig.savefig("fig/02_turn.png", facecolor="white", bbox_inches="tight"); plt.close(fig)
print("ok")
