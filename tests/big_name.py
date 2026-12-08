"""Since BIG 1.3.2 the app is called BIG: BLOCK Image Generator everywhere it is named.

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
# From BIG 1.5 the heading also holds the ? that opens the text about the app (house rule 10), so the heading is the name alone or the name then that ?
check(re.search(re.escape(f'<h1>{NEW}') + r'(?:</h1>| <button type="button" class="q"[^>]*>\?</button></h1>)', app) is not None, 'the page heading says ' + NEW)
m = re.search(r"const VERSION='([0-9.]+)';", app)
ver = m.group(1) if m else None
# From BIG 1.5 About This Version is This Version, a fold-out inside About (house rule 10)
summ = re.search(r'(?:About This Version|<h3>This Version) <span class="sub">([0-9.]+) · ([^<]+)</span>', app)
top = re.search(r'<li>([0-9.]+) \(([^)]+)\):', app)   # the newest line in About This Version
check(ver is not None and summ is not None and summ.group(1) == ver, f'About This Version shows the current version: {summ and summ.group(1)!r}, VERSION {ver!r}')
check(top is not None and top.group(1) == ver and summ is not None and summ.group(2) == top.group(2),
      f'the newest About line is the current version, with the same date as the summary: {top and top.groups()!r}, summary {summ and summ.group(2)!r}')
check(re.search(r'<li>1\.3\.2 \(7 Dec 2026\):[^<]*BLOCK Image Generator', app) is not None, 'About This Version keeps the 1.3.2 line (7 Dec 2026) naming the new name')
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
