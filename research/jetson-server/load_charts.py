"""[Jetson 게임 서버] 부하 테스트 글의 그림. 사용: python3 load_charts.py x <출력 폴더>   (자료: data/loadtest.txt, data/pregen.txt)"""
import csv, io, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image
from window_shots import ACC, GREY, INK, LINE, SANS, desk, window

HERE = os.path.dirname(os.path.abspath(__file__)); font_manager.fontManager.addfont(SANS)
plt.rcParams.update({"font.family": [font_manager.FontProperties(fname=SANS).get_name(), "Noto Sans CJK KR", "Noto Sans CJK JP"], "font.size": 13, "axes.unicode_minus": False, "text.color": INK, "axes.labelcolor": GREY, "xtick.color": GREY, "ytick.color": GREY})
rows = lambda n: list(csv.DictReader(l for l in open(f"{HERE}/data/{n}", encoding="utf-8") if l[0] != "#"))


def shot(fig, title, name):
    b = io.BytesIO(); fig.savefig(b, dpi=100, facecolor="white"); im = Image.open(b).convert("RGB"); desk([(window(im, title), (50, 40))], name, (im.width + 100, im.height + 140))


def bare(ax):
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(LINE); ax.tick_params(length=0); ax.grid(axis="y", color="#eceff2", lw=1); ax.set_axisbelow(True)


def timeline():
    r = rows("loadtest.txt"); fig, axs = plt.subplots(1, 3, figsize=(11.2, 4.6), sharey=True, gridspec_kw={"width_ratios": [10, 5, 3.2], "wspace": .08})
    fig.subplots_adjust(left=.06, right=.985, top=.72, bottom=.14)
    fig.text(.02, .93, "멀리 흩어질 때만 서버 속도가 20에서 8 TPS로 떨어졌다", fontsize=18, weight="bold"); fig.text(.02, .865, "서버 속도(TPS), 5초마다 측정. 20이 정상", color=GREY)
    for ax, (k, t) in zip(axs, (("spread", "흩어져 활동 (10분)"), ("gathered", "한곳에 모임 (5분)"), ("far", "멀리 보내기 (3분)"))):
        v = [(int(x["elapsed_s"]) / 60, float(x["tps"])) for x in r if x["test"] == k]; bare(ax); lo = min(v, key=lambda p: p[1]); hot = k == "far"
        ax.plot(*zip(*v), color=ACC if hot else "#7d868f", lw=2, solid_capstyle="round"); ax.set_ylim(0, 22); ax.set_xlim(0, None); ax.set_yticks([0, 5, 10, 15, 20]); ax.set_title(t, fontsize=13, loc="left", color=INK, pad=8)
        ax.xaxis.set_major_locator(plt.MultipleLocator(1 if hot else 2 if k == "spread" else 1)); ax.set_xlabel("분")
        ax.plot(*lo, "o", ms=8, color=ACC if hot else "#7d868f", mec="white", mew=2); ax.annotate(f"최저 {lo[1]:.1f}", lo, xytext=(10, -4) if hot else (0, -20), textcoords="offset points", ha="left" if hot else "center", color=INK)
    shot(fig, "부하 테스트", "08_load_timeline.png")


def pregen():
    r = rows("pregen.txt"); fig, ax = plt.subplots(figsize=(10.2, 3.7)); fig.subplots_adjust(left=.17, right=.95, top=.70, bottom=.08)
    fig.text(.02, .91, "땅을 미리 만들자 가장 긴 멈춤이 7~8초대에서 0.4초 이하로 줄었다", fontsize=18, weight="bold"); fig.text(.02, .82, "가장 긴 멈춤(초), 봇 8명을 1,000칸 밖으로 보냄, 두 번씩 측정", color=GREY)
    for i, (k, t) in enumerate((("plain", "원래 땅"), ("pregen", "미리 만든 땅"))):
        for j, x in enumerate(y for y in r if y["map"] == k):
            v = float(x["longest_stall_ms"]) / 1000; y = i * 2.6 + j * .92; ax.barh(y, v, height=.8, color=ACC if k == "pregen" else LINE); ax.text(v + .1, y, f"{v:.1f}초", va="center", color=INK)
        ax.text(-.15, i * 2.6 + .46, t, ha="right", va="center", color=INK, fontsize=15)
    ax.invert_yaxis(); ax.set_xlim(0, 9.4); ax.axis("off"); shot(fig, "미리 만들기 비교", "09_pregen.png")


if __name__ == "__main__": timeline(); pregen()
