from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    c1=br.new_context(viewport={'width':1920,'height':1080});c2=br.new_context(viewport={'width':390,'height':800})
    tv=c1.new_page();rc=c2.new_page()
    tv.goto('http://127.0.0.1:8765/?m=tv&k=QWERTY');rc.goto('http://127.0.0.1:8765/?m=rc&c=QWERTY');rc.wait_for_timeout(1500)
    st=lambda:tv.evaluate("[playing,idx,slot,pre,Math.round(document.getElementById('sheet').scrollTop)]")
    rc.evaluate("open(EX.find(e=>e.id==='koord'))");rc.wait_for_timeout(800);rc.evaluate("$('cnt').checked=false;rcPlay=false");rc.click('#play');tv.wait_for_timeout(9000)
    print('vor BPM+',st());rc.click('#p');rc.wait_for_timeout(1200);print('nach BPM+',st(),tv.evaluate('bpm'))
    rc.click('#p');rc.wait_for_timeout(1200);print('nach BPM+',st())
    rc.evaluate("goHome()");rc.evaluate("openGen()");rc.wait_for_timeout(800);rc.click('#play');tv.wait_for_timeout(5000);print('Gen spielt',st())
    rc.click('#p');rc.wait_for_timeout(1200);print('Gen nach BPM+',st(),tv.evaluate('bpm'));rc.click('#p');rc.wait_for_timeout(1200);print('Gen nach BPM+',st())
    rc.click('#newf');rc.wait_for_timeout(1200);print('nach neuem Fill',st())
    br.close()
