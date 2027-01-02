"""젯슨 원격 화면 글의 그림. 사용: python charts.py x <출력 폴더>   (Noto Sans KR 필요)"""
import os, sys
from pathlib import Path
from PIL import ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import window_shots as w
if os.name == "nt":      # 윈도우에서는 글꼴 위치가 다르다
    dirs = [Path(os.environ["WINDIR"]) / "Fonts", Path(os.environ["LOCALAPPDATA"]) / "Microsoft/Windows/Fonts"]
    find = lambda n: str(next(d / n for d in dirs if (d / n).exists()))
    w.sans = lambda s: ImageFont.truetype(find("NotoSansKR-Regular.ttf"), s)
    w.bold = lambda s: ImageFont.truetype(find("NotoSansKR-Bold.ttf"), s)
w.OUT = sys.argv[2]
from flow_charts import ACC, GREY, INK, LINE, Board


def structure():
    b = Board(1180, 470); b.text(40, 34, "화면 신호는 SSH 안으로만 지나간다", 24, INK, True)
    for x, wd, t in ((30, 620, "내 PC"), (850, 300, "젯슨")):
        b.d.rounded_rectangle((x, 80, x + wd, 440), 14, outline=LINE, width=2); b.text(x + 20, 106, t, 18, GREY, True)
    b.box(60, 190, 230, 130, "1. 화면 창", ("크롬 창 + noVNC", "화면을 그리고 입력을 받음")); b.box(390, 190, 230, 130, "2. 중계 프로그램", ("Python", "127.0.0.1에서만 열림"), True)
    b.box(880, 190, 240, 130, "3. 가상 바탕화면", ("TigerVNC + Openbox", "127.0.0.1에서만 열림"))
    b.arrow((390, 240), (294, 240)); b.arrow((294, 270), (386, 270), text="WebSocket", at=(340, 218))
    b.d.rounded_rectangle((624, 222, 876, 288), 30, fill="#fff8ef", outline=ACC, width=3); b.text(750, 255, "SSH 터널 (암호화)", 19, INK, True, "mm")
    b.text(750, 310, "이 도구가 쓰는 젯슨 포트는", 16, GREY, a="mm"); b.text(750, 334, "SSH 하나", 16, GREY, a="mm")
    b.text(175, 380, "실행할 때마다 새 열쇠를 확인", 16, GREY, a="mm"); b.text(1000, 380, "연결마다 새 비밀번호", 16, GREY, a="mm"); b.save("연결 구조", "02_structure.png")


def files():
    b = Board(1180, 420); b.text(40, 34, "끝 표시까지 받은 파일만 제자리로 옮긴다", 24, INK, True)
    b.box(40, 100, 230, 110, "1. 보내는 쪽", ("파일을 tar 하나로 이음", "마지막에 끝 표시")); b.box(400, 100, 250, 110, "2. 임시 폴더", ("이름을 검사하며 풀기",), True); b.box(880, 100, 260, 110, "3. 다운로드 폴더", ("같은 이름은 '이름 (1)'",))
    b.arrow((274, 155), (396, 155), text="SSH"); b.arrow((654, 155), (876, 155), text="끝 표시가 왔음")
    b.box(400, 290, 250, 90, "임시 폴더째 삭제", ("반쪽 파일이 남지 않음",)); b.arrow((525, 214), (525, 286), text="끝 표시 없이 끊김", at=(610, 250)); b.save("파일 전송 순서", "05_file_flow.png")


structure(); files()
