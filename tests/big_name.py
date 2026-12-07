"""BIG 1.3.2: the app is called BIG: BLOCK Image Generator everywhere it is named.

Run: python3 tests/big_name.py SITE_DIR   (the folder holding index.html and big/, built from site.json)
Reads the built files only; no browser and no network.
"""
import json, os, re, sys

site = sys.argv[1] if len(sys.argv) > 1 else '.'
NEW, OLD = 'BIG: BLOCK Image Generator', 'BIG: Brick Image Generator'
fails = []
def check(ok, what):
    print(('  ok   ' if ok else '  FAIL ') + what)
    if not ok: fails.append(what)
def read(*p):
    with open(os.path.join(site, *p), encoding='utf-8') as f: return f.read()

app = read('big', 'index.html')
check(f'<title>{NEW}</title>' in app, 'the browser tab says ' + NEW)
check(f'<h1>{NEW}</h1>' in app, 'the page heading says ' + NEW)
check("const VERSION='1.3.2';" in app, 'the version is 1.3.2')
check(re.search(r'About This Version <span class="sub">1\.3\.2 · ', app) is not None, 'About This Version shows 1.3.2')
check(re.search(r'<li>1\.3\.2 \([^)]*\):[^<]*BLOCK Image Generator', app) is not None, 'About This Version has a 1.3.2 line naming the new name')
olds = [l for l in app.splitlines() if OLD in l]
check(len(olds) == 1 and '<li>1.1 ' in olds[0], f'the old name is left only in the 1.1 history line: {len(olds)} line(s)')

man = json.loads(read('big', 'manifest.webmanifest'))
check(man.get('name') == NEW and man.get('short_name') == 'BIG', f'the home-screen name is {NEW}, short name BIG: {man.get("name")!r}')
check(re.search(r'<link rel="manifest" href="manifest\.webmanifest"', app) is not None, 'the app links its manifest, so the home-screen name is used')
# The Add to Home Screen hint names the app only by its code (BIG) and never shows the full name, so it is not checked here.

front = read('index.html')
check(f'<b>{NEW}</b>' in front, "the site's app list shows " + NEW)
check(f'<option value="big">{NEW}</option>' in front, 'Start Straight In offers ' + NEW)
check(OLD not in front, 'the front page no longer shows the old name')

print('\nAll checks passed.' if not fails else f'\n{len(fails)} checks failed.')
sys.exit(1 if fails else 0)
