"""Module 7 - Smart Editing Engine: audio-driven timeline, transitions (whip/dissolve/flash/match), captions, encode."""
import math, numpy as np, subprocess, pathlib, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display
from . import shots as SH, m4_motion as M
W,H,FPS=1080,1920,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TRANS={"whip_pan":0.30,"dissolve":0.5,"light_flash":0.4,"match_cut":0.12,"none":0.0}
def build_timeline(story, voice_durs, lead=0.35, tail=0.45, last_tail=1.8, first_lead=0.2):
    tl=[]; t=0.0
    for i,(sh,vd) in enumerate(zip(story["shots"],voice_durs)):
        ld=first_lead if i==0 else lead; tl_=last_tail if i==len(story["shots"])-1 else tail
        dur=ld+vd+tl_
        if sh["kind"]=="door": dur=max(dur,7.2)       # knock/open/enter/close action needs room
        if sh["kind"]=="gold": dur=max(dur,3.3)
        tl.append(dict(i=i,kind=sh["kind"],start=t,dur=dur,voice_start=t+ld,voice_dur=vd,caption=sh["caption"],trans=sh["transition"])); t+=dur
    return tl,t
def shape(txt): return get_display(arabic_reshaper.reshape(txt))
_fcache={}
def font(sz): 
    if sz not in _fcache: _fcache[sz]=ImageFont.truetype(FONT,sz,layout_engine=ImageFont.Layout.BASIC)
    return _fcache[sz]
def caption(img, text, u, size=60):
    """u: 0..1 life; pop-in 0.12, hold, fade-out last 0.12"""
    a=min(1,u/0.1)*min(1,(1-u)/0.1); 
    if a<=0: return img
    ov=Image.new("RGBA",img.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    words=text.split(); lines=[]; cur=""
    for w in words:
        trial=(cur+" "+w).strip()
        if d.textlength(shape(trial),font=font(size))>W-180 and cur: lines.append(cur); cur=w
        else: cur=trial
    lines.append(cur)
    y0=1400+int((1-a)*18)-(len(lines)-1)*40
    for j,ln in enumerate(lines):
        sh=shape(ln); tw=d.textlength(sh,font=font(size)); x=(W-tw)/2; y=y0+j*86
        d.rounded_rectangle([x-30,y-14,x+tw+30,y+size+30],radius=26,fill=(0,0,0,int(120*a)))
        d.text((x,y),sh,font=font(size),fill=(255,244,225,int(255*a)),stroke_width=3,stroke_fill=(0,0,0,int(200*a)))
    return Image.alpha_composite(img.convert("RGBA"),ov).convert("RGB")
def whip(a,b,p):
    """horizontal whip: A flies out left, B flies in from right, with directional motion blur"""
    def shifted(img,dx,blur):
        arr=np.asarray(img).astype("float32"); n=max(1,int(blur)); acc=np.zeros_like(arr)
        for s in np.linspace(-0.5,0.5,n): acc+=np.roll(arr,int(dx+s*blur*2.5),axis=1)
        return acc/n
    e=M.inout(p)
    if p<0.5: q=M.inout(p*2); return shifted(a,-q*W*0.9,3+28*q)
    q=M.inout((p-0.5)*2); return shifted(b,(1-q)*W*0.9,3+28*(1-q))
def frame_at(tl, T, baseline=False, stills=None):
    # locate shot
    idx=0
    for i,s in enumerate(tl):
        if s["start"]<=T: idx=i
    s=tl[idx]
    def shot_img(sh,t_abs): 
        tl_=t_abs-sh["start"]
        if baseline: return stills[sh["i"]](tl_,sh["dur"])
        return SH.render_shot(sh["kind"],tl_,sh["dur"])
    img=None
    if not baseline:
        # next boundary transition
        if idx+1<len(tl):
            nxt=tl[idx+1]; h=TRANS[s["trans"]]/2; bnd=nxt["start"]
            if h>0 and T>=bnd-h:
                p=(T-(bnd-h))/(2*h); A=shot_img(s,T); B=shot_img(nxt,T)
                if s["trans"]=="whip_pan": img=Image.fromarray(np.clip(whip(A,B,p),0,255).astype("uint8"))
                elif s["trans"] in ("dissolve","match_cut"): img=Image.blend(A,B,M.smooth(p))
                elif s["trans"]=="light_flash":
                    base=np.asarray(A if p<0.5 else B).astype("float32"); fl=(1-abs(2*p-1))**1.5
                    img=Image.fromarray(np.clip(base+fl*210*np.array([1,0.93,0.8]),0,255).astype("uint8"))
        if img is None and idx>0:
            prv=tl[idx-1]; h=TRANS[prv["trans"]]/2
            if h>0 and T<s["start"]+h:
                p=(T-(s["start"]-h))/(2*h); A=shot_img(prv,T); B=shot_img(s,T)
                if prv["trans"]=="whip_pan": img=Image.fromarray(np.clip(whip(A,B,p),0,255).astype("uint8"))
                elif prv["trans"] in ("dissolve","match_cut"): img=Image.blend(A,B,M.smooth(p))
                elif prv["trans"]=="light_flash":
                    base=np.asarray(A if p<0.5 else B).astype("float32"); fl=(1-abs(2*p-1))**1.5
                    img=Image.fromarray(np.clip(base+fl*210*np.array([1,0.93,0.8]),0,255).astype("uint8"))
    if img is None: img=shot_img(s,T)
    # caption by voice window (of current logical shot)
    for c in tl:
        v0=c["voice_start"]; v1=v0+c["voice_dur"]+0.15
        if v0-0.05<=T<=v1: img=caption(img,c["caption"],(T-v0)/(v1-v0)); break
    return img
_G={}
def _init(tl,baseline,stills): _G.update(tl=tl,baseline=baseline,stills=stills)
def _work(f): return np.asarray(frame_at(_G["tl"],f/FPS,_G["baseline"],_G["stills"])).tobytes()
def render_video(tl,total,out_silent,baseline=False,stills=None,workers=4):
    import multiprocessing as mp
    n=int(total*FPS); cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-vf","format=yuv420p","-c:v","libx264","-crf","22","-maxrate","9M","-bufsize","18M","-preset","medium","-pix_fmt","yuv420p",str(out_silent)]
    pr=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
    ctx=mp.get_context("fork")
    with ctx.Pool(workers,initializer=_init,initargs=(tl,baseline,stills)) as pool:
        for i,b in enumerate(pool.imap(_work,range(n),chunksize=2)):
            pr.stdin.write(b)
            if i%60==0: print(f"frame {i}/{n}",flush=True)
    pr.stdin.close(); pr.wait()
