#!/usr/bin/env python3
"""Stinger Studio - one command entry point.
  python run.py                    -> doctor + demo (writes + renders episode if none exist)
  python run.py episode "idea"     -> generate full episode package (writes docs, updates memory)
  python run.py render N [--preview]
  python run.py make "idea"        -> episode + render in one go
  python run.py sheet              -> expression/character sheets
  python run.py refpack [name]     -> reference-style prompt pack (image/motion/narration/subtitles/grade)
  python run.py doctor | init
"""
import sys
from studio import bible, pipeline, story
from studio.util import jload
from studio import MEMORY

def main(a):
    cmd = a[0] if a else "demo"
    if cmd == "init": print("created:", bible.init_bible(force="--force" in a))
    elif cmd == "doctor": bible.init_bible(); pipeline.doctor()
    elif cmd == "episode": print(pipeline.make_episode(" ".join(a[1:])))
    elif cmd == "render": pipeline.render_episode(int(a[1]), "--preview" in a)
    elif cmd == "make": pipeline.render_episode(pipeline.make_episode(" ".join(x for x in a[1:] if not x.startswith("--"))), "--preview" in a)
    elif cmd == "sheet":
        from studio import sheets; sheets.build()
    elif cmd == "refpack":
        from studio import refpack; print(refpack.build(*a[1:2]))
    elif cmd == "demo":
        bible.init_bible(); pipeline.doctor()
        if not jload(MEMORY / "episode_history.json", []): pipeline.make_episode("build a kite that can fly in the rain")
        pipeline.render_episode(1, "--preview" in a)
    else: print(__doc__)

if __name__ == "__main__": main(sys.argv[1:])
