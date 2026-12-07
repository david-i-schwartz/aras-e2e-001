import sys, os, json, importlib.util
sys.argv = [sys.argv[0], sys.argv[1]]
# reuse the regression test's helpers by exec'ing its top half
src = open('/home/user/aras-e2e-001/tests/big_confirm_open.py').read().split('with sync_playwright() as p:')[0]
g = {'__name__': 'x'}; exec(src, g)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br = p.chromium.launch(); ctx, pg, errs = g['new_page'](br, 1280, 900, 'light')
    g['choose_picture'](pg, g['PIC_A']); g['open_project'](pg)
    print('question:', pg.inner_text('#projAskQ'))
    sset = lambda: json.loads(pg.evaluate("localStorage.getItem('big:settings')") or '{}').get('img', {}).get('dither')
    print('dither before:', sset())
    pg.evaluate("document.querySelector('[data-k=\"img.dither\"][data-v=\"atk\"]').click()"); pg.wait_for_timeout(400)
    print('dither after change while asking:', sset(), '| question visible:', pg.is_visible('#projAsk'))
    pg.click('#projGo'); pg.wait_for_timeout(500)
    print('after one Open it: dither =', sset(), '| question visible:', pg.is_visible('#projAsk'), '| msg:', pg.inner_text('#projMsg'))
    br.close()
