# selena

셀레나 모델 글에 나온 수치를 다시 내는 스크립트입니다. 모델 파일은 저장소에 넣지 않습니다.

```bash
pip install numpy pillow
python3 measure_glb.py Selena_v3.glb    # 부위별 삼각형, 표정 키, 텍스처 크기, 높이
python3 measure_face.py Selena_v3.glb   # 정면 턱선의 반폭을 원화와 비교
python3 measure_glb.py Selena_Rigged.glb  # 뼈 수(몸, 흔들리는 뼈, IK 도우미)까지
python3 measure_motion.py               # 걷기와 달리기에서 발이 미끄러진 거리
```

- 삼각형 수는 GLB 파일에서 센 값입니다. 외곽선용 메시는 GLB에 없어서 빠져 있습니다.
- `measure_face.py`의 원화 값은 정면 원화에서 턱선을 픽셀로 읽은 값이라 약간의 오차가 있습니다.
- `motion_tracks.json`은 신발 바닥 여섯 점의 위치를 60fps로 구운 값입니다. 처음 만든 걷기와 지금의 걷기, 달리기가 들어 있습니다.
