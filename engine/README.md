# AI Cinematic Video Engine (CVE)
تشغيل: `pip install pillow numpy scipy arabic-reshaper python-bidi yt-dlp` + `ffmpeg` + `espeak-ng` ثم:
- `python3 -m cve.m1_research crime` (أو `islamic`) — جمع بيانات YouTube العامة إلى `data/knowledge.db`
- `python3 build.py raya_sakina` — إنتاج فيديو من `stories/raya_sakina.json` (يستخدم `assets/voice/line_N.wav` إن وُجدت)
- `python3 build.py raya_sakina --baseline` — نسخة الأسلوب القديم للمقارنة
- `python3 finalize.py` — QC + تقييم 100 نقطة + تسجيل في قاعدة المعرفة
الوحدات: m1 بحث · m2 قصة · m3 شخصيات · m4 حركة · m5 مشاهد · m6 صوت · m7 مونتاج · m8 QC · m9 تعلّم · m10 تحليلات. المكتبات في `libraries/`، التقارير في `reports/`.
