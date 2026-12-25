"""The carpet film's score (6/8, one bar = 5/3 s, cut to picture) -> assets/score.wav
Played by a sampled orchestra through fluidsynth; loom, wind and whooshes are synthesised here."""
import warnings; warnings.simplefilter("ignore")
import subprocess, numpy as np, mido, sys
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; BAR=5/3; E=BAR/6; END=29.0; N=int(END*SR)
SF=sys.argv[1] if len(sys.argv)>1 else '/usr/share/sounds/sf3/MuseScore_General.sf3'
rng=np.random.default_rng(7)
P=dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)
def n(s):
    o=int(s[-1]); k=P[s[0]]+(1 if '#' in s else 0)-(1 if 'b' in s[1:] else 0); return 12*(o+1)+k
stems={}
def add(st,prog,note,t,d,v,cc=None):
    stems.setdefault((st,prog),[]).append((note if isinstance(note,int) else n(note),t,d,v))
def bar(b,e=0): return b*BAR+e*E
def chord(st,prog,notes,b,bars,v,ov=.12,late=0):
    for x in notes.split(): add(st,prog,x,max(0,bar(b)-late),bars*BAR+ov,v)
# ---- 0-5 s: each word gets its own note as the thread lands
for t,ns in ((0,'d4 a4 d5'),(.55,'f5'),(1.05,'e5'),(1.6,'a5'),(2.15,'d6 a5 f5')):
    for i,x in enumerate(ns.split()): add('harp',46,x,t+i*.035,2.4,92); add('cel',8,n(x)+12,t+i*.035,1.5,58)
for i,x in enumerate('d3 a3 d4 f4 a4 d5  bb2 f3 bb3 d4 f4 bb4  a2 e3 a3 c#4 e4 a4'.split()): add('harp',46,x,i*E,1.6,66)
chord('pad',49,'d2 d3 a3 f4',0,1,74,late=.3); chord('pad',49,'bb1 bb2 f3 d4',1,1,80); chord('pad',49,'a1 a2 e3 c#4 e4',2,1,90)
add('solo',40,'a4',.28,E*3,80); 
for x,b,e,d in (('d5',0,4,2),('f5',1,0,3),('e5',1,3,1.5),('d5',1,4.5,1.5),('e5',2,0,4),('c#5',2,4,2)): add('solo',40,x,bar(b,e),d*E+.06,88)
# ---- 5-11.67 s: the loom
prog4=[('d','d2 d3 a3 d4 f4'),('bb','bb1 bb2 f3 d4 f4'),('f','f1 f2 c3 a3 c4 f4'),('c','c2 c3 g3 c4 e4')]
ost={'d':'d3 a3 d4 f4 d4 a3','bb':'bb2 f3 bb3 d4 bb3 f3','f':'f3 c4 f4 a4 f4 c4','c':'c3 g3 c4 e4 c4 g3'}
for i,(k,ch) in enumerate(prog4):
    b=3+i; chord('pad',49,ch,b,1,64+i*11)
    for e,x in enumerate(ost[k].split()):
        for s in range(2): add('spic',48,n(x)+(12 if s and i>1 else 0),bar(b,e+s*.5),.15,(86 if e%3==0 else 66)+i*7)
        add('harp',46,n(x)+12,bar(b,e),.8,58+i*6)
        if i>1: add('pizz',45,n(x)-12,bar(b,e),.3,80)
    add('bass',43,ch.split()[0],bar(b),BAR,90+i*6)
for x,b,e,d in (('d4',3,0,3),('f4',3,3,3),('f4',4,0,2),('g4',4,2,1),('f4',4,3,3),('a4',5,0,3),('c5',5,3,3),('c5',6,0,2),('d5',6,2,1),('e5',6,3,3)):
    add('cello',42,x,bar(b,e),d*E+.08,92+int(b)*3)
    if b>=5: add('horn',60,n(x)-12,bar(b,e),d*E+.05,84)
