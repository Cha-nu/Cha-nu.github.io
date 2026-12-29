"""[Jetson 게임 서버] 개발일지의 그림과 수치를 만든다.

입력: data/bench.txt (bench.sh 결과), data/ping.txt, data/load.txt (30분 CPU 부하 기록)
사용: python3 make_figs.py <출력 폴더> [서버 실행 캡처 원본]
"""
import os, re, sys
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
# 리눅스의 Noto CJK는 여러 언어를 묶은 .ttc라 matplotlib은 첫 글꼴 이름(JP)으로 읽는다. 한글 모양은 같다.
for w in ("Regular", "Bold"):
    p = f"/usr/share/fonts/opentype/noto/NotoSansCJK-{w}.ttc"
    if os.path.exists(p):
        font_manager.fontManager.addfont(p)
names = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams["font.family"] = next(n for n in ("Noto Sans CJK KR", "Noto Sans CJK JP") if n in names)
plt.rcParams["axes.unicode_minus"] = False
ACC, INK, GREY, LIGHT, BG = "#e8830c", "#22262b", "#7d848d", "#c3c9d0", "#eef0f2"


def rows(name):
    with open(os.path.join(HERE, "data", name), encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip() and not l.startswith("#")]


TITLE, SUB = 13, 9.8


def new(w, h, title, sub=None):
    fig, ax = plt.subplots(figsize=(w, h), facecolor=BG)
    ax.set_facecolor(BG)
    fig.text(0.04, 0.94, title, fontsize=TITLE, weight="bold", color=INK, va="top")
    if sub:
        fig.text(0.04, 0.865, sub, fontsize=SUB, color=GREY, va="top")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(LIGHT)
    ax.tick_params(colors=GREY, labelsize=10)
    return fig, ax


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=160, facecolor=BG)
    plt.close(fig)
    print(name)


def box(ax, x, y, w, h, head, body="", acc=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12", fc="white",
                                ec=ACC if acc else LIGHT, lw=2.2 if acc else 1.4))
    ax.text(x + w / 2, y + h * (0.64 if body else 0.5), head, ha="center", va="center", fontsize=15, weight="bold", color=INK)
    if body:
        ax.text(x + w / 2, y + h * 0.29, body, ha="center", va="center", fontsize=12.5, color=GREY)


def arrow(ax, a, b, text="", dy=0.16, acc=False):
    c = ACC if acc else GREY
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=c, lw=2 if acc else 1.5, shrinkA=2, shrinkB=2))
    if text:
        ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + dy, text, ha="center", va="center", fontsize=12.5, color=c)


def canvas(w, h, title, sub):
    global TITLE, SUB
    TITLE, SUB = 18, 13
    fig, ax = new(w, h, title, sub)
    TITLE, SUB = 13, 9.8
    ax.set_position([0.02, 0.02, 0.96, 0.8])
    ax.axis("off")
    return fig, ax


# 02 서버 실행 캡처: 사용자 이름이 보이는 프롬프트 줄은 잘라낸다
if len(sys.argv) > 2:
    from PIL import Image
    im = Image.open(sys.argv[2]).convert("RGB").crop((0, 52, 1100, 302))
    im.paste(im.getpixel((im.width - 5, 5)), (450, 225, im.width, im.height))  # 다음 프롬프트 줄의 윗부분을 지운다
    pad = Image.new("RGB", (im.width + 56, im.height + 56), im.getpixel((im.width - 5, 5)))
    pad.paste(im, (28, 28))
    pad.save(os.path.join(OUT, "02_server_run.png"))
    print("02_server_run.png")

