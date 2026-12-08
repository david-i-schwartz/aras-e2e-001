import json,sys
from playwright.sync_api import sync_playwright
S=sys.argv[1]; URL='http://127.0.0.1:8765/big/'
def peg(p,i): return p.evaluate(f"()=>document.querySelector('#studs [data-i=\"{i}\"]').classList.contains('peg')")
def filled(p): return p.evaluate("()=>[...document.querySelectorAll('#studs [data-i]')].filter(e=>!e.classList.contains('peg')).length")
def st(p): return p.evaluate("()=>JSON.parse(localStorage.getItem('big:settings'))")
with sync_playwright() as pw:
    b=pw.chromium.launch(); ctx=b.new_context(viewport={'width':1200,'height':900},accept_downloads=True); p=ctx.new_page()
    errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
    p.goto(URL); p.locator('.fileIn').first.set_input_files(S+'/sq.png'); p.wait_for_timeout(800)
    p.check('#keepOn'); p.wait_for_timeout(300)
    print('corner stud 0 peg',peg(p,0),'centre 528 peg',peg(p,528),'filled',filled(p))
    p.click('button[data-k="tap"][data-v="edit"]');p.wait_for_timeout(100)
    p.click('button[data-k="ed.tool"][data-v="paint"]')
    p.locator('#paintSw [data-pc]').first.click()
    p.locator('#studs [data-i="0"]').click(force=True);p.wait_for_timeout(300)
    print('after paint outside: stud0 peg',peg(p,0),'filled',filled(p),'edits',p.evaluate("()=>localStorage.getItem('big:edits')"))
    p.click('button[data-k="ed.tool"][data-v="erase"]')
    p.locator('#studs [data-i="528"]').click(force=True);p.wait_for_timeout(300)
    print('after erase inside: 528 peg',peg(p,528),'filled',filled(p))
    p.click('#undo');p.wait_for_timeout(300);print('undo1: 528 peg',peg(p,528))
    p.click('#undo');p.wait_for_timeout(300);print('undo2: 0 peg',peg(p,0),'filled',filled(p))
    p.click('#redo');p.wait_for_timeout(300);print('redo: 0 peg',peg(p,0))
    # parts counts with keep on vs off
    print('sizeInfo',p.text_content('#sizeInfo'))
    # save project
    with p.expect_download() as d: p.click('#projSave')
    path=S+'/proj.big.json';d.value.save_as(path);pj=json.load(open(path));print('proj keep',pj['settings']['img']['keep'],pj['settings']['img']['keepBox'],pj['version'])
    # old project: remove keep fields
    old=json.loads(json.dumps(pj));old['version']='1.3.2'
    for k in ['keep','keepShape','keepBox']: old['settings']['img'].pop(k)
    json.dump(old,open(S+'/old.big.json','w'))
    # keep true, no keepBox
    nb=json.loads(json.dumps(pj));nb['settings']['img'].pop('keepBox');json.dump(nb,open(S+'/nobox.big.json','w'))
    print('errors',errs)
    b.close()
