"""BIG 1.5: About section (house rule 10) and the title's ? tip. Usage: python big_about.py SITE_DIR"""
import sys,re,json,threading,http.server,functools
from playwright.sync_api import sync_playwright
site=sys.argv[1];fails=[]
def check(ok,msg):
    print(('PASS ' if ok else 'FAIL ')+msg)
    if not ok:fails.append(msg)
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=site);H.log_message=lambda *a:None
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
u=f'http://127.0.0.1:{srv.server_port}/big/'
man=json.load(open(f'{site}/big/manifest.webmanifest',encoding='utf-8'))
check(len(man.get('description',''))>40,'the install manifest still has a description')
front=open(f'{site}/index.html',encoding='utf-8').read()
m=re.search(r'BIG: BLOCK Image Generator</b><span class="sub">([^<]*)</span>',front)
check(bool(m and len(m.group(1))>40),'the front page still describes BIG')
app=open(f'{site}/big/index.html',encoding='utf-8').read()
import os
check('rel="manifest"' in app and man.get('display') in ('standalone','fullscreen') and any('512' in i.get('sizes','') for i in man.get('icons',[])),'review Y1: big/ links an installable manifest (On Your Phone says it opens like an app)')
check(os.path.exists(f'{site}/big/sw.js') and 'serviceWorker.register' in app,'review Y1: big/ registers a service worker (On Your Phone says it works without a connection)')
errs=[]
with sync_playwright() as p:
  b=p.chromium.launch()
  for vw,scheme in ((320,'dark'),(380,'light'),(1280,'dark')):
    ctx=b.new_context(viewport={'width':vw,'height':844},color_scheme=scheme);pg=ctx.new_page()
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text))
    pg.goto(u);pg.wait_for_timeout(400)
    tag=f'[{vw}px {scheme}] '
    # header
    check(pg.evaluate("(()=>{const h=document.querySelector('header');const c=h.cloneNode(true);c.querySelectorAll('[hidden],.tip').forEach(e=>e.remove());return !/brick mosaic|parts list|stays in this browser/i.test(c.textContent)})()"),tag+'review Y3: none of the old text shows under the title outside the tip')
    q=pg.locator('h1 .q')
    check(q.count()==1,tag+'a ? sits beside the title')
    if q.count():
      bb=q.bounding_box();check(bb['width']>=44 and bb['height']>=44,tag+f'the title ? is 44 px to tap ({bb["width"]:.0f}x{bb["height"]:.0f})')
      tid=q.get_attribute('aria-controls');tip=pg.locator('#'+tid)
      check(tip.is_hidden() and q.get_attribute('aria-expanded')=='false',tag+'the tip starts hidden')
      q.click();check(tip.is_visible() and q.get_attribute('aria-expanded')=='true' and 'brick mosaic' in tip.inner_text(),tag+'the ? shows what BIG does')
      q.click();check(tip.is_hidden(),tag+'the ? hides it again')
    # About
    a=pg.locator('main details#aboutAll')
    check(a.count()==1,tag+'one About section')
    if a.count():
      check(pg.evaluate("(()=>{const g=[...document.querySelectorAll('main details.group')];return g[g.length-1].id==='aboutAll'})()"),tag+'About is the last section')
      check(pg.locator('#aboutAll>summary h2').inner_text().strip()=='About',tag+'its heading is an h2 "About"')
      check(not pg.evaluate("document.getElementById('aboutAll').open"),tag+'About starts closed')
      kids=pg.evaluate("[...document.querySelectorAll('#aboutAll>details')].map(d=>[d.querySelector(':scope>summary h3')?d.querySelector(':scope>summary h3').firstChild.textContent.trim():'',d.open])")
      check([k[0] for k in kids]==['Learn the Ideas','On Your Phone','This Version','Credits'],tag+f'fold-outs in order: {[k[0] for k in kids]}')
      check(all(not k[1] for k in kids),tag+'each fold-out starts closed')
      pg.click('#aboutAll>summary')
      hs=pg.evaluate("[...document.querySelectorAll('#aboutAll>details>summary')].map(s=>s.getBoundingClientRect().height)")
      check(len(hs)==4 and min(hs)>=44,tag+f'each fold-out heading is at least 44 px tall {hs}')
      h2=pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#aboutAll>summary h2')).fontSize)")
      h3=pg.evaluate("Math.max(...[...document.querySelectorAll('#aboutAll>details>summary h3')].map(h=>parseFloat(getComputedStyle(h).fontSize)))")
      check(h3<h2,tag+f'fold-out headings are smaller than About ({h3} < {h2})')
      check(pg.locator('main details.group>summary',has_text='Learn the Ideas').count()==0 and pg.locator('main details.group>summary',has_text='Credits').count()==0,tag+'Learn the Ideas and Credits are no longer sections of their own')
      ver=pg.evaluate("document.documentElement.outerHTML.match(/VERSION='([0-9.]+)'/)[1]")
      tv=pg.locator('#aboutAll>details:nth-of-type(3)>summary').inner_text()
      check(ver in tv,tag+f'This Version shows {ver}: {tv!r}')
      ph=pg.locator('#aboutAll>details:nth-of-type(2)').text_content()
      check('/web-mobile-apps/big/' in ph and 'Add to Home' in ph and 'Android' in ph and 'iPhone' in ph,tag+'On Your Phone gives the address and the steps for iPhone and Android')
      pg.click('#aboutAll>details:nth-of-type(3)>summary')
      pg.wait_for_timeout(200);pg.reload();pg.wait_for_timeout(400)
      check(pg.evaluate("document.getElementById('aboutAll').open&&document.querySelector('#aboutAll>details:nth-of-type(3)').open"),tag+'open folds are remembered after a reload')
      check(pg.evaluate("document.documentElement.scrollWidth")<=vw,tag+'no sideways scroll')
    ctx.close()
  ctx=b.new_context(viewport={'width':380,'height':844})
  ctx.add_init_script("try{if(!sessionStorage.getItem('s')){localStorage.setItem('big:folds',JSON.stringify({learn:true,about:true,credits:false,mosaic:false}));sessionStorage.setItem('s','1')}}catch(e){}")
  pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(u);pg.wait_for_timeout(400)
  st=pg.evaluate("[...document.querySelectorAll('#aboutAll>details')].map(d=>d.open)")
  check(st==[True,False,True,False] and not pg.evaluate("document.getElementById('aboutAll').open") and not pg.evaluate("document.querySelector('[data-fold=mosaic]').open"),f'review Y2: a 1.4.1 big:folds (learn, about open; credits, mosaic closed) still applies {st}')
  ctx.close()
  b.close()
check(not errs,f'no page errors {errs}')
print('FAILURES',len(fails));sys.exit(1 if fails else 0)
