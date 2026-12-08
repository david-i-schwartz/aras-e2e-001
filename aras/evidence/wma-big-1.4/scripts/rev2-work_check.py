import functools, http.server, json, socketserver, sys, threading, os, tempfile, struct, zlib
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
T=tempfile.mkdtemp();PIC=os.path.join(T,'a.png');open(PIC,'wb').write(png(64,64))
P=os.path.join(T,'p.big.json');json.dump({'app':'BIG','version':'1.3.2','name':'x','settings':{},'edits':{}},open(P,'w'))
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page()
    pg.goto(URL);pg.wait_for_timeout(300)
    pg.locator('input.fileIn').first.set_input_files(PIC);pg.wait_for_function("()=>document.querySelectorAll('#studs [data-i]').length>0");pg.wait_for_timeout(300)
    pg.evaluate("()=>{let e=document.getElementById('keepOn');while(e){if(e.tagName==='DETAILS')e.open=true;e=e.parentElement}}")
    pg.set_input_files('#projIn',P);pg.wait_for_timeout(400)
    print('asks:',pg.is_visible('#projAsk'))
    pg.click('#keepOn');pg.wait_for_timeout(300)
    pg.click('#projGo');pg.wait_for_timeout(500)
    print('after ticking Keep only a shape while the question shows, Open it ->',
          'asked again' if pg.is_visible('#projAsk') else 'OPENED without asking again', '| keep now', pg.is_checked('#keepOn'))
    br.close()
