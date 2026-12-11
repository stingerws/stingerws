"""Module 3 - Character Consistency Engine.
Single source of truth for every character (palette, proportions, costume). Rendering reads ONLY from here,
so a character cannot drift between shots. QC (m8) re-checks palette presence in rendered frames."""
import json, math, pathlib
from .m4_motion import KEYS
CH = json.loads((pathlib.Path(__file__).resolve().parent.parent/"libraries"/"characters_noir.json").read_text())
def rad(a): return math.radians(a)
def fk(pose, spec, hip, facing=1, bob=0.0, sway=0.0):
    """Forward kinematics. Screen coords, y down. Returns joint dict. Foot contact is solved so lowest point == ground(0)."""
    P=spec["proportions"]; f=facing
    def leg(th,bd):
        knee=(hip[0]+f*P["thigh"]*math.sin(rad(th)), hip[1]+P["thigh"]*math.cos(rad(th)))
        b=th-bd; foot=(knee[0]+f*P["shin"]*math.sin(rad(b)), knee[1]+P["shin"]*math.cos(rad(b)))
        return knee,foot
    kf,ff=leg(pose["th_f"],pose["bd_f"]); kb,fb=leg(pose["th_b"],pose["bd_b"])
    low=max(ff[1],fb[1],kf[1] if pose["th_f"]>60 else -1e9,kb[1] if pose["th_b"]>60 else -1e9)
    dy=-low-bob  # lift so lowest = ground 0 (minus bob dip)
    sh=lambda p:(p[0],p[1]+dy)
    hip=sh(hip); kf,ff,kb,fb=map(sh,(kf,ff,kb,fb))
    lean=pose["lean"]; sho=(hip[0]+f*P["torso"]*math.sin(rad(lean)), hip[1]-P["torso"]*math.cos(rad(lean)))
    ha=lean+pose["tilt"]; hd=P["neck"]+P["head_r"]*0.35
    head=(sho[0]+f*hd*math.sin(rad(ha)), sho[1]-hd*math.cos(rad(ha)))
    def arm(a,b):
        el=(sho[0]+f*P["upper_arm"]*math.sin(rad(a)), sho[1]+P["upper_arm"]*math.cos(rad(a)))
        h=(el[0]+f*P["forearm"]*math.sin(rad(a+b)), el[1]+P["forearm"]*math.cos(rad(a+b)))
        return el,h
    ef,hf=arm(pose["ar_f"],pose["ab_f"]); eb,hb=arm(pose["ar_b"],pose["ab_b"])
    return dict(hip=hip,sho=sho,head=head,kf=kf,ff=ff,kb=kb,fb=fb,ef=ef,hf=hf,eb=eb,hb=hb,ha=ha,f=f)
def _lim(d,a,b,w,col,k):
    d.line([(a[0]*k,a[1]*k),(b[0]*k,b[1]*k)],fill=col,width=max(1,int(w*k)))
    r=w*k/2
    for p in (a,b): d.ellipse([p[0]*k-r,p[1]*k-r,p[0]*k+r,p[1]*k+r],fill=col)
