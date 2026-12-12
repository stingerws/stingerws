"""SRT + ASS subtitle generation from timed cues: [(start, end, char_name, text, hex_color)]"""
def _t(s, ass=False):
    h, m, sec = int(s // 3600), int(s % 3600 // 60), s % 60
    return f"{h}:{m:02d}:{sec:05.2f}" if ass else f"{h:02d}:{m:02d}:{int(sec):02d},{int((sec % 1) * 1000):03d}"

def write_srt(path, cues):
    path.write_text("".join(f"{i}\n{_t(a)} --> {_t(b)}\n{n}: {tx}\n\n" for i, (a, b, n, tx, _) in enumerate(cues, 1)), encoding="utf-8")

def _bgr(h): h = h.lstrip("#"); return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}&"

def write_ass(path, cues, chars, w=960, h=540):
    head = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}", "",
            "[V4+ Styles]", "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding"]
    for cid, c in chars.items():
        head.append(f"Style: {cid},DejaVu Sans,26,{_bgr(c['outfit']['top_hex'])},&H000000FF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,2,1,2,30,30,28,1")
    head += ["", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    ev = [f"Dialogue: 0,{_t(a, True)},{_t(b, True)},{cid},{n},0,0,0,,{tx}" for a, b, n, tx, cid in cues]
    path.write_text("\n".join(head + ev) + "\n", encoding="utf-8")
