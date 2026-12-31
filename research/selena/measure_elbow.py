"""팔꿈치를 굽혔을 때 접힌 안쪽에서 팔꿈치 끝까지 남는 두께를 잰다.

elbow.json 에는 팔꿈치가 굽는 평면에서 12mm 안에 있는 왼팔의 점과,
점마다 위팔 뼈, 보조 뼈, 아래팔 뼈가 나눠 가진 비율이 들어 있다. 길이는 m, 원점은 팔꿈치 관절이다.
이전에는 위팔과 아래팔 두 뼈만 섞었고, 지금은 절반만 도는 보조 뼈가 가운데를 맡는다.

실행: python research/selena/measure_elbow.py
"""
import json
from pathlib import Path

import numpy as np

D = json.loads((Path(__file__).parent / "elbow.json").read_text(encoding="utf-8"))
P = np.array(D["points"])
UPPER, FORE, AXIS = (np.array(D[k]) for k in ("upper", "fore", "axis"))
PUSH, FROM, TO = D["push"]


def unit(v):
    return v / np.linalg.norm(v)


def turn(deg):
    """굽는 축을 중심으로 deg 만큼 도는 행렬."""
    a = np.radians(deg)
    x, y, z = AXIS
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * k @ k


def pose(deg, helper):
    fore = P @ turn(deg).T
    if not helper:
        w = np.array(D["before"])
        w = w / w.sum(1, keepdims=True)
        return P * w[:, :1] + fore * w[:, 1:]
    bend = np.degrees(np.arccos(np.clip(UPPER @ (turn(deg) @ FORE), -1, 1)))
    s = np.clip((bend - FROM) / (TO - FROM), 0, 1)
    out = unit(UPPER - turn(deg) @ FORE) * PUSH * s * s * (3 - 2 * s)
    half = P @ turn(deg / 2).T + out
    w = np.array(D["now"])
    w = w / w.sum(1, keepdims=True)
    return P * w[:, :1] + half * w[:, 1:2] + fore * w[:, 2:]


def thickness(deg, helper):
    """관절 바로 옆 점들로 잰 두께(mm). 굽힌 팔을 반으로 나누는 선 위에서 잰다."""
    v = pose(deg, helper)
    along = P @ unit(UPPER + FORE)
    near = np.abs(along) < 0.007
    line = unit(UPPER - turn(deg) @ FORE)
    s = v @ line
    back = P[:, 1] > 0
    return 1000 * (s[near & back].max() - s[near & ~back].min())


if __name__ == "__main__":
    print("굽힌 각도  두 뼈만  보조 뼈")
    for a in (60, 90, 120, 145):
        print(f"{a:6d}도  {thickness(a, False):5.1f}mm  {thickness(a, True):5.1f}mm")
