"""머리카락의 뒷면이 앞에 보이는 곳을 찾는다.

여러 방향에서 앞머리, 머리카락, 얼굴을 1mm 격자로 그리고, 가장 앞에 있는 면이
뒤집혀 있는(카메라를 등진) 칸을 센다. 단면 머티리얼에서는 안 보이고
양면으로 그리는 화면(Blender 기본값)에서는 얼룩으로 보이는 곳이다.

사용법: python3 measure_backface.py <모델.glb> [비교할 모델.glb ...]
numpy만 있으면 된다. 모델 파일은 저장소에 넣지 않는다.
"""

import sys

import numpy as np

from measure_glb import accessor, load

PARTS = ("Selena_Bangs", "Selena_Hair", "Selena_Face")
CELL = 0.001  # 격자 한 칸 1mm
ROOT = 1.47  # 이 높이(m)보다 위에 있는 면만 센다: 가닥이 시작되는 정수리 앞쪽. 그 아래는 머리 안쪽 면이 자연스럽게 보이는 곳이 섞인다
VIEWS = [(az, el) for el in (20, 35, 50, 65, 80) for az in range(-60, 61, 15)]


def triangles(path):
    g, blob = load(path)
    out, part = [], []
    for node in g["nodes"]:
        if node["name"] not in PARTS or "mesh" not in node:
            continue
        for p in g["meshes"][node["mesh"]]["primitives"]:
            v = accessor(g, blob, p["attributes"]["POSITION"])
            t = accessor(g, blob, p["indices"]).reshape(-1, 3)
            out.append(v[t])
            part += [PARTS.index(node["name"])] * len(t)
    return np.concatenate(out).astype(float), np.array(part)


def view(tri, part, az, el):
    """가닥 뿌리가 보이는 칸의 수와 그 가운데 뒷면이 보이는 칸의 수. GLB는 위가 +Y, 앞이 +Z다."""
    a, e = np.radians([az, el])
    look = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])
    right = np.array([np.cos(a), 0, -np.sin(a)])
    up = np.cross(look, right)
    q = np.stack([tri @ right, tri @ up, tri @ look], -1)
    lo = q[..., :2].reshape(-1, 2).min(0)
    size = np.ceil((q[..., :2].reshape(-1, 2).max(0) - lo) / CELL).astype(int) + 1
    q[..., :2] = (q[..., :2] - lo) / CELL
    near = np.full(size, -9.0)
    face = np.full(size, -1)
    area = (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 2, 0] - q[:, 0, 0]) * (q[:, 1, 1] - q[:, 0, 1])
    for i in np.where(np.abs(area) > 1e-9)[0]:
        p = q[i]
        x0, y0 = np.ceil(p[:, :2].min(0) - 0.5).astype(int)
        x1, y1 = np.floor(p[:, :2].max(0) - 0.5).astype(int) + 1
        if x1 <= x0 or y1 <= y0:
            continue
        x = np.arange(x0, x1)[:, None] + 0.5
        y = np.arange(y0, y1)[None, :] + 0.5
        b = ((x - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (y - p[0, 1])) / area[i]
        c = ((p[1, 0] - p[0, 0]) * (y - p[0, 1]) - (x - p[0, 0]) * (p[1, 1] - p[0, 1])) / area[i]
        z = p[0, 2] + b * (p[1, 2] - p[0, 2]) + c * (p[2, 2] - p[0, 2])
        n, f = near[x0:x1, y0:y1], face[x0:x1, y0:y1]
        hit = (b >= 0) & (c >= 0) & (b + c <= 1) & (z > n)
        n[hit] = z[hit]
        f[hit] = i
    seen = face[face >= 0]
    bangs = seen[(part[seen] == 0) & (tri[seen, :, 1].mean(1) > ROOT)]
    return len(bangs), int((area[bangs] < 0).sum())


def main(paths):
    for path in paths:
        tri, part = triangles(path)
        rows = [(v, *view(tri, part, *v)) for v in VIEWS]
        total, back = sum(r[1] for r in rows), sum(r[2] for r in rows)
        worst = max(rows, key=lambda r: r[2] / r[1])
        print(path)
        print(f"  방향 {len(VIEWS)}개, 가닥 뿌리가 보인 칸 {total:,}개, 뒷면이 보인 칸 {back:,}개 ({back / total:.2%})")
        print(f"  가장 심한 방향: 옆으로 {worst[0][0]}도, 위로 {worst[0][1]}도에서 {worst[2] / worst[1]:.2%}")


if __name__ == "__main__":
    main(sys.argv[1:])
