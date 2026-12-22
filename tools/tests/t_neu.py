from playwright.sync_api import sync_playwright
import json,sys
# Prueft die Aenderungen vom 2026-12-22: FG-Akzente ohne Groove (1-4 Takte), FG-Optionen kompakt,
# 16tel-Fill ueber 2 Takte, Vollbild (Hoch/Quer), Empfehlungen ohne Level, Level 4 Grooves
SP=sys.argv[1] if len(sys.argv)>1 else None
bad=[]
def chk(n,c):
    print(('OK  ' if c else 'FAIL'),n)
    if not c:bad.append(n)
def shot(pg,n,full=False):
    if SP:pg.screenshot(path=SP+'/'+n+'.png',full_page=full)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':390,'height':844});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' and '404' not in m.text else None)
    pg.add_init_script('Element.prototype.requestFullscreen=null;Element.prototype.webkitRequestFullscreen=null')  # headless: echtes Vollbild blockiert Fenstergroesse
    pg.goto('http://localhost:8765/?m=dev');pg.wait_for_timeout(500)
    secs=pg.evaluate("[...document.querySelectorAll('#list .lvl')].map(s=>[s.querySelector('small').textContent,s.querySelector('h2').textContent,[...s.querySelectorAll('.item b')].map(x=>x.textContent)])")
    for s in secs:print(' ',s)
    recs=pg.evaluate("[...document.querySelectorAll('.item.rec b')].map(x=>x.textContent)")
    chk('Empfehlungen ohne Level-Bezeichnung '+str(recs),recs==['Ganzer Takt','Achtel + 16tel','16tel Fill-ins','3er-Gruppen (3-3-3-3-4; Rll, RLK)'])
    chk('Level 4 Grooves',secs[3][0]=='Level 4' and secs[3][2]==['Halftime-Groove','Fast-Rock-Groove','Rock-Rhythmus (Nirvana-inspiriert)'])
    chk('Weitere Übungen ohne Halftime, Nirvana-Original bleibt',secs[4][0]=='Zum Sortieren' and 'Halftime-Groove' not in secs[4][2] and 'Rock-Rhythmus (Nirvana-Variation)' in secs[4][2])
    h=pg.evaluate("ALLX.find(e=>e.id==='half').bars")
    chk('Halftime: Snare immer nur auf 3, >=8 Takte, Bassdrum verschieden',len(h)>=8 and all(sorted(e[0] for e in x if e[1]=='S')==[8] for x in h) and len({json.dumps(sorted(e[0] for e in x if e[1]=='K')) for x in h})==len(h) and all(not any(e[1]=='K' and e[0]==8 for e in x) for x in h))
    n2=pg.evaluate("ALLX.find(e=>e.id==='nirv2').bars")
    ni=pg.evaluate("ALLX.find(e=>e.id==='nirvana').bars[1]")
    chk('Nirvana nur Takt 2',len(n2)==1 and sorted(map(json.dumps,n2[0]))==sorted(map(json.dumps,ni)))
    fr=pg.evaluate("ALLX.find(e=>e.id==='fastrock').bars.map(b=>['H','S','K'].map(k=>b.filter(e=>e[1]===k).map(e=>e[0]).sort((x,y)=>x-y)))")
    chk('Fast-Rock wie Rhytmen_03 '+str(fr),fr==[[[0,4,8,12],[0,4,8,12],[2,6,10,14]],[[0,6,12],[0,6,12],[2,4,8,10,14]]])
    # FG Akzente
    pg.evaluate("openGen(6)");pg.wait_for_timeout(200)
    chk('Akzente: kein Groove, 1 Takt',pg.evaluate("cur.bars.length===1&&cur.bars[0].every(e=>e[1]==='S')&&document.querySelectorAll('#sheet>svg').length===1"))
    chk('Akzente: Takte-Auswahl 1-4 sichtbar',pg.evaluate("!$('anr').hidden&&[...document.querySelectorAll('#acn .chip')].map(c=>c.textContent).join()==='1,2,3,4'"))
    for mode in range(3):
        pg.evaluate(f"document.querySelectorAll('#ac6 .chip')[{mode}].click()")
        for n in (4,2,3,1,4):
            pg.evaluate(f"document.querySelectorAll('#acn .chip')[{n-1}].click()")
            ok=True
            for _ in range(5):
                pg.evaluate("$('newf').click()")
                r=pg.evaluate("(()=>{const P=cur.bars.map(b=>JSON.stringify(b.filter(e=>e[2]).map(e=>e[0])));return{n:cur.bars.length,u:new Set(P).size,svg:document.querySelectorAll('#sheet>svg').length,g:cur.bars.some(b=>b.some(e=>e[1]!=='S')),cnt:cur.bars.map(b=>[0,1,2,3].map(q=>b.filter(e=>e[0]>>2===q&&e[2]).length))}})()")
                want={0:{1},1:{2},2:{1,2}}[mode]
                ok&=r['n']==n and r['u']==n and r['svg']==n and not r['g'] and all(set(c)<=want for c in r['cnt']) and (mode<2 or all(set(c)=={1,2} for c in r['cnt']))
            chk(f'Akzente Modus {mode} {n} Takte alle verschieden',ok)
    pg.evaluate("document.querySelectorAll('#acn .chip')[1].click()");keep=pg.evaluate("JSON.stringify(cur.bars[0])")
    pg.evaluate("document.querySelectorAll('#acn .chip')[3].click()");chk('Takte erhöhen behält Takt 1',pg.evaluate("JSON.stringify(cur.bars[0])")==keep)
    chk('Akzente: kein gelber Fill-Bereich',pg.evaluate("![...document.querySelectorAll('#sheet rect')].some(r=>r.getAttribute('fill')==='#ffc400')"))
    pg.click('#play');pg.wait_for_timeout(3600*2)
    chk('Akzente 4 Takte spielen bis Takt 2',pg.evaluate("ui._b")>=1 and pg.evaluate("playing"));pg.click('#play')
    shot(pg,'acc4',True)
    # Kompakt: Optionen und Neuer-Fill-Button nah beieinander
    for L in (1,2,3,4,4.5,5,6,7):
        pg.evaluate(f"lvl({int(L)});if({L}===4)$('g3c').children[0].click();if({L}===4.5)$('s3c').children[1].click()");pg.wait_for_timeout(100)
        g=pg.evaluate("(()=>{const a=$('gen').getBoundingClientRect(),f=$('newf').getBoundingClientRect(),p=$('play').getBoundingClientRect();return{gen:a.height,gap:f.top-a.bottom,row:Math.abs(f.top-p.top),vis:!!$('newf').offsetParent}})()")
        chk(f'L{L} kompakt: Panel {g["gen"]:.0f}px, Neuer Fill neben Start',g['vis'] and g['row']<2 and g['gen']<330 and g['gap']<40)
        shot(pg,f'gen{L}')
    # 16tel Fill 2 Takte
    pg.evaluate("lvl(3)");chk('L3 Fill-Länge sichtbar',pg.evaluate("!$('flr').hidden&&[...document.querySelectorAll('#flc .chip')].map(c=>c.textContent).join()==='1 Takt,2 Takte'"))
    pg.evaluate("document.querySelectorAll('#flc .chip')[1].click()")
    for sbn in (1,3):
        pg.evaluate(f"document.querySelectorAll('#sch .chip')[{sbn-1}].click()")
        for s16 in (0,1):
            pg.evaluate(f"document.querySelectorAll('#rch .chip')[{s16}].click()")
            ok=True
            for _ in range(6):
                pg.evaluate("$('newf').click()")
                r=pg.evaluate("({n:cur.bars.length,svg:document.querySelectorAll('#sheet>svg').length,g2:cur.bars[1].filter(e=>e[0]<"+str((sbn-1)*4)+").every(e=>'HSKC'.includes(e[1])),f3:cur.bars[2].length>=8&&cur.bars[2].every(e=>'Shfm H'.includes(e[1])),d:JSON.stringify(cur.bars[1].filter(e=>e[0]>="+str((sbn-1)*4)+").map(e=>[e[0]&3,e[1]]))!==JSON.stringify(cur.bars[2].map(e=>[e[0]&3,e[1]])),hl:[...document.querySelectorAll('#sheet>svg')].map(s=>!!s.querySelector('rect[fill=\"#ffc400\"]'))})")
                ok&=r['n']==3 and r['svg']==3 and r['g2'] and r['f3'] and r['hl']==[False,True,True]
            chk(f'L3 2 Takte ab Schlag {sbn} nur16={s16}',ok)
    shot(pg,'l3_2takte',True)
    pg.evaluate("document.querySelectorAll('#flc .chip')[0].click()");chk('L3 zurück auf 1 Takt',pg.evaluate("cur.bars.length")==2)
    pg.evaluate("document.querySelectorAll('#flc .chip')[1].click()")
    pg.click('#play');pg.wait_for_timeout(int(60/80*4*1000*3.4))
    chk('L3 spielt Takt 3',pg.evaluate("ui._b")==2);pg.click('#play')
    # Levelwechsel von Akzente (1 Takt) zu anderen Levels ohne Fehler
    pg.evaluate("lvl(6)");pg.evaluate("document.querySelectorAll('#acn .chip')[0].click()")
    for L in (1,2,3,4,5,6,7,4,3,1):pg.evaluate(f"lvl({L})")
    chk('Levelwechsel ohne Fehler',not errs)
    # L4 Ansicht im Panel
    pg.evaluate("lvl(4);$('g3c').children[0].click()");chk('L4 Ansicht im FG-Panel',pg.evaluate("!$('vwr').hidden&&$('vw4').children.length===2&&$('vw').hidden"))
    pg.evaluate("$('vw4').children[1].click()");chk('L4 Einsteiger-Ansicht',pg.evaluate("cur.bars[1].g3v===1"))
    pg.evaluate("$('vw4').children[0].click()")
    # Takt antippen statt Taktauswahl
    pg.set_viewport_size({'width':390,'height':844})
    chk('Taktauswahl-Kasten entfernt',pg.evaluate("!$('tk')&&!$('chips')"))
    for setup,name in (("open(ALLX.find(e=>e.id==='half'))",'Übung'),("open(ALLX.find(e=>e.id==='rock'))",'Einfach-Übung 1 Takt'),("open(ALLX.find(e=>e.id==='wechsel'))",'Einfach-Übung'),("openGen(3);document.querySelectorAll('#flc .chip')[1].click()",'FG 16tel'),("openGen(6);document.querySelectorAll('#acn .chip')[3].click()",'FG Akzente')):
        pg.evaluate(setup);pg.wait_for_timeout(300);n=pg.evaluate("cur.bars.length")
        if n<2:
            pg.click('#bs0');chk(name+': 1 Takt, Antippen ohne Wirkung',pg.evaluate("sel===null&&$('selx').hidden"));continue
        pg.click('#bs1');r=pg.evaluate("({sel,x:$('selx').textContent,vis:!$('selx').hidden,cls:$('bs1').classList.contains('sel'),dim:getComputedStyle($('bs0')).opacity})")
        chk(name+': Takt 2 antippen wählt ihn '+str(r),r['sel']==1 and r['vis'] and r['x']=='Nur Takt 2 ✕' and r['cls'] and float(r['dim'])<1)
        pg.click('#play');pg.wait_for_timeout(int(60000/pg.evaluate('bpm')*4*2.4))
        chk(name+': spielt nur Takt 2',pg.evaluate("ui._b")==1 and pg.evaluate("[...document.querySelectorAll('rect[id^=ph]')].filter(r=>r.style.display!=='none').map(r=>r.id).join()")=='ph1')
        pg.click('#bs0');pg.wait_for_timeout(300);chk(name+': beim Spielen auf Takt 1 wechseln',pg.evaluate("sel===0&&idx===0"))
        pg.click('#bs0');chk(name+': nochmal antippen = alle Takte',pg.evaluate("sel===null&&$('selx').hidden&&!document.querySelector('#sheet svg.sel')"))
        pg.click('#bs1');pg.click('#selx');chk(name+': ✕ = alle Takte',pg.evaluate("sel===null"))
        pg.click('#play')
    pg.evaluate("open(ALLX.find(e=>e.id==='koord'))");pg.evaluate("$('vw').children[1].click()");pg.wait_for_timeout(200);pg.click('#bs3');chk('Pyramide: Takt antippen',pg.evaluate("sel===3"));pg.evaluate("$('vw').children[0].click()")
    chk('Auswahl bleibt nach Ansichtswechsel markiert',pg.evaluate("$('bs3').classList.contains('sel')"))
    pg.evaluate("open(ALLX.find(e=>e.id==='koord'))");pg.click('#bs2');pg.click('#fsbtn');pg.wait_for_timeout(300);pg.click('#bs5');chk('Vollbild: Takt antippen',pg.evaluate("sel===5"));pg.click('#fsx')
    chk('Halftime ohne 16tel-Takte',pg.evaluate("ALLX.find(e=>e.id==='half').bars.length===8&&ALLX.find(e=>e.id==='half').bars.every(b=>b.every(e=>e[0]%2===0))"))
    # Vollbild Hochformat / Querformat
    def fs_case(name,w,h,setup,bars_expect=None):
        pg.set_viewport_size({'width':w,'height':h});pg.evaluate(setup);pg.wait_for_timeout(300)
        chk(name+': Vollbild-Knopf sichtbar',pg.evaluate("!!$('fsbtn').offsetParent"))
        pg.click('#fsbtn');pg.wait_for_timeout(500)
        r=pg.evaluate("(()=>{const sh=$('sheet'),r=sh.getBoundingClientRect(),sv=[...sh.querySelectorAll(':scope>svg')],vis=sv.filter(v=>{const b=v.getBoundingClientRect();return b.top>=r.top-1&&b.bottom<=r.bottom+1&&b.width>0}).length;const ov=sv.some((v,i)=>i+1<sv.length&&sh._fc===1&&v.getBoundingClientRect().bottom>sv[i+1].getBoundingClientRect().top+1);return{ov,fs:document.body.classList.contains('fs'),full:Math.round(r.width)===innerWidth&&Math.round(r.height)===innerHeight,others:['tp','gen','t','back'].every(i=>!$(i).offsetParent),ctl:!!$('fsp').offsetParent,vis,n:sv.length,w:sv[0].getBoundingClientRect().width,cols:sh._fc,all:sh._fa}})()")
        print('   ',name,r)
        chk(name+': nur Noten im Vollbild, ohne Überlappung',not r['ov'] and r['fs'] and r['full'] and r['others'] and r['ctl'] and r['vis']>=1 and r['w']>=min(w-40,300) or (r['all'] and r['vis']==r['n']))
        shot(pg,'fs_'+name)
        pg.click('#fsp');pg.wait_for_timeout(int(60000/pg.evaluate('bpm')*4*2.5))
        chk(name+': spielt im Vollbild, Playhead sichtbar',pg.evaluate("playing&&[...document.querySelectorAll('rect[id^=ph]')].some(r=>{if(r.style.display==='none')return false;const b=r.getBoundingClientRect(),s=$('sheet').getBoundingClientRect();return b.top>=s.top-2&&b.bottom<=s.bottom+2})"))
        shot(pg,'fs_'+name+'_play')
        pg.click('#fsp');pg.click('#fsx');pg.wait_for_timeout(400)
        chk(name+': Vollbild beendet',pg.evaluate("!document.body.classList.contains('fs')&&!!$('tp').offsetParent&&$('fsc').hidden&&!$('ex').hidden"))
    fs_case('koord_hoch',390,844,"open(ALLX.find(e=>e.id==='koord'))")
    fs_case('koord_quer',844,390,"open(ALLX.find(e=>e.id==='koord'))")
    fs_case('half_quer',844,390,"open(ALLX.find(e=>e.id==='half'))")
    fs_case('rock_hoch',390,844,"open(ALLX.find(e=>e.id==='rock'))")
    fs_case('fg3_quer',844,390,"openGen(3);document.querySelectorAll('#flc .chip')[1].click()")
    fs_case('acc_hoch',390,844,"openGen(6);document.querySelectorAll('#acn .chip')[3].click()")
    fs_case('tablet_quer',1180,820,"open(ALLX.find(e=>e.id==='bd'))")
    fs_case('tablet_hoch',820,1180,"open(ALLX.find(e=>e.id==='bd'))")
    # Drehen im Vollbild
    pg.set_viewport_size({'width':390,'height':844});pg.evaluate("open(ALLX.find(e=>e.id==='koord'))");pg.click('#fsbtn');pg.wait_for_timeout(300)
    c1=pg.evaluate("$('sheet')._fc");pg.set_viewport_size({'width':844,'height':390});pg.wait_for_timeout(400);c2=pg.evaluate("$('sheet')._fc")
    chk(f'Drehen passt Raster an ({c1}->{c2})',c1==1 and c2==2)
    pg.keyboard.press('Escape');pg.wait_for_timeout(300);chk('Escape beendet Vollbild, bleibt in Übung',pg.evaluate("!FS&&!$('ex').hidden"))
    pg.click('#fsbtn');pg.wait_for_timeout(300);pg.go_back();pg.wait_for_timeout(400)
    chk('Zurück-Geste beendet nur Vollbild',pg.evaluate("!FS&&!$('ex').hidden"))
    pg.click('#back');pg.wait_for_timeout(300);chk('danach Zurück zur Startseite',pg.evaluate("!$('home').hidden"))
    print('Fehler:',errs);print('FAILS',bad)
    b.close()
