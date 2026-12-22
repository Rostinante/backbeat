from playwright.sync_api import sync_playwright
# Prueft die Fixes vom 2026-12-10: Levels, Einfach-Modus, Pyramide, Fill-Generator-Optionen
bad=[]
def chk(n,c):
    print(('OK  ' if c else 'FAIL'),n)
    if not c:bad.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':430,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8765/?m=dev');pg.wait_for_timeout(500)
    secs=pg.evaluate("[...document.querySelectorAll('#list .lvl')].map(s=>[s.querySelector('h2').textContent,[...s.querySelectorAll('.item b')].map(x=>x.textContent)])")
    for s in secs:print(' ',s)
    chk('Level 3 Viertel+16tel',secs[2][1][:3]==['Sechzehntel zählen','Viertel-Rhythmus','Sechzehntel-Rhythmus'])
    chk('Empfehlungen (ohne Level-Bezeichnung)',secs[0][1][-1]=='Ganzer Takt' and secs[1][1][-1]=='Achtel + 16tel' and secs[2][1][-2:]==['16tel Fill-ins','3er-Gruppen (3-3-3-3-4; Rll, RLK)'])
    allt=' '.join(x for s in secs for x in s[1])
    chk('Unsortierte entfernt',not any(t in allt for t in ['Sechzehntel auf der Snare','Hi-Hat auf Sechzehnteln','Four on the Floor','Funk-Groove','Foot Burner']))
    # Einfach-Modus
    pg.evaluate("$('met').checked=true;$('cnt').checked=false")
    for id in ['wechsel','rock','koord','grund','theorie0']:
        pg.evaluate(f"open(ALLX.find(e=>e.id==='{id}'))")
        chk('einfach '+id,pg.evaluate("$('opts').hidden&&!$('tk')&&$('cnt').checked&&!$('met').checked&&!$('play').hidden&&!!$('m').offsetParent"))
    pg.evaluate("open(ALLX.find(e=>e.id==='viertel'))")
    chk('normal danach wiederhergestellt',pg.evaluate("!$('opts').hidden&&$('met').checked&&!$('cnt').checked"))
    chk('Geschafft-Haken im Kopf',pg.evaluate("!!$('dn').closest('.hd')&&!!document.querySelector('label.dk').offsetParent"))
    chk('Lautstärke versteckt',pg.evaluate("$('vol').offsetParent===null"))
    box=pg.locator('#drml').bounding_box();pg.mouse.move(box['x']+20,box['y']+10);pg.mouse.down();pg.wait_for_timeout(700);pg.mouse.up();pg.wait_for_timeout(100)
    chk('Long-Press zeigt Lautstärke, Schlagzeug bleibt an',pg.evaluate("$('vol').offsetParent!==null&&$('drm').checked"))
    pg.click('#drml');chk('kurzer Klick schaltet Schlagzeug',pg.evaluate("!$('drm').checked"));pg.click('#drml')
    # Pyramide
    pg.evaluate("open(ALLX.find(e=>e.id==='koord'))")
    chk('Ansicht-Wahl sichtbar',pg.evaluate("!$('vw').hidden&&$('vw').children.length===2"))
    pg.evaluate("$('vw').children[1].click()");pg.wait_for_timeout(200)
    t=pg.evaluate("[...document.querySelectorAll('#sheet svg')].slice(0,5).map(s=>[...s.querySelectorAll('text')].map(x=>x.textContent).join(' '))")
    for x in t:print('  ',x)
    chk('Pyramide 8x Floor Tom',t[0].startswith('1 8× Floor Tom'))
    pg.click('#play');pg.wait_for_timeout(5500);chk('Playhead in Pyramide',pg.evaluate("[...document.querySelectorAll('rect[id^=ph]')].some(r=>r.style.display!=='none')"));pg.click('#play')
    pg.screenshot(path='C:/Users/franz/AppData/Local/Temp/claude/s/309124250392/scratchpad/pyr.png')
    pg.evaluate("open(ALLX.find(e=>e.id==='viertel'))");chk('Ansicht-Wahl weg',pg.evaluate("$('vw').hidden"))
    # Fill-Generator
    pg.evaluate("goHome()");pg.click('.item.rec');pg.wait_for_timeout(200)
    chk('Empfehlung öffnet FG L1',pg.evaluate("lv===1&&!$('gen').hidden"))
    print('  Tabs:',pg.evaluate("[...document.querySelectorAll('#lv .tab')].map(t=>t.textContent).join(' | ')"))
    pg.evaluate("lvl(2)");chk('L2 Reihen',pg.evaluate("!$('ocr').hidden&&!$('sr').hidden&&$('rr').hidden"))
    pg.evaluate("[...document.querySelectorAll('#och .chip')][1].click()")
    for s in [1,2,3,4]:
        pg.evaluate(f"[...document.querySelectorAll('#sch .chip')][{s-1}].click()")
        for _ in range(3):
            pg.evaluate("$('newf').click()")
            d=pg.evaluate("[0,1,2,3].map(q=>[...new Set(cur.bars[1].filter(e=>e[0]>>2===q).map(e=>e[1]))].join(''))")[s-1:]
            exp=list('Shmf'[:5-s])
            if d!=exp:break
        chk(f'Uhrzeigersinn ab Schlag {s}',d==exp)
    pg.evaluate("lvl(3)");chk('L3 ohne Nur Snare',pg.evaluate("!document.body.textContent.includes('Nur Snare')||!$('gen').textContent.includes('Nur Snare')"))
    pg.evaluate("lvl(6)");chk('Akzente 3 Buttons',pg.evaluate("[...document.querySelectorAll('#ac6 .chip')].map(c=>c.textContent).join()")=='Singles,Doubles,Gemischt')
    pg.evaluate("[...document.querySelectorAll('#ac6 .chip')][2].click()")
    ok=True
    for _ in range(10):
        pg.evaluate("$('newf').click()");n=pg.evaluate("[0,1,2,3].map(q=>cur.bars[0].filter(e=>e[0]>>2===q&&e[2]).length)");ok&=set(n)=={1,2}
    chk('Akzente gemischt',ok)
    pg.evaluate("lvl(5)");chk('Bassdrum 3 Buttons',pg.evaluate("!$('bdr').hidden&&[...document.querySelectorAll('#bd5 .chip')].map(c=>c.textContent).join()")=='Singles,Doubles,Gemischt')
    for i,want in enumerate([{1},{2},{1,2}]):
        pg.evaluate(f"[...document.querySelectorAll('#bd5 .chip')][{i}].click()");ok=True
        for _ in range(8):
            pg.evaluate("$('newf').click()");n=pg.evaluate("[0,1,2,3].map(q=>cur.bars[1].filter(e=>e[0]>>2===q&&e[1]==='K').length)");ok&=set(n)==want
        chk('Bassdrum '+str(want),ok)
    pg.evaluate("lvl(4);$('g3c').children[0].click()");chk('L4 nur Gruppe + Ansicht',pg.evaluate("!$('gr3').hidden&&!$('vwr').hidden&&!document.getElementById('lch')&&!document.getElementById('ach')"))
    pg.evaluate("[...document.querySelectorAll('#gch .chip')][1].click()")
    g=pg.evaluate("cur.bars[1].filter(e=>e[0]<12).map(e=>e[1])");chk('RLK ohne Split',all(g[i]==g[i+1] and g[i+2]=='K' for i in range(0,12,3)) and len({g[i] for i in range(0,12,3)})==4)
    chk('3-3-3-3-4 sichtbar',pg.evaluate("[...document.querySelectorAll('#sheet text')].filter(t=>t.textContent==='3').length>=4"))
    pg.evaluate("$('vw4').children[1].click()");pg.wait_for_timeout(200)
    chk('Einsteiger-Ansicht Kürzel',pg.evaluate("cur.bars[1].g3v===1&&[...document.querySelectorAll('#sheet text')].some(t=>/^(HT|FT|LT|SN|HH)$/.test(t.textContent))"))
    pg.screenshot(path='C:/Users/franz/AppData/Local/Temp/claude/s/309124250392/scratchpad/g3.png',full_page=True)
    pg.evaluate("[...document.querySelectorAll('#gch .chip')][0].click()")
    pg.screenshot(path='C:/Users/franz/AppData/Local/Temp/claude/s/309124250392/scratchpad/g3r.png',full_page=True)
    pg.evaluate("goHome()");pg.screenshot(path='C:/Users/franz/AppData/Local/Temp/claude/s/309124250392/scratchpad/home.png',full_page=True)
    print('Fehler:',errs);print('FAILS',bad)
    b.close()
