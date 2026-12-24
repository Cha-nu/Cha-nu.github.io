"""색 이론 글에 나오는 수치를 계산합니다. 실행: python3 calc.py"""
import colorsys

PANEL = (27, 25, 48)  # 예시 HUD 패널 배경 #1B1930


def to_linear(v):
    c = v / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def to_srgb(c):
    v = c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    return round(v * 255)


def luminance(rgb):
    r, g, b = map(to_linear, rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def hsl(h, s, l):
    return tuple(int(v * 255 + 0.5) for v in colorsys.hls_to_rgb(h / 360, l / 100, s / 100))


def gray(rgb):
    """CSS grayscale(1)과 같은 가중치로 바꾼 회색 값 (0~255)"""
    return round(0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2])


BARS = {
    "A": {"체력": (215, 80, 70), "기력": (40, 135, 60), "마나": (60, 115, 190)},
    "B": {"체력": (215, 60, 60), "기력": (90, 190, 100), "마나": (190, 225, 255)},
}

if __name__ == "__main__":
    print("1) 흑백으로 바꾼 막대의 회색 값")
    for name, bars in BARS.items():
        print("  ", name, {k: gray(v) for k, v in bars.items()},
              "패널 대비", {k: round(contrast(v, PANEL), 2) for k, v in bars.items()})

    print("2) 패널 위 글자(색상 245도, 채도 30%)의 명도별 대비")
    for l in (35, 50, 70):
        print(f"   명도 {l}%: {contrast(hsl(245, 30, l), PANEL):.3f}")
    for goal in (3, 4.5):
        l = next(l for l in range(10, 101) if contrast(hsl(245, 30, l), PANEL) >= goal)
        print(f"   {goal}:1을 처음 넘는 명도: {l}%")

    print("3) HSL 명도 50%, 채도 100%로 같은 색의 휘도와 패널 대비")
    for name, h in (("노랑", 60), ("초록", 120), ("빨강", 0), ("파랑", 240)):
        c = hsl(h, 100, 50)
        print(f"   {name} {c}: 휘도 {luminance(c):.3f}, 대비 {contrast(c, PANEL):.2f}")

    print("4) sRGB 값을 변환 없이 선형 값으로 넣으면 화면에 나오는 색")
    for c in ((128, 128, 128), (239, 159, 39)):
        print(f"   의도 {c} → 화면 {tuple(to_srgb(v / 255) for v in c)}, 올바른 선형 값 {tuple(round(to_linear(v), 3) for v in c)}")
