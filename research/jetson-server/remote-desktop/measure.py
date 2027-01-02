"""연결 도구의 여는 시간, 전송, 보호 장치를 시연용 복사본으로 잰다. 결과를 표준 출력에 쓴다.
사용: python measure.py <시연 폴더>   (make_demo.py로 만든 폴더. 시연용 연결은 끈 상태)"""
import hashlib, http.client, io, os, re, socket, subprocess, sys, tarfile, tempfile, threading, time
from pathlib import Path

DEMO = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(DEMO / "files"))
import jetson, share

H, MB = "/tmp/jetson-demo", 200
run = lambda c: subprocess.run(["ssh", "-o", "BatchMode=yes", "jetson", c], capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL).stdout.strip()
version = hashlib.sha256(b"".join((jetson.HERE / n).read_bytes() for n in jetson.SCRIPTS)).hexdigest()[:12]


class Probe(jetson.Log):
    def add(self, text): self.lines.append(text)


class Fake:
    """jetson.watch가 쓰는 창. 준비되면 시각을 적는다"""
    def __init__(self): self.ready = threading.Event()
    def set(self, phase, message=""):
        if phase == "ready": self.at = time.perf_counter(); self.ready.set()
    def tell(self, *_): pass


def start():
    view, t, box = Fake(), time.perf_counter(), {}
    real = subprocess.Popen
    def popen(*a, **k): box["p"] = real(*a, **k); return box["p"]
    jetson.subprocess.Popen = popen
    th = threading.Thread(target=jetson.watch, args=(view, Probe(), "virtual", version, False), daemon=True); th.start()
    assert view.ready.wait(30), "열리지 않음"
    jetson.subprocess.Popen = real
    return view.at - t, box["p"], th


def stop(p, th): p.kill(); th.join(8); time.sleep(.6)


def opening():
    for name, cold in (("새로 시작", True), ("켜져 있는 화면에 다시 연결", False)):
        out = []
        for _ in range(5):
            if cold: run(f"HOME={H} bash {H}/.jetson-screen/screen.sh stop")
            s, p, th = start(); out.append(s); stop(p, th)
        print(f"{name}\t" + " ".join(f"{s:.2f}" for s in out) + "\t초")


def transfer():
    data = os.urandom(MB * 1000 * 1000); digest = hashlib.sha256(data).hexdigest()
    for i in range(3):
        t = time.perf_counter(); up = jetson.Upload(); up.add("big.bin", len(data), 0, io.BytesIO(data)); r = up.end(); s = time.perf_counter() - t
        name = r["text"]; same = run(f"sha256sum '{H}/Downloads/{name}'").split()[0] == digest
        print(f"PC에서 젯슨 {MB}MB\t{s:.2f}초 {MB / s:.0f}MB/s\t저장한 이름 {name}\tSHA-256 같음 {same}")
    for i in range(3):
        key = f"{i:016x}"
        run(f"mkdir -p {H}/.jetson-screen/outbox; echo '[\"{H}/Downloads/big.bin\"]' > {H}/.jetson-screen/outbox/{key}.json")
        with tempfile.TemporaryDirectory() as d:
            t = time.perf_counter(); ssh = jetson.share_ssh("send " + key); names, _ = share.unpack(ssh.stdout, d, True); s = time.perf_counter() - t
            ssh.wait(5); same = hashlib.sha256((Path(d) / names[0]).read_bytes()).hexdigest() == digest
        print(f"젯슨에서 PC {MB}MB\t{s:.2f}초 {MB / s:.0f}MB/s\tSHA-256 같음 {same}")
    run(f"rm -f {H}/Downloads/big*.bin {H}/.jetson-screen/outbox/0*")


class Cut(io.RawIOBase):
    """절반만 주고 연결이 끊긴 것처럼 만듦"""
    def __init__(self, n): self.left = n
    def read(self, n=-1):
        if self.left <= 0: raise OSError("cut")
        n = min(n if n > 0 else 65536, self.left); self.left -= n; return b"x" * n


def guards():
    listing = lambda: run(f"ls -A {H}/Downloads")
    before = listing(); up = jetson.Upload()
    try: up.add("half.bin", 20_000_000, 0, Cut(10_000_000)); up.end()
    except OSError: print("절반에서 끊음\t답:", up.abort()["text"], "\t남은 파일 없음", listing() == before)
    with tempfile.TemporaryDirectory() as d:
        for bad in ("../out.txt", "a/../../out.txt"):
            b = io.BytesIO(); t = share.open_out(b); i = tarfile.TarInfo(bad); i.size = 1; t.addfile(i, io.BytesIO(b"x")); share.finish(t); b.seek(0)
            try: share.unpack(b, Path(d) / "in", True); print(f"{bad}\t받아들임")
            except share.Broken as e: print(f"{bad}\t거절: {e}")
        print("폴더 밖에 생긴 파일\t", [p for p in os.listdir(d) if p != "in"])
    view = jetson.View(Probe()); host, port = view.host.split(":")
    def ask(path, **h):
        c = http.client.HTTPConnection(host, int(port), timeout=5); c.request("GET", path, headers=h); return c.getresponse().status
    print("PC 안의 웹 서버\t열쇠 없음", ask("/state"), "\t틀린 열쇠", ask("/state", **{"X-Token": "x"}), "\t다른 Host", ask("/state", Host="example.com", **{"X-Token": view.token}), "\t맞는 열쇠", ask("/state", **{"X-Token": view.token}))
    ip = jetson.saved()[0]
    def reach(h, p):
        try: socket.create_connection((h, p), 2).close(); return "열림"
        except OSError: return "닫힘"
    _, p, th = start()
    print("같은 공유기의 PC에서 젯슨 주소로\tSSH(22)", reach(ip, 22), "\t화면 포트", reach(ip, jetson.PORTS["virtual"])); stop(p, th)


print(time.strftime("# %Y-%m-%d 측정. 시연용 바탕화면, 같은 공유기"))
opening(); transfer(); guards()
