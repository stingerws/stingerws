"""Shot recipes: story shot kind -> render config (camera path, actors, props, mood, sfx cues)."""
import math, numpy as np
from PIL import Image, ImageDraw
from . import m4_motion as M, m5_scene as S
from .m3_character import fk, CH
GY=S.GY
def person(name,x,pose,ph=0.0,bob=0.0,facing=1,**kw):
    J=fk(pose,CH[name],(x,-215),facing,bob=bob); return dict(name=name,J=J,facing=facing,**kw)
def walker(name,x0,speed,t,tired=0.0,facing=1,hz_scale=1.0):
    p,ph,bob=M.walk_pose(t,tired,hz_scale); x=x0+facing*speed*t
    return person(name,x,p,ph,abs(math.sin(ph))*bob,facing,moving=0.9)
def gold_extra(d,k,tr,t,glows):pass
# ---------- 1. HOOK: macro gold bracelet (no world) ----------
def render_gold(t,dur):
    W,H=S.W,S.H; k=2; u=min(1,t/dur)
    z=1.0+0.45*M.inout(u)
    img=Image.new("RGB",(W*k,H*k),(6,8,12)); d=ImageDraw.Draw(img)
    # dark folded cloth (wrap): sine ribbons
    for i in range(26):
        y0=H*k*(i/26); amp=30*k+i%5*12*k
        pts=[(x*k, y0+amp*math.sin(x/160+i*0.9+t*0.4)+ (i%3)*10*k) for x in range(-40,W+60,40)]
        c=int(10+ 10*math.sin(i*1.7)+i*0.8); d.polygon(pts+[(W*k,H*k),(0,H*k)] if False else pts+[(W*k,y0+140*k),(0,y0+140*k)],fill=(c,c+2,c+8))
    cx,cy=W*0.5-20*(1-u)*8, H*0.46; R=300*z*k; r=R*0.78; tilt=0.62+0.08*math.sin(t*1.4)
    # bracelet = elliptical ring (thick) with engraved pattern
    for layer,(col,off) in enumerate([((120,78,20),10),((196,142,46),5),((240,200,96),0)]):
        d.ellipse([cx*k-R,cy*k-R*tilt-off*k*0.0,cx*k+R,cy*k+R*tilt],outline=col,width=int((70-layer*14)*k*z/1.0))
    for i in range(36):
        a=2*math.pi*i/36; px=cx*k+math.cos(a)*(R-30*k*z); py=cy*k+math.sin(a)*(R*tilt-30*k*z)
        d.ellipse([px-5*k,py-5*k,px+5*k,py+5*k],fill=(120,80,24))
    img=img.resize((W,H),Image.LANCZOS); a=np.asarray(img).astype("float32")
    # sweeping glint (travels along ring) + dust in light
    ang=-math.pi*0.8+ M.smooth(min(1,t/1.5))*math.pi*1.05
    gx=cx+math.cos(ang)*(R/k*1.0-35*z); gy=cy+math.sin(ang)*(R/k*tilt-35*z)
    S.add_glow(a,gx,gy,520,(255,226,150),1.05,1.0)
    S.add_glow(a,gx,gy,90,(255,255,240),1.9,1.0)
    yy,xx=np.mgrid[0:H,0:W].astype("float32")
    for L,ln in((420,3),(260,2)):  # star rays
        a+=(np.clip(1-np.abs(yy-gy)/ln,0,1)*np.clip(1-np.abs(xx-gx)/L,0,1))[...,None]*np.array([255,240,190])*1.2*M.smooth(1-abs(t/dur*2-0.8))
        a+=(np.clip(1-np.abs(xx-gx)/ln,0,1)*np.clip(1-np.abs(yy-gy)/(L*0.8),0,1))[...,None]*np.array([255,240,190])*0.9
    rr=np.random.default_rng(5)
    for i in range(70):
        px=rr.random()*W; py=rr.random()*H; sz=1+rr.random()*2.4; px=(px+t*14*(i%5+1))%W; py=(py-t*10*(i%4+1))%H
        S.add_glow(a,px,py,6*sz,(255,220,150),0.9 if abs(px-gx)<500 else 0.25)
    # boom flash at t~0
    fl=max(0,1-t/0.28); a+=fl*95
    a*=S.vignette()*np.array([1.0,0.98,0.92]); a+=np.random.default_rng(abs(int(t*1000))).normal(0,3,(H,W,1))
    return Image.fromarray(np.clip(a,0,255).astype("uint8"))
