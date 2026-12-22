"""add_title.py: puts the game's name, "Candy Islands", on the store icon (PenguinoDolphino 2026-12-22: "show Candy Islands on top
center of the icon. Large enough to be readable while scrolling").  The one place the "no words in art" rule is set aside: the
store icon's title, at the user's ask.

Run:  uv run --no-project --with pillow python -I add_title.py
Reads  StoreIcon_1024_final.png   (the scene without words, made by build_store_icon.py)
Writes StoreIcon_Title_1024.png and StoreIcon_512.png (the file to upload), plus title_check.png (how it reads at the sizes Roblox
       shows while scrolling: 150 and 100 px).
Font:  Fonts/Fredoka.ttf (Google Fonts, SIL Open Font License, Fonts/OFL.txt): the same rounded face as the game's buttons
       (Fredoka One), at its Bold weight.
TO CHANGE: LINES (the words and their size), COLORS (one candy color per letter, in turn), TOP (how far down the title starts).
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "Fonts", "Fredoka.ttf")

LINES = [("Candy", 205), ("Islands", 190)]  # (words, font px at 1024)
ARC = 0.0006          # how much each line bends (0 = straight)
TOP = 22              # px from the top at 1024
LINE_GAP = -28
COLORS = ["#FF3B5C", "#FFC21A", "#3FA9FF", "#5BD66B", "#B26BFF", "#FF7EB6", "#FF8A1F"]  # STYLE.md candy palette
WHITE_STROKE = 15
DARK_STROKE = 25
DARK = (74, 22, 66, 255)  # deep plum edge (reads on light and dark parts of the scene)


def font(size):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_name("Bold")
    except Exception:
        pass
    return f


def glyph(ch, f, fill, stroke, stroke_fill, pad):
    """One letter on its own transparent tile (so it can be tilted along the arc)."""
    l, t, r, b = f.getbbox(ch, stroke_width=stroke)
    w, h = r - l + 2 * pad, b - t + 2 * pad
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((pad - l, pad - t), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return img, (pad - l, pad - t)


def draw_line(canvas, text, size, y, color_start):
    f = font(size)
    W = canvas.width
    # letter positions along the line (with the font's own spacing)
    xs, total = [], f.getlength(text)
    for i in range(len(text)):
        xs.append(f.getlength(text[:i]))
    x0 = (W - total) / 2
    pad = DARK_STROKE + 30
    layers = {"shadow": [], "dark": [], "white": [], "fill": []}
    ci = color_start
    for i, ch in enumerate(text):
        cx = x0 + xs[i] + f.getlength(ch) / 2
        dx = cx - W / 2
        dy = ARC * dx * dx              # the ends dip down: a gentle smile-shaped arc
        angle = -math.degrees(math.atan(2 * ARC * dx))
        color = COLORS[ci % len(COLORS)]
        ci += 1
        for key, (fill, stroke, sfill) in {
            "shadow": (DARK, DARK_STROKE, DARK),
            "dark": (DARK, DARK_STROKE, DARK),
            "white": ("white", WHITE_STROKE, "white"),
            "fill": (color, 0, color),
        }.items():
            tile, origin = glyph(ch, f, fill, stroke, sfill, pad)
            rot = tile.rotate(angle, resample=Image.BICUBIC, expand=False)
            px = x0 + xs[i] - origin[0]
            py = y + dy - origin[1]
            if key == "shadow":
                px, py = px + 8, py + 14
            layers[key].append((rot, (int(round(px)), int(round(py)))))
    out = canvas
    for key in ("shadow", "dark", "white", "fill"):
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        for tile, pos in layers[key]:
            part = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            part.paste(tile, pos, tile)  # paste clips at the edges; then blend it into the layer
            layer.alpha_composite(part)
        if key == "shadow":
            a = layer.getchannel("A").point(lambda v: int(v * 0.45)).filter(ImageFilter.GaussianBlur(6))
            layer.putalpha(a)
        if key == "fill":
            # a soft shine on the top half of each letter (candy gloss)
            shine = Image.new("RGBA", canvas.size, (255, 255, 255, 0))
            g = ImageDraw.Draw(shine)
            top = int(y)
            h = int(size * 0.55)
            for k in range(h):
                g.line([(0, top + k), (W, top + k)], fill=(255, 255, 255, int(70 * (1 - k / h))))
            shine.putalpha(Image.composite(shine.getchannel("A"), Image.new("L", canvas.size, 0), layer.getchannel("A")))
            layer.alpha_composite(shine)
        out.alpha_composite(layer)
    return ci, f.getbbox(text)[3]


def main():
    src = Image.open(os.path.join(HERE, "StoreIcon_1024_final.png")).convert("RGBA")
    canvas = src.copy()
    y, ci = TOP, 0
    for text, size in LINES:
        ci, h = draw_line(canvas, text, size, y, ci)
        y += h + LINE_GAP
    canvas.convert("RGB").save(os.path.join(HERE, "StoreIcon_Title_1024.png"))
    small = canvas.resize((512, 512), Image.LANCZOS).convert("RGB")
    small.save(os.path.join(HERE, "StoreIcon_512.png"))
    # how it reads while scrolling
    check = Image.new("RGB", (512 + 150 + 100 + 60, 512), (40, 40, 48))
    check.paste(small, (0, 0))
    check.paste(canvas.resize((150, 150), Image.LANCZOS).convert("RGB"), (532, 20))
    check.paste(canvas.resize((100, 100), Image.LANCZOS).convert("RGB"), (702, 20))
    check.save(os.path.join(HERE, "title_check.png"))
    print("ok")


if __name__ == "__main__":
    main()
