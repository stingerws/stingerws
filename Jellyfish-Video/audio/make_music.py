#!/usr/bin/env python3
"""Generates audio/music.mp3 (66 s): warm drone pad, slow harmonic bed, a soft pulse from the dashboard scene,
and glassy chimes timed to the light-on moments of the film. Pure numpy + ffmpeg, no samples. Replace with licensed music any time:
just drop a file named audio/music.mp3 (the Remotion project ducks it under the voice-over)."""
import numpy as np, wave, subprocess, os
SR = 48000; D = 66.0; n = int(SR * D); t = np.arange(n) / SR; L = np.zeros(n); R = np.zeros(n)
rng = np.random.default_rng(11)
def add(sig, t0, pan=0.5):
    i0 = int(t0 * SR); i1 = min(n, i0 + len(sig)); s = sig[:i1 - i0]; L[i0:i1] += s * (1 - pan); R[i0:i1] += s * pan
def tone(f, dur, amp, attack, rel=None, harm=((1, 1), (2, .28), (3, .1))):
    tt = np.arange(int(dur * SR)) / SR; rel = rel or dur * 0.5
    env = np.clip(tt / attack, 0, 1) * np.exp(-tt / rel)
    return amp * env * sum(a * np.sin(2 * np.pi * f * k * tt + k) for k, a in harm)
# pad: A minor add9 drifting, slow swells per scene
for f, a in ((55.0, .10), (82.4, .07), (110.0, .06), (164.8, .035), (246.9, .02)):
    add(tone(f, D, a, 4.0, 1e9), 0.0, 0.5)
for t0, notes in ((0, (220, 261.6, 329.6)), (14, (196, 246.9, 293.7)), (24, (220, 277.2, 329.6)), (36, (174.6, 220, 261.6)), (47, (220, 261.6, 329.6, 440)), (56, (220, 329.6, 440, 554.4))):
    for k, f in enumerate(notes): add(tone(f, 11, .028, 2.5, 5.0), t0 + k * .18, 0.3 + 0.2 * k)
# problem scene (5-14s): dissonant low tension
add(tone(58.3, 9, .06, 1.5, 6.0), 5.0, 0.5); add(tone(61.7, 9, .045, 1.5, 6.0), 5.2, 0.4)
# dashboard pulse (36-47s)
for b in np.arange(36.0, 47.0, 0.5): add(tone(110.0, .35, .06, .004, .09, ((1, 1), (2, .4))), b, 0.5)
# chimes on light moments: spark, converge->photo, each layer, dashboard cues, photo reveals, logo
CH = [2.0, 15.0, 16.6, 24.4, 25.6, 26.8, 28.0, 29.2, 39.0, 40.0, 41.0, 42.0, 43.0, 44.0, 47.4, 49.6, 51.8, 54.0, 59.0, 60.2]
sc = [1318.5, 1568.0, 1760.0, 1975.5, 2093.0]
for i, c in enumerate(CH):
    f = sc[i % len(sc)]; add(tone(f, 3.2, .05, .004, .9, ((1, 1), (2.01, .3), (3.02, .12))), c, 0.25 + 0.5 * ((i * 37) % 10) / 10)
    add(tone(f * 0.5, 3.6, .03, .004, 1.1), c + .02, 0.5)
# air: filtered noise swell
nz = rng.standard_normal(n); k = np.ones(400) / 400; nz = np.convolve(nz, k, 'same') * 3.0
sw = np.interp(t, [0, 4, 14, 26, 47, 56, 66], [0, .5, .3, .7, 1, .9, 0]) * .02; L += nz * sw; R += np.roll(nz, 900) * sw
# simple stereo reverb (3 echoes) + fades
def verb(x):
    y = x.copy()
    for d, g in ((0.11, .35), (0.23, .25), (0.41, .18), (0.67, .12)): y[int(d * SR):] += x[:-int(d * SR)] * g
    return y
L, R = verb(L), verb(R); fade = np.clip(t / 1.5, 0, 1) * np.clip((D - t) / 3.5, 0, 1); L *= fade; R *= fade
m = max(np.abs(L).max(), np.abs(R).max()); L, R = L / m * .85, R / m * .85
st = (np.stack([L, R], 1) * 32767).astype(np.int16)
with wave.open('music.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'music.wav', '-c:a', 'libmp3lame', '-b:a', '192k', 'music.mp3'], check=True); os.remove('music.wav')
print('music.mp3 written')
