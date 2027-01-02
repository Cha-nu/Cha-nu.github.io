# jetson-server

`jetson-server-2026-12-29-server-tuning` 글의 수치와 그림입니다.

```bash
./bench.sh <asio-dedicated-server 폴더>      # data/bench.txt를 새로 측정 (약 1분)
python3 make_figs.py <출력 폴더> [캡처 원본]
```

- `data/bench.txt`: 2026-12-29 측정. 같은 손실률의 9개를 동시에 돌렸고, 그동안 CPU 여유는 88% 이상이었습니다.
- `data/ping.txt`: 2026-12-27 핑 측정 기록입니다. Wi-Fi 값은 유선으로 바꾸기 전에 잰 것입니다.
- `data/load.txt`: 2026-12-29 30분 CPU 부하 기록입니다. (경과 초, tj 온도, 가장 느린 코어의 kHz)

## 2026-12-31 글 네 편

`python3 window_shots.py <자료 폴더> <출력 폴더>`로 창 모양 그림을 만듭니다. 자료 폴더의 화면과 월드 그림은 저장소에 넣지 않았습니다.

- `data/server_bench.txt`: 2026-12-30 측정. 접속자 없이 한 서버씩 돌린 값입니다.
- `data/hanok_check.txt`, `data/deploy_log.txt`: 2026-12-31 실제 출력에서 옮겼습니다.
- `python3 load_charts.py x <출력 폴더>`: 부하 테스트 글의 그래프 두 개입니다. (`data/loadtest.txt`, `data/pregen.txt`)
- `data/loadtest_summary.txt`: 2026-12-31 부하 테스트 요약입니다. 음성 양은 조각 수에서 계산한 추정값입니다.

### 분석과 비교 (같은 날 추가)

```bash
python3 export_analysis.py                    # 원본 측정 기록에서 data/loadtest_stages.txt
python3 analysis_charts.py x <출력 폴더>       # 부하 분석, 렉 줄이기 비교 그래프
python3 flow_charts.py x <출력 폴더> <캡처 폴더>  # 관리 창, 접속 경로, 공유기 예시, 여섯 겹 그림
python3 frames_to_mp4.py                      # 관리 창 영상
```

- `data/loadtest_stages.txt`: 부하 테스트 단계별 틱 시간, 새 청크, 몹 수, 멈춤입니다.
- `data/compare.txt`, `data/profile.txt`, `data/stalls.txt`: 2026-12-31 복사본끼리 비교한 값입니다. 메모리 2GB, 코어 6개, 봇 12명(멀리 보내기는 8명)이고 JFR로 기록했습니다.
- `19_router_example.png`는 실제 공유기 화면이 아니라 설명용으로 그린 가상 화면입니다.

## 2027-01-02 오픈 글

```bash
node open_charts.cjs <블로그 그림 폴더> <노션 그림 폴더> [한글 글꼴 woff2]   # 02, 13~16번 그림과 notion_figs/
```

- 글 폭(약 700px)과 휴대폰에서 읽히도록 폭 720px, 글씨 22px 이상으로 그립니다. `20_structure.png`, `21_installer.png`, `22_titles.png`는 `notion_figs/`의 그림과 같습니다. 설치기 버전과 날짜는 홈페이지 저장소의 커밋 기록에서 옮겼습니다.
- `data/open_numbers.json`: 저장소에서 센 커밋, PR, 파일 수와 밸런스 값입니다. 성능 값은 위의 측정 자료에서 옮겼습니다.

## homepage

서버 홈페이지 글(`jetson-server-2026-12-31-homepage`)의 그림과 영상을 만든 스크립트입니다.

- `blink.py`: 홈페이지 코드의 눈 뜨기 값을 그래프로 그립니다.
- `lib.py`, `capture_*.py`: 페이지의 시계를 한 프레임씩 넘기며 화면을 찍습니다. 지금 버전(포트 8131), 첫 버전(커밋 `605baf8`, 8132), 등을 고치기 전 버전(`c3bfd16`, 8133)을 각각 `python3 -m http.server`로 띄워 두고 실행합니다.
- `compose.py`: 찍은 화면을 글에 넣을 그림으로 묶습니다.
