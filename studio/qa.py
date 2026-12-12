"""Identity Lock: render every character in every expression on a flat background and compare to the Character Bible."""
from PIL import Image
from .render import Cam, Ctx, draw_character, GY
from .util import hexrgb, settings
from . import bible

BG = (200, 230, 255)

def check_character(cid, ch, exprs):
    a, o = ch["appearance"], ch["outfit"]
    locked = {"skin": a["skin_hex"], "hair": a["hair_hex"], "eye": a["eye_hex"], "top": o["top_hex"], "pants": o["pants_hex"]}
    results, bad = 0, []
    total = 0
    for en, ex in exprs.items():
        img = Image.new("RGB", (800, 900), BG)
        cam = Cam(800, 900, 3, 800, GY - 80); c = Ctx(img, cam, 1.0)
        draw_character(c, ch, 800, GY + 60, 1, "idle", en, 1.0)
        px = img.getdata(); counts = {}
        for p in px: counts[p] = counts.get(p, 0) + 1
        for k, hx in locked.items():
            if k == "eye" and ex["eye_open"] < 0.15: continue
            total += 1
            if counts.get(hexrgb(hx), 0) >= 15: results += 1
            else: bad.append(f"{en}:{k}")
        bb = Image.eval(img, lambda v: v).convert("L")
        ys = [i // 800 for i, p in enumerate(px) if p != BG]
        total += 1
        h_px = (max(ys) - min(ys)) / cam.z if ys else 0
        exp = a["height_cm"] * 1.9
        if 0.9 * exp <= h_px <= 1.18 * exp: results += 1
        else: bad.append(f"{en}:proportions({h_px:.0f}vs{exp:.0f})")
    return results / total, bad

def identity_report():
    chars, exprs = bible.characters(), bible.expressions()
    thr = settings()["identity_threshold"]; rep = {}
    for cid, ch in chars.items():
        s, bad = check_character(cid, ch, exprs); rep[cid] = {"score": round(s, 4), "failures": bad, "pass": s >= thr}
    return rep

def validate_script(script):
    chars, exprs = bible.characters(), bible.expressions()
    from .seed import POSES
    errs = []
    for sc in script["scenes"]:
        for sh in sc["shots"]:
            for ch in sh["chars"]:
                if ch["id"] not in chars: errs.append(f"unknown character {ch['id']}")
                if ch["expr"] not in exprs: errs.append(f"unknown expression {ch['expr']}")
                if ch["pose"] not in POSES: errs.append(f"unknown pose {ch['pose']}")
                if set(ch) & {"outfit", "hair", "eye_color", "skin"}: errs.append(f"{ch['id']}: attempted redesign in shot {sh['id']}")
    return errs
