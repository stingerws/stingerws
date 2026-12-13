# توليد لقطات قصيرة من الصور الحقيقية (Veo / Kling / Runway / Luma)

القاعدة: ارفع **الصورة الحقيقية** كإطار أول (Image-to-Video)، لقطة 4 إلى 5 ثوانٍ فقط، وراجع كل لقطة على الصورة الأصلية قبل اعتمادها. أي لقطة تغيّر الواجهة (عدد الأقواس أو الفتحات أو شكل الجالي أو مواقع الإضاءة) تُرفض وتُعاد.

سمِّ اللقطات `shot1.mp4` إلى `shot5.mp4` وضعها في مجلد `clips/` بجانب سكربت `montage3.py`، ويحل كل ملف محل الصورة الثابتة المقابلة تلقائياً.

| الملف | الصورة المصدر | البرومبت |
|---|---|---|
| shot1 | image21 (الواجهة) | Very slow smooth drone push-in toward the building at blue hour. Facade lighting starts off, then warm uplights and linear LED lines switch on gradually from the ground upward. Keep the architecture exactly identical to the first frame. No new objects. |
| shot2 | image22 (الزاوية) | Slow lateral dolly along the corner volume, warm wall-washers glow brighter, gentle parallax. Do not change the arch, windows or jali pattern. |
| shot3 | image23 (الجالي) | Slow close-up glide across the jali screens, warm light breathes through the pattern, shallow depth of field. Pattern and geometry stay exactly as in the image. |
| shot4 | image25 (المدخل) | Slow tilt up the arched timber door and stepped LED treads, light fades in softly. Door, steps and fixtures unchanged. |
| shot5 | image24 (الواجهة الشرقية) | Slow sideways drone glide along the east elevation, planter lights and window hood lights fade on. Architecture unchanged. |

Negative prompt: new buildings, extra windows, changed facade, text, logos, people, cars, flicker, warping, morphing geometry.

التشغيل بعد وضع الملفات:
`python3 montage3.py out 1080 1920` (عمودي) أو `python3 montage3.py out 1920 1080` (أفقي).
