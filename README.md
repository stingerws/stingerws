# Stinger Studio

A local, zero-cost, automated 2D animation studio. Give it an idea; it writes the episode package, checks character identity, renders video with lip-synced mouths, mixes audio, and produces subtitles.

```
pip install -r requirements.txt     # or ./install.sh / install.bat
python run.py make "build a kite that can fly in the rain"
```
Outputs: `episodes/epNNN/` (synopsis, structure, beats, script, storyboard, shot list, sound/music/subtitle/production plans) and `output/epNNN/episode_NNN.mp4` + `.srt` + `.ass`.

| Command | Does |
|---|---|
| `python run.py` | doctor + demo episode |
| `python run.py make "idea"` | write + render |
| `python run.py episode "idea"` | write only (updates memory) |
| `python run.py render N [--preview]` | render episode N |
| `python run.py sheet` | expression + pose sheets in `assets/sheets/` |
| `python run.py doctor` | detect backends, run identity lock |

## Architecture
`bible/` Character + World Bible (JSON, permanent) · `memory/` story memory (episode history, events, relationships) · `studio/story.py` episode engine · `studio/qa.py` identity lock · `studio/render.py` layered animated environments, poses, expressions, camera, transitions · `studio/audio.py` voices/ambience/music/SFX · `studio/pipeline.py` orchestration.

## Honest status (v0.1)
- Working: full pipeline end-to-end, ~90 s episode renders in ~35 s on 4 cores; 3 characters, 5 locations, 12 expressions, 12 poses, 11 shot types, 6 transitions, audio-driven lip sync, SRT/ASS.
- Voices are a placeholder formant synth until Piper/espeak-ng is installed (auto-detected). Dialogue language is English templates.
- Story generation is template-based (5-beat) with continuity callbacks; an LLM backend (e.g. Ollama) is the next upgrade.
- Characters are flat vector style; turnaround views are text descriptions (front view rendered). Blender/OpenToonz hooks are detected by `doctor` but not yet used for rendering.
- Scale to 100+ episodes: needs more idea variety (more beat templates/locations) — memory and numbering already support it.
