# Builds the overlays from Delta's original skin artwork.
# SPDX-License-Identifier: AGPL-3.0-only
#   pip install numpy pillow pymupdf
#   git clone GBADeltaCore, DSDeltaCore and MelonDSDeltaCore into one folder, then:
#   python build.py <that folder> <output folder>
import sys,os,numpy as np,pymupdf as fitz
from PIL import Image,ImageDraw,ImageFilter
R=sys.argv[1]+'/';OUT=sys.argv[2];os.makedirs(OUT+'/img',exist_ok=True)
G=R+'GBADeltaCore/GBADeltaCore/Controller Skin/';D=R+'MelonDSDeltaCore/MelonDSDeltaCore/Controller Skin/';DO=R+'DSDeltaCore/DSDeltaCore/Controller Skin/'
def rend(p,w):
    pg=fitz.open(p)[0];z=w/pg.rect.width;m=pg.get_pixmap(matrix=fitz.Matrix(z,z),alpha=True)
    return Image.frombytes('RGBa',(m.width,m.height),m.samples).convert('RGBA')
A=lambda i:np.asarray(i.convert('RGB')).astype(float)
I=lambda a:Image.fromarray(np.clip(a,0,255).astype('u1'))
LONG=2368                      # reference length of the long screen side
MIN_P,MIN_L=2280,2260          # shortest supported long side (upright / sideways), after the notch
SIDE=20                        # upright side rail; a 4x DS picture starts at 28, the rest is slack
class Skin:
    def __init__(s,w,h): s.w,s.h=w,h;s.img=None;s.btn=[];s.holes=[]
    def add(s,key,mask,box,hit,shape='rect',mod=1.3): s.btn.append((key,mask,box,hit,shape,mod))
def shape_mask(size,box,kind,f=1.2):
    m=Image.new('L',size,0);d=ImageDraw.Draw(m);x0,y0,x1,y1=box
    if kind=='circle':d.ellipse(box,fill=255)
    elif kind=='rect':d.rounded_rectangle(box,14,fill=255)
    return m.filter(ImageFilter.GaussianBlur(f))
def cross(size,box,arm):   # plus-shaped mask
    m=Image.new('L',size,0);d=ImageDraw.Draw(m);x0,y0,x1,y1=box;t=(x1-x0)*arm/2;cx,cy=(x0+x1)/2,(y0+y1)/2
    d.rounded_rectangle((cx-t,y0,cx+t,y1),10,fill=255);d.rounded_rectangle((x0,cy-t,x1,cy+t),10,fill=255)
    return m.filter(ImageFilter.GaussianBlur(1.2))
def dpad(s,box,mask):
    x0,y0,x1,y1=box;w=x1-x0;t=w/3;e=w*.12
    for k,b in dict(up=(x0+t,y0,x1-t,y0+t),down=(x0+t,y1-t,x1-t,y1),left=(x0,y0+t,x0+t,y1-t),right=(x1-t,y0+t,x1,y1-t)).items():
        h={'up':(x0-e,y0-e,x1+e,y0+t),'down':(x0-e,y1-t,x1+e,y1+e),'left':(x0-e,y0-e,x0+t,y1+e),'right':(x1-t,y0-e,x1+e,y1+e)}[k]
        s.add('nul:'+k,mask,b,h)
    s.add('dpad_area',None,(x0,y0,x1,y1),(x0-e,y0-e,x1+e,y1+e),mod=1.4)
def grow(b,l=0,t=0,r=0,d=0):return(b[0]-l,b[1]-t,b[2]+r,b[3]+d)
# ---------- DS art ----------
K=1080/414
P=rend(D+'iphone_edgetoedge_portrait.pdf',1080);pa=A(P)
rows=np.array([pa[y,535:546].mean(0) for y in range(pa.shape[0])]);
for c in range(3): rows[:,c]=np.convolve(np.pad(rows[:,c],30,'edge'),np.ones(61)/61,'valid')
def pinkbody(w,h):
    y=np.linspace(0,1,h)[:,None,None];return np.repeat(np.array([248,212,218.])*(1-y)+np.array([231,184,190.])*y,w,1)
