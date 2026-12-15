#!/usr/bin/env python3
"""يضيف إلى كل ملف شخصية الأقسام 11 (النمط) و12 (Character Sheet) و13 (Universal Scene Prompt)،
ويضيف سطر النمط إلى READY BLOCK. آمن لإعادة التشغيل (يتخطى الملفات المحدّثة)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# keys: ملامح يجب أن تنجو من أي نمط | tips: نصيحة لكل نمط S2/S3/S4 | ex: مشهد مثال جاهز
D = {
"01": dict(keys="two high curly puffs with yellow ribbons; yellow raincoat; gap-toothed smile; band-aid on left knee; child proportions",
 tips=("اجعل الكعكتين شكلين دائريين واضحين بشريطين أصفرين كبيرين", "عينان كبيرتان دافئتان مع بقاء النمش خفيفاً جداً", "الأصفر يملأ ثلث الكادر، والكعكتان سيلويت الشخصية"),
 ex=("a puddle-filled backyard garden after rain", "three-quarter view", "medium shot", "she hops between puddles, stops abruptly, raises the magnifying glass toward something on the ground", "wide-eyed wonder")),
"02": dict(keys="asymmetrical black bob with electric-blue streak; oversized mint hoodie; headphones around neck; mole under right eye",
 tips=("الخصلة الزرقاء خط واحد حاد، والهودي كتلة نعناعية مسطحة", "حافظ على العين اللوزية الضيقة ولا تكبّرها كثيراً", "نعناعي + أزرق كهربائي + أسود فقط في اللوحة"),
 ex=("a neon-lit night street beside a skate ramp", "slight low angle, three-quarter view", "medium full shot", "she rolls slowly on the board, hands in hoodie pocket, then plants a heel and stops", "cool, half-smiling sarcasm")),
"03": dict(keys="round teal glasses; thick braid over right shoulder; mustard cardigan; metal braces; book stack",
 tips=("النظارة التركوازية دائرتان واضحتان، وهي أهم عنصر في الوجه", "التقويم يظهر عند الابتسام فقط وبحجم صغير", "تركوازي + خردلي + رمادي، والضفيرة منحنى طويل"),
 ex=("a quiet school library between tall shelves", "three-quarter view", "close-up", "she slides her glasses up with one finger, looks over the frame at an open notebook, then smiles shyly", "focused curiosity turning to quiet joy")),
"04": dict(keys="large round afro with orange headband; orange jumpsuit; gold hoop earrings; drumsticks in back pocket",
 tips=("الأفرو دائرة كاملة هي السيلويت، والعصابة البرتقالية تحيط بها", "حجم الشعر مبالغ قليلاً مع بقاء الدائرة متناظرة", "برتقالي + أسود + ذهبي، الجمبسوت مساحة لونية واحدة"),
 ex=("a dance studio with mirror wall and warm stage light", "slight low angle, front view", "medium shot", "she counts a beat with drumsticks in the air, spins once, freezes in a pose when the music stops", "joyful, energetic grin")),
"05": dict(keys="red football jersey number 10; big ears; missing front tooth; buzz cut with small scar; bandage on right elbow; child proportions",
 tips=("الأذنان والقميص الأحمر رقم 10 أكبر عناصر الشكل", "السن الناقص يظهر في كل ضحكة", "أحمر + رمادي + أبيض فقط، وبقعة التراب علامة صغيرة"),
 ex=("a narrow stone alley at golden hour", "slight low angle, front view", "full body shot", "he dribbles the worn ball a few steps, kicks, then raises both arms in celebration", "triumphant gap-toothed laughter")),
"06": dict(keys="welding goggles on forehead; cowlick; green-white striped t-shirt; denim dungarees; ink-stained fingers",
 tips=("النظارة على الجبهة وخصلة الشعر العالية عنصران لا يُحذفان", "الخدان الورديان مع نظارة لامعة", "أخضر + دينم + نحاسي، والتيشرت خطوط عريضة بسيطة"),
 ex=("a cluttered garage workshop with tools on the wall", "three-quarter view", "medium shot", "he leans over a half-built gadget, flips the goggles down, then jumps back as a small spark flies", "excited focus changing to startled delight")),
"07": dict(keys="very tall lanky build; purple hoodie with pixel logo; glowing gaming headset; low fade with line-up",
 tips=("الطول الفارع والهودي الواسع هما الشكل، حافظ على الأطراف الطويلة", "النحافة مبالغة قليلاً، والسماعة تضيء بنفسجياً", "بنفسجي نيون + أسود، الإضاءة من الشاشة"),
 ex=("a dark bedroom lit by purple LED and a monitor", "slight low angle, three-quarter view", "medium shot", "he sits slouched, suddenly sits upright, slams the desk lightly and leans toward the screen", "irritated intensity")),
"08": dict(keys="neat bowl cut with straight bangs; navy bow tie; navy sweater vest; black violin case; child proportions",
 tips=("الغرة المستقيمة وربطة الفراشة أبرز عنصرين في الوجه والصدر", "الوجه الجاد يبقى هادئاً والتعابير صغيرة", "كحلي + أبيض + بني خشبي للكمان"),
 ex=("a music practice room with a sheet-music stand", "slight high angle, side profile", "medium shot", "he tucks the violin under his chin, raises the bow slowly, closes his eyes and begins to play", "serious concentration softening into calm")),
"09": dict(keys="long white beard; red-white checkered ghutra with black agal; white thobe; carved cane; amber prayer beads",
 tips=("اللحية البيضاء والشماغ كتلتان رئيسيتان، والتجاعيد بخطوط قليلة", "حافظ على عمق التجاعيد حول العينين مع تنعيم الجلد", "أبيض + أحمر مخطط + عنبري، والعصا خط عمودي واضح"),
 ex=("a desert tent at night beside a small fire", "three-quarter view", "close-up", "he turns the prayer beads slowly, leans slightly forward to begin a story, pauses, then raises one finger", "wise, quiet gravity")),
"10": dict(keys="cream headscarf with small lilac flowers; dark lilac galabeya; floral apron; wooden spoon; round warm face",
 tips=("الإيشارب المزهّر والمريلة الزهرية مساحتان زخرفيتان واضحتان", "الوجه الدائري الدافئ مع تجاعيد ضحك لطيفة", "لافندر + كريمي + بيج، والملعقة الخشبية رمز ثابت"),
 ex=("a small warm kitchen with steaming pots", "slight low angle, front view", "medium shot", "she stirs a pot, tastes from the wooden spoon, then points the spoon playfully at someone off-camera", "affectionate mock-scolding")),
"11": dict(keys="wild white hair; thin round silver glasses; tweed jacket with elbow patches; dark green bow tie; tall lanky build",
 tips=("الشعر الأبيض الأشعث سحابة، والنظارة دائرتان رفيعتان", "حافظ على الأنف الكبير والحاجبين الكثيفين", "بني + خردلي + أخضر غامق، واجعل الطباشير بقعة بيضاء على الكم"),
 ex=("a lecture hall with a blackboard full of equations", "slight low angle, three-quarter view", "medium full shot", "he writes a line of chalk, freezes with raised finger, then turns to the audience with a delighted look", "sudden delighted insight")),
"12": dict(keys="emerald-green saree with gold border; thick black-rimmed glasses; silver bun with jasmine garland; red bindi; gold bangles",
 tips=("الساري الأخضر كتلة انسيابية بحاشية ذهبية، والنظارة السميكة تكبّر العينين", "حافظ على حلق الأنف الصغير والبندي", "زمردي + ذهبي + فضي، والياسمين نقاط بيضاء حول الكعكة"),
 ex=("a flower garden at a small temple in morning light", "three-quarter view", "close-up", "she crouches by a marigold plant, touches a petal, then looks up with a gentle smile over her thick glasses", "calm, tender contentment")),
"13": dict(keys="thick handlebar mustache; faded blue cap; navy greasy coveralls; orange shop rag in pocket; stocky build",
 tips=("الشارب المفتول والكاب الأزرق، والجسم عريض ثقيل", "بقع الشحم كبقع داكنة بسيطة على الأفرول", "كحلي + أسود + برتقالي (الخرقة) فقط"),
 ex=("a busy auto repair shop with a car on a lift", "slight low angle, three-quarter view", "medium shot", "he slides out from under the car, wipes his hands on the orange rag, points a wrench at the engine", "mock-outraged disbelief")),
"14": dict(keys="sharply trimmed black beard; slicked-back hair; white lab coat over light-blue scrubs; stethoscope; tall athletic build",
 tips=("اللحية بحواف حادة والمعطف الأبيض مساحة نظيفة", "حافظ على النظرة الهادئة بخطوط خفيفة عند العينين", "أبيض + أزرق سماوي + فضي، وبلا تفاصيل زائدة في الملابس"),
 ex=("a bright hospital corridor", "front view, camera slightly below eye level", "medium full shot", "he walks quickly with a patient file, slows at a door, takes a breath, then opens it gently", "calm, reassuring resolve")),
"15": dict(keys="full sleeve tattoo on right arm; low black ponytail; gold stud earring; black chef jacket; mustard apron",
 tips=("الوشم على الذراع اليمنى يبقى مقروءاً (ورود وسكين وديك)", "الابتسامة العريضة والحاجبان المعبّران", "أسود + خردلي، والنار والبخار عناصر الخلفية"),
 ex=("a loud restaurant kitchen with flames and steam", "slight low angle, three-quarter view", "medium shot", "he tosses food in a pan, flips it in the air, catches it, then kisses his fingertips toward the dish", "proud, joyful satisfaction")),
"16": dict(keys="red-gold-green Kente scarf; black DSLR with worn brown strap; olive field jacket; ground-level smile; small chin scar",
 tips=("وشاح الكنتي والكاميرا هما معلما الهوية في أي نمط", "بشرة داكنة بإضاءة جانبية تُظهر الملامح", "زيتي + كاكي + ألوان الكنتي الثلاثة"),
 ex=("a colorful open-air market at midday", "three-quarter view", "medium shot", "he raises the camera to his eye, steps back slowly, pauses, then lowers it with a wide grin", "delighted anticipation")),
"17": dict(keys="deep burgundy hijab with gold pin; black abaya with gold trim; thin gold round glasses; beauty mark above right lip; tan briefcase",
 tips=("الحجاب العنابي والتطريز الذهبي على العباية هما الهوية", "الكحل وخطوط الحاجب بسيطة ودقيقة", "عنابي + أسود + ذهبي + كريمي"),
 ex=("a modern law office with glass walls", "slight low angle, three-quarter view", "medium shot", "she removes her glasses, places a file on the table, then raises one finger to make her point", "cool, composed confidence")),
"18": dict(keys="long copper-red hair behind ears; forest-green wool coat; pale freckled skin; light green eyes; lab ID on gray lanyard",
 tips=("الشعر النحاسي والمعطف الأخضر كتلتان متكاملتان", "العينان الخضراوان الفاتحتان نقطة الضوء الوحيدة", "أخضر غابي + نحاسي + أبيض، بلا ألوان إضافية"),
 ex=("a snowy street in front of a research building", "three-quarter view", "close-up", "she stops walking, tilts her head, exhales a small cloud of breath, and one corner of her mouth rises", "dry, understated amusement")),
"19": dict(keys="voluminous honey-brown curls with white flower behind left ear; magenta top; tropical-print skirt; large gold hoops; coral lipstick",
 tips=("الشعر العسلي الكثيف والزهرة البيضاء سيلويت، والتنورة تتدفق", "الغمازتان والضحكة الواسعة ثابتتان", "ماجنتا + فيروزي + عسلي وذهبي"),
 ex=("a dance studio at golden hour", "slight low angle, front view", "medium full shot", "she claps a rhythm, steps into a samba step toward the camera, spins once and freezes with open arms", "radiant, encouraging joy")),
"20": dict(keys="thick gray-blonde braid over left shoulder; rust-orange wool beanie; sleeveless padded denim vest; wind-reddened cheeks; trekking poles",
 tips=("الضفيرة والقبعة الصدئية، والخدان محمرّان بسيطان", "خطوط الضحك حول العينين الزرقاوين الباهتتين", "أزرق جينز + صدئي + رمادي أشقر"),
 ex=("a misty mountain trail beside a farm fence", "slight low angle, three-quarter view", "full body shot", "she plants a pole, stops, looks at the clouds, then pours tea from the thermos and smiles dryly", "calm, dry amusement")),
}

STYLES = [
 ("S1", "واقعي سينمائي (افتراضي)", "photorealistic cinematic look, soft directional natural light, shallow depth of field, warm balanced color grade, fine skin and fabric texture, subtle film grain, realistic proportions"),
 ("S2", "أنيميشن 2D", "2D hand-drawn animation look, clean confident outlines, flat color fills with simple cel shading, painted background, slightly simplified facial features, expressive poses"),
 ("S3", "أنيميشن 3D", "stylized 3D animated feature look, smooth sculpted forms, soft skin shading, slightly enlarged eyes and simplified hands, rich global lighting, appealing rounded proportions"),
 ("S4", "توضيحي", "editorial flat illustration look, bold simple shapes, limited palette from the character's signature colors, minimal texture, strong silhouette, clear readable gestures, uncluttered background"),
]

for f in sorted((ROOT / "characters").glob("CHR-*.md")):
    t = f.read_text(encoding="utf-8")
    if "## 11)" in t:
        print("تخطي", f.name)
        continue
    num, cid = f.name[4:6], f.name[:6]
    d = D[num]
    name = t.splitlines()[0].split("·", 1)[1].strip()
    en = re.search(r"^EN: (.*)$", t, re.M).group(1)
    ex_env, ex_ang, ex_size, ex_act, ex_emo = d["ex"]
    tips = d["tips"]

    s11 = f"""