# 01 구조
fig, ax = canvas(11, 5.6, "접속 경로는 둘, 서버는 Jetson 한 대", "주황색이 새로 만든 부분. UDP 터널은 봇으로만 시험했다")
ax.set_xlim(0, 11); ax.set_ylim(0, 4.6)
ax.add_patch(FancyBboxPatch((5.55, 0.15), 5.3, 4.2, boxstyle="round,pad=0,rounding_size=0.15", fc="#e2e6ea", ec="none"))
ax.text(5.75, 4.1, "Jetson Orin NX 16GB", fontsize=13, color=GREY, weight="bold", va="center")
box(ax, 0.15, 2.6, 1.95, 1.0, "친구 PC", "Java Edition")
box(ax, 3.0, 2.6, 1.7, 1.0, "playit.gg", "중계 서버")
box(ax, 8.6, 2.6, 2.05, 1.0, "마인크래프트", "Java 서버")
box(ax, 5.8, 2.6, 1.75, 1.0, "playit", "연결 프로그램")
box(ax, 0.15, 0.6, 1.95, 1.0, "집 안의 PC", "Java Edition")
box(ax, 3.0, 0.6, 1.7, 1.0, "터널 (PC)", "TCP → UDP", acc=True)
box(ax, 5.8, 0.6, 1.75, 1.0, "터널 (Jetson)", "UDP → TCP", acc=True)
box(ax, 8.6, 0.6, 2.05, 1.0, "접속 감시기", "로그를 읽고 알림", acc=True)
arrow(ax, (2.1, 3.1), (3.0, 3.1), "TCP"); arrow(ax, (4.7, 3.1), (5.8, 3.1), "인터넷")
arrow(ax, (7.55, 3.1), (8.6, 3.1), "TCP")
arrow(ax, (2.1, 1.1), (3.0, 1.1), "TCP"); arrow(ax, (4.7, 1.1), (5.8, 1.1), "UDP", acc=True)
arrow(ax, (7.55, 1.45), (8.6, 2.65), "TCP", dy=0.28)
arrow(ax, (9.62, 2.6), (9.62, 1.6)); ax.text(9.78, 2.1, "로그", fontsize=12.5, color=GREY, va="center")
save(fig, "01_architecture.png")

# 03 핑
P = {}
for l in rows("ping.txt"):
    c, t, _, v = [x.strip() for x in l.split("|")]
    P[c, t] = [float(x) for x in v.split("/")]
fig, ax = new(7.6, 4.3, f"유선으로 바꾸자 공유기까지의 최악 지연이 {P['wifi','router'][2]:.0f}ms에서 {P['wired','router'][2]:.1f}ms로 줄었다",
              "Jetson에서 핑 200회. 점은 평균, 막대 끝은 최악값")
fig.subplots_adjust(left=0.23, right=0.97, top=0.76, bottom=0.14)
y = 0; ticks = []
for t, name in (("playit", "playit 중계 서버"), ("internet", "인터넷"), ("router", "공유기")):
    for c, lab in (("wired", "유선"), ("wifi", "Wi-Fi")):
        lo, avg, hi, _ = P[c, t]; col = ACC if c == "wired" else GREY
        ax.plot([avg, hi], [y, y], color=col, lw=7, solid_capstyle="butt", alpha=0.45)
        ax.plot(avg, y, "o", color=col, ms=8)
        ax.text(hi + 1, y, f"평균 {avg:.1f} / 최악 {hi:.1f}ms", va="center", fontsize=10, color=col)
        ticks.append((y, f"{name}  {lab}")); y += 1
    y += 0.6
ax.set_yticks([a for a, _ in ticks], [b for _, b in ticks]); ax.set_xlim(-1, 88); ax.set_xlabel("왕복 지연 (ms)", color=GREY)
ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
save(fig, "03_ping.png")

# 04 패킷 손실
B = defaultdict(list)
for l in rows("bench.txt"):
    m = re.match(r"(\d)-\d-(\w+) \| position age ms:.*p99 ([\d.]+)\s+p99\.9 ([\d.]+)\s+max ([\d.]+)", l)
    if m:
        B[int(m[1]), m[2]].append([float(m[i]) for i in (3, 4, 5)])
avg = {k: [sum(r[i] for r in v) / len(v) for i in range(3)] for k, v in B.items()}
assert all(len(v) == 3 for v in B.values()) and len(B) == 9
print("손실, 방식: p99 / p99.9 / 최댓값 (3회 평균)")
for k in sorted(avg):
    print("  ", k, " / ".join(f"{x:.1f}" for x in avg[k]), "| p99.9 범위", min(r[1] for r in B[k]), "-", max(r[1] for r in B[k]))
fig, ax = new(7.6, 4.5, f"손실 3%에서 가장 늦은 0.1%의 위치 지연: TCP {avg[3,'tcp'][1]:.0f}ms, 빠른 모드 {avg[3,'fast'][1]:.0f}ms",
              "화면 속 위치가 얼마나 오래된 것인지(99.9 백분위). 봇 50개, 왕복 36ms 가상 링크, 3회 평균. 가는 선은 최소와 최대")
