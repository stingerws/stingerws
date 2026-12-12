"""Audio director: voices (Piper -> espeak-ng -> built-in formant synth), ambience, music, SFX, mixing."""
import math, subprocess, tempfile, wave, os
import numpy as np
from .util import have, settings
from . import ROOT
SR = 24000

def _wav_read(path):
    with wave.open(str(path)) as w:
        n, sr, ch = w.getnframes(), w.getframerate(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    if ch > 1: a = a.reshape(-1, ch).mean(1)
    if sr != SR: a = np.interp(np.linspace(0, len(a) - 1, int(len(a) * SR / sr)), np.arange(len(a)), a)
    return a.astype(np.float32)

def wav_write(path, a):
    a = np.clip(a, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

VOW = {"a": (800, 1200), "e": (500, 1800), "i": (300, 2300), "o": (500, 900), "u": (350, 800)}

def formant_voice(text, pitch, speed):
    """Placeholder 'animalese' voice: one formant syllable per letter, timed by text. Deterministic."""
    out, vi = [], 0
    vk = list(VOW)
    for i, chx in enumerate(text.lower()):
        if chx == " ": out.append(np.zeros(int(SR * 0.05 / speed))); continue
        if chx in ".,!?;:": out.append(np.zeros(int(SR * 0.18 / speed))); continue
        if not chx.isalnum(): continue
        v = chx if chx in VOW else vk[(ord(chx) + i) % 5]
        f1, f2 = VOW[v]
        d = (0.075 if chx in VOW else 0.045) / speed
        n = int(SR * d); t = np.arange(n) / SR
        f0 = pitch * (1 + 0.08 * math.sin(i * 0.7) + (0.12 if text.rstrip().endswith("?") and i > len(text) * .8 else 0))
        sig = np.zeros(n, np.float32)
        for k in range(1, 22):
            fk = f0 * k
            amp = math.exp(-((fk - f1) / 250) ** 2) + 0.6 * math.exp(-((fk - f2) / 400) ** 2) + 0.05 / k
            sig += amp * np.sin(2 * np.pi * fk * t)
        env = np.minimum(1, np.minimum(t / 0.012, (d - t) / 0.02)).clip(0, 1)
        sig = sig * env * (0.55 if chx in VOW else 0.3)
        out.append(sig)
    a = np.concatenate(out) if out else np.zeros(SR // 2, np.float32)
    return (a / max(1e-6, np.abs(a).max()) * 0.8).astype(np.float32)

def synth_voice(text, ch, engine_log=None):
    v = ch["voice"]; cfg = settings()
    mdl = v.get("piper_model")
    if mdl and have("piper") and os.path.exists(ROOT / cfg["piper_model_dir"] / mdl):
        try:
            tmp = tempfile.mktemp(suffix=".wav")
            subprocess.run(["piper", "--model", str(ROOT / cfg["piper_model_dir"] / mdl), "--output_file", tmp], input=text.encode(), check=True, capture_output=True, timeout=60)
            return _wav_read(tmp), "piper"
        except Exception: pass
    if have("espeak-ng"):
        try:
            tmp = tempfile.mktemp(suffix=".wav")
            subprocess.run(["espeak-ng", "-v", cfg.get("language", "en"), "-p", str(min(99, int(v["pitch"] / 3))), "-s", str(int(150 * v["speed"])), "-w", tmp, text], check=True, capture_output=True, timeout=30)
            return _wav_read(tmp), "espeak-ng"
        except Exception: pass
    return formant_voice(text, v["pitch"], v["speed"]), "builtin-formant"

def envelope(a, fps):
    hop = SR // fps
    n = len(a) // hop + 1
    e = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) if len(a[i * hop:(i + 1) * hop]) else 0 for i in range(n)])
    return np.clip(e / max(1e-6, e.max()) * 1.2, 0, 1)

def noise(n, seed): return np.random.default_rng(seed).standard_normal(n).astype(np.float32)

def lowpass(x, k):
    k = max(1, int(k)); return np.convolve(x, np.ones(k) / k, mode="same")

def ambience(loc, kind, dur, seed=0):
    n = int(SR * dur); t = np.arange(n) / SR
    if kind == "outdoor":
        a = lowpass(noise(n, seed), 60) * 3 * (0.6 + 0.4 * np.sin(t * 0.4))
        if loc == "street": a += lowpass(noise(n, seed + 1), 200) * 6
        else:
            rng = np.random.default_rng(seed)
            for _ in range(int(dur * 0.8)):
                s = int(rng.random() * (n - SR)); f = rng.uniform(2600, 4200); d = int(SR * 0.12); tt = np.arange(d) / SR
                a[s:s + d] += 0.12 * np.sin(2 * np.pi * (f + 900 * np.sin(tt * 40)) * tt) * np.hanning(d)
    else:
        a = lowpass(noise(n, seed), 400) * 4 + 0.01 * np.sin(2 * np.pi * 60 * t)
        if loc == "cafe": a += lowpass(noise(n, seed + 2), 30) * 1.2 * (0.7 + 0.3 * np.sin(t * 2))
    return (a * 0.12).astype(np.float32)

SCALES = {"warm": [0, 2, 4, 7, 9], "tense": [0, 3, 5, 7, 10], "calm": [0, 2, 4, 7, 9], "sad": [0, 3, 5, 7, 8]}
def music(mood, dur, seed=0):
    n = int(SR * dur); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    sc = SCALES.get(mood, SCALES["warm"]); rng = np.random.default_rng(seed)
    root = 220 * 2 ** (rng.integers(0, 5) / 12); bpm = {"tense": 120, "warm": 100, "calm": 76, "sad": 70}.get(mood, 100)
    beat = 60 / bpm
    for i in range(int(dur / (beat / 2)) + 1):
        st = int(i * beat / 2 * SR); f = root * 2 ** (sc[rng.integers(0, 5)] / 12) * (2 if i % 4 == 0 else 1)
        d = int(SR * beat * 0.9); seg = min(d, n - st)
        if seg <= 0: break
        tt = np.arange(seg) / SR
        out[st:st + seg] += 0.18 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5)
    for i in range(int(dur / (beat * 4)) + 1):
        st = int(i * beat * 4 * SR); seg = min(int(beat * 4 * SR), n - st)
        if seg <= 0: break
        tt = np.arange(seg) / SR; ch = root / 2 * 2 ** (sc[(i * 2) % 5] / 12)
        out[st:st + seg] += 0.08 * (np.sin(2 * np.pi * ch * tt) + .5 * np.sin(2 * np.pi * ch * 1.5 * tt)) * np.hanning(seg)
    return (out * 0.5).astype(np.float32)

def footstep(): n = int(SR * 0.09); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 90 * t) * np.exp(-t * 55) * 0.5 + lowpass(noise(n, 3), 8) * np.exp(-t * 80) * 0.6).astype(np.float32)
def whoosh(d=0.5):
    n = int(SR * d); t = np.arange(n) / SR; return (lowpass(noise(n, 5), 12) * np.sin(np.pi * t / d) ** 2 * 1.6).astype(np.float32)
def ding(): n = int(SR * .5); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 1318 * t) * np.exp(-t * 7) * .4).astype(np.float32)

def mix_into(buf, clip, at, gain=1.0):
    s = int(at * SR)
    if s >= len(buf): return
    e = min(len(buf), s + len(clip)); buf[s:e] += clip[:e - s] * gain
