import json,sys
from playwright.sync_api import sync_playwright
S=sys.argv[1]; URL='http://127.0.0.1:8765/big/'
def st(p): return p.evaluate("()=>JSON.parse(localStorage.getItem('big:settings')).img")
def drag(p,x0,y0,x1,y1):
    p.mouse.move(x0,y0);p.mouse.down();p.mouse.move(x1,y1,steps=6);p.mouse.up();p.wait_for_timeout(300)
def bbox(p):
    p.locator('#cropCv').scroll_into_view_if_needed();p.wait_for_timeout(200);return p.locator('#cropCv').bounding_box()
def run(keep):
  with sync_playwright() as pw:
    b=pw.chromium.launch(); p=b.new_context(viewport={'width':380,'height':800}).new_page()
    p.goto(URL); p.locator('.fileIn').first.set_input_files(S+'/wide.png'); p.wait_for_timeout(800)
    if keep: p.check('#keepOn'); p.wait_for_timeout(300)
    bb=bbox(p);s=st(p);c=s['crop']
    x0=bb['x']+bb['width']*c['x'];y0=bb['y']+bb['height']*c['y']
    drag(p,x0,y0,x0+20,y0+20);s2=st(p)
    print('keep',keep,'corner-inward: crop changed',s2['crop']!=c,'keepBox changed',s2['keepBox']!=s['keepBox'])
    c=s2['crop'];s=s2
    x=bb['x']+bb['width']*(c['x']+c['w']/2);y=bb['y']+bb['height']*(c['y']+c['h']/2)
    drag(p,x,y,x+40,y);s3=st(p);print('keep',keep,'centre drag: crop moved',s3['crop']!=c,'keepBox moved',s3['keepBox']!=s['keepBox'])
    b.close()
run(False);run(True)
