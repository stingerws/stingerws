"""Module 8 - Quality Control Engine: objective checks on the FINISHED mp4 (not on our own intentions)."""
import subprocess, json, re, numpy as np, pathlib, sys
from PIL import Image
def sh(a): return subprocess.run(a,capture_output=True,text=True)
def probe(p):
    j=json.loads(sh(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(p)]).stdout)
    v=[s for s in j["streams"] if s["codec_type"]=="video"][0]; a=[s for s in j["streams"] if s["codec_type"]=="audio"]
    num,den=map(int,v["avg_frame_rate"].split("/"))
    return dict(w=v["width"],h=v["height"],fps=num/den,dur=float(j["format"]["duration"]),has_audio=bool(a),vbitrate=int(j["format"].get("bit_rate",0)))
def loudness(p):
    r=sh(["ffmpeg","-nostats","-i",str(p),"-af","ebur128=peak=true","-f","null","-"]).stderr
    m=re.findall(r"I:\s+(-?[\d.]+) LUFS",r); tp=re.findall(r"Peak:\s+(-?[\d.]+) dBFS",r)
    return dict(lufs=float(m[-1]) if m else None, true_peak=float(tp[-1]) if tp else None)
def frames(p,fps=8,w=135,h=240):
    raw=subprocess.run(["ffmpeg","-v","error","-i",str(p),"-vf",f"fps={fps},scale={w}:{h}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    return np.frombuffer(raw,dtype=np.uint8).reshape(-1,h,w,3).astype("float32")
def analyse(p, timeline=None):
    P=probe(p); L=loudness(p); F=frames(p); fps=8; n=len(F)
    gray=F.mean(axis=3); diff=np.abs(np.diff(gray,axis=0)).mean(axis=(1,2))   # motion/cut energy per step
    cut_thr=max(18.0, np.percentile(diff,99)*0.8) if n>3 else 99
    cuts=[i for i,d in enumerate(diff) if d>cut_thr]
    mot=np.clip(diff,0,cut_thr)  # motion without cuts
    lum=gray.mean(axis=(1,2)); black=int((lum<6).sum())
    frozen=0; run=0; maxrun=0
    for d in diff:
        if d<0.25: run+=1; maxrun=max(maxrun,run)
        else: run=0
    # duplicate detection: perceptual hash on 8x8 means
    hs=[]; 
    for fr in F[::4]:
        im=np.asarray(Image.fromarray(fr.astype("uint8")).resize((16,16),Image.BILINEAR).convert("L")).astype("float32"); hs.append((im>im.mean()).flatten())
    dups=0
    for i in range(len(hs)):
        for j in range(i+8,len(hs)):   # >=8 samples (4s) apart yet visually identical
            if (hs[i]!=hs[j]).sum()<=8: dups+=1
    # sharpness
    import numpy.fft
    lap=[]; 
    for fr in F[::8]:
        g=fr.mean(axis=2); lap.append(np.var(g[1:-1,1:-1]*4-g[:-2,1:-1]-g[2:,1:-1]-g[1:-1,:-2]-g[1:-1,2:]))
    p1,p99=np.percentile(lum,1),np.percentile(lum,99); allp=np.percentile(gray,[1,99])
    first=slice(0,int(2*fps)); hook_mot=float(mot[:int(2*fps)].mean()); mean_mot=float(mot.mean())
    return dict(probe=P,loudness=L,n_sampled=n,mean_motion=round(mean_mot,3),hook_motion=round(hook_mot,3),
        motion_ratio_hook=round(hook_mot/(mean_mot+1e-6),2),max_frozen_sec=round(maxrun/fps,2),n_cuts_detected=len(cuts),
        black_samples=black,duplicate_pairs=dups,sharpness=round(float(np.mean(lap)),1),lum_range=[round(float(allp[0]),1),round(float(allp[1]),1)],
        hook_lum_peak=float(lum[:int(2*fps)].max()-lum[:int(2*fps)].min()))
def text_checks(story):
    issues=[]
    for i,s in enumerate(story["shots"]):
        if re.search(r"[A-Za-z]",s["caption"].replace("PM","")): issues.append(f"shot {i}: latin chars in caption")
        if len(s["caption"])>60: issues.append(f"shot {i}: caption too long")
        if not s.get("claim"): issues.append(f"shot {i}: unsourced")
    return issues
def audio_sync(mix_wav, timeline):
    """voice onset check: energy jump at each voice_start"""
    import wave
    w=wave.open(str(mix_wav)); sr=w.getframerate(); d=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype("float32")/32768
    if w.getnchannels()==2: d=d.reshape(-1,2).mean(axis=1)
    ok=0
    for s in timeline:
        a=int(s["voice_start"]*sr); seg=d[max(0,a-int(.25*sr)):max(1,a-int(.02*sr))]; pre=np.sqrt(np.mean(seg**2)+1e-12) if len(seg)>10 else 1e-3; post=np.sqrt(np.mean(d[a+int(.05*sr):a+int(.45*sr)]**2)+1e-12)
        ok+= post>pre*1.25
    return dict(onsets_ok=int(ok),of=len(timeline))
