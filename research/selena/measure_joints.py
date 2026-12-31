"""손목과 아래팔이 사람의 가동 범위를 벗어났는지 잰다.

joint_tracks.json: 동작 다섯 개에서 0.1초마다 뽑은 관절 위치(m).
  before: 고치기 전, after: 지금. 순서는 bones에 적혀 있다(위팔, 아래팔, 손목, 가운뎃손가락 뿌리, 검지 뿌리, 새끼손가락 뿌리).

각도
  옆 기울기: 손이 아래팔과 나란하면 0. +는 엄지 쪽, -는 새끼손가락 쪽
  굽힘: +는 손바닥 쪽, -는 손등 쪽
  아래팔 돌리기: 팔꿈치를 굽히고 엄지가 위를 볼 때 0. +는 손바닥이 위, -는 손바닥이 아래
  엉덩이 돌리기: 앉아서 허벅지를 제 축으로 안쪽으로 돌린 각도. 정강이가 곧게 늘어지면 0 (부츠와 양말을 벗는 동작만)
팔꿈치가 20도보다 펴진 순간에는 아래팔 돌리기의 기준을 정할 수 없어서 뺀다.
"""
import json
from pathlib import Path

import numpy as np

unit = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
dot = lambda a, b: (a * b).sum(-1)
data = json.loads((Path(__file__).parent / "joint_tracks.json").read_text(encoding="utf-8"))
NAMES = dict(TakeOff="부츠와 양말", LegCross="다리 꼬기", GloveOff="장갑", ChokerOff="초커", HairTie="머리 묶기")


def angles(track, sign):
    shoulder, elbow, wrist, middle, index, pinky = np.asarray(track, float).transpose(1, 0, 2)
    upper, fore = unit(elbow - shoulder), unit(wrist - elbow)
    finger = unit(middle - wrist)
    side = index - pinky
    thumb = unit(side - dot(side, finger)[:, None] * finger)
    palm = np.cross(finger, thumb) * sign
    bent = np.degrees(np.arccos(np.clip(dot(upper, fore), -1, 1)))
    fold = unit(fore * dot(upper, fore)[:, None] - upper)  # 팔꿈치를 굽힐 때 손이 가는 쪽
    inward = unit(np.cross(fore, fold)) * sign
    look = unit(palm - dot(palm, fore)[:, None] * fore)
    turn = np.degrees(np.arctan2(dot(look, fold), dot(look, inward)))
    tilt = np.degrees(np.arcsin(np.clip(-dot(fore, thumb), -1, 1)))
    flex = np.degrees(np.arctan2(-dot(fore, palm), dot(fore, finger)))
    return tilt, flex, turn[bent > 20]


for key, label in (("before", "이전"), ("after", "지금")):
    print(label)
    worst = []
    for name, sides in data[key].items():
        a = [angles(sides["left"], 1), angles(sides["right"], -1)]
        tilt, flex, turn = (np.concatenate([x[i] for x in a]) for i in range(3))
        worst.append((tilt.min(), tilt.max(), flex.min(), flex.max(), turn.min(), turn.max()))
        print(f"  {NAMES[name]}: 옆 기울기 {tilt.min():.0f}..{tilt.max():.0f}도, 굽힘 {flex.min():.0f}..{flex.max():.0f}도, 아래팔 돌리기 {turn.min():.0f}..{turn.max():.0f}도")
    w = np.array(worst)
    print(f"  전체: 엄지 쪽 최대 {w[:, 1].max():.0f}도, 새끼손가락 쪽 최대 {-w[:, 0].min():.0f}도, 아래팔 {w[:, 4].min():.0f}..{w[:, 5].max():.0f}도")


def frame(waist, left, right):
    """골반의 방향: 왼쪽, 뒤, 위"""
    side = unit(left - right)
    up = waist - (left + right) / 2
    up = unit(up - dot(up, side)[..., None] * side)
    return np.stack([side, np.cross(up, side), up], -1)


def hip(rows, rest, sign, key):
    get = lambda r, k: np.asarray(r[k], float)
    pelvis = frame(*(np.array([get(r, k) if k == "waist" else get(r, k)[0] for r in rows]) for k in ("waist", "left", "right")))
    zero = frame(get(rest, "waist"), get(rest, "left")[0], get(rest, "right")[0])
    turn = pelvis @ zero.T
    top, knee, ankle = (np.array([get(r, key)[i] for r in rows]) for i in range(3))
    thigh, shin = (np.einsum("nji,nj->ni", turn, unit(v)) for v in (knee - top, ankle - knee))
    out = []
    for u, v in zip(thigh, shin):
        lift = np.arccos(np.clip(-u[2], -1, 1))
        spread = np.arctan2(u[0], -u[1])  # 허벅지가 향하는 쪽
        c, s = np.cos(spread), np.sin(spread)
        flat = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.0]]) @ v
        c, s = np.cos(lift), np.sin(lift)
        flat = np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]]) @ flat
        if np.degrees(lift) > 60 and np.degrees(np.arccos(np.clip(u @ v, -1, 1))) > 20:
            out.append(np.degrees(np.arctan2(flat[0], flat[1])) * sign)
    return np.array(out)


for key, label in (("before", "이전"), ("after", "지금")):
    a = [hip(data["legs"][key], data["legs"]["rest"], g, k) for g, k in ((1, "left"), (-1, "right"))]
    print(f"{label}: 부츠와 양말을 벗을 때 허벅지를 안쪽으로 가장 많이 돌린 각도 {max(x.max() for x in a):.0f}도")
