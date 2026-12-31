"""[마크 게임 서버] 흐름도와 예시 화면. 사용: python3 flow_charts.py x <출력 폴더> [관리 창 그림 폴더]
공유기 화면은 실제 화면이 아니라 설명하려고 그린 예시다. 주소와 포트도 예시 값이다."""
import math, os, sys
from PIL import Image, ImageDraw
from window_shots import ACC, GREY, INK, LINE, bold, desk, sans, window
SOFT = "#fff8ef"


class Board:
    def __init__(s, w, h): s.im = Image.new("RGB", (w, h), "white"); s.d = ImageDraw.Draw(s.im)
    def text(s, x, y, t, size=17, color=INK, b=False, a="lm"): s.d.text((x, y), t, color, (bold if b else sans)(size), anchor=a)
    def box(s, x, y, w, h, head, body=(), acc=False, dash=False):
        s.d.rounded_rectangle((x, y, x + w, y + h), 12, fill=SOFT if acc else "#fafbfc", outline=ACC if acc else LINE, width=3 if acc else 2)
        n = len(body); top = y + h / 2 - n * 12; s.text(x + w / 2, top, head, 20, INK, True, "mm")
        for i, t in enumerate(body): s.text(x + w / 2, top + 28 + i * 24, t, 16, GREY, a="mm")
    def arrow(s, *pts, text="", at=None, color=GREY):
        for a, b in zip(pts, pts[1:]): s.d.line((a, b), fill=color, width=3)
        a, b = pts[-2:]; t = math.atan2(b[1] - a[1], b[0] - a[0]); s.d.polygon([b, *[(b[0] - 14 * math.cos(t + k), b[1] - 14 * math.sin(t + k)) for k in (.45, -.45)]], fill=color)
        if text: x, y = at or ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 16); s.text(x, y, text, 16, color, a="mm")
    def save(s, title, name): desk([(window(s.im, title), (50, 40))], name, (s.im.width + 100, s.im.height + 140))


def panel_flow():
    b = Board(1180, 560)
    b.text(40, 34, "버튼을 누르면 정해진 동작만 관리자 권한으로 실행된다", 24, INK, True)
    b.box(40, 90, 230, 110, "1. 관리 창", ("일반 사용자 권한", "버튼, 입력 칸")); b.box(400, 90, 330, 110, "2. 실행 도우미", ("관리자 권한은 여기에만", "정해진 동작 12가지"), True); b.box(860, 90, 280, 110, "3. 마인크래프트 서버", ("명령 통로와 켜기, 끄기",))
    b.arrow((274, 145), (396, 145), text="동작 이름"); b.arrow((734, 145), (856, 145), text="통과")
    b.arrow((565, 204), (565, 286)); b.box(400, 290, 330, 214, "", ()); b.text(565, 316, "거절하는 요청", 19, INK, True, "mm")
    for i, t in enumerate(("형식이 틀린 닉네임", "화이트리스트 끄기", "명령어로 서버 끄기", "백업 중에 켜기, 끄기", "여러 줄로 된 명령")): b.text(430, 352 + i * 30, "×  " + t, 17, GREY)
    b.arrow((396, 400), (155, 400), (155, 204), text="거절한 이유를 보여 줌", at=(262, 380))
    b.box(860, 290, 280, 110, "4. 서버 로그", ("답과 접속 기록", "주소는 창이 숨김")); b.arrow((1000, 204), (1000, 286)); b.arrow((1000, 404), (1000, 532), (90, 532), (90, 204), text="1초마다 읽어 창에 표시", at=(860, 514)); b.save("관리 창의 동작 흐름", "10_panel_flow.png")


def port_path():
    b = Board(1180, 500); b.text(40, 34, "밖에서 오는 요청은 이름, 공유기, 방화벽, 서버 순서로 지나간다", 24, INK, True)
    b.box(40, 180, 190, 120, "친구 PC", ("게임 주소 입력",)); b.box(330, 70, 230, 100, "DuckDNS", ("이름을 집 주소로 바꿈",)); b.box(330, 210, 230, 130, "공유기", ("포트포워딩", "게임과 음성 포트만"), True); b.box(660, 210, 200, 130, "방화벽", ("반복 접속 차단", "(게임 접속만)"), True); b.box(960, 180, 180, 190, "Jetson", ("마인크래프트", "TCP", "음성 채팅", "UDP"))
    b.arrow((135, 176), (135, 120), (326, 120), text="1. 집 주소가 뭔가", at=(216, 98)); b.arrow((234, 270), (326, 270), text="2. 접속", at=(280, 250)); b.arrow((564, 270), (656, 270), text="3. 전달", at=(610, 250)); b.arrow((864, 270), (956, 270), text="4. 통과", at=(910, 250))
    b.arrow((1050, 374), (1050, 450), (700, 450), (445, 450), (445, 344), text="5분마다 지금 주소를 알림 (공유기를 거쳐 DuckDNS로)", at=(745, 430)); b.save("접속 경로", "18_port_path.png")


