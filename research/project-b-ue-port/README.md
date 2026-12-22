# project-b-ue-port

[ProjectB] Godot에서 언리얼 5.9로 포팅 (`src/content/posts/project-b-2026-12-19-godot-to-unreal-port.md`) 글의 그림과 개수.

- `make_figs.py <Godot 캡처 폴더> <언리얼 Saved/Screenshots> <출력 폴더>`: 두 게임의 자동 점검 캡처를 위아래로 붙인 비교 그림과 도식 네 장을 만든다.
  - Godot 캡처: `godot --path . -- --autotest` 가 `%APPDATA%/Godot/app_userdata/ProjectB/autotest_*.png` 로 남긴다.
  - 언리얼 캡처: `UnrealEditor.exe <uproject> /Game/Map/Basic -game -windowed -resx=1600 -resy=900 -morseshot -morseflow` 가 `Saved/Screenshots/flow_N.png` 로 남긴다 (`title_0.png`, `test_3.png` 는 `-morsetitle`, `-morsetest`).
  - 결과 창의 골드(260)와 별(2)은 같은 실행의 로그 `MORSE end: ...` 줄에 나온다.
- `counts.sh <Godot 프로젝트> <언리얼 프로젝트>`: 글에 쓴 줄 수·파일 수·메시 수를 다시 센다.
