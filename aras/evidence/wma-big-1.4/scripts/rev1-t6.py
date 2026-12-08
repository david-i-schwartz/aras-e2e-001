import sys
from playwright.sync_api import sync_playwright
S=sys.argv[1]; URL='http://127.0.0.1:8765/big/'
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w in [320,380]:
      for scheme in ['light','dark']:
        p=b.new_context(viewport={'width':w,'height':800},color_scheme=scheme).new_page();p.goto(URL)
        p.locator('.fileIn').first.set_input_files(S+'/sq.png');p.wait_for_timeout(800);p.check('#keepOn');p.wait_for_timeout(300)
        r=p.evaluate("""()=>{const out=[];for(const id of ['keepOn','keepReset']){const e=document.getElementById(id);const t=id==='keepOn'?e.closest('label'):e;const r=t.getBoundingClientRect();out.push([id,Math.round(r.width),Math.round(r.height)])}
          document.querySelectorAll('#keepRow .seg button').forEach(b=>{const r=b.getBoundingClientRect();out.push([b.textContent,Math.round(r.width),Math.round(r.height)])});
          return {sizes:out,scrollW:document.documentElement.scrollWidth}}""")
        print(w,scheme,r)
        p.close()
    b.close()
