# make_badges.py: the Roblox badge icons (512 x 512 PNG, Roblox shows them as a circle). 2026-12-22, Gumdrop.
# Each badge: a striped candy ring (its color) around the achievement's own sticker from UI/Icons/UI_Icons_Achievements.png
# (256-px cells, 4 a row, order = UIAssets.Achievement), and "Welcome" uses the store icon's scene. No words.
# Run: uv run --no-project --with pillow python -I UI/Badges/make_badges.py
import math, os
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(os.path.dirname(HERE))
SHEET = os.path.join(ART, "UI", "Icons", "UI_Icons_Achievements.png")
ORDER = ["ach_first_game", "ach_regular", "ach_veteran", "ach_first_win", "ach_champion", "ach_legend", "ach_shortcuts",
         "ach_sticky", "ach_pictures", "ach_full_week", "ach_shopper", "ach_mg_first", "ach_mg_fan", "ach_mg_master", "ach_fair_tourist"]
# badge file name: (picture source, ring color, stripe color, inner color)
BADGES = {
    "Badge_Welcome": ("store", "#FF4FA3", "#FFFFFF", None),
    "Badge_FirstSteps": ("ach_first_game", "#3FA9FF", "#FFFFFF", "#D8F0FF"),
    "Badge_FirstMinigame": ("ach_mg_first", "#3DE0C0", "#FFFFFF", "#D6FFF6"),
    "Badge_SweetVictory": ("ach_first_win", "#FFC21A", "#FFFFFF", "#FFF3C4"),
    "Badge_CandyChampion": ("ach_champion", "#9B5CFF", "#FFD23F", "#EFE2FF"),
}
S = 512


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def badge(src, ring, stripe, inner):
    big = S * 2
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = big / 2
    # striped candy ring: wedges of two colors, then a cut-out
    n = 24
    for i in range(n):
        a0, a1 = i * 360 / n, (i + 1) * 360 / n
        d.pieslice((0, 0, big - 1, big - 1), a0 + 8, a1 + 8, fill=hexrgb(ring if i % 2 == 0 else stripe) + (255,))
    rin = big * 0.40
    if src == "store":
        pic = Image.open(os.path.join(ART, "Store", "StoreIcon_1024_final.png")).convert("RGBA")
        box = int(c - rin), int(c - rin), int(c + rin), int(c + rin)
        pic = pic.crop((112, 40, 912, 840)).resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS)
        mask = Image.new("L", pic.size, 0)
        ImageDraw.Draw(mask).ellipse((0, 0, pic.size[0] - 1, pic.size[1] - 1), fill=255)
        img.paste(pic, box[:2], mask)
    else:
        d.ellipse((c - rin, c - rin, c + rin, c + rin), fill=hexrgb(inner) + (255,))
        sheet = Image.open(SHEET).convert("RGBA")
        k = ORDER.index(src)
        cell = sheet.crop(((k % 4) * 256, (k // 4) * 256, (k % 4) * 256 + 256, (k // 4) * 256 + 256))
        size = int(rin * 1.55)
        cell = cell.resize((size, size), Image.LANCZOS)
        img.alpha_composite(cell, (int(c - size / 2), int(c - size / 2)))
    # glossy shine on the ring and a thin dark outline
    d.ellipse((2, 2, big - 3, big - 3), outline=(90, 40, 60, 255), width=10)
    d.ellipse((c - rin, c - rin, c + rin, c + rin), outline=(90, 40, 60, 255), width=8)
    shine = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(shine).arc((40, 40, big - 40, big - 40), 200, 290, fill=(255, 255, 255, 150), width=36)
    img.alpha_composite(shine.filter(ImageFilter.GaussianBlur(6)))
    return img.resize((S, S), Image.LANCZOS)


for name, (src, ring, stripe, inner) in BADGES.items():
    badge(src, ring, stripe, inner).save(os.path.join(HERE, name + ".png"))
    print("saved", name)
