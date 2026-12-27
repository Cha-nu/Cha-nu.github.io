"""캐릭터 GLB의 삼각형 수, 키, 표정 키, 텍스처 크기를 출력한다.

사용법: python3 measure_glb.py <모델.glb>
numpy와 pillow만 있으면 된다. 모델 파일은 저장소에 넣지 않는다.
"""

import io
import json
import struct
import sys

import numpy as np
from PIL import Image

DTYPE = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
SWAY = ("hair_", "bang", "ribbon_", "skirt_", "coat_", "sleeve", "chain_", "charm", "earring", "ear_", "pouch", "breast", "braid", "lock", "side_", "stone")
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def load(path):
    raw = open(path, "rb").read()
    size = struct.unpack_from("<I", raw, 12)[0]
    return json.loads(raw[20 : 20 + size]), raw[20 + size + 8 :]


def accessor(g, blob, i):
    a = g["accessors"][i]
    v = g["bufferViews"][a["bufferView"]]
    start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    n = a["count"] * WIDTH[a["type"]]
    return np.frombuffer(blob, DTYPE[a["componentType"]], n, start).reshape(a["count"], -1)


def main(path):
    g, blob = load(path)
    total, low, high = 0, [], []
    print("부위별 삼각형")
    for node in g["nodes"]:
        if "mesh" not in node:
            continue
        mesh = g["meshes"][node["mesh"]]
        tris = sum(g["accessors"][p["indices"]]["count"] // 3 for p in mesh["primitives"])
        total += tris
        for p in mesh["primitives"]:
            v = accessor(g, blob, p["attributes"]["POSITION"])
            low.append(v.min(0))
            high.append(v.max(0))
        keys = mesh.get("extras", {}).get("targetNames", [])
        print(f"  {node['name']:<18}{tris:>7,}  표정 키: {', '.join(keys) or '없음'}")
    box = np.max(high, 0) - np.min(low, 0)
    print(f"합계 {total:,}")
    print(f"전체 높이(장식 포함) {box[1]:.3f}m, 폭 {box[0]:.3f}m")
    bones = [g["nodes"][j]["name"] for s in g.get("skins", [])[:1] for j in s["joints"]]
    sway = [b for b in bones if b.startswith(SWAY)]
    helper = [b for b in bones if b.startswith("ik_")]
    print(f"뼈 {len(bones)}개 (몸 {len(bones) - len(sway) - len(helper)}, 흔들리는 뼈 {len(sway)}, IK 도우미 {len(helper)})")
    print("텍스처")
    for im in g.get("images", []):
        v = g["bufferViews"][im["bufferView"]]
        o = v.get("byteOffset", 0)
        w, h = Image.open(io.BytesIO(blob[o : o + v["byteLength"]])).size
        print(f"  {im.get('name', '?'):<24}{w}x{h}")


if __name__ == "__main__":
    main(sys.argv[1])
