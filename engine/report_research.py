"""Generates reports/research_crime.md from knowledge.db (real fields only)."""
import sqlite3, json, statistics as st, collections, datetime as dt
c=sqlite3.connect("data/knowledge.db"); c.row_factory=sqlite3.Row
def build(part,title):
    rows=c.execute("select * from reference_videos where part=? and views>=0",(part,)).fetchall()
    if not rows: return ""
    shorts=[r for r in rows if r["duration"] and r["duration"]<=70]; mid=[r for r in rows if r["duration"] and 70<r["duration"]<=240]; long_=[r for r in rows if r["duration"] and r["duration"]>240]
    top=sorted(rows,key=lambda r:-r["viral_score"])[:30]
    L=[f"# {title}","",f"- تاريخ الجمع: {dt.date.today()} · المنصة: YouTube (بيانات وصفية عامة عبر yt-dlp، بدون تنزيل فيديوهات)",
       f"- عدد الفيديوهات المحلّلة: **{len(rows)}** (≤70ث: {len(shorts)} · 70–240ث: {len(mid)} · أطول من 4د: {len(long_)})",
       f"- فيديوهات ≥ مليون مشاهدة: **{sum(1 for r in rows if r['views']>=1_000_000)}**",
       "- TikTok: **غير متاح** من هذه البيئة (الشبكة ترفض tiktok.com) → لا أرقام ولا ادّعاءات عنه. يمكن استكماله ببيانات تصدّرها أنت (CSV) أو عبر Windsor.ai إن ربطت حسابك.","",
       "## كيف يُحسب viral_score","40% سرعة المشاهدة (مشاهدات/يوم، لوغاريتمي) + 30% معدل الإعجاب + 30% الوصول مقارنة بعدد المشتركين، ثم يُخفَّض للفيديوهات قليلة المشاهدات كي لا تتصدر فيديوهات جديدة بلا أثر. هو مؤشر ترتيب داخلي لا أكثر.","",
       "## أعلى 30 فيديو حسب viral_score","","| # | العنوان | القناة | مشاهدات | المدة | العمر (يوم) | إعجاب% | score | رابط |","|---|---|---|---|---|---|---|---|---|"]
    for i,r in enumerate(top,1):
        L.append(f"| {i} | {r['title'][:70].replace('|','/')} | {r['channel']} | {r['views']:,} | {r['duration']//60}:{r['duration']%60:02d} | {r['age_days']} | {r['like_rate']*100:.1f} | {r['viral_score']} | {r['url']} |")
    L+=["","## أنماط مستخرجة (من العناوين/الوسوم الحقيقية للربع الأعلى)",""]
    for r in c.execute("select kind,key,value from patterns where kind like ? and kind not like '%stat' order by cast(value as int) desc limit 40",(f"{part}:%",)): pass
    tw=c.execute("select key,value from patterns where kind=? order by cast(value as int) desc limit 18",(f"{part}:title_word",)).fetchall()
    L.append("- كلمات العناوين الأكثر تكرارًا في الربع الأعلى: "+"، ".join(f"{r['key']} ({r['value']})" for r in tw))
    tg=c.execute("select key,value from patterns where kind=? order by cast(value as int) desc limit 15",(f"{part}:tag",)).fetchall()
    L.append("- أكثر الوسوم: "+"، ".join(f"{r['key']} ({r['value']})" for r in tg))
    ch=collections.Counter(r["channel"] for r in top); L.append("- القنوات المتكررة في القمة: "+"، ".join(f"{k} ×{v}" for k,v in ch.most_common(8)))
    for name,grp in (("≤70ث",shorts),("70–240ث",mid),("أطول من 4د",long_)):
        if grp: L.append(f"- {name}: وسيط المشاهدات {int(st.median(r['views'] for r in grp)):,} · وسيط مشاهدات/يوم {int(st.median(r['views_per_day'] for r in grp)):,} · وسيط الإعجاب {st.median(r['like_rate'] for r in grp)*100:.1f}%")
    return "\n".join(L)
if __name__=="__main__":
    import pathlib; pathlib.Path("reports").mkdir(exist_ok=True)
    pathlib.Path("reports/research_crime.md").write_text(build("crime","تحليل فيديوهات الجريمة الحقيقية العربية على YouTube")+"\n",encoding="utf-8")
    print(len(build("crime","x")))
