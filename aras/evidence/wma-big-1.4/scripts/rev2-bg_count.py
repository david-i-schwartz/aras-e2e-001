import functools, http.server, json, socketserver, sys, threading, os, tempfile, struct, zlib
from playwright.sync_api import sync_playwright
SITE=os.path.abspath(sys.argv[1])
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(Q,directory=SITE));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_address[1]}/big/'
def png(w,h):  # white picture with a red square in the middle
    px=lambda x,y:(200,30,30) if w*0.35<x<w*0.65 and h*0.35<y<h*0.65 else (255,255,255)
    rows=b''.join(b'\x00'+b''.join(bytes(px(x,y)) for x in range(w)) for y in range(h))
    ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(rows))+ch(b'IEND',b'')
T=tempfile.mkdtemp();PIC=os.path.join(T,'a.png');open(PIC,'wb').write(png(64,64))
F="document.querySelectorAll('#studs [data-i]:not(.peg)').length"
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page()
    pg.goto(URL);pg.wait_for_timeout(300)
    pg.locator('input.fileIn').first.set_input_files(PIC);pg.wait_for_function("()=>document.querySelectorAll('#studs [data-i]').length>0");pg.wait_for_timeout(300)
    pg.evaluate("()=>{let e=document.getElementById('keepOn');while(e){if(e.tagName==='DETAILS')e.open=true;e=e.parentElement}}")
    tot=pg.evaluate("document.querySelectorAll('#studs [data-i]').length")
    pg.click('#keepOn');pg.wait_for_timeout(300); a=pg.evaluate(F)
    print('keep only: filled',a,'of',tot,'| msg:',pg.inner_text('#keepMsg'))
    pg.click('#bgOn');pg.wait_for_timeout(300); b=pg.evaluate(F)
    print('keep + background: filled',b,'| empty outside the oval =',tot-a,'(unchanged, the oval did not move) | msg:',pg.inner_text('#keepMsg'))
    br.close()
