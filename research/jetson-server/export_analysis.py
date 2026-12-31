"""서버 기록(jsonl)에서 글에 쓴 분석 자료만 뽑는다. 사용: python3 export_analysis.py <결과 폴더 1> <결과 폴더 2>   닉네임이나 좌표는 옮기지 않는다."""
import glob, json, os, re, statistics as st, sys
HERE = os.path.dirname(os.path.abspath(__file__)); a, b = sys.argv[1:3]
runs = [(a, "bots.txt", "ramp"), (b, "bots.txt", "spread"), (b, "gather.txt", "gathered"), (b, "far.txt", "far")]
s = ["# 2026-12-31 단계별 값. p95는 5초마다 낸 상위 5% 틱 시간의 평균, stall은 0.1초 넘는 멈춤", "test,bots,seconds,tick_mean_ms,tick_p95_ms,tick_p95_worst_ms,new_chunks,chunks_loaded,entities,stalls,stall_sum_ms,gc_ms"]
NOTE = "멈춤 기록의 generated와 gc_ms는 5초 구간의 누적이라 멈춤의 원인으로 쓰지 않는다"
for d, f, name in runs:
    r = [json.loads(l) for p in glob.glob(d + "/*.jsonl") for l in open(p)]
    for n, t0, t1 in re.findall(r"(\d+)명 시작 (\d+)\n.*?명 끝 (\d+)", open(f"{d}/{f}").read(), re.S):
        t0, t1 = int(t0), int(t1); w = [x for x in r if x["k"] == "server" and t0 < x["t"] <= t1]; z = [x for x in r if x["k"] == "slow" and t0 < x["t"] <= t1]; m = lambda q: st.mean(x[q] for x in w)
        s.append(f"{name},{n},{t1-t0},{m('mspt'):.1f},{m('p95'):.1f},{max(x['p95'] for x in w):.1f},{sum(x['generated'] for x in w)},{m('chunks'):.0f},{m('entities'):.0f},{len(z)},{sum(x['ms'] for x in z)},{sum(x['gc_ms'] for x in w)}")
open(HERE + "/data/loadtest_stages.txt", "w").write("\n".join(s) + "\n"); print("\n".join(s))
