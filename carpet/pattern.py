"""Draws the Zaboonak carpet, one pixel per knot -> assets/carpet.png (432 x 648 knots)."""
import cairo, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, S = 432, 648, 6
C = dict(madder=(150,24,34), deep=(104,14,28), indigo=(19,32,72), night=(11,18,44), turq=(18,175,187),
         teal=(10,104,120), saffron=(246,168,28), rust=(206,92,30), cream=(246,234,208), pink=(228,136,120), sand=(214,178,120))
sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W*S, H*S); c = cairo.Context(sf)
c.set_antialias(cairo.ANTIALIAS_BEST)
def col(n): c.set_source_rgb(*[v/255 for v in C[n]])
def sym(fn, four=True):
    for sx in (1,-1):
        for sy in ((1,-1) if four else (1,)):
            c.save(); c.translate(W*S/2, H*S/2); c.scale(S*sx, S*sy); fn(); c.restore()
def disc(x,y,r,n): col(n); c.arc(x,y,r,0,7); c.fill()
def petal(L,w):
    c.move_to(0,0); c.curve_to(w,L*.25,w*.9,L*.8,0,L); c.curve_to(-w*.9,L*.8,-w,L*.25,0,0)
def flower(x,y,r,n,a,b,core,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot)
    for k in range(n):
        c.save(); c.rotate(k*2*math.pi/n); col(a); petal(r,r*.42); c.fill(); col(b); petal(r*.68,r*.2); c.fill(); c.restore()
    disc(0,0,r*.3,core); disc(0,0,r*.14,b); c.restore()
def palmette(x,y,r,rot,a,b,d,core):          # shah abbasi lotus
    c.save(); c.translate(x,y); c.rotate(rot)
    for i,(R,n) in enumerate(((1,a),(.74,b),(.5,d))):
        for k in (-3,3,-2,2,-1,1,0):
            c.save(); c.rotate(k*.42); col(n); petal(r*R*(1-.09*abs(k)), r*R*.27); c.fill()
            c.restore()
    disc(0,r*.05,r*.17,core)
    col(a)
    for s in (-1,1):
        c.save(); c.rotate(s*2.2); petal(r*.6,r*.17); c.fill(); c.restore()
    c.restore()
def leaf(x,y,rot,L,n,w=.26):
    c.save(); c.translate(x,y); c.rotate(rot); col(n); petal(L,L*w); c.fill(); c.restore()
def spiral(cx,cy,R,a0,turns,d,vine,leaves,fl):
    pts=[]
    N=140
    for i in range(N+1):
        t=i/N; r=R*(1-t)**.8+R*.10; a=a0+d*turns*2*math.pi*t
        pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    col(vine); c.set_line_width(1.9); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.stroke()
    for j,i in enumerate(range(6,N-14,9)):
        dx,dy=pts[i+1][0]-pts[i][0],pts[i+1][1]-pts[i][1]; a=math.atan2(dy,dx)-math.pi/2
        leaf(*pts[i],a+(.8 if j%2 else -.8),9.5,leaves[j%len(leaves)])
    flower(*pts[-1],R*.36,8,*fl)
def lobed(rx,ry,n,amp,rot=0):
    N=720
    for i in range(N+1):
        a=i/N*2*math.pi; k=abs(math.sin(n*a/2+rot)); r=1-amp+amp*k**.7
        (c.line_to if i else c.move_to)(rx*r*math.cos(a), ry*r*math.sin(a))
    c.close_path()
def rect(inset,n): col(n); c.rectangle(inset*S,inset*S,(W-2*inset)*S,(H-2*inset)*S); c.fill()

# borders, outside in
rect(0,'night'); rect(5,'cream'); rect(7,'saffron'); rect(19,'cream'); rect(21,'indigo'); rect(66,'cream'); rect(68,'teal'); rect(80,'cream'); rect(82,'madder')
def ring(inset, step, fn):
    hx,hy=W/2-inset,H/2-inset
    nx,ny=round(hx/step),round(hy/step)
    for i in range(nx): fn((i+.5)*hx/nx, hy, 0, i)
    for i in range(ny): fn(hx,(i+.5)*hy/ny, -math.pi/2, i)
    fn(hx,hy,-math.pi/4,-1)
sym(lambda: ring(13.0, 13, lambda x,y,r,i: flower(x,y,5.6,6,'deep' if i%2 else 'teal','cream','cream',r)))
sym(lambda: ring(74.0, 12, lambda x,y,r,i: flower(x,y,5.4,5,'saffron' if i%2 else 'cream','madder','indigo',r)))
def vine():
    hx,hy=W/2-43.5,H/2-43.5
    for hor in (1,0):
        L=hx if hor else hy; n=round(L/52)*2; 
        col('turq'); c.set_line_width(2.2)
        for i in range(301):
            s=i/300*L; o=15*math.sin(s/L*n*math.pi/2*1)
            p=(s,hy+o) if hor else (hx+o,s)
            (c.line_to if i else c.move_to)(*p)
        c.stroke()
        for i in range(int(L/7.4)):
            s=(i+.5)*7.4; o=15*math.sin(s/L*n*math.pi/2); a=(0 if i%2 else math.pi)+.5
            p=(s,hy+o) if hor else (hx+o,s)
            leaf(*p,a+(0 if hor else -math.pi/2),9,('saffron','turq','pink')[i%3])
