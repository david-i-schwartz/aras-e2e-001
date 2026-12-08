import sys,os
sys.argv=[sys.argv[0],sys.argv[1]]
exec(open(os.path.join(os.path.dirname(__file__),'rev4-explore.py')).read().split("with sync_playwright")[0])
def cols(pg):
    # x-centroid of kept studs
    return pg.evaluate("""()=>{const W=+document.getElementById('sizeInfo').innerText.match(/(\\d+) × (\\d+) studs/)[1];let s=0,n=0;document.querySelectorAll('#studs [data-i]:not(.peg)').forEach(e=>{s+=(+e.dataset.i)%W;n++});return [n,n?s/n:null]}""")
def drag(pg,fx0,fy0,fx1,fy1):
    cv=pg.locator('#cropCv');cv.scroll_into_view_if_needed();r=cv.bounding_box()
    pg.mouse.move(r['x']+fx0*r['width'],r['y']+fy0*r['height']);pg.mouse.down()
    for i in range(1,6):pg.mouse.move(r['x']+(fx0+(fx1-fx0)*i/5)*r['width'],r['y']+(fy0+(fy1-fy0)*i/5)*r['height'])
    pg.mouse.up();pg.wait_for_timeout(400)
with sync_playwright() as p:
    br=p.chromium.launch();ctx,pg,errs=opn(br);pic(pg);pg.click('#keepOn');pg.wait_for_timeout(400)
    I=lambda:pg.evaluate("JSON.parse(localStorage.getItem('big:settings')).img")
    print('start',I()['crop'],I()['keepBox'],cols(pg))
    b=I()['keepBox'];drag(pg,b['x']+b['w']/2,b['y']+b['h']/2,b['x']+b['w']/2+0.08,b['y']+b['h']/2)
    print('after shape drag',I()['keepBox'],cols(pg))
    c=I()['crop'];drag(pg,c['x']+0.02,c['y']+0.5,c['x']+0.02+0.15,c['y']+0.5)
    print('after crop drag',I()['crop'],I()['keepBox'],cols(pg),pg.inner_text('#keepMsg'))
    br.close()
