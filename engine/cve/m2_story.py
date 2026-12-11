"""Module 2 - Story Intelligence Engine: loads story spec, enforces editorial + pacing rules (facts need sources, 3 words/sec, hook)."""
import json, pathlib, re
ROOT=pathlib.Path(__file__).resolve().parent.parent
def load(name): return json.loads((ROOT/"stories"/f"{name}.json").read_text())
def strip_tashkeel(s): return re.sub(r"[ً-ٰٟ]","",s)
def lint(story, durations=None):
    issues=[]
    for i,sh in enumerate(story["shots"]):
        if not sh.get("claim"): issues.append(f"shot {i}: no sourced claim")
        words=len(strip_tashkeel(sh["line"]).replace("…"," ").split())
        if durations and words/durations[i]>3.0: issues.append(f"shot {i}: {words/durations[i]:.1f} words/sec > 3")
    if story["shots"][0]["kind"] not in ("gold","hook"): issues.append("first shot is not a hook shot")
    if not story.get("sources"): issues.append("story has no sources")
    return issues
