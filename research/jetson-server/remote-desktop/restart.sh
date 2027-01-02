#!/bin/bash
# 시연용 바탕화면을 새로 시작. 내가 띄운 것만 끈다
TOOL="$1"   # 연결 도구의 files 폴더
cd "$(dirname "$0")/demo"
[ -f py.pid ] && kill $(cat py.pid) 2>/dev/null
ssh -o BatchMode=yes jetson 'D=/tmp/jetson-demo; [ -d $D/.jetson-screen ] && HOME=$D bash $D/.jetson-screen/screen.sh stop; rm -rf $D/Downloads; mkdir -p $D/Downloads; touch $D/.sudo_as_admin_successful; printf "CPU 온도: 54도\n" > "$D/Downloads/젯슨에서 만든 기록.txt"'
rm -rf pc url.txt "열기 기록.txt"; python ../make_demo.py "$TOOL" .
PYTHONUTF8=1 python files/jetson.py screen > run.log 2>&1 & echo $! > py.pid
for i in $(seq 60); do grep -q "화면 준비됨" "열기 기록.txt" 2>/dev/null && break; sleep .2; done