# ---------- shot configs ----------
def cfg_street(dur):
    x0=-700
    def actors(t):
        w=walker("woman_wrap",x0,S.walk_speed(1.0,108,27)*0.98,t,hz_scale=0.95)
        w["glints"]=[]; 
        tw=int(t*14)%7
        hx,hy=S.__dict__.get("_dummy",(0,0)),0
        return [w]
    sp=S.walk_speed(1.0,108,27)*0.98
    cam=lambda t:(x0+sp*t+170+60*M.inout(t/dur),-150,1.62-0.2*M.inout(t/dur),3.5)
    c=dict(cam=cam,mood=dict(dawn=0.0,fog=0.75),actors=actors,seed=1.3)
    return c
def cfg_door(dur):
    xs=DOOR=S.DOOR_X; arrive=1.4; knock=(arrive+0.2, arrive+0.9); open_t=2.9; enter=(3.4,4.6); close_t=(5.0,6.0)
    def door_open(t):
        if t<open_t: return 0.0
        if t<close_t[0]: return M.inout((t-open_t)/0.7)
        return 1-M.inout((t-close_t[0])/(close_t[1]-close_t[0]))
    def actors(t):
        stop=DOOR-250
        if t<arrive:
            sp=S.walk_speed(1.0)*0.98; x=stop-(arrive-t)*sp; p,ph,bob=M.walk_pose(t); return [person("woman_wrap",x,p,ph,abs(math.sin(ph))*bob,1,moving=0.8)]
        if t<enter[0]:
            pose=dict(M.POSES["stand"]); 
            if knock[0]<=t<=knock[1]:
                kk=math.sin((t-knock[0])/(knock[1]-knock[0])*math.pi*3)**2; pose["ar_f"]=70+10*kk; pose["ab_f"]=60-30*kk
            return [person("woman_wrap",stop,pose,moving=0.1)]
        if t<enter[1]:
            u=(t-enter[0])/(enter[1]-enter[0]); p,ph,bob=M.walk_pose(t,0,0.9); x=stop+(DOOR-40-stop)*M.smooth(u)
            return [person("woman_wrap",x,p,ph,abs(math.sin(ph))*bob,1,moving=0.5)]
        return []
    def extra(d,k,tr,t,glows):
        # gold glint on her wrist while visible
        if t<enter[1]:
            for a in actors(t):
                h=tr(*a["J"]["hf"]); tw=0.5+0.5*math.sin(t*9)
                glows.append((h[0],h[1],70*S.__dict__.get('Z',1)+40,(255,214,120),0.9*tw+0.2,1.0))
    cam=lambda t:(DOOR-420+60*M.smooth(t/dur),-170,1.5+0.2*M.inout(t/dur),2.5)
    return dict(cam=cam,mood=dict(dawn=0.0,fog=0.7),actors=actors,door_open=None,extra=extra,seed=2.1,_door=door_open)
def cfg_police(dur):
    X0=4200.0
    def actors(t):
        o1=walker("officer_coat",X0-520,S.walk_speed(0.9,116,24)*0.9,t,tired=0.2,hz_scale=0.9); o1["held"]="lantern"
        p,ph,bob=M.walk_pose(t,0.2,0.9); pr=dict(p); pr["ar_f"]=62; pr["ab_f"]=20; pr["ar_b"]=-10
        J=fk(pr,CH["officer_coat"],(X0-520+S.walk_speed(0.9,116,24)*0.9*t,-215),1,bob=abs(math.sin(ph))*bob)
        o1=dict(name="officer_coat",J=J,facing=1,moving=0.8,held="lantern")
        # second officer stands at the bundle, crouched, looking down
        u=M.smooth((t-1.4)/1.3); pose=M.blend(M.POSES["stand"],M.POSES["kneel_reach"],u)
        o2=person("officer_coat",X0+520,pose,moving=0.1,facing=-1)
        return [o1,o2]
    def extra(d,k,tr,t,glows):
        a=tr(X0+380,0); b=tr(X0+300,-34)
        d.ellipse([(a[0]-70)*k,(a[1]-40)*k,(a[0]+70)*k,(a[1]+8)*k],fill=(16,14,18))  # dark bundle (implied, nothing graphic)
        glows.append((a[0],a[1]-10,260,(255,190,120),0.45*M.smooth((t-0.8)/1.4),0.45))
    cam=lambda t:(X0+(-120+240*M.inout(t/dur)),-150,1.45+0.2*M.inout(t/dur),4.5)
    return dict(cam=cam,mood=dict(dawn=0.0,fog=0.95),actors=actors,extra=extra,seed=3.7,lamp_gain=0.55,fog_speed=36)
