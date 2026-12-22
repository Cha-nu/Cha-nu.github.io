"""[ProjectB] Godot → Unreal 5.9 포팅 개발일지의 그림을 만든다.

- 비교 그림: Godot판 자동 점검 캡처(위)와 언리얼판 자동 점검 캡처(아래)를 세로로 붙인다.
- 도식: 포팅 파이프라인, 좌표 변환, 게임 흐름, HUD 그리기·클릭 판정.

사용: python make_figs.py <Godot 캡처 폴더> <언리얼 Saved/Screenshots 폴더> <출력 폴더>
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Polygon
from matplotlib import font_manager

GD, UE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
FONT_B = "C:/Windows/Fonts/NotoSansKR-Bold.ttf"
FONT_R = "C:/Windows/Fonts/NotoSansKR-Regular.ttf"
for f in (FONT_B, FONT_R):
    font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans KR"
ACC = "#e8830c"   # 강조색 하나
INK = "#22262b"
GREY = "#8a9099"
BG = "#eef0f2"


def tag(im, text, col):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_B, 26)
    w = d.textlength(text, font=f) + 36
    d.rectangle([0, 0, w, 46], fill=col)
    d.text((18, 4), text, font=f, fill="white")


def compare(name, gd_file, ue_file, w=1280):
    a = Image.open(os.path.join(GD, gd_file)).convert("RGB")
    b = Image.open(os.path.join(UE, ue_file)).convert("RGB")
    a = a.resize((w, round(a.height * w / a.width)), Image.LANCZOS)
    b = b.resize((w, round(b.height * w / b.width)), Image.LANCZOS)
    tag(a, "Godot 4.7 (원본)", (70, 78, 88))
    tag(b, "Unreal 5.9 (포팅)", (232, 131, 12))
    out = Image.new("RGB", (w, a.height + b.height + 8), (238, 240, 242))
    out.paste(a, (0, 0)); out.paste(b, (0, a.height + 8))
    out.save(os.path.join(OUT, name), optimize=True)
    print(name, out.size)


def single(name, src, w=1280):
    a = Image.open(os.path.join(UE, src)).convert("RGB")
    a = a.resize((w, round(a.height * w / a.width)), Image.LANCZOS)
    a.save(os.path.join(OUT, name), optimize=True)
    print(name, a.size)


def box(ax, x, y, w, h, text, sub="", hot=False, fs=13):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=ACC if hot else "white", ec=ACC if hot else GREY, lw=1.6))
    ax.text(x + w / 2, y + h / 2 + (0.13 if sub else 0), text, ha="center", va="center", fontsize=fs, fontweight="bold", color="white" if hot else INK)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 0.2, sub, ha="center", va="center", fontsize=9.5, color="white" if hot else GREY)


def arrow(ax, x0, y0, x1, y1, text="", col=GREY, rad=0.0, dy=0.14, dx=0.0):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=16, lw=1.6, color=col, connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy, text, ha="center", va="bottom", fontsize=9.5, color=col, bbox=dict(fc=BG, ec="none", pad=1.5))


def canvas(w, h, title):
    fig, ax = plt.subplots(figsize=(w, h), dpi=130)
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    ax.text(0.25, h - 0.4, title, fontsize=15, fontweight="bold", color=INK, va="center")
    return fig, ax


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), facecolor=BG, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print(name)


def fig_pipeline():
    fig, ax = canvas(13.6, 6.2, "원본 자료는 Godot 쪽에 두고, 언리얼은 내보낸 결과만 읽는다")
    ax.text(0.3, 5.05, "Godot 프로젝트", fontsize=11, color=GREY)
    ax.text(10.3, 5.05, "Unreal 5.9 프로젝트", fontsize=11, color=ACC)
    rows = [
        (3.75, "코드로 빚은 모델\n(modelkit · Blender glb)", "ue_export.gd", "메시 + models.json", "ImportMeshes", "스태틱 메시 398개"),
        (2.5, "데이터 표 (csv 12개)", "복사", "MorseData/*.csv", "실행 때 읽음", "무기 · 적 · 지원요청 · 스테이지"),
        (1.25, "UI 재질 · 아이콘 (png)", "복사", "MorseData/ui/*.png", "실행 때 읽음", "9-slice 패널 · 버튼 · 탭"),
        (0.0, "2D 시뮬레이션 · HUD\n(GDScript)", "손으로 옮김", "C++\n(AMorseGame · SMorseHud)", "빌드", "같은 규칙 · 같은 화면"),
    ]
    for y, a, how, mid, how2, res in rows:
        box(ax, 0.3, y + 0.1, 3.1, 0.95, a, fs=10.5)
        box(ax, 5.2, y + 0.1, 3.2, 0.95, mid, fs=10.5)
        box(ax, 10.3, y + 0.1, 3.1, 0.95, res, hot=True, fs=10.5)
        arrow(ax, 3.5, y + 0.57, 5.1, y + 0.57, how)
        arrow(ax, 8.5, y + 0.57, 10.2, y + 0.57, how2, col=ACC)
    save(fig, "02_pipeline.png")


def fig_coords():
    fig, ax = canvas(11, 5.2, "게임 규칙은 2D 좌표로 돌리고, 그릴 때만 언리얼 좌표로 바꾼다 (1단위 = 6cm)")
    # 왼쪽: Godot 2D 시뮬레이션 (x 오른쪽, y 아래)
    ox, oy = 1.0, 3.9
    ax.add_patch(FancyBboxPatch((0.6, 0.6), 4.0, 3.7, boxstyle="round,pad=0.02,rounding_size=0.05", fc="white", ec=GREY, lw=1.2))
    arrow(ax, ox, oy, ox + 3.0, oy, "", INK); arrow(ax, ox, oy, ox, oy - 2.8, "", INK)
    ax.text(ox + 3.1, oy, "x", fontsize=13, va="center", color=INK); ax.text(ox, oy - 3.0, "y", fontsize=13, ha="center", va="top", color=INK)
    ax.add_patch(Circle((ox + 1.8, oy - 1.5), 0.12, color=ACC))
    ax.text(ox + 2.0, oy - 1.5, "(x, y)\n높이 h", fontsize=11, va="center", color=INK)
    ax.text(2.6, 0.25, "시뮬레이션 좌표 (Godot판 그대로)", ha="center", fontsize=10.5, color=GREY)
    # 오른쪽: 언리얼 (X 앞, Y 오른쪽, Z 위) — 위에서 본 그림
    ux, uy = 8.0, 1.2
    ax.add_patch(FancyBboxPatch((6.4, 0.6), 4.0, 3.7, boxstyle="round,pad=0.02,rounding_size=0.05", fc="white", ec=ACC, lw=1.2))
    arrow(ax, ux, uy, ux, uy + 2.8, "", ACC); arrow(ax, ux, uy, ux + 2.0, uy, "", ACC)
    ax.text(ux, uy + 2.9, "X (앞)", fontsize=12, ha="center", va="bottom", color=ACC); ax.text(ux + 2.05, uy, "Y", fontsize=12, va="center", color=ACC)
    ax.add_patch(Circle((ux + 1.2, uy + 1.3), 0.12, color=ACC))
    ax.text(ux - 1.45, uy + 1.3, "(-6y, 6x, h)", fontsize=11, va="center", color=INK)
    ax.text(8.4, 0.25, "언리얼 월드 좌표 (cm, 위에서 본 모습)", ha="center", fontsize=10.5, color=ACC)
    arrow(ax, 4.75, 2.45, 6.25, 2.45, "P3(x, y, h)", ACC)
    save(fig, "03_coords.png")


def fig_flow():
    fig, ax = canvas(12.5, 4.4, "게임 흐름: 시작 화면을 빼면 Godot판과 같은 순서로 돈다")
    xs = [0.3, 2.75, 5.2, 7.65, 10.1]
    names = [("시작 화면", "위성 · 클릭"), ("로비", "작전 · 무기고 · 지원요청"), ("강하 연출", "출격 뒤"), ("전투", "일시정지 · 진급 창"), ("결과 창", "별 · 골드 정산")]
    for i, (n, s) in enumerate(names):
        box(ax, xs[i], 1.9, 2.05, 1.0, n, s, hot=(i == 1))
        if i < 4:
            arrow(ax, xs[i] + 2.1, 2.4, xs[i + 1] - 0.05, 2.4, "")
    arrow(ax, 11.1, 1.85, 3.8, 1.85, "", ACC, rad=-0.28)
    ax.text(7.45, 0.42, "성공: 부대 복귀 · 정비", ha="center", fontsize=10.5, color=ACC)
    arrow(ax, 10.6, 2.95, 8.9, 2.95, "", GREY, rad=0.5)
    ax.text(9.75, 3.62, "실패: 다시 출격", ha="center", fontsize=10.5, color=GREY)
    save(fig, "04_flow.png")


def fig_hud():
    fig, ax = canvas(12, 4.6, "화면 전체가 위젯 하나: 그리면서 누를 칸을 적어 두고, 클릭은 맨 위 칸을 찾는다")
    box(ax, 0.3, 2.3, 2.6, 1.0, "OnPaint", "매 프레임 전부 다시 그림")
    box(ax, 3.6, 2.3, 2.9, 1.0, "FPen", "사각형 · 선 · 글씨 · 9-slice")
    box(ax, 7.2, 2.3, 2.2, 1.0, "화면", "기준 높이 1080")
    box(ax, 3.6, 0.5, 2.9, 1.0, "누를 칸 목록", "칸 영역 + 이름 (\"buy:air\")", hot=True)
    box(ax, 7.2, 0.5, 2.2, 1.0, "UiAction", "구매 · 장착 · 출격")
    arrow(ax, 2.95, 2.8, 3.55, 2.8); arrow(ax, 6.55, 2.8, 7.15, 2.8)
    arrow(ax, 5.05, 2.25, 5.05, 1.55, "Btn(이름, 영역)", ACC, dy=-0.12, dx=1.0)
    arrow(ax, 6.55, 1.0, 7.15, 1.0, "클릭", ACC, dy=0.2)
    ax.text(9.7, 1.0, "← 마우스 아래에서\n   마지막에 그린 칸", fontsize=10, va="center", color=GREY)
    save(fig, "05_hud.png")


def fig_intro():
    """시작 연출 콘티: 대기 → 접속 → 위성 안으로 → 단말 켜짐"""
    from matplotlib.patches import Rectangle
    fig, ax = canvas(13.2, 4.6, "시작 연출: 위성에 접속하고, 위성 안으로 들어가면 그 화면이 로비 HUD가 된다")
    W, H, G0 = 2.95, 1.66, 0.3
    caps = [("1  대기", "클릭을 기다린다"), ("2  접속  0\u20131.8초", "조준 틀 · 단계 표시 · 진행 막대"), ("3  진입  1.8\u20133.2초", "위성은 오른쪽으로, 카메라는 안으로"), ("4  단말 켜짐", "가로줄이 열리며 로비 HUD")]
    for i, (c1, c2) in enumerate(caps):
        x = 0.3 + i * (W + G0); y = 1.55
        ax.add_patch(Rectangle((x, y), W, H, fc="#14181d", ec=ACC if i == 3 else GREY, lw=1.6))
        ax.text(x, y - 0.3, c1, fontsize=11.5, fontweight="bold", color=INK, va="center")
        ax.text(x, y - 0.68, c2, fontsize=9.5, color=GREY, va="center")
        if i < 3:
            arrow(ax, x + W + 0.04, y + H / 2, x + W + G0 - 0.04, y + H / 2)

        def sat(sx, sy, k=1.0, col="#c9a24a"):
            ax.add_patch(Rectangle((sx - 0.13 * k, sy - 0.1 * k), 0.26 * k, 0.2 * k, fc=col, ec="none"))
            for sd in (-1, 1):
                ax.add_patch(Rectangle((sx + sd * 0.2 * k - (0.0 if sd > 0 else 0.34 * k), sy - 0.05 * k), 0.34 * k, 0.1 * k, fc="#3a4f8a", ec="none"))

        def earth(alpha=1.0):
            e = Circle((x + W * 0.86, y + H * 0.12), 1.05, fc="#2f5f8f", ec="#7fb0dd", lw=1.2, alpha=alpha)
            ax.add_patch(e); e.set_clip_path(Rectangle((x, y), W, H, transform=ax.transData))
        if i == 0:
            earth(); sat(x + W * 0.42, y + H * 0.58)
            ax.add_patch(Rectangle((x + W * 0.3, y + 0.12), W * 0.4, 0.2, fc="none", ec=ACC, lw=1))
        elif i == 1:
            earth(); sx, sy = x + W * 0.42, y + H * 0.6; sat(sx, sy)
            for ix in (-1, 1):
                for iy in (-1, 1):
                    bx, by = sx + ix * 0.62, sy + iy * 0.3
                    ax.plot([bx, bx - ix * 0.16], [by, by], color=ACC, lw=1.6); ax.plot([bx, bx], [by, by - iy * 0.12], color=ACC, lw=1.6)
            for j in range(3):
                ax.add_patch(Rectangle((sx - 0.62, sy - 0.48 - j * 0.13), 0.05, 0.05, fc=ACC, ec="none"))
                ax.plot([sx - 0.5, sx + 0.1 - j * 0.1], [sy - 0.455 - j * 0.13] * 2, color="#cfd4da", lw=1.2)
            ax.add_patch(Rectangle((x + W * 0.25, y + 0.14), W * 0.5, 0.04, fc="#444b54", ec="none"))
            ax.add_patch(Rectangle((x + W * 0.25, y + 0.14), W * 0.32, 0.04, fc=ACC, ec="none"))
        elif i == 2:
            earth(0.5); sx, sy = x + W * 0.52, y + H * 0.55; sat(sx, sy, 2.2)
            ax.add_patch(FancyArrowPatch((x + W * 0.22, sy + 0.42), (x + W * 0.4, sy + 0.42), arrowstyle="-|>", mutation_scale=13, lw=1.4, color="#cfd4da"))
            ax.add_patch(FancyArrowPatch((x + 0.25, y + 0.22), (sx - 0.12, sy - 0.08), arrowstyle="-|>", mutation_scale=15, lw=1.8, color=ACC))
            ax.text(x + 0.2, y + 0.42, "카메라", fontsize=8.5, color=ACC)
        else:
            ax.add_patch(Rectangle((x, y + H * 0.5 - 0.5), W, 1.0, fc="#1d232b", ec="none"))
            ax.plot([x, x + W], [y + H * 0.5 + 0.5] * 2, color=ACC, lw=1.4); ax.plot([x, x + W], [y + H * 0.5 - 0.5] * 2, color=ACC, lw=1.4)
            ax.add_patch(Circle((x + W * 0.33, y + H * 0.5), 0.36, fc="#2f5f8f", ec="#7fb0dd", lw=1))
            ax.add_patch(Rectangle((x + W * 0.62, y + H * 0.5 - 0.38), W * 0.33, 0.76, fc="none", ec="#cfd4da", lw=1))
            ax.add_patch(Rectangle((x + W * 0.66, y + H * 0.5 - 0.32), W * 0.25, 0.14, fc=ACC, ec="none"))
    save(fig, "14_intro.png")


compare("01_lobby.png", "autotest_lobby.png", "flow_0.png")
single("06_title.png", "title_0.png")
compare("07_strat.png", "autotest_lobby_strat.png", "flow_1.png")
compare("08_sheet.png", "autotest_lobby_sheet_napalm.png", "flow_2.png")
single("09_dive.png", "flow_6.png")
compare("10_levelup.png", "autotest_levelup.png", "flow_9.png")
compare("11_result.png", "autotest_result.png", "flow_10.png")
single("12_battle.png", "test_3.png")
single("13_pause.png", "flow_8.png")
fig_pipeline(); fig_coords(); fig_flow(); fig_hud(); fig_intro()