def stamp(dst,art,ref,src,cx,cy,sc,fe=14,kind=None):
    """move a piece of art onto a new body, keeping its shading relative to the body colour"""
    x0,y0,x1,y1=map(int,src);p=np.clip(art[y0:y1,x0:x1]/ref(y0,y1),0,1.25)
    w,h=round((x1-x0)*sc),round((y1-y0)*sc)
    p=np.stack([np.asarray(Image.fromarray(p[...,c].astype('f4')).resize((w,h),Image.LANCZOS)) for c in range(3)],-1)
    a=np.minimum.outer(np.minimum(np.arange(h),np.arange(h)[::-1]),np.minimum(np.arange(w),np.arange(w)[::-1]))
    a=np.clip(a/fe,0,1)
    if kind=='small':
        yy,xx=np.mgrid[:h,:w];a=np.clip((39-np.hypot(xx-w/2,yy-h/2)/sc)/7,0,1)
    if kind=='circle':
        yy,xx=np.mgrid[:h,:w];a=np.clip((95-np.hypot(xx-w/2,yy-h/2)/sc)/12,0,1)
    if kind=='cross':
        q=215*sc;m=cross((w,h),(w/2-q,h/2-q,w/2+q,h/2+q),.355).filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(5))
        a=np.minimum(a,np.clip(np.asarray(m)/255.*1.15,0,1))
    a=a[...,None];X,Y=round(cx-w/2),round(cy-h/2)
    ys,xs=max(0,-Y),max(0,-X);ye,xe=min(h,dst.shape[0]-Y),min(w,dst.shape[1]-X)
    t=dst[Y+ys:Y+ye,X+xs:X+xe];q=p[ys:ye,xs:xe];b=a[ys:ye,xs:xe]
    t[:]=np.clip(t*(1-b)+t*q*b,0,255)
pref=lambda a,b:rows[a:b][:,None,:]
def icon(im,key,cx,cy,col,h=24,al=.9):
    """symbols for the two extra buttons (drawn here, not Delta art)"""
    f=8;W=64;ic=Image.new('L',(W*f,40*f),0);d=ImageDraw.Draw(ic);q=lambda *v:[t*f for t in v];o=20-h/2
    if key=='r3':
        for x in(q(4,o,22,19),q(4,21,22,40-o),q(32,13,45,27),q(47,13,60,27)):d.rectangle(x,outline=255,width=int(2.6*f))
    else:
        for x in(11,31):d.polygon(q(x,o,x,40-o,x+20,20),fill=255)
    t=np.asarray(ic.resize((W,40),Image.LANCZOS))[...,None]/255.*al;x,y=round(cx-W/2),round(cy-20)
    z=im[y:y+40,x:x+W];z[:]=z*(1-t)+t*col
def ds_extra(s,im,key,cx,cy,hit,sc=1.):
    """same round button as START, with a symbol where the label goes"""
    x=cx-34*sc;stamp(im,pa,pref,(440,2188,520,2268),x,cy,sc,1,'small');icon(im,key,cx+28*sc,cy,255.)
    r=20*K/2*sc;b=(x-r,cy-r,x+r,cy+r);s.add(key,shape_mask((s.w,s.h),b,'circle'),b,hit)
def gba_extra(s,im,key,cx,cy,r,ly,black,hit):
    gplace(s,im,key,'start_select',(cx-r,cy-r,cx+r,cy+r),black,hit);icon(im,key,cx,ly,205. if black else 0.,22,1.)
