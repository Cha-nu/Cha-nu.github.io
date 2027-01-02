"""연결 도구를 시연용으로 복사. 포트, 젯슨 홈 폴더, 받는 폴더를 바꿔 실제로 쓰는 바탕화면과 섞이지 않게 한다.
사용: python make_demo.py <도구의 files 폴더> <시연 폴더>"""
import shutil, sys
from pathlib import Path
src, out = Path(sys.argv[1]), Path(sys.argv[2]) / "files"
out.mkdir(parents=True, exist_ok=True)
for n in ("screen.sh", "install.sh", "report.sh", "term.py", "keys.xml", "share.py", "viewer.html", "jetson.py"):
    shutil.copy2(src / n, out / n)
H = "/tmp/jetson-demo"
def sub(name, pairs):
    p = out / name; t = p.read_bytes().decode("utf-8")
    for a, b in pairs:
        assert a in t, (name, a); t = t.replace(a, b)
    p.write_bytes(t.encode("utf-8"))
sub("screen.sh", [("VPORT=5918", "VPORT=5938")])
sub("jetson.py", [('"virtual": 5918', '"virtual": 5938'), ("46917", "46937"),
    ("~/.jetson-screen", H + "/.jetson-screen"), ("jetson:.jetson-screen/", f"jetson:{H}/.jetson-screen/"),
    ("then bash screen.sh", f"then HOME={H} bash screen.sh"), ("exec /usr/bin/python3", f"exec env HOME={H} /usr/bin/python3"),
    ('    return os.path.join(path, "젯슨")', '    return str(HERE.parent / "pc" / "젯슨")'),
    ('    """주소창 없는 창으로 열기.', '    (HERE.parent / "url.txt").write_text(url); return\n    """주소창 없는 창으로 열기.')])
# 시연 중에 찾은 오류: GTK 4가 함께 깔린 장비에서는 Gdk 버전도 정해야 터미널이 뜬다
sub("term.py", [('gi.require_version("Gtk", "3.0")', 'gi.require_version("Gtk", "3.0")\ngi.require_version("Gdk", "3.0")')])
print("ok")
