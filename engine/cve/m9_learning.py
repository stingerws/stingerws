"""Module 9 - Continuous Learning Engine: persists every production, issue and fix in knowledge.db; library updates are logged."""
import json, datetime as dt
from .db import conn
def log_production(name,config,score,detail,output):
    c=conn(); c.execute("insert into productions(name,created_at,config,score,score_detail,output) values(?,?,?,?,?,?)",(name,dt.datetime.now().isoformat(),json.dumps(config,ensure_ascii=False),score,json.dumps(detail,ensure_ascii=False),output)); c.commit()
def log_issue(production,stage,problem,solution="",status="open"):
    c=conn(); c.execute("insert into issues(production,stage,problem,solution,status,created_at) values(?,?,?,?,?,?)",(production,stage,problem,solution,status,dt.datetime.now().isoformat())); c.commit()
def history():
    c=conn(); return [dict(r) for r in c.execute("select id,name,score,created_at,output from productions order by id")]
