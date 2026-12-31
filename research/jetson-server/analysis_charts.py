"""[마크 게임 서버] 부하 분석, 렉 줄이기 비교 글의 그래프. 사용: python3 analysis_charts.py x <출력 폴더>   (자료: data/loadtest_stages.txt, compare.txt, profile.txt, stalls.txt)"""
import csv, logging, os
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
from load_charts import ACC, GREY, INK, LINE, bare, plt, shot
HERE = os.path.dirname(os.path.abspath(__file__)); MID = "#7d868f"
rows = lambda n: list(csv.DictReader(l for l in open(f"{HERE}/data/{n}", encoding="utf-8") if l[0] != "#"))
def head(fig, t, s): fig.text(.03, .895, t, fontsize=18, weight="bold"); fig.text(.03, .82, s, color=GREY)


def headroom():
    r = {(x["test"], x["bots"]): x for x in rows("loadtest_stages.txt")}; fig, ax = plt.subplots(figsize=(10.4, 4.2)); fig.subplots_adjust(left=.17, right=.95, top=.72, bottom=.16)
    head(fig, "흩어지면 평균은 38ms여도 느린 5%는 한계 50ms에 닿는다", "봇 19명 테스트에서 한 틱을 처리한 시간(ms). 짧을수록 여유가 있다")
    for i, (k, t) in enumerate((("gathered", "한곳에 모임"), ("far", "멀리 보내기"), ("spread", "흩어져 활동"))):
        x = r[k, "19"]; a, b = float(x["tick_mean_ms"]), float(x["tick_p95_ms"]); ax.plot((a, b), (i, i), color=LINE, lw=6, solid_capstyle="round", zorder=1); ax.scatter(a, i, s=150, color=MID, zorder=2, ec="white", lw=2); ax.scatter(b, i, s=150, color=ACC, zorder=2, ec="white", lw=2)
        ax.text(a - 1.3, i, f"평균 {a:.0f}", ha="right", va="center", color=INK); ax.text(b + 1.6, i, f"느린 5% {b:.1f}", ha="left", va="center", color=INK); ax.text(-3, i, t, ha="right", va="center", fontsize=15, color=INK)
    ax.axvline(50, color=INK, lw=1.5, ls=(0, (4, 3))); ax.text(50.8, -.5, "한계 50ms", color=INK); ax.set_ylim(-.6, 2.65); ax.set_xlim(-2, 63); ax.set_yticks([]); bare(ax); ax.grid(False); ax.set_xlabel("ms"); shot(fig, "남은 여유", "13_headroom.png")


def scaling():
    import numpy as np
    r = [x for x in rows("loadtest_stages.txt") if x["test"] == "ramp"]; n = [int(x["bots"]) for x in r]; fig, ax = plt.subplots(figsize=(10.4, 4.8)); fig.subplots_adjust(left=.08, right=.86, top=.74, bottom=.14)
    for k, c, t in (("tick_mean_ms", MID, "평균"), ("tick_p95_ms", ACC, "느린 5%")):
        y = [float(x[k]) for x in r]; s, b = np.polyfit(n, y, 1); e = (50 - b) / s; ax.plot(n, y, "o-", color=c, lw=2, ms=9, mec="white", mew=2, zorder=3); ax.plot((19, 32), (s * 19 + b, s * 32 + b), color=c, lw=2, ls=(0, (2, 3))); ax.text(32.4, s * 32 + b, t, va="center", color=INK); ax.plot(e, 50, "D", color=c, ms=8, mec="white", mew=1.5, zorder=4); ax.text(e, 53 if k == "tick_p95_ms" else 45.5, f"{int(e)}명", ha="center" if k == "tick_p95_ms" else "left", color=INK, weight="bold")
        for a, v in zip(n, y): ax.text(a, v - 5.2, f"{v:.0f}", ha="center", color=INK)
        print(k, round(s, 2), round(b, 1), round(e, 1))
    head(fig, "한 명 늘 때마다 1.3ms씩 늘어난다", "흩어져 활동하는 봇 수와 틱 시간(ms). 점선은 세 점으로 그은 직선이고, 직접 잰 값이 아니다")
    ax.axhline(50, color=INK, lw=1.5, ls=(0, (4, 3))); ax.text(3.2, 51.2, "한계 50ms", color=INK); ax.set_xlim(3, 32); ax.set_ylim(0, 66); ax.set_xticks([5, 10, 15, 20, 25, 30]); ax.set_xlabel("흩어져 활동하는 인원(명)"); bare(ax); shot(fig, "인원과 틱 시간", "14_scaling.png")


def mobs():
    r = rows("loadtest_stages.txt"); fig, ax = plt.subplots(figsize=(10.4, 4.8)); fig.subplots_adjust(left=.08, right=.96, top=.74, bottom=.14); head(fig, "몹과 물건이 많을수록 틱이 길어졌다", "단계마다 평균 몹과 물건 수, 평균 틱 시간(ms). 두 테스트의 여섯 단계")
    name = {("ramp", "5"): ("5명 흩어짐", 0, -22, "center"), ("ramp", "10"): ("10명 흩어짐", 0, -22, "center"), ("ramp", "19"): ("19명 흩어짐 (1차)", 12, -8, "left"), ("spread", "19"): ("19명 흩어짐 (2차)", -10, 8, "right"), ("gathered", "19"): ("19명 한곳에 모임", 14, -5, "left"), ("far", "19"): ("19명 멀리 보냄", 0, 13, "center")}
    for x in r:
        t, dx, dy, ha = name[x["test"], x["bots"]]; hot = x["test"] == "gathered"; at = (float(x["entities"]), float(x["tick_mean_ms"])); ax.plot(*at, "o", ms=12, color=ACC if hot else MID, mec="white", mew=2); ax.annotate(t, at, (dx, dy), textcoords="offset points", ha=ha, color=INK, weight="bold" if hot else "normal")
    ax.set_xlim(0, 1550); ax.set_ylim(0, 50); ax.set_xlabel("몹과 물건(개)"); bare(ax); shot(fig, "몹 수와 틱 시간", "12_mobs_tick.png")


