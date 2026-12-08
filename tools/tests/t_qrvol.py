from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    c1=br.new_context(viewport={'width':1920,'height':1080});c2=br.new_context(viewport={'width':390,'height':800})
    tv=c1.new_page();rc=c2.new_page()
    tv.goto('http://127.0.0.1:8765/?m=tv&k=QWERTY');tv.wait_for_timeout(800)
    print('QR sichtbar',tv.evaluate("!$('tvov').hidden"),'Button hidden',tv.evaluate("$('tvok').hidden"))
    tv.keyboard.press('Enter');tv.click('#badge',force=True);print('nach Klick Badge ohne Verbindung',tv.evaluate("!$('tvov').hidden"))
    rc.goto('http://127.0.0.1:8765/?m=rc&c=QWERTY');rc.wait_for_timeout(1500)
    print('Overlay nach Verbindung',tv.evaluate("!$('tvov').hidden"))
    print('rc Slider sichtbar',rc.evaluate("!$('vol').hidden && $('vol').offsetParent!==null"))
    rc.evaluate("$('vol').value=50;$('vol').dispatchEvent(new Event('input'))");rc.wait_for_timeout(1200)
    print('TV vol',tv.evaluate("vol"))
    br.close()
