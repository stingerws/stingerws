"""Character sheets: expression library + pose library contact sheets (PNG) saved to assets/."""
from PIL import Image, ImageDraw
from . import ASSETS, bible
from .render import Cam, Ctx, draw_character, GY
from .seed import POSES

def build():
    chars, exprs = bible.characters(), bible.expressions()
    for cid, ch in chars.items():
        for name, items, kw in (("expressions", list(exprs), "expr"), ("poses", POSES, "pose")):
            cols = 4; rows = (len(items) + cols - 1) // cols; tw, th = 300, 360
            sheet = Image.new("RGB", (cols * tw, rows * th), (235, 240, 245)); d = ImageDraw.Draw(sheet)
            for i, it in enumerate(items):
                tile = Image.new("RGB", (tw, th), (235, 240, 245))
                e, p = (it, "idle") if kw == "expr" else ("neutral", it)
                cam = Cam(tw, th, 7.0, 800, GY - 175) if kw == "expr" else Cam(tw, th, 1.6, 800, GY - 90)
                c = Ctx(tile, cam, 0.35 + i * .11)
                draw_character(c, ch, 800, GY + 60, 1, p, e, 0.35 + i * .11)
                sheet.paste(tile, ((i % cols) * tw, (i // cols) * th)); d.text(((i % cols) * tw + 8, (i // cols) * th + 6), it, fill=(20, 20, 20))
            p = ASSETS / "sheets" / f"{cid}_{name}.png"; p.parent.mkdir(parents=True, exist_ok=True); sheet.save(p); print("wrote", p)
