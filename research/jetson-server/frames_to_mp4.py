"""그림 여러 장을 소리 없는 mp4로. 사용: python3 frames_to_mp4.py <그림 폴더> <나올 파일> [초당 장수]"""
import glob, sys, gi; gi.require_version("Gst", "1.0")
from gi.repository import Gst
from PIL import Image
from window_shots import desk, window
Gst.init(None); fs = sorted(glob.glob(sys.argv[1] + "/f[0-9]*.png")); out = sys.argv[2]; fps = int(sys.argv[3]) if len(sys.argv) > 3 else 10
def frame(p):
    win, mask = window(Image.open(p).convert("RGB"), "마인크래프트 서버 관리"); o = Image.new("RGB", (1040, 760), "#dfe3e8"); o.paste(win, (40, 40), mask); return o
enc = Gst.parse_launch(f'appsrc name=a format=time block=true caps=video/x-raw,format=RGB,width=1040,height=760,framerate={fps}/1 ! videoconvert ! video/x-raw,format=I420 ! openh264enc bitrate=1500000 gop-size={fps * 2} complexity=high ! h264parse ! mp4mux faststart=true ! filesink location="{out}"'); a = enc.get_by_name("a"); enc.set_state(Gst.State.PLAYING)
for i, p in enumerate(fs + [fs[-1]] * fps):
    b = Gst.Buffer.new_wrapped(frame(p).tobytes()); b.pts = i * Gst.SECOND // fps; b.duration = Gst.SECOND // fps; a.emit("push-buffer", b)
a.emit("end-of-stream"); print(enc.get_bus().timed_pop_filtered(60 * Gst.SECOND, Gst.MessageType.EOS | Gst.MessageType.ERROR).type, len(fs)); enc.set_state(Gst.State.NULL)
