"""Single-line paths for the yarn words -> assets/words.txt. Hanzi centre lines: hanzi-writer-data (npm), path in HANZI."""
import json, os, numpy as np
from HersheyFonts import HersheyFonts
def smooth(p, step):
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); out=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,24,endpoint=False):
            a,b,c,d=q[i-1:i+3]; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(p[-1]); out=np.array(out); s=np.r_[0,np.cumsum(np.hypot(*np.diff(out,axis=0).T))]
    n=max(4,int(s[-1]/step)); u=np.linspace(0,s[-1],n)
    return np.c_[np.interp(u,s,out[:,0]),np.interp(u,s,out[:,1])]
def latin(w):
    h=HersheyFonts(); h.load_default_font('scripts'); h.normalize_rendering(150); st=[]
    for s in h.strokes_for_text(w):
        s=[tuple(map(float,q)) for q in s]
        if len(s)<2: continue
        if st and np.hypot(st[-1][-1][0]-s[0][0],st[-1][-1][1]-s[0][1])<9: st[-1]+= [q for q in s if q!=st[-1][-1]]
        else: st.append(s)
    return [np.array(s)/150 for s in st]
def hanzi(w):
    d=os.environ.get('HANZI','/tmp/w/npm/hz/package'); st=[]
    for k,ch in enumerate(w):
        for m in json.load(open(f'{d}/{ch}.json'))['medians']: st.append((np.array(m,float)+[k*980,0])/900)
    return st
salam=[[(652,243),(650,290),(636,330),(606,343),(586,335),(575,316),(573,272),(567,272),(565,318),(550,338),(520,343),(498,336),(487,318),(485,272),(479,272),(477,320),(462,336),(425,343),(392,335),(375,308),(372,230),(372,152),(365,152),(364,230),(360,310),(335,328),(304,335),(296,310),(284,262),(270,205),(254,160)],
       [(92,322),(100,292),(118,268),(145,258),(172,270),(186,300),(180,330),(158,343),(128,339),(98,326),(70,332),(55,358),(52,400),(52,455)]]
words={'salam':[np.array(s,float)*[1,-1]/310 for s in salam],'hello':latin('Hello'),'bonjour':latin('Bonjour'),'hola':latin('Hola'),'nihao':hanzi('你好'),'ciao':latin('Ciao')}
with open('assets/words.txt','w') as f:
    for n,st in words.items():
        st=[smooth(s,.02) for s in st]; a=np.vstack(st); c=(a.min(0)+a.max(0))/2
        print(n,len(st),a.max(0)-a.min(0)); print(n,len(st),file=f)
        for s in st:
            print(len(s),file=f); [print('%.4f %.4f'%tuple(q-c),file=f) for q in s]
