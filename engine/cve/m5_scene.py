"""Module 5 - Cinematic Scene Generator: procedural noir renderer (1920s Alexandria night). 1080x1920 final, 2x supersampled."""
import math, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from . import m4_motion as M
from .m3_character import fk, draw_figure, CH
W,H,SS=1080,1920,2
GY=H*0.70
DOOR_X=1500.0
_rng=np.random.default_rng(7)
_noise=None
def fog_tex():
    global _noise
    if _noise is None:
        small=_rng.random((24,14)).astype("float32")
        im=Image.fromarray((small*255).astype("uint8")).resize((W//2,H//2),Image.BICUBIC).filter(ImageFilter.GaussianBlur(18))
        _noise=np.asarray(im).astype("float32")/255.0
    return _noise
_vig=None
def vignette():
    global _vig
    if _vig is None:
        y,x=np.mgrid[0:H,0:W].astype("float32"); d=np.sqrt(((x-W/2)/(W*0.62))**2+((y-H/2)/(H*0.62))**2)
        _vig=np.clip(1.25-0.62*d**1.8,0.35,1.0)[...,None]
    return _vig
def lerp3(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def sky_array(mood, moon_xy):
    top=lerp3((8,16,34),(30,34,66),mood["dawn"]); hor=lerp3((38,70,92),(220,150,120),mood["dawn"])
    ys=np.linspace(0,1,H//2,dtype="float32")[:,None,None]**0.8
    arr=np.array(top,dtype="float32")*(1-ys)+np.array(hor,dtype="float32")*ys
    arr=np.repeat(np.repeat(arr,2,0),W,1) if False else np.broadcast_to(arr,(H//2,W//2,3)).copy()
    return arr  # half-res
def add_glow(a, x,y,r,col,inten,sy=1.0):
    """additive radial glow into float array a (H,W,3) at native res"""
    x0,x1=int(max(0,x-r)),int(min(W,x+r)); y0,y1=int(max(0,y-r*sy)),int(min(H,y+r*sy))
    if x1<=x0 or y1<=y0: return
    yy,xx=np.mgrid[y0:y1,x0:x1].astype("float32")
    d=np.sqrt(((xx-x)/r)**2+((yy-y)/(r*sy))**2); f=np.clip(1-d,0,1)**2.2*inten
    a[y0:y1,x0:x1]+=f[...,None]*np.array(col,dtype="float32")
def build_bg(cfg):
    pass
def walk_speed(hz,spec_prop=108,amp=27): return 2*hz*2*spec_prop*math.sin(math.radians(amp))
def render(cfg, t):
    """cfg: dict with 'cam'(t)->(cx,cy,z,shake), 'actors'(t)->list, 'lights', 'mood', 'extra'(d,k,tr,t,glows) hooks."""
    cx,cy,z,sh=cfg["cam"](t); mood=cfg["mood"]
    sx,sy=(M.handheld(t,sh,cfg.get("seed",0)) if sh else (0,0)); cx+=sx/ max(z,.1); cy+=sy/max(z,.1)
    k=SS
    def trp(p): return lambda x,y:(W/2+(x-cx*p)*z*(1 if p==1 else 1)+0, GY+(y-cy*p)*z)
    tr=trp(1.0)
    sky=sky_array(mood,None); base=Image.fromarray(np.clip(sky,0,255).astype("uint8")).resize((W*k,H*k),Image.BILINEAR)
    d=ImageDraw.Draw(base)
    glows=[]  # (x,y,r,col,inten,sy) in screen px
    # moon + stars (very slow parallax)
    mx,my=W*0.78-cx*0.02*z, H*0.16-cy*0.02*z
    r=60*z**0.3
    if mood["dawn"]<0.6:
        d.ellipse([(mx-r)*k,(my-r)*k,(mx+r)*k,(my+r)*k],fill=(214,226,236)); glows.append((mx,my,380,(70,100,140),0.45,1.0))
        rr=random.Random(3)
        for i in range(60):
            x=rr.random()*W; y=rr.random()*H*0.42; b=int(120+rr.random()*120*(1-mood["dawn"]))
            d.ellipse([x*k,y*k,(x+2.2)*k,(y+2.2)*k],fill=(b,b,b+10))
    else:
        glows.append((W*0.5,GY-380*z,900,(255,160,110),0.7,0.6))
    # building layers
    layers=[(0.18,(30,48,68),(520,330,900),0,False),(0.45,(24,38,56),(420,420,1100),1,False),(1.0,(20,28,42),(540,520,820),2,True)]
    tint=mood["dawn"]
    for p,col,(bw,hmin,hmax),li,street in layers:
        col=lerp3(col,tuple(min(255,c*2.4+30) for c in col),tint*0.55)
        trl=trp(p); lo=int((cx*p-W/2/z-bw)//bw); hi=int((cx*p+W/2/z+bw)//bw)+1
        for i in range(lo,hi+1):
            rg=random.Random(i*977+li*131)
            h=hmin+rg.random()*(hmax-hmin)*(0.55 if li==0 else 1); x0=i*bw; x1=x0+bw*(0.92+rg.random()*0.1)
            hh=h*(1.0 if li else 1.2)
            A=trl(x0,0); B=trl(x1,-hh)
            d.rectangle([A[0]*k,B[1]*k,B[0]*k,(H)*k],fill=col)
            if li==0 and rg.random()<0.55:  # domes/minarets silhouettes
                mxc=(A[0]+B[0])/2; rr_=(B[0]-A[0])*0.22
                d.ellipse([(mxc-rr_)*k,(B[1]-rr_*1.2)*k,(mxc+rr_)*k,(B[1]+rr_*0.8)*k],fill=col)
                d.rectangle([(mxc-4)*k,(B[1]-rr_*2.4)*k,(mxc+4)*k,(B[1])*k],fill=col)
            s=(B[0]-A[0])
            if li>=1:
                rows=int(hh//210)
                for rrow in range(rows):
                    for cc in range(2 if li==1 else 2):
                        wx=x0+bw*(0.2+cc*0.46); wy=-(130+rrow*210)-(60 if li==2 else 0)
                        if li==2 and rrow==0 and abs((x0+bw*0.5)-DOOR_X)<bw*0.5: continue
                        pa=trl(wx,wy); pb=trl(wx+bw*0.22,wy-130)
                        lit=rg.random()<(0.28 if li==2 else 0.2)
                        wc=(255,196,120) if lit else tuple(int(c*0.55) for c in col)
                        if lit:
                            fl=0.82+0.18*math.sin(t*(3+rg.random()*4)+i*2+rrow)
                            wc=tuple(int(c*fl) for c in wc); glows.append(((pa[0]+pb[0])/2,(pa[1]+pb[1])/2,170*z*p**0.3,(255,170,90),0.22*fl*(1 if li==2 else .5),1.0))
                        d.rectangle([pa[0]*k,pb[1]*k,pb[0]*k,pa[1]*k],fill=wc)
                        d.pieslice([pa[0]*k,(pb[1]-(pb[0]-pa[0])/2)*k,pb[0]*k,(pb[1]+(pb[0]-pa[0])/2)*k],180,360,fill=wc)
                    if li==2 and rrow==1 and rg.random()<0.6:  # mashrabiya balcony
                        pa=trl(x0+bw*0.12,-(130+rrow*210)+30); pb=trl(x0+bw*0.88,-(130+rrow*210)-190)
                        d.rectangle([pa[0]*k,pb[1]*k,pb[0]*k,pa[1]*k],fill=tuple(int(c*0.8) for c in col))
                        for g in range(1,14):
                            gx=pa[0]+(pb[0]-pa[0])*g/14; d.line([(gx*k,pb[1]*k),(gx*k,pa[1]*k)],fill=tuple(int(c*1.5) for c in col),width=max(1,int(2*k*z)))
            if street:
                # edge rim from lanterns (right edge)
                d.line([(B[0]*k,B[1]*k),(B[0]*k,H*k)],fill=lerp3((38,48,66),(120,90,70),tint),width=max(2,int(4*z*k)))
    # door of interest
    dop=cfg.get("door_open",0.0)
    a=tr(DOOR_X-120,0); b=tr(DOOR_X+120,-370)
    d.rectangle([a[0]*k,b[1]*k,b[0]*k,a[1]*k],fill=(30,20,16)); d.pieslice([a[0]*k,(b[1]-(b[0]-a[0])/2)*k,b[0]*k,(b[1]+(b[0]-a[0])/2)*k],180,360,fill=(30,20,16))
    if dop>0:
        wdt=(b[0]-a[0])*0.5*dop; cxd=(a[0]+b[0])/2
        d.rectangle([(cxd-wdt)*k,(b[1]+10)*k,(cxd+wdt)*k,a[1]*k],fill=(255,190,110)); glows.append((cxd,(a[1]+b[1])/2,520*z,(255,170,90),0.8*dop,1.3))
        glows.append((cxd,a[1]+20*z,420*z,(255,160,80),0.55*dop,0.35))
    # ground
    g0=tr(0,0)[1]
    d.rectangle([0,g0*k,W*k,H*k],fill=lerp3((12,16,24),(54,46,52),tint))
    for j in range(1,14):  # cobble perspective lines
        yy=g0+ (j**1.7)*14*z
        if yy<H: d.line([(0,yy*k),(W*k,yy*k)],fill=lerp3((20,26,36),(70,60,64),tint),width=max(1,int(2*k)))
    off=(cx*z)%160
    for j in range(-8,10):
        x=W/2+ (j*160 - off)
        d.line([(x*k,g0*k),((x+(x-W/2)*0.9)*k,H*k)],fill=lerp3((18,24,32),(62,54,58),tint),width=max(1,int(2*k)))
    # street lanterns (world)
    lamp_xs=[i*820.0+300 for i in range(int((cx-1400)//820),int((cx+1400)//820)+3)]
    for lx in lamp_xs:
        if cfg.get("no_lamps"): break
        pa=tr(lx,0); pb=tr(lx,-330)
        d.line([(pa[0]*k,pa[1]*k),(pb[0]*k,pb[1]*k)],fill=(8,10,14),width=max(2,int(7*z*k)))
        fl=0.85+0.15*math.sin(t*9+lx)+0.08*math.sin(t*23+lx*2)
        lw=16*z
        d.rectangle([(pb[0]-lw)*k,(pb[1]-30*z)*k,(pb[0]+lw)*k,pb[1]*k],fill=(255,int(200*fl),120))
        glows.append((pb[0],pb[1]-14*z,420*z,(255,170,86),0.95*fl*cfg.get("lamp_gain",1.0),1.0))
        glows.append((pa[0],pa[1]+10*z,300*z,(255,150,70),0.38*fl,0.22))  # pool on ground
    # actors & props
    ex=cfg.get("extra")
    if ex: ex(d,k,tr,t,glows)
    for act in cfg["actors"](t):
        J=act["J"]; held=draw_figure(d,{**J,"f":act["facing"]},act["name"],t,k,tr,moving=act.get("moving",0.0),held=act.get("held"))
        if held: glows.append((held[0],held[1],360*z,(255,180,100),0.95,1.0))
        for g in act.get("glints",[]): glows.append(g)
    img=base.resize((W,H),Image.LANCZOS)
    a=np.asarray(img).astype("float32")
    for gx,gy,gr,gc,gi,gs in glows: add_glow(a,gx,gy,gr,gc,gi*255/255*1.0,gs)
    # fog
    fg=fog_tex(); fgf=np.kron(fg,np.ones((2,2),dtype="float32")); sh_=int(t*cfg.get("fog_speed",22))
    fgf=np.roll(fgf,sh_,axis=1); hy=np.clip((np.arange(H)[:,None]-GY*0.55)/ (H*0.4),0,1)
    fa=(fgf*0.9)*(0.18+0.55*hy)*mood["fog"]
    fcol=np.array(lerp3((74,96,118),(240,190,170),tint),dtype="float32")
    a=a*(1-fa[...,None])+fcol*fa[...,None]
    # grade: teal shadows / warm highlights
    lum=a.mean(axis=2,keepdims=True)/255.0
    a=a*np.array([0.90,1.0,1.08],dtype="float32")*(1-lum)+a*np.array([1.10,1.0,0.88],dtype="float32")*lum
    a=a*vignette()
    a+=np.random.default_rng(abs(int(t*1000))).normal(0,3.2,(H,W,1)).astype("float32")
    return Image.fromarray(np.clip(a,0,255).astype("uint8"))
