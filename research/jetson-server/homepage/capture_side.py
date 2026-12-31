from lib import *
READY="!document.querySelector('#talk').hidden&&!document.querySelector('#next').classList.contains('wait')&&!document.querySelector('#next').hidden"
def enter(s):
    s.until(READY); s.p.click('#next'); s.until("!document.querySelector('#chest').hidden"); s.step(.5); s.p.click('#close'); s.until(READY); s.step(1.5)
with sync_playwright() as p:
    # 처음 만든 양의 눈
    s=Shot(p,'http://localhost:8132/?debug'); s.snap('o_first'); s.step(1); s.p.mouse.click(640,600); s.step(5.2); s.snap('o_face0'); s.step(1); s.snap('o_face1'); s.b.close()
    # 처음 만든 등 반응
    s=Shot(p,'http://localhost:8133/#chest'); enter(s); s.snap('o_yard'); s.p.mouse.click(.133*1280,.335*720)
    for i in range(12): s.step(.083); s.snap(f'o_lamp{i:02d}')
    s.b.close()
    s=Shot(p,'http://localhost:8131/#chest'); enter(s); s.p.mouse.click(640,250); s.step(2.6); s.snap('n_house'); s.b.close()
    s=Shot(p,'http://localhost:8131/#chest'); enter(s); s.p.mouse.click(420,400); s.step(2.6); s.snap('n_sheep'); s.b.close()
    # 휴대폰
    s=Shot(p,'http://localhost:8131/?debug',390,780,2,True); s.until("!document.querySelector('#tap').hidden&&!!window.__village"); s.p.touchscreen.tap(195,600); s.until(READY); s.snap('m_hello')
    for _ in range(3): s.p.tap('#next'); s.step(.3); s.until(READY+"||__village.mode==='walk'")
    s.step(3.2); s.snap('m_walk'); s.p.evaluate("document.querySelector('#skip').click()"); s.until(READY); s.p.tap('#next'); s.until("!document.querySelector('#chest').hidden"); s.step(.3); s.snap('m_chest'); s.b.close(); print('side ok')
