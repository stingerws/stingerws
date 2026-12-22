# Jellyfish launch film — Blender × Remotion

66-second, 30 fps, 16:9 (4K = 2× scale) brand launch film for **Jellyfish Architectural Lighting**, with Arabic voice-over,
Arabic kinetic typography, subtitles, a lighting-design dashboard sequence and logo animation.

> **Important scope note.** The material supplied in this project describes Jellyfish as a *facade-lighting design studio*,
> not a SaaS product. The film uses the SaaS-launch grammar (Apple / Stripe / Linear pacing, glass UI, dashboards) but every
> claim and number comes from the deck (see `docs/01_STRATEGY.md`). Real villa imagery is **only** the supplied photos.

```
Jellyfish-Video/
  blender/      common.py + scenes/s01…s07 (bpy), render_stills.sh, render_all.sh
  remotion/     React/TypeScript project (7 scenes, dashboard, subtitles, logo, transitions, audio ducking)
  assets/       deck photos, studies, logo (inputs)
  audio/        make_music.py → music.mp3  ·  drop voiceover.mp3 here
  subtitles/    voiceover.json (single source) → jellyfish_ar.srt / jellyfish_en.srt
  renders/      Blender outputs (sNN.mp4, stills/) and final films
  docs/         strategy, storyboard, Arabic voice-over, workflow
```

## 1. Install
| Tool | Version | Notes |
|---|---|---|
| Blender | 4.2 LTS or newer (tested with 5.3 via `pip install bpy`) | GPU (OptiX/CUDA/Metal) strongly recommended |
| Node.js | 20+ | `cd remotion && npm install` |
| ffmpeg | 5+ | encoding image sequences |
| Python | 3.11+ | only for `audio/make_music.py` (numpy) |

```bash
cd Jellyfish-Video/remotion && npm install
pip install numpy                      # for the music generator
```

## 2. Production workflow
1. **Script & timing** — `subtitles/voiceover.json` (edit text/timings here only). Regenerate SRTs: see `docs/04_WORKFLOW.md`.
2. **Voice-over** — record or generate the Arabic VO from `docs/03_VOICEOVER_AR.md`, export `audio/voiceover.mp3`.
3. **Music** — `python audio/make_music.py` (or drop your own `audio/music.mp3`).
4. **Blender** (heavy step, run on a GPU machine):
   ```bash
   blender/render_all.sh blender 1920 1080 128 GPU      # 1080p masters → renders/s01.mp4 … s07.mp4
   blender/render_all.sh blender 3840 2160 128 GPU      # 4K masters
   blender/render_stills.sh python 1280 720 48          # quick preview stills, CPU is fine
   ```
   A single scene: `blender -b -P blender/scenes/s04_layers.py -- --res 1920 1080 --samples 128 --device GPU --glow --out renders/s04/f_`
   Preview one frame: add `--still 280`. Flags are documented at the top of `blender/common.py`.
5. **Remotion**:
   ```bash
   cd remotion
   npm run sync            # copies assets/audio/renders/subtitles into public/ and writes the manifest
   npm run studio          # live preview
   npm run render:1080     # → renders/Jellyfish_Launch_1080p.mp4
   npm run render:4k       # → renders/Jellyfish_Launch_4K.mp4  (same comps at --scale=2)
   npm run render:vertical # → renders/Jellyfish_Launch_9x16.mp4
   ```
   Missing Blender clips never break the build: each scene falls back to its still frame, then to a gradient.
   In sandboxed machines without a downloadable Chrome: `REMOTION_BROWSER_EXECUTABLE=/path/to/chromium npm run render:1080`.
6. **QA checklist** — Arabic text reads right-to-left and is not clipped; subtitles match the VO; no scene shows a building that is not in the supplied photos; no flicker in Blender sequences (fix the seed, use denoising, ≥128 samples); audio peaks below −1 dBFS.

## 3. What each Blender scene is
| Scene | Script | Frames | Purpose |
|---|---|---|---|
| S01 | `s01_spark.py` | 180 | Jellyfish of light blooms in darkness |
| S02 | `s02_problem.py` | 270 | Flat, glary floodlit wall (the "before") |
| S03 | `s03_converge.py` | 180 | Motes of light converge into the jellyfish silhouette |
| S04 | `s04_layers.py` | 360 | Five glass layers of facade lighting, orbit camera |
| S05 | `s05_lux.py` | 330 | 3D lux bar field (design levels per zone) |
| S07 | `s07_logo.py` | 300 | Jellyfish rises, dust motes, space for the logo |
Scenes 3 (second half) and 6 are the real photos, handled in Remotion.

## 4. Render-time reality check
Tested here on a 4-core CPU (no GPU): ~30–60 s per 720p frame at 48 samples. 1,880 frames would take days on that machine; on a single modern
GPU (e.g. RTX 4090) expect seconds per 1080p frame, i.e. a few hours for the full set. The Remotion stage (React → video) is light.
Procedural motion (jellyfish sway, motes) is driven by a `frame_change_pre` handler, so scenes must be rendered by running the script, not by opening a saved `.blend`.
