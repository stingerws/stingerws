"""Cinema quality system: visual DNA, grading/light FX, frame scoring + auto re-tune, emotional camera, scene review."""
import math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from . import BIBLE
from .util import jload, jsave, hexrgb
from . import bible

TARGET = 9.0

# ------------------------------------------------------------------ emotional camera
CAMERA_EMOTION = {  # beat -> (cam_emotion, preferred shot types, why)
    "tension":    ("tension", ["dolly_in", "closeup"], "slow push in builds pressure"),
    "fear":       ("fear", ["extreme_closeup", "closeup"], "handheld instability = loss of control"),
    "revelation": ("revelation", ["dolly_in"], "controlled dolly in reveals the idea"),
    "action":     ("action", ["tracking", "medium"], "dynamic tracking follows movement"),
    "mystery":    ("mystery", ["orbit"], "slow orbit while characters think"),
    "sorrow":     ("sorrow", ["dolly_out", "medium"], "slow pull-out isolates the character"),
    "joy":        ("joy", ["medium", "crane"], "gentle rise lifts the mood"),
    "calm":       ("calm", ["medium", "over_shoulder"], "barely-there push keeps the frame alive"),
}
EXPR_BEAT = {"determined": "tension", "angry": "tension", "fearful": "fear", "shocked": "fear", "thinking": "mystery", "confused": "mystery",
             "excited": "action", "sad": "sorrow", "crying": "sorrow", "happy": "joy", "laughing": "joy", "neutral": "calm"}

def beat_for(expr, pose=None, narrative=None):
    if narrative == "establishing": return "calm"
    if pose in ("run", "celebrate", "jump"): return "action"
    return EXPR_BEAT.get(expr, "calm")

def motivate(script):
    """Fill missing camera motivation (auto-improvement for older scripts). Returns number of shots fixed."""
    n = 0
    for sc in script["scenes"]:
        for sh in sc["shots"]:
            if sh.get("cam_emotion"): continue
            sp = sh["dialogue"]["char"] if sh["dialogue"] else None
            ch = next((c for c in sh["chars"] if c["id"] == sp), sh["chars"][0])
            beat = beat_for(ch["expr"], ch["pose"], sh.get("narrative"))
            sh["cam_emotion"], _, sh["camera_motivation"] = CAMERA_EMOTION[beat][0], None, CAMERA_EMOTION[beat][2]; n += 1
    return n

# ------------------------------------------------------------------ grading + light FX
GRADES = {  # split-toning (shadow tint, highlight tint), saturation, contrast
    "warm":  dict(sh=(-0.025, 0.010, 0.050), hi=(0.050, 0.020, -0.040), sat=1.12, con=1.08),
    "tense": dict(sh=(-0.030, 0.000, 0.060), hi=(0.020, 0.010, -0.010), sat=0.95, con=1.18),
    "sad":   dict(sh=(-0.040, 0.000, 0.070), hi=(0.010, 0.010, 0.020), sat=0.88, con=1.10),
    "calm":  dict(sh=(-0.010, 0.010, 0.030), hi=(0.030, 0.020, -0.020), sat=1.05, con=1.05),
}

def _shafts(img, r, scene, cam, tune):
    W, H = img.size; ss = r.ss; loc = scene["location"]; k = tune["shafts"]
    if k <= 0: return img
    L = Image.new("L", (W * 2, H * 2), 0); d = ImageDraw.Draw(L); P = lambda x, y, par=1.0: tuple(v * 2 / ss for v in cam.p(x, y, par))
    if loc in ("home", "cafe"):
        wx = 1020 if loc == "home" else 1100
        for dx in (0, 165):
            d.polygon([P(wx + dx, 190), P(wx + dx + 150, 190), P(wx + dx - 500, 900), P(wx + dx - 760, 900)], fill=255)
        inten = 0.30
    else:
        sd = 1 if scene["time"] in ("morning", "noon") else -1; sx = -100 if sd > 0 else 1700
        for i in range(5):
            gx = sx + sd * (250 + i * 330)
            d.polygon([P(sx, -80, 0.3), P(sx + sd * 60, -60, 0.3), P(gx + sd * 160, 900), P(gx - sd * 40, 900)], fill=255)
        inten = 0.16
    L = L.filter(ImageFilter.GaussianBlur(26)).resize((W, H), Image.BILINEAR)
    # fade shafts with height so they read as light falling through haze
    g = np.linspace(1.0, 0.35, H, dtype=np.float32)[:, None]
    a = np.asarray(L, np.float32) / 255 * g * inten * k
    col = np.array([255, 236, 190], np.float32) / 255
    x = np.asarray(img, np.float32) / 255
    x = 1 - (1 - x) * (1 - a[..., None] * col)       # screen blend
    return Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8))

