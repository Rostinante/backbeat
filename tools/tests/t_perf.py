from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    c=br.new_context(viewport={'width':1920,'height':1080});tv=c.new_page()
    cd=c.new_cdp_session(tv);cd.send('Emulation.setCPUThrottlingRate',{'rate':6})
    tv.goto('http://127.0.0.1:8765/?m=tv&k=QWERTY');rc=br.new_context(viewport={'width':390,'height':800}).new_page()
    rc.goto('http://127.0.0.1:8765/?m=rc&c=QWERTY');rc.wait_for_timeout(1500)
    rc.evaluate("open(EX.find(e=>e.id==='koord'))");rc.wait_for_timeout(800);rc.evaluate("$('cnt').checked=false");rc.click('#play')
    tv.wait_for_timeout(1500)
    tv.evaluate("""window.__d=[];const o=ui;let last=0;const w=window;(function(){const f=ui;window.ui=function(){const t=performance.now();f();window.__d.push(performance.now()-t)}})()""")
    tv.evaluate("window.__l=[];let l=performance.now();(function t(){const n=performance.now();window.__l.push(n-l);l=n;requestAnimationFrame(t)})()")
    tv.wait_for_timeout(8000)
    d=tv.evaluate("__l");d=d[5:]
    print('Frames',len(d),'max',round(max(d)),'ms, >50ms:',sum(x>50 for x in d),'avg',round(sum(d)/len(d),1))
    br.close()
