from playwright.sync_api import sync_playwright
INIT="""window.__fail=0;window.BB_RELAY=(t,on)=>{const bc=new BroadcastChannel(t);bc.onmessage=e=>on(e.data);window.__on=on;return{send:o=>{if(window.__fail>0){window.__fail--;return Promise.resolve(false)}bc.postMessage(o);return Promise.resolve(true)},close:()=>bc.close()}}"""
errs=[];bad=[]
PH="""(()=>{const r=[...document.querySelectorAll('rect[id^=ph]')].find(x=>x.style.display!=='none');return r?+r.getAttribute('x'):null})()"""
def chk(n,c):
    print(('OK  ' if c else 'FAIL'),n)
    if not c:bad.append(n)
with sync_playwright() as p:
    br=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);cx=br.new_context(viewport={'width':1920,'height':1080});pass
    tv=cx.new_page();rc=cx.new_page()
    for n,pg in(('tv',tv),('rc',rc)):
        pg.on('pageerror',lambda e,n=n:errs.append((n,str(e))));pg.on('console',lambda m,n=n:errs.append((n,m.text)) if m.type=='error' else None)
    tv.goto('http://127.0.0.1:8765/?m=tv&k=QWERTY');code=tv.inner_text('#tvov b');rc.set_viewport_size({'width':390,'height':800});rc.goto('http://127.0.0.1:8765/?m=rc&c='+code);rc.wait_for_timeout(800)
    chk('verbunden',rc.evaluate('__rc().ok') and not tv.is_visible('#tvov'))
    sh=lambda pg:pg.evaluate("document.getElementById('sheet').innerHTML.replace(/ (style|class|data-s)=\"[^\"]*\"/g,'').replace(/(id=\"ph\d+\") x=\"[^\"]*\"/g,'$1')")
    # alle Übungen
    ids=rc.evaluate("[...EX,TH1,TH0,TH].map(e=>e.id)")[::3]
    for i in ids:
        rc.evaluate("id=>{const e=[...EX,TH1,TH0,TH].find(x=>x.id===id);if(!$('home').hidden||true){open(e)}}",i);rc.wait_for_timeout(750)
        same=sh(tv)==sh(rc) and tv.inner_text('#t')==rc.inner_text('#t')
        bp=tv.inner_text('#bpm')==rc.inner_text('#bpm')
        rc.click('#play');rc.wait_for_timeout(900)
        play=tv.evaluate('playing')
        for _ in range(40):
            if tv.evaluate(PH) is not None:break
            tv.wait_for_timeout(250)
        x1=tv.evaluate(PH);tv.wait_for_timeout(700)
        x2=tv.evaluate(PH)
        rc.click('#play');rc.wait_for_timeout(800);stopped=not tv.evaluate('playing')
        chk(f'Übung {i}: x={x1}->{x2} Bild/Titel gleich={same} Tempo={bp} spielt={play} Playhead bewegt={x1!=x2} stoppt={stopped}',same and bp and play and x1!=x2 and stopped)
        rc.evaluate("goHome()");rc.wait_for_timeout(700)
    # Generator, alle Level, mehrfach würfeln
    for lvn in (1,2,3,4,4.5,5,6,7):
        rc.evaluate("openGen()");rc.wait_for_timeout(400)
        if lvn>1:rc.evaluate(f"lvl({int(lvn)})")
        if lvn==4:rc.evaluate("$('g3c').children[0].click()")
        if lvn==4.5:rc.evaluate("$('g3c').children[1].click()")
        for k in range(4):
            rc.click('#newf');rc.wait_for_timeout(700);chk(f'Gen L{lvn} #{k} identisch',sh(tv)==sh(rc))
        rc.click('#play');rc.wait_for_timeout(800);rc.click('#newf');rc.wait_for_timeout(1000)
        chk(f'Gen L{lvn}: Neuer Fill während Spielen -> TV spielt weiter + identisch',tv.evaluate('playing') and sh(tv)==sh(rc))
        rc.click('#play');rc.wait_for_timeout(700);rc.evaluate("goHome()");rc.wait_for_timeout(600)
    # Takt-Auswahl während Spielen
    rc.evaluate("open(EX.find(e=>e.id==='bd'))");rc.wait_for_timeout(600);rc.click('#play');rc.wait_for_timeout(600)
    rc.click('#bs2');rc.wait_for_timeout(900);chk('Takt antippen auf TV',tv.evaluate('sel')==2 and tv.evaluate("$('bs2').classList.contains('sel')"))
    
    for _ in range(60):
        if tv.evaluate(PH) is not None:break
        tv.wait_for_timeout(250)
    now=tv.evaluate("(()=>{const r=[...document.querySelectorAll('rect[id^=ph]')].find(x=>x.style.display!=='none');return r&&r.id})()");chk('Playhead nur im gewählten Takt '+str(now),now=='ph2')
    rc.click('#p');rc.click('#p');rc.wait_for_timeout(1000);chk('Tempo während Spielen',tv.inner_text('#bpm')==rc.inner_text('#bpm') and tv.evaluate('playing'))
    rc.click('#play');rc.evaluate("goHome()");rc.wait_for_timeout(500)
    # Metronom/Einzähler-Schalter
    rc.evaluate("open(EX[0])");rc.wait_for_timeout(500);rc.evaluate("document.getElementById('cnt').click()");rc.wait_for_timeout(900)
    chk('Einzähler-Schalter synchron',tv.evaluate("$('cnt').checked")==rc.evaluate("$('cnt').checked"))
    rc.evaluate("document.getElementById('drm').click()");rc.wait_for_timeout(900);chk('Drum-Schalter synchron',tv.evaluate("$('drm').checked")==rc.evaluate("$('drm').checked") and tv.evaluate("$('met').checked")==rc.evaluate("$('met').checked"))
    rc.evaluate("goHome()")
    # TV lokal Zurück -> rc ändert -> TV folgt
    rc.evaluate("open(EX[1])");rc.wait_for_timeout(700);tv.keyboard.press('Escape');tv.wait_for_timeout(400);chk('TV lokal zurück',tv.is_visible('#home'))
    rc.click('#play');rc.wait_for_timeout(1000);chk('TV folgt wieder nach rc-Aktion',tv.is_visible('#ex') and tv.evaluate('playing'))
    rc.click('#play');rc.evaluate("goHome()");rc.wait_for_timeout(500)
    # History: nach rc home -> TV Back-Verhalten
    hl=tv.evaluate('history.length');rc.evaluate("open(EX[2])");rc.wait_for_timeout(600);rc.evaluate("goHome()");rc.wait_for_timeout(600)
    rc.evaluate("open(EX[2])");rc.wait_for_timeout(600);chk('TV-Verlauf wächst nicht unbegrenzt',tv.evaluate('history.length')-hl<=3)
    rc.evaluate("goHome()")
    # TV-Neustart
    rc.evaluate("open(EX[4])");rc.wait_for_timeout(700);tv.goto('http://127.0.0.1:8765/?m=tv&k=QWERTY');tv.wait_for_timeout(1500);rc.click('#p');rc.wait_for_timeout(1000)
    chk('TV-Neustart: rc steuert wieder, Overlay weg',(not tv.is_visible('#tvov')) and tv.inner_text('#t')==rc.inner_text('#t'))
    # Modus wechseln
    rc.evaluate("goHome()");rc.click('#modes .chip:nth-child(1)');rc.wait_for_timeout(500);chk('Modus-Wechsel zu Handy',rc.evaluate("document.body.className")=='dev' and not rc.is_visible('#rcst'))
    print('Fehler/Konsole:',errs);print('FAILS',bad)
