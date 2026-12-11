"""Module 4 - Motion Intelligence Engine: pose library sampling, walk cycles, easing, secondary motion, camera moves."""
import json, math, pathlib
LIB = json.loads((pathlib.Path(__file__).resolve().parent.parent/"libraries"/"character_motion.json").read_text())
POSES = LIB["poses"]; WALK = LIB["walk"]
KEYS = list(POSES["stand"].keys())
def clamp(x,a=0.0,b=1.0): return max(a,min(b,x))
def smooth(x): x=clamp(x); return x*x*(3-2*x)
def inout(x): x=clamp(x); return 0.5-0.5*math.cos(math.pi*x)
def out_back(x, s=1.4):  # slight overshoot = follow-through
    x=clamp(x)-1; return 1+(s+1)*x**3+s*x**2
def lerp(a,b,t): return a+(b-a)*t
def blend(pa, pb, t): return {k: lerp(pa[k], pb[k], t) for k in KEYS}
def clip(seq, t):
    """seq=[(time,pose_name,ease)] ; returns pose dict. Holds ends. ease in {'smooth','back'}"""
    if t<=seq[0][0]: return dict(POSES[seq[0][1]])
    for (t0,n0,_),(t1,n1,e1) in zip(seq, seq[1:]):
        if t0<=t<=t1:
            u=(t-t0)/max(t1-t0,1e-6); u = out_back(u) if e1=="back" else smooth(u)
            return blend(POSES[n0],POSES[n1],u)
    return dict(POSES[seq[-1][1]])
def walk_pose(t, tired=0.0, speed_scale=1.0):
    w, wt = WALK, WALK["tired"]
    g=lambda k: lerp(w[k], wt[k], tired)
    hz=g("stride_hz")*speed_scale; ph=2*math.pi*hz*t
    s=math.sin(ph); sb=math.sin(ph+math.pi)
    amp=g("thigh_amp"); kb=g("knee_bend"); aa=g("arm_amp")
    p={"lean":g("lean"),"tilt":lerp(0,14,tired)+2*math.sin(ph*2),
       "th_f":amp*s, "bd_f":4+kb*clamp(math.cos(ph)*0.9+0.1), "th_b":amp*sb, "bd_b":4+kb*clamp(math.cos(ph+math.pi)*0.9+0.1),
       "ar_f":-aa*s, "ab_f":12+10*clamp(-s), "ar_b":-aa*sb, "ab_b":12+10*clamp(-sb)}
    return p, ph, g("bob_px")
def footstep_times(t0, t1, hz):
    """Times when a foot lands (for SFX sync): twice per stride."""
    out=[]; k=math.ceil(t0*hz*2)
    while k/(hz*2) < t1: out.append(k/(hz*2)); k+=1
    return out
def keyframes(kfs, t, ease=smooth):
    """kfs=[(t,val)...] scalar track."""
    if t<=kfs[0][0]: return kfs[0][1]
    for (t0,v0),(t1,v1) in zip(kfs,kfs[1:]):
        if t0<=t<=t1: return lerp(v0,v1,ease((t-t0)/max(t1-t0,1e-6)))
    return kfs[-1][1]
def handheld(t, amp=5.0, seed=0.0):
    return (amp*(math.sin(t*7.3+seed)*0.6+math.sin(t*12.9+seed*2)*0.4),
            amp*(math.sin(t*5.1+seed*3)*0.6+math.sin(t*10.7+seed)*0.4))
