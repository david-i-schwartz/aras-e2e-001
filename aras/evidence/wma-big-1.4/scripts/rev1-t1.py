import json,sys
from playwright.sync_api import sync_playwright
S=sys.argv[1]; URL=sys.argv[2] if len(sys.argv)>2 else 'http://127.0.0.1:8765/big/'
def studs(p): return p.evaluate("()=>{const a=[...document.querySelectorAll('#studs [data-i]')];return{n:a.length,filled:a.filter(e=>!e.classList.contains('peg')).length}}")
def st(p): return p.evaluate("()=>JSON.parse(localStorage.getItem('big:settings')).img")
with sync_playwright() as pw:
    b=pw.chromium.launch(); ctx=b.new_context(viewport={'width':380,'height':800},accept_downloads=True); p=ctx.new_page()
    errs=[];p.on('console',lambda m: errs.append(m.text) if m.type=='error' else None);p.on('pageerror',lambda e:errs.append(str(e)))
    p.goto(URL); p.locator('.fileIn').first.set_input_files(S+'/sq.png'); p.wait_for_timeout(800)
    print('base',studs(p),p.text_content('#sizeInfo'))
    p.check('#keepOn'); p.wait_for_timeout(300)
    print('keep',studs(p),p.text_content('#sizeInfo')); print('msg',p.text_content('#keepMsg'))
    s=st(p);print('settings',s['keep'],s['keepShape'],s['keepBox'],s['crop'])
    # verify studs: outside centre ellipse empty
    r=p.evaluate("""()=>{const a=[...document.querySelectorAll('#studs [data-i]')];return a.map(e=>[+e.dataset.i,e.classList.contains('peg')])}""")
    W=32;bad=0
    kb=s['keepBox'];c=s['crop']
    for i,peg in r:
        x,y=i%W,i//W; px=c['x']+(x+.5)*c['w']/W; py=c['y']+(y+.5)*c['h']/W
        u=(px-kb['x']-kb['w']/2)/(kb['w']/2); v=(py-kb['y']-kb['h']/2)/(kb['h']/2)
        if (u*u+v*v<=1)==peg: bad+=1
    print('mismatch studs',bad,'of',len(r))
    # rectangle
    p.click('button[data-k="img.keepShape"][data-v="rect"]');p.wait_for_timeout(300);print('rect',studs(p),p.text_content('#keepMsg'))
    # drag shape: canvas
    bb=p.locator('#cropCv').bounding_box();print('canvas',bb)
    cx=bb['x']+bb['width']*(kb['x']+kb['w']/2);cy=bb['y']+bb['height']*(kb['y']+kb['h']/2)
    p.mouse.move(cx,cy);p.mouse.down();p.mouse.move(cx+40,cy+20,steps=5);p.mouse.up();p.wait_for_timeout(300)
    s2=st(p);print('after move',s2['keepBox'],s2['crop']==s['crop'],studs(p))
    # crop corner drag (bottom-right)
    p.click('#keepOn');p.wait_for_timeout(200);p.click('#keepOn');p.wait_for_timeout(200)
    print('re-on keepBox same?',st(p)['keepBox']==s2['keepBox'])
    print('errors',errs)
    b.close()
