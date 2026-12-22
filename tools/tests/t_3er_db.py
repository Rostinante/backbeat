from playwright.sync_api import sync_playwright
import sys
# FG Level 4 (3er-Gruppen: Stufen-Auswahl Einsteiger/Fortgeschritten/Profi, 3-3-2) und Level 7 (Double-Bass)
SP=sys.argv[1] if len(sys.argv)>1 else None
bad=[]
def chk(n,c):
    print(('OK  ' if c else 'FAIL'),n)
    if not c:bad.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':390,'height':844});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8765/?m=dev');pg.wait_for_timeout(400)
    chk('Empfehlung umbenannt',pg.evaluate("[...document.querySelectorAll('.item.rec b')].some(x=>x.textContent==='3er-Gruppen (3-3-3-3-4; Rll, RLK)')"))
    pg.click("text=3er-Gruppen (3-3-3-3-4; Rll, RLK)");pg.wait_for_timeout(200)
    r=pg.evaluate("({lv,ch:!$('g3c').hidden,items:[...$('g3c').children].map(b=>[b.querySelector('b').textContent,b.disabled]),tp:$('tp').hidden,sh:$('sheet').hidden,rows:['s3r','gr3','vwr','sc3r','ln3r'].every(k=>$(k).hidden)})")
    chk('Empfehlung öffnet Stufen-Auswahl '+str(r),r['lv']==4 and r['ch'] and r['items']==[['Einsteiger',False],['Fortgeschritten',False],['Profi',True]] and r['tp'] and r['sh'] and r['rows'])
    if SP:pg.screenshot(path=SP+'/l4_auswahl.png')
    pg.click("#g3c >> text=Profi",force=True);chk('Profi nicht wählbar',pg.evaluate("st3===null&&!$('g3c').hidden"))
    pg.click("#g3c >> text=Einsteiger");pg.wait_for_timeout(200)
    r=pg.evaluate("({st3,ch:$('g3c').hidden,g:cur.bars[1].g3.map(x=>x[1]).join(''),tp:!$('tp').hidden,rows:['s3r','gr3','vwr'].every(k=>!$(k).hidden)&&['sc3r','ln3r'].every(k=>$(k).hidden)})")
    chk('Einsteiger wie bisher (3-3-3-3-4) '+str(r),r['st3']=='E' and r['ch'] and r['g']=='33334' and r['tp'] and r['rows'])
    chk('Profi-Chip deaktiviert',pg.evaluate("$('s3c').children[2].disabled&&$('s3c').children[2].textContent==='Profi (folgt)'"))
    pg.evaluate("$('s3c').children[1].click()");pg.wait_for_timeout(200)
    chk('Fortgeschritten: Schema + Fill-Länge sichtbar',pg.evaluate("st3==='F'&&['sc3r','ln3r','gr3','vwr','s3r'].every(k=>!$(k).hidden)"))
    exp={('a','w'):['332332'],('b','w'):['233233'],('m','w'):['332233','233332'],('a','h'):['332'],('b','h'):['233'],('m','h'):['332','233']}
    for g,gi in (('R',0),('K',1)):
        pg.evaluate(f"$('gch').children[{gi}].click()")
        for si,sc in enumerate('abm'):
            pg.evaluate(f"$('sc3c').children[{si}].click()")
            for li,ln in enumerate('hw'):
                pg.evaluate(f"$('ln3c').children[{li}].click()");ok=True;seen=set()
                for _ in range(10):
                    pg.evaluate("$('newf').click()")
                    r=pg.evaluate("(()=>{const b=cur.bars[1],G=b.g3,p0=G[0][0],grv=b.filter(e=>e[0]<p0),fill=b.filter(e=>e[0]>=p0);let okg=true,prev=null;G.forEach(([s,n])=>{const e=fill.filter(x=>x[0]>=s&&x[0]<s+n).sort((x,y)=>x[0]-y[0]);const d=e[0][1];if(d===prev)okg=false;prev=d;if(g3==='R'){okg&=e.length===n&&e[0][2]===1&&e.slice(1).every(x=>x[1]==='S'&&x[3]===1)}else{okg&=e[1][1]===d&&(n===3?e.length===3&&e[2][1]==='K':e.length===2)}});return{p0,pat:G.map(x=>x[1]).join(''),okg,end:G[G.length-1][0]+G[G.length-1][1],grv:grv.every(e=>'HSK'.includes(e[1])),st:b.st.trim().length,hl:[...document.querySelectorAll('#bs1 rect')].some(r=>r.getAttribute('fill')==='#ffc400')}})()")
                    seen.add(r['pat'])
                    ok&=r['pat'] in exp[(sc,ln)] and r['okg'] and r['end']==16 and r['p0']==(8 if ln=='h' else 0) and r['grv'] and r['st']==16-r['p0'] and r['hl']
                if sc=='m':ok&=len(seen)==2
                chk(f'3-3-2 Gruppe {g} Schema {sc} {"halb" if ln=="h" else "ganz"}: {sorted(seen)}',ok)
    if SP:pg.screenshot(path=SP+'/l4_fort.png',full_page=True)
    pg.evaluate("$('vw4').children[1].click()");chk('Fortgeschritten: Farb-Ansicht',pg.evaluate("cur.bars[1].g3v===1&&[...document.querySelectorAll('#sheet text')].some(t=>/^(HT|FT|LT|SN|HH)$/.test(t.textContent))"))
    if SP:pg.screenshot(path=SP+'/l4_fort_farbe.png',full_page=True)
    pg.evaluate("$('vw4').children[0].click()")
    pg.click('#play');pg.wait_for_timeout(int(60000/80*4*2.5));chk('Fortgeschritten spielt Fill-Takt',pg.evaluate("playing&&ui._b===1"));pg.click('#play')
    pg.evaluate("lvl(4)");chk('Tab 4 erneut: Stufe bleibt',pg.evaluate("st3==='F'&&$('g3c').hidden"))
    pg.evaluate("lvl(2);lvl(4)");chk('Level wechseln und zurück: wieder Auswahl',pg.evaluate("st3===null&&!$('g3c').hidden&&$('tp').hidden"))
    pg.evaluate("lvl(6)");chk('aus Auswahl in anderes Level: Noten da',pg.evaluate("cur.bars.length>=1&&!$('tp').hidden&&!$('sheet').hidden&&$('g3c').hidden"))
    # Double-Bass
    pg.evaluate("lvl(7)");pg.wait_for_timeout(200)
    chk('Double-Bass Tab + Optionen',pg.evaluate("$('lv').children.length===7&&$('lv').children[6].textContent.includes('Double-Bass')&&!$('dbr').hidden&&!$('dnr').hidden&&[...$('db7').children].map(c=>c.textContent).join()==='Singles,Doubles,Gemischt'&&[...$('dn7c').children].map(c=>c.textContent).join()==='1,2,3,4'&&$('db7').children[1].getAttribute('aria-pressed')==='true'"))
    W={0:'s',1:'d',2:'m'}
    for mi in range(3):
        pg.evaluate(f"$('db7').children[{mi}].click()")
        for n in (1,4,2,3):
            pg.evaluate(f"$('dn7c').children[{n-1}].click()");ok=True
            for _ in range(6):
                pg.evaluate("$('newf').click()")
                r=pg.evaluate("cur.bars.map(b=>({h:b.filter(e=>e[1]==='H').map(e=>e[0]).join(),s:b.filter(e=>e[1]==='S').map(e=>e[0]).join(),k:[0,1,2,3].map(q=>b.filter(e=>e[1]==='K'&&e[0]>>2===q).map(e=>e[0]&3).sort().join('')),other:b.some(e=>!'HSK'.includes(e[1]))}))")
                ok&=len(r)==n and len({str(x['k']) for x in r})==n
                for x in r:
                    ok&=x['h']=='0,2,4,6,8,10,12,14' and x['s']=='4,12' and not x['other']
                    ks=x['k'];one=[k for k in ks if len(k)==1];two=[k for k in ks if len(k)==2]
                    ok&=all(k in ('01','12','23','03') for k in two) and len(one)+len(two)==4
                    if W[mi]=='s':ok&=len(two)==0
                    if W[mi]=='d':ok&=len(one)==0
                    if W[mi]=='m':ok&=len(one)>0 and len(two)>0
            chk(f'Double-Bass {["Singles","Doubles","Gemischt"][mi]} {n} Takte',ok)
    chk('Double-Bass ohne Groove-Takt, ohne gelben Bereich',pg.evaluate("cur.bars.every(b=>b.lab.startsWith('Double-Bass'))&&![...document.querySelectorAll('#sheet rect')].some(r=>r.getAttribute('fill')==='#ffc400')"))
    if SP:pg.screenshot(path=SP+'/l7.png',full_page=True)
    pg.click('#bs1');pg.click('#play');pg.wait_for_timeout(int(60000/80*4*1.6));chk('Double-Bass: Takt 2 antippen + spielen',pg.evaluate("playing&&ui._b===1&&sel===1"));pg.click('#play')
    print('Fehler:',errs);print('FAILS',bad)
    b.close()
