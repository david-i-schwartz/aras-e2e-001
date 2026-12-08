import functools, http.server, json, os, socketserver, struct, sys, tempfile, threading, zlib
from playwright.sync_api import sync_playwright
SITE=os.path.abspath(sys.argv[1])
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(Q,directory=SITE))
threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_address[1]}/big/'
def png(w,h):
    rows=b''.join(b'\x00'+b''.join(bytes((x*255//(w-1),y*255//(h-1),128)) for x in range(w)) for y in range(h))
    def ch(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(rows))+ch(b'IEND',b'')
T=tempfile.mkdtemp();PIC=os.path.join(T,'p.png');open(PIC,'wb').write(png(128,64))
proj=os.path.join(T,'x.big.json');json.dump({'app':'BIG','version':'1.3.2','name':'old','settings':{},'edits':{},'image':None},open(proj,'w'))
def opn(br,w=1280,h=900):
    ctx=br.new_context(viewport={'width':w,'height':h});pg=ctx.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(URL);pg.wait_for_timeout(300)
    pg.evaluate("()=>document.querySelectorAll('details').forEach(d=>d.open=true)")
    return ctx,pg,errs
def pic(pg):
    pg.locator('input.fileIn').first.set_input_files(PIC)
    pg.wait_for_function("()=>!document.getElementById('partsBox').hidden",timeout=20000);pg.wait_for_timeout(300)
with sync_playwright() as p:
    br=p.chromium.launch()
    print('== 3: paint outside shape, message count')
    ctx,pg,errs=opn(br);pic(pg);pg.click('#keepOn');pg.wait_for_timeout(400)
    print(' msg before:',pg.inner_text('#keepMsg'),'| filled',pg.evaluate("document.querySelectorAll('#studs [data-i]:not(.peg)').length"))
    pg.click('[data-k="tap"][data-v="edit"]');pg.click('[data-k="ed.tool"][data-v="pick"]')
    b=pg.locator('#studs [data-i="'+str(16*32+16)+'"]');b.scroll_into_view_if_needed();bb=b.bounding_box();pg.mouse.click(bb['x']+bb['width']/2,bb['y']+bb['height']/2);pg.wait_for_timeout(200)
    print(' tool now', pg.evaluate("JSON.parse(localStorage.getItem('big:settings')).ed"))
    for i in (0,1,2,3):
        b=pg.locator(f'#studs [data-i="{i}"]');b.scroll_into_view_if_needed();bb=b.bounding_box();pg.mouse.click(bb['x']+bb['width']/2,bb['y']+bb['height']/2);pg.wait_for_timeout(150)
    print(' msg after painting 4 outside:',pg.inner_text('#keepMsg'),'| filled',pg.evaluate("document.querySelectorAll('#studs [data-i]:not(.peg)').length"))
    print(' errs',errs)
    ctx.close()
    br.close()
