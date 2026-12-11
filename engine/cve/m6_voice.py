"""Module 6 - Voice & Sound Engine: narration (pluggable backend), SFX/ambience synthesis, ducked mix, loudness norm."""
import subprocess, pathlib, wave, numpy as np, math
ROOT=pathlib.Path(__file__).resolve().parent.parent; SR=44100
def run(a): subprocess.run(a,check=True,capture_output=True)
def tts_line(idx, text, outdir, speed=165):
    """Backend order: user-supplied assets/voice/line_<idx>.wav (e.g. recorded with a neural TTS) else espeak-ng (robotic fallback)."""
    outdir=pathlib.Path(outdir); outdir.mkdir(parents=True,exist_ok=True)
    custom=ROOT/"assets"/"voice"/f"line_{idx}.wav"; raw=outdir/f"raw_{idx}.wav"; out=outdir/f"line_{idx}.wav"
    if custom.exists(): run(["ffmpeg","-y","-i",str(custom),"-ar",str(SR),"-ac","1",str(raw)]); backend="custom"
    else: run(["espeak-ng","-v","ar","-s",str(speed),"-p","28","-a","200","-g","1","-w",str(raw),text]); backend="espeak-ng"
    # warm up: EQ, gentle compression, short room
    run(["ffmpeg","-y","-i",str(raw),"-ar",str(SR),"-ac","1","-af",
         "highpass=f=90,lowpass=f=7600,equalizer=f=180:t=q:w=1:g=3,equalizer=f=3200:t=q:w=1.2:g=-2,acompressor=threshold=-20dB:ratio=3,aecho=0.8:0.6:45|90:0.22|0.12,silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",str(out)])
    return out, backend
def normalize_voice(a,target_rms=0.11,peak=0.85):
    r=float(np.sqrt((a**2).mean())+1e-9); g=min(target_rms/r,peak/(float(abs(a).max())+1e-9)); return a*g
def read(p):
    with wave.open(str(p)) as w: n=w.getnframes(); d=np.frombuffer(w.readframes(n),dtype=np.int16).astype("float32")/32768
    return d
def write(p,a):
    a=np.clip(a,-1,1); 
    with wave.open(str(p),"wb") as w: w.setnchannels(1 if a.ndim==1 else 2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype("<i2").tobytes())
def _noise(n,rng): return rng.standard_normal(n).astype("float32")
from scipy import signal
def filt(x,kind,fc,order=2):
    sos=signal.butter(order,fc,btype=kind,fs=SR,output="sos"); return signal.sosfilt(sos,x).astype("float32")
