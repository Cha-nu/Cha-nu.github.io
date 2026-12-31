"""찍어 둔 화면을 글에 넣을 그림으로 묶는다. 사용법: compose.py <캡처 폴더> <저장 폴더>"""
import sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
FONT = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 26, index=1)


def load(name, crop=None, size=None):
    im = Image.open(f"{src}/{name}.png").convert("RGB")
    im = im.crop(crop) if crop else im
    return im.resize(size, Image.LANCZOS) if size else im


def row(name, items, cols=None, gap=12, bar=48):
    cols = cols or len(items)
    w, h = items[0][0].size
    rows = -(-len(items) // cols)
    sheet = Image.new("RGB", (cols * w + (cols - 1) * gap, rows * (h + bar) + (rows - 1) * gap), "#f2f2f2")
    d = ImageDraw.Draw(sheet)
    for i, (im, label) in enumerate(items):
        x, y = i % cols * (w + gap), i // cols * (h + bar + gap)
        sheet.paste(im, (x, y))
        d.text((x + w / 2, y + h + bar / 2), label, font=FONT, fill="#333", anchor="mm")
    sheet.save(f"{out}/{name}.png", optimize=True)


half = (800, 450)
row("22_wake", [(load("s_sleep", size=half), "1. 눈을 감고 인사만 보인다"), (load("s_half", size=half), "2. 누르면 흐릿하게 실눈을 뜬다"), (load("s_face", size=half), "3. 양 얼굴이 코앞에 있다"), (load("s_hello", size=half), "4. 물러나며 한복을 보여 준다")], cols=2)
row("24_eyes", [(load("o_face0", size=half), "처음: 원래 양의 눈"), (load("s_face", size=half), "지금: 웃는 눈")])
row("25_walk", [(load("s_walk1", size=half), "출발: 멀리 대문이 보인다"), (load("s_walk5", size=half), "중간: 굽은 길을 따라간다"), (load("s_walk8", size=half), "대문: 안쪽에 상자가 보인다"), (load("s_arrive", size=half), "도착: 양이 돌아서서 기다린다")], cols=2)
box = (0, 60, 520, 480)
row("28_lantern", [(load("o_lamp08", (0, 60, 400, 383), (520, 420)), "처음: 노란빛이 번진다"), (load("L_new08", box), "지금: 빨강이 빛나고"), (load("L_new04", box), "이어서 파랑이 빛난다")])
row("29_mobile", [(load("m_hello", size=(585, 1170)), "세로 화면의 첫 만남"), (load("m_walk", size=(585, 1170)), "꾹 누르라는 안내가 나온다")])
for a, b in (("s_hello", "21_cover"), ("s_open", "26_open"), ("s_chest", "27_chest")):
    load(a).save(f"{out}/{b}.png", optimize=True)
