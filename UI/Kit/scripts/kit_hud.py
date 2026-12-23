# The board HUD's pieces (Mockup_BoardHUD), drawn at 2x the size they're shown at.
# Needs gimp_ui_kit.py loaded, and kit_howto.py's part above "build everything" (save, asset, cell).
#   UI_Icons_HUD (Icons/): 1024 x 1024, 256-px cells (names in UIAssets.HudIcon):
#     row 0: the 2 x 2 menu buttons (hard candy + sticker): Unlocks (pink gift), Achievements (gold
#            cupcake), View (blue eye), Options (purple: a candy machine gear, 2026-12-22)
#     row 1: Lollipop, Star, TurnArrow (mint, points left), Badge (gold coin, the number goes on top)
#     row 2: Gumball (the machine, for the big action), Sparkle (white: tint it), Home (back to the
#            lobby), Lock
#     row 3: Skateboard (mint button: the VIP gingerbread skateboard, 2026-12-22)
#   UI_Card_Ring (Kit/): 256 x 256, a pink ring that sits on a UI_Card_Cookie (your own row); 9-slice.

def scaled(shapes, k, ox, oy):
    """Mockup shapes drawn around (0, 0) -> scaled by k and moved to (ox, oy)."""
    out = []
    for s in shapes:
        sh, c = s[0], s[1]
        kind = sh[0]
        if kind == "circ":
            n = ("circ", ox + sh[1] * k, oy + sh[2] * k, sh[3] * k)
        elif kind in ("rect", "ell"):
            n = (kind, ox + sh[1] * k, oy + sh[2] * k, sh[3] * k, sh[4] * k)
        elif kind == "rr":
            n = ("rr", ox + sh[1] * k, oy + sh[2] * k, sh[3] * k, sh[4] * k, sh[5] * k)
        elif kind == "poly":
            pts = sh[1]
            n = ("poly", [ox + v * k if i % 2 == 0 else oy + v * k for i, v in enumerate(pts)])
        out.append((n,) + tuple(s[1:]))
    return out

# ---------- the mockup's stickers, around (0, 0), at 1x ----------
GIFT = [
    (("rr", -30, -6, 60, 38, 8), "Blue"),
    (("rr", -35, -20, 70, 18, 7), "#7FC4FF"),
    (("rect", -7, -20, 14, 52), "Gold"),
    (("ell", -28, -38, 26, 20), "Gold"),
    (("ell", 2, -38, 26, 20), "Gold"),
    (("circ", 0, -26, 7), "#D99A00"),
]
CUPCAKE = [
    (("poly", [-26, 0, 26, 0, 18, 32, -18, 32]), "Pink"),
    (("rect", -9, 2, 5, 28), "#FF8CC4"),
    (("rect", 5, 2, 5, 28), "#FF8CC4"),
    (("ell", -32, -20, 64, 28), "Icing"),
    (("ell", -22, -36, 44, 26), "Icing"),
    (("circ", 2, -40, 9), "Red"),
    (("circ", -12, -12, 3), "Blue"),
    (("circ", 12, -8, 3), "Green"),
    (("circ", 2, -24, 3), "Gold"),
    (("circ", -2, -44, 3), "White"),
]
def gear_shapes():
    """Options: a machine gear made of hard candy (2026-12-22, PenguinoDolphino: the cookie didn't read as
    options; "more industrial but keeping the candy theme"): 8 square teeth, a peppermint swirl, a bolt hole."""
    out = []
    for i in range(8):  # the teeth: trapezoids, wide at the rim
        a = i * math.pi / 4
        c, s_ = math.cos(a), math.sin(a)
        pts = []
        for r, half in ((22, 9.5), (40, 7.0), (40, -7.0), (22, -9.5)):
            pts += [c * r - s_ * half, s_ * r + c * half]
        out.append((("poly", pts), "#E9E4F2"))
    out.append((("circ", 0, 0, 31), "#E9E4F2"))             # the gear's body (white sugar)
    for i in range(0, 16, 2):                                # peppermint: 8 thin red wedges
        a0, a1 = i * math.pi / 8, (i + 1) * math.pi / 8
        pts = [0, 0]
        for k in range(5):
            a = a0 + (a1 - a0) * k / 4
            pts += [math.cos(a) * 25, math.sin(a) * 25]
        out.append((("poly", pts), "Red"))
    out += [
        (("circ", 0, 0, 12), "#BFB6D3"),                     # the hub
        (("circ", 0, 0, 7), "#5B2E8C"),                      # the bolt hole
        (("ell", -24, -30, 22, 11), "White", 70.0),          # shine
    ]
    return out
