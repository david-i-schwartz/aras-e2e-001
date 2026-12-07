"""Local check of BIG 1.3's ask-before-open. Usage: python confirm_check.py SITE_DIR"""
import sys, os, json, threading, functools, http.server, tempfile, importlib.util
from playwright.sync_api import sync_playwright
site = os.path.abspath(sys.argv[1])
spec = importlib.util.spec_from_file_location('smoke', os.path.join(site, 'tests', 'big_smoke.py'))
fails = []
def check(ok, what):
    print(('  ok   ' if ok else '  FAIL ') + what)
    if not ok: fails.append(what)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=site)
H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_port}/big/'
# a tiny PNG made with the smoke test's own helper would need importing it; make one here
import zlib, struct
def png(w=64, h=48):
    raw = b''.join(b'\0' + bytes(v for x in range(w) for v in ((x*4) % 256, (y*5) % 256, 128)) for y in range(h))
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b'')
tmp = tempfile.mkdtemp(); pic = os.path.join(tmp, 'p.png'); open(pic, 'wb').write(png())
proj = os.path.join(tmp, 'other.big.json')
json.dump({'app': 'BIG', 'name': 'Other One', 'settings': {}, 'edits': {}, 'image': None}, open(proj, 'w'))
def parts(pg): return pg.eval_on_selector_all('#partsList tbody tr', 'r=>r.map(x=>x.innerText).join("\\n")')
with sync_playwright() as p:
    br = p.chromium.launch()
    for w, h, scheme in ((390, 844, 'light'), (1280, 900, 'dark')):
        print(f'== {w}x{h} {scheme}')
        ctx = br.new_context(viewport={'width': w, 'height': h}, color_scheme=scheme); pg = ctx.new_page()
        errs = []; pg.on('console', lambda m: m.type == 'error' and errs.append(m.text)); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.set_input_files('input.fileIn', pic)
        pg.wait_for_function("() => document.querySelectorAll('#partsList tbody tr').length > 0", timeout=20000)
        before = parts(pg)
        pg.set_input_files('#projIn', proj); pg.wait_for_timeout(300)
        check(pg.is_visible('#projAsk'), 'with a picture on screen, it asks before opening')
        q = pg.inner_text('#projAskQ')
        check('Other One' in q and 'the picture' in q, f'the question names the file and what is lost: {q!r}')
        check(pg.evaluate("document.activeElement.id") == 'projKeep', 'focus moves to Keep what I have')
        check(parts(pg) == before, 'nothing changes while it asks')
        box = pg.locator('#projAsk').bounding_box(); check(box['x'] >= 0 and box['x'] + box['width'] <= w, 'the question fits the screen width')
        for b in ('#projKeep', '#projGo'):
            bb = pg.locator(b).bounding_box(); check(bb['height'] >= 44 and bb['width'] >= 44, f'{b} is at least 44 x 44 ({bb["width"]:.0f} x {bb["height"]:.0f})')
        check(pg.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'no sideways scrolling')
        pg.click('#projKeep')
        check(not pg.is_visible('#projAsk') and parts(pg) == before and 'Nothing was opened' in pg.inner_text('#projMsg'), 'Keep what I have leaves the mosaic alone and says so')
        pg.set_input_files('#projIn', proj); pg.wait_for_timeout(300)
        pg.keyboard.press('Escape')
        check(not pg.is_visible('#projAsk') and parts(pg) == before, 'Escape is the same as Keep what I have')
        pg.set_input_files('#projIn', proj); pg.wait_for_timeout(300)
        pg.click('#projGo'); pg.wait_for_timeout(500)
        check(not pg.is_visible('#projAsk') and 'Opened' in pg.inner_text('#projMsg') and pg.input_value('#projName') == 'Other One', 'Open it opens the project')
        check(pg.evaluate("!document.querySelector('#vp') || true") and pg.locator('#empty').is_visible(), 'the picture-less project replaced the picture (empty screen shows)')
        check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
        ctx.close()
    br.close()
print('\nAll checks passed.' if not fails else f'\n{len(fails)} failed'); sys.exit(1 if fails else 0)
