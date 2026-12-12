"""Builds notebooks/reference_style_colab.ipynb (self-contained: prompts, narration, subtitles, grade embedded)."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from studio import refpack
refpack.build("ref001")
E = ROOT / "episodes" / "ref001"
prompts = (E / "prompts.json").read_text(encoding="utf-8")
ass = (E / "subtitles_reference_style.ass").read_text(encoding="utf-8")
narr = json.loads((ROOT / "reference" / "shots.json").read_text(encoding="utf-8"))
df = narr["defaults"]
nl = [{"t0": n["t0"], "t1": n["t1"], "ar": n["ar"].format(hero=df["hero"], captor=df["captor"], boy=df["boy"], place=df["place"])} for n in narr["narration"]]
grade = json.loads((ROOT / "reference" / "style_bible.json").read_text(encoding="utf-8"))["ffmpeg_grade"]
for blob in (prompts, ass):
    assert "'''" not in blob

def md(s): return {"cell_type": "markdown", "metadata": {}, "source": s.strip("\n").splitlines(True)}
def code(s): return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s.strip("\n").splitlines(True)}

cells = [md("""
# Stinger Studio - reference-style episode (free Colab)
Generates the 29 stills + clips from the reference prompt pack, adds Arabic narration, the reference colour grade and bilingual subtitles.

**Before running:** Runtime > Change runtime type > **T4 GPU**. Then Runtime > Run all (or run cell by cell).
Everything is saved to Google Drive in `MyDrive/stinger_ref001/` and **every step resumes**: if Colab disconnects, reconnect and run again - finished files are skipped.

