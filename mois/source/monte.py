# Construit proj/<id> (script, timeline, voix, musique, bruitages) puis mixe.
import json,sys,os,re,subprocess,pathlib,shutil,numpy as np,scipy.io.wavfile as wf
from histoires import H
SK=os.path.expanduser('~/.claude/skills/tiktok-story-3d/scripts/')
def construit(k):
    st,pl,lieu,tri,fort=H[k]; D=json.load(open(f'data/{k}.json')); P=D['phrases']; n=len(P); Q=D['dur']+1.5; R=pathlib.Path(f'proj/{k}'); (R/'build').mkdir(parents=True,exist_ok=True); (R/'p').mkdir(exist_ok=True)
    deb=[0 if i==0 else max(P[i-1]['e'],P[i]['s']-.1) for i in range(n)]+[Q]
    pics=[];mots=[];conf=[]
    for i,p in enumerate(P):
        for j,w in enumerate(p['mots']):
            if k=='benteke' and i==0 and not w['w'].startswith('But'): continue
            m=re.match(r'(\d+-\d+)',w['w']); b=re.match(r'(But|Arrêté|arrêté|Penalty)\b',w['w']) and '!' in w['w'] or (w['w'].lower().startswith('arrêté') and j+1<len(p['mots']))
            if not(m or b) or (w['w'].startswith('Arrêtée')): continue
            big='!' in w['w'] and i>0 and i not in tri and not w['w'].startswith('0-0') or bool(b and w['w'][0]!='a')
            if b and not m and w['w'].lower().startswith('arrêté'): big=True
            t=m[1] if m else re.sub(r'[^\wÀ-ÿ]','',w['w']).upper()+' !'
            if mots and mots[-1]['b']>w['s']: mots[-1]['b']=round(w['s'],3)
            mots.append(dict(a=w['s'],b=round(min(w['s']+1.5,deb[i+1]+.05),3),t=t)); 
            if big: pics.append(dict(t=w['s'],fort=i==fort)); 
    for a in pics:
        if a['fort'] and k!='djukic' and (not conf or a['t']-conf[-1]>2): conf.append(a['t'])
    if not conf and k in('pickles','barcabus','calais','leicester','grece','union'): conf=[P[fort]['s']+.2]
    plans=[]
    if pl:
        for i,s in enumerate(pl.split()):
            L=s.split(','); a,b=deb[i],deb[i+1]; cuts=[a]
            if len(L)>1:
                pk=[x['t'] for x in pics if a+.6<x['t']<b-.5]; fin=[w['e']+.05 for w in P[i]['mots'] if w['w'][-1] in '.!?…' and a+.7<w['e']<b-.7]; cuts.append((pk or sorted(fin,key=lambda q:abs(q-(a+b)/2)) or [(a+b)/2])[0])
            elif b-a>3.3 and 'z' not in s: 
                fin=[w['e']+.05 for w in P[i]['mots'] if w['w'][-1] in ',.!?…' and a+1.1<w['e']<b-1]; L=[s,s+'z']; cuts.append((sorted(fin,key=lambda q:abs(q-(a+b)/2)) or [(a+b)/2])[0])
            cuts.append(b)
            for j,c in enumerate(L):
                num=re.match(r'\d',c)[0]; plans.append(dict(n=f'{k}_{num}',a=round(cuts[j],3),b=round(cuts[j+1],3),z='z' in c,m='m' in c,triste=i in tri))
        for num in {p['n'] for p in plans}:
            for e in('.jpg','.d.png'): shutil.copy(f'p/{num}{e}',R/'p')
    subs=[]
    for i,p in enumerate(P):
        g=[]; W=p['mots']
        for j,w in enumerate(W):
            g.append(w); nxt=W[j+1]['w'] if j+1<len(W) else ''
            if not nxt or w['w'][-1] in '.!?…,:' and len(' '.join(x['w'] for x in g))>5 or len(' '.join(x['w'] for x in g))+len(nxt)>17: subs.append(dict(a=round(g[0]['s']-.04,3),m=g)); g=[]
    for a,b in zip(subs,subs[1:]+[dict(a=Q)]): a['b']=round(min(b['a'],a['m'][-1]['e']+.6) if b['a']<Q else Q,3)
    subs[0]['a']=0
    L2=dict(a=round(P[1]['s'],3),b=round(min(P[1]['s']+2.8,deb[2]+.4),3),txt=lieu)
    PL=dict(style=st,plans=plans,pics=pics,confettis=conf,mots=mots,subs=subs,lieu=L2,question=dict(a=round(P[-1]['s']+.5,3)),phrases=P,tri=tri,id=k,compte=k=='benteke',fort=fort)
    # son
    X=lambda at,name,g=1,**o:dict(at=round(at,3),name=name,gain=round(g*.55,3),**o); M=lambda s,a,b,g=1.,i=.01,o=.03,**q:dict(file='musique.mp3',start=s,to=b if b=='end' else round(b,3),gain=g,**{'from':round(a,3),'in':i,'out':o},**q)
    B=lambda at,d,g:dict(at=round(at,3),file='but.mp3',d=d,start=1.75,gain=round(g,3),duck=True,out=d*.6,**{'in':.05})
    sad=len(tri)>=n-1; mu=[]; t=0; big=[p['t'] for p in pics if p['t']>deb[1]]; main=[p['t'] for p in pics if p['fort']] or ([P[fort]['s']] if not sad else [])
    dr=[]; 
    for a in sorted(set(big+main[:1])):
        if not dr or a-dr[-1]>3.2: dr.append(a)
    ph=lambda q:max(i for i in range(n) if deb[i]<=q+1e-3)
    def fond(a,b):
        for i in range(n):
            u,v=max(a,deb[i]),min(b,deb[i+1])
            if v-u<.35: continue
            if i in tri: mu.append(M(8.0+(u%4),u,v,.55,.05,.05,lp=500))
            elif i==0: mu.append(M(30.7,u,v,.95))
            else: mu.append(M(30.7+(u-deb[1])%8,u,v,.62,lp=900))
    if sad: mu=[M(8.0,0,'end',.5,.3,.8,lp=480)]
    else:
        for a in dr:
            if a>t+.3: fond(t,a-.03)
            f=min(Q,max(a+1.6,min(deb[min(n,ph(a)+1)],a+3.6))); m2=[z for z in dr if z>a]; f=min(f,m2[0]-.03) if m2 else f; mu.append(M(44.36 if main and abs(a-main[0])<.05 else 20.86,a,f)); t=f
        fond(t,Q)
    bo=[[round(a,3),1.0,3.2 if main and abs(a-main[0])<.05 else 2.2] for a in dr]
    fx=[]
    for i,p in enumerate(plans[1:]): fx.append(X(p['a']-.06,'whoosh',.45 if not p['triste'] else .2))
    if L2: fx.append(X(L2['a'],'pop',.7))
    for a in pics:
        fx+=[X(a['t']-.02,'drum',1.1),X(a['t'],'slam',.7)]
        if not sad: fx.append(B(a['t'],2.3 if a['fort'] else 1.3,.26 if a['fort'] else .16))
    for m in mots:
        if not any(abs(m['a']-a['t'])<.05 for a in pics): fx.append(X(m['a'],'impact',.5))
    for a in pics:
        if a['fort']: fx+=[X(a['t']-q,'heartbeat',1.3) for q in(1.5,.8) if a['t']-q>deb[1]]
    fx.append(X(P[-1]['s']+.5,'ding',.5))
    S=dict(look='chronique',lang='fr',narrator='v',intro=0,lines=[],musicDb=-15 if sad else -10.5,music=mu,boosts=bo,sfx=[f for f in fx if f['at']>=0],planches=PL); json.dump(S,open(R/'script.json','w'),ensure_ascii=False,indent=1)
    v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'voix/{k}.mp3','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True).stdout,'<f4').astype(float); r=np.sqrt((v[np.abs(v)>.02]**2).mean()); v=np.tanh(v*(.16/r)*1.1); N=int(Q*44100)+44100; v=np.pad(v,(0,max(0,N-len(v))))[:N]
    wf.write(R/'build/voice.wav',44100,(np.clip(v,-1,1)*32767).astype(np.int16)); json.dump(dict(duration=round(Q,2),envFps=30,lines=[dict(id=f'p{i}',who='v',text='',start=p['s'],end=p['e'],env=[]) for i,p in enumerate(P)],subs=[]),open(R/'build/timeline.json','w'))
    for f in('musique.mp3','but.mp3'): shutil.copy(f'/home/user/france18/{f}',R)
    if st not in('pixel','3d'): (R/'story.js').write_text("export {default} from '/engine/%s.js';\n"%('kinetic' if st=='kinetic' else 'planches'))
    r=subprocess.run(['python3',SK+'mix.py',str(R)],capture_output=True,text=True); print(k,st,f'{Q:.1f}s',len(plans),'plans',[m['t'] for m in mots],r.stderr[-300:])
for k in sys.argv[1:]: construit(k)
