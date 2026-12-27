"""걷기와 달리기에서 신발 바닥이 땅에서 미끄러진 거리를 잰다.

사용법: python3 measure_motion.py
motion_tracks.json에는 신발 바닥 여섯 점의 위치(m, 월드 좌표)가 60fps로 들어 있다.
Blender에서 스크립트로 만든 동작을 구운 값이다. 앞은 -Y, 땅은 Z=0이다.

방법: 프레임마다 발에서 가장 낮은 점을 접지점으로 보고, 그 점이 다음 프레임까지
땅 위에서 움직인 수평 거리를 더한다. 접지점이 땅에서 3mm보다 높으면 공중으로 본다.
발이 내려앉는 순간과 떼는 순간(접지의 처음과 마지막 두 구간)은 아직 움직이는 중이라 뺀다.
"""

import json
import pathlib

import numpy as np

GROUND = 0.003  # m


def slip_per_step(sole, fps):
    """한 걸음(접지 한 번)마다 미끄러진 거리의 목록, m"""
    steps = []
    for foot in (sole[:, :3], sole[:, 3:]):
        run = []
        for now, nxt in zip(foot[:-1], foot[1:]):
            i = now[:, 2].argmin()
            if now[i, 2] < GROUND and nxt[i, 2] < GROUND:
                run.append(np.linalg.norm(nxt[i, :2] - now[i, :2]))
            elif run:
                steps.append(run)
                run = []
    # 기록의 첫머리에서 잘린 접지와 너무 짧은 접지는 뺀다
    return [sum(r[2:-2]) for r in steps if len(r) > 0.1 * fps]


def main():
    data = json.loads(pathlib.Path(__file__).with_name("motion_tracks.json").read_text())
    for clip in data["clips"].values():
        slip = slip_per_step(np.array(clip["sole"]), data["fps"])
        print(f"{clip['name']}: 속도 {clip['speed'] * 100:.0f}cm/s, "
              f"한 걸음에 미끄러진 거리 평균 {np.mean(slip) * 100:.2f}cm (걸음 {len(slip)}개)")


if __name__ == "__main__":
    main()