def env_decay(n,tau): return np.exp(-np.arange(n)/SR/tau).astype("float32")
def sfx(kind, dur=None, rng=None):
    rng=rng or np.random.default_rng(1)
    if kind=="boom":
        n=int(SR*1.6); t=np.arange(n)/SR; f=48*np.exp(-t*1.2)+30
        x=np.sin(2*np.pi*np.cumsum(f)/SR)*env_decay(n,0.55)*1.0+filt(_noise(n,rng),"low",260)*env_decay(n,0.25)*0.9; return x*0.9
    if kind=="chime":
        n=int(SR*2.2); t=np.arange(n)/SR; x=sum(np.sin(2*np.pi*f*t)*a for f,a in((2637,1),(3951,.6),(5274,.35),(1319,.5)))*env_decay(n,0.5); return x*0.12
    if kind=="step":
        n=int(SR*0.14); x=filt(_noise(n,rng),"band",[120,900])*env_decay(n,0.04); return x*0.9
    if kind=="knock":
        n=int(SR*0.35); t=np.arange(n)/SR; return (np.sin(2*np.pi*150*t)*env_decay(n,0.05)+filt(_noise(n,rng),"band",[300,2200])*env_decay(n,0.02)*0.6)*0.9
    if kind=="creak":
        n=int(SR*(dur or 1.4)); t=np.arange(n)/SR; f=180+90*np.sin(2*np.pi*0.9*t)+60*t; x=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*0.5
        x=filt(x.astype("float32"),"band",[300,1800])*np.minimum(1,t*6)*np.minimum(1,(t[-1]-t)*4)*0.25; return x
    if kind=="whoosh":
        n=int(SR*0.55); t=np.arange(n)/SR; w=_noise(n,rng); x=np.zeros(n,dtype="float32")
        for lo,hi,a in((300,900,1),(900,2500,.8),(2500,6000,.5)): x+=filt(w,"band",[lo,hi])*a
        e=np.sin(np.pi*np.clip(t/0.55,0,1))**2; return x*e*0.55
    if kind=="flash":
        n=int(SR*1.5); t=np.arange(n)/SR; return (filt(_noise(n,rng),"high",3000)*env_decay(n,0.35)*0.45+np.sin(2*np.pi*880*t)*env_decay(n,0.6)*0.1)
    if kind=="plank":
        n=int(SR*0.9); t=np.arange(n)/SR; f=95+45*np.sin(2*np.pi*3.1*t)*np.exp(-t*2); x=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*0.4
        return filt(x.astype("float32"),"band",[120,900])*env_decay(n,0.4)*0.6
    if kind=="lamp_out":
        n=int(SR*0.5); return filt(_noise(n,rng),"band",[400,2500])*env_decay(n,0.08)*0.5
    raise KeyError(kind)
def ambience(total,rng,dark=1.0):
    n=int(total*SR); t=np.arange(n)/SR
    wind=filt(_noise(n,rng),"low",420)*(0.5+0.5*np.sin(2*np.pi*0.11*t+1))*0.35
    cr=filt(_noise(n,rng),"band",[4200,5200])*(np.sin(2*np.pi*13*t)>0.6)*(0.5+0.5*np.sin(2*np.pi*0.2*t))*0.05
    return (wind+cr).astype("float32")
def drone(total,swell_pts):
    n=int(total*SR); t=np.arange(n)/SR; x=np.zeros(n,dtype="float32")
    for f,a in((36.7,.5),(55.0,.35),(73.4,.3),(87.3,.18),(110.0,.12)):  # D1 D1.5 D2 F2 A2: dark minor colour
        x+=a*np.sin(2*np.pi*f*t+np.sin(2*np.pi*0.07*t)*0.8)
    pulse=0.75+0.25*np.maximum(0,np.sin(2*np.pi*0.83*t))**4   # slow heartbeat swell
    env=np.interp(t,[p[0] for p in swell_pts],[p[1] for p in swell_pts]).astype("float32")
    return x*pulse*env*0.11
def mix(total, voice_events, sfx_events, swell_pts, out_wav, seed=3):
    rng=np.random.default_rng(seed); n=int(total*SR+SR)
    voice=np.zeros(n,dtype="float32"); fx=np.zeros(n,dtype="float32")
    for t0,wav in voice_events:
        i=int(t0*SR); voice[i:i+len(wav)]+=wav[:n-i]
    for t0,kind,gain in sfx_events:
        s_=sfx(kind,rng=rng); i=int(t0*SR); m=min(len(s_),n-i); fx[i:i+m]+=s_[:m]*gain
    amb=ambience(total+1,rng); dr=drone(total+1,swell_pts)
    # sidechain ducking from voice envelope
    ve=np.abs(voice); ve=filt(ve,"low",6,1); ve=np.clip(ve/ (ve.max()+1e-9)*2.2,0,1)
    duck=1-0.7*ve
    bed=(amb*0.9+dr)*duck
    out=voice*1.0+fx*0.8+bed
    # fade in/out
    f=int(0.04*SR); out[:f]*=np.linspace(0,1,f); g=int(0.9*SR); end=int(total*SR); out[end-g:end]*=np.linspace(1,0,g); out[end:]=0
    out=np.tanh(out*1.15)
    write(out_wav,out[:end]); return out_wav