def post(img, r, scene, loc, light, cam, tune):
    """Volumetric light, bloom, colour grade, vignette. Runs on the final-resolution frame."""
    if light["alpha"] > 0 and light["alpha"] < 0.3:
        img = Image.blend(img, Image.new("RGB", img.size, tuple(light["tint"])), light["alpha"])
    img = _shafts(img, r, scene, cam, tune)
    x = np.asarray(img, np.float32) / 255
    if tune["bloom"] > 0:
        hl = np.clip((x - 0.78) / 0.22, 0, 1)
        b = np.asarray(Image.fromarray((hl * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)), np.float32) / 255
        x = 1 - (1 - x) * (1 - b * tune["bloom"] * 0.6)
    g = GRADES.get(scene.get("mood", "warm"), GRADES["warm"]); k = tune["grade"]
    x = x * tune["exposure"]
    Lm = (x * np.array([.299, .587, .114], np.float32)).sum(-1, keepdims=True)
    x = x + k * (((1 - Lm) ** 2) * np.array(g["sh"], np.float32) + (Lm ** 2) * np.array(g["hi"], np.float32))
    Lm = (x * np.array([.299, .587, .114], np.float32)).sum(-1, keepdims=True)
    x = Lm + (x - Lm) * (1 + (g["sat"] - 1) * k) * tune["saturation"]
    c = 1 + (g["con"] - 1) * k; x = (x - 0.5) * c * tune["contrast"] + 0.5
    x = x + 0.25 * k * (x * x * (3 - 2 * x) - x)           # filmic S-curve
    H, W = x.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = ((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 1.6
    x = x * (1 - tune["vignette"] * d[..., None])
    return Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8))

# ------------------------------------------------------------------ frame scoring
def _lap(a):
    return np.abs(4 * a[1:-1, 1:-1] - a[:-2, 1:-1] - a[2:, 1:-1] - a[1:-1, :-2] - a[1:-1, 2:])

def clamp10(v): return float(max(0.0, min(10.0, v)))

