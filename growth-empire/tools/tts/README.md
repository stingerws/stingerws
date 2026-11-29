# توليد التعليق الصوتي العربي محلياً

يعمل بنموذج Piper العربي `ar_JO-kareem-medium` (صوت رجالي، فصحى) عبر sherpa-onnx. النموذج غير مرفوع هنا لحجمه (67MB).

```bash
# 1) تنزيل النموذج في مجلد جديد
mkdir model && cd model
curl -L -o m.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-ar_JO-kareem-medium.tar.bz2
tar -xjf m.tar.bz2 && cd ..
# 2) تثبيت المحرك (نسخة مجرّبة)
pip install sherpa-onnx==1.10.46
# 3) توليد مقاطع الصوت (segs-*.json فيه النص لكل مشهد)
mkdir out && python3 -I synth.py model/vits-piper-ar_JO-kareem-medium out segs-video-002.json
```
ثم يُعاد توقيت الفيديو على مدد المقاطع (`warp.json`) ويُدمج الصوت بـ ffmpeg، كما في `video-002/motion/`.
اكتب الأرقام والتواريخ بالحروف في نص الصوت، وضع التشكيل على الكلمات الملتبسة.
