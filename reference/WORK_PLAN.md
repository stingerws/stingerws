# Work plan: producing this look

## Honest constraint
This look is image-model + image-to-video quality. The built-in Pillow renderer cannot reach it. It needs open-source generative models run locally on a GPU (about 12-24 GB VRAM) or on free GPU tiers. This container has no GPU, so **the prompts, grade, subtitles and timing are ready; the images/clips are not generated here.**

## Stages
1. **Lock the visual DNA** - `reference/style_bible.json` (done). 
2. **Reference sheets** - generate one sheet per recurring character/location (hero, boy, warden, captors, truck, canyon, cave) with the global style prefix in `episodes/ref001/prompts.md`; pick one seed per character and keep it.
3. **Consistency** - train/use a small character LoRA or IP-Adapter from the sheets (SDXL- or Flux-class model in ComfyUI). Reject any shot where face, wrap colour, bow or costume differ (same identity-lock rule as `studio/qa.py`).
4. **Stills** - 29 shots from `prompts.json` (image_prompt + negative_prompt), 1344x768, 3 candidates each, keep the best.
5. **Motion** - image-to-video (e.g. Wan 2.x, LTX-Video or similar open weights) using each `motion_prompt`; 2-4 s per clip, 24 fps.
6. **Assembly** - cut at `start`/`duration` from `prompts.json` (avg 2.2 s, 4 s holds), 29.97 fps, 16:9.
7. **Grade + subtitles** - `bash episodes/ref001/grade.sh in.mp4 out.mp4` (colour grade + bilingual subtitles in the reference box style; tested here). Check luma median ~0.13 and shadows ~RGB(7,14,15) against the measured values and adjust `ffmpeg_grade`.
8. **Audio** - Arabic narration from `narration_ar.txt` (Piper/other open TTS, slow measured delivery), one clause per ~4 s; low drone + wind/dust + metal creaks; fire crackle in cave; levels near mean -25 dB, peak -6 dB.
9. **QA** - frame-score each clip (`studio/cinema.py` metrics) and compare luma/palette to the reference stats.

## Deliverables already in the repo
`python run.py refpack` writes to `episodes/ref001/`: `prompts.md/json` (29 shots: image + motion + negative), `narration_ar.txt`, `narration_en.txt`, `subtitles_reference_style.ass`, `grade.sh`. Change names/place in `reference/shots.json` `defaults`, or replace the story and re-run.
