"""[ProjectB] 적 길찾기 개발일지의 그림과 표의 수치를 만든다.

입력은 게임의 길찾기 점검(-morsenav)이 남긴 기록이다.
- data/*.json : 언리얼판 Saved/NavTest/*.json (맵, 격자, 흐름장, 적마다 지나간 길과 도착 시각)
- <Saved/Screenshots>/nav_*.png : 같은 실행에서 찍은 화면

사용: python make_figs.py <언리얼 Saved/Screenshots 폴더> <출력 폴더>
"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, FancyArrowPatch, Wedge
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
FONT_B = "C:/Windows/Fonts/NotoSansKR-Bold.ttf"
FONT_R = "C:/Windows/Fonts/NotoSansKR-Regular.ttf"
for f in (FONT_B, FONT_R):
    font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans KR"
ACC = "#e8830c"   # 강조색 하나: 막힌 것, 못 온 적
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


def stats(d):
    en = d["en"]
    arr = [e["arrive"] for e in en if e["arrive"] >= 0]
    ratio = [e["len"] / e["d0"] for e in en if e["arrive"] >= 0]
    return {
        "n": len(en), "arrived": len(arr),
        "mean_t": float(np.mean(arr)) if arr else float("nan"),
        "max_t": float(np.max(arr)) if arr else float("nan"),
        "stuck": float(np.mean([e["stuck"] for e in en])),
        "ratio": float(np.mean(ratio)) if ratio else float("nan"),
    }


# ---------- 화면 캡처 ----------
def tag(im, text, col):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_B, 26)
    w = d.textlength(text, font=f) + 36
    d.rectangle([0, 0, w, 46], fill=col)
    d.text((18, 4), text, font=f, fill="white")


def shot(src, w=1280, crop=None):
    a = Image.open(os.path.join(SHOTS, src)).convert("RGB")
    if crop:
        W, H = a.size
        a = a.crop((round(crop[0] * W), round(crop[1] * H), round(crop[2] * W), round(crop[3] * H)))
    return a.resize((w, round(a.height * w / a.width)), Image.LANCZOS)


def stack(name, items, w=1280, crop=None):
    """items: (캡처 파일, 꼬리표, 강조 여부) 를 위에서 아래로 붙인다"""
    ims = []
    for src, text, hot in items:
        im = shot(src, w, crop)
        tag(im, text, (232, 131, 12) if hot else (70, 78, 88))
        ims.append(im)
    out = Image.new("RGB", (w, sum(i.height for i in ims) + 8 * (len(ims) - 1)), (238, 240, 242))
    y = 0
    for im in ims:
        out.paste(im, (0, y)); y += im.height + 8
    out.save(os.path.join(OUT, name), optimize=True)
    print(name, out.size)



def grid_shots(name, rows, crop, cellw=640, gap=8):
    """rows: [[(캡처 파일, 꼬리표, 강조 여부), …], …] 를 표처럼 붙인다"""
    cells = []
    for row in rows:
        ims = []
        for src, text, hot in row:
            im = shot(src, cellw, crop)
            d = ImageDraw.Draw(im)
            f = ImageFont.truetype(FONT_B, 21)
            w = d.textlength(text, font=f) + 26
            d.rectangle([0, 0, w, 38], fill=(232, 131, 12) if hot else (70, 78, 88))
            d.text((13, 3), text, font=f, fill="white")
            ims.append(im)
        cells.append(ims)
    ch = cells[0][0].height
    n = max(len(r) for r in cells)
    out = Image.new("RGB", (n * cellw + (n - 1) * gap, len(cells) * ch + (len(cells) - 1) * gap), (238, 240, 242))
    for j, row in enumerate(cells):
        for i2, im in enumerate(row):
            out.paste(im, (i2 * (cellw + gap), j * (ch + gap)))
    out.save(os.path.join(OUT, name), optimize=True)
    print(name, out.size)


# ---------- 맵 ----------
def draw_map(ax, d, xlim, ylim, labels=False):
    ax.set_facecolor("white")
    for p in d["props"]:
        if p["dead"]:
            continue
        if p["box"]:
            tall = p["h"] >= 16
            ax.add_patch(Rectangle((p["x"] - p["hw"], p["y"] - p["hh"]), 2 * p["hw"], 2 * p["hh"], fc=GREY if tall else LIGHT, ec="none", zorder=2))
        else:
            ax.add_patch(Circle((p["x"], p["y"]), p["r"] * 0.9, fc=LIGHT, ec="none", zorder=2))
    for o in d["objs"]:
        if o["dest"]:
            ax.add_patch(Circle((o["x"], o["y"]), o["r"] * 0.75, fc=GREY, ec="none", zorder=2))
    ax.set_xlim(*xlim); ax.set_ylim(ylim[1], ylim[0])   # 화면처럼 y가 아래로
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(LIGHT)


def draw_trails(ax, d, lw=1.3):
    for e in d["en"]:
        t = np.array(e["trail"])
        ok = e["arrive"] >= 0
        ax.plot(t[:, 0], t[:, 1], color=INK if ok else ACC, lw=lw, alpha=0.75 if ok else 1.0, zorder=4 if ok else 5, solid_capstyle="round")
        ax.plot(*e["s"], "o", ms=3.2, color=INK if ok else ACC, zorder=6)
        if not ok:
            ax.plot(*e["end"], "X", ms=7, color=ACC, mec="white", mew=0.6, zorder=7)
    ax.plot(*d["player"], "*", ms=15, color="white", mec=INK, mew=1.4, zorder=8)


def scale_bar(ax, xlim, ylim, units=100):
    x0 = xlim[0] + (xlim[1] - xlim[0]) * 0.04
    y0 = ylim[1] - (ylim[1] - ylim[0]) * 0.05
    ax.plot([x0, x0 + units], [y0, y0], color=INK, lw=2, zorder=9)
    ax.text(x0 + units / 2, y0 - (ylim[1] - ylim[0]) * 0.015, f"{units} 단위 = {units * 0.06:.0f}m", ha="center", va="bottom", fontsize=8.5, color=INK, zorder=9, bbox=dict(fc="white", ec="none", pad=1.5))


def trails3(name, prefix, half, title, note):
    ds = [load(f"{prefix}{m}") for m in range(3)]
    px, py = ds[0]["player"]
    xlim, ylim = (px - half, px + half), (py - half, py + half)
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.9), facecolor=BG)
    for m, (ax, d) in enumerate(zip(axs, ds)):
        draw_map(ax, d, xlim, ylim)
        draw_trails(ax, d)
        s = stats(d)
        col = ACC if s["arrived"] < s["n"] else INK
        ax.set_title(f"{MODES[m]}\n{s['n']}명 중 {s['arrived']}명 도착", fontsize=13.5, fontweight="bold", color=col, pad=8)
        if m == 0:
            scale_bar(ax, xlim, ylim)
    fig.suptitle(title, fontsize=16, fontweight="bold", color=INK, y=0.985)
    fig.text(0.5, 0.025, note, ha="center", fontsize=10.5, color=INK)
    fig.subplots_adjust(left=0.015, right=0.985, top=0.83, bottom=0.07, wspace=0.03)
    save(fig, name)
    return [stats(d) for d in ds]


# ---------- 도식 ----------
def box(ax, x, y, w, h, text, sub="", hot=False, fs=13):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=ACC if hot else "white", ec=ACC if hot else GREY, lw=1.6))
    ax.text(x + w / 2, y + h / 2 + (0.14 if sub else 0), text, ha="center", va="center", fontsize=fs, fontweight="bold", color="white" if hot else INK)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 0.2, sub, ha="center", va="center", fontsize=fs - 3.5, color="white" if hot else GREY)


def arrow(ax, a, b, col=INK, lw=1.8, style="-|>", ms=16, ls="-"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=ms, color=col, lw=lw, ls=ls, shrinkA=0, shrinkB=0, zorder=6))


def fig_stuck():
    """직선 추격이 벽에서 멈추는 이유 (왼쪽 도식) + 실제 기록 (오른쪽)"""
    d = load("wall0")
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 6.2), facecolor=BG, gridspec_kw={"width_ratios": [1, 1]})
    # 왼쪽: 도식 (y가 아래로)
    a.set_xlim(0, 10); a.set_ylim(8.6, 0); a.set_aspect("equal"); a.axis("off")
    a.add_patch(Rectangle((2.2, 3.0), 5.6, 2.2, fc=LIGHT, ec="none"))
    a.text(7.1, 3.45, "건물", ha="center", va="center", fontsize=13, color=INK, fontweight="bold")
    P = np.array([5.6, 1.0]); E = np.array([3.4, 5.55])
    a.plot(*P, "*", ms=22, color="white", mec=INK, mew=1.6, zorder=8)
    a.text(P[0] + 0.35, P[1], "플레이어", va="center", fontsize=12, color=INK)
    a.add_patch(Circle(E, 0.33, fc=ACC, ec="white", lw=1.2, zorder=8))
    a.text(E[0] - 0.5, E[1] + 0.05, "적", ha="right", va="center", fontsize=12, color=ACC, fontweight="bold")
    v = (P - E) / np.linalg.norm(P - E) * 2.3
    arrow(a, E, E + v, col=INK)                       # 가려는 방향
    a.text(E[0] + v[0] + 0.15, E[1] + v[1] + 0.1, "가려는 방향 v", fontsize=11, color=INK, va="center")
    arrow(a, E, E + np.array([0, v[1]]), col=GREY, ls=":", lw=1.4)      # 벽이 지우는 성분
    a.text(E[0] - 0.15, E[1] + v[1] / 2 - 0.2, "벽이 되밀어\n없애는 성분", fontsize=10, color=INK, ha="right", va="center")
    arrow(a, E + np.array([0, 0.62]), E + np.array([v[0], 0.62]), col=ACC, lw=2.6)   # 남는 성분
    a.text(E[0] + v[0] / 2, E[1] + 1.05, "남는 속도 = v · sin θ", fontsize=12, color=ACC, ha="center", fontweight="bold")
    a.add_patch(Wedge(E, 0.95, -90, -90 + np.degrees(np.arctan2(v[0], -v[1])), fc="none", ec=INK, lw=1))
    a.text(E[0] + 0.2, E[1] - 1.25, "θ", fontsize=12, color=INK)
    a.plot([P[0], P[0]], [P[1] + 0.3, 5.2], color=GREY, lw=1, ls="--")
    a.plot(P[0], 5.55, "X", ms=11, color=ACC, mec="white", zorder=8)
    a.text(P[0] + 0.3, 5.95, "플레이어 바로 맞은편: θ = 0\n남는 속도가 0이 되어 멈춥니다", fontsize=10.5, color=INK, va="top")
    a.set_title("벽에 닿으면 벽을 따라가는 속도만 남습니다", fontsize=13.5, fontweight="bold", color=INK)
    # 오른쪽: 게임 기록
    px, py = d["player"]
    xlim, ylim = (px - 230, px + 230), (py - 110, py + 470)
    draw_map(b, d, xlim, ylim)
    draw_trails(b, d, lw=1.6)
    scale_bar(b, xlim, ylim)
    s = stats(d)
    b.set_title(f"게임 기록: {d['dur']:.0f}초 뒤 {s['n']}명 중 {s['n'] - s['arrived']}명이 벽 앞에 남았습니다", fontsize=13.5, fontweight="bold", color=ACC)
    b.text(0.04, 0.42, "주황 = 도착 못 한 적\n(X는 마지막 위치)\n검정 = 도착한 적", transform=b.transAxes, ha="left", va="center", fontsize=10, color=INK, linespacing=1.5)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.03, wspace=0.04)
    save(fig, "02_why_stuck.png")


def fig_pipeline():
    fig, ax = plt.subplots(figsize=(13, 5.6), facecolor=BG)
    ax.set_xlim(0, 13); ax.set_ylim(0, 5.6); ax.axis("off")
    ax.text(0.2, 5.2, "모든 적이 같이 쓰는 것 (NavTick)", fontsize=11.5, color=GREY, fontweight="bold")
    box(ax, 0.3, 3.7, 3.4, 1.15, "막힌 칸 격자", "120 × 120칸, 두 겹 · 1초마다")
    box(ax, 4.5, 3.7, 3.6, 1.15, "흐름장", "플레이어까지 걸음 거리 · 0.25초마다", hot=True)
    arrow(ax, (3.7, 4.27), (4.5, 4.27))
    ax.text(0.2, 2.75, "적마다 매 프레임 (UpdateEnemies)", fontsize=11.5, color=GREY, fontweight="bold")
    xs = [0.3, 3.5, 6.7, 9.9]
    names = [("목표 방향", "플레이어나 수색 지점을\n향한 직선"), ("NavSteer", "직선이 막혔을 때만\n흐름장 또는 A*"), ("Avoid", "눈앞 두 점을 살피고\n막혔으면 꺾기"), ("이동 + RockPush", "겹친 만큼\n밖으로 밀어내기")]
    for i, (x, (t, s)) in enumerate(zip(xs, names)):
        ax.add_patch(FancyBboxPatch((x, 0.9), 2.7, 1.5, boxstyle="round,pad=0.02,rounding_size=0.08", fc="white", ec=ACC if i == 1 else GREY, lw=2.2 if i == 1 else 1.6))
        ax.text(x + 1.35, 1.98, t, ha="center", va="center", fontsize=13, fontweight="bold", color=INK)
        ax.text(x + 1.35, 1.38, s, ha="center", va="center", fontsize=9.5, color=GREY, linespacing=1.35)
        if i < 3:
            arrow(ax, (x + 2.7, 1.65), (xs[i + 1], 1.65))
    arrow(ax, (6.0, 3.7), (5.3, 2.42), col=ACC)
    arrow(ax, (2.0, 3.7), (4.3, 2.42), col=GREY)
    ax.text(8.5, 4.3, "A*는 공유하지 않습니다.\n수색·순찰·복귀처럼 목적지가 제각각인 적이\n직선이 막혔을 때만 구하고 2.5초 동안 다시 씁니다.\n한 프레임에 4번까지만 계산합니다.", fontsize=10, color=INK, va="center", linespacing=1.5)
    ax.text(0.3, 0.35, "1단계 (처음): 목표 방향 → 이동 + RockPush          2단계: Avoid 추가          3단계: 격자 · 흐름장 · A* · NavSteer 추가", fontsize=10.5, color=INK)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    save(fig, "04_pipeline.png")


def fig_avoid():
    fig, ax = plt.subplots(figsize=(11, 6.2), facecolor=BG)
    ax.set_xlim(-70, 110); ax.set_ylim(-62, 62); ax.set_aspect("equal"); ax.axis("off")
    r = 9.0
    ax.add_patch(Rectangle((22, -22), 60, 50, fc=GREY, ec="none"))
    ax.text(74, 22, "장애물", ha="right", va="top", color="white", fontsize=13, fontweight="bold")
    devs = [0.45, 0.9, 1.35, 1.8, 2.4]
    L1, L2, R = r + 14, r + 40, r * 0.85

    def clear(x, y):
        dx = x - min(max(x, 22), 82); dy = y - min(max(y, -22), 28)
        return dx * dx + dy * dy >= R * R
    pick = None
    for dv in devs:                      # 그림에서는 왼쪽(위)부터 본다
        for sd in (-1, 1):
            a = sd * dv
            ok = clear(np.cos(a) * L1, np.sin(a) * L1) and clear(np.cos(a) * L2, np.sin(a) * L2)
            if ok and pick is None:
                pick = a
            col = ACC if a == pick else LIGHT
            ax.plot([0, np.cos(a) * L2], [0, np.sin(a) * L2], color=col, lw=2.4 if a == pick else 1.2, zorder=3 if a == pick else 2)
            if a == pick:
                for L in (L1, L2):
                    ax.add_patch(Circle((np.cos(a) * L, np.sin(a) * L), R, fc="none", ec=ACC, lw=1.8, zorder=4))
            ax.text(np.cos(a) * (L2 + 13), np.sin(a) * (L2 + 13), f"{np.degrees(dv):.0f}°", fontsize=9, color=ACC if a == pick else GREY, ha="center", va="center")
    ax.plot([0, L2], [0, 0], color=INK, lw=1.6, ls="--", zorder=3)
    for L in (L1, L2):
        ax.add_patch(Circle((L, 0), R, fc="none", ec=INK, lw=1.4, ls="--", zorder=4))
    ax.add_patch(Circle((0, 0), r, fc=INK, ec="white", lw=1.2, zorder=6))
    ax.text(0, -15, "적 (반경 9)", ha="center", fontsize=10.5, color=INK)
    ax.annotate("가려는 방향: 두 점 가운데\n하나라도 걸리면 막힌 것", xy=(L2, 0), xytext=(-66, 50), fontsize=10.5, color=INK, arrowprops=dict(arrowstyle="-", color=GREY, lw=0.8), va="center")
    ax.annotate("처음으로 두 점이 모두 열린 방향\n이쪽을 1.2초 동안 유지", xy=(np.cos(pick) * L2, np.sin(pick) * L2), xytext=(-66, -50), fontsize=10.5, color=ACC, fontweight="bold", arrowprops=dict(arrowstyle="-", color=ACC, lw=0.8), va="center")
    ax.text(108, -62, f"검사 거리: 몸 반경 + 14, 몸 반경 + 40  ·  검사 반경: 몸의 85%\n꺾는 각: {', '.join(f'{np.degrees(d):.0f}°' for d in devs)} (좌우 번갈아)", ha="right", fontsize=10, color=INK, linespacing=1.5)
    ax.set_title("Avoid: 눈앞 두 점만 보고, 막혔으면 조금씩 더 꺾습니다", fontsize=14.5, fontweight="bold", color=INK)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.01)
    save(fig, "05_avoid.png")



def grids(d):
    nn = d["nn"]
    b0 = np.array([int(c) for c in d["blk0"]], dtype=np.uint8).reshape(nn, nn)
    b1 = np.array([int(c) for c in d["blk1"]], dtype=np.uint8).reshape(nn, nn)
    fl = np.array(d["flow0"], dtype=np.int64).reshape(nn, nn)
    return b0, b1, fl


NDX = [1, -1, 0, 0, 1, 1, -1, -1]
NDY = [0, 0, 1, -1, 1, -1, 1, -1]


def best_dir(b0, fl, x, y):
    """게임의 NavStep과 같은 규칙: 막힌 칸으로는 못 가고, 대각선은 모서리를 가로지르지 않는다"""
    nn = b0.shape[0]
    best, bd = None, fl[y, x]
    for k in range(8):
        nx, ny = x + NDX[k], y + NDY[k]
        if nx < 0 or ny < 0 or nx >= nn or ny >= nn or b0[ny, nx]:
            continue
        if k >= 4 and (b0[y, nx] or b0[ny, x]):
            continue
        if 0 <= fl[ny, nx] < bd:
            bd, best = fl[ny, nx], k
    return best


def fig_flow(name="wall2"):
    d = load(name)
    b0, b1, fl = grids(d)
    c = d["cell"]; nn = d["nn"]
    px, py = d["player"]
    x0, x1 = int((px - 300) // c), int((px + 300) // c)
    y0, y1 = int((py - 120) // c), int((py + 460) // c)
    fig, ax = plt.subplots(figsize=(10.4, 10.2), facecolor=BG)
    sub = fl[y0:y1 + 1, x0:x1 + 1].astype(float)
    sub[sub < 0] = np.nan
    ax.imshow(sub / 10 * c, extent=(x0 * c, (x1 + 1) * c, (y1 + 1) * c, y0 * c), cmap="Greys", vmin=0, vmax=np.nanmax(sub) / 10 * c * 1.9, interpolation="nearest", zorder=1)
    qx, qy, qu, qv = [], [], [], []
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if b0[y, x]:
                ax.add_patch(Rectangle((x * c, y * c), c, c, fc=GREY, ec=BG, lw=0.6, zorder=2))
                continue
            k = best_dir(b0, fl, x, y)
            if k is None:
                continue
            n = np.hypot(NDX[k], NDY[k])
            qx.append((x + 0.5) * c); qy.append((y + 0.5) * c); qu.append(NDX[k] / n); qv.append(NDY[k] / n)
    ax.quiver(qx, qy, qu, qv, angles="xy", scale_units="xy", scale=1 / (c * 0.62), pivot="mid", color=INK, width=0.0022, headwidth=4.2, headlength=4.6, zorder=3)
    # 적 하나가 따라 내려가는 길 (칸 단위)
    e = min(d["en"], key=lambda e: abs(e["s"][0] - px))
    x, y = int(e["s"][0] // c), int(e["s"][1] // c)
    path = [((x + 0.5) * c, (y + 0.5) * c)]
    for _ in range(400):
        k = best_dir(b0, fl, x, y)
        if k is None:
            break
        x, y = x + NDX[k], y + NDY[k]
        path.append(((x + 0.5) * c, (y + 0.5) * c))
    path = np.array(path)
    ax.plot(path[:, 0], path[:, 1], color=ACC, lw=3.2, zorder=5, solid_capstyle="round")
    ax.add_patch(Circle(path[0], 9, fc=ACC, ec="white", lw=1.2, zorder=6))
    ax.text(path[0][0] + 16, path[0][1], "적", fontsize=12, color=ACC, fontweight="bold", va="center")
    ax.plot(px, py, "*", ms=22, color="white", mec=INK, mew=1.6, zorder=8)
    ax.text(px + 20, py - 8, "플레이어 (거리 0)", fontsize=11.5, color=INK, va="center", zorder=9, bbox=dict(fc="white", ec="none", pad=2.5))
    ax.set_xlim(x0 * c, (x1 + 1) * c); ax.set_ylim((y1 + 1) * c, y0 * c); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_color(LIGHT)
    steps = len(path) - 1
    blocked = int(b0.sum())
    ax.set_title(f"흐름장: 칸마다 플레이어까지의 걸음 거리가 가장 작은 이웃을 가리킵니다\n주황 선은 건물 맞은편 칸에서 화살표만 따라 내려간 {steps}칸", fontsize=13.5, fontweight="bold", color=INK, pad=10)
    fig.text(0.5, 0.022, f"게임이 남긴 격자와 흐름장 그대로입니다 (칸 한 변 {c:.0f} 단위 = {c * 0.06:.1f}m, 전체 {nn} × {nn} = {nn * nn:,}칸 가운데 막힌 칸 {blocked:,}칸). 회색 네모 = 막힌 칸, 바탕이 짙을수록 플레이어에서 멉니다.", ha="center", fontsize=9.6, color=INK)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.915, bottom=0.05)
    save(fig, "06_flow_field.png")
    return {"blocked0": blocked, "blocked1": int(b1.sum()), "cells": nn * nn, "path_steps": steps}


def fig_layers(name="wall2"):
    d = load(name)
    b0, b1, fl = grids(d)
    c = d["cell"]; nn = d["nn"]
    fig, ax = plt.subplots(figsize=(9.6, 10), facecolor=BG)
    img = np.ones((nn, nn, 3))
    only1 = (b1 == 1) & (b0 == 0)
    img[only1] = matplotlib.colors.to_rgb(ACC)
    img[b0 == 1] = matplotlib.colors.to_rgb(INK)
    ax.imshow(img, extent=(0, nn * c, nn * c, 0), interpolation="nearest")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_color(LIGHT)
    n0, n1 = int(b0.sum()), int(b1.sum())
    ax.set_title(f"격자 두 겹: 보병용은 {n0:,}칸, 큰 몸용은 {n1:,}칸이 막힌 칸입니다", fontsize=14, fontweight="bold", color=INK, pad=10)
    fig.text(0.5, 0.03, f"검정 = 두 겹 모두 막힌 칸 (몸 반경 10 기준)   주황 = 큰 몸용(반경 22 기준)에서만 막힌 칸 {n1 - n0:,}칸\n맵 전체 {nn} × {nn}칸, 시드 {d['seed']}. 주황으로 메워진 틈은 전차의 길에서 빠집니다.", ha="center", fontsize=10, color=INK, linespacing=1.5)
    fig.subplots_adjust(left=0.03, right=0.97, top=0.94, bottom=0.085)
    save(fig, "07_two_layers.png")
    return {"blocked0": n0, "blocked1": n1}


def fig_arrivals(name, groups, title, tmax):
    """groups: [[방식0의 기록 이름들], [방식1…], [방식2…]]. 시간에 따라 도착한 적의 수"""
    fig, ax = plt.subplots(figsize=(10.5, 5.6), facecolor=BG)
    ax.set_facecolor("white")
    styles = [dict(color=ACC, lw=2.8), dict(color=GREY, lw=2.2, ls="--"), dict(color=INK, lw=2.8)]
    out = []
    for m, names in enumerate(groups):
        en = [e for n in names for e in load(n)["en"]]
        arr = np.sort([e["arrive"] for e in en if e["arrive"] >= 0])
        ts = np.concatenate([[0], arr, [tmax]])
        ys = np.concatenate([[0], np.arange(1, len(arr) + 1), [len(arr)]])
        ax.step(ts, ys, where="post", label=f"{MODES[m]}: {len(arr)}명 도착, 마지막 {arr[-1]:.0f}초", **styles[m])
        out.append((len(en), len(arr)))
    n = out[0][0]
    ax.axhline(n, color=LIGHT, lw=1)
    ax.text(0.2, n + 1.2, f"전체 {n}명", fontsize=10, color=GREY)
    ax.set_xlim(0, tmax); ax.set_ylim(0, n * 1.08)
    ax.set_xlabel("적을 풀어 놓은 뒤 지난 시간 (초)", fontsize=11, color=INK)
    ax.set_ylabel("플레이어에게 도착한 적 (명)", fontsize=11, color=INK)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(colors=INK)
    ax.set_title(title, fontsize=14, fontweight="bold", color=INK, pad=12)
    ax.legend(loc="lower right", fontsize=11, frameon=False)
    fig.subplots_adjust(left=0.085, right=0.97, top=0.88, bottom=0.12)
    save(fig, name)
    return out



def fig_corner():
    """격자 고치기 전후: 장애물 끝에 걸린 적 하나를 가까이서"""
    old, new = load("map2old"), load("map2")
    fails = [e for e in old["en"] if e["arrive"] < 0]
    if not fails:
        print("map2old: 못 온 적이 없다"); return None
    # 가장 오래 막혀 있던 적
    e0 = max(fails, key=lambda e: e["stuck"])
    e1 = min(new["en"], key=lambda e: (e["s"][0] - e0["s"][0]) ** 2 + (e["s"][1] - e0["s"][1]) ** 2)
    cx, cy = e0["end"]
    c = old["cell"]
    half = 112.5
    x0 = (cx // c) * c + c / 2 - half; y0 = (cy // c) * c + c / 2 - half
    xlim, ylim = (x0, x0 + 2 * half), (y0, y0 + 2 * half)
    fig, axs = plt.subplots(1, 2, figsize=(13, 6.9), facecolor=BG)
    for ax, d, e, ttl in ((axs[0], old, e0, "고치기 전: 칸 한가운데만 검사"), (axs[1], new, e1, "고친 뒤: 한가운데 + 네 귀 쪽 검사")):
        b0, b1, fl = grids(d)
        ax.set_facecolor("white")
        for yy in range(int(ylim[0] // c), int(ylim[1] // c) + 1):
            for xx in range(int(xlim[0] // c), int(xlim[1] // c) + 1):
                if b0[yy, xx]:
                    ax.add_patch(Rectangle((xx * c, yy * c), c, c, fc=LIGHT, ec="white", lw=1, zorder=1))
                else:
                    ax.add_patch(Rectangle((xx * c, yy * c), c, c, fc="white", ec=BG, lw=1, zorder=1))
                    k = best_dir(b0, fl, xx, yy)
                    if k is not None:
                        n = np.hypot(NDX[k], NDY[k])
                        ax.annotate("", xy=((xx + 0.5) * c + NDX[k] / n * 7, (yy + 0.5) * c + NDY[k] / n * 7), xytext=((xx + 0.5) * c - NDX[k] / n * 7, (yy + 0.5) * c - NDY[k] / n * 7), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1), zorder=2)
        for pr in d["props"]:
            if pr["dead"]:
                continue
            if pr["box"]:
                ax.add_patch(Rectangle((pr["x"] - pr["hw"], pr["y"] - pr["hh"]), 2 * pr["hw"], 2 * pr["hh"], fc=INK, ec="none", zorder=3))
            else:
                ax.add_patch(Circle((pr["x"], pr["y"]), pr["r"] * 0.9, fc=INK, ec="none", zorder=3))
        t = np.array(e["trail"])
        ok = e["arrive"] >= 0
        ax.plot(t[:, 0], t[:, 1], color=INK if ok else ACC, lw=2.4, zorder=5)
        if not ok:
            ax.add_patch(Circle(e["end"], 9, fc=ACC, ec="white", lw=1.2, zorder=6, alpha=0.9))
        ax.set_xlim(*xlim); ax.set_ylim(ylim[1], ylim[0]); ax.set_aspect("equal")
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(LIGHT)
        sub = f"{e['stuck']:.0f}초 동안 이 자리에 걸려 있었습니다" if not ok else f"걸리지 않고 지나가 {e['arrive']:.1f}초에 도착했습니다"
        ax.set_title(f"{ttl}\n{sub}", fontsize=13, fontweight="bold", color=ACC if not ok else INK, pad=8)
    fig.text(0.5, 0.03, "검정 = 실제 장애물   옅은 회색 = 격자가 막힌 칸으로 본 곳   화살표 = 흐름장   주황 원 = 걸린 적(몸 반경 9)   한 칸 = 25 단위(1.5m)", ha="center", fontsize=10, color=INK)
    fig.subplots_adjust(left=0.015, right=0.985, top=0.88, bottom=0.07, wspace=0.04)
    save(fig, "11_corner_fix.png")
    return {"old_fail": len(fails), "new_fail": sum(1 for e in new["en"] if e["arrive"] < 0), "stuck": e0["stuck"], "start": e0["s"]}


def fig_bounds_loop():
    fig, ax = plt.subplots(figsize=(12.5, 6.3), facecolor=BG)
    ax.set_xlim(0, 12.5); ax.set_ylim(0.6, 6.2); ax.axis("off")
    items = [(0.4, 3.3, "동작을 계산한 적이 없음", "경계 반지름 2cm (발밑)"), (4.7, 3.3, "가림 판정에서 탈락", "2cm 상자가 바닥에 가려짐"),
             (4.7, 1.0, "그려지지 않음", "몸도 그림자도 없음"), (0.4, 1.0, "동작을 계산하지 않음", "그려질 때만 계산하는 설정")]
    for x, y, t, sub in items:
        ax.add_patch(FancyBboxPatch((x, y), 3.5, 1.3, boxstyle="round,pad=0.02,rounding_size=0.08", fc="white", ec=ACC, lw=1.8))
        ax.text(x + 1.75, y + 0.83, t, ha="center", va="center", fontsize=12.5, fontweight="bold", color=INK)
        ax.text(x + 1.75, y + 0.38, sub, ha="center", va="center", fontsize=10, color=GREY)
    arrow(ax, (3.9, 3.95), (4.7, 3.95), col=ACC)
    arrow(ax, (6.45, 3.3), (6.45, 2.3), col=ACC)
    arrow(ax, (4.7, 1.65), (3.9, 1.65), col=ACC)
    arrow(ax, (2.15, 2.3), (2.15, 3.3), col=ACC)
    ax.text(4.3, 2.8, "빠져나오지\n못하는 고리", ha="center", va="center", fontsize=11, color=ACC, fontweight="bold", linespacing=1.4)
    ax.add_patch(FancyBboxPatch((9.0, 3.3), 3.2, 1.3, boxstyle="round,pad=0.02,rounding_size=0.08", fc=INK, ec=INK, lw=1.8))
    ax.text(10.6, 4.13, "고친 것", ha="center", va="center", fontsize=12.5, fontweight="bold", color="white")
    ax.text(10.6, 3.68, "만들 때 선 자세를 한 번 계산", ha="center", va="center", fontsize=10, color="white")
    ax.plot([10.6, 10.6, 2.15], [4.62, 5.05, 5.05], color=INK, lw=1.8, ls="--")
    arrow(ax, (2.15, 5.05), (2.15, 4.64), col=INK, ls="--")
    ax.text(6.4, 5.2, "고리의 첫 칸을 끊습니다", ha="center", fontsize=10, color=INK)
    ax.text(10.6, 2.85, "경계 반지름 2cm → 129cm", ha="center", fontsize=11, color=INK, fontweight="bold")
    ax.text(0.4, 5.75, "병사 모델이 가끔 안 보이던 이유", fontsize=14.5, fontweight="bold", color=INK)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    save(fig, "13_bounds_loop.png")


def fig_curl():
    """손가락 뼈가 없는 손을 접는 방법: 손 정점을 옆에서 본 모습 (왼손)"""
    h = json.load(open(os.path.join(HERE, "data", "hands.json")))
    c = json.load(open(os.path.join(HERE, "data", "curl.json")))
    V = np.array(h["verts"]); V = V[V[:, 1] == 0]
    W = np.array(h["bones"]["mixamorig_LeftHand"]["p"])
    so = [x for x in c["sockets"] if x["name"] == "grip_l"][0]
    d, n, C = np.array(so["x"]), np.array(so["z"]), np.array(so["p"])
    new = {int(r[0]): np.array(r[1:4]) for r in c["verts"]}
    P = V[:, 3:6]
    Q = np.array([new.get(int(V[k, 0]), P[k]) for k in range(len(V))])
    moved = np.array([int(V[k, 0]) in new for k in range(len(V))])
    keep = V[:, 2] > 0.5
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 5.2), facecolor=BG, sharey=True)
    for ax, X, ttl in ((axs[0], P, "원본: 펴진 손"), (axs[1], Q, "접은 뒤: 쥔 손")):
        ax.set_facecolor("white")
        a, b = (X - W) @ d * 100, (X - W) @ n * 100
        ax.scatter(a[keep & ~moved], b[keep & ~moved], s=34, c=GREY, label="그대로 둔 정점 (손목·손바닥)")
        ax.scatter(a[keep & moved], b[keep & moved], s=34, c=ACC, label="옮긴 정점 (손가락·엄지)")
        if X is Q:
            ax.add_patch(Circle(((C - W) @ d * 100, (C - W) @ n * 100), 2.5, fill=False, ec=INK, lw=1.6, ls="--"))
            ax.text((C - W) @ d * 100, (C - W) @ n * 100, "쥔 것의\n중심", ha="center", va="center", fontsize=9, color=INK)
        ax.set_aspect("equal"); ax.set_xlim(-3, 22); ax.set_ylim(-6, 11)
        ax.set_title(ttl, fontsize=13, fontweight="bold", color=INK)
        ax.set_xlabel("손목에서 손끝 쪽으로 (cm)", fontsize=10, color=INK)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.grid(True, lw=0.4, color=LIGHT)
    axs[0].set_ylabel("손바닥이 보는 쪽으로 (cm)", fontsize=10, color=INK)
    axs[0].legend(fontsize=9, loc="upper left", frameon=False)
    fig.suptitle("손가락 뼈가 없어 정점을 직접 접었습니다 (왼손을 옆에서 본 모습)", fontsize=14, fontweight="bold", color=INK)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.86, bottom=0.12, wspace=0.05)
    save(fig, "15_hand_curl.png")
    return {"moved": int(sum(len(c["verts"]) for _ in [0])), "hand_verts": int(len(V))}


def table(label, names):
    print(f"\n[{label}]")
    print("방식 | 도착 | 평균 도착(초) | 가장 늦은 도착(초) | 걸은 거리/직선 거리 | 막혀 있던 시간 평균(초)")
    out = []
    for m, n in enumerate(names):
        d = load(n); s = stats(d)
        en = d["en"]
        ratio = np.mean([e["len"] / max(1.0, e["d0"] - d["arr"]) for e in en if e["arrive"] >= 0]) if s["arrived"] else float("nan")
        print(f"{MODES[m]} | {s['arrived']}/{s['n']} | {s['mean_t']:.2f} | {s['max_t']:.2f} | {ratio:.3f} | {s['stuck']:.2f}   (격자 {d.get('grid_ms')} ms, 흐름장 {d.get('flow_ms')} ms)")
        out.append(s)
    return out


if __name__ == "__main__":
    CROP = (0.30, 0.40, 0.70, 0.98)
    # 화면
    grid_shots("01_before_after.png", [[("nav_wall0_2.png", "직선 추격 · 10초 뒤", True), ("nav_wall2_2.png", "길찾기 + 회피 · 10초 뒤", False)]], CROP)
    grid_shots("03_capture_sequence.png", [
        [("nav_wall0_0.png", "직선 추격 · 0.5초", True), ("nav_wall0_1.png", "5초", True), ("nav_wall0_2.png", "10초", True)],
        [("nav_wall1_0.png", "눈앞 회피 · 0.5초", False), ("nav_wall1_1.png", "5초", False), ("nav_wall1_2.png", "10초", False)],
        [("nav_wall2_0.png", "길찾기 + 회피 · 0.5초", False), ("nav_wall2_1.png", "5초", False), ("nav_wall2_2.png", "10초", False)]], CROP, cellw=520)
    stack("07_flow_ingame.png", [("nav_wallviz_1.png", "게임 화면에 그린 격자와 흐름장", False)])
    # 도식과 기록
    fig_stuck(); fig_pipeline(); fig_avoid()
    print(fig_flow()); print(fig_layers())
    trails3("09_map_trails.png", "map", 1500, "맵 전체에 150 단위 간격으로 세운 적을 가운데 플레이어에게 보낸 기록 (50초)", "선 = 적이 지나간 길, 주황 = 50초 안에 도착하지 못한 적 (X는 마지막 위치). 회색 = 지형물. 도착한 적은 치워서 뒤에 오는 적을 막지 않게 했습니다.")
    print(fig_arrivals("10_arrivals.png", [["map0"], ["map1"], ["map2"]], "시간에 따른 도착 수: 직선 추격은 뒤처지는 적이 남습니다", 50))
    print(fig_corner())
    fig_bounds_loop()
    BODY = (0.36, 0.33, 0.66, 0.70)
    grid_shots("12_model_before_after.png", [[("nav_body0_1_0.png", "고치기 전 · 시작 0.5초", True), ("nav_body1_1_0.png", "고친 뒤 · 시작 0.5초", False)]], BODY)
    HAND = (0.28, 0.13, 0.66, 0.74)
    grid_shots("14_grip_before_after.png", [
        [("nav_go_ar1_0.png", "전 · 돌격소총", True), ("nav_go_rail1_0.png", "전 · 저격총", True), ("nav_go_lmg1_0.png", "전 · 기관총", True)],
        [("nav_gn_ar1_0.png", "후 · 돌격소총", False), ("nav_gn_rail1_0.png", "후 · 저격총", False), ("nav_gn_lmg1_0.png", "후 · 기관총", False)]], HAND, cellw=520)
    print(fig_curl())
    table("건물 뒤 장면 (추격)", ["wall0", "wall1", "wall2"])
    table("맵 전체 (추격, 흐름장)", ["map0", "map1", "map2"])
    table("건물 뒤 장면 (수색, A*)", ["wallsus0", "wallsus1", "wallsus2"])
    table("맵 전체 (수색, A*)", ["mapsus0", "mapsus1", "mapsus2"])
    s = stats(load("map2old")); print("\n맵 전체, 고치기 전 격자(-morsenavfix=0):", s)
