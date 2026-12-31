from lib import *
READY="!document.querySelector('#talk').hidden&&!document.querySelector('#next').classList.contains('wait')&&!document.querySelector('#next').hidden"
def enter(s):
    s.until(READY); s.p.click('#next'); s.until("!document.querySelector('#chest').hidden"); s.step(.5); s.p.click('#close'); s.until(READY); s.step(1.5)
with sync_playwright() as p:
    for k,port,pt in (('new',8131,(60,190)),('old',8133,(190,240))):
        s=Shot(p,f'http://localhost:{port}/#chest',1700,800); enter(s); s.snap(f'L_{k}'); s.p.mouse.click(*pt)
        for i in range(14): s.step(.083); s.snap(f'L_{k}{i:02d}')
        s.b.close()