CUTS=[(1665,18),(2172,24)]   # (first row, count): empty shell between the shoulders / d-pad and d-pad / start
def ds_portrait(gap):
    s=Skin(1080,LONG);game=1536+(64 if gap else 0);hb=int(np.ceil(game/MIN_P*LONG))
    im=np.zeros((LONG,1080,3))
    src=pa[1539:2339].copy()
    # drop empty shell rows (between d-pad and start) to win space
    cuts=CUTS if gap else []
    ymap=np.arange(1539,2339)
    for y,n in cuts:
        i=int(np.searchsorted(ymap,y));f=4
        for j in range(f): src[i-f+j]=src[i-f+j]*(1-j/f)+src[i-f+j+n]*(j/f)
        src=np.delete(src,range(i,i+n),0);ymap=np.delete(ymap,range(i,i+n))
    H=LONG-hb;src=src[:H];im[hb:hb+len(src)]=src
    if len(src)<H: im[hb+len(src):]=src[-1]
    yy=np.arange(hb);im[:hb]=np.array([248,214,220.])+(src[2,8]-np.array([248,214,220.]))*(yy/hb)[:,None,None]
    s.holes=[(SIDE,0,1080-SIDE,hb)]
    im[:hb,SIDE-3:SIDE]=[52,12,24];im[:hb,1080-SIDE:1083-SIDE]=[52,12,24]
    s.bar=None
    if gap:
        c=800/2360*LONG;b0,b1=round(c-16),round(c+16)
        im[b0:b1,SIDE:1080-SIDE]=np.linspace([246,208,214],[226,180,187],b1-b0)[:,None,:];im[b0:b0+3,SIDE:1080-SIDE]=im[b1-3:b1,SIDE:1080-SIDE]=[52,12,24]
        s.holes=[(SIDE,0,1080-SIDE,b0),(SIDE,b1,1080-SIDE,hb)]
    s.img=im;sz=(1080,LONG)
    Y=lambda y:hb+int(np.searchsorted(ymap,y))
    u=lambda x,y,w,h:(x*K,Y(y*K),(x+w)*K,Y((y+h)*K))
    b=u(18,650,165,165);dpad(s,b,cross(sz,b,.355))
    for k,x,y in(('a',336,703),('b',280,759),('x',280,647),('y',224,703)):
        b=u(x,y,60,60);g=16;s.add(k,shape_mask(sz,grow(b,-2,-2,-2,-2),'circle'),b,grow(b,g,g,g,g),'radial')
    b=(75,hb+2,430,Y(1632));s.add('l',shape_mask(sz,b,'rect'),b,(0,hb,450,Y(1660)))
    b=(650,hb+2,1005,Y(1632));s.add('r',shape_mask(sz,b,'rect'),b,(630,hb,1080,Y(1660)))
    for k,x,h in(('menu_toggle',25,(0,330)),('start',174,(360,650)),('select',369,(800,1080))):
        b=u(x,844,20,20);s.add(k,shape_mask(sz,b,'circle'),b,(h[0],b[1]-25,h[1],LONG))
    ds_extra(s,im,'r3',540,(hb+Y(1632))//2+2,(462,hb+4,618,Y(1660)))
    y=Y(854*K);ds_extra(s,im,'toggle_fast_forward',726,y,(655,y-50,795,LONG))
    return s
def ds_landscape():
    s=Skin(LONG,1080);sz=(LONG,1080);hx=int((.5-1024/MIN_L)*LONG);im=pinkbody(LONG,1080)
    s.holes=[(hx,0,LONG-hx,769)];im[:773,hx-4:LONG-hx+4]=[52,12,24]
    O=A(rend(DO+'iphone_edgetoedge_landscape.pdf',round(896*2.6)));k=2.6;off=O.shape[0]
    lref=lambda a,b:O[a:b,round(50*k):round(50*k)+1]
    # shoulders sit against the screen edge
    for key,x,cx,src in(('l',69,hx-52,(67,64.3,108.6,214.5)),('r',788,LONG-hx+52,(788.4,64.3,830,214.5))):
        X0,Y0,X1,Y1=[v*k for v in src];p=O[int(Y0):int(Y1),int(X0):int(X1)]/lref(int(Y0),int(Y1))
        h,w=p.shape[:2];fe=np.minimum.outer(np.minimum(np.arange(h),np.arange(h)[::-1]),(np.arange(w) if key=='l' else np.arange(w)[::-1]))
        a=np.clip(fe/3,0,1)[...,None];xx=hx-w if key=='l' else LONG-hx;t=im[166:166+h,xx:xx+w];t[:]=np.clip(t*(1-a)+t*np.clip(p,0,1.2)*a,0,255)
        b=(hx-104,150+7*k,hx-2,150+155*k) if key=='l' else (LONG-hx+2,150+7*k,LONG-hx+104,150+155*k)
        s.add(key,shape_mask(sz,b,'rect'),b,(0,0,hx,640) if key=='l' else (LONG-hx,0,LONG,640))
    sc=.674;c=(215,926);r=430*sc/2
    stamp(im,pa,pref,(262-240,1911-240,262+240,1911+240),*c,sc,14,'cross');b=(c[0]-r,c[1]-r,c[0]+r,c[1]+r);dpad(s,b,cross(sz,b,.355))
    s.btn=[(a,m,bx,(h[0],max(h[1],773),h[2],h[3]),q,z) for a,m,bx,h,q,z in s.btn if a not in'lr']+[z for z in s.btn if z[0] in'lr']
    sc=.72;r=78*sc;cx=LONG-225
    for key,ux,uy,dx,dy in(('x',310,677,0,-90),('b',310,789,0,90),('y',254,733,-128,0),('a',366,733,128,0)):
        X,Y=ux*K,uy*K;stamp(im,pa,pref,(X-96,Y-96,X+96,Y+96) if key!='a' else (X-96,Y-96,X+96,Y+96),cx+dx,926+dy,sc,10,'circle')
        b=(cx+dx-r,926+dy-r,cx+dx+r,926+dy+r);g=14
        s.add(key,shape_mask(sz,grow(b,-1,-1,-1,-1),'circle'),b,grow(b,g,min(g,b[1]-773),g,g),'radial')
    for key,(x0,x1),bx,cx in(('menu_toggle',(45,250),25,560),('start',(434,650),174,860),('select',(800,1040),369,1650)):
        stamp(im,pa,pref,(x0,2180,x1,2280),cx,926,1.15);q=1.15
        X0=cx-(x1-x0)*q/2+(bx*K-x0)*q;Y0=926-50*q+(844*K*2339/(896*K)-2180)*q;b=(X0,Y0,X0+20*K*q,Y0+20*K*q)
        s.add(key,shape_mask(sz,b,'circle'),b,(cx-148,800,cx+148,1080))
    ds_extra(s,im,'toggle_fast_forward',1130,926,(1020,800,1250,1080),1.15)
    ds_extra(s,im,'r3',1360,926,(1255,800,1490,1080),1.15)
    s.img=im;return s
# ---------- GBA art ----------
GP=A(rend(G+'iphone_edgetoedge_portrait.pdf',1080));Q=1080/320
def gb(n,w):return rend(G+f'iphone_{n}.pdf',round(w))
def tone(i,black,keep=False):
    a=np.asarray(i).astype(float).copy()
    if black and not keep:
        v=a[...,:3].mean(-1);a[...,:3]=(v**1.5/255**.5*.52)[...,None]
    return Image.fromarray(a.astype('u1'))
def label(x0,y0,x1,y1):
    c=GP[y0:y1,x0:x1].max(-1);return np.clip(1-c/np.percentile(c,90),0,1)
def gplace(s,im,key,name,box,black,hit,kind='rect',shadow=True):
    w,h=box[2]-box[0],box[3]-box[1];p=tone(gb(name,w),black,name=='menu').resize((round(w),round(h)),Image.LANCZOS);X,Y=round(box[0]),round(box[1])
    m=Image.new('L',(s.w,s.h),0);m.paste(p.getchannel('A'),(X,Y))
    if shadow:
        rim=np.asarray(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2)))/255.
        sh=Image.new('L',(s.w,s.h),0);sh.paste(p.getchannel('A'),(X,Y+16));sh=np.asarray(sh.filter(ImageFilter.GaussianBlur(14)))/255.
        im*=(1-.45*sh)[...,None];im*=(1-.75*rim)[...,None]
    a=np.asarray(m)[...,None]/255.;q=Image.new('RGB',(s.w,s.h));q.paste(p.convert('RGB'),(X,Y));im[:]=im*(1-a)+A(q)*a
    if key=='dpad':dpad(s,box,m)
    else:s.add(key,m,box,hit,kind)
    return m
