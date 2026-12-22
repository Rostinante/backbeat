from playwright.sync_api import sync_playwright
import sys
# TV + Fernbedienung: FG mit mehreren Takten (Akzente 1-4, 16tel-Fill 2 Takte) synchron und passt auf den Bildschirm
SP=sys.argv[1] if len(sys.argv)>1 else None
INIT="""window.BB_RELAY=(t,on)=>{const bc=new BroadcastChannel(t);bc.onmessage=e=>on(e.data);return{send:o=>{bc.postMessage(o);return Promise.resolve(true)},close:()=>bc.close()}}"""
bad=[];errs=[]
def chk(n,c):
    print(('OK  ' if c else 'FAIL'),n)
    if not c:bad.append(n)
with sync_playwright() as p:
    br=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);cx=br.new_context(viewport={'width':1920,'height':1080});cx.add_init_script(INIT)
    tv=cx.new_page();rc=cx.new_page()
    for n,pg in(('tv',tv),('rc',rc)):pg.on('pageerror',lambda e,n=n:errs.append((n,str(e))))
    tv.goto('http://127.0.0.1:8765/?m=tv&k=QWERTY');rc.set_viewport_size({'width':390,'height':800});rc.goto('http://127.0.0.1:8765/?m=rc&c=QWERTY');rc.wait_for_timeout(800)
    sh=lambda pg:pg.evaluate(r"document.getElementById('sheet').innerHTML.replace(/ (style|class|data-s)=\"[^\"]*\"/g,'').replace(/(id=\"ph\d+\") x=\"[^\"]*\"/g,'$1')")
    fits="(()=>{const sv=[...document.querySelectorAll('#sheet>svg')];return sv.length&&sv.every(v=>{const b=v.getBoundingClientRect();return b.bottom<=innerHeight+1&&b.right<=innerWidth+1&&b.width>200})})()"
    for setup,name,n in (("openGen(6)","Akzente 1",1),("document.querySelectorAll('#acn .chip')[3].click()","Akzente 4",4),("document.querySelectorAll('#acn .chip')[1].click()","Akzente 2",2),("lvl(3);document.querySelectorAll('#flc .chip')[1].click()","16tel 2 Takte",3),("lvl(4);$('g3c').children[0].click()","3er-Gruppen Einsteiger",2),("$('s3c').children[1].click()","3er-Gruppen Fortgeschritten",2),("lvl(7);document.querySelectorAll('#dn7c .chip')[3].click()","Double-Bass 4",4)):
        rc.evaluate(setup);rc.wait_for_timeout(900)
        chk(f'{name}: TV identisch, {n} Takte, passt auf Bildschirm',sh(tv)==sh(rc) and tv.evaluate("document.querySelectorAll('#sheet>svg').length")==n and tv.evaluate(fits))
        if SP:tv.screenshot(path=f'{SP}/tv_{name.replace(" ","_")}.png')
    rc.click('#play');tv.wait_for_timeout(int(60000/80*4*2.6))
    chk('16tel 2 Takte: TV spielt bis Takt 3',tv.evaluate("playing") and tv.evaluate("ui._b")>=1);rc.click('#play')
    print('Fehler:',errs);print('FAILS',bad);br.close()
