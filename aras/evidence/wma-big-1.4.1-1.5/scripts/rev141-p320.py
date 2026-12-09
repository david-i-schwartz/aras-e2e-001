import sys,os
exec(open('probe.py').read().split("with sync_playwright() as p:")[0])
with sync_playwright() as p:
    br=p.chromium.launch()
    for scheme in ('light','dark'):
        ctx,pg,errs=open_big(br,w=320,h=700,scheme=scheme)
        choose_picture(pg)
        pg.evaluate("""() => { document.querySelectorAll('details').forEach(d=>d.open=true);
          document.querySelectorAll('#adjBox input[type=range]').forEach(r=>{r.value=r.max;r.dispatchEvent(new Event('input'));r.dispatchEvent(new Event('change'))});
          document.querySelectorAll('#cleanBox input[type=range]').forEach(r=>{r.value=r.max;r.dispatchEvent(new Event('input'));r.dispatchEvent(new Event('change'))}); }""")
        pg.wait_for_timeout(1500)
        r=pg.evaluate("""() => ({sw:document.documentElement.scrollWidth, adj:document.getElementById('adjSum').textContent, clean:document.getElementById('cleanSum').textContent,
          sums:[...document.querySelectorAll('details.mini>summary')].map(s=>{const b=s.getBoundingClientRect();return [s.textContent.trim().slice(0,40), Math.round(b.right), Math.round(b.height), s.scrollWidth>s.clientWidth+1]})})""")
        print(scheme, r, errs[:2])
        pg.locator('#adjBox').screenshot(path=f'adj320{scheme}.png')
        ctx.close()
    br.close()