EYE = [
    (("ell", -34, -20, 68, 40), "Icing"),
    (("circ", 0, 0, 15), "#3C78EB"),
    (("circ", 0, 0, 7), "Outline"),
    (("circ", 5, -5, 3.5), "White"),
]
LOLLIPOP = [
    (("rr", -5, 14, 10, 34, 5), "Icing"),
    (("circ", 0, 0, 26), "Pink"),
    (("circ", 0, 0, 19), "Icing"),
    (("circ", 0, 0, 13), "Pink"),
    (("circ", 0, 0, 6), "Icing"),
    (("ell", -16, -20, 14, 9), "White", 70.0),
]
BALLS = [(-18, -14, "Red"), (6, -22, "Blue"), (20, -2, "Gold"), (-6, 2, "Green"), (-24, 8, "Purple"), (12, 16, "Pink"), (-8, 20, "Mint")]
GUMBALL = [
    (("rr", -34, 30, 68, 40, 12), "Red"),
    (("rr", -40, 62, 80, 14, 7), "#AA2F46"),
    (("circ", 0, -2, 46), "#E8F6FF"),
] + [(("circ", dx, -2 + dy, 11), c) for dx, dy, c in BALLS] + [
    (("rr", -10, 42, 20, 16, 4), "Outline"),
    (("circ", 3, 50, 5), "Gold"),
    (("ell", -30, -40, 30, 16), "White", 80.0),
    (("circ", 0, -52, 9), "Red"),
]

def skateboard_shapes():
    """The VIP gingerbread skateboard (2026-12-22, PenguinoDolphino: "Add gingerbread skateboard that allows the player to
    fly everywhere"; part of VIP): a tilted gingerbread deck with icing squiggles and peppermint wheels."""
    tilt = -0.42
    c, s_ = math.cos(tilt), math.sin(tilt)
    def rot(pts):
        out = []
        for i in range(0, len(pts), 2):
            x, y = pts[i], pts[i + 1]
            out += [x * c - y * s_, x * s_ + y * c]
        return out
    def deck(hw, hh):  # a stadium (rounded ends) as a polygon, centred on (0, 0)
        pts, cx = [], hw - hh
        for k in range(13):  # right end, top to bottom
            a = -math.pi / 2 + k * math.pi / 12
            pts += [cx + math.cos(a) * hh, math.sin(a) * hh]
        for k in range(13):  # left end, bottom to top
            a = math.pi / 2 + k * math.pi / 12
            pts += [-cx + math.cos(a) * hh, math.sin(a) * hh]
        return pts
    out = []
    for wx in (-26, 26):                                       # the wheels (under the deck)
        x, y = rot([wx, 16])
        out.append((("circ", x, y, 11), "Red"))
        out.append((("circ", x, y, 5.5), "White"))
    out.append((("poly", rot(deck(48, 14))), "#B86A2C"))        # gingerbread edge (darker)
    out.append((("poly", rot([p if i % 2 == 0 else p - 3 for i, p in enumerate(deck(44, 10))])), "#D98A45"))  # the top
    for k in range(5):                                         # icing squiggle along the deck
        x0 = -34 + k * 15
        out.append((("poly", rot([x0, -6, x0 + 8, 2, x0 + 15, -6, x0 + 15, -2, x0 + 8, 6, x0, -2])), "Icing"))
    for wx in (-38, 38):                                       # gumdrop studs at the ends
        x, y = rot([wx, -1])
        out.append((("circ", x, y, 4), "Pink"))
    sx, sy = rot([-20, -8])
    out.append((("ell", sx - 14, sy - 3, 28, 6), "White", 60.0))  # shine
    return out

