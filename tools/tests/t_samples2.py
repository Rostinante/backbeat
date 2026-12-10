from playwright.sync_api import sync_playwright
# Wiedergabe nutzt die Samples (nicht den Synthesizer), auch beim Antippen im Schlagzeug-Bild
bad=[]
def chk(n,c):
    print(('OK  ' if c else 'FAIL'),n)
    if not c:bad.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':1000,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8765/?m=dev');pg.wait_for_timeout(400)
    pg.evaluate("""()=>{window.__c={ok:0,no:0};const o=sample;sample=function(t,k,v){const r=o(t,k,v);r?__c.ok++:__c.no++;return r}}""")
    pg.evaluate("open(ALLX.find(e=>e.id==='paratoms'))");pg.wait_for_timeout(300)
    pg.evaluate("$('cnt').checked=false;bpm=200;start()");pg.wait_for_timeout(5000);c=pg.evaluate("__c");pg.evaluate("stop()")
    chk('Übung spielt Samples '+str(c),c['ok']>20 and c['no']==0)
    pg.evaluate("open(ALLX.find(e=>e.id==='theorie1'))");pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#kit .kp').dispatchEvent(new MouseEvent('click',{bubbles:true}))");pg.wait_for_timeout(300)
    chk('Antippen spielt Sample',pg.evaluate("__c.ok")>c['ok'])
    print('Fehler:',errs);print('FAILS',bad)
    b.close()