## 11) النمط البصري القابل للتبديل (Switchable Style)

| الحقل | القيمة |
|---|---|
| النمط الافتراضي | **S1 واقعي سينمائي دافئ** (موحّد لكل الشخصيات، راجع `shared/visual-style-system.md`) |
| خانة التبديل | `{{STYLE}}` ← S1 / S2 / S3 / S4 |
| ما ينجو من أي نمط | {d["keys"]} |

**ملاحظات خاصة بـ {name.split('(')[0].strip()} عند التبديل:**

- **S2 أنيميشن 2D:** {tips[0]}.
- **S3 أنيميشن 3D:** {tips[1]}.
- **S4 توضيحي:** {tips[2]}.

نصوص الأنماط الأربعة الجاهزة للصق:

""" + "\n".join(f"- **{c} {n}:** `{p}`" for c, n, p in STYLES) + "\n"

    s12 = f"""
## 12) برومبت الصورة المرجعية (Character Sheet)

ولّد هذه الصورة أولاً، ثم استخدمها مرجعاً (Reference) لكل لقطة لاحقة. صياغة عامة تصلح لأي أداة.

```
Character reference sheet of one single character, plain neutral light-gray background, even soft lighting, no props except those listed, no text.
Layout: three full-body views in one row, same scale and same pose, standing relaxed:
(1) front view, (2) side profile view, (3) back view.
Below them, a row of four head-and-shoulders views: front, left three-quarter, right three-quarter, and a smiling front close-up.
IDENTITY: {en}
STYLE: {{STYLE}}
Keep face, hair, outfit, colors and accessories identical in every view. Show the back of the outfit and accessories clearly.
```

