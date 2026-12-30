"""[Jetson 게임 서버] 26.4.1 전환 개발일지의 그림. 실제 화면과 자료를 창 모양 틀에 넣는다.

사용: python3 window_shots.py <자료 폴더> <출력 폴더>
자료 폴더: tab2.png, tab3.png (관리 창 화면, 닉네임과 주소는 가림), before.png, after.png (월드 파일을 그린 그림), deploy.txt, check.txt (실제 출력)
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, OUT = sys.argv[1:3]
SANS, BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
KR = 1   # ttc 안에서 한국어 글꼴의 번호
INK, GREY, LINE, ACC, BG = "#22262b", "#6d747d", "#c3c9d0", "#e8830c", "#dfe3e8"
sans = lambda s: ImageFont.truetype(SANS, s, index=KR)
bold = lambda s: ImageFont.truetype(BOLD, s, index=KR)
mono = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/nanum/NanumGothicCoding.ttf", s)


def window(body, title, dark=False):
    """그림 위에 제목 줄을 달고 모서리를 둥글게 한다"""
    w, h, t = body.width, body.height, 40
    win = Image.new("RGB", (w, h + t), "#2b3036" if dark else "#f3f4f6"); win.paste(body, (0, t)); d = ImageDraw.Draw(win)
    for i, c in enumerate(("#ed6a5e", "#f5bf4f", "#62c554")): d.ellipse((16 + i * 22, 14, 28 + i * 22, 26), fill=c)
    d.text((w / 2, t / 2), title, "#d5dae0" if dark else INK, sans(16), anchor="mm")
    mask = Image.new("L", win.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h + t - 1), 12, fill=255)
    return win, mask


def desk(wins, name, size, note=None):
    out = Image.new("RGB", size, BG); shade = Image.new("L", size, 0); d = ImageDraw.Draw(shade)
    for (win, _), (x, y) in wins: d.rounded_rectangle((x, y + 10, x + win.width, y + 10 + win.height), 14, fill=90)
    out.paste("#5a636e", (0, 0), shade.filter(ImageFilter.GaussianBlur(16)))
    for (win, mask), at in wins: out.paste(win, at, mask)
    if note: ImageDraw.Draw(out).text((size[0] / 2, size[1] - 26), note, GREY, sans(17), anchor="mm")
    out.save(os.path.join(OUT, name), optimize=True); print(name, out.size)


def terminal(text, w, size=17):
    rows = text.rstrip("\n").split("\n"); step = size + 9; im = Image.new("RGB", (w, len(rows) * step + 36), "#14191d"); d = ImageDraw.Draw(im)
    for i, r in enumerate(rows): d.text((20, 18 + i * step), r, "#7fe0b0" if r.startswith(("$", "PASS")) else "#d7dee4", mono(size))
    return im


def flow():
    im = Image.new("RGB", (1160, 560), "white"); d = ImageDraw.Draw(im)
    def box(x, y, w, h, head, body, acc=False):
        d.rounded_rectangle((x, y, x + w, y + h), 12, fill="#fff8ef" if acc else "#fafbfc", outline=ACC if acc else LINE, width=3 if acc else 2)
        d.text((x + w / 2, y + h / 2 - 15), head, INK, bold(21), anchor="mm"); d.text((x + w / 2, y + h / 2 + 17), body, GREY, sans(16), anchor="mm")
    def arrow(a, b, text="", off=(0, -16)):
        d.line((a, b), fill=GREY, width=3); import math
        t = math.atan2(b[1] - a[1], b[0] - a[0]); d.polygon([b, *[(b[0] - 14 * math.cos(t + k), b[1] - 14 * math.sin(t + k)) for k in (.45, -.45)]], fill=GREY)
        if text: d.text(((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1]), text, GREY, sans(16), anchor="mm")
    box(40, 40, 240, 100, "플레이어", "자바판 26.4.1"); box(440, 40, 280, 100, "Fabric 26.4.1 서버", "Jetson Orin NX, 8GB", True); box(880, 40, 240, 100, "비공개 저장소", "월드 백업")
    arrow((284, 90), (436, 90), "게임, 음성"); arrow((724, 90), (876, 90), "매일 05:00")
    box(40, 230, 240, 100, "팀 저장소", "건물, 데이터팩"); box(440, 230, 280, 100, "자동 반영", "2분마다 확인, 실패하면 되돌림", True); box(880, 230, 240, 100, "관리 창", "상태, 명령, 로그", True)
    arrow((284, 280), (436, 280), "검사 통과"); arrow((580, 226), (580, 144), "/reload", (42, 0)); arrow((876, 262), (728, 134), "명령", (28, -14))
    box(440, 420, 280, 100, "디스코드", "상태와 결과 알림"); arrow((580, 334), (580, 416), "결과", (32, 0))
    return im


def bench():
    """data/server_bench.txt 를 막대로"""
    rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data/server_bench.txt"), encoding="utf-8") if l[0] != "#"]
    im = Image.new("RGB", (1060, 380), "white"); d = ImageDraw.Draw(im)
    d.text((40, 30), "Fabric의 틱 처리 시간은 공식 서버의 절반 이하", INK, bold(24)); d.text((40, 68), "1틱 처리 시간(ms), 3회 평균. 검은 선은 최솟값과 최댓값", GREY, sans(17))
    for i, (name, v) in enumerate(rows):
        v = list(map(float, v.split())); m = sum(v) / len(v); y = 122 + i * 82; k = 46; x = 290
        d.text((x - 16, y + 24), name, INK, sans(19), anchor="rm"); d.rectangle((x, y, x + m * k, y + 48), fill=ACC if i == 1 else LINE)
        d.line((x + min(v) * k, y + 24, x + max(v) * k, y + 24), fill=INK, width=3); d.text((x + max(v) * k + 14, y + 24), f"{m + 1e-9:.1f}ms", INK, bold(20), anchor="lm")
    return im


if __name__ != "__main__": SRC = None
else:
    read = lambda n: open(os.path.join(SRC, n), encoding="utf-8").read()
    pic = lambda n: Image.open(os.path.join(SRC, n)).convert("RGB")
    desk([(window(bench(), "서버 비교"), (50, 40))], "01_server_bench.png", (1160, 520))
    desk([(window(flow(), "서버 구조"), (50, 44))], "02_structure.png", (1260, 700))
    a, b = pic("before.png"), pic("after.png"); s = 620 / a.width; a, b = (i.resize((620, int(i.height * s)), Image.LANCZOS) for i in (a, b))
    desk([(window(a, "한옥마을: 바꾸기 전"), (40, 40)), (window(b, "한옥마을: 바꾼 뒤"), (700, 40))], "03_hanok_before_after.png", (1360, a.height + 150), "월드 파일의 블록을 읽어 그린 그림입니다. 게임 화면이 아닙니다.")
    for name, src, title, w in (("04_hanok_check.png", "check.txt", "한옥마을 검사", 960), ("05_deploy_log.png", "deploy.txt", "자동 반영 기록", 1000)):
        t = terminal(read(src), w); desk([(window(t, title, True), (60, 40))], name, (w + 120, t.height + 140))
    desk([(window(pic("tab2.png"), "마인크래프트 서버 관리"), (60, 44))], "06_panel_commands.png", (1080, 790))
    desk([(window(pic("tab3.png"), "마인크래프트 서버 관리"), (60, 44))], "07_panel_cli.png", (1080, 790))