def cfg_floor(dur):
    # interior: warm room, floorboards, camera dolly across; one board slightly raised
    def render(t):
        W,H=S.W,S.H; k=2; img=Image.new("RGB",(W*k,H*k),(20,14,12)); d=ImageDraw.Draw(img)
        u=t/dur; cam=-600+u*900; z=1.0+0.25*M.inout(u)
        # perspective boards (vanishing point top centre)
        vx,vy=W/2,H*0.30
        for i in range(-16,17):
            x_b=W/2+i*150*z-cam*0.2*z; x_t=vx+(x_b-vx)*0.12
            col=int(52+16*math.sin(i*2.7)); d.polygon([(x_b*k,H*k),((x_b+150*z)*k,H*k),((x_t+18)*k,vy*k),(x_t*k,vy*k)],fill=(col,int(col*0.66),int(col*0.45)))
            d.line([(x_b*k,H*k),(x_t*k,vy*k)],fill=(12,8,6),width=3*k)
        for j in range(1,10):
            y=vy+(H-vy)*(j/10)**1.9; d.line([(0,y*k),(W*k,y*k)],fill=(14,9,7),width=2*k)
        # the loose board: slightly lifted, dark gap, no detail
        lx=W/2+80-cam*0.15; ly=H*0.66; lw=330*z
        d.polygon([((lx-lw*0.5)*k,(ly+60)*k),((lx+lw*0.5)*k,(ly+60)*k),((lx+lw*0.34)*k,(ly-110)*k),((lx-lw*0.34)*k,(ly-110)*k)],fill=(70,48,32))
        gap=M.smooth((t-1.2)/1.0)*16
        d.polygon([((lx-lw*0.5)*k,(ly+60)*k),((lx+lw*0.5)*k,(ly+60)*k),((lx+lw*0.5)*k,(ly+60+gap)*k),((lx-lw*0.5)*k,(ly+60+gap)*k)],fill=(2,1,1))
        img=img.resize((W,H),Image.LANCZOS); a=np.asarray(img).astype("float32")
        lx_l=W*0.2+math.sin(t*1.3)*60+u*500; fl=0.85+0.15*math.sin(t*11)+0.07*math.sin(t*27)
        S.add_glow(a,lx_l,H*0.55,820,(255,170,90),1.15*fl,1.2); S.add_glow(a,lx_l,H*0.55,140,(255,230,170),0.7*fl,1.0)
        # passing shadow of legs (officer) sweeping across
        sx=W*(1.2-1.6*M.smooth((t-0.3)/(dur-0.6))); a[:, :, :]*=1-0.5*np.exp(-((np.arange(W)[None,:,None]-sx)/110)**2)
        a*=S.vignette()*np.array([1.0,0.95,0.88]); a+=np.random.default_rng(abs(int(t*1000))).normal(0,3,(H,W,1))
        return Image.fromarray(np.clip(a,0,255).astype("uint8"))
    return dict(custom=render)
