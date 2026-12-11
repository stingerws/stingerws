"""100-point rubric. Every sub-score is either AUTO (computed from the finished file) or MANUAL (my review of extracted frames/audio,
with the reason written down). Internal score != predicted views."""
import json
def score(qc, prod, story, sync, text_issues, manual):
    P=qc["probe"]; s={}; why={}
    # image quality 15
    a=0; a+=4 if (P["w"],P["h"])==(1080,1920) else 0; a+=3 if qc["sharpness"]>=15 else 1
    a+=3 if qc["black_samples"]==0 and qc["max_frozen_sec"]<1.0 else 1
    a+=2 if (qc["lum_range"][1]-qc["lum_range"][0])>=120 else 1
    a+=manual["image_style"]  # 0-3
    s["image_quality"]=(min(a,15),15); why["image_quality"]="AUTO res/sharpness/black/frozen/dynamic range + MANUAL style(%d/3): %s"%(manual["image_style"],manual["image_note"])
    # motion 20
    m=0; m+=min(6,qc["mean_motion"]/1.2*6); m+=4 if qc["max_frozen_sec"]<0.8 else (2 if qc["max_frozen_sec"]<2 else 0)
    m+=min(5,manual["distinct_actions"]/6*5); m+=2 if manual["secondary_motion"] else 0; m+=manual["acting"]  # 0-3
    s["character_motion"]=(round(min(m,20),1),20); why["character_motion"]="AUTO motion energy/frozen + MANUAL actions=%d, acting(%d/3, silhouettes cannot emote): %s"%(manual["distinct_actions"],manual["acting"],manual["motion_note"])
    # direction 15
    d=min(6,manual["camera_moves_used"]/6*6)+min(4,manual["practical_lights"]/3*4)+min(5,manual["distinct_shot_types"]/6*5)
    s["cinematic_direction"]=(round(min(d,15),1),15); why["cinematic_direction"]="MANUAL counts from recipes: camera moves=%d, light sources=%d, shot types=%d"%(manual["camera_moves_used"],manual["practical_lights"],manual["distinct_shot_types"])
    # story 15
    n=len(story["shots"]); sourced=sum(1 for x in story["shots"] if x.get("claim")); st=5*sourced/n+(5 if not prod["lint"] else 2)+manual["story_arc"]  # 0-5
    s["story"]=(round(min(st,15),1),15); why["story"]="AUTO sourced-claims %d/%d, pacing lint %s + MANUAL arc(%d/5)"%(sourced,n,prod["lint"] or "clean",manual["story_arc"])
    # audio 10
    au=0; l=qc["loudness"]["lufs"] or -99; au+=3 if -17.5<=l<=-14.5 else 1; au+=3*sync["onsets_ok"]/sync["of"]; au+=manual["sfx_variety"]  # 0-2
    au+=manual["voice_quality"]  # 0-2
    s["audio"]=(round(min(au,10),1),10); why["audio"]="AUTO loudness %.1f LUFS, voice-onset sync %d/%d + MANUAL sfx(%d/2) voice(%d/2: %s)"%(l,sync["onsets_ok"],sync["of"],manual["sfx_variety"],manual["voice_quality"],manual["voice_note"])
    # edit 10
    e=min(4,manual["motivated_transitions"]/max(1,n-1)*4)+(3 if 1.0<=P["dur"]/max(1,len(prod["timeline"]))<=9 else 1)+(3 if qc["n_cuts_detected"]>=3 else 0)
    s["transitions_editing"]=(round(min(e,10),1),10); why["transitions_editing"]="MANUAL motivated transitions=%d/%d (library 'reason'), AUTO cuts detected=%d"%(manual["motivated_transitions"],n-1,qc["n_cuts_detected"])
    # hook 10
    h=(3 if qc["motion_ratio_hook"]>=1.2 else 1)+(2 if qc["hook_lum_peak"]>=25 else 0)+(2 if prod["timeline"][0]["voice_start"]<=0.5 else 0)+manual["hook_content"]  # 0-3
    s["hook"]=(min(h,10),10); why["hook"]="AUTO hook motion ratio %.2f, luminance peak %.0f, voice at %.2fs + MANUAL hook content(%d/3)"%(qc["motion_ratio_hook"],qc["hook_lum_peak"],prod["timeline"][0]["voice_start"],manual["hook_content"])
    # consistency 5
    c=min(3,manual["single_source_characters"]*3)+(2 if qc["duplicate_pairs"]==0 else 1)-(len(text_issues)>0)
    s["visual_consistency"]=(max(0,min(c,5)),5); why["visual_consistency"]="characters from single definition file; duplicate pairs=%d; text issues=%s"%(qc["duplicate_pairs"],text_issues or "none")
    total=round(sum(v[0] for v in s.values()),1)
    return dict(total=total,parts=s,why=why)
