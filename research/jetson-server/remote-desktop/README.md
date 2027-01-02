# remote-desktop

`jetson-server-2027-01-02-remote-desktop` 글의 수치, 화면, 그림입니다. 연결 도구의 원본은 이 저장소에 없습니다.

실제로 쓰는 바탕화면 대신, 포트와 홈 폴더를 바꾼 시연용 복사본(`/tmp/jetson-demo`)을 찍고 쟀습니다.

```bash
bash restart.sh <도구의 files 폴더>      # 시연용 바탕화면 시작. 보낼 파일은 demo/send/에 둔다
chrome --headless=new --remote-debugging-port=9333 --user-data-dir=<빈 폴더> about:blank
node record.mjs                          # frames/, shots/ (shots 폴더는 미리 만든다)
python measure.py demo                   # data/measure.txt. 녹화용 연결은 끄고 실행 (약 80초)
python raw_ssh.py                        # data/raw_ssh.txt
python charts.py x <출력 폴더>            # 구조 그림 두 개
```

- `make_demo.py`는 터미널의 GTK 버전 오류도 복사본에서 고칩니다.
- 여는 시간은 프로그램이 연결을 시작한 때부터 화면 포트가 응답할 때까지입니다. 창이 그려지는 시간은 들어 있지 않습니다.