**بعد التوليد:** تحقق أن العناصر الآتية موجودة في الثلاث زوايا قبل اعتماد الصورة: {d["keys"]}.
"""

    s13 = f"""
## 13) قالب وصف المشهد الجاهز (Universal Scene Prompt Template)

انسخ القالب إلى Claude Chat واملأ الخانات `{{...}}`، واطلب منه «حوّل هذا الوصف إلى برومبت مناسب للأداة X».
القالب مكتوب بلغة بصرية عامة: ما يُرى في الكادر وكيف يتغير عبر الزمن.

```
[SCENE · {cid} {name.split('(')[0].strip()}]
1) IDENTITY (ثابت، انسخه حرفياً):
   {en}
2) STYLE (قابل للتبديل): {{STYLE = S1 | S2 | S3 | S4}}
3) SETTING: {{المكان + وقت اليوم + الإضاءة}}
4) CAMERA:
   angle = {{front | side profile | three-quarter | slight high | slight low | from behind / over-the-shoulder}}
   shot size = {{extreme close-up | close-up | medium | medium full | full body}}
   camera movement = {{static | slow push-in | slow pull-back | side tracking | follow from behind | gentle handheld}}
5) ACTION OVER TIME (ما يُرى في الكادر ثم كيف يتغير):
   start: {{وضعية البداية}}
   middle: {{حركة المشي/الكلام/اليدين}}
   end: {{وضعية النهاية}}
   locomotion = {{walking: hesitant | confident | tired | thoughtful | none}}
   speech = {{calm | excited | whisper | explaining | none}}, with visible mouth, jaw and shoulder movement
6) EMOTION: {{happiness | sadness | anger | shock | anxiety | focus | sarcasm | calm}}
   show it through eyes, eyebrows, mouth and head position (انظر القسم 9)
7) CONTINUITY: keep identical across shots: {d["keys"]}
8) OUTPUT: duration {{3-6}} seconds, aspect ratio {{16:9 | 9:16 | 1:1}}
```

**مثال معبّأ جاهز:**

```
[SCENE · {cid} {name.split('(')[0].strip()}]
IDENTITY: {en}
STYLE: S1 ({STYLES[0][2]})
SETTING: {ex_env}
CAMERA: {ex_ang}; {ex_size}; slow push-in
ACTION: {ex_act}
EMOTION: {ex_emo}
CONTINUITY: {d["keys"]}
OUTPUT: 5 seconds, 16:9
```
"""

    # سطر النمط داخل READY BLOCK
    t = t.replace("\nEN: ", "\nالنمط: الافتراضي S1 واقعي سينمائي دافئ، قابل للتبديل (S2 2D / S3 3D / S4 توضيحي) مع بقاء الهوية. ينجو من أي نمط: " + d["keys"] + ".\nEN: ", 1)
    t = t.rstrip("\n") + "\n" + s11 + s12 + s13
    f.write_text(t, encoding="utf-8")
    print("✓", f.name)
