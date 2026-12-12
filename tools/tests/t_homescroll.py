from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch()
    tv=br.new_context(viewport={'width':1920,'height':1080}).new_page();rc=br.new_context(viewport={'width':390,'height':800}).new_page()
    tv.goto('http://127.0.0.1:8765/?m=tv&k=QWERTY');rc.goto('http://127.0.0.1:8765/?m=rc&c=QWERTY');rc.wait_for_timeout(1500)
    sh=lambda pg:pg.evaluate("[Math.round(scrollY),document.documentElement.scrollHeight,innerHeight]")
    print('start',sh(tv),sh(rc))
    rc.mouse.wheel(0,900);rc.wait_for_timeout(1800);print('rc runter',sh(rc),'tv',sh(tv))
    top=lambda pg:pg.evaluate("[...$('list').children].find(e=>e.getBoundingClientRect().bottom>70).textContent.trim().slice(0,30)")
    print('oberstes rc:',top(rc),'| tv:',top(tv))
    rc.mouse.wheel(0,-3000);rc.wait_for_timeout(1800);print('rc hoch',sh(rc),'tv',sh(tv))
    br.close()
