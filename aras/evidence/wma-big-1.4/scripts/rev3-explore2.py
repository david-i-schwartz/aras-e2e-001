import functools, http.server, json, os, socketserver, struct, sys, tempfile, threading, zlib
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
T=tempfile.mkdtemp();PIC=os.path.join(T,'p.png');open(PIC,'wb').write(png(128,64))
PJ=os.path.join(T,'x.big.json');json.dump({'app':'BIG','version':'1.3.2','name':'x','settings':{},'edits':{}},open(PJ,'w'))
def opn(br):
    ctx=br.new_context(viewport={'width':1280,'height':900});pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(URL);pg.wait_for_timeout(300)
    pg.evaluate("()=>{let e=document.getElementById('keepOn');while(e){if(e.tagName==='DETAILS')e.open=true;e=e.parentElement}}");return ctx,pg,errs
img=lambda pg:pg.evaluate("()=>JSON.parse(localStorage.getItem('big:settings')||'{}').img||{}")
with sync_playwright() as p:
    br=p.chromium.launch()
    print('== 1 no picture: tick keep, open project')
    ctx,pg,errs=opn(br)
    print(' keepOn visible', pg.is_visible('#keepOn'))
    if pg.is_visible('#keepOn'):
        pg.click('#keepOn');pg.wait_for_timeout(300)
        pg.set_input_files('#projIn',PJ);pg.wait_for_timeout(400);print(' asks:',pg.is_visible('#projAsk'), pg.inner_text('#projAskQ') if pg.is_visible('#projAsk') else pg.inner_text('#projMsg'))
    ctx.close()
    print('== 2 picture: rect, new picture')
    ctx,pg,errs=opn(br);pg.locator('input.fileIn').first.set_input_files(PIC);pg.wait_for_timeout(1000)
    pg.evaluate("()=>{let e=document.getElementById('keepOn');while(e){if(e.tagName==='DETAILS')e.open=true;e=e.parentElement}}")
    pg.click('#keepOn');pg.wait_for_timeout(300);pg.click('[data-k="img.keepShape"][data-v="rect"]');pg.wait_for_timeout(300)
    pg.locator('input.fileIn').first.set_input_files(PIC);pg.wait_for_timeout(1000)
    print(' shape after new picture:',img(pg).get('keepShape'))
    pg.click('[data-k="img.keepShape"][data-v="oval"]');pg.wait_for_timeout(300)
    print('== 4 press inside oval bbox, outside oval, inside crop')
    I=img(pg);c,b=I['crop'],I['keepBox'];print(' crop',c,'box',b)
    cv=pg.locator('#cropCv');cv.scroll_into_view_if_needed();r=cv.bounding_box()
    cv=pg.locator('#cropCv');cv.scroll_into_view_if_needed();r=cv.bounding_box();fx,fy=b['x']+b['w']*0.1,b['y']+b['h']*0.1;print(' canvas',r['width'],r['height'])
    x,y=r['x']+fx*r['width'],r['y']+fy*r['height']
    pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x+30,y+0,steps=5);pg.mouse.up();pg.wait_for_timeout(400)
    I2=img(pg);print(' crop moved:',I2['crop']!=c,' shape moved:',I2['keepBox']!=b)
    print(' errs',errs)
    ctx.close()
