"""Story engine: idea -> synopsis, structure, beats, script, storyboard, shot list, sound/music/subtitle/production plans.
Reads persistent memory first (continuity), writes memory after."""
import re, csv
from . import EPISODES, MEMORY
from .util import jload, jsave, settings
from . import bible, cinema

LESSONS = ["Every failure is a step toward the answer.", "Good plans make big ideas fly.",
           "Friends make hard things possible.", "Patience builds what hurry breaks.", "Listening is the first tool in every toolbox."]
VERBS = ("build", "make", "fix", "find", "catch", "win", "save", "create", "invent", "grow", "paint", "cook", "launch", "rescue", "bake", "plant", "design", "repair", "clean", "organize", "learn", "stop", "help")
LOCS_S3 = ["cafe", "school", "street"]
TIMES = ["morning", "noon", "noon", "sunset", "sunset"]
POS = {"rami": 560, "lina": 820, "hamza": 1090}
TRANS_POOL = ["fade", "whip", "zoom", "morph", "flash", "motion_blur"]

def next_episode_number(): return len(jload(MEMORY / "episode_history.json", [])) + 1

def verb_phrase(idea):
    i = idea.strip().rstrip(".!?")
    return i[0].lower() + i[1:] if i.split()[0].lower() in VERBS else f"turn \"{i}\" into a real adventure"

def title_of(idea):
    w = re.sub(r"[^\w\s']", "", idea).split()
    return " ".join(x.capitalize() for x in w[:6])

def scenes_blueprint(n, idea, hist):
    vp = verb_phrase(idea); cap = vp[0].upper() + vp[1:]
    lesson = LESSONS[(n - 1) % len(LESSONS)]
    used = [l for h in hist[-2:] for l in h.get("locations", [])]
    s3 = next((l for l in LOCS_S3 if l not in used[-2:]), LOCS_S3[n % 3])
    prev = hist[-1]["idea"] if hist else None
    S1 = [("rami", "Lina! Today we are going to " + vp + "!", "excited", "jump"),
          ("lina", cap + "? That sounds impossible, Rami.", "confused", "listen"),
          ("rami", "Impossible is just a word for not done yet!", "determined", "point"),
          ("lina", "Fine. But we do it my way. Step one, a plan.", "determined", "talk")]
    if prev:
        S1.insert(2, ("rami", f"Remember when we tried to {verb_phrase(prev)}? This is bigger!", "happy", "talk"))
        S1.insert(3, ("lina", "That one ended with soggy socks, Rami.", "laughing", "talk"))
    S2 = [("rami", "First we need parts. Everyone on the street has treasure!", "happy", "walk"),
          ("lina", "Treasure? You mean junk.", "confused", "walk"),
          ("rami", "Hurry, before the shops close!", "excited", "run"),
          ("lina", "Wait up! I have the list!", "angry", "run")]
    S3 = [("lina", "That is the third test. Is it working yet?", "neutral", "talk"),
          ("rami", "It is... almost working!", "happy", "talk"),
          ("lina", "Almost is not working.", "angry", "point"),
          ("rami", "Wait. Do you hear that strange noise?", "fearful", "listen"),
          ("lina", "Rami, duck!", "shocked", "jump"),
          ("rami", "It broke. Everything we built is broken.", "sad", "stand")]
    S4 = [("hamza", "Why the long faces, you two?", "neutral", "talk"),
          ("rami", "We tried to " + vp + ", and we failed.", "crying", "stand"),
          ("hamza", "Failing only means you found one way that does not work.", "happy", "talk"),
          ("hamza", "I will not fix it for you. But what did it teach you?", "thinking", "think"),
          ("lina", "We rushed. We never planned the test.", "thinking", "think"),
          ("rami", "Then tomorrow we start again. Properly.", "determined", "point")]
    S5 = [("rami", "It works! Lina, look at it go!", "excited", "celebrate"),
          ("lina", "We did it. Together.", "happy", "talk"),
          ("hamza", lesson, "laughing", "talk"),
          ("rami", "Next time, an even bigger idea!", "excited", "jump")]
    return [
     dict(loc="park", time=TIMES[0], who=["rami", "lina"], lines=S1, mood="warm", purpose="Introduce the goal and the friends' dynamic", emo="curiosity and playful doubt"),
     dict(loc="street", time=TIMES[1], who=["rami", "lina"], lines=S2, mood="warm", purpose="Gather resources; show the neighborhood and their energy", emo="excitement and momentum"),
     dict(loc=s3, time=TIMES[2], who=["rami", "lina"], lines=S3, mood="tense", purpose="Complication: the first attempt fails", emo="tension rising to disappointment"),
     dict(loc="home", time="evening", who=["rami", "lina", "hamza"], lines=S4, mood="sad", purpose="Low point and mentor guidance", emo="sadness turning into resolve"),
     dict(loc="park", time="sunset", who=["rami", "lina", "hamza"], lines=S5, mood="warm", purpose="Resolution and lesson", emo="joy and pride"),
    ], lesson, vp

