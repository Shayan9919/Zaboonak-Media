"""Adds the Farsi captions and end card to the rendered frames and encodes the reel.
finish.py <framesdir> <out.mp4>            whole film
finish.py <framesdir> <out.png> still <t>  one moment"""
import sys, os, glob, subprocess, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
NB='\u00a0'
NAST='assets/NotoNastaliqUrdu.ttf'; VZ='../reels/Vazirmatn-%s.ttf'; MR='../reels/Manrope-%s.ttf'
CREAM=(255,246,226); INK=(22,30,72); GOLD=(255,200,84)
def text(lines, font, size, col, cy, lead, shadow, stroke=0):
    """lines: list of (text, colour|None); returns RGBA array cropped rows + y0"""
    f=ImageFont.truetype(font,size); m=Image.new('L',(W,H)); c=Image.new('RGB',(W,H),col)
    for i,(s,cc) in enumerate(lines):
        one=Image.new('L',(W,H)); ImageDraw.Draw(one).text((W/2,cy+(i-(len(lines)-1)/2)*lead),s,font=f,fill=255,anchor='mm',direction='rtl',language='fa',stroke_width=stroke)
        m=Image.fromarray(np.maximum(np.asarray(m),np.asarray(one)))
        if cc: c.paste(cc,(0,0,W,H),one)
    M=np.asarray(m,np.float32)/255
    sh=np.zeros_like(M)
    if shadow: sh=np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(22)),np.float32)/255*1.5+np.asarray(m.filter(ImageFilter.GaussianBlur(5)),np.float32)/255*.6,0,1)*shadow
    return M,np.asarray(c,np.float32),sh
CAPS=[ # start, end, lines, style
 (.35,3.7,[('هر زبان، یک نخ است',None)],'ink'),
 (5.35,10.6,[('وقتی به هم بافته شوند',None)],'light'),
 (11.75,13.55,[('یک دنیا می'+NB+'سازند',None)],'light'),
 (15.5,18.75,[('حرف دلتان را',None),('به فارسی بگویید،',GOLD)],'light'),
 (19.35,23.0,[('همه دنیا',None),('به زبان خودش می'+NB+'شنود',GOLD)],'light')]
def endcard():
    """(rgba layers with start times)"""
    out=[]
    M,c,s=text([('زبونک',None)],VZ%'Bold',148,CREAM,1335,0,.45); out.append((25.15,M,c,s))
    M,c,s=text([('ترجمه همزمان، مکالمه آسان',None)],VZ%'Medium',50,CREAM,1453,0,.45); out.append((25.6,M,c,s))
    im=Image.new('RGBA',(W*2,H*2)); d=ImageDraw.Draw(im); y=1530; w,h,g=296,88,24
    for k,(small,big,x) in enumerate((('دانلود از','App Store',W/2-w-g/2),('دریافت از','Google Play',W/2+g/2))):
        d.rounded_rectangle([x*2,y*2,(x+w)*2,(y+h)*2],44,fill=(14,18,42,235),outline=(255,246,226,120),width=3)
        d.text(((x+92)*2,(y+25)*2),small,font=ImageFont.truetype(VZ%'Regular',38),fill=(230,226,214),anchor='lm',direction='rtl',language='fa')
        d.text(((x+92)*2,(y+59)*2),big,font=ImageFont.truetype(MR%'Bold',58),fill=(255,255,255),anchor='lm')
        ic=Image.open('assets/icon%d.png'%k).convert('RGBA').resize((96,96),Image.LANCZOS); im.alpha_composite(ic,(int((x+26)*2),int((y+20)*2)))
    im=im.resize((W,H),Image.LANCZOS); a=np.asarray(im,np.float32); out.append((26.05,a[...,3]/255,a[...,:3],np.zeros((H,W),np.float32)))
    M,c,s=text([('دانلود رایگان',None)],VZ%'SemiBold',40,GOLD,1672,0,.4); out.append((26.05,M,c,s))
    return out
_L=None
def layers():
    global _L
    if _L is None:
        L=[]
        for a,b,ln,st in CAPS:
            lt=st=='light'; two=len(ln)>1; L.append((a,b,*text(ln,NAST,104 if not two else 84,CREAM if lt else INK,262 if not two else 318,176,.85 if lt else 0,1),lt))
        L=[(a,b,*crop(M,c,s),lt) for a,b,M,c,s,lt in L]
        _L=(L,[(t,*crop(M,c,s)) for t,M,c,s in endcard()])
    return _L
def crop(M,c,s):
    r=np.where((M+s).max(1)>.002)[0]; a,b=r[0],r[-1]+1; q=np.where(M.max(0)>.01)[0]; return a,q[0],q[-1],M[a:b],c[a:b],s[a:b]
sm=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1))
XX=np.arange(W,dtype=np.float32)
def draw(img,t):
    L,E=layers(); f=img.astype(np.float32)
    k=max([float(sm((t-a+.1)/.5)*(1-sm((t-b)/.35))) for a,b,*_,lt in L if lt]+[0])   # soft shade behind light captions
    if k>0: f[:760]*=1-.56*k*sm((760-np.arange(760))/520)[:,None,None]
    def put(y,M,c,s,al):
        if np.max(al)<=0: return
        y=int(y); r=f[y:y+len(M)]; A=(s*al)[...,None]; r*=1-A; A=(M*al)[...,None]; r+= (c-r)*A
    for a,b,y,x0,x1,M,c,s,lt in L:
        if a<=t<b+.4:
            p=(t-a)/1.15; edge=x1+90-(x1-x0+330)*p                          # written from right to left
            put(y,M,c,s,sm((XX-edge)/150)*(1-sm((t-b)/.35)))
    for a,y,x0,x1,M,c,s in E:
        if t>a: q=float(sm((t-a)/.6)); put(y+(1-q)*26,M,c,s,q)
    return np.clip(f+.5,0,255).astype(np.uint8)
def one(a):
    d,i=a; return draw(np.asarray(Image.open(f'{d}/f{i:05d}.ppm').resize((W,H))),i/FPS).tobytes()
if __name__=='__main__':
    d,out=sys.argv[1:3]
    if len(sys.argv)>3:
        ts=[float(x) for x in sys.argv[4:]]; ims=[]
        for t in ts:
            i=min((int(os.path.basename(p)[1:6]) for p in glob.glob(d+'/f*.ppm')),key=lambda q:abs(q-t*FPS)); ims.append(Image.fromarray(draw(np.array(Image.open(f'{d}/f{i:05d}.ppm').resize((W,H))),t)))
        S=Image.new('RGB',(540*len(ims) if len(ims)>1 else W,960 if len(ims)>1 else H)); [S.paste(m.resize((540,960)) if len(ims)>1 else m,(540*k,0)) for k,m in enumerate(ims)]; S.save(out); sys.exit()
    n=len(glob.glob(d+'/f*.ppm'))
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','assets/score.wav','-c:v','libx264','-preset','slow','-crf','19','-maxrate','11M','-bufsize','24M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with ProcessPoolExecutor(4) as ex:
        for b in ex.map(one,((d,i) for i in range(n)),chunksize=4): p.stdin.write(b)
    p.stdin.close(); sys.exit(p.wait())
