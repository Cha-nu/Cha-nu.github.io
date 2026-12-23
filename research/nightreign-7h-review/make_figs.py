"""엘든 링 밤의 통치자 7시간 플레이 후기 글의 그림과 수치.

직접 잰 값이 아니라 외부 자료를 옮겨 그린 그림입니다. 출처는 README.md에 있습니다.
- 레벨업 비용: Shacknews 표 (2025-05-29)
- 하루 시간표: eldenring.wiki.gg Night's Tide, Mobalytics
- 동시 접속자: SteamCharts 월별 표 (2026-12-23 확인)
실행: python make_figs.py   (fig/ 에 그림, 표준 출력에 본문 수치)
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image, ImageFilter

_names = {f.name for f in font_manager.fontManager.ttflist}
if "Noto Sans CJK KR" in _names:
    plt.rcParams["font.family"] = "Noto Sans CJK KR"
else:
    for p in ("C:/Windows/Fonts/NotoSansKR-Regular.ttf", "C:/Windows/Fonts/NotoSansKR-Bold.ttf"):
        if Path(p).exists():
            font_manager.fontManager.addfont(p)
    plt.rcParams["font.family"] = ["Noto Sans KR", "Malgun Gothic"]
plt.rcParams["axes.unicode_minus"] = False

HERE = Path(__file__).parent
OUT = HERE / "fig"
OUT.mkdir(exist_ok=True)

BG = "#f2f2f2"
GRAY = "#b5b9c0"
DARK = "#333333"
SUB = "#666666"
ACCENT = "#3b6fd6"  # 밤의 파란색

# ---------------------------------------------------------------- 레벨업 비용
# 레벨 N에 도달하는 데 드는 룬 (레벨 2부터 15까지)
COST = [3698, 7922, 12348, 16978, 21818, 26869, 32137, 37624,
        43335, 49271, 55439, 61840, 68479, 75358]
LEVELS = list(range(2, 16))


def fig_level():
    total = sum(COST)
    cum, s = [], 0
    for c in COST:
        s += c
        cum.append(s)
    diffs = [b - a for a, b in zip(COST, COST[1:])]
    last3 = sum(COST[-3:])
    # 누적이 절반을 넘는 레벨
    half_lv = next(lv for lv, c in zip(LEVELS, cum) if c >= total / 2)
    print(f"[레벨] 합계 {total:,}룬, 레벨 15 비용/레벨 2 비용 = {COST[-1] / COST[0]:.1f}배")
    print(f"[레벨] 레벨당 비용 증가폭 {min(diffs):,}~{max(diffs):,}룬")
    print(f"[레벨] 마지막 3레벨(13~15) {last3:,}룬 = {last3 / total * 100:.1f}%")
    print(f"[레벨] 누적 절반({total / 2:,.0f})을 넘는 레벨: {half_lv} (누적 {cum[half_lv - 2]:,})")
    # 탐색 시간: 하루 14분씩 이틀 (밤의 보스 전투 시간은 뺌)
    print(f"[레벨] 28분 안에 레벨 15 = 분당 {total / 28:,.0f}룬, 레벨 12 = 분당 {cum[10] / 28:,.0f}룬")
    for lv in (8, 10, 11, 12):
        print(f"[레벨] 레벨 {lv} 누적 {cum[lv - 2]:,}룬 = {cum[lv - 2] / total * 100:.1f}%")

    fig, ax = plt.subplots(figsize=(11, 5.8), facecolor=BG)
    ax.set_facecolor(BG)
    colors = [ACCENT if lv >= 13 else GRAY for lv in LEVELS]
    ax.bar(LEVELS, COST, color=colors, width=0.72)
    for lv, c in zip(LEVELS, COST):
        ax.text(lv, c + 1200, f"{c / 1000:.1f}", ha="center", va="bottom", fontsize=10,
                color=ACCENT if lv >= 13 else SUB)
    ax.set_xticks(LEVELS)
    ax.set_xlabel("도달 레벨", fontsize=12, color=DARK)
    ax.set_ylabel("그 레벨에 드는 룬 (천)", fontsize=12, color=DARK)
    ax.set_yticks(range(0, 90001, 20000))
    ax.set_yticklabels([f"{v // 1000}" for v in range(0, 90001, 20000)])
    ax.set_ylim(0, 90000)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(colors=SUB)
    ax.text(2.0, 80000, f"레벨 13~15 세 번이 {last3:,}룬,\n전체의 {last3 / total * 100:.0f}%", fontsize=12.5,
            color=ACCENT, fontweight="bold", va="top", ha="left")
    ax.set_title(f"레벨 15까지 {total:,}룬, 비용은 레벨마다 약 4천~7천 룬씩 늘어납니다",
                 fontsize=15, fontweight="bold", color=DARK, pad=14, loc="left")
    fig.text(0.01, 0.01, "자료: Shacknews 레벨별 룬 표 (2025-05-29). 직접 잰 값이 아닙니다.",
             fontsize=9, color=SUB)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "03_level_cost.png", dpi=160, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------- 하루 시간표
def fig_day():
    # (시작 분, 끝 분, 이름, 강조 여부)
    segs = [
        (0.0, 4.5, "자유 탐색\n4분 30초", False),
        (4.5, 7.5, "첫 번째 수축\n3분", True),
        (7.5, 11.0, "좁아진 원 안 탐색\n3분 30초", False),
        (11.0, 14.0, "두 번째 수축\n3분", True),
    ]
    print("[하루] 수축 중인 시간 6분 / 14분 = %.0f%%" % (6 / 14 * 100))
    fig, ax = plt.subplots(figsize=(11, 3.9), facecolor=BG)
    ax.set_facecolor(BG)
    for a, b, name, hot in segs:
        ax.barh(0, b - a, left=a, height=0.9, color=ACCENT if hot else GRAY, edgecolor=BG, lw=2)
        ax.text((a + b) / 2, 0, name, ha="center", va="center", fontsize=11.5,
                color="white" if hot else DARK, fontweight="bold" if hot else "normal")
    ax.barh(0, 2.4, left=14.0, height=0.9, color=DARK, edgecolor=BG, lw=2)
    ax.text(15.2, 0, "밤의 보스\n(길이 제한 없음)", ha="center", va="center", fontsize=11.5, color="white",
            fontweight="bold")
    ticks = [0, 4.5, 7.5, 11.0, 14.0]
    ax.set_xticks(ticks)
    ax.set_xticklabels(["0:00", "4:30", "7:30", "11:00", "14:00"], fontsize=11, color=SUB)
    ax.set_yticks([])
    ax.set_xlim(0, 16.4)
    ax.set_ylim(-0.6, 0.6)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.set_xlabel("하루가 시작된 뒤 지난 시간 (분:초)", fontsize=11.5, color=DARK)
    ax.set_title("하루 14분 중 6분은 원이 줄어드는 시간입니다",
                 fontsize=15, fontweight="bold", color=DARK, pad=12, loc="left")
    fig.text(0.01, 0.01,
             "자료: eldenring.wiki.gg Night's Tide(4:30, 11:00), Mobalytics(구간 길이). 1일차와 2일차가 같습니다. "
             "하루 길이를 15분으로 적은 자료도 있습니다.",
             fontsize=9, color=SUB)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / "04_day_timeline.png", dpi=160, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------- 동시 접속자
# SteamCharts 월별 평균 동시 접속자 (2025-06 ~ 2026-11)
MONTHS = ["25-06", "25-07", "25-08", "25-09", "25-10", "25-11", "25-12",
          "26-01", "26-02", "26-03", "26-04", "26-05", "26-06", "26-07",
          "26-08", "26-09", "26-10", "26-11"]
AVG = [112893.24, 45167.09, 38514.50, 32111.42, 20237.24, 17848.05, 46765.01,
       40983.06, 26963.48, 20939.03, 19149.25, 19282.02, 18254.88, 17756.90,
       16130.61, 14684.11, 13219.24, 10975.05]


def fig_players():
    print(f"[접속] 2025-06 {AVG[0]:,.0f} -> 2026-11 {AVG[-1]:,.0f} = {AVG[-1] / AVG[0] * 100:.1f}%")
    print(f"[접속] 2025-11 {AVG[5]:,.0f} -> 2025-12 {AVG[6]:,.0f} = {AVG[6] / AVG[5]:.2f}배")
    print(f"[접속] 2025-12 {AVG[6]:,.0f} -> 2026-11 {AVG[-1]:,.0f} = {AVG[-1] / AVG[6] * 100:.1f}%")
    print(f"[접속] 2025-11 대비 2026-11 = {AVG[-1] / AVG[5] * 100:.1f}%")
    x = list(range(len(MONTHS)))
    fig, ax = plt.subplots(figsize=(11, 5.8), facecolor=BG)
    ax.set_facecolor(BG)
    colors = [ACCENT if m == "25-12" else GRAY for m in MONTHS]
    ax.bar(x, AVG, color=colors, width=0.72)
    ax.set_xticks(x)
    ax.set_xticklabels(MONTHS, fontsize=9.5, color=SUB)
    ax.set_yticks(range(0, 120001, 20000))
    ax.set_yticklabels([f"{v // 10000}만" if v else "0" for v in range(0, 120001, 20000)], color=SUB)
    ax.set_ylabel("월 평균 동시 접속자 (명)", fontsize=12, color=DARK)
    ax.set_xlabel("연-월", fontsize=12, color=DARK)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.text(0.45, AVG[0], f"출시 첫 달\n{AVG[0]:,.0f}명", fontsize=11, color=SUB, va="top", ha="left")
    ax.annotate(f"DLC 출시 (2025-12-04)\n{AVG[6]:,.0f}명", xy=(6, AVG[6]), xytext=(6.6, 78000),
                fontsize=12, color=ACCENT, fontweight="bold", ha="left",
                arrowprops=dict(arrowstyle="-", color=ACCENT, lw=1.4))
    ax.text(17, AVG[-1] + 3000, f"{AVG[-1]:,.0f}명", fontsize=11, color=DARK, ha="center", va="bottom",
            fontweight="bold")
    ax.set_title("월 평균 동시 접속자는 DLC가 나온 달에 2.6배로 뛰었고, 11달 뒤에는 그 23%입니다",
                 fontsize=14.5, fontweight="bold", color=DARK, pad=14, loc="left")
    fig.text(0.01, 0.01, "자료: SteamCharts 월별 평균 (Steam만, 2026-12-23 확인). 콘솔 이용자는 들어 있지 않습니다.",
             fontsize=9, color=SUB)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "05_players.png", dpi=160, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------- 스크린샷
def shots():
    """다른 플레이어의 닉네임이 보이는 곳을 흐리게 한 사본을 만듭니다."""
    a = HERE / "shot_a.png"
    b = HERE / "shot_b.png"
    if a.exists():
        Image.open(a).convert("RGB").save(OUT / "01_title.png")
    if b.exists():
        im = Image.open(b).convert("RGB")
        box = (15, 425, 150, 510)  # 화면 왼쪽의 동료 이름표
        im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(14)), box)
        im.save(OUT / "02_map.png")


if __name__ == "__main__":
    fig_level()
    fig_day()
    fig_players()
    shots()
