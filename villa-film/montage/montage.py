#!/usr/bin/env python3
"""Final montage builder: intro (elevation line-drawing + titles), detail stills with
'lights off -> on' reveal, and end card.  The 3D drone film frames are encoded separately.
usage: montage.py <outdir> <width> <height> [test]"""
import sys, os, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]; W = int(sys.argv[2]); H = int(sys.argv[3]); TEST = len(sys.argv) > 4 and sys.argv[4] == 'test'
FPS = 60
MEDIA = '/tmp/claude-0/-home-user-stingerws/1697802c-ee8f-5260-9241-5df18ba090da/scratchpad/src/x/ppt/media/'
os.makedirs(OUT, exist_ok=True)
S = W / 3840.0                       # global scale vs 4K design size
GOLD = np.array([1.0, 0.78, 0.47], np.float32)
FS = '/usr/share/fonts/truetype/liberation/LiberationSerif-%s.ttf'

def smooth(x, a=0.0, b=1.0):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)

def font(sz, style='Regular'): return ImageFont.truetype(FS % style, max(8, int(sz * S)))
def spaced(draw, xy, text, fnt, fill, spacing, anchor='l'):
    # letter-spaced text; anchor l/m
    widths = [draw.textlength(c, font=fnt) for c in text]; total = sum(widths) + spacing * S * (len(text) - 1)
    x, y = xy
    if anchor == 'm': x -= total / 2
    for c, w in zip(text, widths):
        draw.text((x, y), c, font=fnt, fill=fill); x += w + spacing * S
    return total

def text_layer(items):
    """items: (text, (x,y) in 4K px, size, style, color(rgb 0-255), spacing, anchor) -> float32 RGB premult + alpha"""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for text, (x, y), sz, style, col, sp, anc in items:
        spaced(d, (x * S, y * S), text, font(sz, style), col + (255,), sp, anc)
    a = np.asarray(im, np.float32) / 255.0
    return a[..., :3], a[..., 3:4]

def comp_text(frame, layer, k):
    rgb, a = layer; a = a * k
    return frame * (1 - a) + rgb * a

