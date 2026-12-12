"""Procedural 2D renderer: environments (layered, animated), bible-driven characters,
poses, expressions, lip-sync, cinematic camera and transitions. Pure Pillow."""
import math, random
from PIL import Image, ImageDraw, ImageChops, ImageFilter
from .util import hexrgb, settings
from . import bible

WW, WH, GY = 1600, 900, 650   # world size, ground y

def clamp(v, a, b): return max(a, min(b, v))
def lerp(a, b, u): return a + (b - a) * u
def ease(u): return u * u * (3 - 2 * u)

class Cam:
    def __init__(s, W, H, zoom, cx, cy, shake=(0, 0)):
        s.W, s.H = W, H
        s.z = zoom * W / WW
        s.zoom = zoom
        s.cx = clamp(cx, WW / 2 / zoom, WW - WW / 2 / zoom)
        s.cy = clamp(cy, WH / 2 / zoom, WH - WH / 2 / zoom)
        s.sx, s.sy = shake
    def p(s, x, y, par=1.0):
        return ((x - s.cx * par) * s.z + s.W / 2 + s.sx, (y - s.cy * par) * s.z + s.H / 2 + s.sy)
    def w(s, v): return v * s.z

class Ctx:
    def __init__(s, img, cam, t):
        s.img, s.d, s.cam, s.t = img, ImageDraw.Draw(img), cam, t
    def poly(s, pts, fill, par=1.0, outline=None, width=0):
        s.d.polygon([s.cam.p(x, y, par) for x, y in pts], fill=fill, outline=outline, width=int(s.cam.w(width)) if width else 0)
    def rect(s, x0, y0, x1, y1, fill, par=1.0, r=0):
        a, b = s.cam.p(x0, y0, par), s.cam.p(x1, y1, par)
        if r: s.d.rounded_rectangle([a, b], radius=s.cam.w(r), fill=fill)
        else: s.d.rectangle([a, b], fill=fill)
    def ell(s, cx, cy, rx, ry, fill, par=1.0, outline=None, width=0):
        x, y = s.cam.p(cx, cy, par)
        s.d.ellipse([x - s.cam.w(rx), y - s.cam.w(ry), x + s.cam.w(rx), y + s.cam.w(ry)], fill=fill, outline=outline, width=max(1, int(s.cam.w(width))) if width else 0)
    def line(s, pts, fill, width, par=1.0, round_ends=True):
        P = [s.cam.p(x, y, par) for x, y in pts]
        w = max(1, int(s.cam.w(width)))
        s.d.line(P, fill=fill, width=w, joint="curve")
        if round_ends:
            for x, y in (P[0], P[-1]):
                s.d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=fill)

def shade(c, f):
    return tuple(int(clamp(v * f, 0, 255)) for v in c)

# ---------------------------------------------------------------- environments
def gradient(W, H, top, bot):
    g = Image.linear_gradient("L").resize((W, H))
    return Image.composite(Image.new("RGB", (W, H), bot), Image.new("RGB", (W, H), top), g)

_skycache = {}
def sky(W, H, lighting):
    k = (W, H, tuple(lighting["sky"]))
    if k not in _skycache:
        _skycache[k] = gradient(W, H, hexrgb(lighting["sky"][0]), hexrgb(lighting["sky"][1]))
    return _skycache[k].copy()

def tree(c, x, base, h, t, par=1.0, sway=1.0, col=(70, 140, 70)):
    s = math.sin(t * 1.3 + x * 0.01) * 6 * sway
    c.rect(x - h * 0.05, base - h * 0.55, x + h * 0.05, base, (105, 74, 48), par)
    for dx, dy, r, f in ((0, -0.72, 0.32, 1.0), (-0.2, -0.58, 0.24, 0.92), (0.2, -0.58, 0.24, 1.08), (0.0, -0.9, 0.2, 1.1)):
        c.ell(x + dx * h + s * (1 + -dy), base + dy * h, r * h, r * h * 0.95, shade(col, f), par)

def cloud(c, x, y, s, par):
    for dx, dy, r in ((0, 0, 40), (45, -12, 50), (95, 0, 38), (45, 14, 42)):
        c.ell(x + dx * s, y + dy * s, r * s, r * s * 0.7, (255, 255, 255), par)

