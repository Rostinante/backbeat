from playwright.sync_api import sync_playwright
# Notenfenster (3,5 Takte) scrollt beim Spielen mit, Handy und PC, Noten- und Einfach-Ansicht
bad=[]
def chk(n,c):
    print(('OK  ' if c else 'FAIL'),n)
    if not c:bad.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':390,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8765/?m=dev');pg.wait_for_timeout(500)
    for vw,vh,n in((390,900,'Handy'),(1440,800,'PC')):
        for py in(False,True):
            pg.set_viewport_size({'width':vw,'height':vh});pg.evaluate(f"goHome();pyr={'true' if py else 'false'};open(ALLX.find(e=>e.id==='koord'))");pg.wait_for_timeout(400)
            tag=f"{n} {'Einfach' if py else 'Noten'}"
            sh=pg.evaluate("(()=>{const s=$('sheet');return [s.scrollHeight>s.clientHeight,Math.round(s.getBoundingClientRect().bottom)<=innerHeight]})()")
            chk(tag+': Fenster scrollbar und passt',sh[0] and sh[1])
            pg.evaluate("$('cnt').checked=false;bpm=240;start()");seen=[]
            for _ in range(24):
                pg.wait_for_timeout(450);x=pg.evaluate("Math.round($('sheet').scrollTop)")
                if not seen or seen[-1]!=x:seen.append(x)
            pg.evaluate("stop()")
            chk(tag+': scrollt mit '+str(seen[:6]),len(seen)>=3 and seen==sorted(seen))
    pg.evaluate("pyr=false")
    print('Fehler:',errs);print('FAILS',bad)
    b.close()
