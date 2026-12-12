# Stinger Studio - operating rules
You own this animation studio. Build, run, improve; never hand work back to the user. The user only supplies story/episode/series/character ideas.

- Entry point: `python run.py make "<idea>"` (episode package + render). Also `episode`, `render N [--preview]`, `sheet`, `doctor`.
- Source of truth: `bible/` (characters, world), `memory/` (story memory). Episode generation MUST read memory first; `story.commit_memory` writes after.
- Identity lock (`studio/qa.py`) runs before every render; never redesign a character unless asked (edit `bible/characters/*.json` deliberately, then re-run `sheet`).
- Renderer: `studio/render.py` (Pillow). Audio: `studio/audio.py`. Optional upgrades: Piper (set `voice.piper_model` + put models in `assets/voices`), espeak-ng, Blender, OpenToonz.
- Budget: zero recurring cost, open source only. Output goes to `output/` (git-ignored).
