# 04 — Full production workflow & commands

## Pipeline
`voiceover.json` → (VO recording) → `audio/` ┐
`blender/scenes/*.py` → `renders/sNN.mp4` ───┼→ `remotion` (`npm run sync`) → `renders/Jellyfish_Launch_{1080p,4K,9x16}.mp4`
`assets/` (real photos, studies, logo) ───────┘

## Subtitles
Edit `subtitles/voiceover.json`, then regenerate SRTs:
```bash
python3 - <<'PY'
import json
d=json.load(open('subtitles/voiceover.json'))
ts=lambda s:f"{int(s//3600):02d}:{int(s%3600//60):02d}:{int(s%60):02d},{int(round((s%1)*1000)):03d}"
for lang in ('ar','en'):
    open(f'subtitles/jellyfish_{lang}.srt','w',encoding='utf-8').write("\n".join(f"{i}\n{ts(l['start'])} --> {ts(l['end'])}\n{l[lang]}\n" for i,l in enumerate(d['lines'],1)))
PY
```
Burned-in subtitles come from the same JSON inside Remotion (`subs` prop: `ar` | `en` | `both` | `none`).
Soft-sub export: `ffmpeg -i film.mp4 -i subtitles/jellyfish_ar.srt -c copy -c:s mov_text -metadata:s:s:0 language=ara out.mp4`.

## Render commands
```bash
# Blender (GPU box)
blender -b -P blender/scenes/s01_spark.py -- --res 3840 2160 --samples 128 --device GPU --glow --out renders/s01/f_
ffmpeg -framerate 30 -i renders/s01/f_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p renders/s01.mp4

# Remotion
cd remotion && npm run sync
npx remotion render src/index.ts JellyfishLaunch ../renders/film_1080.mp4 --scale=1
npx remotion render src/index.ts JellyfishLaunch ../renders/film_4k.mp4   --scale=2 --crf=17
npx remotion render src/index.ts JellyfishLaunchEN ../renders/film_en.mp4            # English subtitles
npx remotion still  src/index.ts JellyfishLaunch ../renders/poster.png --frame=1700   # poster frame
# Final loudness-normalised delivery (optional)
ffmpeg -i film_4k.mp4 -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:v copy -c:a aac -b:a 256k final.mp4
```

## Swapping content later
- Brand facts (name, phone, site, lux values, cue names): `remotion/src/data/brand.ts`.
- On-screen Arabic headlines: `remotion/src/scenes/Scenes.tsx`. VO lines/timings: `subtitles/voiceover.json`.
- Scene lengths: `remotion/src/timing.ts` (keep `TOTAL` equal to the last scene's end).
- If Jellyfish also has a software product: replace scenes 4–5 copy and the dashboard component with real UI recordings/screenshots (put them in `assets/`).