# film-grain tile (cheap per-frame variation by random offset)
_rng = np.random.default_rng(7)
GRAIN = (_rng.standard_normal((512, 512, 1)).astype(np.float32) * 0.018)
def grain(frame, i):
    ox, oy = (i * 97) % 512, (i * 53) % 512
    g = np.roll(np.roll(GRAIN, ox, 1), oy, 0)
    gy = np.tile(g, (H // 512 + 1, W // 512 + 1, 1))[:H, :W]
    return frame + gy

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1.0 - 0.55 * (((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2) * 1.6))[..., None].astype(np.float32)

def encoder(path):
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast' if TEST else 'slow', '-crf', '28' if TEST else '16', '-pix_fmt', 'yuv420p',
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', path]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)
def put(p, frame):
    p.stdin.write((np.clip(frame, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())

def load(name, bg=(0, 0, 0)):
    im = Image.open(MEDIA + name)
    if im.mode == 'RGBA':
        b = Image.new('RGB', im.size, bg); b.paste(im, mask=im.split()[3]); return b
    return im.convert('RGB')

def place(im, w_px, cx, cy):
    """image resized to width w_px*S, centered at (cx,cy) in 4K coords; returns float32 canvas RGB"""
    k = w_px * S / im.width; r = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    c = Image.new('RGB', (W, H), (0, 0, 0)); c.paste(r, (int(cx * S - r.width / 2), int(cy * S - r.height / 2)))
    return np.asarray(c, np.float32) / 255.0

# ------------------------------------------------------------------ INTRO
def intro(path, dur=5.6):
    p = encoder(path); n = int(dur * FPS)
    line = load('image4.png')
    L = place(line, 2900, 1920, 1000).mean(-1, keepdims=True)
    Lim = Image.fromarray((np.clip(L[..., 0], 0, 1) * 255).astype(np.uint8))
    G = np.asarray(Lim.filter(ImageFilter.GaussianBlur(max(2, 7 * S))), np.float32)[..., None] / 255.0
    G2 = np.asarray(Lim.filter(ImageFilter.GaussianBlur(max(4, 26 * S))), np.float32)[..., None] / 255.0
    T1 = text_layer([('FACADE LIGHTING DESIGN', (1920, 1560), 130, 'Bold', (244, 236, 222), 24, 'm')])
    logoI = load('image2.png'); logoL = place(logoI, 300, 1920, 330)
    T2 = text_layer([('DESIGNED BY  JELLYFISH ARCHITECTURAL LIGHTING', (1920, 1760), 46, 'Regular', (232, 224, 210), 10, 'm')])
    # x range of drawing
    x0, x1 = 1920 * S - 1450 * S, 1920 * S + 1450 * S
    for i in range(n):
        t = i / FPS
        edge = x0 + (x1 - x0) * ease((t - 0.4) / 2.6) * 1.0 + 160 * S
        M = smooth(xx[..., None], edge - 160 * S, edge)  # 1 -> not revealed yet
        M = 1 - M
        warm = smooth(xx[..., None], edge - 420 * S, edge - 40 * S)  # near edge: golden
        col = (np.ones(3, np.float32) * (1 - 0.55 * warm) + GOLD * 0.55 * warm)  # white -> gold near edge
        f = (L * col + G * GOLD * 0.9 + G2 * GOLD * 0.55) * M
        f = f * ease(t / 0.8)
        f = comp_text(f, T1, ease((t - 2.9) / 1.1))
        f = f + logoL * ease((t - 1.2) / 1.4) * 0.95
        f = comp_text(f, T2, ease((t - 3.4) / 1.0))
        f = f * (1 - ease((t - (dur - 0.6)) / 0.6))
        f = grain(f * VIG, i); put(p, f)
    p.stdin.close(); p.wait()

# ----------------------------------------------------------------- STILLS
STILLS = [  # file, mode, zoom0, zoom1, (cx0,cy0)->(cx1,cy1) in relative image coords, caption
    ('image21.png', 'contain', 1.00, 1.12, (0.50, 0.50), (0.62, 0.50), ('THE FAÇADE', 'Warm uplighting · jali screens · concealed linear light')),
    ('image22.png', 'cover',   1.00, 1.14, (0.55, 0.60), (0.70, 0.42), ('CORNER VOLUME', 'Arched recess · linear light · deep reveals')),
    ('image23.png', 'cover',   1.04, 1.16, (0.35, 0.40), (0.60, 0.48), ('JALI SCREENS', 'Light that climbs the wall and breathes through the pattern')),
    ('image25.jpeg', 'cover',  1.00, 1.15, (0.50, 0.62), (0.50, 0.50), ('THE ENTRANCE', 'Stepped LED treads · ground uplights · arched timber doors')),
    ('image24.png', 'cover',   1.00, 1.12, (0.30, 0.55), (0.62, 0.50), ('EAST ELEVATION', 'Planter lighting · window hoods · reflections on stone')),
]
ST_DUR, ST_STEP = 4.0, 3.4
def still_frame(im, mode, z0, z1, c0, c1, u, p):
    iw, ih = im.size
    k0 = (W / iw) if mode == 'contain' else max(W / iw, H / ih)
    k = k0 * (z0 + (z1 - z0) * ease(u))
    cx = (c0[0] + (c1[0] - c0[0]) * ease(u)) * iw; cy = (c0[1] + (c1[1] - c0[1]) * ease(u)) * ih
    if mode == 'cover':   # keep crop inside the image
        hw, hh = W / 2 / k, H / 2 / k; cx = min(max(cx, hw), iw - hw); cy = min(max(cy, hh), ih - hh)
    ox, oy = cx - W / 2 / k, cy - H / 2 / k
    out = im.transform((W, H), Image.AFFINE, (1 / k, 0, ox, 0, 1 / k, oy), resample=Image.BICUBIC, fillcolor=(0, 0, 0))
    I = np.asarray(out, np.float32) / 255.0
    lum = (I * np.array([.2126, .7152, .0722], np.float32)).sum(-1, keepdims=True)
    off = np.concatenate([lum * 0.07 + 0.010, lum * 0.09 + 0.018, lum * 0.17 + 0.042], -1)
    lb = np.asarray(Image.fromarray((lum[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(2, 40 * S))), np.float32)[..., None] / 255.0
    d = yy[..., None] / H
    m = smooth(p - (1 - d) * 0.62 + 0.25 * lb, 0, 0.35)
    f = off * (1 - m) + I * m
    # soft warm bloom as the light arrives
    f = f + (lb * m * (1 - m) * 1.2) * GOLD * 0.35
    return f

def stills(path):
    p = encoder(path); total = ST_STEP * (len(STILLS) - 1) + ST_DUR; n = int(total * FPS)
    imgs = [load(s[0]) for s in STILLS]
    caps = [text_layer([(s[6][0], (230, 1860), 88, 'Bold', (244, 236, 222), 16, 'l'),
                        (s[6][1], (232, 1985), 48, 'Italic', (255, 196, 118), 3, 'l')]) for s in STILLS]
    line = np.zeros((H, W, 1), np.float32)
    for i in range(n):
        t = i / FPS; acc = None
        for j, s in enumerate(STILLS):
            tj = t - j * ST_STEP
            if tj < 0 or tj > ST_DUR: continue
            u = tj / ST_DUR; pr = ease((tj - 0.25) / 1.9)
            f = still_frame(imgs[j], s[1], s[2], s[3], s[4], s[5], u, pr)
            f = comp_text(f, caps[j], ease((tj - 2.0) / 0.7) * (1 - ease((tj - (ST_DUR - 0.5)) / 0.4)))
            al = ease(tj / 0.6) if tj < 0.6 else 1.0
            acc = f if acc is None else acc * (1 - al) + f * al
        if acc is None: acc = np.zeros((H, W, 3), np.float32)
        if t > total - 0.7: acc = acc * (1 - ease((t - (total - 0.7)) / 0.7))
        put(p, grain(acc * VIG, i))
    p.stdin.close(); p.wait()

# --------------------------------------------------------------- END CARD
def endcard(path, dur=6.5):
    p = encoder(path); n = int(dur * FPS)
    logo = load('image2.png'); Lg = place(logo, 560, 1920, 800)
    Gl = np.asarray(Image.fromarray((np.clip(Lg.mean(-1), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(4, 40 * S))), np.float32)[..., None] / 255.0
    T = text_layer([('JELLYFISH ARCHITECTURAL LIGHTING', (1920, 1290), 62, 'Bold', (244, 236, 222), 22, 'm'),
                    ('FACADE LIGHTING DESIGN', (1920, 1430), 40, 'Regular', (255, 196, 118), 12, 'm'),
                    ('+966 56831 3692     jellyfish-lighting.com', (1920, 1640), 44, 'Regular', (232, 224, 210), 8, 'm')])
    for i in range(n):
        t = i / FPS
        a = ease((t - 0.3) / 1.8)
        f = Lg * a + Gl * GOLD * 0.7 * a * (0.6 + 0.4 * math.sin(t * 1.3))
        f = comp_text(f, T, ease((t - 1.6) / 1.2))
        f = f * (1 - ease((t - (dur - 0.9)) / 0.9))
        put(p, grain(f * VIG, i))
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    which = sys.argv[5] if len(sys.argv) > 5 else 'all'
    if which in ('all', 'intro'): intro(OUT + '/intro.mp4')
    if which in ('all', 'stills'): stills(OUT + '/stills.mp4')
    if which in ('all', 'end'): endcard(OUT + '/end.mp4')
