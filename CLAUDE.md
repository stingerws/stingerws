# تعليمات دائمة

## صناعة الفيديو

عندما يكتب المستخدم "اصنع فيديو" (أو "اصنع فديو"، أو أي صيغة قريبة منها)، اعتمد على المهارات (Skills) المثبتة ولا تكتب سكربتات من الصفر.

| الطلب | المهارة |
|---|---|
| موشن جرافيك، إعلان، إطلاق منتج | `motionmaxxing` |
| فيلم قصير أو إعلان أو كليب مصنوع بالكود | `cinecode` |
| قص أو دمج أو ترجمة أو تعديل فيديو أو صوت موجود | `ffmpeg-skill` |
| مؤثرات صوتية، موسيقى، مكساج | `earshot` و `real-sound` |
| فيديو من نص أو موضوع بصوت جاهز | `contentskills` |

- المهارات الأخرى المتاحة (مثل Remotion وHyperFrames) تُستخدم عندما تناسب الطلب.
- إذا احتمل الطلب أكثر من مهارة، اختر الأنسب واذكر السبب في سطر.
- اسأل قبل أي خطوة فيها دفع (مفاتيح ElevenLabs وغيرها).
- المهارات لا تبقى بين الجلسات السحابية: إذا لم تجدها، ثبّتها من ريبوها قبل البدء:
  - `Tejashmakwana/motionmaxxing`: `bash install.sh --copy`
  - `sarpstar/cinecode`: انسخها إلى `~/.claude/skills/cinecode`
  - `kajisho5/ffmpeg-skill`: `npx -y ffmpeg-skill setup --no-ffmpeg`
  - `Leonxlnx/earshot`: `uv tool install "earshot[mcp] @ git+https://github.com/Leonxlnx/earshot"` ثم انسخ مجلد `skills/` إلى `~/.claude/skills/`
  - `blotato/contentskills`: `npm run setup -- --lite` (يحتاج السماح بالمضيف `huggingface.co` في الشبكة؛ ولو طلب تنزيل Chrome من `googlechromelabs.github.io` اربط `/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64` داخل `.pipeline/.tools/browser/` وشغّل الإعداد بـ `NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt`)
