from playwright.sync_api import sync_playwright
# Fill-Generator Level 6 (Akzente, ohne Groove): Singles, Doubles, Gemischt + Spitzenpegel Akzent/Ghost
bad=[]
def chk(n,c):
    print(('OK  ' if c else 'FAIL'),n)
    if not c:bad.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':430,'height':1100});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8765/?m=dev');pg.wait_for_timeout(400)
    pg.evaluate("openGen(6)");pg.wait_for_timeout(300)
    chk('Buttons',pg.evaluate("[...document.querySelectorAll('#ac6 .chip')].map(c=>c.textContent).join()")=='Singles,Doubles,Gemischt')
    for i,(mode,want) in enumerate((('sg',{1}),('db',{2}),('mx',{1,2}))):
        pg.evaluate(f"[...document.querySelectorAll('#ac6 .chip')][{i}].click()");ok=True
        for _ in range(12):
            pg.evaluate("$('newf').click()");b2=pg.evaluate("cur.bars[0]")
            ok&=len(b2)==16 and all(e[1]=='S' for e in b2)
            n=[sum(1 for e in b2 if e[0]>>2==q and e[2]) for q in range(4)];g=[sum(1 for e in b2 if e[0]>>2==q and e[3]) for q in range(4)]
            ok&=all(n[q]+g[q]==4 for q in range(4)) and (set(n)==want if mode=='mx' else set(n)<=want)
            if mode=='sg':ok&=sorted([e[0]%4 for e in b2 if e[2]])==[0,1,2,3]
        chk('Akzente '+mode,ok)
    g=pg.evaluate("""async()=>{ctx=ctx||new AudioContext();await ctx.resume();noise=noise||nz();loadKit();await new Promise(r=>setTimeout(r,1500));if(!bus)initBus();const cg=ctx.createGain.bind(ctx),cb=ctx.createBufferSource.bind(ctx);let lg,ls;ctx.createGain=()=>{lg=cg();return lg};ctx.createBufferSource=()=>{ls=cb();return ls};const out=[];
      for(const v of [1,.5*.75]){sample(ctx.currentTime+9,'S',v);out.push(+(lg.gain.value*ls.buffer.pk).toFixed(2))}ctx.createGain=cg;ctx.createBufferSource=cb;return out}""")
    chk('Akzent lauter als Ghost '+str(g),g[0]>g[1]*2)
    print('Fehler:',errs);print('FAILS',bad)
    b.close()
