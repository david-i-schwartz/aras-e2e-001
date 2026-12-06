#!/usr/bin/env python3
"""Smoke tests for BIG: what a person does in a first session, at phone and computer sizes.

Run from the repository's top folder, after building the site:
    python3 tests/big_smoke.py .

It serves the built site locally and drives big/ in Chromium with Playwright:
load, choose a picture, see a parts list, read the exported lists, save a project,
reload, open the saved project in a fresh browser, and reject a file that isn't a project.
It ends with "All checks passed." or exits 1. Python standard library plus Playwright only.
"""
import functools, http.server, json, os, socketserver, struct, sys, tempfile, threading, zlib
from playwright.sync_api import sync_playwright

SITE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
FAILS = []


def check(ok, what):
    print(('  ok   ' if ok else '  FAIL ') + what)
    if not ok:
        FAILS.append(what)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=SITE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}/'
URL = BASE + 'big/'


def png(w, h):
    """A small gradient picture, made here so the test needs no image files."""
    rows = b''.join(b'\x00' + b''.join(bytes((x * 255 // (w - 1), y * 255 // (h - 1), 128)) for x in range(w)) for y in range(h))
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b'')


TMP = tempfile.mkdtemp(prefix='big-smoke-')
PIC = os.path.join(TMP, 'gradient.png')
with open(PIC, 'wb') as f:
    f.write(png(64, 48))
JUNK = os.path.join(TMP, 'not-a-project.json')
with open(JUNK, 'w') as f:
    f.write('{"app":"something else"}')


def open_big(br, w, h, scheme='light'):
    ctx = br.new_context(viewport={'width': w, 'height': h}, color_scheme=scheme, accept_downloads=True)
    pg = ctx.new_page()
    errs, outside = [], []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('request', lambda r: outside.append(r.url) if not (r.url.startswith(BASE) or r.url.startswith(('data:', 'blob:'))) else None)
    pg.goto(URL)
    pg.wait_for_timeout(300)
    return ctx, pg, errs, outside


def rows(pg):
    return pg.locator('#partsList tbody tr').count()


def choose_picture(pg):
    pg.locator('input.fileIn').first.set_input_files(PIC)
    pg.wait_for_function("() => !document.getElementById('partsBox').hidden && document.querySelectorAll('#partsList tbody tr').length > 0", timeout=20000)


def list_text(pg, kind):
    pg.evaluate("() => { const d = document.getElementById('expText').closest('details'); if (d) d.open = true; }")
    pg.select_option('#expKind', kind)
    pg.wait_for_timeout(200)
    return pg.input_value('#expText')


with sync_playwright() as p:
    br = p.chromium.launch()

    print('== first visit, phone and computer, light and dark')
    for (w, h, size) in [(390, 844, 'phone'), (1280, 900, 'computer')]:
        for scheme in ['light', 'dark']:
            ctx, pg, errs, outside = open_big(br, w, h, scheme)
            check(pg.is_visible('#empty'), f'{size}, {scheme}: the empty screen offers Choose image')
            check(pg.evaluate('document.documentElement.scrollWidth') <= w, f'{size}, {scheme}: nothing runs past the screen edge')
            check(not errs, f'{size}, {scheme}: no console errors: ' + '; '.join(errs[:3]))
            check(not outside, f'{size}, {scheme}: no requests to other sites: ' + '; '.join(outside[:3]))
            ctx.close()

    print('== a picture becomes a mosaic (phone)')
    ctx, pg, errs, outside = open_big(br, 390, 844)
    choose_picture(pg)
    n = rows(pg)
    check(not pg.is_visible('#empty'), 'the empty screen goes away')
    check(n > 0, f'the parts list has rows ({n})')
    check(pg.evaluate('document.documentElement.scrollWidth') <= 390, 'nothing runs past a 390 px screen')

    print('== the exported lists')
    parts = list_text(pg, 'parts')
    check(len(parts.strip().splitlines()) >= 2 and ',' in parts.splitlines()[0], 'Parts list (CSV) has a header and rows')
    studs = list_text(pg, 'studs')
    check(len(studs.strip().splitlines()) >= 2, 'Stud list (CSV) has a header and rows')
    xml = list_text(pg, 'bricklink')
    check(xml.startswith('<INVENTORY>') and '<ITEM>' in xml and xml.rstrip().endswith('</INVENTORY>'), 'BrickLink wanted list is an INVENTORY with items')

    print('== save a project file')
    pg.fill('#projName', 'Smoke Test')
    pg.dispatch_event('#projName', 'change')
    with pg.expect_download() as d:
        pg.click('#projSave')
    dl = d.value
    check(dl.suggested_filename == 'smoke-test.big.json', 'the file is named after the project: ' + dl.suggested_filename)
    saved = os.path.join(TMP, 'saved.big.json')
    dl.save_as(saved)
    with open(saved, encoding='utf-8') as f:
        proj = json.load(f)
    check(proj.get('app') == 'BIG' and proj.get('name') == 'Smoke Test' and isinstance(proj.get('settings'), dict), 'it is a BIG project with its name and settings')
    check(str(proj.get('image', '')).startswith('data:image/png;base64,'), 'it carries the picture')
    check('Downloaded smoke-test.big.json' in pg.inner_text('#projMsg'), 'the page says it was downloaded')

    print('== reload keeps the work')
    pg.reload()
    pg.wait_for_function("() => document.querySelectorAll('#partsList tbody tr').length > 0", timeout=20000)
    check(list_text(pg, 'parts') == parts, f'the same parts list after a reload, every quantity included ({rows(pg)} rows)')
    check(pg.input_value('#projName') == 'Smoke Test', 'the project name is kept')
    check(not pg.is_visible('#saveMsg'), 'no "not kept" warning while the browser keeps work')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    check(not outside, 'no requests to other sites: ' + '; '.join(outside[:3]))
    ctx.close()

    print('== open the saved project in a fresh browser (computer)')
    ctx, pg, errs, outside = open_big(br, 1280, 900)
    pg.set_input_files('#projIn', saved)
    pg.wait_for_function("() => document.querySelectorAll('#partsList tbody tr').length > 0", timeout=20000)
    check('Opened' in pg.inner_text('#projMsg') and 'Smoke Test' in pg.inner_text('#projMsg'), 'it says it opened the project')
    check(list_text(pg, 'parts') == parts, f'the same parts list as when it was saved, every quantity included ({rows(pg)} rows)')
    check(pg.input_value('#projName') == 'Smoke Test', 'the project name comes back')

    print('== a file that is not a project')
    pg.set_input_files('#projIn', JUNK)
    pg.wait_for_timeout(300)
    check('isn’t a BIG project' in pg.inner_text('#projMsg'), 'it says the file is not a BIG project')
    check(list_text(pg, 'parts') == parts, 'and the open mosaic is left alone, every quantity included')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    check(not outside, 'no requests to other sites: ' + '; '.join(outside[:3]))
    ctx.close()
    br.close()

srv.shutdown()
print()
if FAILS:
    print(f'{len(FAILS)} check{"s" if len(FAILS) != 1 else ""} failed.')
    sys.exit(1)
print('All checks passed.')
