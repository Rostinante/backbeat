from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':390,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/art.html');pg.wait_for_timeout(500)
    print(pg.evaluate("[...document.querySelectorAll('#list > *')].map(e=>(e.querySelector('h2')?.textContent||e.textContent.slice(0,20))+': '+[...e.querySelectorAll('.item b')].map(x=>x.textContent).join(' | ')).join('\\n')"))
    pg.screenshot(path='/home/claude/work/home2.png',full_page=True)
    for vw,vh,n in((390,900,'ph'),(1440,800,'pc')):
        pg.set_viewport_size({'width':vw,'height':vh});pg.evaluate("goHome()");pg.evaluate("open(EX.find(e=>e.id==='koord'))");pg.wait_for_timeout(500)
        sh=lambda:pg.evaluate("(()=>{const s=document.getElementById('sheet');return [Math.round(s.scrollTop),s.scrollHeight,s.clientHeight,s.className,Math.round(s.getBoundingClientRect().bottom+scrollY),innerHeight]})()")
        print(n,'idle',sh(),errs);pg.screenshot(path=f'/home/claude/work/sc_{n}_0.png')
        pg.evaluate("document.getElementById('sheet').scrollTo({top:9999,behavior:'auto'})");pg.wait_for_timeout(200);print(n,'user scrolled',sh())
        pg.evaluate("$('cnt').checked=false;bpm=240;start()");seen=[]
        for _ in range(30):
            pg.wait_for_timeout(450);x=pg.evaluate("Math.round(document.getElementById('sheet').scrollTop)")
            if not seen or seen[-1]!=x:seen.append(x)
        print(n,'playing scrollTop',seen[:14]);pg.screenshot(path=f'/home/claude/work/sc_{n}_1.png')
        pg.evaluate("stop()");pg.wait_for_timeout(300);pg.evaluate("document.getElementById('sheet').scrollTo({top:0,behavior:'auto'})");print(n,'stopped',sh())
    b.close()
