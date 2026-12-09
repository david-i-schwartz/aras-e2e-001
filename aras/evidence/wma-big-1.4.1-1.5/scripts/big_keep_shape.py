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

    print('== settings from files and storage are tidied')
    for name, bad, want in (
        ('settings from 1.3.2, without the new fields', {'img': {'bg': True}}, (False, 'oval', None)),
        ('an unknown shape', {'img': {'keep': True, 'keepShape': 'star'}}, (True, 'oval', 'box')),
        ('a box that is not numbers', {'img': {'keep': False, 'keepBox': {'x': 'a', 'y': 0, 'w': 1, 'h': 1}}}, (False, 'oval', None)),
        ('keep that is not true or false', {'img': {'keep': 'yes'}}, (False, 'oval', None)),
    ):
        ctx, pg, errs = open_big(br, settings=bad); choose_picture(pg); I = img(pg)
        got = (I.get('keep'), I.get('keepShape'), 'box' if isinstance(I.get('keepBox'), dict) else I.get('keepBox'))
        check(got == want and pg.is_checked('#keepOn') == want[0], f'{name} opens as keep={want[0]}, {want[1]}: {got}')
        ctx.close()
    ctx, pg, errs = open_big(br, settings={'img': {'keep': True, 'keepBox': {'x': 2, 'y': -1, 'w': 5, 'h': 0.5}}}); choose_picture(pg)
    b = img(pg).get('keepBox') or {}
    check(b and b['x'] >= 0 and b['x'] + b['w'] <= 1 and b['y'] >= 0 and b['y'] + b['h'] <= 1, f'a box off the picture is pulled back onto it: {b}')
    ctx.close()

    print('== the oval empties the studs outside it, and only those')
    ctx, pg, errs = open_big(br)
    choose_picture(pg)
    check(pg.is_hidden('#keepRow'), 'the shape choices are hidden until Keep only a shape is ticked')
    full, total = pg.evaluate(FILLED), pg.evaluate(TOTAL); W, H = wh(pg)
    parts_full = pg.locator('#partsList tbody tr').count()
    keep_on(pg)
    check(pg.is_visible('#keepRow'), 'ticking it shows Oval, Rectangle and Centre the shape')
    oval = pg.evaluate(FILLED); msg = pg.inner_text('#keepMsg')
    check(0 < oval < full, f'the oval keeps {oval} of {full} studs')
    check(f'{full - oval} studs outside it are left empty' in msg, f'the message counts exactly the emptied studs ({full - oval}): {msg!r}')
    check(f'{oval} studs to fill' in pg.inner_text('#sizeInfo') or f'{oval:,} studs to fill' in pg.inner_text('#sizeInfo'), 'the size line counts only the kept studs')
    check(all(empty(pg, k) for k in (0, W - 1, (H - 1) * W, H * W - 1)), 'the four corner studs are empty')
    check(not empty(pg, (H // 2) * W + W // 2), 'the middle stud is kept')
    pg.click('[data-k="img.keepShape"][data-v="rect"]'); pg.wait_for_timeout(400)
    rect = pg.evaluate(FILLED)
    check(oval < rect < full, f'a rectangle the same size keeps more than the oval ({rect} > {oval}) and less than all ({full})')
    check(empty(pg, 0) and not empty(pg, (H // 2) * W + W // 2), 'the rectangle empties the corner and keeps the middle')
    keep_on(pg, False)
    check(pg.evaluate(FILLED) == full, 'unticking it brings every stud back')
    keep_on(pg, True); pg.click('[data-k="img.keepShape"][data-v="oval"]'); pg.wait_for_timeout(400)
    check(pg.evaluate(FILLED) == oval, 'ticking it again gives the same oval')

    print('== the shape stays on the picture when the crop moves; dragging moves the right thing')
    box0, crop0 = img(pg)['keepBox'], img(pg)['crop']
    cv = pg.locator('#cropCv'); cv.scroll_into_view_if_needed(); r = cv.bounding_box()
    def at(fx, fy): return r['x'] + fx * r['width'], r['y'] + fy * r['height']
    sx, sy = at(box0['x'] + box0['w'] / 2, box0['y'] + box0['h'] / 2)
    m0 = pg.evaluate(MEANCOL)
    pg.mouse.move(sx, sy); pg.mouse.down(); pg.mouse.move(sx + r['width'] * 0.1, sy, steps=5); pg.mouse.up(); pg.wait_for_timeout(400)
    box1, crop1 = img(pg)['keepBox'], img(pg)['crop']
    check(abs(box1['x'] - box0['x'] - 0.1) < 0.02 and crop1 == crop0, f'dragging inside the shape moves the shape ({box0["x"]:.3f} -> {box1["x"]:.3f}) and not the crop')
    m1 = pg.evaluate(MEANCOL)
    check(m1 > m0 + 1, f'moving the shape right moves the kept studs right (mean column {m0:.1f} -> {m1:.1f})')
    cx, cy = at(crop1['x'] + crop1['w'] * 0.04, crop1['y'] + crop1['h'] * 0.5)
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx + r['width'] * 0.15, cy, steps=5); pg.mouse.up(); pg.wait_for_timeout(400)
    box2, crop2 = img(pg)['keepBox'], img(pg)['crop']
    check(crop2['x'] > crop1['x'] + 0.1 and box2 == box1, f'dragging the crop outside the shape moves the crop ({crop1["x"]:.3f} -> {crop2["x"]:.3f}) and leaves the shape where it was')
    m2 = pg.evaluate(MEANCOL)
    check(m2 < m1 - 1, f'moving the crop right leaves the shape on the picture, so the kept studs move left on the board (mean column {m1:.1f} -> {m2:.1f})')
    hx, hy = at(box2['x'] + box2['w'], box2['y'] + box2['h'])
    pg.mouse.move(hx, hy); pg.mouse.down(); pg.mouse.move(hx - r['width'] * 0.05, hy - r['height'] * 0.1, steps=5); pg.mouse.up(); pg.wait_for_timeout(400)
    box3 = img(pg)['keepBox']
    check(box3['w'] < box2['w'] - 0.03 and box3['h'] < box2['h'] - 0.05 and abs(box3['x'] - box2['x']) < 1e-9, 'dragging the bottom-right handle makes the shape smaller and keeps its top-left corner')
    pg.click('#keepReset'); pg.wait_for_timeout(400)
    box4, crop4 = img(pg)['keepBox'], img(pg)['crop']
    check(abs(box4['x'] + box4['w'] / 2 - (crop4['x'] + crop4['w'] / 2)) < 1e-6 and abs(box4['y'] + box4['h'] / 2 - (crop4['y'] + crop4['h'] / 2)) < 1e-6, 'Centre the shape puts it back in the middle of the crop')

    print('== your own edits still count')
    W, H = wh(pg); mid = (H // 2) * W + W // 2
    pg.click('[data-k="tap"][data-v="edit"]'); pg.wait_for_timeout(200)
    pg.click('[data-k="ed.tool"][data-v="pick"]'); click_stud(pg, mid)
    click_stud(pg, 0)
    check(not empty(pg, 0), 'painting a stud outside the shape fills it')
    pg.click('[data-k="ed.tool"][data-v="erase"]'); click_stud(pg, mid)
    check(empty(pg, mid), 'erasing a stud inside the shape empties it')
    pg.click('#undo'); pg.wait_for_timeout(300); pg.click('#undo'); pg.wait_for_timeout(300)
    check(not empty(pg, mid) and empty(pg, 0), 'undo takes both edits back, and the shape still empties the corner')

    print('== it is saved, and counts as work before opening a project')
    I = img(pg)
    check(I.get('keep') is True and I.get('keepShape') == 'oval' and I.get('keepBox') == box4, 'the shape is saved with the settings')
    with pg.expect_download() as d: pg.click('#projSave')
    proj = json.load(open(d.value.path()))
    check(proj['settings']['img'].get('keep') is True and proj['settings']['img'].get('keepBox') == box4, 'a project file carries the shape and its box')
    pg.reload(); pg.wait_for_timeout(500)
    check(img(pg).get('keep') is True and img(pg).get('keepBox') == box4 and pg.is_checked('#keepOn'), 'after a reload the shape is still on, in the same place')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()
    ctx, pg, errs = open_big(br)
    pg.evaluate("() => { const d = document.getElementById('keepOn').closest('details'); if (d) d.open = true; }")
    path = os.path.join(TMP, 'kept.big.json'); json.dump(proj, open(path, 'w'))
    choose_picture(pg); keep_on(pg)
    pg.set_input_files('#projIn', path); pg.wait_for_timeout(500)
    check(not pg.is_hidden('#projAsk'), 'with only the shape changed from a fresh start plus a picture, opening a project asks first')
    ctx.close()

    print('== phones')
    for w, scheme in ((380, 'light'), (320, 'dark')):
        ctx, pg, errs = open_big(br, w, 844, scheme)
        choose_picture(pg); keep_on(pg)
        sw = pg.evaluate("document.documentElement.scrollWidth")
        small = pg.evaluate("() => [...document.querySelectorAll('#keepRow button')].map(b => { const r = b.getBoundingClientRect(); return Math.min(r.width, r.height) }).filter(v => v < 44).length")
        tick = pg.evaluate("() => ['keepOn', 'bgOn'].map(id => Math.round(document.getElementById(id).closest('label').getBoundingClientRect().height))")
        check(sw <= w, f'{w} px {scheme}: no sideways scrolling ({sw})')
        check(small == 0, f'{w} px {scheme}: the shape buttons are at least 44 px')
        check(min(tick) >= 44, f'{w} px {scheme}: the tick boxes Keep only a shape and Leave background empty are at least 44 px tall ({tick[0]} and {tick[1]} px)')
        check(not errs, f'{w} px {scheme}: no console errors: ' + '; '.join(errs[:3]))
        ctx.close()

    print('== a small crop on a phone: the crop corner still resizes the crop')
    STRIP = os.path.join(TMP, 'strip.png')
    with open(STRIP, 'wb') as f: f.write(png(400, 100))
    ctx, pg, errs = open_big(br, 380, 800)
    pg.locator('input.fileIn').first.set_input_files(STRIP); pg.wait_for_timeout(800)
    keep_on(pg)
    cv = pg.locator('#cropCv'); cv.scroll_into_view_if_needed(); pg.wait_for_timeout(200); r = cv.bounding_box()
    I0 = img(pg); c0, b0 = I0['crop'], I0['keepBox']
    x0, y0 = r['x'] + r['width'] * c0['x'], r['y'] + r['height'] * c0['y']
    pg.mouse.move(x0, y0); pg.mouse.down(); pg.mouse.move(x0 + 20, y0 + 20, steps=6); pg.mouse.up(); pg.wait_for_timeout(400)
    I1 = img(pg)
    check(I1['crop'] != c0 and I1['keepBox'] == b0, f'pressing the crop corner resizes the crop, not the shape (crop w {c0["w"]:.3f} -> {I1["crop"]["w"]:.3f})')
    b1 = I1['keepBox']; hx, hy = r['x'] + r['width'] * (b1['x'] + b1['w']), r['y'] + r['height'] * (b1['y'] + b1['h'])
    pg.mouse.move(hx, hy); pg.mouse.down(); pg.mouse.move(hx - 8, hy - 8, steps=6); pg.mouse.up(); pg.wait_for_timeout(400)
    I2 = img(pg)
    check(I2['keepBox'] != b1 and I2['crop'] == I1['crop'], 'pressing the shape handle itself still resizes the shape')

    print('== choosing another picture starts the shape again in the middle of the crop')
    pg.locator('input.fileIn').first.set_input_files(PIC); pg.wait_for_timeout(800)
    I3 = img(pg); c3, b3 = I3['crop'], I3['keepBox']
    want = {'x': c3['x'] + c3['w'] * 0.15, 'y': c3['y'] + c3['h'] * 0.08, 'w': c3['w'] * 0.7, 'h': c3['h'] * 0.84}
    check(I3.get('keep') is True and all(abs(b3[k] - want[k]) < 1e-6 for k in want), f'the shape is the default oval for the new crop ({b3} vs {want})')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()

    print('== Drag moves: Crop or Shape, for a crop that lies inside the shape')
    ctx, pg, errs = open_big(br)
    choose_picture(pg); keep_on(pg)
    has_kd = pg.locator('[data-kd="shape"]').count() == 1 and pg.locator('[data-kd="crop"]').count() == 1
    check(has_kd, 'there are Drag moves buttons Crop and Shape')
    if has_kd:
        check(pg.get_attribute('[data-kd="shape"]', 'aria-pressed') == 'true' and pg.get_attribute('[data-kd="crop"]', 'aria-pressed') == 'false', 'Drag moves starts on Shape')
        cv = pg.locator('#cropCv'); cv.scroll_into_view_if_needed(); pg.wait_for_timeout(200); r = cv.bounding_box()
        def box(): cv.scroll_into_view_if_needed(); pg.wait_for_timeout(150); return cv.bounding_box()
        def mid(q): r = box(); return r['x'] + r['width'] * (q['x'] + q['w'] / 2), r['y'] + r['height'] * (q['y'] + q['h'] / 2)
        I1 = img(pg); c1, b1 = I1['crop'], I1['keepBox']
        u, v = (c1['x'] + c1['w'] / 2 - b1['x'] - b1['w'] / 2) / (b1['w'] / 2), (c1['y'] + c1['h'] / 2 - b1['y'] - b1['h'] / 2) / (b1['h'] / 2)
        check(u * u + v * v < 1, 'the middle of the crop is inside the shape')
        pg.click('[data-kd="crop"]'); pg.wait_for_timeout(200)
        check(pg.get_attribute('[data-kd="crop"]', 'aria-pressed') == 'true' and pg.get_attribute('[data-kd="shape"]', 'aria-pressed') == 'false', 'pressing Crop selects it')
        sx, sy = mid(c1); r = box(); pg.mouse.move(sx, sy); pg.mouse.down(); pg.mouse.move(sx + r['width'] * 0.15, sy, steps=6); pg.mouse.up(); pg.wait_for_timeout(400)
        I2 = img(pg)
        check(I2['crop']['x'] > c1['x'] + 0.1 and I2['keepBox'] == b1, f'with Crop chosen, dragging inside the shape moves the crop ({c1["x"]:.3f} -> {I2["crop"]["x"]:.3f}) and not the shape')
        pg.click('[data-kd="shape"]'); pg.wait_for_timeout(200)
        sx, sy = mid(I2['keepBox']); r = box(); pg.mouse.move(sx, sy); pg.mouse.down(); pg.mouse.move(sx - r['width'] * 0.05, sy, steps=6); pg.mouse.up(); pg.wait_for_timeout(400)
        I3 = img(pg)
        check(I3['crop'] == I2['crop'] and I3['keepBox']['x'] < b1['x'] - 0.03, 'with Shape chosen, dragging inside the shape moves the shape and not the crop')
        check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()

    print('== the count of emptied studs stays right with Leave background empty')
    def spot(w, h):
        px = lambda x, y: (200, 30, 30) if w * 0.35 < x < w * 0.65 and h * 0.35 < y < h * 0.65 else (255, 255, 255)
        rows = b''.join(b'\x00' + b''.join(bytes(px(x, y)) for x in range(w)) for y in range(h))
        ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
        return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(rows)) + ch(b'IEND', b'')
    SPOT = os.path.join(TMP, 'spot.png')
    with open(SPOT, 'wb') as f: f.write(spot(64, 64))
    ctx, pg, errs = open_big(br)
    pg.locator('input.fileIn').first.set_input_files(SPOT); pg.wait_for_timeout(800)
    keep_on(pg)
    import re
    n1 = int(re.search(r'(\d+) studs? outside', pg.inner_text('#keepMsg')).group(1))
    pg.evaluate("() => { let e = document.getElementById('bgOn'); while (e) { if (e.tagName === 'DETAILS') e.open = true; e = e.parentElement } }")
    pg.click('#bgOn'); pg.wait_for_timeout(400)
    n2 = int(re.search(r'(\d+) studs? outside', pg.inner_text('#keepMsg')).group(1))
    check(n1 > 0 and n2 == n1, f'the message gives the same number with Leave background empty on ({n1} then {n2})')
    ctx.close()

    print('== changing the shape while the open-project question shows makes it ask again')
    ctx, pg, errs = open_big(br)
    choose_picture(pg)
    pg.evaluate("() => { let e = document.getElementById('keepOn'); while (e) { if (e.tagName === 'DETAILS') e.open = true; e = e.parentElement } }")
    PJ = os.path.join(TMP, 'plain.big.json'); json.dump({'app': 'BIG', 'version': '1.3.2', 'name': 'x', 'settings': {}, 'edits': {}}, open(PJ, 'w'))
    pg.set_input_files('#projIn', PJ); pg.wait_for_timeout(400)
    asked = pg.is_visible('#projAsk')
    pg.click('#keepOn'); pg.wait_for_timeout(300)
    pg.click('#projGo'); pg.wait_for_timeout(500)
    check(asked and pg.is_visible('#projAsk') and pg.is_checked('#keepOn'), 'ticking Keep only a shape while the question shows makes Open it ask again, and the shape stays on')
    ctx.close()

    print('== a small shape still moves when dragged from its middle')
    for w in (1280, 380):
        ctx, pg, errs = open_big(br, w, 900 if w > 400 else 844)
        choose_picture(pg); keep_on(pg)
        cv = pg.locator('#cropCv'); cv.scroll_into_view_if_needed(); pg.wait_for_timeout(200); r = cv.bounding_box()
        b = img(pg)['keepBox']
        hx, hy = r['x'] + r['width'] * (b['x'] + b['w']), r['y'] + r['height'] * (b['y'] + b['h'])
        tx, ty = r['x'] + r['width'] * b['x'] + 30, r['y'] + r['height'] * b['y'] + 30
        pg.mouse.move(hx, hy); pg.mouse.down(); pg.mouse.move(tx, ty, steps=8); pg.mouse.up(); pg.wait_for_timeout(400)
        b1 = img(pg)['keepBox']; pw, ph = b1['w'] * r['width'], b1['h'] * r['height']
        cv.scroll_into_view_if_needed(); pg.wait_for_timeout(150); r = cv.bounding_box()
        cx, cy = r['x'] + r['width'] * (b1['x'] + b1['w'] / 2), r['y'] + r['height'] * (b1['y'] + b1['h'] / 2)
        pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx + 40, cy + 20, steps=8); pg.mouse.up(); pg.wait_for_timeout(400)
        b2 = img(pg)['keepBox']
        same = abs(b2['w'] - b1['w']) < 1e-9 and abs(b2['h'] - b1['h']) < 1e-9
        check(same and b2['x'] > b1['x'] + 0.05, f'{w} px: a {pw:.0f} x {ph:.0f} px shape dragged from its middle moves and keeps its size ({b1["w"]:.3f} x {b1["h"]:.3f} -> {b2["w"]:.3f} x {b2["h"]:.3f}, x {b1["x"]:.3f} -> {b2["x"]:.3f})')
        cv.scroll_into_view_if_needed(); pg.wait_for_timeout(150); r = cv.bounding_box()
        hx, hy = r['x'] + r['width'] * (b2['x'] + b2['w']), r['y'] + r['height'] * (b2['y'] + b2['h'])
        pg.mouse.move(hx, hy); pg.mouse.down(); pg.mouse.move(hx + 20, hy + 20, steps=6); pg.mouse.up(); pg.wait_for_timeout(400)
        b3 = img(pg)['keepBox']
        check(b3['w'] > b2['w'] + 0.02 and abs(b3['x'] - b2['x']) < 1e-9, f'{w} px: its corner handle still resizes it ({b2["w"]:.3f} -> {b3["w"]:.3f})')
        ctx.close()

    print('== a saved shape is tidied when BIG reopens with its picture, and the oval curve counts')
    ctx, pg, errs = open_big(br)
    choose_picture(pg); keep_on(pg)
    def reseed(box):
        pg.evaluate("b => { const s = JSON.parse(localStorage.getItem('big:settings')); s.img.keep = true; s.img.keepShape = 'oval'; s.img.keepBox = b; localStorage.setItem('big:settings', JSON.stringify(s)) }", box)
        pg.reload(); pg.wait_for_timeout(800)
    reseed({'x': 2, 'y': -1, 'w': 5, 'h': 0.5})
    k = img(pg)['keepBox']
    check(k is not None and k['x'] >= 0 and k['y'] >= 0 and k['x'] + k['w'] <= 1 + 1e-9 and k['y'] + k['h'] <= 1 + 1e-9, f'a saved box off the picture is pulled back onto it on reopening ({k})')
    big = {'x': 0.05, 'y': 0, 'w': 0.9, 'h': 1}
    reseed(big)
    k0, c0 = img(pg)['keepBox'], img(pg)['crop']
    check(k0 == big and pg.is_checked('#keepOn'), 'a sensible saved box opens unchanged')
    cv = pg.locator('#cropCv'); cv.scroll_into_view_if_needed(); pg.wait_for_timeout(200); r = cv.bounding_box()
    u = v = -0.8   # inside the oval's box but outside the oval, outside the crop and away from every handle
    px, py = big['x'] + big['w'] / 2 * (1 + u), big['y'] + big['h'] / 2 * (1 + v)
    check(not (c0['x'] <= px <= c0['x'] + c0['w']), 'the test point is outside the crop')
    sx, sy = r['x'] + r['width'] * px, r['y'] + r['height'] * py
    pg.mouse.move(sx, sy); pg.mouse.down(); pg.mouse.move(sx + 30, sy + 10, steps=6); pg.mouse.up(); pg.wait_for_timeout(400)
    check(img(pg)['keepBox'] == k0 and img(pg)['crop'] == c0, 'a press inside the oval\'s box but outside the oval does not move the shape')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()

    print('== 1.4.1: painting studs outside the shape lowers the count; (off) is spaced from its heading')
    import re
    ctx, pg, errs = open_big(br)
    choose_picture(pg); keep_on(pg)
    def n_out(): return int(re.search(r'([\d,]+) studs? outside', pg.inner_text('#keepMsg')).group(1).replace(',', ''))
    W, H = wh(pg); mid = (H // 2) * W + W // 2
    before = n_out()
    pg.click('[data-k="tap"][data-v="edit"]'); pg.wait_for_timeout(200)
    pg.click('[data-k="ed.tool"][data-v="pick"]'); click_stud(pg, mid)
    # review X1 (1.4.1): painting inside the shape must not change the count, so a count that subtracts every edit fails
    pg.evaluate("() => { const b = [...document.querySelectorAll('#paintSw [data-pc]')].find(b => /Black/.test(b.getAttribute('aria-label') || b.title || b.textContent)) || document.querySelector('#paintSw [data-pc]'); b.click() }"); pg.wait_for_timeout(200)
    pg.click('[data-k="ed.tool"][data-v="paint"]')
    for i in (mid + 1, mid + 2): click_stud(pg, i)
    check(n_out() == before, f'painting 2 studs inside the shape leaves the count alone ({before} -> {n_out()})')
    for i in (0, 1, 2, 3): click_stud(pg, i)
    after = n_out()
    check(all(not empty(pg, i) for i in (0, 1, 2, 3)) and after == before - 4, f'painting 4 studs outside the shape lowers the count by 4 ({before} -> {after})')
    pg.click('#undo'); pg.wait_for_timeout(300)
    check(n_out() == before - 3, f'undoing one of them raises it by 1 ({n_out()})')
    pg.click('#redo'); pg.wait_for_timeout(300)
    pg.click('[data-k="ed.tool"][data-v="erase"]'); click_stud(pg, 3)
    check(n_out() == before - 3, f'erasing a painted stud outside the shape raises it by 1 ({n_out()})')
    click_stud(pg, mid + 1)
    check(n_out() == before - 3, f'erasing a stud inside the shape leaves it alone ({n_out()})')
    pg.evaluate("() => { let e = document.getElementById('bgOn'); while (e) { if (e.tagName === 'DETAILS') e.open = true; e = e.parentElement } }")
    pg.click('#bgOn'); pg.wait_for_timeout(400)
    check(n_out() == before - 3, f'turning on Leave background empty keeps the painted studs out of the count ({n_out()})')
    pg.click('#bgOn'); pg.wait_for_timeout(400)
    gaps = pg.evaluate("""() => ['adjSum', 'cleanSum'].map(id => { const sp = document.getElementById(id), sm = sp.parentElement, r = document.createRange(); r.selectNodeContents(sm.firstChild); const t = r.getBoundingClientRect(); return Math.round(sp.getBoundingClientRect().left - t.right) })""")
    check(all(g >= 4 for g in gaps) and pg.inner_text('#adjSum') == '(off)', f'(off) sits at least 4 px after 4. Adjust Picture and 7. Clean Up ({gaps} px)')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()
    br.close()

print('\nAll checks passed.' if not FAILS else f'\n{len(FAILS)} checks failed.')
sys.exit(1 if FAILS else 0)
