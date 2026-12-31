"""맨발 다리의 폭이 종아리에서 발목까지 어떻게 가늘어지는지 잰다.

leg_profile.json은 모델을 1cm 높이마다 자른 단면의 크기다(mm, 바닥이 0).
  before: 부츠에 맞춘 정강이에 발만 붙인 상태
  now:    맨발용 정강이를 따로 만들고 발 크기와 무릎 높이를 맞춘 지금
  lengths: 고관절에서 무릎, 무릎에서 발목까지의 거리와 앞뒤로 잰 발 길이, 부츠의 바깥 길이(mm)
           too_long은 발을 한 번 너무 길게 키웠을 때의 값

사용법: python3 measure_leg.py [그림.png]
"""

import json
import pathlib
import sys

DATA = json.loads((pathlib.Path(__file__).parent / "leg_profile.json").read_text())
SPANS = [(320, 230), (230, 180), (180, 100)]


def width(name, h):
    return next(w for x, w, _ in DATA[name] if x == h)


def main():
    for name, label in (("before", "이전"), ("now", "지금")):
        print(label)
        for top, low in SPANS:
            a, b = width(name, top), width(name, low)
            print(f"  높이 {top}에서 {low}mm: 폭 {a}에서 {b}mm, 1cm마다 {(a - b) / (top - low) * 10:.1f}mm")
        thigh, lower, foot = DATA["lengths"][name]
        print(f"  허벅지 {thigh}mm, 무릎 아래 {lower}mm, 발 길이 {foot:.0f}mm")
    print(f"너무 길었을 때 발 길이 {DATA['lengths']['too_long'][2]:.0f}mm")
    print(f"부츠 바깥 길이 {DATA['lengths']['boot_outside']:.0f}mm")


def draw(path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager

    for f in font_manager.findSystemFonts():
        if "NotoSansCJK" in f:
            font_manager.fontManager.addfont(f)
    plt.rcParams["font.family"] = "Noto Sans CJK KR"
    plt.rcParams["axes.unicode_minus"] = False
    fig, ax = plt.subplots(figsize=(8, 5.6), dpi=160, facecolor="#f4f4f4")
    ax.set_facecolor("#f4f4f4")
    ax.axhspan(180, 230, color="#e6e6e6", lw=0)
    for name, color, lw in (("before", "#8a8a8a", 2), ("now", "#d9480f", 2.4)):
        rows = [r for r in DATA[name] if 80 <= r[0] <= 400]
        ax.plot([r[1] for r in rows], [r[0] for r in rows], color=color, lw=lw, solid_capstyle="round")
    ax.annotate("이전", (width("before", 190), 190), (57.5, 176), color="#333333", fontsize=13, arrowprops=dict(arrowstyle="-", color="#8a8a8a"))
    ax.annotate("지금", (width("now", 190), 190), (39.2, 200), color="#333333", fontsize=13, arrowprops=dict(arrowstyle="-", color="#d9480f"))
    ax.text(77.5, 205, "부츠 목에 맞춘 구간", color="#555555", fontsize=11, ha="right", va="center")
    ax.set_xlim(32, 79)
    ax.set_ylim(80, 400)
    ax.set_xlabel("정면에서 본 다리 폭 (mm)", color="#444444", fontsize=11)
    ax.set_ylabel("바닥에서 높이 (mm)", color="#444444", fontsize=11)
    ax.set_title("이전 다리는 높이 180mm 아래에서 갑자기 가늘어졌다", loc="left", fontsize=14, color="#222222", pad=12)
    ax.grid(color="#dddddd", lw=0.7)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0, colors="#555555")
    fig.tight_layout()
    fig.savefig(path, facecolor=fig.get_facecolor())


if __name__ == "__main__":
    main()
    if len(sys.argv) > 1:
        draw(sys.argv[1])
