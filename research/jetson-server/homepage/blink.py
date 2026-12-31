"""홈페이지의 눈 뜨는 연출 곡선. themes/hanok/scene.js 의 BLINK 값과 eyeAt() 을 그대로 옮겨 그린다."""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = ["Noto Sans CJK KR", "Noto Sans CJK JP"]
BLINK = [(0, 0), (1.5, 0), (2.2, .3), (2.55, .02), (2.9, .05), (3.5, .52), (3.75, .2), (4.7, 1)]


def eye_at(t):
    for (a, x), (b, y) in zip(BLINK, BLINK[1:]):
        if t < b:
            k = (t - a) / (b - a)
            return x + (y - x) * k * k * (3 - 2 * k)
    return 1


t = np.linspace(0, 7.6, 761)
fig, ax = plt.subplots(figsize=(10, 4.6), dpi=130)
ax.plot(t, [eye_at(v) * 100 for v in t], color="#c43844", lw=3)
for x, y, s, dx, dy in [(2.2, 30, "실눈을 떴다가", -.1, 9), (2.55, 2, "다시 감고", -.05, -13), (3.5, 52, "조금 더 떴다가", -.65, 8), (3.75, 20, "한 번 더 깜빡이고", .12, -9), (4.7, 100, "4.7초에 다 뜬다", .1, -12)]:
    ax.plot(x, y, "o", color="#c43844", ms=7)
    ax.text(x + dx, y + dy, s, fontsize=11, color="#444", ha="left" if dx > 0 else "center")
ax.axvline(7.2, color="#999", ls="--", lw=1.2)
ax.text(7.12, 50, "7.2초: 양이 말을 건다", rotation=90, ha="right", va="center", fontsize=11, color="#666")
ax.set(xlim=(0, 7.6), ylim=(-18, 112), xlabel="화면을 누른 뒤 지난 시간 (초)", ylabel="눈이 열린 정도 (%)", yticks=[0, 25, 50, 75, 100])
ax.set_title("두 번 떴다 감은 뒤 4.7초에 완전히 뜬다", loc="left", fontsize=15, fontweight="bold")
ax.grid(axis="y", color="#e6e6e6")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(sys.argv[1])
