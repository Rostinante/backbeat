from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':430,'height':1100});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/art.html');pg.wait_for_timeout(400)
    pg.evaluate("openGen();lvl(6)");pg.wait_for_timeout(300)
    print(pg.evaluate("[...document.querySelectorAll('#lv .tab')].map(t=>t.textContent).slice(-2).join(' | ')"),pg.evaluate("[...document.querySelectorAll('#ac6 .chip')].map(c=>c.textContent+':'+c.getAttribute('aria-pressed')).join(' ')"))
    for mode,n in(('sg',1),('db',2)):
        seenp=set()
        if mode=='db':pg.evaluate("[...document.querySelectorAll('#ac6 .chip')][1].click()")
        for _ in range(10):
            pg.evaluate("$('newf').click()")
            b2=pg.evaluate("cur.bars[1]");assert len(b2)==16 and all(e[1]=='S' for e in b2)
            for q in range(4):
                acc=[e[0]%4 for e in b2 if e[0]>>2==q and e[2]];gh=[e for e in b2 if e[0]>>2==q and e[3]]
                assert len(acc)==n and len(gh)==4-n,(mode,acc,gh)
            pos=[[e[0]%4 for e in b2 if e[0]>>2==q and e[2]][0] for q in range(4)]
            if mode=='sg':assert sorted(pos)==[0,1,2,3],pos
            else:
                pr=tuple(tuple(sorted(e[0]%4 for e in b2 if e[0]>>2==q and e[2])) for q in range(4));assert len(set(pr))==4,pr;seenp|=set(pr)
        print(mode,'ok',sorted(seenp) if mode=='db' else '',pg.evaluate("$('fd').textContent"))
    pg.screenshot(path='/home/claude/work/acc.png',full_page=True)
    # Wiedergabe: Ghost- und Akzent-Lautstaerke
    g=pg.evaluate("""async()=>{ctx=ctx||new AudioContext();await ctx.resume();noise=noise||nz();loadKit();await new Promise(r=>setTimeout(r,1500));initBus();const cg=ctx.createGain.bind(ctx);let last;ctx.createGain=()=>{last=cg();return last};const out=[];
      for(const v of [1,.5*.75]){sample(ctx.currentTime+9,'S',v);out.push(+last.gain.value.toFixed(2))}return out}""")
    print('Snare gain accent vs ghost',g,errs)
    b.close()
