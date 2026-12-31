import os
from lib import *
READY="!document.querySelector('#talk').hidden&&!document.querySelector('#next').classList.contains('wait')&&!document.querySelector('#next').hidden"
with sync_playwright() as p:
    for d in 'AB': os.makedirs(d,exist_ok=True)
    s=Shot(p,'http://localhost:8131/?debug')
    s.rec='A'; s.until("!document.querySelector('#tap').hidden&&!!window.__village"); s.step(.5); s.snap('s_sleep')
    s.p.mouse.click(640,600); s.step(3.6); s.snap('s_half'); s.step(1.8); s.snap('s_face')
    s.until(READY); s.step(1.0); s.snap('s_hello'); s.rec=None
    s.p.click('#next'); s.until(READY); s.snap('s_line2'); s.p.click('#next'); s.until(READY)
    s.n=0; s.rec='B'; s.step(.4); s.p.click('#next'); s.until("__village.mode==='walk'"); s.step(1.2); s.snap('s_walk1'); s.p.keyboard.down('w')
    for i in range(2,9): 
        s.step(1.0); s.snap(f's_walk{i}')
        if s.p.evaluate("__village.mode")!='walk': break
    s.until("__village.mode==='arrive'"); s.p.keyboard.up('w'); s.until(READY); s.step(.6); s.snap('s_arrive')
    s.p.click('#next'); s.step(.8); s.snap('s_open'); s.until("!document.querySelector('#chest').hidden"); s.step(1.6); s.snap('s_chest'); s.rec=None
    s.p.click('#close'); s.until(READY); s.step(1.5); s.snap('s_yard')
    s.p.mouse.click(.133*1280,.335*720)   # 등
    for i in range(12): s.step(.083); s.snap(f'n_lamp{i:02d}')
    s.step(3); s.b.close(); print('main ok')
