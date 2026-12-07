import sys, threading, http.server, functools, socketserver
from playwright.sync_api import sync_playwright
root=sys.argv[1]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(Q,directory=root));port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch()
    for w in (320,380):
      for path in ('big/','' ):
        pg=b.new_page(viewport={'width':w,'height':700})
        pg.goto(f'http://127.0.0.1:{port}/{path}')
        r=pg.evaluate("()=>({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,title:document.title,h1:(document.querySelector('h1')||{}).innerText})")
        print(w,path or 'front',r)
        pg.close()
    b.close()
