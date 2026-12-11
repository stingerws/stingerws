import json, sys, pathlib
from cve import m8_qc as Q, m2_story, score as SC, m9_learning as L
story=m2_story.load("raya_sakina"); R={}
MAN_V2=dict(image_style=2,image_note="2.5D procedural noir: layered parallax, practical lights, fog, grade; not photoreal/3D-rendered",
  distinct_actions=6,secondary_motion=True,acting=1,motion_note="walk/lantern-walk/knock/enter/kneel/walk-away; silhouettes cannot emote",
  camera_moves_used=6,practical_lights=4,distinct_shot_types=7,story_arc=4,sfx_variety=2,voice_quality=0,voice_note="espeak formant voice (not auditioned by a human)",
  motivated_transitions=6,hook_content=2,single_source_characters=1.0)
MAN_BASE=dict(MAN_V2,distinct_actions=0,secondary_motion=False,acting=0,camera_moves_used=1,sfx_variety=0,motivated_transitions=0,hook_content=1,motion_note="stills + 6% zoom only")
for name,vid,man in (("baseline","raya_sakina_baseline",MAN_BASE),("v2","raya_sakina_v2",MAN_V2)):
    f=f"out/{vid}.mp4"; prod=json.load(open(f"out/{vid}/production.json"))
    qc=Q.analyse(f); sync=Q.audio_sync(f"out/{vid}/mix.wav",prod["timeline"]); txt=Q.text_checks(story)
    sc=SC.score(qc,prod,story,sync,txt,man); R[name]=dict(qc=qc,sync=sync,score=sc)
    L.log_production(vid,dict(story="raya_sakina",baseline=prod["baseline"],voice=prod["voice_backend"]),sc["total"],sc,f)
json.dump(R,open("out/final_scores.json","w"),indent=1,ensure_ascii=False)
for k,v in R.items(): print(k,v["score"]["total"],{a:b[0] for a,b in v["score"]["parts"].items()}, v["sync"], v["qc"]["probe"]["dur"], v["qc"]["loudness"])
