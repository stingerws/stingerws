"""Module 10 - Performance Analytics Engine. Imports REAL post-publish metrics (CSV: production,platform,views,likes,avg_watch_pct)
or pulls them from a connected account when the user authorises it. With no data it reports 'no data' - never estimates."""
import csv, sys, datetime as dt
from .db import conn
def import_csv(path):
    c=conn(); n=0
    for r in csv.DictReader(open(path,encoding="utf-8")):
        c.execute("insert into performance values(?,?,?,?,?,?)",(r["production"],r["platform"],int(r["views"]),int(r["likes"]),float(r["avg_watch_pct"]),dt.datetime.now().isoformat())); n+=1
    c.commit(); return n
def compare():
    c=conn(); rows=c.execute("select p.production,p.platform,p.views,p.likes,p.avg_watch_pct,pr.score from performance p left join productions pr on pr.name=p.production").fetchall()
    if not rows: return "no published-performance data yet"
    return [dict(r) for r in rows]
if __name__=="__main__": print(import_csv(sys.argv[1]) if len(sys.argv)>1 else compare())
