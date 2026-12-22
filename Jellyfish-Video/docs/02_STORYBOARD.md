# 02 — Storyboard (66 s · 30 fps · 1920×1080, 4K = scale 2)

Visual language: near-black navy `#05070d`, warm light `#ffc476`/`#ff9d3c`, glass cards, thin gold hairlines,
Cairo (Arabic) + Inter-like Latin. Motion: long eases, no bounce, 10–20 f cross-dissolves, subtle camera drift.

| # | Time | Frames | Scene | Visual (source) | On-screen Arabic | VO line ids |
|---|---|---|---|---|---|---|
| 1 | 0–5 s | 0–150 | **Darkness → Spark** | Blender S01: bioluminescent jellyfish of light blooms in a black studio; slow dolly-in | "الضوء يصنع الهوية" | 1 |
| 2 | 5–14 s | 150–420 | **The problem** | Blender S02: flat wall lit by harsh floodlights (glare cones, flat); Remotion kinetic cards: *كشّافات متفرّقة · تفاصيل مسطّحة · هوية ضائعة* | "إضاءة بلا فكرة" | 2–3 |
| 3 | 14–24 s | 420–720 | **Jellyfish arrives** | Logo animation; real photo (facade) lights on bottom→top; Blender S03 particles of light converge into the logo | "نصمّم الضوء كما يُصمَّم المعمار" | 4–5 |
| 4 | 24–36 s | 720–1080 | **Layers of light** | Blender S04: five floating glass layers (uplight, wash, linear, jali, entrance) rise in order, camera orbit; Remotion labels + real photo insets | "طبقةٌ فوق طبقة" | 6–7 |
| 5 | 36–47 s | 1080–1410 | **Lighting dashboard** | Blender S05: lux-level 3D bar field; Remotion dashboard: zone cards (12–27 / 55–80 / 200 lx), cue timeline, deck heat-map | "ندرس كل لوكس" | 8–9 |
| 6 | 47–56 s | 1410–1680 | **The built result** | Real project photos only: jali, entrance, corner, east — light-on reveals, slow push-ins | "مشروعٌ حقيقي يضيء بهويّته" | 10 |
| 7 | 56–66 s | 1680–1980 | **Logo & CTA** | Blender S07: jellyfish of light drifts up, settles into logo; contact lines | "جيلي فيش لإضاءة العمارة" + phone + site | 11 |

Transitions: 1→2 light-flash wipe; 2→3 warm dissolve; 3→4 luminous slide; 4→5 glass-card push; 5→6 fade through black; 6→7 light sweep.
Audio: generated ambient pad + chimes keyed to each light-on moment (`audio/make_music.py`), VO ducked music −12 dB.

## Blender scene specs
| Scene | File | Length | Camera | Lighting | Notes |
|---|---|---|---|---|---|
| S01 | `blender/scenes/s01_spark.py` | 6 s | slow dolly-in + 8° orbit | emissive jelly + volume scatter | tentacles = bevelled curves with noise motion |
| S02 | `s02_problem.py` | 9 s | lateral slide | 3 harsh cool spots | deliberately flat/glary |
| S03 | `s03_converge.py` | 6 s | push-in | particle emitters → logo ring | 600 emissive spheres, ease-in-out |
| S04 | `s04_layers.py` | 12 s | 180° orbit | per-layer emissive, rim lights | glass cards w/ transmission |
| S05 | `s05_lux.py` | 11 s | high crane-down | bar emission by lux value | values from deck |
| S07 | `s07_logo.py` | 10 s | pull-back | halo + volumetric | ends on empty center for the logo overlay |
(Scenes 3 and 6 mainly use deck photos in Remotion; S03 is the particle convergence only.)
