from playwright.sync_api import sync_playwright
# Fill-Generator Level 1-3: Notenwerte, Trommeln je Viertel, Mischung, Fill ab Schlag
bad=[]
def chk(n,c):
    print(('OK  ' if c else 'FAIL'),n)
    if not c:bad.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':390,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8765/?m=dev');pg.wait_for_timeout(400)
    pg.evaluate("openGen()");pg.wait_for_timeout(200)
    print(pg.evaluate("[...document.querySelectorAll('#lv .tab')].map(t=>t.textContent).join(' | ')"))
    Q=lambda st:pg.evaluate(f"[0,1,2,3].slice({st}).map(b=>{{const e=cur.bars[1].filter(x=>(x[0]>>2)===b);return [e.length,new Set(e.map(x=>x[1])).size,e[0][1]]}})")
    def run(name,allowed,mixed,st=0,n=20):
        ok=True
        for _ in range(n):
            pg.evaluate("$('newf').click()");q=Q(st)
            ok&=all((x[0],x[1]) in allowed for x in q) and len({x[2] for x in q})==len(q)
            if mixed and len(q)>=2:ok&={x[0] for x in q}=={2,4}
        chk(name,ok)
    chk('L1 Achtel/16tel sichtbar',pg.evaluate("!$('wcr').hidden"))
    run('L1 Achtel',{(2,1)},False)
    pg.evaluate("[...document.querySelectorAll('#wch .chip')][1].click()");run('L1 16tel',{(4,1)},False)
    pg.evaluate("lvl(2)");chk('L2 ohne wch',pg.evaluate("$('wcr').hidden"));run('L2 gemischt',{(2,1),(4,1)},True)
    for s in [2,3]:
        pg.evaluate(f"[...document.querySelectorAll('#sch .chip')][{s-1}].click()");chk(f'L2 ab Schlag {s} direkt gemischt',{x[0] for x in Q(s-1)}=={2,4})
        run(f'L2 ab Schlag {s} immer gemischt',{(2,1),(4,1)},True,s-1,40)
    pg.evaluate("lvl(3)");chk('L3 ohne Fill-Vorlagen',pg.evaluate("!document.getElementById('rh')&&!document.getElementById('fch')"))
    chk('L3 Reihen',pg.evaluate("['sr','rr','flr'].every(i=>!$(i).hidden)&&$('wcr').hidden"))
    pg.evaluate("[...document.querySelectorAll('#sch .chip')][0].click()");k=pg.evaluate("JSON.stringify(cur.bars[1])");pg.evaluate("lvl(1);lvl(3)")
    chk('L3 Fill bleibt beim Levelwechsel',k==pg.evaluate("JSON.stringify(cur.bars[1])"))
    pg.evaluate("[...document.querySelectorAll('#rch .chip')][1].click()");ok=True
    for _ in range(10):pg.evaluate("$('newf').click()");ok&=pg.evaluate("[0,1,2,3].every(q=>cur.bars[1].filter(e=>e[0]>>2===q).length===4)")
    chk('L3 Nur Sechzehntel',ok)
    print('Fehler:',errs);print('FAILS',bad)
    b.close()
