import re,subprocess,sys,os,json,base64
import numpy as np
K='/home/claude/sfzinstruments/drumgizmo.muldjordkit/DrumGizmo/MuldjordKit/'
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
mac=dict((m[0],int(m[1])) for m in re.findall(r'\$(v\d+[lh])\s+(\d+)',open(K+'Data/macro.txt').read()))
def layers(inst):
    g={}
    for l in open(K+'Data/region/%s.txt'%inst):
        m=re.search(r'lovel=\$(\w+).*?sample=\$instr/(\d+)-',l)
        if m: g.setdefault(mac[m[1]],[]).append(int(m[2]))
    return [g[k] for k in sorted(g)]
def pick(inst,targets,rr):
    G=layers(inst);los=sorted(layers.__globals__['mac'].values())  # unused
    n=len(G);res=[]
    for t in targets:
        gi=min(n-1,int(round(t*(n-1))))
        res.append(G[gi][:rr])
    return res
def load(path):
    r=subprocess.run(['ffmpeg','-v','error','-i',path,'-f','f32le','-ac','1','-ar','44100','-'],capture_output=True,check=True)
    return np.frombuffer(r.stdout,dtype=np.float32)
# inst -> (region folder, close mics, tail seconds, targets, rr, balance)
DEF={
 'K':('KdrumR',['KdrumL','KdrumR'],.45,[.12,.5,.9],2,1.0),
 'S':('Snare',['Snare_top','Snare_bottom'],.4,[.1,.5,.9],2,1.0),
 'H':('HihatClosed',['Hihat'],.25,[.15,.5,.9],2,.8),
 'h':('Tom1',['Tom1'],1.3,[.3,.9],1,1.0),
 'm':('Tom3',['Tom3'],1.5,[.3,.9],1,1.0),
 'f':('Tom4',['Tom4'],1.8,[.3,.9],1,1.0),
 'C':('CrashL',[],3.2,[.4,.9],1,.9),
 'r':('RideR',['RideR'],2.6,[.4,.9],1,.8),
}
W={'close':1.0,'oh':.8,'amb':.35}
man={}
for k,(inst,close,tail,tg,rr,bal) in DEF.items():
    man[k]=[]
    peak=0;mixes=[]
    for lay in pick(inst,tg,rr):
        row=[]
        for idx in lay:
            f=lambda mic:load(K+'Samples/%s/%d-%s-%s.flac'%(inst,idx,inst,mic))
            L=np.zeros(1);Rr=None
            parts={}
            try:
                n=max(len(f(m)) for m in ['OHL','OHR','AmbL','AmbR'])
            except Exception as e: print(inst,idx,e);continue
            L=np.zeros(n);R=np.zeros(n)
            def add(a,wl,wr):
                global L,R
                L[:len(a)]+=a[:n]*wl; R[:len(a)]+=a[:n]*wr
            add(f('OHL'),W['oh']*1.0,W['oh']*.25);add(f('OHR'),W['oh']*.25,W['oh']*1.0)
            add(f('AmbL'),W['amb'],0);add(f('AmbR'),0,W['amb'])
            cw=W['close']*(1.0 if len(close)<2 else .8)
            for m in close:
                a=f(m);wt=cw*(.45 if m=='Snare_bottom' else 1)
                add(a,wt*.8,wt*.8)
            row.append(np.stack([L,R],1))
        mixes.append(row)
    # onset trim + length
    for li,row in enumerate(mixes):
        for ri,a in enumerate(row):
            env=np.abs(a).max(1);th=env.max()*.02
            s=max(0,int(np.argmax(env>th))-100);a=a[s:]
            e=min(len(a),int(tail*44100));a=a[:e].copy()
            fo=min(len(a)//2,int(.12*44100));a[-fo:]*=np.linspace(1,0,fo)[:,None]
            row[ri]=a;peak=max(peak,np.abs(a).max())
    g=0.85/peak*bal
    for li,row in enumerate(mixes):
        man[k].append([])
        for ri,a in enumerate(row):
            a=np.clip(a*g,-1,1)
            name='%s%d%d'%(k,li,ri);p=OUT+'/'+name+'.mp3'
            subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','44100','-ac','2','-i','-','-c:a','libmp3lame','-q:a','2',p],input=a.astype(np.float32).tobytes(),check=True)
            man[k][-1].append(name)
            print(name,round(len(a)/44100,2),os.path.getsize(p))
json.dump(man,open(OUT+'/manifest.json','w'))

# samples.js zusammensetzen (MP3: laeuft in allen Browsern, auch Safari/iPad)
d={n:base64.b64encode(open(OUT+'/'+n+'.mp3','rb').read()).decode() for r in man.values() for l in r for n in l}
open(OUT+'/samples.js','w').write('window.BBS={m:'+json.dumps(man,separators=(',',':'))+',d:'+json.dumps(d,separators=(',',':'))+'};')
