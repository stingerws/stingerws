import json, shutil
from . import ROOT, CONFIG

def jload(p, default=None):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default

def jsave(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")

def settings():
    return jload(CONFIG, {})

def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def have(tool):
    return shutil.which(tool) is not None

def backends():
    """Detect optional open-source backends so the pipeline upgrades itself when they exist."""
    return {t: have(t) for t in ("ffmpeg", "blender", "opentoonz", "piper", "ollama", "espeak-ng")}
