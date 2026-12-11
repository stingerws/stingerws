"""Orchestrator: python3 build.py <story> [--baseline] [--name NAME]"""
import sys, json, pathlib, subprocess, math, datetime as dt, shutil
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from cve import m2_story, m6_voice as V, m7_edit as E, m4_motion as M, m5_scene as S
ROOT=pathlib.Path(__file__).parent
def probe_dur(p): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(p)]).decode())
def step_times(hz,t0,t1):
    out=[]; n=0
    while True:
        t=(0.25+0.5*n)/hz; n+=1
        if t>t1: break
        if t>=t0: out.append(t)
    return out
def main(story_name, baseline=False, name=None):
    name=name or (story_name+("_baseline" if baseline else "_v1")); work=ROOT/"out"/name; work.mkdir(parents=True,exist_ok=True)
    story=m2_story.load(story_name); voice_wavs=[]; backends=set(); durs=[]
    for i,sh in enumerate(story["shots"]):
        p,b=V.tts_line(i,sh["line"],work/"voice"); voice_wavs.append(V.normalize_voice(V.read(p))); backends.add(b); durs.append(len(voice_wavs[-1])/V.SR)
    tl,total=E.build_timeline(story,durs)
    issues=m2_story.lint(story,[s["voice_dur"] for s in tl]); print("lint:",issues or "clean"); print("timeline:",[(s["kind"],round(s["start"],2),round(s["dur"],2)) for s in tl],"total",round(total,2))
    # ---- audio events ----
    sfx=[]; swell=[(0,0.55)]; vo=[(s["voice_start"],voice_wavs[s["i"]]) for s in tl]
    for s in tl:
        a,b=s["start"],s["start"]+s["dur"]; k=s["kind"]
        if k=="gold": sfx+=[(a+0.02,"boom",1.0),(a+0.9,"chime",1.0)]
        if k=="street": sfx+=[(t+a,"step",0.5) for t in step_times(1.0*0.95,0.3,s["dur"])]
        if k=="door":
            sfx+=[(t+a,"step",0.45) for t in step_times(1.0,0.2,1.4)]+[(a+1.6,"knock",0.9),(a+1.95,"knock",0.8),(a+2.3,"knock",0.8),(a+2.9,"creak",1.0),(a+5.0,"creak",0.8),(a+5.9,"knock",0.5)]
            sfx+=[(t+a,"step",0.35) for t in step_times(0.9,3.4,4.6)]
        if k=="police": sfx+=[(t+a,"step",0.5) for t in step_times(0.9*0.8,0.2,s["dur"])]
        if k=="floor": sfx+=[(a+1.3,"plank",0.9),(a+1.9,"creak",0.5)]
        if k=="end": sfx+=[(a+s["dur"]*0.55,"lamp_out",0.8)]+[(t+a,"step",0.2) for t in step_times(0.8*0.6,0.1,s["dur"]*0.55)]
        if s["i"]>0:
            tr=tl[s["i"]-1]["trans"]
            if tr=="whip_pan": sfx.append((a-0.18,"whoosh",0.9))
            if tr=="light_flash": sfx.append((a-0.2,"flash",1.0))
    for s in tl[:-1]:
        pass
    swell=[(0,0.7),(tl[1]["start"],0.8),(tl[3]["start"],1.0),(tl[4]["start"],1.35),(tl[5]["start"],0.8),(tl[-1]["start"],1.0),(total,0.4)]
    if baseline: sfx=[]; swell=[(0,0.0),(total,0.0)]
    mixed=work/"mix_raw.wav"; V.mix(total,vo,sfx,swell,mixed)
    wavn=work/"mix.wav"
    subprocess.run(["ffmpeg","-y","-i",str(mixed),"-af","loudnorm=I=-16:TP=-1.5:LRA=9","-ar","44100",str(wavn)],check=True,capture_output=True)
    silent=work/"silent.mp4"
    stills=None
    if baseline:
        # naive baseline: one still per shot + slow zoom + hard cuts + captions only (what "static image + zoom" productions look like)
        from cve import shots as SH
        stills=[]
        for s in tl:
            img=SH.render_shot(s["kind"],min(2.0,s["dur"]*0.5),s["dur"]); 
            def mk(img):
                def f(t,dur):
                    z=1+0.06*t/dur; w,h=img.size; cw,ch=int(w/z),int(h/z); l,tp=(w-cw)//2,(h-ch)//2
                    return img.crop((l,tp,l+cw,tp+ch)).resize((w,h),E.Image.BILINEAR)
                return f
            stills.append(mk(img))
        for s in tl: s["trans"]="none"
    E.render_video(tl,total,silent,baseline=baseline,stills=stills)
    final=ROOT/"out"/f"{name}.mp4"
    subprocess.run(["ffmpeg","-y","-i",str(silent),"-i",str(wavn),"-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",str(final)],check=True,capture_output=True)
    json.dump(dict(name=name,story=story_name,baseline=baseline,timeline=tl,total=total,voice_backend=sorted(backends),lint=issues,created=dt.datetime.now().isoformat()),open(work/"production.json","w"),ensure_ascii=False,indent=1)
    print("DONE",final); return final
if __name__=="__main__":
    a=sys.argv[1:]; main(a[0],"--baseline" in a,a[a.index("--name")+1] if "--name" in a else None)