# ---- 11.67-15 s: the carpet revealed, then it stirs and lifts
chord('pad',48,'bb1 bb2 f3 bb3 d4 f4',7,1,112); chord('pad',48,'c2 c3 g3 c4 e4 g4',8,1,108)
chord('choir',52,'bb3 d4 f4 bb4',7,1,108); chord('choir',52,'c4 e4 g4 c5',8,1,112)
chord('horn',60,'bb2 f3 bb3',7,1,100); chord('horn',60,'c3 g3 c4',8,1,104)
for b,k in ((7,'bb2 f3 bb3 d4 f4 bb4'),(8,'c3 g3 c4 e4 g4 c5')):
    for e,x in enumerate(k.split()): add('harp',46,n(x)+12,bar(b,e),1.2,84)
for e in range(12): add('trem',44,('c5','e5','g5')[e//4],bar(8,e/2),.32,60+e*5); add('spic',48,('g4','c5','e5','g5')[e//3],bar(8,e/2),.14,70+e*4)
mel=[('f5',7,0,3),('d5',7,3,1),('f5',7,4,1),('bb5',7,5,1),('a5',8,0,2),('g5',8,2,1),('a5',8,3,1),('b5',8,4,1),('c#6',8,5,1)]
# ---- 15-23.33 s: flight, D major
fl=[('d2 d3 a3 d4 f#4 a4','d4 f#4 a4 d5','d3 a3 d4 f#4 a4 d5'),('c#2 c#3 a3 e4 a4','c#4 e4 a4 e5','c#3 a3 c#4 e4 a4 e5'),('b1 b2 f#3 d4 f#4','b3 d4 f#4 d5','b2 f#3 b3 d4 f#4 b4'),('g1 g2 d3 b3 d4 g4','b3 d4 g4 b4','g2 d3 g3 b3 d4 g4'),('a1 a2 e3 a3 c#4 e4','a3 c#4 e4 a4','a2 e3 a3 c#4 e4 a4')]
for i,(p,c,o) in enumerate(fl):
    b=9+i; v=(118,112,86,112,118)[i]
    chord('pad',48,p,b,1,v); chord('choir',52,c,b,1,min(120,v+2)); chord('horn',60,' '.join(p.split()[1:4]),b,1,v-14); add('bass',43,p.split()[0],bar(b),BAR,v)
    for e,x in enumerate(o.split()):
        add('harp',46,n(x)+12,bar(b,e),1.0,86)
        if i!=2:
            for s in range(2): add('spic',48,n(x)+12*s,bar(b,e+s*.5),.15,96 if e%3==0 else 78)
mel+=[('d6',9,0,3),('a5',9,3,2),('f#5',9,5,1),('e5',10,0,2),('f#5',10,2,1),('a5',10,3,3),('b5',11,0,3),('a5',11,3,1),('f#5',11,4,2),('g5',12,0,2),('a5',12,2,1),('b5',12,3,2),('d6',12,5,1),('c#6',13,0,3),('e6',13,3,3)]
# ---- 23.33 s: the turn, and home
chord('pad',48,'g1 g2 d3 b3 d4 g4',14,1,114); chord('choir',52,'b3 d4 g4 b4',14,1,114); chord('horn',60,'g2 d3 b3',14,1,100); add('bass',43,'g1',bar(14),BAR,110)
for e,x in enumerate('g3 d4 g4 b4 d5 g5'.split()): add('harp',46,n(x)+12,bar(14,e),1.2,90)
mel+=[('d6',14,0,2),('b5',14,2,1),('a5',14,3,1),('b5',14,4,1),('c#6',14,5,1),('d6',15,0,7)]
chord('pad',48,'d2 d3 a3 d4 f#4 a4',15,1.55,116); chord('choir',52,'d4 f#4 a4 d5',15,1.6,116); chord('horn',60,'d3 a3 d4',15,1.4,106); add('bass',43,'d2',bar(15),2.6,112)
for i,x in enumerate('d4 a4 d5 f#5 a5 d6 f#6 a6'.split()): add('harp',46,x,bar(15)+i*.07,3,92)
for i,x in enumerate('a5 d6 f#6 a6'.split()): add('cel',8,x,bar(15,8+i),2.2,84-i*5)
for x,b,e,d in mel:
    add('vln',48,x,bar(b,e),d*E+.05,122); add('vln',48,n(x)-12,bar(b,e),d*E+.05,112)
    if b!=11: add('horn2',60,n(x)-24 if n(x)>86 else n(x)-12,bar(b,e),d*E+.03,102)
    if b==11 or b<9: add('solo',40,x,bar(b,e),d*E+.05,96)
# ---- drums
def dr(t,k,v): stems.setdefault(('kit',-1),[]).append((k,t,.5,v))
for b in range(3,7):
    for e in range(6):
        a=(b-3)/3; add('taiko',116,(38 if e==0 else 43 if e==3 else 50),bar(b,e),.5,int((104 if e%3==0 else 40+44*a)*(.72+.28*a)))
        if b==6: add('taiko',116,50,bar(b,e+.5),.3,int(56+e*9))
for b in (7,9,10,12,13,14):
    for e,k,v in ((0,36,122),(2,43,82),(3,40,112),(5,43,88),(5.5,45,80)): add('taiko',116,k,bar(b,e),.7,v)
    add('timp',47,{7:'bb2',9:'d2',10:'a2',12:'g2',13:'a2',14:'g2'}[b],bar(b),1.2,112)
    if b in(9,12,14): dr(bar(b),49,100)
for e in range(12): add('timp',47,'c3',bar(8,e/2),.2,int(50+e*6)); add('timp',47,'a2',bar(13,e/2),.2,int(50+e*5))
add('taiko',116,36,bar(8),.8,112); add('taiko',116,36,bar(15),2,127); add('timp',47,'d2',bar(15),2.5,120); dr(bar(7),49,104); dr(bar(15),49,112); dr(bar(15),57,100)

def render(prog,ev):
    m=mido.MidiFile(ticks_per_beat=960); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=500000)); ch=9 if prog<0 else 0
    msgs=[(0,0,mido.Message('program_change',channel=ch,program=48 if prog<0 else prog))]
    for k,t,d,v in ev: msgs+= [(t,2,mido.Message('note_on',channel=ch,note=int(k),velocity=int(np.clip(v,1,127)))),(t+d,1,mido.Message('note_off',channel=ch,note=int(k)))]
    msgs.sort(key=lambda x:(x[0],x[1])); last=0
    for t,_,g in msgs: q=round(t*1920); tr.append(g.copy(time=max(0,q-last))); last=max(q,last)
    m.save('/tmp/carpet-st.mid'); subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','0.5','-r',str(SR),'-O','float','-T','wav','-F','/tmp/carpet-st.wav',SF,'/tmp/carpet-st.mid'],check=True,capture_output=True)
    a=wavfile.read('/tmp/carpet-st.wav')[1].astype(np.float32); o=np.zeros((N,2),np.float32); o[:min(N,len(a))]=a[:N]; return o
