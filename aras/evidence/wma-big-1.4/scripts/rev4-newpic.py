import sys,os
exec(open(os.path.join(os.path.dirname(__file__),'rev4-explore.py')).read().split("with sync_playwright")[0])
with sync_playwright() as p:
    br=p.chromium.launch();ctx,pg,errs=opn(br);pic(pg);pg.click('#keepOn');pg.wait_for_timeout(300)
    pg.click('[data-k="img.keepShape"][data-v="rect"]');pg.wait_for_timeout(300)
    pg.locator('input.fileIn').last.set_input_files(PIC);pg.wait_for_timeout(1200)
    I=pg.evaluate("JSON.parse(localStorage.getItem('big:settings')).img")
    print('after new picture: keepShape',I['keepShape'],'box',I['keepBox'],'|',pg.inner_text('#keepMsg'))
    # older project opened over keep-on state
    pg.set_input_files('#projIn',proj);pg.wait_for_timeout(400)
    if not pg.is_hidden('#projAsk'):pg.click('#projGo');pg.wait_for_timeout(500)
    I=pg.evaluate("JSON.parse(localStorage.getItem('big:settings')).img")
    print('after old project: keep',I['keep'],I['keepBox'],'checked',pg.is_checked('#keepOn'),'errs',errs)
    br.close()
