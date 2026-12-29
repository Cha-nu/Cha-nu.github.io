# selena

셀레나 모델 글에 나온 수치를 다시 내는 스크립트입니다. 모델 파일은 저장소에 넣지 않습니다.

```bash
pip install numpy pillow
python3 measure_glb.py Selena_v3.glb    # 부위별 삼각형, 표정 키, 텍스처 크기, 높이
python3 measure_face.py Selena_v3.glb   # 정면 턱선의 반폭을 원화와 비교
python3 measure_glb.py Selena_Rigged.glb  # 뼈 수(몸, 흔들리는 뼈, IK 도우미)까지
python3 measure_motion.py               # 걷기와 달리기에서 발이 미끄러진 거리
python3 measure_turn.py                 # 빠르게 돌 때 긴 머리가 몸 앞으로 넘어온 비율
python3 measure_leg.py [그림.png]       # 맨발 다리의 폭이 높이마다 줄어드는 정도와 그래프(matplotlib 필요)
python3 measure_backface.py Selena_v3.glb  # 앞머리 뿌리에서 뒷면이 먼저 보이는 비율
```

- 삼각형 수는 GLB 파일에서 센 값입니다. 외곽선용 메시는 GLB에 없어서 빠져 있습니다.
- `measure_face.py`의 원화 값은 정면 원화에서 턱선을 픽셀로 읽은 값이라 약간의 오차가 있습니다.
- `motion_tracks.json`은 신발 바닥 여섯 점의 위치를 60fps로 구운 값입니다. 처음 만든 걷기와 지금의 걷기, 달리기가 들어 있습니다.
- `turn_tracks.json`은 한 바퀴 도는 동안 허리 아래까지 내려온 긴 머리 관절 25개의 위치를 20fps로 뽑은 값입니다. 캡슐을 더하기 전과 지금이 들어 있습니다.
- `leg_profile.json`은 왼쪽 다리를 1cm 높이마다 자른 단면의 폭과 깊이(mm)입니다. 부츠용 정강이에 발만 붙인 이전 상태와 지금이 들어 있습니다.
- `measure_backface.py`는 고치기 전과 뒤의 GLB를 차례로 넣어 비교합니다. 45방향에서 1mm 격자로 그립니다.