fig.subplots_adjust(left=0.09, right=0.97, top=0.77, bottom=0.12)
for i, (mode, name, col) in enumerate((("tcp", "TCP", GREY), ("udp", "기본 UDP", LIGHT), ("fast", "빠른 모드", ACC))):
    for j, loss in enumerate((0, 1, 3)):
        v = avg[loss, mode][1]; r = [x[1] for x in B[loss, mode]]; x = j + (i - 1) * 0.27
        ax.bar(x, v, 0.24, color=col, label=name if j == 0 else None)
        ax.plot([x, x], [min(r), max(r)], color=INK, lw=1)
        ax.text(x, max(r) + 7, f"{v:.0f}", ha="center", fontsize=10.5, color=INK)
ax.set_xticks(range(3), ["손실 없음", "손실 1%", "손실 3%"], fontsize=11); ax.set_ylabel("ms", color=GREY); ax.set_ylim(0, 480)
ax.legend(frameon=False, loc="upper left", fontsize=10.5)
save(fig, "04_packet_loss.png")

# 05 부하 시험
L = [list(map(int, l.split(","))) for l in rows("load.txt")[1:]]
tmax = max(r[1] for r in L); slow = min(r[2] for r in L)
print("부하 시험:", len(L), "회 기록,", L[-1][0], "초, 최고", tmax, "C, 가장 느린 코어", slow, "kHz")
fig, ax = new(7.6, 4.4, f"30분 부하에서 최고 {tmax}°C, 클럭은 {slow // 1000}MHz 그대로", "8개 코어 모두 사용, 5초 간격 기록. 아래는 가장 느린 코어의 클럭")
ax.remove()
a1 = fig.add_axes([0.1, 0.44, 0.86, 0.34]); a2 = fig.add_axes([0.1, 0.13, 0.86, 0.22])
T = [r[0] / 60 for r in L]
a1.plot(T, [r[1] for r in L], color=ACC, lw=2); a1.set_ylim(40, 100); a1.set_ylabel("온도 (°C)", color=GREY)
a1.axhline(95, color=GREY, lw=1, ls="--"); a1.text(30, 93, "시험 중단 기준 95°C", ha="right", va="top", fontsize=9.5, color=GREY)
a2.plot(T, [r[2] / 1000 for r in L], color=INK, lw=2); a2.set_ylim(0, 2300); a2.set_ylabel("클럭 (MHz)", color=GREY); a2.set_xlabel("시간 (분)", color=GREY)
for a in (a1, a2):
    a.set_facecolor(BG); a.set_xlim(0, 30); a.tick_params(colors=GREY)
    for s in ("top", "right"): a.spines[s].set_visible(False)
    for s in ("left", "bottom"): a.spines[s].set_color(LIGHT)
a1.set_xticklabels([])
save(fig, "05_load_test.png")

# 06 월드 버전
fig, ax = canvas(10, 4.2, "26.3으로 열 수 있는 쪽은 예전 월드다", "숫자는 월드 파일과 공식 서버 파일에 적힌 데이터 버전. 간격은 실제 비율이 아니다")
ax.set_xlim(0, 10); ax.set_ylim(0, 3)
box(ax, 0.3, 0.9, 2.5, 1.2, "예전 월드 1.21.8", "데이터 버전 4440")
box(ax, 3.75, 0.9, 2.5, 1.2, "Paper 26.3", "데이터 버전 5023", acc=True)
box(ax, 7.2, 0.9, 2.5, 1.2, "지금 월드 26.4.1", "데이터 버전 5141")
arrow(ax, (2.8, 1.5), (3.75, 1.5), acc=True); ax.text(3.27, 2.35, "업그레이드 (시험 전)", ha="center", fontsize=14, color=ACC, weight="bold")
arrow(ax, (7.2, 1.5), (6.25, 1.5)); ax.text(6.73, 1.5, "×", ha="center", va="center", fontsize=26, color=INK, weight="bold")
ax.text(6.73, 2.35, "다운그레이드 미지원", ha="center", fontsize=14, color=INK, weight="bold")
save(fig, "06_world_version.png")