def charcoal(a):
    v=60*(a[...,2]/237)**1.4;t=np.clip((a[...,1]-60)/195,0,1)
    return np.stack([v*(1-t)+235*t,v*(1-t)+235*t,v*1.06*(1-t)+235*t],-1)
def gba_portrait(black):
    s=Skin(1080,LONG);y0=LONG-GP.shape[0];im=np.zeros((LONG,1080,3));g=GP.copy()
    if black:
        g=charcoal(g)
        for x0,x1 in((40,130),(390,505),(585,690)):
            y=slice(800,850);t=label(x0,800,x1,850)[...,None];bg=g[798:799,x0:x1];g[y,x0:x1]=bg*(1-t)+205*t
    im[y0:]=g;s.holes=[(0,0,1080,y0)]
    u=lambda x,y,w,h:(x*Q,y0+y*Q,(x+w)*Q,y0+(y+h)*Q)
    b=u(15,61,128,128);gplace(s,im,'dpad','dpad',b,black,None,shadow=False)
    for k,x,y in(('a',249,74),('b',180,120)):
        b=u(x,y,56,56);gplace(s,im,k,k,b,black,grow(b,24,24,24,24),'radial',False)
    b=u(242.5-15,125-15,0,0);cx,cy=242.5*Q,y0+125*Q;s.add('a|b',None,(cx-52,cy-52,cx+52,cy+52),(cx-52,cy-52,cx+52,cy+52),'radial')
    b=u(0,2,107.5,30);gplace(s,im,'l','l',b,black,(0,y0,430,b[3]+40),shadow=False)
    b=u(212.5,2,107.5,30);gplace(s,im,'r','r',b,black,(650,y0,1080,b[3]+40),shadow=False)
    for k,n,x,h in(('start','start_select',181,(545,760)),('select','start_select',125,(360,540)),('menu_toggle','menu',17,(0,190))):
        b=u(x,215,17,17);gplace(s,im,k,n,b,black,(h[0],b[1]-20,h[1],LONG),shadow=False)
    y=y0+223.5*Q;gba_extra(s,im,'toggle_fast_forward',268,y,17*Q/2,y0+825,black,(200,y-50,350,LONG))
    s.img=im;return s
