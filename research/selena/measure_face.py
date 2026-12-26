"""정면에서 본 턱선의 반폭을 원화와 비교한다.

사용법: python3 measure_face.py <모델.glb>

- 단위: 턱 끝에서 눈동자 중심까지의 높이를 100으로 놓은 비율. 원화와 모델의 크기가 달라서 비율로 비교한다.
- ART는 정면 원화에서 턱선 위치를 픽셀로 읽어 같은 비율로 바꾼 값이다.
- 턱 끝 근처(높이 25 미만)는 목이 턱보다 넓어서, 목 앞면(FRONT)보다 앞에 있는 면만 쓴다.
"""

import sys

import numpy as np

from measure_glb import accessor, load

FRONT = 0.0902  # 목 앞면의 위치(m)
ART = {11: 25.3, 18: 35.4, 27: 47.2, 36: 56.2, 45: 62.8, 54: 68.2}


def pick(g, blob, name):
    node = next(n for n in g["nodes"] if n["name"] == name)
    p = g["meshes"][node["mesh"]]["primitives"][0]
    v = accessor(g, blob, p["attributes"]["POSITION"]).astype(float)
    return v, accessor(g, blob, p["indices"]).reshape(-1, 3).astype(int)


def pieces(v, t):
    """같은 자리에 있는 점을 합친 뒤, 이어진 면끼리 묶는다."""
    _, w = np.unique(np.round(v * 1e5).astype(int), axis=0, return_inverse=True)
    t = w.ravel()[t]
    lab = np.arange(t.max() + 1)
    while True:
        m = lab[t].min(1)
        new = lab.copy()
        for k in range(3):
            np.minimum.at(new, t[:, k], m)
        if (new == lab).all():
            return lab[t[:, 0]]
        lab = new


def iris_height(v, t):
    """눈 메시에서 가로세로가 비슷한 가장 큰 원판(눈동자)의 중심 높이"""
    lab, best = pieces(v, t), (0, 0)
    for i in np.unique(lab):
        q = v[t[lab == i]].reshape(-1, 3)
        w, h = np.ptp(q[:, 0]), np.ptp(q[:, 1])
        if 0.7 < w / max(h, 1e-9) < 1.3:
            best = max(best, (w * h, (q[:, 1].min() + q[:, 1].max()) / 2))
    return best[1]


def main(path):
    g, blob = load(path)
    v, t = pick(g, blob, "Selena_Face")
    whole = v[t]
    chin_part = whole[(whole[..., 2] > FRONT).all(1)]
    chin = chin_part[..., 1].min()
    unit = iris_height(*pick(g, blob, "Selena_Eye")) - chin
    print(f"턱 끝 {chin:.4f}m, 턱 끝에서 눈동자까지 {unit * 1000:.1f}mm")
    print("높이  원화  모델  차이")
    for h, art in ART.items():
        y = chin + unit * h / 100
        p = chin_part if h < 25 else whole
        xs = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            s, e = p[:, a], p[:, b]
            k = (s[:, 1] - y) * (e[:, 1] - y) < 0
            r = (y - s[k, 1]) / (e[k, 1] - s[k, 1])
            xs.append(s[k, 0] + (e[k, 0] - s[k, 0]) * r)
        xs = np.concatenate(xs)
        w = np.ptp(xs) / 2 / unit * 100
        print(f"{h:>4}  {art:>4.1f}  {w:>4.1f}  {w - art:+.1f}")


if __name__ == "__main__":
    main(sys.argv[1])
