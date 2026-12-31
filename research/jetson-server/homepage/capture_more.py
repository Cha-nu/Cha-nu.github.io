from lib import *
READY="!document.querySelector('#talk').hidden&&!document.querySelector('#next').classList.contains('wait')&&!document.querySelector('#next').hidden"
def enter(s):
    s.until(READY); s.p.click('#next'); s.until("!document.querySelector('#chest').hidden"); s.step(.5); s.p.click('#close'); s.until(READY); s.step(1.5)
import sys
with sync_playwright() as p:
    s=Shot(p,'http://localhost:8131/#chest',1440,720); enter(s); s.snap('w_yard'); s.b.close()
    s=Shot(p,'http://localhost:8131/#chest'); enter(s); s.p.mouse.click(285,400); s.step(2.6); s.snap('n_sheep'); s.p.mouse.click(1150,415); s.step(.25); s.snap('n_jar'); s.b.close()
    UA='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'
    s=Shot(p,'about:blank',390,780,2,True); s.c.close(); s.c=s.b.new_context(viewport={'width':390,'height':780},device_scale_factor=2,is_mobile=True,has_touch=True,locale='ko-KR',user_agent=UA); s.p=s.c.new_page(); s.p.add_init_script(FAKE); s.p.goto('http://localhost:8131/#chest'); s.p.wait_for_timeout(2500)
    s.until(READY); s.p.tap('#next'); s.until("!document.querySelector('#chest').hidden"); s.step(.3); s.snap('m_chest'); s.b.close()
