from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    tv=br.new_context(viewport={'width':1920,'height':1080}).new_page();rc=br.new_context(viewport={'width':390,'height':800}).new_page()
    tv.goto('http://127.0.0.1:8765/?m=tv&k=QWERTY');rc.goto('http://127.0.0.1:8765/?m=rc&c=QWERTY');rc.wait_for_timeout(1500)
    rc.evaluate("open(EX.find(e=>e.id==='koord'))");rc.wait_for_timeout(1000)
    rc.evaluate("goHome()");rc.wait_for_timeout(800)
    rc.evaluate("openGen()");rc.wait_for_timeout(400);rc.evaluate("lvl(6)");rc.click('#newf');rc.wait_for_timeout(1000);rc.click('#play');tv.wait_for_timeout(3000)
    tv.screenshot(path='/tmp/fg2.png')
    print(tv.evaluate("[$('sheet').style.maxHeight,$('sheet').getBoundingClientRect().height,scrollY,$('sheet').className]"))
    br.close()