def router():
    w, h = 1060, 610; im = Image.new("RGB", (w, h), "#f5f6f8"); b = Board(w, h); b.im = im; b.d = ImageDraw.Draw(im)
    b.d.rectangle((0, 0, w, 54), fill="#39424e"); b.text(24, 27, "공유기 관리 화면", 19, "white", True); b.text(w - 24, 27, "예시 그림: 실제 SK브로드밴드 화면이 아님", 16, "#ffd9ac", a="rm")
    b.d.rectangle((0, 54, 210, h), fill="#e7eaee")
    for i, t in enumerate(("인터넷 연결", "무선 설정", "고급 설정", "   포트포워딩", "   DMZ", "   UPnP", "보안", "시스템")):
        if "포트" in t: b.d.rectangle((0, 74 + i * 44, 210, 118 + i * 44), fill=SOFT); b.d.rectangle((0, 74 + i * 44, 5, 118 + i * 44), fill=ACC)
        b.text(22, 96 + i * 44, t, 17, INK if "포트" in t else GREY, "포트" in t)
    b.text(240, 90, "포트포워딩 규칙", 22, INK, True); cols = (("이름", 240), ("프로토콜", 420), ("외부 포트", 530), ("내부 IP", 670), ("내부 포트", 850), ("상태", 970))
    b.d.rectangle((230, 120, w - 24, 160), fill="#e7eaee"); [b.text(x, 140, t, 16, GREY) for t, x in cols]
    for i, r in enumerate((("마인크래프트", "TCP", "40000", "192.168.0.10", "25565", "켜짐"), ("음성 채팅", "UDP", "24454", "192.168.0.10", "24454", "켜짐"))):
        y = 160 + i * 52; b.d.rectangle((230, y, w - 24, y + 52), fill="white", outline="#e7eaee"); [b.text(x, y + 26, t, 17) for t, (_, x) in zip(r, cols)]
    b.d.rounded_rectangle((526, 164, 606, 208), 8, outline=ACC, width=3); b.d.rounded_rectangle((666, 164, 806, 260), 8, outline=ACC, width=3)
    b.arrow((636, 330), (636, 186), (610, 186), color=ACC); b.arrow((736, 380), (736, 264), color=ACC)
    b.text(330, 348, "널리 알려진 기본 번호 대신 다른 번호를 쓴다", 17); b.text(470, 398, "Jetson의 내부 주소는 바뀌지 않게 고정한다", 17)
    b.d.rounded_rectangle((230, 440, w - 24, 580), 10, fill="white", outline=LINE, width=2); b.text(250, 466, "열지 않을 것", 18, INK, True)
    for i, t in enumerate(("DMZ: 장비 전체가 밖에 드러남", "UPnP: 프로그램이 스스로 포트를 열 수 있음", "SSH, 원격 화면: 관리용 접속은 밖에 두지 않음")): b.text(250, 500 + i * 28, "×  " + t, 17, GREY)
    desk([(window(im, "설명용 예시 화면"), (50, 40))], "19_router_example.png", (w + 100, h + 140), "이름, 주소, 외부 포트는 모두 예시 값입니다.")


def layers():
    b = Board(1180, 610); b.text(40, 34, "한 겹이 뚫려도 다음 겹에서 멈추게 했다", 24, INK, True)
    rows = (("공유기", "게임과 음성 포트만 전달", "다른 서비스를 찾는 접속"), ("방화벽 규칙", "짧은 시간에 연결이 몰리면 1시간 차단", "연결 폭주"), ("로그 감시", "로그인이 여러 번 거절되면 1시간 차단", "계정을 바꿔 가며 두드리기"), ("정품 확인", "Mojang 서버로 계정을 확인", "닉네임 사칭"), ("화이트리스트", "등록한 사람만 입장", "모르는 사람의 입장"), ("서버 권한", "전용 계정으로 실행, 관리자 권한 없음", "게임 서버가 뚫린 뒤의 피해 확대"))
    b.text(60, 84, "겹", 16, GREY); b.text(270, 84, "하는 일", 16, GREY); b.text(780, 84, "막으려는 것", 16, GREY)
    for i, (a, c, e) in enumerate(rows):
        y = 104 + i * 80; hot = i in (1, 2); b.d.rounded_rectangle((40, y, 1140, y + 66), 10, fill=SOFT if hot else "#fafbfc", outline=ACC if hot else LINE, width=3 if hot else 2); b.text(60, y + 33, a, 19, INK, True); b.text(270, y + 33, c, 18); b.text(780, y + 33, e, 18, GREY)
        if i < 5: b.d.polygon([(582, y + 67), (598, y + 67), (590, y + 79)], fill=GREY)
    b.save("겹겹이 막기", "20_layers.png")


def shots(src):
    pic = lambda n: Image.open(os.path.join(src, n)).convert("RGB")
    desk([(window(pic("lagreplay.png"), "마인크래프트 서버 관리"), (60, 44))], "11_panel_lag.png", (1080, 790), "부하 테스트 기록을 창에 다시 재생한 화면입니다. 위쪽 접속자 수는 찍을 때의 값입니다.")
    desk([(window(pic("cmd_ok.png"), "마인크래프트 서버 관리"), (60, 44))], "06_panel_commands.png", (1080, 790)); desk([(window(pic("cli.png"), "마인크래프트 서버 관리"), (60, 44))], "07_panel_cli.png", (1080, 790))


if __name__ == "__main__":
    panel_flow(); port_path(); router(); layers()
    if len(sys.argv) > 3: shots(sys.argv[3])
