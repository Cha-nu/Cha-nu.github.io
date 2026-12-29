#!/usr/bin/env bash
# TCP, 기본 UDP, 빠른 모드를 같은 조건에서 비교한다.
# 조건: 봇 50개, 18초, 왕복 36ms(편도 18ms), 패킷 손실 0/1/3%, 난수 시드 1~3. netsim으로 만든 가상 링크.
# 사용: ./bench.sh <asio-dedicated-server 폴더>   결과: data/bench.txt
src="$1"; out="$(cd "$(dirname "$0")" && pwd)/data/bench.txt"; tmp="$(mktemp -d)"
cd "$src" || exit 1
for loss in 0 1 3; do
  for seed in 1 2 3; do for mode in tcp udp fast; do
    flag=""; [ $mode != tcp ] && flag="--$mode"
    timeout 60 ./build/netsim 18 $loss $seed "./build/server 7777 2" "./build/client 10.77.0.1 7777 50 18 --bench $flag" > "$tmp/$loss-$seed-$mode" 2>&1 &
  done; done
  sleep 9; echo "loss $loss%: CPU idle $(vmstat 3 2 | tail -1 | awk '{print $15}')%"
  wait
done
for f in "$tmp"/*; do n=$(basename "$f"); grep -E '^(done|position|chat|link)' "$f" | sed "s/^/$n | /"; done > "$out"
rm -r "$tmp"
