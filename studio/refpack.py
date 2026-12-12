"""Reference-style pack compiler: style bible + shot list -> image prompts, motion prompts, narration, subtitles (reference look), grade script."""
import json, subprocess
from . import ROOT, EPISODES
from .util import jload

REF = ROOT / "reference"
POS = ("cinematic hand-painted 2D animation still, Ghibli-meets-Arcane painterly look, angular flat brush facets of light on faces, "
       "ochre dirt streaks, large glossy amber-brown eyes with strong catchlight, loose wind-blown hair strands, thick sculpted matte fabric folds, "
       "no heavy black outlines, extreme low-key lighting, teal-black shadows, warm sepia highlights, amber rim light, volumetric dust and haze, "
       "dark out-of-focus foreground silhouettes, shallow depth of field, 16:9, anamorphic cinematic framing")
NEG = ("bright cheerful colors, high-key lighting, flat cel shading, thick black outlines, chibi, cartoon-network style, photorealistic skin pores, "
       "3D plastic render, oversaturated, watermark, logo, text, subtitles, extra fingers, deformed hands, gore, blood")
LENS = {"wide": "24mm wide lens", "medium": "50mm lens", "closeup": "85mm lens, shallow depth", "extreme_closeup": "100mm macro-portrait lens, razor-thin focus on the eyes",
        "insert": "macro insert, 100mm", "over_shoulder": "50mm over-the-shoulder, foreground shoulder blurred", "pov": "35mm POV"}

def build(name="ref001"):
    d = jload(REF / "shots.json"); sb = jload(REF / "style_bible.json"); out = EPISODES / name; out.mkdir(parents=True, exist_ok=True)
    df = d["defaults"]; fmt = lambda s, en=False: s.format(hero=df["hero_en" if en else "hero"], captor=df["captor_en" if en else "captor"], boy=df["boy_en" if en else "boy"], place=df["place_en" if en else "place"])
    pack = []
    for s in d["shots"]:
        img = f"{s['subject']}. Setting: {s['setting']}. Lighting: {s['light']}. {LENS[s['type']]}. {POS}"
        mot = (f"{s['camera']}. Subtle life: breathing, blinking, hair and cloth stirring in wind, drifting dust in the light, no morphing, face and costume identical to the first frame, "
               f"no cuts, {s['dur']:.1f} s, 24 fps, cinematic motion blur, keep the painterly texture")
        pack.append({"shot": s["id"], "start": s["t0"], "duration": s["dur"], "type": s["type"], "image_prompt": img, "negative_prompt": NEG, "motion_prompt": mot, "seed_note": "reuse the hero/captor/boy seed + character LoRA/IP-Adapter reference sheet for every shot"})
    (out / "prompts.json").write_text(json.dumps(pack, indent=1, ensure_ascii=False), encoding="utf-8")
    md = ["# Image + motion prompts (reference style)\n", f"**Global style prefix:** {POS}\n\n**Global negative:** {NEG}\n"]
    for p in pack: md.append(f"\n## Shot {p['shot']} - {p['type']} - t={p['start']:.1f}s ({p['duration']:.1f}s)\n**IMAGE:** {p['image_prompt']}\n\n**MOTION:** {p['motion_prompt']}\n")
    (out / "prompts.md").write_text("".join(md), encoding="utf-8")
    ar = [fmt(n["ar"]) for n in d["narration"]]; en = [fmt(n["en"], True) for n in d["narration"]]
    (out / "narration_ar.txt").write_text("\n".join(ar), encoding="utf-8"); (out / "narration_en.txt").write_text("\n".join(en), encoding="utf-8")
    # subtitles: Arabic top line + English second line, rounded translucent black box, as in the reference
    t = lambda x: f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
    head = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1024", "PlayResY: 576", "WrapStyle: 2", "", "[V4+ Styles]",
            "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
            "Style: AR,Noto Naskh Arabic,30,&H00FFFFFF,&H000000FF,&H99000000,&H99000000,1,0,0,0,100,100,0,0,3,7,0,5,20,20,0,1",
            "Style: EN,DejaVu Sans,19,&H00DDDDDD,&H000000FF,&H99000000,&H99000000,0,0,0,0,100,100,0,0,3,6,0,5,20,20,0,1", "", "[Events]",
            "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    ev = []
    for n, a, e in zip(d["narration"], ar, en):
        ev += [f"Dialogue: 0,{t(n['t0'])},{t(n['t1'])},AR,,0,0,0,,{{\\pos(512,497)}}{a}", f"Dialogue: 1,{t(n['t0'])},{t(n['t1'])},EN,,0,0,0,,{{\\pos(512,540)}}{e}"]
    (out / "subtitles_reference_style.ass").write_text("\n".join(head + ev) + "\n", encoding="utf-8")
    g = sb["ffmpeg_grade"]
    (out / "grade.sh").write_text(f"#!/usr/bin/env bash\n# Apply the reference colour grade + subtitles to a generated clip: grade.sh in.mp4 out.mp4\nffmpeg -y -i \"$1\" -vf \"{g},ass=$(dirname \"$0\")/subtitles_reference_style.ass\" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy \"$2\"\n", encoding="utf-8")
    return out, len(pack)
