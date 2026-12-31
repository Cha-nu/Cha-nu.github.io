"""머리를 묶는 동안 어깨와 팔꿈치가 얼마나 돌아가는지 잰다.

arm_tracks.json에는 두 팔의 어깨, 팔꿈치, 손목 위치(m)가 10fps로 들어 있다.
가슴을 기준으로 한 좌표라서 몸을 숙이거나 돌려도 값이 바뀌지 않는다.
  before: 처음 만든 동작
  after:  관절 범위를 넣고, 더 느리게 다시 만든 동작
  tying:  두 손이 머리에 닿은 때부터 묶음을 조일 때까지(초)

사용법: python3 measure_arms.py
"""

import json
import pathlib

import numpy as np


def unit(v):
    return v / np.linalg.norm(v)


def angles(shoulder, elbow, wrist, side):
    """팔꿈치를 굽힌 각도, 위팔을 든 각도, 몸 뒤로 넘어간 각도, 바깥으로 돌아간 각도(도)"""
    flip = np.array([side, 1.0, 1.0])  # 오른팔은 좌우를 뒤집어 왼팔처럼 잰다
    upper = unit(elbow - shoulder) * flip
    fore = unit(wrist - elbow) * flip
    bend = np.degrees(np.arccos(np.clip(upper @ fore, -1, 1)))
    lift = np.degrees(np.arccos(np.clip(-upper[2], -1, 1)))
    behind = np.degrees(np.arctan2(upper[1], upper[0]))
    # 늘어뜨린 팔에서 가장 짧은 길로 들어 올렸다고 보고, 거기서 위팔이 자기 축으로 더 돈 각도
    down = np.array([0.0, 0.0, -1.0])
    axis = np.cross(down, upper)
    s, c = np.linalg.norm(axis), down @ upper
    side_of_fore = unit(fore - (fore @ upper) * upper)
    if s > 1e-6:
        k = -axis / s
        v = side_of_fore
        side_of_fore = v * c + np.cross(k, v) * s + k * (k @ v) * (1 - c)
    turn = np.degrees(np.arctan2(side_of_fore[0], -side_of_fore[1]))
    return bend, lift, behind, turn


def main():
    data = json.loads(pathlib.Path(__file__).with_name("arm_tracks.json").read_text())
    for key, label in (("before", "처음"), ("after", "지금")):
        a, b = (int(round(t * data["fps"])) for t in data["tying"][key])
        print(f"{label}: 머리를 묶는 구간 {data['tying'][key][0]}초에서 {data['tying'][key][1]}초")
        for name, side, ko in (("left", 1, "왼팔"), ("right", -1, "오른팔")):
            rows = np.array([angles(*np.array(f), side) for f in data[key][name][a : b + 1]])
            up = rows[(rows[:, 1] > 45) & (rows[:, 1] < 165)]  # 팔을 거의 수직으로 들면 뒤와 바깥의 구분이 없다
            behind = max(np.percentile(up[:, 2], 95), 0)
            turn = np.abs(up[:, 3])
            print(
                f"{label} {ko}: 팔꿈치 최대 {rows[:, 0].max():.0f}도, 위팔이 몸 뒤로 {behind:.0f}도, "
                f"바깥으로 돌아간 각도 중앙값 {np.median(turn):.0f}도, 최대 {turn.max():.0f}도, 112도를 넘은 시간 {np.mean(turn > 112) * 100:.0f}%"
            )


if __name__ == "__main__":
    main()
