#!/usr/bin/env python3
"""Generates an original ambient/cinematic score (additive synthesis, no samples) timed to the film.
usage: score.py out.wav total_seconds"""
import sys, wave
import numpy as np

OUT = sys.argv[1]; TOTAL = float(sys.argv[2]); SR = 44100
N = int(TOTAL * SR); t = np.arange(N) / SR
L = np.zeros(N, np.float32); R = np.zeros(N, np.float32)
rng = np.random.default_rng(11)
OFF = 5.6   # drone film starts here

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def voice(freq, t0, dur, amp, att, rel, pan=0.0, harm=(1, .45, .2, .1), det=0.0, vib=0.0):
    i0 = max(0, int(t0 * SR)); i1 = min(N, int((t0 + dur + rel) * SR));
    if i1 <= i0: return
    tt = (np.arange(i0, i1) / SR) - t0
    env = np.clip(tt / max(att, 1e-3), 0, 1) ** 1.5
    env *= np.where(tt > dur, np.clip(1 - (tt - dur) / max(rel, 1e-3), 0, 1) ** 1.5, 1)
    sig = np.zeros_like(tt)
    for k, h in enumerate(harm, 1):
        f = freq * k * (1 + det / 1200 * 0.693)
        sig += h * np.sin(2 * np.pi * f * tt + (vib * np.sin(2 * np.pi * 0.23 * tt + k) if vib else 0))
    sig = (sig * env * amp).astype(np.float32)
    gl, gr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    L[i0:i1] += sig * gl; R[i0:i1] += sig * gr

def bell(freq, t0, amp, pan=0.0, decay=3.2):
    i0 = int(t0 * SR); i1 = min(N, i0 + int(decay * 2.2 * SR));
    if i1 <= i0: return
    tt = np.arange(i1 - i0) / SR
    sig = np.zeros_like(tt)
    for r, a, d in ((1, 1, 1.0), (2.01, .45, .7), (2.76, .3, .55), (4.07, .15, .4), (5.4, .08, .3)):
        sig += a * np.sin(2 * np.pi * freq * r * tt) * np.exp(-tt / (decay * d / 2.2))
    sig *= np.minimum(1, tt / 0.004); sig = (sig * amp).astype(np.float32)
    gl, gr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    L[i0:i1] += sig * gl; R[i0:i1] += sig * gr

def thump(t0, amp):
    i0 = int(t0 * SR); i1 = min(N, i0 + int(0.9 * SR));
    if i1 <= i0: return
    tt = np.arange(i1 - i0) / SR
    f = 46 + 40 * np.exp(-tt * 22)
    sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5.5) * amp
    L[i0:i1] += sig.astype(np.float32); R[i0:i1] += sig.astype(np.float32)

# ---- harmony: D minor / Phrygian colour (Dm - Bb - Gm - A) in 8s blocks, pads with slow swells
D, Eb = 50, 51
chords = [(0, (D, D + 7, D + 12, D + 15, D + 19)), (8, (D - 4, D + 3, D + 8, D + 12, D + 15)),
          (16, (D - 7, D, D + 5, D + 8, D + 12)), (24, (D - 5, D + 4, D + 7, D + 11, D + 16))]
bar = 8.0; nb = int(TOTAL / bar) + 1
for b in range(nb):
    t0 = b * bar - 0.5; ch = chords[b % 4][1]
    swell = 0.35 + 0.65 * min(1, max(0, (b * bar - 2) / 40))
    if b * bar > OFF + 52: swell *= 1.15
    for k, m in enumerate(ch):
        pan = -0.6 + 1.2 * k / (len(ch) - 1)
        voice(hz(m), t0, bar + 0.5, 0.050 * swell, 3.0, 3.5, pan, det=+4, vib=0.004)
        voice(hz(m), t0, bar + 0.5, 0.050 * swell, 3.0, 3.5, -pan, det=-4, vib=0.004)
    voice(hz(ch[0] - 12), t0, bar + 0.5, 0.085 * swell, 2.0, 3.0, 0, harm=(1, .3, .1))   # bass