Models (all open weights, no recurring cost): SDXL base for stills, LTX-Video for image-to-video, Piper for Arabic voice.
Free T4 is slow: expect roughly 0.5-1 min per still and several minutes per clip, so the full set may take more than one session. Use `SHOTS` below to do a few at a time.
"""),
code("""
#@title 1. Setup (GPU check, Drive, installs)
import subprocess, torch
print(subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout or "NO GPU - set Runtime type to T4 GPU")
from google.colab import drive
drive.mount("/content/drive")
import os
OUT = "/content/drive/MyDrive/stinger_ref001"
for d in ("stills", "clips", "audio", "final"): os.makedirs(f"{OUT}/{d}", exist_ok=True)
!pip -q install -U diffusers transformers accelerate sentencepiece protobuf compel imageio imageio-ffmpeg piper-tts
!apt-get -qq install -y fonts-noto-core > /dev/null
"""),
code("PROMPTS = json.loads(r'''" .replace("PROMPTS = json.loads(r'''", "import json\nPROMPTS = json.loads(r'''") + prompts + """''')
NARRATION = json.loads(r'''""" + json.dumps(nl, ensure_ascii=False) + """''')
ASS = r'''""" + ass + """'''
GRADE = r'''""" + grade + """'''

#@markdown Which shots to process (1-29). Use a small range first to test, e.g. 1-3.
FIRST_SHOT = 1 #@param {type:"integer"}
LAST_SHOT = 29 #@param {type:"integer"}
SHOTS = [p for p in PROMPTS if FIRST_SHOT <= p["shot"] <= LAST_SHOT]
#@markdown Keep the hero's face consistent using IP-Adapter (uses shot 2 as the face reference).
USE_IP_ADAPTER = True #@param {type:"boolean"}
HERO_REF_SHOT = 2 #@param {type:"integer"}
SEED = 20250101 #@param {type:"integer"}
print(len(SHOTS), "shots selected")
"""),
code("""
#@title 2. Stills (SDXL) - resumable
import torch, gc
from diffusers import StableDiffusionXLPipeline
from PIL import Image
dt = torch.float16
pipe = StableDiffusionXLPipeline.from_pretrained("stabilityai/stable-diffusion-xl-base-1.0", torch_dtype=dt, variant="fp16", use_safetensors=True)
pipe.enable_model_cpu_offload(); pipe.vae.enable_tiling()
if USE_IP_ADAPTER:
    pipe.load_ip_adapter("h94/IP-Adapter", subfolder="sdxl_models", weight_name="ip-adapter_sdxl.bin")
try:
    from compel import Compel, ReturnedEmbeddingsType
    compel = Compel(tokenizer=[pipe.tokenizer, pipe.tokenizer_2], text_encoder=[pipe.text_encoder, pipe.text_encoder_2],
                    returned_embeddings_type=ReturnedEmbeddingsType.PENULTIMATE_HIDDEN_STATES_NON_NORMALIZED, requires_pooled=[False, True], truncate_long_prompts=False)
except Exception as e:
    compel = None; print("compel unavailable, prompts will be truncated to 77 tokens:", e)

def embeds(pos, neg):
    (pe, pp), (ne, npool) = compel(pos), compel(neg)
    pe, ne = compel.pad_conditioning_tensors_to_same_length([pe, ne])
    return dict(prompt_embeds=pe, pooled_prompt_embeds=pp, negative_prompt_embeds=ne, negative_pooled_prompt_embeds=npool)

W, H = 1216, 704
blank = Image.new("RGB", (224, 224), (0, 0, 0))
def is_hero(p): return "12-year-old girl" in p["image_prompt"]
def path(p): return f"{OUT}/stills/shot_{p['shot']:02d}.png"

order = sorted(SHOTS, key=lambda p: p["shot"] != HERO_REF_SHOT)   # hero reference first
hero_ref = None
for p in order:
    if os.path.exists(path(p)):
        if p["shot"] == HERO_REF_SHOT: hero_ref = Image.open(path(p)).convert("RGB")
        continue
    g = torch.Generator("cpu").manual_seed(SEED + p["shot"])
    kw = embeds(p["image_prompt"], p["negative_prompt"]) if compel else dict(prompt=p["image_prompt"], negative_prompt=p["negative_prompt"])
    if USE_IP_ADAPTER:
        use = hero_ref is not None and is_hero(p) and p["shot"] != HERO_REF_SHOT
        pipe.set_ip_adapter_scale(0.55 if use else 0.0)
        kw["ip_adapter_image"] = hero_ref if use else blank
    img = pipe(width=W, height=H, num_inference_steps=30, guidance_scale=6.5, generator=g, **kw).images[0]
    img.save(path(p)); print("saved", path(p))
    if p["shot"] == HERO_REF_SHOT: hero_ref = img
del pipe; gc.collect(); torch.cuda.empty_cache()
"""),
code("""
#@title 2b. Preview stills (look at them; delete any file in Drive/stills and re-run step 2 to regenerate a shot)
import glob
from IPython.display import display
fs = sorted(glob.glob(f"{OUT}/stills/shot_*.png"))
sheet = Image.new("RGB", (4 * 304, ((len(fs) + 3) // 4) * 176))
for i, f in enumerate(fs): sheet.paste(Image.open(f).resize((304, 176)), ((i % 4) * 304, (i // 4) * 176))
display(sheet)
"""),
code("""
#@title 3. Clips (LTX-Video image-to-video) - resumable, slow on T4
import torch, math, gc
from diffusers import LTXImageToVideoPipeline
from diffusers.utils import export_to_video
CW, CH = 704, 384
vdt = torch.bfloat16 if torch.cuda.is_available() and torch.cuda.get_device_capability()[0] >= 8 else torch.float16
vpipe = LTXImageToVideoPipeline.from_pretrained("Lightricks/LTX-Video", torch_dtype=vdt)
vpipe.enable_model_cpu_offload(); vpipe.vae.enable_tiling()
def cover(im, w, h):
    s = max(w / im.width, h / im.height); im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2; return im.crop((l, t, l + w, t + h))
for p in SHOTS:
    src, dst = f"{OUT}/stills/shot_{p['shot']:02d}.png", f"{OUT}/clips/shot_{p['shot']:02d}.mp4"
    if os.path.exists(dst) or not os.path.exists(src): continue
    n = 8 * math.ceil(p["duration"] * 24 / 8) + 1
    out = vpipe(image=cover(Image.open(src).convert("RGB"), CW, CH), prompt=p["motion_prompt"] + ", " + p["image_prompt"][:200],
                negative_prompt=p["negative_prompt"], width=CW, height=CH, num_frames=n, num_inference_steps=30,
                generator=torch.Generator("cpu").manual_seed(SEED + p["shot"])).frames[0]
    export_to_video(out, dst, fps=24); print("clip", dst, n, "frames"); gc.collect(); torch.cuda.empty_cache()
"""),
code("""
#@title 4. Arabic narration + ambience (Piper)
import subprocess, urllib.request, json as _j
base = "https://huggingface.co/rhasspy/piper-voices/resolve/main/ar/ar_JO/kareem/medium/ar_JO-kareem-medium"
for ext in (".onnx", ".onnx.json"):
    if not os.path.exists("/content/voice" + ext): urllib.request.urlretrieve(base + ext, "/content/voice" + ext)
for i, n in enumerate(NARRATION):
    wav = f"{OUT}/audio/line_{i:02d}.wav"
    if os.path.exists(wav): continue
    subprocess.run(["piper", "--model", "/content/voice.onnx", "--output_file", wav], input=n["ar"].encode("utf-8"), check=True)
print("narration ok")
TOTAL = max(p["start"] + p["duration"] for p in PROMPTS)
# ambience: low drone + filtered wind + sparse dust-like noise, quiet bed under the voice
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=f=55:d={TOTAL}", "-f", "lavfi", "-i", f"anoisesrc=d={TOTAL}:c=pink:a=0.5",
    "-filter_complex", "[0]volume=0.10[a];[1]lowpass=f=700,highpass=f=80,volume=0.12,tremolo=f=0.15:d=0.6[b];[a][b]amix=inputs=2:normalize=0", f"{OUT}/audio/ambience.wav"], check=True)
"""),
code("""
#@title 5. Assemble: exact shot timing, reference grade, bilingual subtitles, narration
import subprocess, glob
open("/content/subs.ass", "w", encoding="utf-8").write(ASS)
parts = []
for p in sorted(SHOTS, key=lambda q: q["shot"]):
    c = f"{OUT}/clips/shot_{p['shot']:02d}.mp4"
    if not os.path.exists(c): print("missing clip", p["shot"]); continue
    o = f"/content/seg_{p['shot']:02d}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", c, "-vf", f"fps=30000/1001,scale=1024:576:flags=lanczos,tpad=stop_mode=clone:stop_duration=2,trim=duration={p['duration']},setpts=PTS-STARTPTS",
                    "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", o], check=True); parts.append(o)
open("/content/list.txt", "w").write("".join(f"file '{x}'\\n" for x in parts))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "/content/list.txt", "-c", "copy", "/content/cut.mp4"], check=True)
# audio mix: narration lines delayed to their start time over the ambience
inputs, filt = ["-i", f"{OUT}/audio/ambience.wav"], []
lines = [(i, n) for i, n in enumerate(NARRATION) if os.path.exists(f"{OUT}/audio/line_{i:02d}.wav")]
for k, (i, n) in enumerate(lines, 1):
    inputs += ["-i", f"{OUT}/audio/line_{i:02d}.wav"]; filt.append(f"[{k}]adelay={int(n['t0'] * 1000)}|{int(n['t0'] * 1000)},volume=1.6[v{k}]")
mix = "[0]" + "".join(f"[v{k}]" for k in range(1, len(lines) + 1)) + f"amix=inputs={len(lines) + 1}:normalize=0:dropout_transition=0[a]"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt + [mix]), "-map", "[a]", "/content/mix.wav"], check=True)
FINAL = f"{OUT}/final/episode_reference_style.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/content/cut.mp4", "-i", "/content/mix.wav", "-vf", f"{GRADE},ass=/content/subs.ass",
                "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", FINAL], check=True)
print("DONE ->", FINAL)
"""),
code("""
#@title 6. Watch it
from IPython.display import Video
Video(FINAL, embed=True, width=720)
"""),
]
nb = {"cells": cells, "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4", "provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
out = ROOT / "notebooks" / "reference_style_colab.ipynb"
out.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8"); print("wrote", out, out.stat().st_size, "bytes")