def gba_landscape(black):
    s=Skin(LONG,1080);px=int((.5-720/MIN_L)*LONG);im=np.zeros((1080,LONG,3))
    y=np.linspace(0,1,1080)[:,None,None];body=np.array([131,35,237.])*(1-y)+np.array([69,1,163.])*y
    im[:]=np.repeat(body,LONG,1)
    if black: im=charcoal(im)
    im[:,px-3:LONG-px+3]*=.25
    s.holes=[(px,0,LONG-px,1080)];c=px/2
    b=(c-195,610-195,c+195,610+195);gplace(s,im,'dpad','dpad',b,black,None)
    s.btn=[(k,m,bx,(max(h[0],0),h[1],min(h[2],px),h[3]),q,z) for k,m,bx,h,q,z in s.btn]
    ra=88;ac=(LONG-px+325,530);bc=(LONG-px+130,680)
    for k,(x,y_) in(('a',ac),('b',bc)):
        b=(x-ra,y_-ra,x+ra,y_+ra);gplace(s,im,k,k,b,black,grow(b,min(24,b[0]-(LONG-px)),24,24,24),'radial')
    x,y_=(ac[0]+bc[0])/2,(ac[1]+bc[1])/2;s.add('a|b',None,(x-45,y_-45,x+45,y_+45),(x-45,y_-45,x+45,y_+45),'radial')
    h=390*30/107.5
    b=(0,0,390,h);gplace(s,im,'l','l',b,black,(0,0,px,h+110))
    b=(LONG-390,0,LONG,h);gplace(s,im,'r','r',b,black,(LONG-px,0,LONG,h+110))
    for k,n,x,(l0,l1),hh in(('menu_toggle','menu',125,(40,130),(0,215)),('select','start_select',LONG-px+130,(390,505),(LONG-px,LONG-c)),('start','start_select',LONG-c+100,(585,690),(LONG-c,LONG))):
        b=(x-32,900-32,x+32,900+32);gplace(s,im,k,n,b,black,(hh[0],840,hh[1],1080))
        t=label(l0,800,l1,850)[...,None];X=round(x-(l1-l0)/2)
        ys,xs=np.where(t[...,0]>.4);X=round(x-(xs.min()+xs.max())/2);r=im[952:1002,X:X+l1-l0];r[:]=r*(1-t)+(205 if black else 0)*t
    gba_extra(s,im,'toggle_fast_forward',310,900,32,977,black,(220,840,px,1080))
    s.img=im;return s
def dsblack(a):
    L=a@np.array([.3,.59,.11])/255;mn=a.min(-1)/255;sat=(a.max(-1)-a.min(-1))/255
    v=.155*(L/.80)**2.2;t=np.clip((mn-.80)/.1,0,1)*np.clip((.10-sat)/.06,0,1)
    v=v*(1-t)+.82*t;v=np.clip(v,.0,1)*255;return np.stack([v,v,v*1.05],-1)
