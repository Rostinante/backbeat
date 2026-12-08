from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':1000,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(sys.argv[1]);pg.wait_for_timeout(400)
    pg.evaluate("""()=>{window.__c={ok:0,no:0};const o=window.sample;window.sample=function(t,k,v){const r=o(t,k,v);r?__c.ok++:__c.no++;return r}}""")
    pg.evaluate("[...document.querySelectorAll('#home .row, #home .card, #home button')].find(e=>/Paradiddle über/i.test(e.textContent))?.click()")
    pg.wait_for_timeout(300)
    print(pg.evaluate("$('t').textContent"))
    pg.evaluate("$('cnt').checked=false;bpm=200;start()")
    pg.wait_for_timeout(5000)
    print(pg.evaluate("window.__c"),errs)
    pg.evaluate("stop()");
    # kit click path
    pg.evaluate("[...document.querySelectorAll('#home button, #home .card, #home .row')].find(e=>/Das Schlagzeug/.test(e.textContent))?.click()")
    pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#kit .kp').dispatchEvent(new MouseEvent('click',{bubbles:true}))");pg.wait_for_timeout(300)
    print(pg.evaluate("window.__c"),errs)
    b.close()
