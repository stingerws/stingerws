"""Production pipeline: QA -> voices -> render -> audio mix -> mux."""
import subprocess, time
import numpy as np
from . import EPISODES, OUTPUT
from .util import jload, settings, backends
from . import bible, audio, subs, qa, story
from .render import Renderer

def log(*a): print("[studio]", *a, flush=True)

def make_episode(idea, ep=None):
    bible.init_bible()
    rep = qa.identity_report()
    bad = {k: v for k, v in rep.items() if not v["pass"]}
    if bad: raise SystemExit(f"Identity lock FAILED: {bad}")
    script = story.generate(idea, ep)
    errs = qa.validate_script(script)
    if errs: raise SystemExit("Script rejected by identity lock: " + "; ".join(errs))
    d = story.write_episode(script); story.commit_memory(script)
    log(f"episode {script['episode']} written to {d}")
    return script["episode"]

def render_episode(ep, preview=False, keep_tmp=False):
    cfg = settings(); fps = cfg["fps"]
    d = EPISODES / f"ep{ep:03d}"; script = jload(d / "script.json")
    if not script: raise SystemExit(f"no script for episode {ep}; run: python run.py episode \"idea\"")
    chars = bible.characters()
    rep = qa.identity_report()
    log("identity lock:", {k: v["score"] for k, v in rep.items()})
    if not all(v["pass"] for v in rep.values()): raise SystemExit("identity lock failed; render aborted")
    errs = qa.validate_script(script)
    if errs: raise SystemExit(str(errs))
    out = OUTPUT / f"ep{ep:03d}"; out.mkdir(parents=True, exist_ok=True)
    # 1. voices -> durations
    engines = set(); lipsync = {}
    for sc in script["scenes"]:
        for sh in sc["shots"]:
            if sh["dialogue"]:
                a, eng = audio.synth_voice(sh["dialogue"]["text"], chars[sh["dialogue"]["char"]]); engines.add(eng)
                sh["_audio"] = a; sh["_dur"] = max(sh["duration"], len(a) / audio.SR + 0.6)
                sh["_env"] = audio.envelope(a, fps)
            else: sh["_dur"] = sh["duration"]
    log("voice engines:", engines)
    # 2. timeline
    t0, tl = 0.0, []
    for sc in script["scenes"]:
        s0 = t0
        for sh in sc["shots"]:
            tl.append((sc, sh, t0)); t0 += sh["_dur"]
        sc["_t0"], sc["_t1"] = s0, t0
    total = t0
    if preview: tl = tl[:6]; total = tl[-1][2] + tl[-1][1]["_dur"]
    # 3. audio
    n = int(total * audio.SR) + audio.SR; buf = np.zeros(n, np.float32); world = bible.world()
    cues = []
    for sc in script["scenes"]:
        if sc["_t0"] >= total: break
        dur = min(sc["_t1"], total) - sc["_t0"]
        kind = world["locations"][sc["location"]]["kind"]
        audio.mix_into(buf, audio.ambience(sc["location"], kind, dur, sc["id"]), sc["_t0"], 1.0)
        audio.mix_into(buf, audio.music(sc["mood"], dur, script["episode"] * 10 + sc["id"]), sc["_t0"], 1.0)
    fs = audio.footstep()
    for sc, sh, st in tl:
        if sh["dialogue"]:
            audio.mix_into(buf, sh["_audio"], st + 0.2, 1.0)
            cues.append((st + 0.2, st + 0.2 + len(sh["_audio"]) / audio.SR, chars[sh["dialogue"]["char"]]["identity"]["name"], sh["dialogue"]["text"], sh["dialogue"]["char"]))
        walk = [c for c in sh["chars"] if c["pose"] in ("walk", "run")]
        if walk:
            step = 0.45 if walk[0]["pose"] == "walk" else 0.27
            for k in range(int(sh["_dur"] / step)): audio.mix_into(buf, fs, st + k * step, 0.5)
        if sh.get("transition_in") not in (None, "cut", "match_cut", "cinematic_cut"): audio.mix_into(buf, audio.whoosh(), max(0, st - 0.1), 0.5)
    peak = np.abs(buf).max(); buf = buf / max(peak, 1e-6) * 0.9
    audio.wav_write(out / "mix.wav", buf[: int(total * audio.SR)])
    subs.write_srt(out / "subtitles.srt", cues); subs.write_ass(out / "subtitles.ass", cues, chars, cfg["width"], cfg["height"])
    # 4. frames -> ffmpeg
    r = Renderer(); tmp = out / "video_silent.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{r.W}x{r.H}", "-r", str(fps), "-i", "-",
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", str(tmp)], stdin=subprocess.PIPE)
    t_start = time.time(); nf = 0; r.prev = None
    for sc, sh, st in tl:
        frames = int(round(sh["_dur"] * fps))
        for i in range(frames):
            t = i / fps; u = i / max(1, frames - 1)
            env = None
            if sh.get("_env") is not None:
                k = int(max(0, t - 0.2) * fps); env = float(sh["_env"][k]) if 0.2 <= t and k < len(sh["_env"]) else 0.0
            img = r.frame(sc, sh, st + t, t, u, env)
            ff.stdin.write(img.tobytes()); nf += 1
            if i == frames - 1: r.prev = img
        log(f"shot {sh['id']:>2} {sh['shot_type']:<16} {nf} frames {time.time()-t_start:.0f}s")
    ff.stdin.close(); ff.wait()
    # 5. mux
    final = out / f"episode_{ep:03d}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-i", str(out / "mix.wav"), "-i", str(out / "subtitles.srt"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng", str(final)], check=True)
    if not keep_tmp: tmp.unlink(missing_ok=True)
    log(f"DONE {final} ({total:.1f}s, {nf} frames, {time.time()-t_start:.0f}s render)")
    return final

def doctor():
    b = backends(); print("Backends:", b)
    print("Core pipeline (Pillow + NumPy + FFmpeg):", "OK" if b["ffmpeg"] else "MISSING ffmpeg")
    print("Voice:", "piper" if b["piper"] else "espeak-ng" if b["espeak-ng"] else "built-in formant placeholder (install Piper for real voices)")
    print("Blender/OpenToonz: " + ("detected (3D/cel hooks available)" if b["blender"] or b["opentoonz"] else "not installed (optional)"))
    print("Identity lock:", {k: v["score"] for k, v in qa.identity_report().items()})
