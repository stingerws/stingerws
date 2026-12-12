"""Character Bible, Identity Lock, Expression/Pose libraries, World Bible."""
from . import BIBLE, ASSETS, MEMORY
from .util import jload, jsave, settings
from . import seed

VIEWS = {
 "front": "facing camera, symmetrical", "back": "back of head and torso, no face visible",
 "left": "pure left profile", "right": "pure right profile",
 "front_45": "three-quarter front view", "back_45": "three-quarter back view",
 "top": "top-down view of head and shoulders", "low": "low camera angle looking up, chin prominent"}

def master_prompt(cid, c):
    a, o = c["appearance"], c["outfit"]
    return (f"MASTER IDENTITY {c['identity']['name']} ({c['identity']['age']}y): {a['face_shape']} face, {a['skin_tone']} skin ({a['skin_hex']}), "
            f"{a['eye_shape']} {a['eye_color']} eyes ({a['eye_hex']}), {a['eyebrows']} eyebrows, {a['nose']} nose, {a['lips']} lips, "
            f"{a['hair_color']} ({a['hair_hex']}) {a['hair_length']} hair styled {a['hair_style']}, {a['height_cm']}cm {a['weight_kg']}kg, "
            f"{a['proportions']}. Distinctive: {a['distinctive']}. Outfit: {o['top']} {o['top_hex']}, pants {o['pants_hex']}, shoes {o['shoes_hex']}. "
            f"NEVER change face, eye color, hair, proportions or costume.")

def turnaround(c):
    a = c["appearance"]
    return {v: f"{c['identity']['name']}, {d}. {a['face_shape']} face, {a['hair_color']} {a['hair_style']} hair, {c['outfit']['top']} {c['outfit']['top_hex']}, {a['distinctive']}."
            for v, d in VIEWS.items()}

def init_bible(force=False):
    created = []
    for cid, c in seed.CHARACTERS.items():
        p = BIBLE / "characters" / f"{cid}.json"
        if p.exists() and not force: continue
        c = dict(c); c["id"] = cid
        c["master_prompt"] = master_prompt(cid, c)
        c["turnaround"] = turnaround(c)
        c["identity_lock"] = {k: c["appearance"][k] for k in ("skin_hex", "eye_hex", "hair_hex", "hair_style", "head_ratio", "height_cm")}
        c["identity_lock"].update({k: c["outfit"][k] for k in ("top_hex", "pants_hex")})
        jsave(p, c)
        (BIBLE / "characters" / f"{cid}.md").write_text(
            f"# {c['identity']['name']}\n\n{c['master_prompt']}\n\n## Turnaround\n" +
            "".join(f"- **{v}**: {t}\n" for v, t in c["turnaround"].items()), encoding="utf-8")
        created.append(cid)
    if force or not (BIBLE / "world.json").exists():
        jsave(BIBLE / "world.json", {"locations": seed.LOCATIONS, "lighting": seed.LIGHTING,
              "cities": ["Stinger Street neighborhood, a small coastal town"], "continuity": "Locations never change layout between episodes."})
    jsave(ASSETS / "expressions.json", seed.EXPRESSIONS)
    jsave(ASSETS / "poses.json", {"poses": seed.POSES})
    if not (MEMORY / "episode_history.json").exists():
        jsave(MEMORY / "episode_history.json", [])
        jsave(MEMORY / "relationships.json", {"rami-lina": 50, "rami-hamza": 70, "lina-hamza": 55})
        jsave(MEMORY / "events.json", [])
        jsave(MEMORY / "story_bible.json", {"series": settings().get("series"),
              "premise": "Two kids and a retired-mechanic grandpa solve neighborhood problems with homemade inventions.",
              "tone": "warm, funny, family-friendly", "rules": ["Every episode ends on a small lesson", "Hamza never solves it for them"]})
    return created

def characters():
    out = {}
    for p in sorted((BIBLE / "characters").glob("*.json")):
        c = jload(p); out[c["id"]] = c
    return out

def world(): return jload(BIBLE / "world.json")
def expressions(): return jload(ASSETS / "expressions.json")
