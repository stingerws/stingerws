#!/usr/bin/env python3
"""Short photo-first social cut (~24 s). Real project photos are the only visuals.
Optional: put AI-generated clips (made FROM the real photos) in ./clips/shot1.mp4 .. shot5.mp4 and they replace the still of that shot.
usage: montage3.py <out.mp4> <W> <H> [test]"""
import sys, os, subprocess, math
import numpy as np
from PIL import Image, ImageFilter
import montage as m
from montage import *
m.FPS = 30; FPS = 30
CLIPS = os.environ.get('CLIPS', 'clips')
VERT = H > W
# shots: file, zoom0, zoom1, c0, c1, caption
SH = [
 ('image21.png', 1.05, 1.22, (0.30, 0.50), (0.62, 0.50), 'THE FAÇADE'),
 ('image22.png', 1.00, 1.18, (0.45, 0.55), (0.70, 0.42), 'CORNER VOLUME'),
 ('image23.png', 1.15, 1.02, (0.62, 0.45), (0.38, 0.52), 'JALI SCREENS'),
 ('image25.jpeg', 1.00, 1.22, (0.50, 0.68), (0.50, 0.46), 'THE ENTRANCE'),
 ('image24.png', 1.22, 1.02, (0.78, 0.50), (0.35, 0.52), 'EAST ELEVATION'),
]
T_INTRO, T_SHOT, T_X, T_END = 1.6, 3.7, 0.35, 4.6      # xfade between shots
total = T_INTRO + T_SHOT * len(SH) - T_X * len(SH) + T_END
def tx(txt, fx, fy, px, style, col, sp, anc='m'):
    return (txt, (fx * W / S, fy * H / S), px / S, style, col, sp, anc)
u = (W if VERT else W / 1.78) / 1080.0       # type scale
logo = load('image2.png')
def logo_layer(wfrac, fy):
    L = place(logo, wfrac * W / S, W / 2 / S, fy * H / S); return L
def read_clip(path):
    cmd = ['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE); return pr
def clip_frames(path):
    pr = read_clip(path); sz = W * H * 3
    while True:
        b = pr.stdout.read(sz)
        if len(b) < sz: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) / 255.0

def run(out):
    p = encoder(out); n = int(total * FPS)
    imgs = [load(s[0]) for s in SH]
    caps = [text_layer([tx(s[5], 0.5, 0.86 if VERT else 0.88, 56 * u, 'Bold', (244, 236, 222), 14)]) for s in SH]
    ends = text_layer([tx('JELLYFISH ARCHITECTURAL LIGHTING', 0.5, 0.58, 34 * u, 'Bold', (244, 236, 222), 10),
                       tx('FACADE LIGHTING DESIGN', 0.5, 0.635, 24 * u, 'Regular', (255, 196, 118), 7),
                       tx('+966 56831 3692', 0.5, 0.76, 28 * u, 'Regular', (232, 224, 210), 5),
                       tx('jellyfish-lighting.com', 0.5, 0.80, 28 * u, 'Regular', (232, 224, 210), 5)])
    Lg = logo_layer(0.34 if VERT else 0.14, 0.42)
    Gl = np.asarray(Image.fromarray((np.clip(Lg.mean(-1), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(4, 40 * S))), np.float32)[..., None] / 255.0
    SCR = (1 - 0.6 * smooth(yy[..., None] / H, 0.62, 1.0)).astype(np.float32)
    starts = [T_INTRO + j * (T_SHOT - T_X) for j in range(len(SH))]
    t_end0 = starts[-1] + T_SHOT - T_X
    gens = {}
    for j in range(len(SH)):
        c = f'{CLIPS}/shot{j+1}.mp4'
        if os.path.exists(c): gens[j] = clip_frames(c)
    for i in range(n):
        t = i / FPS; acc = np.zeros((H, W, 3), np.float32)
        # intro: logo breathes in from black with a gold glow
        if t < T_INTRO + 0.6:
            a = ease(t / 0.8) * (1 - ease((t - (T_INTRO - 0.3)) / 0.9))
            acc = acc + (Lg * 0.95 + Gl * GOLD * 0.6) * a
        for j, s in enumerate(SH):
            tj = t - starts[j]
            if tj < 0 or tj > T_SHOT: continue
            uu = tj / T_SHOT
            if j in gens:
                try: f = next(gens[j])
                except StopIteration: f = None
            else: f = None
            if f is None:
                pr = ease((tj - 0.05) / 1.3)
                f = still_frame(imgs[j], 'cover', s[1], s[2], s[3], s[4], uu, pr)
            f = comp_text(f * SCR, caps[j], ease((tj - 1.1) / 0.5) * (1 - ease((tj - (T_SHOT - 0.7)) / 0.4)))
            al = ease(tj / T_X) if (tj < T_X) else 1.0
            al = al * (1 - ease((tj - (T_SHOT - T_X)) / T_X)) if j == len(SH) - 1 else al
            acc = acc * (1 - al) + f * al if j > 0 or tj >= 0 else f
        if t >= t_end0:
            te = t - t_end0; a = ease(te / 1.0)
            f = (Lg + Gl * GOLD * 0.7 * (0.6 + 0.4 * math.sin(te * 1.6)))
            f = comp_text(f, ends, ease((te - 0.9) / 0.9))
            acc = acc * (1 - a) + f * a
        acc = acc * ease(t / 0.4) * (1 - ease((t - (total - 0.7)) / 0.7))
        put(p, grain(acc * VIG, i))
    p.stdin.close(); p.wait()
if __name__ == '__main__': run(OUT + '/short.mp4')
