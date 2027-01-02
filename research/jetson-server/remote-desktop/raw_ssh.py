"""파일 처리 없이 SSH로 60MB를 밀어 넣는 속도를 ssh 프로그램별로 비교. 사용: python raw_ssh.py"""
import subprocess, time
from pathlib import Path
data = bytes(60_000_000)
for name, cmd in (("Windows OpenSSH", [r"C:\Windows\System32\OpenSSH\ssh.exe"]), ("Git에 든 ssh", [r"C:\Program Files\Git\usr\bin\ssh.exe", "-F", (Path.home() / ".ssh/config").as_posix()])):
    t = time.perf_counter(); r = subprocess.run([*cmd, "-o", "BatchMode=yes", "jetson", "cat >/dev/null"], input=data, capture_output=True); s = time.perf_counter() - t
    print(f"{name}\t{60 / s:.0f}MB/s" if r.returncode == 0 else f"{name}\t실패")