def building(c, x, w, h, col, par=1.0, base=GY, win=True, t=0):
    c.rect(x, base - h, x + w, base, col, par)
    c.rect(x - 6, base - h - 10, x + w + 6, base - h, shade(col, 0.8), par)
    if win:
        for i in range(int(w // 55)):
            for j in range(int(h // 70)):
                lit = (hash((int(x), i, j)) % 5) == 0
                c.rect(x + 14 + i * 55, base - h + 20 + j * 70, x + 14 + i * 55 + 32, base - h + 20 + j * 70 + 42,
                       (255, 230, 150) if lit else (170, 205, 230), par)

def house(c, x, w, h, wall, roof, par=1.0, base=GY):
    c.rect(x, base - h, x + w, base, wall, par)
    c.poly([(x - 20, base - h), (x + w / 2, base - h - h * 0.45), (x + w + 20, base - h)], roof, par)
    c.rect(x + w * 0.42, base - h * 0.55, x + w * 0.58, base, (110, 70, 45), par)
    c.rect(x + w * 0.1, base - h * 0.7, x + w * 0.32, base - h * 0.42, (180, 215, 235), par)
    c.rect(x + w * 0.68, base - h * 0.7, x + w * 0.9, base - h * 0.42, (180, 215, 235), par)

def car(c, x, base, col, par=1.0):
    c.rect(x, base - 52, x + 190, base - 14, col, par, r=14)
    c.rect(x + 40, base - 92, x + 150, base - 48, shade(col, 1.1), par, r=16)
    c.rect(x + 52, base - 86, x + 100, base - 52, (200, 230, 245), par)
    c.rect(x + 104, base - 86, x + 142, base - 52, (200, 230, 245), par)
    for wx in (x + 40, x + 150): c.ell(wx, base - 12, 20, 20, (35, 35, 40), par); c.ell(wx, base - 12, 8, 8, (170, 170, 175), par)

def bench(c, x, base):
    c.rect(x, base - 70, x + 170, base - 58, (130, 88, 55)); c.rect(x, base - 40, x + 170, base - 30, (150, 100, 62))
    c.rect(x + 12, base - 30, x + 22, base, (60, 60, 65)); c.rect(x + 148, base - 30, x + 158, base, (60, 60, 65))

def lamp(c, x, base, par=1.0):
    c.rect(x - 5, base - 260, x + 5, base, (55, 58, 65), par); c.ell(x, base - 268, 18, 18, (255, 235, 160), par)

def crowd(c, base, t, par, n=5, seed=1):
    r = random.Random(seed)
    for i in range(n):
        x = (r.random() * 2400 - 400 + t * (20 + 10 * r.random()) * (1 if i % 2 else -1)) % 2400 - 400
        col = tuple(r.randint(60, 220) for _ in range(3)); h = 120 + r.random() * 30
        c.rect(x - 14, base - h * 0.6, x + 14, base - h * 0.15, col, par, r=6)
        c.ell(x, base - h * 0.75, 11, 11, (225, 175, 135), par)
        c.line([(x - 6, base - h * 0.15), (x - 6 + math.sin(t * 4 + i) * 6, base)], (50, 50, 70), 7, par)
        c.line([(x + 6, base - h * 0.15), (x + 6 - math.sin(t * 4 + i) * 6, base)], (50, 50, 70), 7, par)

def particles(c, kind, t, par=1.2):
    r = random.Random(7)
    for i in range(18):
        x = (r.random() * 2000 - 200 + t * (50 + 30 * r.random())) % 2000 - 200
        y = (r.random() * 800 + math.sin(t * 1.5 + i) * 25 + t * 12) % 800
        if kind == "leaves": c.ell(x, y, 7, 4, (200, 150, 50), par)
        else: c.ell(x, y, 3, 3, (255, 245, 210), par)

def draw_environment(c, loc_id, loc, lighting, t):
    kind, pal, mot = loc["kind"], loc["palette"], loc["motion"]
    ground, far, mid = (hexrgb(pal[k]) for k in ("ground", "far", "mid"))
    if kind == "outdoor":
        for i, (x, y, s) in enumerate(((150, 120, 1.2), (700, 70, 0.9), (1250, 150, 1.4), (1900, 90, 1.0), (-500, 100, 1.1))):
            cloud(c, (x + t * 9 * (1 + i * .1)) % 2600 - 600, y, s, 0.2)
        if loc_id == "park":
            for x in range(-700, 2500, 260): c.ell(x + 100, GY - 30, 330, 190, shade(far, 0.95), 0.4)
            for x in range(-400, 2400, 340): tree(c, x, GY - 20, 330, t, 0.6, 0.6, shade(hexrgb("#4F8F4A"), 1.0))
            c.rect(-900, GY - 15, 2600, 900, ground, 1.0)
            tree(c, 280, GY + 20, 560, t, 1.0, 1.0, (60, 130, 60))
            bench(c, 1050, GY + 20)
            for x in range(-300, 2200, 55):
                c.line([(x, GY + 40), (x + math.sin(t * 2 + x) * 6, GY + 18)], (90, 160, 70), 4)
            c.rect(-900, GY + 150, 2600, GY + 190, (205, 185, 140), 1.0)  # path
        elif loc_id == "street":
            for i, x in enumerate(range(-700, 2500, 170)):
                building(c, x, 150, 240 + (i * 53) % 150, shade(far, 0.9 + (i % 3) * .08), 0.4, GY - 10)
            for i, x in enumerate(range(-600, 2500, 330)):
                building(c, x, 300, 250 + (i * 71) % 110, shade(mid, 0.85 + (i % 3) * .1), 0.7, GY, t=t) if i % 2 else house(c, x, 280, 220, shade(mid, 1.1), (150, 70, 55), 0.7)
            c.rect(-900, GY - 5, 2600, 900, ground, 1.0)
            c.rect(-900, GY + 110, 2600, 900, (70, 72, 80), 1.0)
            for x in range(-900, 2600, 160): c.rect(x, GY + 190, x + 80, GY + 200, (235, 235, 235))
            for x in (300, 900, 1500): lamp(c, x, GY + 10)
            if "cars" in mot:
                car(c, (t * 110) % 2600 - 600, GY + 170, (200, 60, 60)); car(c, 2200 - (t * 80) % 2800, GY + 145, (70, 110, 190))
        else:  # school
            c.rect(-900, GY - 10, 2600, 900, ground, 1.0)
            building(c, 360, 880, 300, mid, 0.8, GY, t=t)
            c.rect(740, GY - 140, 860, GY, (90, 60, 45), 0.8)
            c.poly([(300, GY - 300), (800, GY - 400), (1300, GY - 300)], shade(mid, 0.7), 0.8)
            c.rect(1380, GY - 380, 1388, GY + 20, (80, 80, 85), 1.0)
            fw = math.sin(t * 3) * 10
            c.poly([(1388, GY - 376), (1470, GY - 360 + fw), (1388, GY - 330)], (230, 190, 40), 1.0)
            for x in range(-300, 2200, 90): c.rect(x, GY + 30, x + 8, GY + 110, (120, 90, 60)); 
            c.rect(-300, GY + 50, 2200, GY + 60, (120, 90, 60))
        if "crowd" in mot: crowd(c, GY + 60, t, 0.9, 4, hash(loc_id) % 50)
    else:  # indoor
        c.rect(-800, -400, 2400, GY + 20, far, 1.0)
        c.rect(-800, GY - 50, 2400, GY + 20, shade(far, 0.85), 1.0)
        c.rect(-800, GY + 20, 2400, 1400, ground, 1.0)
        for x in range(-800, 2400, 130): c.line([(x, GY + 20), (x - 80, 1000)], shade(ground, 0.88), 3)
        wx = 1020 if loc_id == "home" else 1100
        sk = sky(260, 200, lighting)
        a, b = c.cam.p(wx, 190), c.cam.p(wx + 330, 470)
        c.img.paste(sk.resize((max(1, int(b[0] - a[0])), max(1, int(b[1] - a[1])))), (int(a[0]), int(a[1])))
        c.d.rectangle([a, b], outline=(250, 245, 235), width=max(2, int(c.cam.w(12))))
        c.line([(wx + 165, 190), (wx + 165, 470)], (250, 245, 235), 9); c.line([(wx, 330), (wx + 330, 330)], (250, 245, 235), 9)
        if loc_id == "home":
            c.rect(120, GY - 150, 520, GY - 10, (90, 120, 160), r=30); c.rect(100, GY - 230, 540, GY - 120, (80, 108, 148), r=30)  # sofa
            c.rect(620, 230, 760, 330, (210, 190, 150)); c.rect(630, 240, 750, 320, (130, 170, 140))  # picture
            c.rect(1400, GY - 330, 1560, GY, (110, 75, 50))  # shelf
            for i in range(3): c.rect(1400, GY - 330 + i * 110, 1560, GY - 320 + i * 110, (80, 55, 38))
            c.ell(1480, GY - 340 + 60, 22, 22, (200, 80, 70)); c.ell(1450, GY - 230 + 50, 18, 18, (80, 150, 200))
            c.rect(850, GY - 10, 1000, GY + 10, (140, 90, 60))
        else:
            c.rect(-100, GY - 150, 1000, GY + 10, (120, 80, 60)); c.rect(-100, GY - 165, 1000, GY - 145, (170, 120, 85))
            for i in range(4):
                c.line([(180 + i * 220, 60), (180 + i * 220, 190)], (60, 60, 60), 4)
                c.ell(180 + i * 220, 215, 38, 28, (255, 215, 140))
            for x in (1250, 1500):
                c.ell(x, GY + 5, 70, 14, (80, 55, 40)); c.rect(x - 7, GY - 90, x + 7, GY, (80, 55, 40)); c.ell(x, GY - 95, 78, 12, (140, 95, 65))
                c.ell(x + 20, GY - 112, 12, 7, (240, 240, 240))
            if "steam" in mot:
                for i in range(3):
                    sx = 1270 + i * 8; c.line([(sx, GY - 125), (sx + math.sin(t * 2 + i) * 10, GY - 160 - (t * 20 + i * 10) % 30)], (255, 255, 255), 3)
        if "dust" in mot or "window_light" in mot: particles(c, "dust", t)

def foreground(c, loc_id, loc, t):
    if loc["kind"] == "outdoor" and loc_id in ("park", "street", "school"):
        for x in range(-300, 2300, 120):
            h = 40 + (x * 7) % 30
            c.line([(x, 900), (x + math.sin(t * 2 + x) * 8, 900 - h)], (60, 125, 55), 8, 1.25)
    if "leaves" in loc["motion"]: particles(c, "leaves", t)

def lighting_pass(img, lighting):
    a = lighting["alpha"]
    if a > 0: img = Image.blend(img, Image.new("RGB", img.size, tuple(lighting["tint"])), a) if a < 0.3 else img
    return img

# ---------------------------------------------------------------- poses
def pose(name, t, mb, speaking=False):
    """Returns joint dict. Angles: 0=down, +=forward, 180=up."""
    g = mb["gesture_amp"]; sw = mb["idle_sway"]
    P = dict(la=(8, 6), ra=(8, 6), ll=0, rl=0, bob=0, lean=0, tilt=0, sit=False, up=0)
    ph = t * (mb["walk_speed"] / mb["stride"] / 6)
    if name in ("walk", "run"):
        f = 1.0 if name == "walk" else 1.7
        s = math.sin(ph * f * 2 * math.pi * 0.5)
        sw_ = mb["arm_swing"] * f; stride = (28 if name == "walk" else 50) * mb["stride"] / 30
        P.update(ll=s * stride, rl=-s * stride, la=(-s * sw_ + 6, 10 + 30 * (f - 1)), ra=(s * sw_ + 6, 10 + 30 * (f - 1)),
                 bob=abs(s) * mb["walk_bob"] * f, lean=(6 if name == "walk" else 18))
    elif name == "sit":
        P.update(sit=True, la=(20, 20), ra=(30, 25), bob=math.sin(t * 2) * sw * .3)
    elif name == "jump":
        u = (t * 1.6) % 1.0
        P.update(up=math.sin(u * math.pi) * 90, la=(150, 10), ra=(150, 10), ll=18, rl=-18)
    elif name == "wave":
        P.update(ra=(150 + math.sin(t * 9) * 12, 40 + math.sin(t * 9) * 25), la=(8, 8), bob=math.sin(t * 2) * sw)
    elif name == "point":
        P.update(ra=(90, 4), la=(10, 8), lean=6, bob=math.sin(t * 2) * sw * .5)
    elif name == "celebrate":
        s = math.sin(t * 8)
        P.update(la=(165 + s * 10, 10), ra=(165 - s * 10, 10), up=abs(s) * 35, ll=s * 10, rl=-s * 10)
    elif name == "think":
        P.update(ra=(145, 120), la=(30, 90), tilt=8, bob=math.sin(t * 1.5) * sw * .5)
    elif name == "listen":
        P.update(tilt=6, la=(10, 10), ra=(10, 10), bob=math.sin(t * 1.7) * sw)
    elif name == "talk" or speaking:
        s = math.sin(t * 5.2) * g
        P.update(la=(14 + max(0, s) * 28, 30 + s * 20), ra=(20 + max(0, -s) * 40 * g, 50 + s * 20), tilt=math.sin(t * 2.3) * 3 * g, bob=math.sin(t * 2.5) * sw)
    else:  # idle/stand
        P.update(bob=math.sin(t * 1.8) * sw * .5, la=(8 + math.sin(t * 1.8) * 2, 6), ra=(8 - math.sin(t * 1.8) * 2, 6))
    return P

# ---------------------------------------------------------------- characters
def draw_character(c, ch, x, gy, facing, pose_name, expr_name, t, mouth=None, speaking=False, scale=1.0):
    a, o, mb = ch["appearance"], ch["outfit"], ch["motion"]
    skin, hair, eye, top, dtl, pants, shoes = (hexrgb(v) for v in (a["skin_hex"], a["hair_hex"], a["eye_hex"], o["top_hex"], o["detail_hex"], o["pants_hex"], o["shoes_hex"]))
    H = a["height_cm"] * 1.9 * scale
    head_d = H * a["head_ratio"]
    body = H - head_d
    leg = body * 0.50; torso = body * 0.50
    P = pose(pose_name, t, mb, speaking)
    ex = bible.expressions()[expr_name]
    f = facing
    ol = (40, 30, 30)
    hip_y = gy - leg - P["bob"] - P["up"] + (leg * 0.45 if P["sit"] else 0)
    if P["sit"]:
        c.rect(x - 60 * scale, gy - leg * 0.55, x + 60 * scale, gy - leg * 0.55 + 14, (120, 85, 55), r=4)
        c.rect(x - 50 * scale, gy - leg * 0.55 + 14, x - 40 * scale, gy, (90, 65, 42)); c.rect(x + 40 * scale, gy - leg * 0.55 + 14, x + 50 * scale, gy, (90, 65, 42))
    hx = x + f * P["lean"] * 0.4
    sh = (hx, hip_y - torso)
    lw = H * 0.055
    def seg(p0, ang, ln):
        r = math.radians(ang); return (p0[0] + f * math.sin(r) * ln, p0[1] + math.cos(r) * ln)
    # far limbs
    def leg_draw(ang, col):
        hp = (x, hip_y)
        if P["sit"]:
            k = (hp[0] + f * leg * 0.6, hp[1] - 2); fo = (k[0] + f * 4, gy - 6)
            c.line([hp, k, fo], col, lw)
            c.ell(fo[0] + f * 10, gy - 6, lw * 0.9, lw * 0.5, shoes)
        else:
            fo = seg(hp, ang, leg); c.line([hp, fo], col, lw)
            c.ell(fo[0] + f * lw * 0.5, fo[1] + 2, lw * 0.95, lw * 0.5, shoes)
    def arm_draw(spec, col):
        up, fb = spec
        e = seg(sh, up, torso * 0.58); h = seg(e, up + fb, torso * 0.52)
        c.line([(sh[0], sh[1] + 6), e, h], col, lw * 1.0)
        c.ell(h[0], h[1], lw * 0.55, lw * 0.55, skin)
    far = shade(pants, 0.82)
    leg_draw(P["ll"], far); arm_draw(P["la"], shade(top, 0.82))
    leg_draw(P["rl"], pants)
    # torso
    tw = H * 0.17 * (1.12 if a["height_cm"] > 160 else 1.0)
    c.poly([(hx - tw * .8, sh[1]), (hx + tw * .8, sh[1]), (hx + tw, hip_y + 8), (hx - tw, hip_y + 8)], top)
    c.ell(hx, sh[1], tw * .8, tw * .28, top)
    c.ell(hx, hip_y + 8, tw, tw * .22, top)
    if o["top"] == "hoodie":
        c.rect(hx - tw * .45, hip_y - torso * .3, hx + tw * .45, hip_y - torso * .08, dtl, r=6)
        c.ell(hx, sh[1] - 2, tw * .55, tw * .22, dtl)
    elif o["top"] == "jacket":
        c.line([(hx + f * 2, sh[1] + 6), (hx + f * 2, hip_y + 6)], dtl, 5)
        c.rect(hx - tw * .8, hip_y - 6, hx + tw, hip_y + 12, dtl)
    else:
        c.line([(hx - tw * .9, sh[1] + torso * .25), (hx + tw * .9, sh[1] + torso * .25)], dtl, 6)
        c.line([(hx - tw, hip_y - 4), (hx + tw, hip_y - 4)], dtl, 10)
    arm_draw(P["ra"], top)
    # head
    tilt = P["tilt"]
    hxc, hyc = hx + f * tilt * 0.3 + f * P["lean"] * 0.2, sh[1] - head_d * 0.55
    fw = {"round": 1.0, "oval": 0.92, "square": 1.02}[a["face_shape"]]
    rx, ry = head_d * 0.5 * fw, head_d * 0.5 * (0.96 if a["face_shape"] == "round" else 1.04)
    c.ell(hxc - f * rx * 0.1, sh[1] - 4, head_d * .1, head_d * .12, skin)  # neck
    hs = a["hair_style"]
    if hs == "ponytail":
        sway = math.sin(t * 3) * 8
        c.ell(hxc - f * (rx * 1.15 + sway), hyc + ry * 0.2, rx * .28, ry * .6, hair)
        c.ell(hxc - f * rx * 0.95, hyc - ry * 0.25, rx * .1, ry * .1, (214, 60, 60))
    if hs == "gray_side":
        c.ell(hxc - rx * .9, hyc - ry * .1, rx * .25, ry * .3, hair); c.ell(hxc + rx * .9, hyc - ry * .1, rx * .25, ry * .3, hair)
    c.ell(hxc - f * rx * 0.97, hyc + ry * .1, rx * .12, ry * .16, skin)  # ear
    c.ell(hxc, hyc, rx, ry, skin, outline=ol, width=2)
    # hair front
    hb = [c.cam.p(hxc - rx * 1.04, hyc - ry * 1.04), c.cam.p(hxc + rx * 1.04, hyc + ry * 1.04)]
    if hs in ("short_spiky", "ponytail"):
        c.d.chord(hb, 188, 352, fill=hair)
        if hs == "short_spiky":
            for i, dx in enumerate((-.5, -.15, .2, .55)):
                c.poly([(hxc + dx * rx - rx * .22, hyc - ry * .88), (hxc + dx * rx + rx * .03 * f, hyc - ry * (1.28 - .06 * (i % 2))), (hxc + dx * rx + rx * .25, hyc - ry * .88)], hair)
    elif hs == "gray_side":
        c.d.chord(hb, 205, 335, fill=hair)
        c.d.chord(hb, 30, 150, fill=hair)  # beard
        c.line([(hxc - rx * .35, hyc + ry * .28), (hxc + rx * .35, hyc + ry * .28)], hair, ry * .14)  # moustache
    # eyes
    ey = hyc - ry * 0.02
    blink = (t * mb["blink_rate"]) % 1.0 < 0.06
    eo = 0.05 if blink else ex["eye_open"]
    look = (0, -1) if ex.get("look_up") else (f * 0.35, 0)
    er = head_d * 0.085
    for sx in (-1, 1):
        ex_ = hxc + sx * rx * 0.4 + f * rx * 0.08
        if eo < 0.15:
            c.line([(ex_ - er, ey), (ex_, ey + er * (.4 if ex["mouth_curve"] > .5 else -.2)), (ex_ + er, ey)], ol, 3)
        else:
            c.ell(ex_, ey, er, er * min(1.2, eo) * 1.05, (255, 255, 255), outline=ol, width=2)
            c.ell(ex_ + look[0] * er * .5, ey + look[1] * er * .4, er * .62, er * .62 * min(1, eo + .1), eye)
            c.ell(ex_ + look[0] * er * .5, ey + look[1] * er * .4, er * .3, er * .3, (15, 10, 10))
            c.ell(ex_ + look[0] * er * .5 + er * .2, ey + look[1] * er * .4 - er * .2, er * .13, er * .13, (255, 255, 255))
        by = ey - er * 1.9 - ex["brow_raise"] * er * 0.9
        tl = ex["brow_tilt"] * er * 0.9 * (1 if sx * f > 0 else 1)  # inner end offset
        inner, outer = hxc + sx * rx * .2 + f * rx * .08, hxc + sx * rx * .62 + f * rx * .08
        bw = head_d * .035 if "thick" in a["eyebrows"] or "bushy" in a["eyebrows"] else head_d * .022
        bc = hair if a["hair_hex"] != "#C9CCD2" else (235, 235, 240)
        c.line([(inner, by + tl), (outer, by - tl * .5)], bc, bw)
        if a["glasses"]:
            c.ell(ex_, ey, er * 2.0, er * 2.0, None, outline=(40, 40, 45), width=3) if False else c.d.ellipse([*c.cam.p(ex_ - er * 1.6, ey - er * 1.6), *c.cam.p(ex_ + er * 2, ey + er * 2)], outline=(40, 40, 45), width=max(2, int(c.cam.w(3))))
        if ex.get("tears"):
            for k in range(2):
                ty = ey + er * 1.4 + ((t * 80 + k * 30) % 70)
                c.ell(ex_ + f * 3, ty, er * .3, er * .5, (120, 190, 255))
    # nose + mouth
    c.ell(hxc + f * rx * .18, hyc + ry * .22, rx * .07, ry * .06, shade(skin, .82))
    my = hyc + ry * 0.52
    op = max(ex["mouth_open"], mouth if mouth is not None else 0)
    if speaking and mouth is None: op = max(op, abs(math.sin(t * 11)) * .8)
    mw = rx * (0.28 + 0.08 * ex["mouth_curve"] + .1 * op)
    if op > .1:
        c.ell(hxc + f * rx * .1, my, mw, ry * (.05 + .17 * op), (90, 30, 40))
        c.ell(hxc + f * rx * .1, my + ry * .07 * op, mw * .6, ry * .05 * op, (210, 100, 110))
    else:
        cv = ex["mouth_curve"] * ry * .12
        pts = [(hxc + f * rx * .1 + u * mw, my + (1 - u * u) * cv * (1) - cv * .5) for u in (-1, -.5, 0, .5, 1)]
        c.line(pts, (110, 40, 45) if hs != "gray_side" else (235, 235, 240), max(3, head_d * .022))
    if ex_name_blush(expr_name):
        for sx in (-1, 1): c.ell(hxc + sx * rx * .6, hyc + ry * .35, rx * .15, ry * .1, (240, 140, 130))
    return (hxc, hyc)

def ex_name_blush(n): return n in ("happy", "excited", "laughing")

# ---------------------------------------------------------------- camera
def camera_for(shot, t, u, positions, W, H):
    """Return Cam for shot type at time t (progress u). positions = {id: (x, head_y)}."""
    typ = shot["shot_type"]; xs = [p[0] for p in positions.values()] or [800]
    tgt = shot.get("focus") or (list(positions)[0] if positions else None)
    fx = positions[tgt][0] if tgt in positions else sum(xs) / len(xs)
    gx = sum(xs) / len(xs)
    hy = (positions[tgt][1] if tgt in positions else GY - 250)
    shake = (0, 0)
    if typ == "wide": z, cx, cy = 1.0, 800, 450
    elif typ == "medium": z, cx, cy = 1.9, gx, GY - 170
    elif typ == "closeup": z, cx, cy = 3.4, fx, hy + 10
    elif typ == "extreme_closeup": z, cx, cy = 7.0, fx, hy
    elif typ == "tracking": z, cx, cy = 1.7, fx, GY - 160
    elif typ == "orbit": z, cx, cy = 2.1, fx + math.sin(u * math.pi * 2) * 140, GY - 190 - math.cos(u * math.pi * 2) * 20
    elif typ == "crane": e = ease(u); z, cx, cy = lerp(1.7, 1.0, e), lerp(gx, 800, e), lerp(GY + 80, 450, e)
    elif typ == "dolly_in": e = ease(u); z, cx, cy = lerp(1.0, 2.2, e), lerp(800, gx, e), lerp(450, GY - 190, e)
    elif typ == "dolly_out": e = ease(u); z, cx, cy = lerp(2.4, 1.0, e), lerp(gx, 800, e), lerp(GY - 200, 450, e)
    elif typ == "pov":
        z, cx, cy = 1.5, fx, GY - 220; shake = (math.sin(t * 13) * 4, math.cos(t * 11) * 4)
    elif typ == "over_shoulder": z, cx, cy = 2.3, fx - (80 if shot["chars"][0]["facing"] > 0 else -80), hy + 70
    else: z, cx, cy = 1.0, 800, 450
    return Cam(W, H, z, cx, cy, shake)

def apply_transition(img, prev, kind, p):
    """p: 0..1 progress into the new shot."""
    if kind in (None, "cut", "match_cut", "cinematic_cut") or p >= 1: return img
    q = 1 - ease(p)
    if kind == "fade": return Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), q)
    if kind == "flash": return Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), q ** 1.5)
    if kind == "morph": return Image.blend(img, prev, q) if prev else img
    if kind == "zoom":
        W, H = img.size; s = 1 + q * 0.6
        cw, ch = int(W / s), int(H / s)
        return Image.blend(img.crop(((W - cw) // 2, (H - ch) // 2, (W + cw) // 2, (H + ch) // 2)).resize((W, H)), img, 0.0 + p * .5)
    if kind == "whip":
        W = img.size[0]; sh = int(q * W * 0.35)
        im = img
        for k in (1, 2, 3):
            im = Image.blend(im, ImageChops.offset(img, int(sh * k / 3), 0), 0.5)
        return im.filter(ImageFilter.GaussianBlur(q * 6))
    if kind in ("motion_blur", "speed_ramp"):
        return Image.blend(img, prev, q * .6) if prev else img
    return img

# ---------------------------------------------------------------- frame
class Renderer:
    def __init__(s):
        cfg = settings(); s.fps, s.W, s.H, s.ss = cfg["fps"], cfg["width"], cfg["height"], cfg["supersample"]
        s.chars, s.world = bible.characters(), bible.world(); s.prev = None

    def frame(s, scene, shot, t_global, t, u, speech_env=None):
        W, H = s.W * s.ss, s.H * s.ss
        light = s.world["lighting"][scene["time"]]
        loc = s.world["locations"][scene["location"]]
        img = sky(W, H, light)
        # compute char positions
        cs, pos = [], {}
        for ch in shot["chars"]:
            x = lerp(ch["x0"], ch["x1"], ease(u)); head_y = GY - s.chars[ch["id"]]["appearance"]["height_cm"] * 1.9 * 0.93
            pos[ch["id"]] = (x, head_y); cs.append((ch, x))
        cam = camera_for(shot, t, u, pos, W, H)
        c = Ctx(img, cam, t_global)
        draw_environment(c, scene["location"], loc, light, t_global)
        for ch, x in sorted(cs, key=lambda a: -a[1] if False else a[0].get("z", 0)):
            sp = shot.get("dialogue") and shot["dialogue"]["char"] == ch["id"]
            m = None
            if sp and speech_env is not None: m = speech_env
            p = ch["pose"] if not sp or ch["pose"] not in ("idle", "stand", "listen") else "talk"
            draw_character(c, s.chars[ch["id"]], x, GY + 60 + ch.get("z", 0) * 0, ch["facing"], p, ch["expr"], t, mouth=m, speaking=bool(sp))
        foreground(c, scene["location"], loc, t_global)
        img = lighting_pass(c.img, light)
        img = img.resize((s.W, s.H), Image.LANCZOS)
        img = apply_transition(img, s.prev, shot.get("transition_in"), min(1, t / 0.6))
        return img
