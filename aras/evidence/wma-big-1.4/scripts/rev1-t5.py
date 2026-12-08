import json,sys
from playwright.sync_api import sync_playwright
S=sys.argv[1]; URL='http://127.0.0.1:8765/big/'
def st(p): return p.evaluate("()=>JSON.parse(localStorage.getItem('big:settings')).img")
def filled(p): return p.evaluate("()=>[...document.querySelectorAll('#studs [data-i]')].filter(e=>!e.classList.contains('peg')).length")
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for f in ['old','nobox','proj']:
        p=b.new_context(viewport={'width':380,'height':800}).new_page();p.goto(URL)
        p.set_input_files('#projIn',S+f'/{f}.big.json');p.wait_for_timeout(1000)
        s=st(p);print(f,'keep',s['keep'],s['keepBox'],'checkbox',p.is_checked('#keepOn'),'filled',filled(p),'ask shown',p.is_visible('#projAsk'),p.text_content('#keepMsg'))
        p.close()
    # ask-before-open counts keep as work: settings only (no picture)
    ctx=b.new_context(viewport={'width':380,'height':800});p=ctx.new_page();p.goto(URL)
    p.evaluate("()=>{const s=JSON.parse(localStorage.getItem('big:settings')||'{}');s.img=s.img||{};s.img.keep=true;localStorage.setItem('big:settings',JSON.stringify(s))}")
    p.reload();p.wait_for_timeout(500);print('stored keep only',st(p)['keep'],st(p)['keepBox'])
    p.set_input_files('#projIn',S+'/old.big.json');p.wait_for_timeout(800);print('asks with keep-only work:',p.is_visible('#projAsk'),p.text_content('#projAskQ'))
    p.close()
    # keep toggled on then off -> still counted as work?
    p=b.new_context(viewport={'width':380,'height':800}).new_page();p.goto(URL)
    p.evaluate("()=>{localStorage.setItem('big:settings',JSON.stringify({img:{keep:false,keepBox:{x:.1,y:.1,w:.5,h:.5}}}))}")
    p.reload();p.wait_for_timeout(500);p.set_input_files('#projIn',S+'/old.big.json');p.wait_for_timeout(800)
    print('keep off but keepBox stored -> asks:',p.is_visible('#projAsk'))
    b.close()
