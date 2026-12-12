# Reference analysis (62.4 s, 1024x576, 29.97 fps)

Numbers below were measured from the file (frame sampling, scene detection, audio statistics); descriptions come from viewing 31 frames at 2 s spacing plus 4 full-size frames.

## 1. Drawing style
- **Hand-painted 2D with 3D-like depth** (Ghibli/Arcane-style painted stills with camera parallax), not cel-shaded and not photoreal.
- Faces: angular flat brush facets of light on cheeks/nose, ochre dirt streaks, almost no black outlines. Eyes are large, glossy, amber-brown with a strong catchlight. Loose wind-blown hair strands.
- Fabric: thick sculpted folds, matte, grimy. Metal: rust streaks in orange/ochre. Rock: layered ochre canyon, tall spires.
- Subtitles: bilingual. Arabic white bold on a rounded translucent-black box (line centre ~86% of frame height), English smaller light-grey below (~94%). A channel logo/TikTok watermark overlays the file: **not reproduced**.

## 2. Light, colour, shadow (measured)
| Measure | Value |
|---|---|
| Luma mean / median | 0.206 / 0.133 (very low-key) |
| Luma p5 / p95 | 0.035 / 0.662 |
| Mean saturation | 0.089 (desaturated) |
| Shadow colour | RGB 7,14,15 (teal-black) |
| Highlight colour | RGB 166,153,124 (warm sepia) |
| Dominant colours | #101810 (40%), #303030, #103030, #305050, rust #705030 |
- Sources: blown-out warm doorway/window backlight (silhouettes), amber rim light on faces, cyan moonlight at the gate, orange firelight in the cave. Light shafts through bars, drifting dust, haze. Black crush is deliberate.
- Grade: teal shadows / warm highlights, strong vignette (`ffmpeg_grade` in `style_bible.json`).

## 3. Characters, costume, environment, camera
- Hero: young girl, dark navy wrap over hair and lower face, amber-brown eyes, messy dark-brown strands, thin braid with a small pink bow.
- Captors: masked men in beige-olive field clothes and pale shawls. Cook/warden: older, grey beard, tan head-wrap, olive-khaki shirt with leather strap, weathered ruddy face. Boy: thin, curly hair, plaid wrap skirt, barefoot. Children: barefoot, ragged.
- Places: stone prison gate and tower houses with arched windows, rusty cream-grey prison truck, ochre canyon road, black cave with a sliver of light, huge pot over fire.
- Camera: floor-level wides, extreme close-ups on eyes (held ~4 s, eyes lower then lift), over-the-shoulder through bars, ground inserts (feet, hands, padlock), backlit silhouette wides from inside dark spaces, slow push-ins, lateral parallax drifts, handheld shake on panic, tiny subject in a vast landscape. Foreground is almost always a dark blurred silhouette.

## 4. Rhythm
- 25 detected cuts; **average shot ~2.2 s**, emotional holds ~4 s (shots 13 and 28 in `shots.json`).
- Arc: hook face -> threat -> transport -> ambush -> escape attempt -> captivity -> injustice beat.
- Narration: about one clause per 4 s, trailing ellipsis for suspense, over continuous low ambience (RMS 0.01-0.10, mean -25 dB, peak -6 dB, voice-forward mids: 32% energy at 0.5-2 kHz).

## What is copied and what is not
Copied: visual language, grade, camera grammar, shot rhythm, narrative structure. Not copied: channel logo/watermark, the original character names. Names in the pack are original placeholders (editable in `reference/shots.json`).
