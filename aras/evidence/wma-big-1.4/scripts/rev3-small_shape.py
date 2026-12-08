import functools, http.server, json, os, socketserver, struct, sys, tempfile, threading, zlib
from playwright.sync_api import sync_playwright
SITE=os.path.abspath(sys.argv[1]);VW=int(sys.argv[2]) if len(sys.argv)>2 else 1280
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(Q,directory=SITE));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_address[1]}/big/'
def png(w,h):
    rows=b''.join(b'\x00'+b''.join(bytes((x*255//(w-1),y*255//(h-1),128)) for x in range(w)) for y in range(h))
    ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(rows))+ch(b'IEND',b'')
T=tempfile.mkdtemp();PIC=os.path.join(T,'p.png');open(PIC,'wb').write(png(128,128))
img=lambda pg:pg.evaluate("()=>JSON.parse(localStorage.getItem('big:settings')||'{}').img||{}")
with sync_playwright() as p:
    br=p.chromium.launch();ctx=br.new_context(viewport={'width':VW,'height':900},has_touch=False);pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_timeout(300);pg.locator('input.fileIn').first.set_input_files(PIC);pg.wait_for_timeout(1200)
    pg.evaluate("()=>{let e=document.getElementById('keepOn');while(e){if(e.tagName==='DETAILS')e.open=true;e=e.parentElement}}")
    pg.click('#keepOn');pg.wait_for_timeout(300)
    cv=pg.locator('#cropCv');cv.scroll_into_view_if_needed();r=cv.bounding_box();print('canvas px',round(r['width']),round(r['height']))
    b=img(pg)['keepBox']
    # shrink: drag bottom-right handle to make shape about 40 x 40 css px
    hx,hy=r['x']+(b['x']+b['w'])*r['width'],r['y']+(b['y']+b['h'])*r['height']
    tx,ty=r['x']+b['x']*r['width']+30,r['y']+b['y']*r["height"]+30
    pg.mouse.move(hx,hy);pg.mouse.down();pg.mouse.move(tx,ty,steps=8);pg.mouse.up();pg.wait_for_timeout(400)
    b1=img(pg)['keepBox'];print('small shape (css px): w',round(b1['w']*r['width']),'h',round(b1['h']*r['height']),b1)
    cx,cy=r['x']+(b1['x']+b1['w']/2)*r['width'],r['y']+(b1['y']+b1['h']/2)*r['height']
    pg.mouse.move(cx,cy);pg.mouse.down();pg.mouse.move(cx+60,cy+30,steps=8);pg.mouse.up();pg.wait_for_timeout(400)
    b2=img(pg)['keepBox'];print('after dragging from the centre of the shape by (+60,+30):',b2)
    print('moved (same size, new place):',abs(b2['w']-b1['w'])<1e-9 and abs(b2['h']-b1['h'])<1e-9 and b2['x']!=b1['x'])
    print('resized instead:',abs(b2['w']-b1['w'])>1e-9)
    print('msg',pg.inner_text('#keepMsg'));print('errs',errs)
