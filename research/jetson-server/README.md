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
- `python3 load_charts.py x <출력 폴더>`: 부하 테스트 글의 그래프 두 개입니다. (`data/loadtest.csv`, `data/pregen.csv`)
- `data/loadtest_summary.txt`: 2026-12-31 부하 테스트 요약입니다. 음성 양은 조각 수에서 계산한 추정값입니다.