def draw_figure(d, J, name, t, k, tr, rim=True, moving=0.0, held=None):
    """Draw character `name` from joints J. tr(x,y)->screen px (before k). Faceless silhouette; costume from library."""
    spec=CH[name]; pal=spec["palette"]; P=spec["proportions"]; f=J["f"]
    T=lambda p: tr(*p)
    hip,sho,head=T(J["hip"]),T(J["sho"]),T(J["head"]); S=tr(1,0)[0]-tr(0,0)[0]  # zoom scale
    body=tuple(pal["body"]); back=tuple(int(c*0.78) for c in body); rimc=tuple(pal["rim"])
    lw=P.get("limb",26)*S
    def limb(a,b,w,col):
        if rim: _lim(d,(a[0]+3*S,a[1]-3*S),(b[0]+3*S,b[1]-3*S),w,rimc,k)
        _lim(d,a,b,w,col,k)
    # back leg & arm
    limb(hip,T(J["kb"]),lw,back); limb(T(J["kb"]),T(J["fb"]),lw*0.9,back)
    limb(sho,T(J["eb"]),lw*0.8,back); limb(T(J["eb"]),T(J["hb"]),lw*0.7,back)
    costume=spec["costume"]
    sway=math.sin(t*2.2)*8*S + moving*math.sin(t*5.0)*10*S
    if costume=="wrap":   # long black wrap (melaya laf): shoulders -> ankles, hem swings
        top=P["head_r"]*S*0.9
        pts=[(sho[0]-f*10*S-34*S, sho[1]-6*S),(sho[0]+34*S+f*6*S,sho[1]-6*S),
             (hip[0]+f*58*S+sway*0.6, T(J["fb"])[1]-18*S),(hip[0]-f*62*S+sway, T(J["ff"])[1]-18*S)]
        d.polygon([(x*k,y*k) for x,y in pts],fill=body)
        if rim: d.line([(pts[1][0]*k,pts[1][1]*k),(pts[2][0]*k,pts[2][1]*k)],fill=rimc,width=int(4*S*k))
    elif costume=="coat": # 1920s coat to knee
        pts=[(sho[0]-30*S,sho[1]-4*S),(sho[0]+30*S,sho[1]-4*S),(hip[0]+40*S+sway*0.3,hip[1]+78*S),(hip[0]-40*S+sway*0.3,hip[1]+78*S)]
        d.polygon([(x*k,y*k) for x,y in pts],fill=body)
        if rim: d.line([(pts[1][0]*k,pts[1][1]*k),(pts[2][0]*k,pts[2][1]*k)],fill=rimc,width=int(4*S*k))
    # front leg (hidden by wrap mostly) & head
    _r=rim; rim=(rim and costume!="wrap")
    limb(hip,T(J["kf"]),lw,body); limb(T(J["kf"]),T(J["ff"]),lw*0.9,body); rim=_r
    # neck + head
    _lim(d,sho,head,lw*0.7,body,k)
    r=P["head_r"]*S
    d.ellipse([(head[0]-r)*k,(head[1]-r)*k,(head[0]+r)*k,(head[1]+r)*k],fill=body)
    if rim: d.arc([(head[0]-r)*k,(head[1]-r)*k,(head[0]+r)*k,(head[1]+r)*k],start=-80 if f>0 else 200,end=10 if f>0 else 290,fill=rimc,width=int(4*S*k))
    if spec["headwear"]=="tarboosh":
        c=tuple(pal["accent"]); w1,w2,h=r*0.85,r*0.68,r*1.15
        top=(head[0],head[1]-r*0.55)
        d.polygon([((top[0]-w1)*k,top[1]*k),((top[0]+w1)*k,top[1]*k),((top[0]+w2)*k,(top[1]-h)*k),((top[0]-w2)*k,(top[1]-h)*k)],fill=c)
    elif spec["headwear"]=="veil":
        # trailing cloth with wind lag
        base=(head[0]-f*r*0.6, head[1]+r*0.1); tail=[]
        for i in range(8):
            u=i/7; tail.append((base[0]-f*(u*70*S)*(0.6+moving)-f*8*S, base[1]+u*95*S+math.sin(t*5+u*3)*7*S*(0.4+moving)))
        d.polygon([(base[0]*k,(base[1]-r*0.9)*k)]+[(x*k,y*k) for x,y in tail]+[(base[0]*k,(base[1]+r*1.1)*k)],fill=body)
    # front arm
    limb(sho,T(J["ef"]),lw*0.85,body); limb(T(J["ef"]),T(J["hf"]),lw*0.75,body)
    if held=="lantern":
        h=T(J["hf"]); lx,ly=h[0],h[1]+34*S
        d.line([(h[0]*k,h[1]*k),(lx*k,ly*k)],fill=(40,30,24),width=int(3*S*k))
        d.rectangle([(lx-13*S)*k,ly*k,(lx+13*S)*k,(ly+34*S)*k],fill=(255,196,110))
        return (lx,ly+18*S)
    return None