voice(hz(26), 0, TOTAL, 0.07, 6, 4, 0, harm=(1, .15))   # sub drone D1 (36.7 Hz)

# ---- photo-first cut: intro 0-5.6 | drone approach 5.6-18.0 | real photos 18.0-49.4 | drone finale 49.4-56.0 | end card 56.0-62.5
def chime_run(t_start, t_end, n, amp=0.07):
    for i in range(n):
        tt = t_start + (t_end - t_start) * i / max(1, n - 1)
        bell(hz(scale[i % len(scale)] + (12 if i % 5 == 4 else 0)), OFF + tt, amp, pan=-0.7 + 1.4 * ((i * 0.37) % 1))
scale = [74, 77, 79, 81, 84, 86, 89]
chime_run(0.8, 3.0, 4, 0.04); chime_run(8.2, 12.4, 8, 0.07)
bell(hz(50), 18.0, 0.18, 0, 6.0); bell(hz(62), 18.0, 0.12, 0, 6.0)            # dissolve into the real photos
for j in range(7):
    t0 = 18.0 + 4.4 * j + 0.5
    for q, m in enumerate((62, 69, 74)):
        bell(hz(m + (0, 3, 5, 7, 10, 3, 0)[j]), t0 + 0.25 * q, 0.07, pan=-0.5 + 0.5 * q, decay=2.8)
for k in range(12, 49):
    thump(float(k), 0.12 + 0.20 * min(1, (k - 12) / 34))
def riser(t_end_g, dur, amp=0.05):
    i1 = int(t_end_g * SR); i0 = max(0, i1 - int(dur * SR)); tt = np.arange(i1 - i0) / SR; u = tt / dur
    f = 180 * (6 ** u); ph = 2 * np.pi * np.cumsum(f) / SR
    sig = (np.sin(ph) + 0.5 * np.sin(ph * 1.5) + 0.3 * np.sin(ph * 2.01)) * (u ** 2.2) * amp
    nz = rng.standard_normal(len(tt)).astype(np.float32) * (u ** 3) * amp * 0.25
    s_ = (sig + nz).astype(np.float32); L[i0:i1] += s_; R[i0:i1] += s_
riser(18.0, 3.0, 0.03); riser(49.4, 4.5, 0.06)
bell(hz(50), 49.4, 0.22, 0, 7.0); bell(hz(62), 49.4, 0.14, 0, 7.0); bell(hz(69), 49.4, 0.1, 0, 7.0)   # finale
E0 = 56.0
for q, m in enumerate((50, 57, 62, 66, 69)):
    voice(hz(m), E0 - 0.5, 6.5, 0.06, 1.5, 3.0, -0.5 + 0.25 * q, det=3)
bell(hz(74), E0 + 0.4, 0.12, 0, 6.0)

# ---- reverb (FFT convolution with a decaying noise impulse), mix wet 35 %
def reverb(x, secs=3.4):
    n = int(secs * SR); ir = rng.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / (SR * secs / 4.5)); ir /= np.sqrt((ir ** 2).sum())
    nfft = 1 << int(np.ceil(np.log2(len(x) + n))); y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[:len(x)]
    return y.astype(np.float32)
wl, wr = reverb(L), reverb(R * 0.98 + L * 0.02)
mixL, mixR = L * 0.65 + wl * 0.55, R * 0.65 + wr * 0.55
# master: fade in/out, soft limit
fade = np.minimum(1, t / 2.0) * np.minimum(1, (TOTAL - t) / 3.0)
pk = max(np.abs(mixL).max(), np.abs(mixR).max()); g = 0.72 / pk
mixL = np.tanh(mixL * g * 1.2) * fade * 0.9; mixR = np.tanh(mixR * g * 1.2) * fade * 0.9
pcm = (np.stack([mixL, mixR], 1) * 32767).astype('<i2')
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('wrote', OUT, TOTAL, 's')
