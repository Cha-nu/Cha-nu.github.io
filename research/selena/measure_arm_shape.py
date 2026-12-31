"""어깨에서 손목까지 팔 굵기가 어떻게 변하는지 잰다.

arm_width.json은 왼팔을 팔 방향에 수직으로 자른 단면의 크기다(mm).
  place: 0은 어깨, 1은 팔꿈치, 2는 손목
  front, side: 정면에서 본 폭, 옆에서 본 폭
  hand:  손목에서 손가락이 갈라지는 곳까지와, 거기서 가운뎃손가락 끝까지의 길이
  middle: 단면의 가운데가 뼈에서 벗어난 거리. bent는 위팔이 휘어 보이던 버전, now는 지금
  reach: 손목에서 엄지 끝까지와, 손목에서 가운뎃손가락 끝까지의 길이

사용법: python3 measure_arm_shape.py [그림.png]
"""

import json
import pathlib
import sys

DATA = json.loads((pathlib.Path(__file__).parent / "arm_width.json").read_text())
UPPER, LOWER = (0.5, 1.0), (1.0, 1.5)


def part(name, span):
    return [r for r in DATA[name] if span[0] <= r[0] <= span[1]]


def main():
    for name, label in (("before", "이전"), ("now", "지금")):
        thin = min(part(name, UPPER), key=lambda r: r[1])
        full = max(part(name, LOWER), key=lambda r: r[1])
        palm, finger = DATA["hand"][name]
        print(
            f"{label}: 위팔에서 가장 가는 곳 {thin[1]}mm(자리 {thin[0]}), 아래팔에서 가장 굵은 곳 {full[1]}mm(자리 {full[0]}), "
            f"팔꿈치 {next(r[1] for r in DATA[name] if r[0] == 1.0)}mm, "
            f"가는 곳이 굵은 곳의 {100 * thin[1] / full[1]:.0f}%"
        )
        print(f"  손바닥 {palm:.0f}mm, 가운뎃손가락 {finger:.0f}mm, 손바닥의 {100 * finger / palm:.0f}%")
        print(f"  손목에서 엄지 끝 {DATA['reach'][name][0]:.0f}mm, 가운뎃손가락 끝 {DATA['reach'][name][1]:.0f}mm")

    for name, label in (("bent", "휘어 보이던 위팔"), ("now", "지금")):
        far = max((r for r in DATA["middle"][name] if r[0] <= 1), key=lambda r: abs(r[1]))
        print(f"{label}: 살의 가운데가 뼈에서 가장 멀리 벗어난 거리 {abs(far[1]):.1f}mm(자리 {far[0]})")


def draw(path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager

    for f in font_manager.findSystemFonts():
        if "NotoSansCJK" in f:
            font_manager.fontManager.addfont(f)
    plt.rcParams["font.family"] = "Noto Sans CJK KR"
    fig, ax = plt.subplots(figsize=(8, 4.6), dpi=160, facecolor="#f4f4f4")
    ax.set_facecolor("#f4f4f4")
    for name, color, lw in (("before", "#8a8a8a", 2), ("now", "#d9480f", 2.4)):
        rows = [r for r in DATA[name] if r[0] <= 1.9]
        ax.plot([r[0] for r in rows], [r[1] for r in rows], color=color, lw=lw, solid_capstyle="round")
    old = dict((r[0], r[1]) for r in DATA["before"])
    new = dict((r[0], r[1]) for r in DATA["now"])
    line = lambda c: dict(arrowstyle="-", color=c)
    ax.annotate("이전", (1.05, old[1.05]), (1.16, 53.5), color="#333333", fontsize=13, arrowprops=line("#8a8a8a"))
    ax.annotate("지금", (0.8, new[0.8]), (0.84, 31.5), color="#333333", fontsize=13, arrowprops=line("#d9480f"))
    ax.axvline(1, color="#cfcfcf", lw=1, zorder=0)
    ax.set_xticks([0.3, 1, 1.9], ["어깨 쪽", "팔꿈치", "손목 쪽"])
    ax.set_xlim(0.25, 1.95)
    ax.set_ylim(22, 56)
    ax.set_ylabel("정면에서 본 팔 폭 (mm)", color="#444444", fontsize=11)
    ax.set_title("이전 팔은 팔꿈치 바로 아래가 51mm로 가장 굵었다", loc="left", fontsize=14, color="#222222", pad=12)
    ax.grid(axis="y", color="#dddddd", lw=0.7)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0, colors="#555555", labelsize=11)
    fig.tight_layout()
    fig.savefig(path, facecolor=fig.get_facecolor())


if __name__ == "__main__":
    main()
    if len(sys.argv) > 1:
        draw(sys.argv[1])
