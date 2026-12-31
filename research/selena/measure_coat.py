"""망토 세 단계의 구조와, 내린 모자가 머리카락 위로 올라온 점을 센다.

coat.json
  faces: 세 단계(off 팔에 걸침, worn 입음, hood 모자까지 씀)가 함께 쓰는 면. 점의 번호로 적었다
  place: 단계마다 같은 자리에 있는 점끼리 같은 번호. 떨어진 조각을 셀 때 쓴다
  move: 단계가 바뀔 때 점마다 움직인 거리(mm)
  first: 처음 만든 망토의 faces와 place
  hood: 목의 축에서 바깥으로 쏜 광선 위에서 [모자까지의 거리, 가장 안쪽 머리카락까지의 거리](mm).
        모자가 더 멀면 그 점은 머리카락을 뚫고 나온 것이다. 머리카락이 없는 방향은 9000
"""
import json
from collections import Counter
from pathlib import Path

import numpy as np

d = json.loads((Path(__file__).parent / "coat.json").read_text(encoding="utf-8"))


def report(name, place, faces):
    used = np.unique(np.concatenate([np.asarray(f) for f in faces]))
    parent = list(range(max(place) + 1))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for f in faces:
        for a, b in zip(f, f[1:]):
            parent[root(place[a])] = root(place[b])
    size = Counter(len(f) for f in faces)
    pieces = len({root(place[i]) for i in used})
    print(f"{name}: 점 {len(used):,}, 면 {len(faces):,} (사각형 {size[4] / len(faces):.0%}), "
          f"삼각형 {sum(len(f) - 2 for f in faces):,}, 떨어진 조각 {pieces}")


report("처음 망토", d["first"]["place"], d["first"]["faces"])
for key, label in (("off", "1단계 팔에 걸침"), ("worn", "2단계 입음"), ("hood", "3단계 모자까지 씀")):
    report(label, d["place"][key], d["faces"])

for key, label in (("off_worn", "1단계에서 2단계"), ("worn_hood", "2단계에서 3단계")):
    move = np.asarray(d["move"][key], float)
    print(f"{label}: 1mm 넘게 움직인 점 {np.sum(move > 1):,} / {len(move):,}, 가장 멀리 {move.max() / 10:.0f}cm")

for key, label in (("before", "누르기 전"), ("now", "지금")):
    r, hair = np.asarray(d["hood"][key], float).T
    out = r > hair
    print(f"모자 {label}: 머리카락을 뚫고 나온 점 {out.sum()} / {len(r)}, 가장 많이 {np.max((r - hair)[out]) if out.any() else 0:.0f}mm")