def cfg_verdict(dur):
    # court / prison dawn: slow push through a barred window, no depiction of the act
    def render(t):
        W,H=S.W,S.H; k=2; u=t/dur; z=1+0.25*M.inout(u)
        top=S.lerp3((24,30,52),(210,140,110),0.4+0.5*u); bot=S.lerp3((70,60,76),(255,196,140),0.3+0.6*u)
        ys=np.linspace(0,1,H//2,dtype="float32")[:,None,None]; arr=np.array(top,dtype="float32")*(1-ys)+np.array(bot,dtype="float32")*ys
        img=Image.fromarray(np.clip(np.broadcast_to(arr,(H//2,W//2,3)),0,255).astype("uint8")).resize((W*k,H*k),Image.BILINEAR); d=ImageDraw.Draw(img)
        cxw,cyw=W/2,H*0.42; ww,hw=460*z,640*z
        # skyline far (Alexandria) seen through window
        for i in range(-3,12):
            rg=np.random.default_rng(i+40); x=cxw-ww+i*120*z-40; h=(90+rg.random()*190)*z
            d.rectangle([x*k,(cyw+hw*0.1-h)*k,(x+104*z)*k,(cyw+hw*0.5)*k],fill=(36,38,58))
        # wall with arched window cut
        wall=(18,16,20); d.rectangle([0,0,W*k,H*k],fill=None,outline=None)
        mask=Image.new("L",(W*k,H*k),255); md=ImageDraw.Draw(mask)
        md.rectangle([(cxw-ww/2)*k,cyw*k,(cxw+ww/2)*k,(cyw+hw/2)*k],fill=0); md.pieslice([(cxw-ww/2)*k,(cyw-ww/2)*k,(cxw+ww/2)*k,(cyw+ww/2)*k],180,360,fill=0)
        md.rectangle([(cxw-ww/2)*k,cyw*k,(cxw+ww/2)*k,(cyw+hw/2)*k],fill=0)
        wl=Image.new("RGB",(W*k,H*k),wall); img.paste(wl,(0,0),mask)
        d=ImageDraw.Draw(img)
        for i in range(1,5): x=cxw-ww/2+ww*i/5; d.rectangle([(x-6*z)*k,(cyw-ww/2*0.9)*k,(x+6*z)*k,(cyw+hw/2)*k],fill=(8,8,10))   # bars
        d.rectangle([(cxw-ww/2)*k,(cyw+hw/2-12)*k,(cxw+ww/2)*k,(cyw+hw/2+30)*k],fill=(10,10,12))
        img=img.resize((W,H),Image.LANCZOS); a=np.asarray(img).astype("float32")
        S.add_glow(a,cxw,cyw+hw*0.1,760*z,(255,170,120),0.9*(0.3+0.7*u),1.1)
        # light shaft on floor
        a*=S.vignette()*np.array([0.96,0.98,1.05]); a+=np.random.default_rng(abs(int(t*1000))).normal(0,3,(H,W,1))
        return Image.fromarray(np.clip(a,0,255).astype("uint8"))
    return dict(custom=render)
def cfg_end(dur):
    X0=7000.0
    out_t=dur*0.55
    def actors(t):
        p,ph,bob=M.walk_pose(t,0.6,0.8)
        return [person("woman_wrap",X0-120+S.walk_speed(0.8,108,20)*0.7*t,p,ph,abs(math.sin(ph))*bob,1,moving=0.5)]
    def extra(d,k,tr,t,glows):pass
    cam=lambda t:(X0+60+ 60*t, -150-260*M.inout(t/dur), 1.15-0.25*M.inout(t/dur), 1.5)
    dawn=lambda t: 0.0
    c=dict(cam=cam,mood=dict(dawn=0.0,fog=0.9),actors=actors,seed=5.5,fog_speed=14,lamp_gain=1.0)
    c["_lamp_out"]=out_t
    return c
RECIPES={"street":cfg_street,"door":cfg_door,"police":cfg_police,"floor":cfg_floor,"verdict":cfg_verdict,"end":cfg_end}
def render_shot(kind,t,dur,cache={}):
    if kind=="gold": return render_gold(t,dur)
    key=(kind,round(dur,3))
    if key not in cache: cache[key]=RECIPES[kind](dur)
    c=cache[key]
    if "custom" in c: return c["custom"](t)
    if kind=="door":
        c["door_open"]=c["_door"](t)
    if kind=="end":
        lo=c["_lamp_out"]; c["lamp_gain"]=1.0 if t<lo else max(0,1-(t-lo)/0.35)*0.9+0.0
        c["mood"]=dict(dawn=min(0.85,max(0,(t-lo)/ (dur-lo)))*0.9,fog=0.9)
    return S.render(c,t)