ESTAB = ["crane", "tracking", "wide", "dolly_in", "crane"]
DIAL = ["medium", "over_shoulder", "closeup", "medium", "pov", "orbit", "dolly_in", "closeup", "tracking"]

def pick_shot(seq, i, expr, last, used, pose=None):
    """Emotion-led coverage: the beat's preferred camera first, then rotation so shot types never repeat back-to-back."""
    beat = cinema.beat_for(expr, pose)
    for c in cinema.CAMERA_EMOTION[beat][1]:
        if c != last and used[-3:].count(c) == 0: return c
    for k in range(len(DIAL)):
        c = DIAL[(i + k) % len(DIAL)]
        if c != last and used.count(c) <= min(used.count(x) for x in DIAL) + 1: return c
    return "medium"

def generate(idea, ep=None):
    hist = jload(MEMORY / "episode_history.json", [])
    ep = ep or (len(hist) + 1)
    bp, lesson, vp = scenes_blueprint(ep, idea, hist)
    title = title_of(idea)
    script = {"episode": ep, "title": title, "idea": idea, "lesson": lesson, "scenes": [], "continuity_reads": [h["ep"] for h in hist]}
    last, used, ltr = None, [], None
    ti = ep % len(TRANS_POOL)
    sid = 0
    for si, b in enumerate(bp):
        sc = {"id": si + 1, "location": b["loc"], "time": b["time"], "purpose": b["purpose"], "emotional_objective": b["emo"], "mood": b["mood"],
              "camera_plan": "Establish with " + ESTAB[si] + ", then rotate coverage (no shot type repeats back-to-back)",
              "lighting_plan": f"{b['time']} profile", "animation_plan": "Bible poses + per-character motion blueprint, mouth driven by audio envelope",
              "audio_plan": f"{b['mood']} music bed, {b['loc']} ambience, footsteps on movement, whoosh on transitions", "shots": []}
        # establishing shot
        sid += 1
        trans = "fade" if si == 0 else None
        if si:
            trans = TRANS_POOL[ti % len(TRANS_POOL)]
            if trans == ltr: ti += 1; trans = TRANS_POOL[ti % len(TRANS_POOL)]
            ti += 1; ltr = trans
        else: ltr = "fade"
        e = ESTAB[si]; walkdir = 1
        chars = [{"id": w, "pose": "walk", "expr": "happy", "x0": POS[w] - 700 - 90 * j, "x1": POS[w], "facing": walkdir} for j, w in enumerate(b["who"])]
        if si == 1: chars = [{"id": w, "pose": "walk", "expr": "excited", "x0": 150 + 90 * j, "x1": 750 + 150 * j, "facing": 1} for j, w in enumerate(b["who"])]
        if si == 3: chars = [{"id": w, "pose": "stand" if w != "hamza" else "sit", "expr": "sad" if w != "hamza" else "neutral", "x0": POS[w], "x1": POS[w], "facing": 1 if w != "hamza" else -1} for w in b["who"]]
        sc["shots"].append({"id": sid, "shot_type": e, "duration": 3.4, "chars": chars, "dialogue": None, "transition_in": trans, "focus": b["who"][0], "narrative": "establishing", "cam_emotion": "calm", "camera_motivation": cinema.CAMERA_EMOTION["calm"][2]})
        last = e; used.append(e)
        for li, (spk, text, expr, pz) in enumerate(b["lines"]):
            sid += 1
            st = pick_shot(DIAL, si + li, expr, last, used, pz); last = st; used.append(st)
            oth = [w for w in b["who"] if w != spk]
            chars = []
            for w in b["who"]:
                isp = w == spk
                face = 1 if POS[w] < POS[(oth[0] if isp else spk)] else -1
                if si == 3 and w == "hamza": face = -1
                p = pz if isp else ("sit" if (si == 3 and w == "hamza") else "listen")
                if pz in ("walk", "run"): p = pz; 
                ex = expr if isp else ("shocked" if expr == "shocked" else "neutral" if expr not in ("happy", "excited", "laughing") else "happy")
                if not isp and pz in ("walk", "run"): ex = "excited" if pz == "run" else "happy"
                x0 = x1 = POS[w]
                if pz in ("walk", "run"): x0, x1 = POS[w] - 200, POS[w] + 260
                chars.append({"id": w, "pose": p, "expr": ex, "x0": x0, "x1": x1, "facing": 1 if pz in ("walk", "run") else face})
            focus = spk if st != "pov" else (oth[0] if oth else spk)
            sc["shots"].append({"id": sid, "shot_type": st, "duration": 2.4, "chars": chars, "dialogue": {"char": spk, "text": text},
                                "transition_in": "motion_blur" if expr == "excited" and li % 2 == 0 and False else "cut" if li % 3 else "match_cut", "focus": focus, "narrative": "dialogue", "cam_emotion": cinema.beat_for(expr, pz), "camera_motivation": cinema.CAMERA_EMOTION[cinema.beat_for(expr, pz)][2]})
        script["scenes"].append(sc)
    return script

