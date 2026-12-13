import numpy as np, wave, subprocess
SR=48000; D=23.0; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n)
def note(f,t0,dur,amp,attack=0.6):
    i0=int(t0*SR); i1=min(n,int((t0+dur)*SR)); tt=np.arange(i1-i0)/SR
    env=np.clip(tt/attack,0,1)*np.exp(-tt/ (dur*0.6)); w=sum(np.sin(2*np.pi*f*k*tt)*a for k,a in((1,1),(2,.3),(3,.12)))
    out[i0:i1]+=amp*env*w
for f in (55,82.4,110): note(f,0,D,0.07,3.0)
for k,(f) in enumerate((220,277.2,329.6,440)): note(f,1.0+k*0.5,7,0.03,2.5)
for tt_ in (1.6,5.0,8.3,11.6,15.0,18.3):   # chimes on each cut
    note(1318.5,tt_,2.5,0.05,0.005); note(1760,tt_+0.12,2.0,0.03,0.005)
note(880,18.6,4.5,0.04,0.8)
out*=np.clip(t/1.0,0,1)*np.clip((D-t)/1.5,0,1)
out=out/np.abs(out).max()*0.7
st=np.stack([out,np.roll(out,40)],1); wave.open('score3.wav','wb')
w=wave.open('score3.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes()); w.close()
