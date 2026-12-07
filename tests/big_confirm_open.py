"""BIG 1.3: ask before an opened project replaces the work on screen.

Usage: python3 tests/big_confirm_open.py SITE_DIR   (SITE_DIR holds the built big/ folder)
Needs Python 3 and Playwright with Chromium. No network: the site is served on 127.0.0.1.
Regression tests from PR #4:
- C1 (independent Claude review of ef05283): work done while the question showed was replaced by Open it unasked.
- Codex P1 / N1 (0a9f18c): settings changed while the question showed were replaced unasked.
- N2 (0a9f18c): edits that Redo could bring back were wiped without being named.
- N3 (0a9f18c): the C1 case also changed the picture, so edits-only staleness went untested.
- N5 (0a9f18c): a changed question was not announced; #projMsg (a live region) now says so.
- D1 (c1c7e14): a picture chosen while asking, still loading at Open it, landed on the opened project.
- D2 (c1c7e14): opening a fold, changing the view or tapping a legend colour made it ask again.
- D3 (c1c7e14): settings with no picture, and a name typed while asking, were replaced unasked.
- D4 (c1c7e14): weaker code passed (picture-only work, no focus move, no group label, 390 px only).
- E1 (adf9cca): a typed name alone was replaced without asking.
- E2, E3, E5 (adf9cca): part outlines made it ask again; paper size, which changes the build sheets, did not;
  the look-around test covered only 3 of the left-out settings.
- E4 (adf9cca): a picture chosen just before the question, still loading at Open it, was not covered."""
import base64, functools, http.server, json, os, re, struct, sys, tempfile, threading, zlib
from playwright.sync_api import sync_playwright

SITE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
fails = []
def check(ok, what):
    print(('  ok   ' if ok else '  FAIL ') + what)
    if not ok: fails.append(what)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=SITE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/big/'