def where():
    r = [x for x in rows("profile.txt") if x["test"] == "run" and x["map"] == "old" and x["part"] == "all"]; av = lambda k: sum(float(x[k]) for x in r) / len(r)
    it = [("몹 움직임과 판단", "mob_tick"), ("몹이 생길 자리 찾기", "mob_spawn"), ("청크 불러오기", "chunk_load"), ("플레이어 요청 처리", "packets"), ("식물, 물, 기계", "block_tick"), ("그 밖", "other")]; v = [av(k) for _, k in it]
    fig, ax = plt.subplots(figsize=(10.4, 4.4)); fig.subplots_adjust(left=.24, right=.95, top=.74, bottom=.05); head(fig, f"서버가 일한 시간의 약 {v[0] + v[1]:.0f}%는 몹 계산이다", "서버 스레드가 일한 시간의 비율(%). 봇 12명이 흩어져 활동, 두 번 평균")
    for i, ((t, _), x) in enumerate(zip(it, v)): ax.barh(i, x, height=.72, color=ACC if i < 2 else LINE); ax.text(x + .8, i, f"{x:.0f}%", va="center", color=INK); ax.text(-1, i, t, ha="right", va="center", color=INK, fontsize=15)
    ax.invert_yaxis(); ax.axis("off"); shot(fig, "시간을 쓰는 곳", "15_where_time.png"); print(dict(zip([k for k, _ in it], v)))


def compare():
    r = [x for x in rows("compare.txt") if x["test"] == "run"]; N = [("old", "원래 땅"), ("new", "미리 만든 땅"), ("sc", "+ ServerCore 기본"), ("ear", "+ 먼 몹 덜 계산"), ("cap", "+ 몹 한도 절반")]
    fig, axs = plt.subplots(1, 2, figsize=(11.6, 4.6), sharey=True, gridspec_kw={"wspace": .06}); fig.subplots_adjust(left=.19, right=.97, top=.69, bottom=.05); m = {k: [x for x in r if x["map"] == k] for k, _ in N}
    for ax, k, t, u in zip(axs, ("tick_mean_ms", "stalls"), ("틱 평균", "0.1초 넘는 멈춤 (95초 동안)"), ("ms", "번")):
        top = max(float(x[k]) for x in r)
        for i, (n, _) in enumerate(N):
            v = [float(x[k]) for x in m[n]]; a = sum(v) / len(v); ax.barh(i, a, height=.7, color=ACC if n in ("ear", "cap") else LINE); ax.plot((min(v), max(v)), (i, i), color=INK, lw=2.5, solid_capstyle="round"); ax.text(max(max(v), a) + top * .03, i, f"{a:.0f}{u}", va="center", color=INK, weight="bold")
        ax.set_title(t, fontsize=14, loc="left", color=INK); ax.set_xlim(0, top * 1.2); ax.axis("off"); ax.title.set_visible(True)
    for i, (_, t) in enumerate(N): axs[0].text(-.8, i, t, ha="right", va="center", color=INK, fontsize=14)
    axs[0].invert_yaxis(); head(fig, TITLE, "봇 12명이 흩어져 활동. 막대는 두 번 평균, 검은 선은 두 번의 최솟값과 최댓값"); shot(fig, "방법별 비교", "16_compare.png")
    for n, _ in N: print(n, [(x["tick_mean_ms"], x["tick_p95_ms"], x["stalls"], x["stall_sum_ms"], x["longest_stall_ms"], x["entities"], x["gc_ms"]) for x in m[n]])


def pauses():
    r = rows("stalls.txt"); fig, axs = plt.subplots(1, 2, figsize=(11.2, 3.9), gridspec_kw={"wspace": .3}); fig.subplots_adjust(left=.14, right=.96, top=.64, bottom=.05); head(fig, "긴 멈춤은 사라졌지만 메모리 정리가 늘었다", "왼쪽: 봇 8명을 1,000칸 밖으로 보냄. 오른쪽: 봇 12명이 흩어져 활동, 95초 안팎, 두 번 평균")
    a = {x["map"]: int(x["longest_stall_ms"]) / 1000 for x in r if x["test"] == "far"}; b = {k: sum(int(x["gc_pauses_over_50ms"]) for x in r if x["test"] == "run" and x["map"] == k) / 2 for k in ("old", "new")}
    for ax, d, t, u in zip(axs, (a, b), ("가장 긴 멈춤", "50ms 넘는 메모리 정리"), ("{:.1f}초", "{:.0f}번")):
        for i, (k, n) in enumerate((("old", "원래 땅"), ("new", "미리 만든 땅"))): ax.barh(i, d[k], height=.66, color=ACC if k == "new" else LINE); ax.text(d[k] + max(d.values()) * .03, i, u.format(d[k]), va="center", color=INK, weight="bold"); ax.text(-max(d.values()) * .03, i, n, ha="right", va="center", color=INK, fontsize=14)
        ax.set_title(t, fontsize=14, loc="left", color=INK); ax.set_xlim(0, max(d.values()) * 1.2); ax.invert_yaxis(); ax.axis("off"); ax.title.set_visible(True)
    shot(fig, "미리 만들기의 득과 실", "17_pregen_tradeoff.png"); print(a, b)


TITLE = "몹 한도를 절반으로 줄이면 틱이 37ms에서 30ms로 짧아진다"
if __name__ == "__main__": mobs(); headroom(); scaling(); where(); compare(); pauses()
