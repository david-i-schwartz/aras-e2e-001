import sys,json,threading,http.server,functools
from playwright.sync_api import sync_playwright
site=sys.argv[1];out=sys.argv[2]
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=site);H.log_message=lambda *a:None
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
u=f'http://127.0.0.1:{srv.server_port}/big/'
with sync_playwright() as p:
  b=p.chromium.launch()
  for vw,scheme in ((320,'dark'),(380,'light'),(1280,'dark')):
    ctx=b.new_context(viewport={'width':vw,'height':700},color_scheme=scheme,has_touch=vw<400);pg=ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text))
    pg.goto(u);pg.wait_for_timeout(500)
    r=pg.evaluate("""()=>{const q=document.querySelector('h1 .q').getBoundingClientRect(),h=document.querySelector('h1').getBoundingClientRect();
      return {q:[q.x,q.y,q.width,q.height],h1:[h.x,h.y,h.width,h.height],sw:document.documentElement.scrollWidth}}""")
    print(vw,scheme,r)
    pg.screenshot(path=f'{out}/top-{vw}-{scheme}.png')
    pg.click('h1 .q');pg.wait_for_timeout(100);pg.screenshot(path=f'{out}/tip-{vw}-{scheme}.png');pg.click('h1 .q')
    pg.evaluate("document.getElementById('aboutAll').scrollIntoView()")
    pg.click('#aboutAll>summary');pg.wait_for_timeout(100)
    for s in pg.query_selector_all('#aboutAll>details>summary'): s.click()
    pg.wait_for_timeout(100)
    info=pg.evaluate("""()=>[...document.querySelectorAll('#aboutAll summary')].map(s=>{const r=s.getBoundingClientRect(),cs=getComputedStyle(s);return [s.textContent.trim().slice(0,30),Math.round(r.width),Math.round(r.height),cs.display,cs.listStyleType]})""")
    print(info)
    print('sw',pg.evaluate("document.documentElement.scrollWidth"))
    pg.evaluate("document.getElementById('aboutAll').scrollIntoView()")
    pg.screenshot(path=f'{out}/about-{vw}-{scheme}.png',full_page=False)
    el=pg.query_selector('#aboutAll');el.screenshot(path=f'{out}/aboutel-{vw}-{scheme}.png')
    print('errs',errs);ctx.close()
  # accessibility snapshot
  ctx=b.new_context(viewport={'width':380,'height':700});pg=ctx.new_page();pg.goto(u);pg.wait_for_timeout(400)
  print(pg.locator('header').aria_snapshot())
  print(pg.locator('#aboutAll').aria_snapshot())
  # keyboard: focus About summary and press Enter, Tab to inner
  pg.focus('#aboutAll>summary');pg.keyboard.press('Enter');pg.keyboard.press('Tab')
  print('focus after tab',pg.evaluate("document.activeElement.outerHTML.slice(0,80)"))
  pg.keyboard.press('Enter');print('learn open',pg.evaluate("document.getElementById('learn').open"))
  print(pg.evaluate("localStorage.getItem('big:folds')"))
  b.close()