gain=dict(harp=1.25,cel=1.7,pad=.8,solo=.85,spic=1.0,pizz=.8,bass=1.0,cello=1.15,horn=.62,horn2=.6,choir=1.15,trem=1.0,vln=.95,taiko=1.35,timp=.95,kit=.55)
pan=dict(harp=-.35,cel=.35,spic=-.25,cello=.25,horn=-.3,horn2=-.15,solo=-.1,bass=.2,vln=-.12,pizz=.2,timp=.12)
send=dict(harp=.30,cel=.45,pad=.35,choir=.55,solo=.40,vln=.38,horn=.45,horn2=.45,taiko=.28,timp=.3,kit=.3,spic=.22,cello=.32)
dry=np.zeros((N,2)); wet=np.zeros((N,2))
for (s,p),ev in stems.items():
    a=render(p,ev); g=gain.get(s,.8); w=pan.get(s,0); a=a*g*np.array([1-max(0,w),1+min(0,w)]); dry+=a; wet+=a*send.get(s,.3); print(s,p,len(ev),round(float(np.abs(a).max()),3))
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def put(x,t,g,pn=0,w=.3):
    i=int(t*SR); x=x[:max(0,N-i)]; st=np.c_[x*(1-max(0,pn)),x*(1+min(0,pn))]*g; dry[i:i+len(x)]+=st; wet[i:i+len(x)]+=st*w
