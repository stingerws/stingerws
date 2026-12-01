# Remotion — ترجمة عربية متحركة وتركيب الفيديو

مشروع Remotion (نسخة 4.0.548) مبني على مهارات [remotion-dev/skills](https://github.com/remotion-dev/skills)، المثبّتة أيضاً في `.claude/skills/` لتستفيد منها الجلسات القادمة.

## ما الذي يضيفه لنا
- **ترجمة كلمة بكلمة (Karaoke)** بالعربية RTL، الكلمة المنطوقة تتلوّن بالذهبي. تُقرأ من ملف SRT الذي ننتجه لكل فيديو.
- **تركيب الصوت والموسيقى والفيديو الأساسي** في مكان واحد، بمدة تُحسب من الخصائص (`calculateMetadata`).
- تصيير بدقة 1080×1920 و30 إطاراً. التجربة: 23 ثانية في 52 ثانية على هذه البيئة.

## التشغيل
```bash
cd growth-empire/remotion
npm install
node scripts/render.mjs out/demo.mp4                 # العرض التجريبي (public/demo.srt + public/demo-voice.m4a)
node scripts/render.mjs out/my.mp4 props.json        # بخصائصك
npm run studio                                        # معاينة تفاعلية (على جهازك)
```
مثال `props.json`:
```json
{ "brand": "الملف الأسود", "accent": "#f0b44c", "srt": "my.srt", "voice": "my-voice.mp3",
  "music": "music.mp3", "musicVolume": 0.12, "baseVideo": "scenes-no-captions.mp4", "durationInSeconds": 60 }
```
ضع الملفات داخل `public/`. الفيديو الأساسي (`baseVideo`) يجب أن يكون **بدون ترجمة محروقة**، لأن Remotion يرسمها.

## ما أخذناه من المهارات
1. **النص العربي** (`arabic-text.md`): `dir="rtl"` و`lang="ar"` على الحاوية، وتحريك **الكلمات لا الحروف** (حتى لا تتفكك الحروف المتصلة)، وتحميل خط عربي صراحةً (Cairo محلي)، وبدون `letterSpacing`.
2. **الترجمة** (`remotion-captions`): استيراد SRT عبر `parseSrt` من `@remotion/captions`.
3. **التحريك**: `interpolate` و`Easing.bezier` بدل CSS transition، وخصائص `scale` و`translate` بدل `transform`.
4. **الخطوط المحلية** (`local-fonts.md`): `loadFont` من `@remotion/fonts`، لأن تنزيل Google Fonts وقت التصيير غير مضمون.

## قيود حالية
- **توقيت الكلمات تقديري:** ملف SRT فيه توقيت الجملة فقط، فأوزّع الوقت على كلماتها بحسب طولها. للدقة الحقيقية نحتاج تفريغ الصوت بتوقيت كل كلمة (مهارة `transcribe-captions.md`، وهي تعتمد على Whisper).
- **الصوت الآلي ما زال خارج Remotion:** الخدمات الصوتية محجوبة من بيئة التطوير، فنتلقى ملف الصوت جاهزاً.
- **التصيير بمتصفح النظام:** `scripts/render.mjs` يستخدم Chromium الموجود في `/opt/pw-browsers` لأن تنزيل Chrome الخاص بـRemotion غير متاح هنا. على جهازك يعمل الأمر الافتراضي.
- **الترخيص:** Remotion لا يُجاني الاستخدام التجاري لكل الشركات. اقرأ شروط الترخيص الرسمية قبل أن يصير الحساب مصدر دخل: https://www.remotion.dev/docs/license

## تم: خط الإنتاج الجديد
1. المولّد الحالي (`video-002/motion/render.cjs`) يخرج مشاهد بدون ترجمة بالأمر `NO_CAPS=1 WARPFILE=... node render.cjs out.mp4 anim-msa.html 61`.
2. ملف الصوت يُركَّب من مقاطع الجمل بتوقيتها، وملف SRT بتوقيت الصوت الفعلي.
3. Remotion يركّب الكل (`props/video-002.json`) بترجمة متحركة، مع `hideChrome` لإخفاء الاسم وشريط التقدم المكررين.

توقيت الكلمات داخل الجملة ما زال تقديرياً بحسب طولها (انظر القيود).
