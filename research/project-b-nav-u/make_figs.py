"""[ProjectB] ㄷ자 지형 길찾기 점검 개발일지의 그림과 표의 수치를 만든다.

입력은 게임의 길찾기 점검(-morsenav, -morsenavu)이 남긴 기록이다.
- data/*.json : 언리얼판 Saved/NavTest/*.json (맵, 격자, 흐름장, 적마다 지나간 길과 도착 시각)
- shots/nav_*.png : 같은 실행에서 찍은 화면

사용: python make_figs.py shots fig > fig/stats.txt
"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
FONT_B = "C:/Windows/Fonts/NotoSansKR-Bold.ttf"
FONT_R = "C:/Windows/Fonts/NotoSansKR-Regular.ttf"
for f in (FONT_B, FONT_R):
    font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans KR"
ACC = "#e8830c"   # 강조색 하나: 못 온 적
INK = "#22262b"
GREY = "#8a9099"
LIGHT = "#c9ced4"
BG = "#eef0f2"
MODES = ["직선 추격", "눈앞 회피", "길찾기 + 회피"]


def load(name):
    with open(os.path.join(HERE, "data", name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(name)


def walls(d):
    return [p for p in d["props"] if p["k"] == "wall" and not p["dead"]]


def pocket(d):
    """ㄷ자 안쪽 네모 (x0, y0, x1, y1): 벽 토막들의 바깥 테두리에서 벽 두께만큼 들인다"""
    w = walls(d)
    x0 = min(p["x"] - p["hw"] for p in w); x1 = max(p["x"] + p["hw"] for p in w)
    y0 = min(p["y"] - p["hh"] for p in w); y1 = max(p["y"] + p["hh"] for p in w)
    return x0 + 20, y0 + 20, x1, y1 - 20


def inside(d, q):
    x0, y0, x1, y1 = pocket(d)
    return x0 < q[0] < x1 and y0 < q[1] < y1


def los_blocked(d, q):
    """q에서 플레이어까지의 직선이 ㄷ자 벽 토막을 지나는가 (선분과 네모의 교차)"""
    px, py = d["player"]
    for w in walls(d):
        t0, t1, out = 0.0, 1.0, False
        for p0, dd, lo, hi in ((q[0], px - q[0], w["x"] - w["hw"], w["x"] + w["hw"]), (q[1], py - q[1], w["y"] - w["hh"], w["y"] + w["hh"])):
            if abs(dd) < 1e-9:
                if p0 < lo or p0 > hi:
                    out = True; break
            else:
                u, v = sorted(((lo - p0) / dd, (hi - p0) / dd))
                t0, t1 = max(t0, u), min(t1, v)
                if t0 > t1:
                    out = True; break
        if not out:
            return True
    return False


def stats(d):
    en = d["en"]
    arr = [e["arrive"] for e in en if e["arrive"] >= 0]
    # 돌아간 정도: 걸은 거리 / (출발 때 직선 거리 - 도착 기준 거리)
    ratio = [e["len"] / (e["d0"] - d["arr"]) for e in en if e["arrive"] >= 0]
    return {
        "n": len(en), "arrived": len(arr),
        "mean_t": float(np.mean(arr)) if arr else float("nan"),
        "max_t": float(np.max(arr)) if arr else float("nan"),
        "stuck": float(np.mean([e["stuck"] for e in en])),
        "stuck_max": float(np.max([e["stuck"] for e in en])),
        "len": float(np.mean([e["len"] for e in en if e["arrive"] >= 0])) if arr else float("nan"),
        "ratio": float(np.mean(ratio)) if ratio else float("nan"),
        # 바깥에서 출발한 적 가운데 한 번이라도 ㄷ자 안에 들어간 수
        "out_start": sum(1 for e in en if not inside(d, e["s"])),
        "entered": sum(1 for e in en if not inside(d, e["s"]) and any(inside(d, q) for q in e["trail"])),
        "end_in": sum(1 for e in en if inside(d, e["end"])),
        "end_behind": sum(1 for e in en if los_blocked(d, e["end"])),
        "end_dist": [round(float(np.hypot(e["end"][0] - d["player"][0], e["end"][1] - d["player"][1]))) for e in en],
        "moved": [round(e["len"], 1) for e in en],
        # 지나간 길(trail)의 길이: 도착 판정 뒤에 움직인 것까지 센다
        "trail": [round(float(sum(np.hypot(e["trail"][k][0] - e["trail"][k - 1][0], e["trail"][k][1] - e["trail"][k - 1][1]) for k in range(1, len(e["trail"]))))) for e in en],
        "up": sum(1 for e in en if e["arrive"] >= 0 and min(q[1] for q in e["trail"]) < d["player"][1] - 150),
        "down": sum(1 for e in en if e["arrive"] >= 0 and max(q[1] for q in e["trail"]) > d["player"][1] + 150),
    }


def row(name):
    d = load(name); s = stats(d)
    print(f"{name:8s} type={d['type']} goal={d['goal']} mode={d['mode']} dur={d['dur']:.0f} arr_r={d['arr']:.0f} "
          f"arrived={s['arrived']}/{s['n']} mean_t={s['mean_t']:.2f} max_t={s['max_t']:.2f} stuck_mean={s['stuck']:.2f} stuck_max={s['stuck_max']:.1f} "
          f"len={s['len']:.0f} detour={s['ratio']:.2f} entered_pocket={s['entered']}/{s['out_start']} end_in_pocket={s['end_in']} end_wall_between={s['end_behind']} via_up={s['up']} via_down={s['down']}")
    if d["type"] == "tk":
        print(f"         end_dist={s['end_dist']} moved={s['moved']} trail={s['trail']}")
    return d, s


# ---------- 화면 캡처 ----------
def tag(im, text, col):
    dr = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_B, 26)
    w = dr.textlength(text, font=f) + 36
    dr.rectangle([0, 0, w, 46], fill=col)
    dr.text((18, 4), text, font=f, fill="white")


def shot(src, w, crop):
    a = Image.open(os.path.join(SHOTS, src)).convert("RGB")
    W, H = a.size
    a = a.crop((round(crop[0] * W), round(crop[1] * H), round(crop[2] * W), round(crop[3] * H)))
    return a.resize((w, round(a.height * w / a.width)), Image.LANCZOS)


CROP = (0.28, 0.08, 1.0, 0.98)   # HUD 왼쪽을 잘라 플레이어와 ㄷ자만 남긴다


def fig_before_after():
    a = shot("nav_uA0_2.png", 900, CROP); b = shot("nav_uA2_2.png", 900, CROP)
    tag(a, "직선 추격 · 9초", "#5b626b"); tag(b, "길찾기 + 회피 · 9초", ACC)
    im = Image.new("RGB", (a.width * 2 + 12, a.height), "white")
    im.paste(a, (0, 0)); im.paste(b, (a.width + 12, 0))
    im.save(os.path.join(OUT, "01_before_after.png")); print("01_before_after.png")


def fig_tank_fix():
    # 벽 너머 170 단위에 세운 전차. 고치기 전(uAtkIn2)과 고친 뒤(uAtkIn2f)
    a = shot("nav_uAtkIn2_1.png", 900, CROP); b = shot("nav_uAtkIn2f_1.png", 900, CROP)
    tag(a, "고치기 전 · 14초", "#5b626b"); tag(b, "고친 뒤 · 29초", ACC)
    im = Image.new("RGB", (a.width * 2 + 12, a.height), "white")
    im.paste(a, (0, 0)); im.paste(b, (a.width + 12, 0))
    im.save(os.path.join(OUT, "06_tank_fix.png")); print("06_tank_fix.png")


def fig_viz():
    a = shot("nav_uAviz_1.png", 1280, CROP)
    tag(a, "길찾기 + 회피 · 3초 · 격자와 흐름장 표시", ACC)
    a.save(os.path.join(OUT, "03_flow_ingame.png")); print("03_flow_ingame.png")


# ---------- 위에서 본 기록 ----------
def panel(ax, d, view, title, sub, blk=None, by_end=False):
    x0, y0, x1, y1 = view
    ax.set_facecolor("white")
    if blk is not None:
        nn, c = d["nn"], d["cell"]
        b = d[blk]
        for j in range(int(y0 // c), int(y1 // c) + 1):
            for i in range(int(x0 // c), int(x1 // c) + 1):
                if 0 <= i < nn and 0 <= j < nn and b[j * nn + i] == "1":
                    ax.add_patch(Rectangle((i * c, j * c), c, c, fc="#e3e6ea", ec="white", lw=0.4, zorder=1))
    for p in d["props"]:
        if p["dead"]:
            continue
        col = INK if p["k"] == "wall" else LIGHT
        if p["box"]:
            ax.add_patch(Rectangle((p["x"] - p["hw"], p["y"] - p["hh"]), p["hw"] * 2, p["hh"] * 2, fc=col, ec="none", zorder=3))
        else:
            ax.add_patch(Circle((p["x"], p["y"]), p["r"], fc=col, ec="none", zorder=3))
    for e in d["en"]:
        # by_end: 도착 기준 대신, 끝났을 때 ㄷ자 안에 있었는지로 칠한다 (전차)
        ok = (not inside(d, e["end"])) if by_end else e["arrive"] >= 0
        t = np.array(e["trail"])
        ax.plot(t[:, 0], t[:, 1], color=GREY if ok else ACC, lw=1.1, alpha=0.9, zorder=4 if ok else 5)
        ax.plot(*e["s"], "o", ms=3.2, mfc="white", mec=GREY if ok else ACC, mew=1.0, zorder=6)
        if not ok:
            ax.plot(*e["end"], "o", ms=3.6, color=ACC, zorder=7)
    px, py = d["player"]
    ax.add_patch(Circle((px, py), d["arr"], fc="none", ec=INK, lw=0.8, ls=(0, (3, 2)), zorder=6))
    ax.plot(px, py, "*", ms=11, color=INK, zorder=8)
    ax.set_xlim(x0, x1); ax.set_ylim(y1, y0)   # 화면과 같은 방향: 오른쪽이 +x, 아래가 +y
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_color(LIGHT)
    ax.set_title(title, fontsize=11, fontweight="bold", color=INK, loc="left", pad=20)
    ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=9, color=ACC if "중 0" in sub or "남음" in sub else INK, va="bottom")


def fig_three(names, view, head, out, subs, note, blk=None, titles=MODES, by_end=False):
    fig, axs = plt.subplots(1, 3, figsize=(13.2, 5.6), facecolor=BG)
    for ax, n, sub, tt in zip(axs, names, subs, titles):
        panel(ax, load(n), view, tt, sub, blk, by_end)
    fig.suptitle(head, fontsize=14, fontweight="bold", color=INK, x=0.02, ha="left", y=0.965)
    fig.text(0.02, 0.035, note, fontsize=9, color="#5b626b")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.80, bottom=0.09, wspace=0.05)
    save(fig, out)


def arr_sub(s, unit="명"):
    if s["arrived"] == 0:
        return f"{s['n']}{unit} 중 0{unit} 도착"
    return f"{s['n']}{unit} 중 {s['arrived']}{unit} 도착 · 평균 {s['mean_t']:.1f}초"


if __name__ == "__main__":
    S = {}
    for n in ["uA0", "uA1", "uA2", "uAviz", "uAsus0", "uAsus1", "uAsus2", "uB0", "uB1", "uB2", "uAtk0", "uAtk1", "uAtk2", "uAtkIn2", "uAtkIn2b", "uAtk0f", "uAtk1f", "uAtk2f", "uAtkIn2f"]:
        S[n] = row(n)[1]
    d = load("uA2")
    print("walls", len(walls(d)), "pocket", pocket(d), "blocked0", d["blk0"].count("1"), "blocked1", d["blk1"].count("1"))
    for n in ["uB0", "uB1", "uB2"]:
        dd = load(n); print(n, "spawned", len(dd["en"]), "starts", sorted((round(e["s"][0]), round(e["s"][1])) for e in dd["en"]))
    fig_before_after()
    NOTE = "별 = 플레이어, 점선 원 = 도착 기준, 흰 점 = 출발점. 회색 선은 도착한 적, 주황 선과 주황 점은 끝까지 못 온 적과 그 마지막 자리. 게임이 남긴 기록 그대로."
    fig_three(["uA0", "uA1", "uA2"], (1380, 1180, 2120, 1820),
              f"ㄷ자 뒤의 플레이어: 직선과 눈앞 회피는 16명 중 2명, 길찾기는 16명 모두 도착 (20초)",
              "02_trails_behind.png", [arr_sub(S[n]) for n in ["uA0", "uA1", "uA2"]], NOTE)
    fig_viz()
    fig_three(["uB0", "uB1", "uB2"], (1020, 1040, 1960, 1960),
              f"ㄷ자 안의 플레이어: 눈앞 회피도 모두 도착하지만 가장 늦은 적이 {S['uB1']['max_t']:.1f}초, 길찾기는 {S['uB2']['max_t']:.1f}초",
              "04_trails_inside.png", [arr_sub(S[n]) for n in ["uB0", "uB1", "uB2"]], NOTE)
    tk = []
    for n in ["uAtk0", "uAtk1", "uAtk2"]:
        s = S[n]
        tk.append(f"4대 중 {s['end_behind']}대가 벽 너머에서 멈춰 남음" if s["end_behind"] else f"4대 모두 돌아 나옴 · 평균 {s['mean_t']:.1f}초")
    fig_three(["uAtk0", "uAtk1", "uAtk2"], (1380, 1180, 2120, 1820),
              "전차: 직선과 눈앞 회피는 ㄷ자 안에서 벽 너머로 멈추고, 길찾기는 4대 모두 돌아 나온다 (45초)",
              "05_tank.png", tk,
              "옅은 회색 칸 = 큰 몸용 격자(반경 22)의 막힌 칸. 점선 원 = 전차가 멈추는 거리 180 (도착 기준 185). 주황 = 끝났을 때 ㄷ자 안, 벽 너머에 서 있던 전차. 게임이 남긴 기록 그대로.",
              blk="blk1", by_end=True)
    fig_tank_fix()
