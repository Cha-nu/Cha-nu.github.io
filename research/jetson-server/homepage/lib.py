from playwright.sync_api import sync_playwright
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
FAKE='''(()=>{let T=0,id=1,q=new Map(),tm=new Map();performance.now=()=>T;
window.requestAnimationFrame=f=>{q.set(++id,f);return id};window.cancelAnimationFrame=i=>q.delete(i);
window.setTimeout=(f,d=0,...a)=>{tm.set(++id,{f,at:T+d,a});return id};window.clearTimeout=i=>tm.delete(i);
Math.random=(s=>()=>{s=(s*16807)%2147483647;return s/2147483647})(7);
window.__step=ms=>{T+=ms;for(const[i,t]of[...tm])if(t.at<=T){tm.delete(i);t.f(...t.a)}const c=[...q];q=new Map();for(const[,f]of c)f(T)}})()'''
class Shot:
    def __init__(s,p,url,w=1280,h=720,dpr=1,mobile=False,fps=24):
        s.b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS)
        s.c=s.b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,is_mobile=mobile,has_touch=mobile,locale='ko-KR')
        s.p=s.c.new_page(); s.p.on('pageerror',lambda e:print('ERR',e)); s.p.add_init_script(FAKE); s.dt=1000/fps; s.n=0; s.rec=None
        s.p.goto(url); s.p.wait_for_load_state('networkidle'); s.p.wait_for_timeout(1500)
    def step(s,sec):
        for _ in range(round(sec*1000/s.dt)):
            s.p.evaluate('d=>__step(d)',s.dt)
            if s.rec: s.p.screenshot(path=f'{s.rec}/{s.n:05d}.png'); s.n+=1
    def until(s,js,limit=60):
        t=0
        while not s.p.evaluate(js):
            s.step(s.dt/1000); t+=s.dt/1000
            if t>limit: raise SystemExit('timeout '+js)
    def snap(s,name): s.p.screenshot(path=name+'.png')