tt=lambda d: np.arange(int(d*SR))/SR
def thump(v): t=tt(.35); return v*(np.sin(2*np.pi*(62*t+3.2*(1-np.exp(-t*30))))*np.exp(-t*15)+.55*bp(rng.normal(size=len(t)),500,1800)*np.exp(-t*75))
def tock(f): t=tt(.12); return np.sin(2*np.pi*f*t)*np.exp(-t*70)+.4*np.sin(2*np.pi*f*2.71*t)*np.exp(-t*110)+.4*bp(rng.normal(size=len(t)),1500,6000)*np.exp(-t*160)
for b in range(0,7):                      # the loom: beater on the beat, shuttle clicking between
    a=.35 if b<3 else .75+.08*(b-3)
    for e in (0,3): put(thump(1),bar(b,e),.42*a,0)
    for e,f in ((1.5,820),(2,1040),(4.5,820),(5,1100)): put(tock(f),bar(b,e),.10*a,(-.4 if f<900 else .4))
def sweep(d,lo,hi,peak,curve=2):          # moving band of air
    t=tt(d); x=rng.normal(size=len(t)); out=np.zeros(len(t)); K=14
    c=lo*(hi/lo)**(np.linspace(0,1,K)); w=np.interp(t,[0,peak*d,d],[0,K-1,K*.35])
    for k in range(K): out+=bp(x,c[k]*.8,c[k]*1.25)*np.exp(-(w-k)**2/3)
    return out*np.interp(t,[0,peak*d,d],[0,1,0])**curve
for t,g,p in ((0,.10,-.3),(.5,.09,.3),(1.05,.09,-.3),(1.55,.1,.2),(2.1,.11,0)): put(sweep(.8,900,4200,.35),t,g,p)
put(sweep(1.7,500,5000,.75),3.35,.22); put(sweep(2.0,120,3200,.86),13.25,.55); put(sweep(1.6,160,1500,.35),14.9,.4)
put(sweep(1.6,140,1700,.55),17.7,.5); put(sweep(1.5,300,3500,.4),23.5,.30); 
for t,p in ((16.0,.4),(20.0,-.4),(21.4,.4)): put(sweep(1.3,250,1800,.5),t,.17,p)
t=tt(9.2); wind=bp(rng.normal(size=len(t)),180,900)*(.6+.4*np.sin(t*1.7)*np.sin(t*.63+1))*np.interp(t,[0,.8,8,9.2],[0,1,1,0]); put(wind,14.9,.085)
# hall
ti=tt(2.8); ir=np.stack([sosfilt(butter(1,5200,'low',fs=SR,output='sos'),rng.normal(size=len(ti)))*np.exp(-ti*2.5) for _ in 'lr'],1); ir[:int(.018*SR)]=0; ir/=np.sqrt((ir**2).sum(0)); hp=butter(2,170,'high',fs=SR,output='sos')
mix=dry+np.stack([sosfilt(hp,fftconvolve(wet[:,c],ir[:,c])[:N]) for c in (0,1)],1)*1.0
mix=sosfilt(butter(2,28,'high',fs=SR,output='sos'),mix,axis=0); hi=sosfilt(butter(1,3500,'high',fs=SR,output='sos'),mix,axis=0); mix+=hi*.8
T=np.arange(N)/SR; mix*=np.interp(T,[0,5,11.6,11.67,27.6,29],[1.75,1.35,1.05,1,1,0])[:,None]
mix/=np.percentile(np.abs(mix),99.9); mix=np.tanh(mix*.6)
wavfile.write('/tmp/carpet-raw.wav',SR,(mix*.9).astype(np.float32))
def lufs(f):
    e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float(e[e.rindex('I:')+2:].split()[0])
g=-14-lufs('/tmp/carpet-raw.wav')
for _ in range(2):
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/carpet-raw.wav','-af',f'volume={g}dB,alimiter=limit=0.84:attack=3:release=80:level=0','-ar','48000','assets/score.wav'],check=True); g+=-14-lufs('assets/score.wav')
for a in np.arange(0,29,BAR): i=int(a*SR); print('%.1f %.1f'%(a,20*np.log10(np.sqrt((mix[i:i+int(BAR*SR)]**2).mean())+1e-9)),end=' | ')
