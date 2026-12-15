#!/usr/bin/env python3
"""يجمع قوالب READY BLOCK من characters/*.md في ملف واحد، ويتحقق من اكتمال كل ملف.

التشغيل:  python3 video-characters/tools/build_ready_blocks.py
أعد تشغيله بعد أي تعديل على ملف شخصية.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHARS = sorted((ROOT / "characters").glob("CHR-*.md"))
REQUIRED = ["## 1)", "## 2)", "## 3)", "## 4)", "## 5)", "## 6)", "## 7)", "## 8)", "## 9)", "## 10)", "## 11)", "## 12)", "## 13)"]
MIN_ROWS = {"## 4)": 6, "## 5)": 5, "## 9)": 8}  # صفوف الجداول المتوقعة

errors, blocks, sheets, scenes = [], [], [], []

for f in CHARS:
    text = f.read_text(encoding="utf-8")
    cid = f.name[:6]
    for h in REQUIRED:
        if h not in text:
            errors.append(f"{f.name}: القسم {h} مفقود")
    for h, n in MIN_ROWS.items():
        sec = text.split(h, 1)[-1].split("\n## ", 1)[0]
        rows = [l for l in sec.splitlines() if l.startswith("| ") and "---" not in l][1:]
        if len(rows) != n:
            errors.append(f"{f.name}: {h} فيه {len(rows)} صفوف والمتوقع {n}")
    m = re.search(r"<!-- READY-BLOCK-START -->\n```\n(.*?)\n```\n<!-- READY-BLOCK-END -->", text, re.S)
    if not m:
        errors.append(f"{f.name}: READY BLOCK مفقود")
        continue
    if cid not in m.group(1):
        errors.append(f"{f.name}: المعرّف غير موجود داخل READY BLOCK")
    blocks.append((cid, m.group(1)))
    codes = re.findall(r"```\n(.*?)\n```", text.split("## 12)", 1)[-1], re.S)
    if len(codes) != 3 or "{STYLE" not in codes[0] and "STYLE: {STYLE}" not in codes[0]:
        errors.append(f"{f.name}: القسمان 12/13 غير مكتملين (Sheet + قالب + مثال)")
    else:
        sheets.append((cid, codes[0])); scenes.append((cid, codes[1], codes[2]))

if len(CHARS) != 20:
    errors.append(f"عدد الملفات {len(CHARS)} بدل 20")

if errors:
    print("\n".join("✗ " + e for e in errors))
    sys.exit(1)

out = ["# كل قوالب الشخصيات الجاهزة (READY BLOCKS)\n",
       "> ملف مُولَّد آلياً من `characters/*.md` عبر `tools/build_ready_blocks.py`. لا تعدّله يدوياً.\n",
       "> ارفعه إلى Project Knowledge في Claude، أو انسخ القالب المطلوب فقط إلى المحادثة.\n"]
for cid, b in blocks:
    out.append(f"\n## {cid}\n\n```\n{b}\n```\n")
(ROOT / "ready-blocks" / "ALL-READY-BLOCKS.md").write_text("".join(out), encoding="utf-8")
print(f"✓ {len(blocks)} قالباً → ready-blocks/ALL-READY-BLOCKS.md")

sh = ["# برومبتات الصور المرجعية (Character Sheets) لكل الشخصيات\n",
      "> مُولَّد آلياً. ولّد الصورة المرجعية أولاً ثم استخدمها مرجعاً لكل لقطة. استبدل `{STYLE}` بنص النمط من `shared/visual-style-system.md`.\n"]
for cid, b in sheets:
    sh.append(f"\n## {cid}\n\n```\n{b}\n```\n")
(ROOT / "ready-blocks" / "ALL-CHARACTER-SHEETS.md").write_text("".join(sh), encoding="utf-8")
sc = ["# قوالب وصف المشهد الجاهزة (Universal Scene Prompt) لكل الشخصيات\n",
      "> مُولَّد آلياً. لكل شخصية قالب فارغ ومثال معبّأ.\n"]
for cid, tpl, ex in scenes:
    sc.append(f"\n## {cid}\n\n**القالب:**\n\n```\n{tpl}\n```\n\n**مثال:**\n\n```\n{ex}\n```\n")
(ROOT / "ready-blocks" / "ALL-SCENE-TEMPLATES.md").write_text("".join(sc), encoding="utf-8")
print(f"✓ {len(sheets)} Character Sheets، {len(scenes)} قالب مشهد")