def bmain(x,y,r,i):
    if i==-1: flower(x,y,20,12,'saffron','madder','cream'); return
    if i%2: palmette(x,y,20,r+math.pi*(i%4==1),'cream','pink','madder','saffron')
    else: palmette(x,y,20,r+math.pi*(i%4==0),'saffron','rust','cream','turq')
sym(vine); sym(lambda: ring(43.5,26,bmain))

# field
c.save(); c.rectangle(82*S,82*S,(W-164)*S,(H-164)*S); c.clip()
def field():
    spiral(96,60,40,2.4,1.6,1,'saffron',('turq','cream','pink'),('cream','pink','saffron'))
    spiral(60,186,38,-1.2,1.6,-1,'saffron',('cream','turq','pink'),('turq','cream','saffron'))
    spiral(108,140,33,.4,1.5,1,'sand',('turq','saffron','cream'),('saffron','deep','cream'))
    spiral(18,222,22,-2,1.2,1,'sand',('turq','cream'),('pink','cream','saffron'))
    palmette(0,232,20,0,'saffron','cream','madder','turq')
    flower(122,18,9,8,'turq','cream','saffron'); flower(34,150,6.5,6,'saffron','cream','madder'); flower(126,96,6,6,'turq','cream','saffron')
    palmette(84,106,17,.6,'pink','cream','madder','saffron')
sym(field)
def corner():
    c.save(); c.translate(134,242)
    for r,n in ((104,'cream'),(101,'saffron'),(95,'indigo')): lobed(r,r*1.12,20,.12); col(n); c.fill()
    spiral(-40,-44,27,.9,1.4,-1,'turq',('saffron','cream','pink'),('cream','pink','saffron'))
    spiral(-74,-14,14,.9,1.0,1,'turq',('saffron','cream'),('saffron','rust','cream'))
    spiral(-14,-82,15,.9,1.0,-1,'turq',('saffron','cream'),('saffron','rust','cream'))
    palmette(-6,-8,34,2.45,'saffron','cream','madder','turq')
    c.restore()
sym(corner)
# pendants
def pend():
    c.save(); c.translate(0,157)
    for k,n in ((1,'cream'),(.94,'saffron'),(.86,'indigo')): lobed(72*k,31*k,8,.13); col(n); c.fill()
    c.restore()
    palmette(0,189,15,0,'cream','turq','madder','saffron')
sym(pend)
def top():
    flower(0,-155,17,10,'saffron','cream','madder')
    for s in (1,-1):
        flower(s*31,-155,10,8,'turq','cream','saffron'); leaf(s*17,-155,-s*1.57,8,'pink'); leaf(s*43,-155,-s*1.57,11,'pink')
c.save(); c.translate(W*S/2,H*S/2); c.scale(S,S); top(); c.restore()
# medallion
def med():
    for k,n in ((1.0,'cream'),(.975,'night'),(.94,'saffron'),(.915,'indigo')): lobed(112*k,132*k,16,.13); col(n); c.fill()
    for i in range(16):
        a=(i+.5)*math.pi/8
        x,y=112*.83*math.cos(a),132*.83*math.sin(a)
        flower(x,y,10.5,8,('saffron','pink')[i%2],'cream','madder',a)
        a+=math.pi/16; leaf(112*.76*math.cos(a),132*.76*math.sin(a),a-math.pi/2,17,'turq')
    for k,n in ((.72,'cream'),(.70,'turq'),(.655,'saffron'),(.635,'cream')): lobed(118*k,120*k,16,.07); col(n); c.fill()
c.save(); c.translate(W*S/2,H*S/2); c.scale(S,S); med(); c.restore()
c.restore()
a=np.ndarray((H*S,W*S,4),np.uint8,sf.get_data())[:,:,2::-1].copy()
img=Image.fromarray(a)
logo=Image.open('../brand/logo-mark.png').convert('RGBA'); logo=logo.crop(logo.getbbox())
lw=int(126*S); lg=logo.resize((lw,int(lw*logo.height/logo.width)),Image.LANCZOS)
white=Image.new('RGBA',lg.size,(255,255,255,0))
img.paste(lg,((W*S-lw)//2,(H*S-lg.height)//2+3*S),lg)
f=ImageFont.truetype('../reels/Vazirmatn-Bold.ttf',37*S); d=ImageDraw.Draw(img)
d.text(((W/2-1)*S,(H/2+154)*S),'زبونک',font=f,fill=C['cream'],anchor='mm',direction='rtl',language='fa')
sm=np.asarray(img.resize((W,H),Image.BOX)).astype(float)
pal=np.array(list(C.values())+[(255,250,240),(16,32,52)],float)
q=((sm[:,:,None]-pal)**2*[1,1.4,.9]).sum(-1).argmin(-1)
out=pal[q].astype(np.uint8)
Image.fromarray(out).save('assets/carpet.png'); open('assets/carpet.rgb','wb').write(out.tobytes())
