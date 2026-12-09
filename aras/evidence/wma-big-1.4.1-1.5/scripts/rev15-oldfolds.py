import sys,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
site=sys.argv[1]
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=site);H.log_message=lambda *a:None
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
u=f'http://127.0.0.1:{srv.server_port}/big/'
with sync_playwright() as p:
  b=p.chromium.launch()
  for st in ['{"learn":true,"about":true,"credits":false,"mosaic":false,"export":false}','[1,2]','"x"','{bad']:
    ctx=b.new_context();pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    ctx.add_init_script(f"if(!sessionStorage.getItem('s')){{localStorage.setItem('big:folds',{json.dumps(st)});sessionStorage.setItem('s','1')}}")
    pg.goto(u);pg.wait_for_timeout(400)
    print(st,pg.evaluate("[...document.querySelectorAll('details[data-fold]')].filter(d=>['aboutAll','learn','phone','about','credits','mosaic','export'].includes(d.dataset.fold)).map(d=>d.dataset.fold+':'+d.open).join(' ')"),errs)
    ctx.close()
  b.close()
