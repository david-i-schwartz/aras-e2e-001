#!/usr/bin/env python3
"""BIG 1.4: Keep only a shape. Studs outside an oval or rectangle are left empty.

Run from the repository's top folder, after building the site:
    python3 tests/big_keep_shape.py .
It serves the built site locally and drives big/ in Chromium with Playwright.
It ends with "All checks passed." or exits 1. Python standard library plus Playwright only.
"""
import functools, http.server, json, os, socketserver, struct, sys, tempfile, threading, zlib
from playwright.sync_api import sync_playwright

SITE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
FAILS = []
def check(ok, what):
    print(('  ok   ' if ok else '  FAIL ') + what)
    if not ok: FAILS.append(what)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=SITE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}/'
URL = BASE + 'big/'

def png(w, h):
    """A wide gradient picture, so the square crop can move sideways."""
    rows = b''.join(b'\x00' + b''.join(bytes((x * 255 // (w - 1), y * 255 // (h - 1), 128)) for x in range(w)) for y in range(h))
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b'')

TMP = tempfile.mkdtemp(prefix='big-keep-')
PIC = os.path.join(TMP, 'wide.png')
with open(PIC, 'wb') as f: f.write(png(128, 64))

MEANCOL = "(() => { const W = +document.querySelector('#sizeInfo').innerText.match(/(\\d+) × \\d+ studs/)[1]; const k = [...document.querySelectorAll('#studs [data-i]:not(.peg)')].map(e => +e.dataset.i % W); return k.reduce((a, b) => a + b, 0) / k.length })()"
FILLED = "document.querySelectorAll('#studs [data-i]:not(.peg)').length"
TOTAL = "document.querySelectorAll('#studs [data-i]').length"
def open_big(br, w=1280, h=900, scheme='light', ctx=None, settings=None):
    ctx = ctx or br.new_context(viewport={'width': w, 'height': h}, color_scheme=scheme, accept_downloads=True)
    if settings is not None:
        ctx.add_init_script("try { if (!sessionStorage.getItem('seeded')) { localStorage.setItem('big:settings', %s); sessionStorage.setItem('seeded', '1') } } catch (e) {}" % json.dumps(json.dumps(settings)))
    pg = ctx.new_page(); errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(300)
    return ctx, pg, errs
def choose_picture(pg):
    pg.locator('input.fileIn').first.set_input_files(PIC)
    pg.wait_for_function("() => !document.getElementById('partsBox').hidden && document.querySelectorAll('#partsList tbody tr').length > 0", timeout=20000)
    pg.wait_for_timeout(300)
def keep_on(pg, on=True):
    pg.evaluate("() => { const d = document.getElementById('keepOn').closest('details'); if (d) d.open = true; }")
    if pg.is_checked('#keepOn') != on: pg.click('#keepOn')
    pg.wait_for_timeout(400)
def saved(pg): return pg.evaluate("() => JSON.parse(localStorage.getItem('big:settings') || '{}')")
def img(pg): return saved(pg).get('img', {})
def empty(pg, i): return pg.evaluate(f"() => document.querySelector('#studs [data-i=\"{i}\"]').classList.contains('peg')")
def wh(pg):
    import re
    m = re.search(r'(\d+) × (\d+) studs', pg.inner_text('#sizeInfo')); return int(m.group(1)), int(m.group(2))
def click_stud(pg, i):
    pg.locator(f'#studs [data-i="{i}"]').scroll_into_view_if_needed()
    b = pg.locator(f'#studs [data-i="{i}"]').bounding_box(); pg.mouse.click(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2); pg.wait_for_timeout(300)

with sync_playwright() as p:
    br = p.chromium.launch()

    print('== 1.4.1: painting studs outside the shape lowers the count; (off) is spaced from its heading')
    import re
    ctx, pg, errs = open_big(br)
    choose_picture(pg); keep_on(pg)
    def n_out(): return int(re.search(r'([\d,]+) studs? outside', pg.inner_text('#keepMsg')).group(1).replace(',', ''))
    W, H = wh(pg); mid = (H // 2) * W + W // 2
    before = n_out()
    pg.click('[data-k="tap"][data-v="edit"]'); pg.wait_for_timeout(200)
    pg.click('[data-k="ed.tool"][data-v="pick"]'); click_stud(pg, mid)
    for i in (0, 1, 2, 3): click_stud(pg, i)
    after = n_out()
    check(all(not empty(pg, i) for i in (0, 1, 2, 3)) and after == before - 4, f'painting 4 studs outside the shape lowers the count by 4 ({before} -> {after})')
    pg.click('#undo'); pg.wait_for_timeout(300)
    check(n_out() == before - 3, f'undoing one of them raises it by 1 ({n_out()})')
    gaps = pg.evaluate("""() => ['adjSum', 'cleanSum'].map(id => { const sp = document.getElementById(id), sm = sp.parentElement, r = document.createRange(); r.selectNodeContents(sm.firstChild); const t = r.getBoundingClientRect(); return Math.round(sp.getBoundingClientRect().left - t.right) })""")
    check(all(g >= 4 for g in gaps) and pg.inner_text('#adjSum') == '(off)', f'(off) sits at least 4 px after 4. Adjust Picture and 7. Clean Up ({gaps} px)')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()
    br.close()

print('\nAll checks passed.' if not FAILS else f'\n{len(FAILS)} checks failed.')
sys.exit(1 if FAILS else 0)
