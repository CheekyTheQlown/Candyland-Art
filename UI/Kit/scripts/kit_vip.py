# The VIP game pass icon (2026-12-22, PenguinoDolphino: "just one simple one that is a VIP for people who want to support our studio.
# they can get a cool title, name color, and pet"; the pet: the Royal Gummy Bear). No words (UI-STYLE): the crowned gold gummy bear
# on a royal purple badge with gold rays and sparkles. Roblox shows pass icons in a circle, so everything sits inside one.
# Needs gimp_ui_kit.py, howto_1.py's helpers (star_pts too) and kit_howto.py's part above "build everything" (save, asset).
#   Icons/UI_VIP_Pass.png: 512 x 512 (uploaded with the game pass, not a UIAssets sheet)

def E(x, y, rx, ry):  # an oval by its centre (the kit's "ell" takes the top-left corner and the size)
    return ("ell", x - rx, y - ry, 2 * rx, 2 * ry)


def vip_icon():
    cx, cy = 256, 262
    sticker("Badge", [(("circ", cx, cy, 236), "Purple"), (("circ", cx, cy, 200), "#7A3FD1")], border=0, outline=10)
    rays = []
    for k in range(12):
        a = 2 * math.pi * k / 12
        b = a + 0.13
        rays.append((("poly", [cx, cy, cx + math.cos(a) * 196, cy + math.sin(a) * 196, cx + math.cos(b) * 196, cy + math.sin(b) * 196]), "#8F55E0"))
    sticker("Rays", rays, border=0, outline=0)
    gold, light = "Gold", "#FFE07A"
    bear = [(("circ", cx - 92, cy - 70, 44), gold), (("circ", cx + 92, cy - 70, 44), gold),
            (("circ", cx - 92, cy - 70, 22), light), (("circ", cx + 92, cy - 70, 22), light),
            (("circ", cx, cy + 10, 130), gold),
            (E(cx - 70, cy - 70, 54, 30), "White", 60.0),
            (E(cx, cy + 50, 64, 46), light)]
    face = [(E(cx - 46, cy - 6, 22, 30), "Outline"), (E(cx + 46, cy - 6, 22, 30), "Outline"),
            (("circ", cx - 40, cy - 14, 8), "White"), (("circ", cx + 52, cy - 14, 8), "White"),
            (E(cx, cy + 34, 22, 15), "Outline"),
            (E(cx - 84, cy + 36, 22, 13), "#FF9EC4"), (E(cx + 84, cy + 36, 22, 13), "#FF9EC4")]
    pts, ro, ri = [], 34, 24
    for k in range(9):
        a = math.radians(20 + 140 * k / 8)
        pts += [cx + math.cos(a) * ro, cy + 50 + math.sin(a) * ro]
    for k in range(9):
        a = math.radians(160 - 140 * k / 8)
        pts += [cx + math.cos(a) * ri, cy + 58 + math.sin(a) * ri * 0.8]
    face.append((("poly", pts), "Outline"))
    crown = [(("poly", [cx - 92, cy - 96, cx + 92, cy - 96, cx + 104, cy - 186, cx + 52, cy - 136, cx, cy - 206,
                        cx - 52, cy - 136, cx - 104, cy - 186]), gold),
             (("rr", cx - 96, cy - 112, 192, 30, 10), "#FFC21A"),
             (("circ", cx, cy - 98, 15), "Red"), (("circ", cx - 56, cy - 98, 10), "Blue"), (("circ", cx + 56, cy - 98, 10), "Mint"),
             (("circ", cx - 104, cy - 190, 12), "White"), (("circ", cx, cy - 210, 13), "White"), (("circ", cx + 104, cy - 190, 12), "White")]
    sticker("Bear", bear + face, border=10, outline=8)
    sticker("Crown", crown, border=8, outline=8)
    sparkles = []
    for x, y, r in [(92, 120, 26), (420, 140, 20), (430, 360, 24), (84, 380, 18)]:
        sparkles.append((("poly", star_pts(x, y, r, r * 0.32, n=4, rot=0)), "White"))
    sticker("Sparkles", sparkles, border=0, outline=5)

asset("UI_VIP_Pass", 512, 512, "Icons", vip_icon)
print("saved UI_VIP_Pass")
