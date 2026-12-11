"""Module 1 - Viral Research Engine.
Collects PUBLIC metadata only (no video download) with yt-dlp, stores real numbers only,
computes velocity/engagement-normalised viral score, extracts statistical patterns.
TikTok: not reachable from this environment -> never fabricated (see reports)."""
import json, subprocess, datetime as dt, sys, math, re, collections, concurrent.futures as cf
from .db import conn
QUERY_SETS = {
 "crime": [
  "جرائم حقيقية في الوطن العربي", "قصة جريمة حقيقية غامضة shorts", "عصابة غامضة قصة حقيقية العالم العربي",
  "أشهر القضايا الجنائية في مصر", "أشهر القضايا الجنائية في السعودية", "قضية غامضة لم تحل الوطن العربي",
  "ريا وسكينة قصة حقيقية", "قصص مجرمين عرب حقيقية", "ملفات الجريمة العربية", "true crime arabic storytelling animated",
  "true crime animated shorts", "true crime documentary shorts storytelling", "قصة جريمة بالرسوم المتحركة حقيقية",
  "الجريمة الغامضة حقيقية shorts", "عصابات الوطن العربي وثائقي", "قضايا جنائية شهيرة حقيقية قصة",
 ],
 "islamic": [
  "قصص الأنبياء shorts", "قصة إسلامية مؤثرة shorts", "قصص الصحابة shorts", "islamic story animated shorts",
  "قصة قبل النوم إسلامية", "قصص القرآن animation", "cinematic islamic short story",
 ]}
import sys as _s
PART = _s.argv[1] if len(_s.argv)>1 and _s.argv[1] in QUERY_SETS else "crime"
QUERIES = QUERY_SETS[PART]
def _run(args, timeout=120):
    r = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    return r.stdout
def search(q, n=15, short=False):
    if short:
        import urllib.parse
        url="https://www.youtube.com/results?search_query="+urllib.parse.quote(q)+"&sp=EgQQARgB"
        out=_run(["yt-dlp","--flat-playlist","-J","--playlist-end",str(n),url])
    else: out = _run(["yt-dlp","--flat-playlist","-J",f"ytsearch{n}:{q}"])
    try: return [e["id"] for e in json.loads(out)["entries"]]
    except Exception: return []
def meta(vid):
    out = _run(["yt-dlp","--skip-download","-J",f"https://www.youtube.com/watch?v={vid}"], 90)
    try: return json.loads(out)
    except Exception: return None
def viral_score(v, age, vpd, like_rate, vps):
    """Velocity (views/day, log) + engagement (like rate) + reach beyond subscribers; shrunk by log10(views)/6 so tiny/new videos cannot rank high."""
    raw = 40*min(1, math.log10(max(vpd,1))/5) + 30*min(1, like_rate/0.06) + 30*min(1, math.log10(max(vps,0.01)+1)/2)
    return round(raw*min(1, math.log10(max(v,1))/6),2)
def collect(per_query=12, workers=6):
    c = conn(); seen = {r[0] for r in c.execute("select video_id from reference_videos where platform='youtube'")}
    ids = {}
    for q in QUERIES:
        for vid in search(q, per_query): ids.setdefault(vid, q)
        for vid in search(q+" shorts", per_query, short=True): ids.setdefault(vid, q+" [short<4min]")
    todo = [(v,q) for v,q in ids.items() if v not in seen]
    print(f"{len(ids)} found, {len(todo)} new", flush=True)
    now = dt.datetime.utcnow()
    def work(t):
        return t, meta(t[0])
    with cf.ThreadPoolExecutor(workers) as ex:
        for (vid,q), m in ex.map(work, todo):
            if not m: continue
            views = m.get("view_count") or 0; likes = m.get("like_count") or 0; com = m.get("comment_count") or 0
            try: up = dt.datetime.strptime(m["upload_date"], "%Y%m%d")
            except Exception: continue
            age = max((now-up).days,1); subs = m.get("channel_follower_count") or 0
            vpd = views/age; lr = likes/views if views else 0; cr = com/views if views else 0
            vps = views/subs if subs else 0
            c.execute("insert or replace into reference_videos values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
              ("youtube",vid,m["webpage_url"],m["title"],m.get("channel"),subs,views,likes,com,m.get("duration"),
               m["upload_date"],age,vpd,lr,cr,vps,json.dumps(m.get("tags") or [],ensure_ascii=False),
               (m.get("description") or "")[:1500],q,now.isoformat(),viral_score(views,age,vpd,lr,vps),PART))
            c.commit()
    print("done", flush=True)
def patterns(part=None):
    c = conn(); c.execute("delete from patterns")
    for part in ("crime","islamic"):
        rows = c.execute("select * from reference_videos where platform='youtube' and part=?",(part,)).fetchall()
        if not rows: continue
        top = sorted(rows, key=lambda r:-r["viral_score"])[:max(10,len(rows)//4)]
        def add(kind,key,value,evidence,n): c.execute("insert into patterns(kind,key,value,evidence,n) values(?,?,?,?,?)",(f"{part}:{kind}",key,str(value),evidence,n))
        shorts = [r for r in rows if r["duration"] and r["duration"]<=70]
        add("stat","n_videos",len(rows),"all collected",len(rows)); add("stat","n_shorts",len(shorts),"duration<=70s",len(shorts))
        add("stat","n_over_1M_views",sum(1 for r in rows if r["views"]>=1_000_000),"views>=1M",len(rows))
        d = sorted(r["duration"] or 0 for r in top); add("stat","median_duration_top_s",d[len(d)//2],"top quartile by viral_score",len(top))
        sd=sorted(r["duration"] for r in shorts if r["duration"]); 
        if sd: add("stat","median_duration_shorts_s",sd[len(sd)//2],"shorts only",len(sd))
        words = collections.Counter()
        for r in top:
            for w in set(re.findall(r"[A-Za-z\u0600-\u06FF]{3,}", r["title"].lower())): words[w]+=1
        for w,n in words.most_common(30): add("title_word",w,n,"top viral-score titles",n)
        tagc = collections.Counter()
        for r in top:
            for t in json.loads(r["tags"] or "[]"): tagc[t.lower()]+=1
        for t,n in tagc.most_common(25): add("tag",t,n,"top viral-score tags",n)
    c.commit()
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="patterns": patterns()
    else: collect(); patterns()
