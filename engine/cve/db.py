"""Shared SQLite knowledge base (research, productions, errors, learnings)."""
import sqlite3, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "knowledge.db"
SCHEMA = """
CREATE TABLE IF NOT EXISTS reference_videos(
  platform TEXT, video_id TEXT, url TEXT, title TEXT, channel TEXT, subscribers INTEGER,
  views INTEGER, likes INTEGER, comments INTEGER, duration INTEGER, upload_date TEXT,
  age_days INTEGER, views_per_day REAL, like_rate REAL, comment_rate REAL, views_per_sub REAL,
  tags TEXT, description TEXT, query TEXT, fetched_at TEXT, viral_score REAL,
  part TEXT, PRIMARY KEY(platform, video_id));
CREATE TABLE IF NOT EXISTS patterns(id INTEGER PRIMARY KEY, kind TEXT, key TEXT, value TEXT, evidence TEXT, n INTEGER);
CREATE TABLE IF NOT EXISTS productions(id INTEGER PRIMARY KEY, name TEXT, created_at TEXT, config TEXT, score REAL, score_detail TEXT, output TEXT);
CREATE TABLE IF NOT EXISTS issues(id INTEGER PRIMARY KEY, production TEXT, stage TEXT, problem TEXT, solution TEXT, status TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS performance(production TEXT, platform TEXT, views INTEGER, likes INTEGER, avg_watch_pct REAL, recorded_at TEXT);
"""
def conn():
    DB_PATH.parent.mkdir(exist_ok=True)
    c = sqlite3.connect(DB_PATH); c.row_factory = sqlite3.Row; c.executescript(SCHEMA); return c
