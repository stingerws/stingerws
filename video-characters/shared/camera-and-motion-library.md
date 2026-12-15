# مكتبة الكاميرا والحركة المشتركة

> هذا الملف مشترك لجميع الشخصيات الـ 20. يحتوي المفردات العامة فقط (العربية ← الإنجليزية).
> التفاصيل الخاصة بكل شخصية (ماذا يُبرَز في كل زاوية، وكيف تمشي وتتكلم...) موجودة في ملف الشخصية نفسه.

## 1) الزوايا (Angles)

| الأمر بالعربية | Token للبرومبت | المعنى |
|---|---|---|
| أمامي | `front view, facing camera` | الوجه مواجه للعدسة بالكامل |
| جانبي / بروفايل | `side profile view, 90 degrees` | الوجه والجسم عمودي على العدسة |
| ثلاثة أرباع | `three-quarter view, 3/4 angle` | الرأس مائل نحو 45° (الأكثر طبيعية للحوار) |
| من الأعلى قليلاً | `slight high angle, camera above eye level` | الشخصية تبدو أصغر وأضعف أو أكثر براءة |
| من الأسفل قليلاً | `slight low angle, camera below eye level` | الشخصية تبدو أقوى وأهم وأضخم |
| من الخلف / فوق الكتف | `from behind` / `over-the-shoulder shot` | تظهر ظهر الشخصية، أو كتفها في المقدمة وتواجه شخصاً آخر |

## 2) أحجام اللقطات (Shot Sizes)

| الأمر بالعربية | Token للبرومبت | الإطار |
|---|---|---|
| قريبة جداً (وجه/عيون) | `extreme close-up, eyes and brow` | من الجبهة إلى الأنف أو الفم |
| قريبة (رأس وكتفين) | `close-up, head and shoulders (bust)` | الرأس والكتفان وأعلى الصدر |
| متوسطة | `medium shot, waist up` | من الخصر للأعلى |
| متوسطة واسعة | `medium full shot, knees up` | من الركبتين للأعلى |
| كاملة الجسم | `full body shot, head to toe` | الجسم كاملاً مع جزء من الأرض |

## 3) مفردات الحركة

**المشي:** `slow hesitant steps` · `fast confident stride` · `tired heavy shuffle` · `walking while looking around / at phone`
**الكلام:** `calm speech` · `excited animated speech` · `whispering, guarded` · `explaining with hand gestures` · `talking while walking/sitting`
**الحركة العامة:** `sudden turn` · `sit down / stand up` · `holding object` · `abrupt stop` · `pointing` · `stepping toward / away from camera`

## 4) مفردات العواطف الثمانية (موحّدة في كل الملفات)

1. سعادة · `genuine happiness`
2. حزن · `sadness, heartbreak`
3. غضب · `anger, irritation`
4. دهشة · `shock, surprise`
5. قلق · `anxiety, nervousness`
6. تركيز · `focus, seriousness`
7. سخرية · `sarcasm, skepticism`
8. هدوء · `calm reassurance`

## 5) قواعد ثبات الهوية (تُطبَّق دائماً)

1. **انسخ الـ Prompt Anchor الإنجليزي حرفياً** في كل برومبت صورة/فيديو، ولا تعِد صياغته.
2. **اللون المهيمن والمعلم الفارق** (🔒 في ملف الشخصية) يظهران في كل لقطة، وفي لقطة الظهر أيضاً.
3. يُسمح فقط بما كُتب تحت «🔄 قابل للتغيير». أي تغيير آخر (قصة الشعر، لون الملابس، العمر) يحتاج طلباً صريحاً.
4. مع أكثر من شخصية في المشهد: اذكر كل Anchor في سطر منفصل مع ID، ولا تدمج أوصافهم في جملة واحدة.
5. تغيير البيئة لا يغيّر الشخصية. تُكيَّف الإضاءة والعناصر المحيطة فقط.
6. الأعمار والنِّسب ثابتة: الطفل يبقى بنسب طفل (رأس أكبر نسبياً وأطراف أقصر) حتى في اللقطة الكاملة.

## 6) Negative Prompt عام (للصور/الفيديو)

```
different face, changed hairstyle, changed outfit color, extra fingers, deformed hands,
age drift, inconsistent clothing, missing signature accessory, text artifacts, watermark,
duplicated person, plastic skin, uncanny eyes
```