def png(w, h, b):
    raw = b''.join(b'\0' + bytes(v for x in range(w) for v in (x * 255 // (w - 1), y * 255 // (h - 1), b)) for y in range(h))
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b'')
TMP = tempfile.mkdtemp()
PIC_A, PIC_B = os.path.join(TMP, 'a.png'), os.path.join(TMP, 'b.png')
open(PIC_A, 'wb').write(png(64, 48, 128)); open(PIC_B, 'wb').write(png(40, 40, 10))
PROJ = os.path.join(TMP, 'other.big.json')
json.dump({'app': 'BIG', 'name': 'Other One', 'settings': {}, 'edits': {}, 'image': None}, open(PROJ, 'w'))

def new_page(br, w, h, scheme):
    ctx = br.new_context(viewport={'width': w, 'height': h}, color_scheme=scheme)
    pg = ctx.new_page(); errs = []
    pg.on('console', lambda m: m.type == 'error' and errs.append(m.text)); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); return ctx, pg, errs
def choose_picture(pg, path):
    pg.locator('input.fileIn').first.set_input_files(path) if pg.locator('#empty').is_visible() else pg.locator('input.fileIn').last.set_input_files(path)
    pg.wait_for_function("() => !document.getElementById('partsBox').hidden && document.querySelectorAll('#partsList tbody tr').length > 0", timeout=20000)
    pg.wait_for_timeout(300)
def parts(pg): return pg.inner_text('#partsList')
def stored_edits(pg):
    return pg.evaluate("() => { const e = JSON.parse(localStorage.getItem('big:edits') || '{}'); return ['col','sty','dep'].reduce((n,k) => n + Object.keys(e[k] || {}).length, 0) }")
def paint(pg, i):
    pg.click('button[data-k="tap"][data-v="edit"]'); pg.click('button[data-k="ed.tool"][data-v="paint"]')
    pg.locator('#paintSw [data-pc]').nth(5).click()
    b = pg.locator('#board').bounding_box(); pg.mouse.click(b['x'] + 10 + i * 12, b['y'] + 10 + i * 12); pg.wait_for_timeout(150)
def open_project(pg):
    pg.set_input_files('#projIn', PROJ); pg.wait_for_timeout(300)

with sync_playwright() as p:
    br = p.chromium.launch()
    for w, h, scheme in ((380, 844, 'light'), (1280, 900, 'dark')):
        print(f'== asks first, {w} x {h} {scheme}')
        ctx, pg, errs = new_page(br, w, h, scheme)
        open_project(pg)
        check(not pg.is_visible('#projAsk') and 'Opened' in pg.inner_text('#projMsg'), 'with nothing on screen it opens without asking')
        choose_picture(pg, PIC_A); before = parts(pg)
        open_project(pg)
        q = pg.inner_text('#projAskQ') if pg.is_visible('#projAsk') else ''
        check(bool(q), 'with a picture on screen it asks first')
        check('Other One' in q and 'the picture' in q, f'the question names the file and what would be replaced: {q!r}')
        check(pg.evaluate('document.activeElement.id') == 'projKeep', 'focus moves to Keep what I have')
        check(pg.get_by_role('group', name=re.compile('Open “Other One”')).count() == 1, 'the question is the accessible name of its group (D4)')
        check(parts(pg) == before, 'nothing changes while it asks')
        for b in ('#projKeep', '#projGo'):
            bb = pg.locator(b).bounding_box(); check(bb['width'] >= 44 and bb['height'] >= 44, f'{b} is at least 44 x 44')
        check(pg.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'no sideways scrolling')
        pg.click('#projKeep')
        check(not pg.is_visible('#projAsk') and parts(pg) == before and 'Nothing was opened' in pg.inner_text('#projMsg'), 'Keep what I have leaves the mosaic alone and says so')
        open_project(pg); pg.keyboard.press('Escape')
        check(not pg.is_visible('#projAsk') and parts(pg) == before, 'Escape is the same as Keep what I have')
        open_project(pg); pg.click('#projGo'); pg.wait_for_timeout(400)
        check('Opened' in pg.inner_text('#projMsg') and pg.input_value('#projName') == 'Other One' and pg.is_visible('#empty'), 'Open it opens the project')
        check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
        ctx.close()

    print('== work done while the question shows is not replaced unasked (finding C1)')
    ctx, pg, errs = new_page(br, 1280, 900, 'light')
    choose_picture(pg, PIC_A); open_project(pg)
    check(pg.is_visible('#projAsk'), 'it asks first')
    choose_picture(pg, PIC_B)
    for i in (1, 3, 6): paint(pg, i)
    n = stored_edits(pg)
    check(n > 0, f'{n} edits made while the question shows')
    pg.click('#projGo'); pg.wait_for_timeout(400)
    check(stored_edits(pg) == n, 'Open it does not replace edits the question never mentioned')
    q = pg.inner_text('#projAskQ') if pg.is_visible('#projAsk') else ''
    check('changed' in q and 'edit' in q, f'it asks again, naming the edits: {q!r}')
    if pg.is_visible('#projGo'): pg.click('#projGo'); pg.wait_for_timeout(400)
    check(stored_edits(pg) == 0 and 'Opened' in pg.inner_text('#projMsg'), 'a second Open it, on the up-to-date question, opens the project')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()

    def stored_dither(pg):
        return pg.evaluate("() => (JSON.parse(localStorage.getItem('big:settings') || '{}').img || {}).dither")
    def asked(pg): return pg.inner_text('#projAskQ') if pg.is_visible('#projAsk') else ''

    print('== edits on the same picture while the question shows (N3)')
    ctx, pg, errs = new_page(br, 1280, 900, 'light')
    choose_picture(pg, PIC_A); open_project(pg)
    for i in (1, 3, 6): paint(pg, i)
    n = stored_edits(pg)
    pg.click('#projGo'); pg.wait_for_timeout(400)
    check(n > 0 and stored_edits(pg) == n, f'Open it keeps the {n} edits made on the same picture')
    check('changed' in asked(pg) and 'edit' in asked(pg), f'and asks again, naming them: {asked(pg)!r}')
    check('Not opened yet' in pg.inner_text('#projMsg'), 'the live message says it has not opened yet and why (N5)')
    check(pg.evaluate('document.activeElement.id') == 'projKeep', 'focus is on Keep what I have after it asks again (D4)')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()

    print('== settings changed while the question shows (Codex P1 / N1)')
    ctx, pg, errs = new_page(br, 390, 844, 'light')
    choose_picture(pg, PIC_A); open_project(pg)
    check('settings' in asked(pg), f'the question says the settings are replaced: {asked(pg)!r}')
    before = stored_dither(pg)
    pg.evaluate("""document.querySelector('[data-k="img.dither"]:not([aria-pressed="true"])').click()"""); pg.wait_for_timeout(400)
    changed = stored_dither(pg)
    check(changed != before, f'dithering changed while the question shows ({before} to {changed})')
    pg.click('#projGo'); pg.wait_for_timeout(400)
    check(stored_dither(pg) == changed, 'Open it does not replace the changed setting')
    check('changed' in asked(pg), f'it asks again: {asked(pg)!r}')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()

    print('== edits that Redo could bring back (N2)')
    ctx, pg, errs = new_page(br, 1280, 900, 'dark')
    choose_picture(pg, PIC_A)
    for i in (1, 3): paint(pg, i)
    while not pg.locator('#undo').is_disabled(): pg.click('#undo'); pg.wait_for_timeout(100)
    check(stored_edits(pg) == 0 and not pg.locator('#redo').is_disabled(), 'every edit undone, Redo can bring them back')
    open_project(pg)
    check('redo' in asked(pg), f'the question names the edits Redo could bring back: {asked(pg)!r}')
    pg.click('#projKeep'); pg.click('#redo'); pg.wait_for_timeout(200)
    check(stored_edits(pg) > 0, 'after Keep what I have, Redo still brings an edit back')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()

    print('== looking around while the question shows is not changed work (D2)')
    ctx, pg, errs = new_page(br, 1280, 900, 'light')
    choose_picture(pg, PIC_A); open_project(pg)
    pg.evaluate("document.getElementById('partsBox').open = !document.getElementById('partsBox').open"); pg.wait_for_timeout(150)
    pg.click('button[data-k="view"][data-v="code"]'); pg.wait_for_timeout(150)
    pg.locator('#legend .crow').first.click(); pg.wait_for_timeout(150)
    for box in ('fade', 'labels', 'joinLines'):  # display switches (E2, E5)
        pg.evaluate("id => { const f = document.getElementById(id); f.checked = !f.checked; f.dispatchEvent(new Event('change', {bubbles: true})) }", box)
    pg.evaluate("""() => { document.querySelector('[data-k="tap"][data-v="mark"]').click(); document.querySelector('[data-k="tap"][data-v="edit"]').click();
                          document.querySelector('[data-k="ed.tool"][data-v="fill"]').click(); document.querySelector('[data-k="tap"][data-v="inspect"]').click() }""")
    pg.wait_for_timeout(150)
    if pg.is_visible('#projGo'): pg.click('#projGo'); pg.wait_for_timeout(400)
    check(not pg.is_visible('#projAsk') and 'Opened' in pg.inner_text('#projMsg'), 'after a fold, a view, a legend colour, fade, labels, outlines, tap mode and tool, Open it opens at once')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()

    print('== a picture still loading when Open it is tapped (D1)')
    ctx, pg, errs = new_page(br, 1280, 900, 'light')
    choose_picture(pg, PIC_A)
    json.dump({'app': 'BIG', 'name': 'Other One', 'settings': {'img': {'sampling': 'median'}}, 'edits': {}, 'image': None}, open(PROJ, 'w'))
    open_project(pg)
    pg.evaluate("""b64 => { const bin = atob(b64), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
      const dt = new DataTransfer(); dt.items.add(new File([u], 'b.png', {type: 'image/png'}));
      const inp = [...document.querySelectorAll('input.fileIn')].pop(); inp.files = dt.files; inp.dispatchEvent(new Event('change'));
      document.getElementById('projGo').click() }""", base64.b64encode(open(PIC_B, 'rb').read()).decode())
    check('Opened' not in pg.inner_text('#projMsg') and pg.is_visible('#projAsk'), 'Open it does not open while a chosen picture is loading; it asks again')
    pg.wait_for_timeout(1500)
    sampling = pg.evaluate("(JSON.parse(localStorage.getItem('big:settings') || '{}').img || {}).sampling")
    check(pg.input_value('#projName') != 'Other One' and sampling != 'median', f'the project was not half-applied under the new picture (name {pg.input_value("#projName")!r}, sampling {sampling})')
    for _ in range(2):  # the picture that finished loading is itself a change, so it may ask once more
        if pg.is_visible('#projGo'): pg.click('#projGo'); pg.wait_for_timeout(1500)
    sampling = pg.evaluate("(JSON.parse(localStorage.getItem('big:settings') || '{}').img || {}).sampling")
    check(pg.is_visible('#empty') and sampling == 'median' and pg.input_value('#projName') == 'Other One', 'Open it on the up-to-date question opens the whole project, with no picture landing on it later')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()
    json.dump({'app': 'BIG', 'name': 'Other One', 'settings': {}, 'edits': {}, 'image': None}, open(PROJ, 'w'))

    print('== settings with no picture, and a name typed while asking (D3)')
    ctx, pg, errs = new_page(br, 320, 700, 'light')
    pg.evaluate("""document.querySelector('[data-k="img.dither"][data-v="ordered"]').click()"""); pg.wait_for_timeout(150)
    pg.evaluate("""document.querySelector('[data-k="sheet"][data-v="b48"]').click()"""); pg.wait_for_timeout(150)
    open_project(pg)
    check('settings' in asked(pg), f'with changed settings and no picture, it asks first: {asked(pg)!r}')
    check(pg.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'no sideways scrolling at 320 px')
    pg.fill('#projName', 'My castle'); pg.dispatch_event('#projName', 'change')
    if pg.is_visible('#projGo'): pg.click('#projGo'); pg.wait_for_timeout(400)
    check(pg.input_value('#projName') == 'My castle' and 'name' in asked(pg), f'a name typed while asking is not replaced; it asks again: {asked(pg)!r}')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()

    print('== paper size changes the build sheets, so it counts (E3)')
    ctx, pg, errs = new_page(br, 1280, 900, 'light')
    choose_picture(pg, PIC_A); open_project(pg)
    pg.evaluate("""document.querySelector('[data-k="paper"]:not([aria-pressed="true"])').click()"""); pg.wait_for_timeout(150)
    paper = pg.evaluate("JSON.parse(localStorage.getItem('big:settings') || '{}').paper")
    if pg.is_visible('#projGo'): pg.click('#projGo'); pg.wait_for_timeout(400)
    check('changed' in asked(pg) and pg.evaluate("JSON.parse(localStorage.getItem('big:settings') || '{}').paper") == paper,
          f'changing the paper size while asking makes it ask again and keeps {paper}')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()

    print('== a typed name alone is work (E1)')
    ctx, pg, errs = new_page(br, 380, 844, 'light')
    pg.fill('#projName', 'My castle'); pg.dispatch_event('#projName', 'change')
    open_project(pg)
    check('name' in asked(pg) and pg.input_value('#projName') == 'My castle', f'with only a name typed, it asks first: {asked(pg)!r}')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()

    print('== a picture chosen just before the question, still loading at Open it (E4)')
    json.dump({'app': 'BIG', 'name': 'Other One', 'settings': {'img': {'sampling': 'median'}}, 'edits': {}, 'image': None}, open(PROJ, 'w'))
    ctx, pg, errs = new_page(br, 1280, 900, 'light')
    choose_picture(pg, PIC_A)
    # make picture reading take 1.5 s, so the question is asked, and answered, while the picture is still loading
    pg.evaluate("""() => { const read = FileReader.prototype.readAsDataURL;
        FileReader.prototype.readAsDataURL = function (f) { setTimeout(() => read.call(this, f), 1500) } }""")
    pg.locator('input.fileIn').last.set_input_files(PIC_B)
    open_project(pg)
    check(pg.is_visible('#projAsk'), 'it asks while the new picture is still loading')
    pg.click('#projGo'); pg.wait_for_timeout(400)
    check('Opened' in pg.inner_text('#projMsg'), 'Open it opens the project')
    pg.wait_for_timeout(2500)
    sampling = pg.evaluate("(JSON.parse(localStorage.getItem('big:settings') || '{}').img || {}).sampling")
    check(pg.is_visible('#empty') and sampling == 'median', f'the picture still loading is dropped and does not land on the opened project (sampling {sampling})')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()
    json.dump({'app': 'BIG', 'name': 'Other One', 'settings': {}, 'edits': {}, 'image': None}, open(PROJ, 'w'))

    print('== a first picture still loading is work, is named, and its drop is said (round 2: Codex P2, X1, X2)')
    SLOW = """() => { const read = FileReader.prototype.readAsDataURL;
        FileReader.prototype.readAsDataURL = function (f) { setTimeout(() => read.call(this, f), 1500) } }"""
    ctx, pg, errs = new_page(br, 380, 844, 'light')
    pg.evaluate(SLOW)
    pg.locator('input.fileIn').last.set_input_files(PIC_B)
    open_project(pg)
    check('still loading' in asked(pg), f'a first picture still loading makes it ask, and the question names it: {asked(pg)!r}')
    if pg.is_visible('#projKeep'): pg.click('#projKeep')
    pg.wait_for_timeout(2500)
    check(not pg.is_visible('#empty') and 'loaded' in pg.inner_text('#imgMsg'), 'Keep what I have: the picture finishes loading')
    open_project(pg)
    check('the picture' in asked(pg) and 'still loading' not in asked(pg), f'once it has loaded, the question calls it the picture, not one still loading: {asked(pg)!r}')
    if pg.is_visible('#projKeep'): pg.click('#projKeep')
    ctx.close()
    ctx, pg, errs = new_page(br, 380, 844, 'light')
    pg.fill('#projName', 'My castle'); pg.dispatch_event('#projName', 'change')
    open_project(pg)
    pg.evaluate(SLOW)
    pg.locator('input.fileIn').last.set_input_files(PIC_B)
    if pg.is_visible('#projGo'): pg.click('#projGo')
    pg.wait_for_timeout(300)
    check('still loading' in asked(pg), f'a picture chosen while the question shows: the re-ask names it: {asked(pg)!r}')
    if pg.is_visible('#projGo'): pg.click('#projGo')
    pg.wait_for_timeout(300)
    note = pg.inner_text('#imgMsg')
    check('Opened' in pg.inner_text('#projMsg') and 'Loading' not in note and 'not used' in note, f'after Open it, the picture message says it was not used: {note!r}')
    empty_note = pg.inner_text('#emptyNote') if pg.is_visible('#empty') else ''
    check('Loading' not in empty_note, f'the note under Choose image is not stuck on Loading: {empty_note!r}')
    pg.wait_for_timeout(2500)
    check(pg.is_visible('#empty'), 'the dropped picture does not land later')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()

    print('== the paste box and stale picture errors (follow-up to the 1.3.1 review)')
    PIC_URL = 'data:image/png;base64,' + base64.b64encode(png(30, 20, 200)).decode()
    BROKEN_URL = 'data:image/png;base64,AAAA'
    # Hold every picture load and every file read until the test releases it, so the order of events
    # is set by the test and not by timers, however slow the runner is.
    HOLD = """() => {
        const set = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src').set;
        window.heldImgs = []; window.imgsDone = 0;
        Object.defineProperty(HTMLImageElement.prototype, 'src', { configurable: true,
          get() { return this.getAttribute('src') || '' },
          set(v) { const im = this; window.heldImgs.push(() => { const done = () => window.imgsDone++;
            im.addEventListener('load', done, { once: true }); im.addEventListener('error', done, { once: true }); set.call(im, v) }) } });
        const read = FileReader.prototype.readAsDataURL; window.heldReads = [];
        FileReader.prototype.readAsDataURL = function (f) { const me = this;
          window.heldReads.push({ ok: () => read.call(me, f), fail: () => me.onerror && me.onerror(new ProgressEvent('error')) }) } }"""
    PASTE = """url => { const b = [...document.querySelectorAll('.pasteBox')].find(x => x.offsetParent) || document.querySelector('.pasteBox');
        b.innerHTML = '<img src="' + url + '">'; b.dispatchEvent(new Event('input', { bubbles: true })) }"""
    def until(pg, js, ms=30000):
        try: pg.wait_for_function(js, timeout=ms)
        except Exception: pass   # the check that follows reports what went wrong
    ANSWERED = "!document.getElementById('projAsk').hidden || /Opened/.test(document.getElementById('projMsg').textContent)"
    def msg(pg): return pg.inner_text('#imgMsg')

    ctx, pg, errs = new_page(br, 380, 844, 'light')
    pg.evaluate(HOLD)
    pg.evaluate(PASTE, PIC_URL); until(pg, 'window.heldImgs.length === 1')
    check(pg.evaluate('window.heldImgs.length') == 1 and 'Loading' in msg(pg), 'setup: the pasted picture is held while decoding')
    open_project(pg); until(pg, ANSWERED)
    check('still loading' in asked(pg), f'a pasted picture still decoding makes it ask, and is named: {asked(pg)!r}')
    if pg.is_visible('#projGo'): pg.click('#projGo')
    until(pg, "/Opened/.test(document.getElementById('projMsg').textContent)")
    check('not used' in msg(pg), f'opening anyway says the pasted picture was not used: {msg(pg)!r}')
    pg.evaluate('window.heldImgs[0]()'); until(pg, 'window.imgsDone >= 1'); pg.wait_for_timeout(200)
    check(pg.evaluate('window.imgsDone') >= 1 and pg.is_visible('#empty'), 'the pasted picture, once decoded, does not land on the opened project')
    ctx.close()

    ctx, pg, errs = new_page(br, 380, 844, 'light')
    pg.evaluate(HOLD)
    pg.evaluate(PASTE, BROKEN_URL); until(pg, 'window.heldImgs.length === 1')   # an older picture that will fail to decode
    pg.locator('input.fileIn').first.set_input_files(PIC_B); until(pg, 'window.heldReads.length === 1')   # a newer picture, still being read
    check(pg.evaluate('window.heldImgs.length') == 1 and pg.evaluate('window.heldReads.length') == 1 and 'Loading' in msg(pg),
          'setup: the older picture and the newer file read are both held')
    pg.evaluate('window.heldImgs[0]()'); until(pg, 'window.imgsDone >= 1'); pg.wait_for_timeout(200)   # now the older picture fails
    check(pg.evaluate('window.imgsDone') >= 1 and 'Loading' in msg(pg), f'an error from the older picture does not replace the newer one\'s message: {msg(pg)!r}')
    open_project(pg); until(pg, ANSWERED)
    check('still loading' in asked(pg), f'an error from the older picture does not clear the newer one\'s loading mark: {asked(pg)!r}')
    if pg.is_visible('#projKeep'): pg.click('#projKeep')
    ctx.close()

    ctx, pg, errs = new_page(br, 380, 844, 'light')
    pg.evaluate(HOLD)
    pg.locator('input.fileIn').first.set_input_files(PIC_A); until(pg, 'window.heldReads.length === 1')
    pg.locator('input.fileIn').first.set_input_files(PIC_B); until(pg, 'window.heldReads.length === 2')
    check(pg.evaluate('window.heldReads.length') == 2 and 'Loading' in msg(pg), 'setup: both file reads are held')
    pg.evaluate('window.heldReads[0].fail()')                    # the older read fails
    check('Loading' in msg(pg), f'a read error from the older file does not replace the newer one\'s message: {msg(pg)!r}')
    open_project(pg); until(pg, ANSWERED)
    check('still loading' in asked(pg), f'a read error from the older file does not clear the newer one\'s loading mark: {asked(pg)!r}')
    if pg.is_visible('#projKeep'): pg.click('#projKeep')
    pg.evaluate('window.heldReads[1].ok()'); until(pg, 'window.heldImgs.length === 1')
    pg.evaluate('window.heldImgs.length && window.heldImgs[0]()'); until(pg, "/loaded/.test(document.getElementById('imgMsg').textContent)")
    check(not pg.is_visible('#empty') and 'loaded' in msg(pg), f'the newer picture still loads: {msg(pg)!r}')
    check(not errs, 'no console errors: ' + '; '.join(errs[:3]))
    ctx.close()
    br.close()

print('\nAll checks passed.' if not fails else f'\n{len(fails)} checks failed.')
sys.exit(1 if fails else 0)
