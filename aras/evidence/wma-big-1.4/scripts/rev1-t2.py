import json,sys
from playwright.sync_api import sync_playwright
S=sys.argv[1]; URL='http://127.0.0.1:8765/big/'
def studs(p): return p.evaluate("()=>{const a=[...document.querySelectorAll('#studs [data-i]')];return{n:a.length,filled:a.filter(e=>!e.classList.contains('peg')).length}}")
def st(p): return p.evaluate("()=>JSON.parse(localStorage.getItem('big:settings')).img")
def drag(p,x0,y0,x1,y1):
    p.mouse.move(x0,y0);p.mouse.down();p.mouse.move(x1,y1,steps=6);p.mouse.up();p.wait_for_timeout(300)
def bbox(p):
    p.locator('#cropCv').scroll_into_view_if_needed();p.wait_for_timeout(200);return p.locator('#cropCv').bounding_box()
with sync_playwright() as pw:
    b=pw.chromium.launch(); ctx=b.new_context(viewport={'width':380,'height':800}); p=ctx.new_page()
    p.goto(URL); p.locator('.fileIn').first.set_input_files(S+'/sq.png'); p.wait_for_timeout(800)
    p.check('#keepOn'); p.wait_for_timeout(300)
    bb=bbox(p);s=st(p);kb=s['keepBox']
    cx=bb['x']+bb['width']*(kb['x']+kb['w']/2);cy=bb['y']+bb['height']*(kb['y']+kb['h']/2)
    drag(p,cx,cy,cx+30,cy+20);s2=st(p);print('move shape',s2['keepBox'],'crop same',s2['crop']==s['crop'],studs(p))
    # resize via handle top-left
    kb=s2['keepBox'];hx=bb['x']+bb['width']*kb['x'];hy=bb['y']+bb['height']*kb['y']
    drag(p,hx,hy,hx-20,hy-10);print('resize',st(p)['keepBox'])
    # now wide picture: crop small
    p.locator('.fileIn').nth(1).set_input_files(S+'/wide.png'); p.wait_for_timeout(800)
    s=st(p);print('wide crop',s['crop'],'keep',s['keep'],'keepBox',s['keepBox'],studs(p),p.text_content('#keepMsg'))
    p.click('#keepReset');p.wait_for_timeout(300)
    bb=bbox(p);s=st(p);c=s['crop'];print('canvas',bb,'crop',c,'kb',s['keepBox'])
    # tap exactly on crop top-left corner and drag outward-left/down to resize crop
    x0=bb['x']+bb['width']*c['x'];y0=bb['y']+bb['height']*c['y']+1
    drag(p,x0,y0,x0-25,y0+5)
    s3=st(p);print('after crop corner drag: crop',s3['crop'],'changed',s3['crop']!=c,'keepBox changed',s3['keepBox']!=s['keepBox'],s3['keepBox'])
    # same with keep off as control
    p.uncheck('#keepOn');p.wait_for_timeout(300);p.click('#cropReset');p.wait_for_timeout(300)
    bb=bbox(p);s=st(p);c=s['crop']
    x0=bb['x']+bb['width']*c['x'];y0=bb['y']+bb['height']*c['y']+1
    drag(p,x0,y0,x0-25,y0+5);s4=st(p);print('control keep off: crop changed',s4['crop']!=c,s4['crop'])
    # try to move crop with keep on: drag centre of crop
    p.check('#keepOn');p.wait_for_timeout(300);p.click('#keepReset');p.wait_for_timeout(300)
    bb=bbox(p);s=st(p);c=s['crop'];cnt=0;moved=0
    for fx in [i/10 for i in range(1,10)]:
      for fy in [i/10 for i in range(1,10)]:
        st0=st(p)
        x=bb['x']+bb['width']*(c['x']+c['w']*fx);y=bb['y']+bb['height']*(c['y']+c['h']*fy)
        p.evaluate("()=>{}")
        drag(p,x,y,x+3,y)
        s5=st(p);cnt+=1
        if s5['crop']!=st0['crop']:moved+=1
        p.click('#keepReset');p.wait_for_timeout(100)
        c=st(p)['crop']
    print('crop-move grabs',moved,'of',cnt)
    b.close()