def frame_metrics(img, meta, shot):
    """Each metric 0-10. Measured on the real rendered frame, not assumed."""
    im = img.resize((480, 270), Image.BILINEAR); x = np.asarray(im, np.float32) / 255
    L = (x * np.array([.299, .587, .114], np.float32)).sum(-1)
    m = np.asarray(meta["mask"].resize((480, 270), Image.BILINEAR), np.float32) / 255 > 0.5
    H, W = L.shape; m_ok = m.sum() > 30
    res, info = {}, {}
    # --- lighting: exposure, dynamic range, clipping
    mean, p5, p95 = float(L.mean()), float(np.percentile(L, 5)), float(np.percentile(L, 95))
    clip = float(((L > 0.98).mean() + (L < 0.02).mean()))
    res["lighting"] = clamp10(10 - max(0, abs(mean - 0.52) - 0.08) * 20 - max(0, 0.38 - (p95 - p5)) * 14 - clip * 80)
    info["mean_L"] = mean
    if not m_ok:
        res.update(composition=6.0, readability=6.0, focus=6.0, separation=6.0)
    else:
        ys, xs = np.where(m); cx, cy = xs.mean() / W, ys.mean() / H
        bx0, bx1, by0, by1 = xs.min() / W, xs.max() / W, ys.min() / H, ys.max() / H
        area = m.mean(); ctype = shot["shot_type"]
        d = min(abs(cx - 1 / 3), abs(cx - 2 / 3), abs(cx - 0.5)); pen = max(0, d - 0.07) * 28
        close = ctype in ("closeup", "extreme_closeup")
        if by0 < 0.01 and not close: pen += 2.5
        if bx0 < 0.005 or bx1 > 0.995: pen += 1.5 if not close else 0.5
        lo = 0.006 if ctype in ("wide", "crane") else 0.03
        if area < lo: pen += (lo - area) / lo * 4
        if area > 0.75: pen += 2
        res["composition"] = clamp10(10 - pen); info.update(cx=cx, cy=cy, area=float(area), bbox=(bx0, by0, bx1, by1))
        ring = (np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)), np.float32) > 0) & ~m
        far = ~(np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(25)), np.float32) > 0)
        # separation: luminance + chroma difference across the silhouette
        inner = m & ~(np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(7)), np.float32) > 0)
        dl = abs(float(L[inner].mean() - L[ring].mean())) if inner.any() and ring.any() else 0
        dc = float(np.linalg.norm(x[inner].mean(0) - x[ring].mean(0))) if inner.any() and ring.any() else 0
        res["separation"] = clamp10(3.2 + (dl * 14 + dc * 9) * 0.55)
        # readability: detail contrast inside subject + subject/bg tonal separation
        sd = float(L[m].std()); res["readability"] = clamp10(3 + sd * 22 + dl * 8)
        # focus: subject sharper than background (relative to what the shot type allows)
        lp = _lap(L); mm = m[1:-1, 1:-1]; ff = far[1:-1, 1:-1]
        ss_ = float(lp[mm].mean()); bs = float(lp[ff].mean()) if ff.any() else ss_
        ratio = ss_ / max(bs, 1e-4); need = {"wide": 1.15, "crane": 1.3, "medium": 1.6, "tracking": 1.6}.get(ctype, 2.2)
        res["focus"] = clamp10(4 + 6 * min(1, (ratio - 1) / (need - 1)) if need > 1 else 10); info["sharp_ratio"] = ratio
    # --- cinematic impact: contrast, colour richness, vignette, light shafts/depth
    sat = float((x.max(-1) - x.min(-1)).mean()); con = float(L.std())
    cen = L[H // 4:3 * H // 4, W // 4:3 * W // 4].mean(); cor = np.mean([L[:H // 6, :W // 6].mean(), L[:H // 6, -W // 6:].mean(), L[-H // 6:, :W // 6].mean(), L[-H // 6:, -W // 6:].mean()])
    vig = float(cen / max(cor, 1e-3)); warm = float((x[..., 0] - x[..., 2])[L > np.percentile(L, 70)].mean() - (x[..., 0] - x[..., 2])[L < np.percentile(L, 30)].mean())
    res["impact"] = clamp10(2.5 + min(1, sat / 0.35) * 2 + min(1, con / 0.2) * 2 + min(1, (vig - 1) / 0.18) * 1.7 + min(1, max(0, warm) / 0.12) * 1.8)
    info.update(sat=sat, contrast=con, vignette=vig, warm_cool=warm)
    return res, info

W_METRIC = {"composition": 1, "readability": 1, "lighting": 1, "focus": 1, "separation": 1, "impact": 1}
def frame_score(res): return sum(res[k] for k in W_METRIC) / len(W_METRIC)

def remedy(res, info, tune, shot, wz=1600):
    """Regenerate the weakest aspect with a concrete parameter change."""
    k = min(W_METRIC, key=lambda q: res[q]); t = dict(tune)
    if k == "composition" and "cx" in info:
        d = [(abs(info["cx"] - i), i) for i in (1 / 3, 0.5, 2 / 3)]; ideal = min(d)[1]
        t["shift_x"] = t["shift_x"] + (info["cx"] - ideal) * 1600 / max(info["zoom"], 0.5) * 0.9
        bx0, by0, bx1, by1 = info["bbox"]
        if by0 < 0.02 and shot["shot_type"] not in ("closeup", "extreme_closeup"): t["shift_y"] -= 40 / max(info["zoom"], .5)
        if info["area"] < 0.01 and shot["shot_type"] not in ("wide", "crane"): t["zoom_bias"] *= 1.15
    elif k in ("separation", "readability"): t["rim"] = min(1.6, t["rim"] + .25); t["bg_dim"] = min(.45, t["bg_dim"] + .08); t["key"] = min(1.2, t["key"] + .05); t["contrast"] = min(1.25, t["contrast"] * 1.03)
    elif k == "lighting":
        t["exposure"] = max(.7, min(1.5, t["exposure"] * (0.52 / max(info["mean_L"], .05)) ** 0.8)); t["contrast"] = min(1.3, t["contrast"] * 1.06)
    elif k == "focus": t["dof"] = min(10, t["dof"] * 1.45 + .5); t["bg_dim"] = min(.35, t["bg_dim"] + .03)
    elif k == "impact": t["grade"] = min(1.7, t["grade"] + .25); t["vignette"] = min(.65, t["vignette"] + .08); t["shafts"] = min(1.6, t["shafts"] + .3); t["bloom"] = min(.8, t["bloom"] + .1); t["saturation"] = min(1.12, t["saturation"] * 1.03)
    return k, t

def tune_shot(r, scene, shot, max_iter=14, target=TARGET):
    """Render a representative frame, score it, and regenerate with adjusted parameters until it reaches the target.
    Greedy: try the fix for the weakest metric; keep it only if the frame really improved, else try the next weakest."""
    from .render import default_tune
    tune = shot.get("_tune") or default_tune(shot); u = 0.5; env = 0.7 if shot.get("dialogue") else None
    def evaluate(tn):
        img = r.frame(scene, shot, 3.0, shot["_dur"] * u, u, env, tn, transition=False)
        meta = dict(r.meta); res, info = frame_metrics(img, meta, shot); info["zoom"] = meta["zoom"]
        return frame_score(res), res, info
    sc, res, info = evaluate(tune); hist = [round(sc, 2)]; tries = 0
    while sc < target and tries < max_iter:
        improved = False
        for k in sorted(W_METRIC, key=lambda q: res[q]):
            if res[k] >= 9.5: break
            cand = remedy({q: (res[q] if q == k else 99) for q in res}, info, tune, shot); tries += 1
            nsc, nres, ninfo = evaluate(cand[1]); hist.append(round(nsc, 2))
            if nsc > sc + 0.01: tune, sc, res, info, improved = cand[1], nsc, nres, ninfo, True; break
            if tries >= max_iter: break
        if not improved: break
    shot["_tune"] = tune
    return {"score": round(sc, 2), "metrics": {k: round(v, 2) for k, v in res.items()}, "iterations": len(hist), "history": hist}

# ------------------------------------------------------------------ visual DNA / consistency
def analyze_dna(r, scenes):
    """Analyze the visual style, store it, and check for drift against the stored version."""
    ch, world = bible.characters(), bible.world()
    p = BIBLE / "visual_dna.json"; old = jload(p)
    dna = old or {"style": "stylised 2D vector, dark face outlines, soft DOF, teal/orange split-toned grade, volumetric light shafts",
                  "palette": {k: [v["appearance"]["skin_hex"], v["appearance"]["hair_hex"], v["appearance"]["eye_hex"], v["outfit"]["top_hex"], v["outfit"]["pants_hex"]] for k, v in ch.items()},
                  "locations": {k: {"palette": v["palette"], "color_profile": v["color_profile"], "camera_profile": v["camera_profile"]} for k, v in world["locations"].items()},
                  "grades": GRADES, "camera_language": {k: v[2] for k, v in CAMERA_EMOTION.items()}, "signatures": {}}
    drift, new = {}, 0
    for sc in scenes:
        key = f"{sc['location']}|{sc['time']}"
        sig = r.env_signature(sc["location"], sc["time"])
        if key not in dna["signatures"]: dna["signatures"][key] = sig; new += 1; drift[key] = 0.0
        else: drift[key] = float(np.abs(np.array(sig) - np.array(dna["signatures"][key])).mean())
    cur_pal = {k: [v["appearance"]["skin_hex"], v["appearance"]["hair_hex"], v["appearance"]["eye_hex"], v["outfit"]["top_hex"], v["outfit"]["pants_hex"]] for k, v in ch.items()}
    pal_ok = all(dna["palette"].get(k) == v for k, v in cur_pal.items())
    jsave(p, dna)
    return {"new_signatures": new, "drift": drift, "palette_locked": pal_ok}

# ------------------------------------------------------------------ scene review
def review_scene(scene, shot_reports, identity, dna_drift, dna_ok):
    """Scores 0-10 for each dimension, from measurable evidence."""
    sh = scene["shots"]; n = len(sh); notes = []
    # storytelling: purpose/emotion defined, dialogue progression, every camera move motivated, beat variety
    s = 10.0
    if not scene.get("purpose") or not scene.get("emotional_objective"): s -= 3; notes.append("missing purpose/emotion")
    dl = [h for h in sh if h["dialogue"]]
    if len(dl) < 3: s -= 2; notes.append("too little dialogue to carry the beat")
    unm = [h for h in sh if not h.get("cam_emotion")]
    if unm: s -= 2.5; notes.append(f"{len(unm)} shots without motivated camera")
    if len({h["cam_emotion"] for h in sh if h.get("cam_emotion")}) < 2: s -= 1; notes.append("no emotional variation in camera")
    # animation: performance layers on, pose variety, lip-sync coverage, expressive range
    a = 10.0
    poses = {c["pose"] for h in sh for c in h["chars"]}; exprs = {c["expr"] for h in sh for c in h["chars"]}
    if len(poses) < 3: a -= 1.5; notes.append("low pose variety")
    if len(exprs) < 3: a -= 1.5; notes.append("low expression variety")
    if any(h["dialogue"] and h.get("_env") is None for h in sh): a -= 3; notes.append("dialogue without lip-sync")
    # cinematography: shot variety, no repeats back to back, mean of measured frame composition/lighting/focus
    cinm = [rep["metrics"][k] for rep in shot_reports for k in ("composition", "lighting", "focus", "impact")]
    types = [h["shot_type"] for h in sh]; rep_ = sum(1 for i in range(1, n) if types[i] == types[i - 1])
    c = float(np.mean(cinm)) - 0.8 * rep_ - max(0, 3 - len(set(types))) * 1.0
    # consistency
    chs = 10.0 * min(identity.values()) if identity else 0
    env = 10.0 - min(10, dna_drift * 400) - (0 if dna_ok else 3)
    vis = float(np.mean([rep["score"] for rep in shot_reports]))
    out = {"storytelling": s, "animation": a, "cinematography": c, "character_consistency": chs, "environment_consistency": env, "visual_quality": vis}
    out = {k: round(max(0, min(10, v)), 2) for k, v in out.items()}
    return out, notes