# ---------- write ----------
def save(name,parts,black,press):
    L=['# Delta skin for RetroArch. Artwork by the Delta project (github.com/rileytestut).',
       '# Rearranged/recoloured from the originals, 2026. AGPL-3.0, see COPYING and README.md.',
       '# Settings needed: Overlay Opacity 100%, Auto-Scale Overlay OFF, integer scale ON.','overlays = 2','']
    for i,(o,s) in enumerate(parts):
        norm=dsblack(s.img) if (black and 'ds' in name) else s.img
        if black and 'ds' in name:   # engraved L/R letters: make them light
            for key,m,b,*_ in s.btn:
                if key in('l','r'):
                    X,Y=round((b[0]+b[2])/2),round((b[1]+b[3])/2);z=norm[Y-24:Y+24,X-20:X+20]
                    f=np.median(z);t=np.clip((f*.93-z.mean(-1))/(f*.18),0,1)[...,None];z[:]=z*(1-t)+185*t
        dark=norm.copy()
        for key,m,*_ in s.btn:
            if m is not None and not key.startswith('nul:') or key=='nul:up':
                a=np.array(m)[...,None]/255.
                if key=='nul:up':   # the middle of the d-pad has no pressed state
                    q=next(z[2] for z in s.btn if z[0]=='dpad_area');t=(q[2]-q[0])/3;a[round(q[1]+t):round(q[3]-t),round(q[0]+t):round(q[2]-t)]=0
                dark=dark*(1-a*press)
        al=np.full((s.h,s.w),255,'u1')
        for x0,y0,x1,y1 in s.holes: al[y0:y1,x0:x1]=0
        pre=f'{name}-{o}';base=np.dstack([np.clip(dark,0,255).astype('u1'),al]);base[al==0]=0
        Image.fromarray(base).save(f'{OUT}/img/{pre}.png',optimize=True)
        e=f'overlay{i}'
        L+=[f'{e}_name = "{o}"',f'{e}_overlay = "img/{pre}.png"',f'{e}_full_screen = true',f'{e}_normalized = true',f'{e}_aspect_ratio = {s.w/s.h:.6f}',f'{e}_range_mod = 1.3',f'{e}_alpha_mod = 0.0',f'{e}_descs = {len(s.btn)+1}','']
        for j,(key,m,b,h,shape,mod) in enumerate(s.btn):
            d=f'{e}_desc{j}'
            if m is not None: b=(round(b[0])-3,round(b[1])-3,round(b[2])+3,round(b[3])+3) if not key.startswith('nul:') else tuple(map(round,b))
            b=(max(b[0],0),max(b[1],0),min(b[2],s.w),min(b[3],s.h))
            cx,cy,rx,ry=(b[0]+b[2])/2,(b[1]+b[3])/2,(b[2]-b[0])/2,(b[3]-b[1])/2
            h=(max(h[0],0),max(h[1],0),min(h[2],s.w),min(h[3],s.h))
            L.append(f'{d} = "{key.split(":")[0]},{cx/s.w:.6f},{cy/s.h:.6f},{shape},{rx/s.w:.6f},{ry/s.h:.6f}"')
            if m is not None:
                x0,y0,x1,y1=b;n=f'{pre}-{key.split(":")[-1].replace("menu_toggle","menu").replace("toggle_fast_forward","ff").replace("r3","layout")}.png'
                Image.fromarray(np.dstack([np.clip(norm[y0:y1,x0:x1],0,255).astype('u1'),np.asarray(m)[y0:y1,x0:x1]])).save(f'{OUT}/img/{n}',optimize=True)
                L.append(f'{d}_overlay = "img/{n}"')
            for q,v in(('left',(cx-h[0])/rx),('right',(h[2]-cx)/rx),('up',(cy-h[1])/ry),('down',(h[3]-cy)/ry)): L.append(f'{d}_reach_{q} = {v:.4f}')
            if key=='dpad_area': L.append(f'{d}_range_mod = 1.4')
        d=f'{e}_desc{len(s.btn)}';L+=['# rotation helper, no touch area',f'{d} = "overlay_next,0.5,0.5,rect,0.001,0.001"',f'{d}_reach_x = 0.0',f'{d}_reach_y = 0.0',f'{d}_next_target = "{parts[1-i][0]}"','']
    open(f'{OUT}/{name}.cfg','w').write('\n'.join(L))
land=ds_landscape();p0=ds_portrait(False);p1=ds_portrait(True)
for bl in(0,1):
    x='-black' if bl else ''
    save('delta-ds-nogap'+x,[('portrait',p0),('landscape',land)],bl,.45 if bl else .25)
    save('delta-ds-gap'+x,[('portrait',p1),('landscape',land)],bl,.45 if bl else .25)
    save('delta-gba'+x,[('landscape',gba_landscape(bl)),('portrait',gba_portrait(bl))],bl,.45 if bl else .4)