def write_episode(script):
    ep = script["episode"]; d = EPISODES / f"ep{ep:03d}"; d.mkdir(parents=True, exist_ok=True)
    jsave(d / "script.json", script)
    chars = bible.characters(); name = lambda c: chars[c]["identity"]["name"]
    syn = (f"# Episode {ep}: {script['title']}\n\n**Idea:** {script['idea']}\n\nRami and Lina set out to {verb_phrase(script['idea'])}. "
           f"Their rushed first attempt fails, Grandpa Hamza guides them to see why without solving it for them, and together they succeed.\n\n**Lesson:** {script['lesson']}\n")
    (d / "synopsis.md").write_text(syn, encoding="utf-8")
    beats = ["Setup", "Attempt", "Complication / failure", "Low point + mentor", "Resolution"]
    (d / "structure.md").write_text("# Structure (5-beat)\n\n" + "".join(f"{i+1}. **{beats[i]}** - {s['purpose']} ({s['location']}, {s['time']}; {s['emotional_objective']})\n" for i, s in enumerate(script["scenes"])), encoding="utf-8")
    (d / "beat_sheet.md").write_text("# Beat sheet\n\n" + "".join(f"## Scene {s['id']} - {s['location']}\n" + "".join(f"- Shot {h['id']} [{h['shot_type']}]: " + (f"{name(h['dialogue']['char'])} - \"{h['dialogue']['text']}\"" if h["dialogue"] else "establishing action") + "\n" for h in s["shots"]) for s in script["scenes"]), encoding="utf-8")
    (d / "script.md").write_text(f"# {script['title']}\n\n" + "".join(f"## SCENE {s['id']} - {s['location'].upper()} - {s['time'].upper()}\n_Purpose: {s['purpose']}. Emotion: {s['emotional_objective']}_\n\n" + "".join(f"**{name(h['dialogue']['char']).upper()}:** {h['dialogue']['text']}\n\n" for h in s["shots"] if h["dialogue"]) for s in script["scenes"]), encoding="utf-8")
    (d / "storyboard.md").write_text("# Storyboard\n\n" + "".join(f"### Shot {h['id']} (scene {s['id']}) - {h['shot_type']}, transition in: {h['transition_in']}\n"
        f"Characters: " + ", ".join(f"{name(c['id'])} ({c['pose']}/{c['expr']})" for c in h["chars"]) + f"\nLighting: {s['lighting_plan']} | Camera: {h['shot_type']} | Audio: {s['audio_plan']}\n\n" for s in script["scenes"] for h in s["shots"]), encoding="utf-8")
    with open(d / "shot_list.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["shot", "scene", "location", "type", "duration_s", "speaker", "transition_in", "text"])
        for s in script["scenes"]:
            for h in s["shots"]: w.writerow([h["id"], s["id"], s["location"], h["shot_type"], h["duration"], h["dialogue"]["char"] if h["dialogue"] else "", h["transition_in"], h["dialogue"]["text"] if h["dialogue"] else ""])
    (d / "sound_plan.md").write_text("# Sound plan\n\n" + "".join(f"- Scene {s['id']} ({s['location']}): {s['audio_plan']}\n" for s in script["scenes"]), encoding="utf-8")
    (d / "music_plan.md").write_text("# Music plan\n\n" + "".join(f"- Scene {s['id']}: {s['mood']} (procedural pentatonic bed, ducked under dialogue by mix level)\n" for s in script["scenes"]), encoding="utf-8")
    (d / "subtitle_plan.md").write_text("# Subtitle plan\n\nSRT + ASS generated from actual audio timings at render time into output/epNNN/. One cue per line of dialogue, speaker-colored in ASS.\n", encoding="utf-8")
    (d / "production_plan.md").write_text("# Production plan\n\n1. Identity-lock QA (all expressions) 2. Voice synthesis -> shot durations 3. Render frames (Pillow) -> FFmpeg pipe 4. Mix ambience+music+SFX+voices 5. Mux mp4 + subtitles\n\nCommand: `python run.py render %d`\n" % ep, encoding="utf-8")
    return d

def commit_memory(script):
    h = jload(MEMORY / "episode_history.json", [])
    known = any(x["ep"] == script["episode"] for x in h)
    h = [x for x in h if x["ep"] != script["episode"]]
    h.append({"ep": script["episode"], "title": script["title"], "idea": script["idea"], "lesson": script["lesson"], "locations": [s["location"] for s in script["scenes"]]})
    jsave(MEMORY / "episode_history.json", h)
    if known: return
    ev = jload(MEMORY / "events.json", [])
    ev.append({"ep": script["episode"], "event": f"Rami and Lina completed: {script['idea']}", "witnessed_by": ["hamza"]}); jsave(MEMORY / "events.json", ev)
    rel = jload(MEMORY / "relationships.json", {})
    for k in rel: rel[k] = min(100, rel[k] + 2)
    jsave(MEMORY / "relationships.json", rel)
