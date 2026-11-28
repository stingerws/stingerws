#!/usr/bin/env python3
"""Photo-first stills segment with a dissolve from the 3D drone approach into the real project photos.
usage: montage2.py <outdir> <w> <h> [test]"""
import sys, os
import numpy as np
from PIL import Image
import montage as m
from montage import *

FRAMES = '/tmp/claude-0/-home-user-stingerws/1697802c-ee8f-5260-9241-5df18ba090da/scratchpad/r/frames4k/'
LEAD_START = 744          # drone frame index where the opening drone segment ends (T=12.4s)
LEAD = 0.8
STILLS2 = [
 ('image21.png','contain',1.00,1.10,(0.50,0.50),(0.58,0.50),('THE FAÇADE','Warm uplighting · jali screens · concealed linear light')),
 ('image22.png','cover',  1.00,1.18,(0.45,0.55),(0.72,0.42),('CORNER VOLUME','Arched recess · linear light · deep reveals')),
 ('image23.png','cover',  1.18,1.02,(0.65,0.45),(0.40,0.52),('JALI SCREENS','Light climbs the wall and breathes through the pattern')),
 ('image25.jpeg','cover', 1.00,1.20,(0.50,0.66),(0.50,0.48),('THE ENTRANCE','Stepped LED treads · ground uplights · arched timber doors')),
 ('image24.png','cover',  1.15,1.00,(0.72,0.50),(0.40,0.52),('EAST ELEVATION','Planter lighting · window hoods · reflections on stone')),
 ('image1.png','contain', 1.10,1.00,(0.62,0.50),(0.50,0.50),('FAÇADE STUDY','Monochrome lighting study')),
 ('image7.png','contain', 1.00,1.08,(0.45,0.50),(0.55,0.50),('LUX STUDY','Designed light levels · 12–27 lx · 55–80 lx · 200 lx at the entrance')),
]
DUR, STEP = 5.0, 4.4

def lead_frame(k):
    im = Image.open(FRAMES + 'f%05d.jpg' % (LEAD_START + k)).convert('RGB')
    if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0

def stills2(path):
    p = encoder(path); total = STEP * (len(STILLS2) - 1) + DUR; n = int(total * FPS)
    imgs = [load(s[0]) for s in STILLS2]
    caps = [text_layer([(s[6][0], (230, 1860), 88, 'Bold', (244, 236, 222), 16, 'l'),
                        (s[6][1], (232, 1985), 48, 'Italic', (255, 196, 118), 3, 'l')]) for s in STILLS2]
    for i in range(n):
        t = i / FPS; acc = None
        for j, s in enumerate(STILLS2):
            tj = t - j * STEP
            if tj < 0 or tj > DUR: continue
            u = tj / DUR
            pr = ease((tj - 0.25) / 1.9)
            if j == 0: pr = 0.45 + 0.55 * ease((tj - 0.2) / 2.0)      # already half-lit as the drone dissolves in
            f = still_frame(imgs[j], s[1], s[2], s[3], s[4], s[5], u, pr)
            f = comp_text(f, caps[j], ease((tj - 2.0) / 0.7) * (1 - ease((tj - (DUR - 0.5)) / 0.4)))
            al = ease(tj / 0.6) if (tj < 0.6 and j > 0) else 1.0
            acc = f if acc is None else acc * (1 - al) + f * al
        if t < LEAD:                                   # dissolve from the drone approach into the first real photo
            a = ease(t / LEAD); acc = lead_frame(i) * (1 - a) + acc * a
        if t > total - 0.7: acc = acc * (1 - ease((t - (total - 0.7)) / 0.7))
        if t >= LEAD: acc = grain(acc * VIG, i)
        put(p, acc)
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    stills2(OUT + '/stills2.mp4')
