"""Shrink the crop to sit inside the oval (e.g. zoom on a face), then try to drag the crop."""
import functools, http.server, json, socketserver, struct, sys, threading, zlib, os, tempfile
from playwright.sync_api import sync_playwright
SITE=os.path.abspath(sys.argv[1])
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(Q,directory=SITE));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_address[1]}/big/'
def png(w,h):
    rows=b''.join(b'\x00'+b''.join(bytes((x*255//(w-1),y*255//(h-1),128)) for x in range(w)) for y in range(h))
    ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(rows))+ch(b'IEND',b'')
T=tempfile.mkdtemp();PIC=os.path.join(T,'sq.png');open(PIC,'wb').write(png(200,200))
img=lambda pg:pg.evaluate("()=>JSON.parse(localStorage.getItem('big:settings')).img")
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport={'width':1280,'height':900})
    pg.goto(URL);pg.wait_for_timeout(300)
    pg.locator('input.fileIn').first.set_input_files(PIC);pg.wait_for_function("()=>document.querySelectorAll('#studs [data-i]').length>0");pg.wait_for_timeout(300)
    pg.evaluate("()=>{document.getElementById('keepOn').closest('details').open=true}");pg.click('#keepOn');pg.wait_for_timeout(300)
    cv=pg.locator('#cropCv');cv.scroll_into_view_if_needed();r=cv.bounding_box()
    at=lambda fx,fy:(r['x']+fx*r['width'],r['y']+fy*r['height'])
    I=img(pg);c=I['crop'];print('crop',c,'shape',I['keepBox'])
    # drag bottom-right crop corner inward to make a small crop in the middle-left of the oval... first top-left corner in
    x,y=at(c['x'],c['y']);x+=3;y+=3;pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(*at(0.35,0.35),steps=8);pg.mouse.up();pg.wait_for_timeout(300)
    c=img(pg)['crop'];x,y=at(c['x']+c['w'],c['y']+c['h']);x-=3;y-=3;pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(*at(0.6,0.6),steps=8);pg.mouse.up();pg.wait_for_timeout(300)
    I=img(pg);c=I['crop'];b=I['keepBox'];print('small crop',c,'shape',b)
    # now drag from the middle of the crop
    x,y=at(c['x']+c['w']/2,c['y']+c['h']/2);pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x+60,y,steps=6);pg.mouse.up();pg.wait_for_timeout(300)
    I2=img(pg);print('after dragging the middle of the crop: crop',I2['crop'],'shape',I2['keepBox'])
    print('CROP MOVED' if I2['crop']!=c else 'CROP DID NOT MOVE', '| SHAPE MOVED' if I2['keepBox']!=b else '| shape unchanged')
    c=I['crop'];b=I['keepBox'] if False else b
    ins=lambda X,Y:((X-b['x']-b['w']/2)/(b['w']/2))**2+((Y-b['y']-b['h']/2)/(b['h']/2))**2<=1
    print('all four crop corners inside the oval before the drag:',all(ins(X,Y) for X in (c['x'],c['x']+c['w']) for Y in (c['y'],c['y']+c['h'])))
    br.close()
