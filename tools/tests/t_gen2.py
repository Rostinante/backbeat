from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':390,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/art.html');pg.wait_for_timeout(400)
    pg.evaluate("openGen()");pg.wait_for_timeout(300)
    print(pg.evaluate("[...document.querySelectorAll('#lv .tab')].map(t=>t.textContent).join(' | ')"))
    Q=lambda:pg.evaluate("[0,1,2,3].map(b=>{const e=cur.bars[1].filter(x=>(x[0]>>2)===b);return [e.length,new Set(e.map(x=>x[1])).size,e[0][1]]})")
    def chk(name,allowed,mixed):
        seen=set()
        for _ in range(15):
            pg.evaluate("$('newf').click()");q=Q();assert all((x[0],x[1]) in allowed for x in q),(name,q);assert len({x[2] for x in q})==4,(name,'Trommeln nicht je Viertel verschieden',q)
            if mixed:assert {x[0] for x in q}=={2,4},q
            seen.add(str(q))
        print(name,'ok',len(seen),'verschiedene')
    pg.evaluate("lvl(1)");print('L1 chips',pg.evaluate("[...document.querySelectorAll('#wch .chip')].map(c=>c.textContent+':'+c.getAttribute('aria-pressed')).join(' ')"),'sichtbar',pg.evaluate("!$('wch').hidden"))
    chk('L1 Achtel',{(2,1)},False)
    pg.evaluate("[...document.querySelectorAll('#wch .chip')][1].click()");pg.wait_for_timeout(200);print('Reiter:',pg.evaluate("[...document.querySelectorAll('#wch .chip')].map(c=>c.getAttribute('aria-pressed')).join()"))
    chk('L1 16tel',{(4,1)},False)
    pg.screenshot(path='/home/claude/work/g1s.png')
    pg.evaluate("lvl(2)");pg.wait_for_timeout(200);print('L2 wch hidden',pg.evaluate("$('wch').hidden"));chk('L2 gemischt',{(2,1),(4,1)},True)
    pg.evaluate("lvl(3)");pg.wait_for_timeout(200);print('L3 rows',pg.evaluate("['rh','sr','rr','dr2','wch'].filter(i=>!$(i).hidden).join()"),pg.evaluate("$('fd').textContent.slice(0,60)"))
    pg.evaluate("lvl(4)");print('L4',pg.evaluate("['lr','gr3','ar3'].filter(i=>!$(i).hidden).join()"));pg.evaluate("lvl(5)");print('L5',pg.evaluate("$('fd').textContent.slice(0,40)"),errs)
    b.close()
