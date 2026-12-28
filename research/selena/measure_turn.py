"""한 바퀴 빠르게 돌 때 긴 뒷머리가 몸 앞으로 넘어온 비율을 잰다.

turn_tracks.json에는 허리보다 아래로 내려온 긴 머리의 관절 위치(m)가 들어 있다.
가슴 아래쪽 척추를 원점으로 놓은 좌표라서 몸이 돌아도 앞은 항상 -Y다.
"""

import json
import pathlib

FRONT = -0.06  # 이보다 앞이면 몸 앞으로 넘어온 것으로 본다 (m)
SIDE = 0.30  # 몸에서 옆으로 멀리 날린 머리는 뺀다 (m)


def share(frame):
    crossed = [x for x, y, z in frame if y < FRONT and abs(x) < SIDE]
    return 100 * len(crossed) / len(frame)


def main():
    data = json.loads(pathlib.Path(__file__).with_name("turn_tracks.json").read_text())
    print(f"관절 {len(data['joints'])}개, {len(data['before'])}장면 ({data['fps']}fps)")
    for key, label in (("before", "캡슐을 더하기 전"), ("after", "지금")):
        s = [share(f) for f in data[key]]
        print(f"{label}: 평균 {sum(s) / len(s):.0f}%, 가장 많을 때 {max(s):.0f}%")


if __name__ == "__main__":
    main()
