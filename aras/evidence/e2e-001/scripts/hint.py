import functools, http.server, socketserver, sys, threading
from playwright.sync_api import sync_playwright
SITE=sys.argv[1]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(Q,directory=SITE))
threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_address[1]}/big/'
UAS={'iphone':'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1',
     'android':'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36'}
with sync_playwright() as p:
    br=p.chromium.launch()
    for k,ua in UAS.items():
        for w in (320,380):
            ctx=br.new_context(viewport={'width':w,'height':700},user_agent=ua,is_mobile=True,has_touch=True)
            pg=ctx.new_page(); pg.goto(URL); pg.wait_for_timeout(500)
            hh=pg.locator('#hh')
            t=hh.inner_text() if hh.count() else '(no card)'
            lab=hh.get_attribute('aria-label') if hh.count() else ''
            ov=pg.evaluate('document.documentElement.scrollWidth')
            print(k,w,'aria-label=',repr(lab),'| BLOCK in card:', 'BLOCK' in t, '| scrollWidth',ov)
            print('   ', t.replace('\n',' / ')[:300])
            print('   title:',pg.title(),'| h1:',pg.locator('h1').inner_text())
            ctx.close()
    br.close()