def hud_button(nm, x, y, token, shapes, k=2.0, dy=-12):
    candy(nm, x + 16, y + 16, 224, 224, 60, token, rim=8)
    sticker(nm + " icon", scaled(shapes, k, x + 128, y + 128 + dy), border=12, outline=7)

def hud_sheet():
    x, y = cell(0); hud_button("Button Unlocks", x, y, "Pink", GIFT)
    x, y = cell(1); hud_button("Button Achievements", x, y, "Gold", CUPCAKE, dy=-4)
    x, y = cell(2); hud_button("Button View", x, y, "Blue", EYE, k=2.2)
    x, y = cell(3); hud_button("Button Options", x, y, "Purple", gear_shapes(), k=1.95, dy=-8)
    x, y = cell(4); sticker("Lollipop", scaled(LOLLIPOP, 2.9, x + 128, y + 95), border=14, outline=9)
    x, y = cell(5)
    sticker("Star", [(("poly", star_pts(x + 128, y + 134, 112, 50)), "Gold"),
                     (("ell", x + 84, y + 70, 60, 26), "White", 55.0)], border=12, outline=9)
    x, y = cell(6)
    sticker("Turn arrow", [(("poly", [x + 36, y + 128, x + 214, y + 28, x + 214, y + 228]), "Mint"),
                           (("poly", [x + 92, y + 112, x + 196, y + 58, x + 196, y + 82]), "White", 50.0)], border=12, outline=9)
    x, y = cell(7)
    sticker("Badge", [(("circ", x + 128, y + 128, 104), "Gold"), (("ell", x + 70, y + 46, 116, 44), "White", 45.0)], border=12, outline=9)
    x, y = cell(8); sticker("Gumball machine", scaled(GUMBALL, 1.6, x + 128, y + 116), border=14, outline=8)
    x, y = cell(9)
    sticker("Sparkle", [(("poly", star_pts(x + 128, y + 128, 100, 28, n=4, rot=0)), "White")], border=0, outline=8)
    x, y = cell(10)
    sticker("Home", [(("rr", x + 50, y + 112, 156, 118, 18), "Cookie"),
                     (("poly", [x + 20, y + 130, x + 128, y + 28, x + 236, y + 130]), "Pink"),
                     (("rr", x + 106, y + 160, 44, 70, 12), "Choc"),
                     (("circ", x + 82, y + 150, 14), "Icing"), (("circ", x + 174, y + 150, 14), "Icing")], border=12, outline=8)
    x, y = cell(12); hud_button("Button Skateboard", x, y, "Mint", skateboard_shapes(), k=1.55, dy=-10)
    x, y = cell(11)
    sticker("Lock", [(("rr", x + 70, y + 36, 116, 140, 58), "#BFC4CC"), (("rr", x + 94, y + 60, 68, 120, 34), "Icing"),
                     (("rr", x + 44, y + 112, 168, 120, 26), "Gold"), (("circ", x + 128, y + 160, 16), "Outline"),
                     (("rr", x + 121, y + 166, 14, 36, 6), "Outline")], border=12, outline=8)

def card_ring():
    rl = layer("Ring")
    sel(("rr", 10, 10, 236, 236, 34)); sel(("rr", 22, 22, 212, 212, 26), "sub"); fill(rl, "Pink"); none()
    ol = layer("Ring outline"); sel(("rr", 10, 10, 236, 236, 34)); stroke(ol, "Outline", 3); none()

for nm, w, h, folder, fn in [
    ("UI_Icons_HUD", 1024, 1024, "Icons", hud_sheet),
    ("UI_Card_Ring", 256, 256, "Kit", card_ring),
]:
    asset(nm, w, h, folder, fn)
    print("saved", nm)
