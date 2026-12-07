# The how-to pictures for the other five minigames (UI_Minigame_<Landmark>), same layout as Jellybean:
# 1024 x 1024: steps 1-3 as 512 x 512 scenes (top-left, top-right, bottom-left); the minigame's round
# picture in the 256 cell at (512, 512). (The game uses only those four; the other cells stay empty.)
# Needs loaded first: gimp_ui_kit.py, candy_number (candy_digits.py, function part), the helpers of
# Mockups/scripts/howto_1.py (pawn, star_pts, lollipop, arrow, ...) and kit_howto.py's defs (save,
# asset, scene_window, cable, hook). Run: build_more(["Marshmallow", ...]) or build_more().

# ---------------- shared bits ----------------
def no_badge(n, cx, cy, r=44):
    sticker(n, [(("circ", cx, cy, r), "Red")], border=6, outline=6)
    k = r / 44.0
    shape_fill(n + " X", [("poly", arrow_poly(cx - 22 * k, cy - 22 * k, cx + 22 * k, cy + 22 * k, 14 * k, 7 * k, 1)),
                          ("poly", arrow_poly(cx + 22 * k, cy - 22 * k, cx - 22 * k, cy + 22 * k, 14 * k, 7 * k, 1))], "White")

def ok_badge(n, cx, cy, r=44):
    sticker(n, [(("circ", cx, cy, r), "Green")], border=6, outline=6)
    check_mark(n + " tick", cx, cy, r * 1.1)

def player(n, cx, by, s=3.0, c="PieceRed"):
    """Your piece (a pawn sticker) standing on y = by."""
    sticker(n, [(sh, c) for sh, _ in pawn(cx, by - 21 * s, s, c)], border=int(4 * s ** 0.5), outline=4)

def speed_lines(n, x, y, gap=36, n_lines=3, length=80):
    for i in range(n_lines):
        shape_fill("%s %d" % (n, i), [("rr", x + i * 14, y + i * gap, length - i * 14, 12, 6)], "Icing")

def sparkle(n, cx, cy, r, c="Icing"):
    sticker(n, [(("poly", star_pts(cx, cy, r, r * 0.3, n=4, rot=0)), c)], border=0, outline=4)

def picture_disc(n, x, y, c):
    sticker(n, [(("circ", x + 128, y + 128, 110), c)], border=12, outline=7)

def sea_window(n, x, y, S=512, sea="#6FD3E8", deep="#3FA9C8"):
    win = layer(n + " window")
    sel(("rr", x, y, S, S, 40)); grad(win, "#FFE3F0", "#E6F6FF", x, y, x, y + S * 0.5); none()
    sea_l = layer(n + " sea")
    sel(("rr", x, y + S * 0.58, S, S * 0.42, 40)); sel(("rect", x, y + S * 0.58, S, 50), "add")
    grad(sea_l, sea, deep, x, y + S * 0.58, x, y + S); none()
    for i in range(3):
        wx = x + 40 + i * 160
        shape_fill("%s wave %d" % (n, i), [("rr", wx, y + S * 0.58 + 30 + (i % 2) * 40, 90, 10, 5)], "Icing", 80)
    rl = layer(n + " rim"); sel(("rr", x + 3, y + 3, S - 6, S - 6, 38)); stroke(rl, "Icing", 7); none()

# ---------------- Marshmallow Munch ----------------
def mm_marshmallow(n, cx, by, w, bite=False):
    """A puffy marshmallow (white pillow) standing on y = by; bite = a bite out of its top right."""
    h = w * 0.8
    bites = [(cx + w * 0.42, by - h * 0.92, w * 0.2), (cx + w * 0.26, by - h * 1.02, w * 0.14), (cx + w * 0.5, by - h * 0.7, w * 0.13)] if bite else []
    def shape_sel():
        sel(("rr", cx - w / 2, by - h, w, h, w * 0.3)); sel(("ell", cx - w / 2, by - h - w * 0.12, w, w * 0.3), "add")
        for bx, byy, r in bites:
            img.select_ellipse(Gimp.ChannelOps.SUBTRACT, bx - r, byy - r, 2 * r, 2 * r)
    for nm, c, g in [(" border", "Icing", 11), (" outline", "Outline", 5)]:
        l = layer(n + nm); shape_sel(); Gimp.Selection.grow(img, g); fill(l, c); none()
    l = layer(n + " body"); shape_sel(); fill(l, "White"); none()
    shape_fill(n + " top", [("ell", cx - w * 0.44, by - h - w * 0.08, w * 0.7, w * 0.2)], "#FFF8FB")
    shape_fill(n + " shine", [("rr", cx - w * 0.3, by - h + w * 0.1, w * 0.18, h * 0.5, w * 0.09)], "#FFE3F0")

def mm_tractor(n, cx, by, s=1.0):
    sticker(n, [
        (("rr", cx - 90 * s, by - 120 * s, 120 * s, 80 * s, 14 * s), "Red"),        # body
        (("rr", cx - 40 * s, by - 190 * s, 80 * s, 80 * s, 12 * s), "Red"),        # cab
        (("rr", cx - 28 * s, by - 178 * s, 56 * s, 46 * s, 8 * s), "#CFF3E6"),     # window
        (("rr", cx - 110 * s, by - 160 * s, 14 * s, 50 * s, 6 * s), "Outline"),    # chimney
        (("circ", cx + 10 * s, by - 50 * s, 50 * s), "Outline"),                    # big back wheel
        (("circ", cx + 10 * s, by - 50 * s, 22 * s), "Gold"),
        (("circ", cx - 70 * s, by - 30 * s, 30 * s), "Outline"),                    # front wheel
        (("circ", cx - 70 * s, by - 30 * s, 12 * s), "Gold"),
    ], border=6, outline=4)

def mm_bin(n, x, by, w):
    h = w * 0.55
    sticker(n, [(("rr", x, by - h, w, h, 10), "Mint"), (("circ", x + w * 0.25, by + 2, 14), "Outline"), (("circ", x + w * 0.75, by + 2, 14), "Outline")],
            border=5, outline=4)
    for i, mx in enumerate([x + w * 0.22, x + w * 0.5, x + w * 0.78]):
        sticker("%s marshmallow %d" % (n, i), [(("rr", mx - 26, by - h - 30, 52, 44, 14), "White")], border=0, outline=4)

def mm_chicken(n, cx, by, s=1.0):
    sticker(n, [
        (("ell", cx - 70 * s, by - 120 * s, 140 * s, 110 * s), "White"),            # body
        (("circ", cx - 70 * s, by - 140 * s, 40 * s), "White"),                     # head
        (("poly", [cx - 140 * s, by - 146 * s, cx - 106 * s, by - 160 * s, cx - 106 * s, by - 132 * s]), "Gold"),   # beak
        (("poly", [cx - 92 * s, by - 178 * s, cx - 80 * s, by - 206 * s, cx - 66 * s, by - 186 * s, cx - 52 * s, by - 204 * s, cx - 46 * s, by - 172 * s]), "Red"),  # comb
        (("poly", [cx + 60 * s, by - 110 * s, cx + 100 * s, by - 150 * s, cx + 92 * s, by - 90 * s]), "White"),  # tail
        (("rr", cx - 20 * s, by - 14 * s, 10 * s, 18 * s, 4 * s), "Gold"), (("rr", cx + 14 * s, by - 14 * s, 10 * s, 18 * s, 4 * s), "Gold"),
    ], border=6, outline=4)
    shape_fill(n + " eye", [("circ", cx - 78 * s, by - 146 * s, 7 * s)], "Outline")
    shape_fill(n + " angry brow", [("poly", arrow_poly(cx - 96 * s, by - 166 * s, cx - 62 * s, by - 154 * s, 8 * s, 4 * s, 1))], "Outline")

def marshmallow_sheet():
    # 1) run alongside the tractor's bins (the tractor drives left, pulling the bin)
    x, y = 0, 0
    scene_window("Step 1", x, y)
    shape_fill("Step 1 hitch", [("rr", x + 190, y + 320, 80, 12, 6)], "Outline")
    mm_tractor("Step 1 tractor", x + 140, y + 360, 0.8)
    mm_bin("Step 1 bin", x + 250, y + 360, 230)
    player("Step 1 you", x + 360, y + 470, 3.0)
    speed_lines("Step 1 run lines", x + 420, y + 392, gap=26, length=70)
    arrow("Step 1 run arrow", x + 280, y + 440, x + 100, y + 440, t=22, hw=30, hl=36, border=7)
    # 2) take a bite, then tap fast to chew
    x, y = 512, 0
    scene_window("Step 2", x, y)
    mm_marshmallow("Step 2 marshmallow", x + 200, y + 420, 230, bite=True)
    tx, ty = x + 400, y + 200
    for i, (a, l) in enumerate([(-2.4, 46), (-1.6, 52), (-0.8, 46)]):
        ex, ey = tx + math.cos(a) * 64, ty + math.sin(a) * 64
        shape_fill("Step 2 tap line %d" % i, [("poly", arrow_poly(ex, ey, ex + math.cos(a) * l, ey + math.sin(a) * l, 12, 6, 1))], "Gold")
    sticker("Step 2 finger", [(("rr", tx - 22, ty - 20, 44, 120, 22), "#FFD9B8"), (("rr", tx - 26, ty + 60, 90, 90, 30), "#FFD9B8")], border=6, outline=5)
    candy_number("Step 2 times", "x5", x + 400, y + 430, 96, "Gold")
    # 3) dodge the tractor and the angry chickens
    x, y = 0, 512
    scene_window("Step 3", x, y)
    mm_chicken("Step 3 chicken", x + 330, y + 440, 1.3)
    player("Step 3 you", x + 110, y + 450, 2.8)
    arrow("Step 3 dodge arrow", x + 140, y + 300, x + 60, y + 200, t=20, hw=28, hl=34, border=7)
    speed_lines("Step 3 charge lines", x + 420, y + 340, gap=30, length=70)
    no_badge("Step 3 no", x + 420, y + 120)
    # picture: a marshmallow
    x, y = 512, 512
    picture_disc("Picture", x, y, "Pink")
    mm_marshmallow("Picture marshmallow", x + 128, y + 190, 130)

# ---------------- Cocoa Scoop Dash ----------------
def scoop(n, cx, cy, r, c="#7A4426"):
    sticker(n, [(("circ", cx, cy, r), c), (("ell", cx - r * 1.05, cy + r * 0.35, r * 2.1, r * 0.6), c),
                (("ell", cx - r * 0.55, cy - r * 0.6, r * 0.6, r * 0.35), "White", 45.0)], border=5, outline=4)

def cocoa_sheet():
    # 1) stand on a shadow to catch the falling scoop
    x, y = 0, 0
    scene_window("Step 1", x, y)
    shape_fill("Step 1 shadow", [("ell", x + 170, y + 430, 180, 50)], "Outline", 45)
    player("Step 1 you", x + 260, y + 450, 3.0)
    scoop("Step 1 scoop", x + 260, y + 120, 62)
    arrow("Step 1 fall arrow", x + 400, y + 90, x + 400, y + 300, t=22, hw=30, hl=36, border=7)
    for i in range(3):
        shape_fill("Step 1 fall line %d" % i, [("rr", x + 200 + i * 44, y + 200, 10, 50 + (i % 2) * 30, 5)], "Icing")
    # 2) cross the bridge: chocolate balls knock scoops off
    x, y = 512, 0
    win = layer("Step 2 window"); sel(("rr", x, y, 512, 512, 40)); grad(win, "#FFE3F0", "#E6F6FF", x, y, x, y + 300); none()
    river = layer("Step 2 river"); sel(("rr", x, y + 330, 512, 182, 40)); sel(("rect", x, y + 330, 512, 50), "add")
    grad(river, "#8A4A28", "#5A2E18", x, y + 330, x, y + 512); none()
    for i in range(3):
        shape_fill("Step 2 foam %d" % i, [("rr", x + 50 + i * 150, y + 420 + (i % 2) * 40, 80, 12, 6)], "Icing", 80)
    sticker("Step 2 bridge", [(("rr", x + 10, y + 300, 492, 36, 10), "Wafer")], border=5, outline=4)
    for i in range(8):
        shape_fill("Step 2 plank line %d" % i, [("rect", x + 60 + i * 56, y + 302, 5, 32)], shade("Wafer")["Deep"])
    player("Step 2 you", x + 330, y + 300, 2.6)
    scoop("Step 2 carried scoop", x + 330, y + 120, 36)
    scoop("Step 2 knocked scoop", x + 450, y + 160, 30)
    sticker("Step 2 ball", [(("circ", x + 120, y + 250, 48), "Choc"), (("ell", x + 92, y + 222, 30, 16), "White", 40.0)], border=6, outline=4)
    speed_lines("Step 2 roll lines", x + 20, y + 214, gap=22, length=50)
    arrow("Step 2 roll arrow", x + 180, y + 250, x + 270, y + 250, t=18, hw=26, hl=30, border=6)
    rl = layer("Step 2 rim"); sel(("rr", x + 3, y + 3, 506, 506, 38)); stroke(rl, "Icing", 7); none()
    # 3) drop your scoops in the bowl: most scoops wins
    x, y = 0, 512
    scene_window("Step 3", x, y)
    for i, (sx, sy, r) in enumerate([(x + 180, y + 300, 54), (x + 290, y + 290, 58), (x + 236, y + 230, 54)]):
        scoop("Step 3 scoop %d" % i, sx, sy, r)
    sticker("Step 3 bowl", [(("poly", [x + 90, y + 320, x + 422, y + 320, x + 380, y + 440, x + 132, y + 440]), "Pink"),
                            (("rr", x + 80, y + 306, 352, 30, 14), "Pink")], border=6, outline=5)
    shape_fill("Step 3 bowl shine", [("rr", x + 120, y + 346, 120, 14, 7)], "White", 55)
    sticker("Step 3 crown", [(("poly", [x + 186, y + 150, x + 196, y + 80, x + 226, y + 120, x + 256, y + 60, x + 286, y + 120, x + 316, y + 80, x + 326, y + 150]), "Gold")], border=6, outline=4)
    # picture: a scoop in a bowl
    x, y = 512, 512
    picture_disc("Picture", x, y, "Mint")
    scoop("Picture scoop", x + 128, y + 108, 54)
    sticker("Picture bowl", [(("poly", [x + 50, y + 140, x + 206, y + 140, x + 180, y + 200, x + 76, y + 200]), "Pink")], border=5, outline=4)

# ---------------- Donut Jelly Roulette ----------------
def donut(n, cx, cy, r, icing="Pink", jelly=False):
    shapes = [(("circ", cx, cy, r), "Wafer"), (("circ", cx, cy, r * 0.86), icing)]
    if not jelly:
        shapes.append((("circ", cx, cy, r * 0.3), "#CFF3E6"))
    sticker(n, shapes, border=6, outline=5)
    if not jelly:
        for i, (a, c) in enumerate([(0.3, "Blue"), (1.4, "Gold"), (2.5, "Mint"), (3.6, "Purple"), (4.7, "Icing"), (5.6, "Blue")]):
            px, py = cx + math.cos(a) * r * 0.58, cy + math.sin(a) * r * 0.58
            shape_fill("%s sprinkle %d" % (n, i), [("poly", arrow_poly(px - 8, py - 4, px + 8, py + 4, 8, 4, 1))], c)
    else:
        shape_fill(n + " jelly", [("ell", cx - r * 0.3, cy - r * 0.2, r * 0.6, r * 0.4)], "Red")

def splat(n, cx, cy, r):
    pts = []
    for i in range(16):
        rr = r if i % 2 == 0 else r * 0.62
        a = i * math.pi / 8
        pts += [cx + math.cos(a) * rr, cy + math.sin(a) * rr]
    sticker(n, [(("poly", pts), "Red"), (("circ", cx + r * 1.1, cy - r * 0.5, r * 0.18), "Red"), (("circ", cx - r * 1.05, cy + r * 0.6, r * 0.14), "Red")], border=0, outline=4)

def box(n, cx, by, w, open_=False):
    h = w * 0.55
    sticker(n, [(("rr", cx - w / 2, by - h, w, h, 10), "Pink"), (("rr", cx - w / 2 - 6, by - h - (34 if open_ else 18), w + 12, 22, 8), "Icing")],
            border=5, outline=4)
    shape_fill(n + " stripe", [("rect", cx - w / 2, by - h * 0.55, w, h * 0.18)], "Icing", 80)

def donut_sheet():
    # 1) on your turn, run to any worker and open their box
    x, y = 0, 0
    scene_window("Step 1", x, y)
    player("Step 1 you", x + 110, y + 460, 2.8)
    speed_lines("Step 1 run lines", x + 20, y + 360, gap=26, length=50)
    arrow("Step 1 run arrow", x + 170, y + 400, x + 300, y + 400, t=20, hw=28, hl=34, border=7)
    player("Step 1 worker", x + 400, y + 460, 3.2, "Icing")
    box("Step 1 box", x + 400, y + 300, 150, open_=True)
    sparkle("Step 1 sparkle", x + 470, y + 150, 22, "Gold")
    # 2) glazed = safe, jelly = splat
    x, y = 512, 0
    scene_window("Step 2", x, y)
    donut("Step 2 glazed", x + 140, y + 230, 96)
    ok_badge("Step 2 safe", x + 140, y + 400, 46)
    splat("Step 2 splat", x + 370, y + 230, 96)
    donut("Step 2 jelly", x + 370, y + 230, 76, icing="#FFD9B8", jelly=True)
    no_badge("Step 2 out", x + 370, y + 400, 46)
    # 3) more jelly every round: last one standing wins
    x, y = 0, 512
    scene_window("Step 3", x, y)
    player("Step 3 winner", x + 256, y + 440, 3.4)
    sticker("Step 3 crown", [(("poly", [x + 206, y + 250, x + 216, y + 190, x + 238, y + 226, x + 256, y + 176, x + 274, y + 226, x + 296, y + 190, x + 306, y + 250]), "Gold")], border=6, outline=4)
    for i, (sx, sy) in enumerate([(x + 90, y + 420), (x + 420, y + 420), (x + 100, y + 160), (x + 410, y + 150)]):
        splat("Step 3 splat %d" % i, sx, sy, 40)
    # picture: a sprinkled donut
    x, y = 512, 512
    picture_disc("Picture", x, y, "Blue")
    donut("Picture donut", x + 128, y + 128, 80)

# ---------------- Taffy Tower Fling ----------------
def fish(n, cx, cy, s=1.0, c="Red", rot=0.0):
    """A candy fish facing right (rot in radians turns the tail-to-nose line)."""
    def p(dx, dy):
        ca, sa = math.cos(rot), math.sin(rot)
        return [cx + (dx * ca - dy * sa) * s, cy + (dx * sa + dy * ca) * s]
    body = []
    for i in range(20):
        a = i * math.pi / 10
        body += p(math.cos(a) * 60, math.sin(a) * 30)
    tail = p(-50, 0) + p(-92, -30) + p(-82, 0) + p(-92, 30)
    sticker(n, [(("poly", body), c), (("poly", tail), c)], border=6, outline=4)
    ex, ey = p(32, -8)
    shape_fill(n + " eye", [("circ", ex, ey, 6 * s)], "Outline")
    sx, sy = p(-6, -16)
    shape_fill(n + " shine", [("ell", sx - 18 * s, sy - 5 * s, 36 * s, 10 * s)], "White", 55)

def cloud(n, cx, cy, s=1.0, c="#FFB8DC"):
    sticker(n, [(("circ", cx - 40 * s, cy, 34 * s), c), (("circ", cx, cy - 18 * s, 44 * s), c), (("circ", cx + 44 * s, cy, 32 * s), c),
                (("rr", cx - 74 * s, cy, 150 * s, 34 * s, 17 * s), c)], border=5, outline=4)

def taffy_sheet():
    # 1) let go in the green zone for a full-power fling
    x, y = 0, 0
    scene_window("Step 1", x, y)
    fish("Step 1 fish", x + 256, y + 170, 1.5, rot=-0.35)
    arrow("Step 1 fling arrow", x + 330, y + 160, x + 450, y + 80, t=20, hw=28, hl=34, border=7)
    bx, bw, by_, bh = x + 56, 400, y + 340, 60
    sticker("Step 1 bar", [(("rr", bx, by_, bw, bh, 30), "Icing")], border=0, outline=6)
    shape_fill("Step 1 bar green", [("rr", bx + 250, by_ + 6, 90, bh - 12, 12)], "Green")
    shape_fill("Step 1 bar pink", [("rr", bx + 8, by_ + 6, 240, bh - 12, 24)], "#FFB8DC")
    sticker("Step 1 marker", [(("poly", [bx + 296, by_ - 6, bx + 276, by_ - 44, bx + 316, by_ - 44]), "Gold"), (("rr", bx + 290, by_ - 6, 12, bh + 12, 6), "Gold")], border=4, outline=4)
    ok_badge("Step 1 ok", x + 400, y + 450, 36)
    # 2) pink clouds bounce you, dodge the black licorice, grab Pixy Sticks
    x, y = 512, 0
    scene_window("Step 2", x, y)
    cloud("Step 2 cloud", x + 130, y + 400, 1.1)
    arrow("Step 2 bounce arrow", x + 130, y + 330, x + 170, y + 210, t=18, hw=26, hl=30, border=6)
    fish("Step 2 fish", x + 200, y + 150, 0.9, rot=-0.5)
    sticker("Step 2 licorice", [(("poly", arrow_poly(x + 330, y + 300, x + 470, y + 420, 34, 17, 1)), "Outline")], border=6, outline=3)
    for i in range(4):
        px, py = x + 350 + i * 32, y + 318 + i * 28
        shape_fill("Step 2 licorice ridge %d" % i, [("poly", arrow_poly(px - 10, py + 12, px + 10, py - 12, 6, 3, 1))], "#5A4A52")
    no_badge("Step 2 no licorice", x + 440, y + 300, 30)
    sticker("Step 2 pixy stick", [(("poly", arrow_poly(x + 340, y + 170, x + 470, y + 60, 30, 15, 1)), "Purple")], border=6, outline=4)
    for i in range(3):
        px, py = x + 360 + i * 36, y + 153 - i * 31
        shape_fill("Step 2 stick stripe %d" % i, [("poly", arrow_poly(px - 10, py - 12, px + 10, py + 12, 8, 4, 1))], "Icing")
    sparkle("Step 2 sparkle", x + 440, y + 200, 22, "Gold")
    # 3) fly again and again: your best flight counts
    x, y = 0, 512
    sea_window("Step 3", x, y, sea="#FFD9EC", deep="#FFB8DC")
    for i, d in enumerate([170, 300, 430]):
        sticker("Step 3 flag pole %d" % i, [(("rr", x + d - 4, y + 250, 8, 80, 4), "Outline")], border=0, outline=2)
    sticker("Step 3 best flag", [(("poly", [x + 434, y + 250, x + 500, y + 272, x + 434, y + 294]), "Gold")], border=4, outline=4)
    for i, (d, c) in enumerate([(170, "Icing"), (300, "Icing")]):
        sticker("Step 3 flag %d" % i, [(("poly", [x + d + 4, y + 250, x + d + 50, y + 266, x + d + 4, y + 282]), c)], border=0, outline=3)
    dots = [(x + 60 + t * 38, y + 360 - math.sin(t / 10.0 * math.pi) * 230) for t in range(11)]
    for i, (px, py) in enumerate(dots[:-1]):
        shape_fill("Step 3 path %d" % i, [("circ", px, py, 7)], "Icing")
    fish("Step 3 fish", dots[-1][0] - 10, dots[-1][1] - 20, 0.8, rot=0.6)
    sticker("Step 3 star", [(("poly", star_pts(x + 420, y + 130, 50, 22)), "Gold")], border=6, outline=4)
    # picture: a candy fish
    x, y = 512, 512
    picture_disc("Picture", x, y, "Mint")
    fish("Picture fish", x + 140, y + 128, 1.2)

# ---------------- Caramel Cove Copters ----------------
def copter(n, cx, cy, s=1.0, c="Pink"):
    sticker(n, [
        (("rr", cx - 120 * s, cy - 6 * s, 240 * s, 12 * s, 6 * s), "Outline"),           # rotor
        (("rr", cx - 6 * s, cy, 12 * s, 26 * s, 4 * s), "Outline"),                       # mast
        (("ell", cx - 70 * s, cy + 20 * s, 140 * s, 90 * s), c),                          # body
        (("poly", [cx + 50 * s, cy + 50 * s, cx + 140 * s, cy + 54 * s, cx + 140 * s, cy + 72 * s, cx + 50 * s, cy + 84 * s]), c),  # tail
        (("rr", cx + 126 * s, cy + 34 * s, 14 * s, 44 * s, 6 * s), "Outline"),
        (("ell", cx - 54 * s, cy + 34 * s, 60 * s, 44 * s), "#CFF3E6"),                   # window
        (("rr", cx - 60 * s, cy + 114 * s, 120 * s, 10 * s, 5 * s), "Outline"),          # skid
    ], border=6, outline=4)

def coin(n, cx, cy, r):
    sticker(n, [(("circ", cx, cy, r), "Gold"), (("circ", cx, cy, r * 0.68), shade("Gold")["Light"])], border=5, outline=4)

def bag(n, cx, by, w):
    sticker(n, [(("ell", cx - w / 2, by - w * 0.9, w, w * 0.9), "#C8A070"), (("rr", cx - w * 0.2, by - w * 1.05, w * 0.4, w * 0.22, 8), "#C8A070")], border=5, outline=4)
    coin(n + " coin", cx, by - w * 0.45, w * 0.18)

def chest(n, cx, by, w):
    h = w * 0.7
    sticker(n, [(("rr", cx - w / 2, by - h, w, h, 10), "Wafer"), (("rr", cx - w / 2, by - h - w * 0.2, w, w * 0.3, w * 0.15), shade("Wafer")["Deep"]),
                (("rr", cx - w * 0.08, by - h - 4, w * 0.16, w * 0.22, 4), "Gold")], border=5, outline=4)

def caramel_sheet():
    # 1) drop early: the hook only grabs at the bottom
    x, y = 0, 0
    sea_window("Step 1", x, y, sea="#E8B46A", deep="#B97A3A")
    copter("Step 1 copter", x + 180, y + 50, 0.9)
    cable("Step 1 cable", x + 180, y + 160, y + 380)
    hook("Step 1 hook", x + 180, y + 404, 1.3, "Gold")
    chest("Step 1 chest", x + 180, y + 492, 110)
    arrow("Step 1 drop arrow", x + 360, y + 160, x + 360, y + 420, t=22, hw=30, hl=36, border=7)
    sparkle("Step 1 grab sparkle", x + 260, y + 420, 20)
    # 2) coins +1, bags +3, chests +5
    x, y = 512, 0
    scene_window("Step 2", x, y)
    coin("Step 2 coin", x + 96, y + 300, 52)
    bag("Step 2 bag", x + 256, y + 350, 110)
    chest("Step 2 chest", x + 416, y + 350, 130)
    for i, (cx, s) in enumerate([(x + 96, "+1"), (x + 256, "+3"), (x + 416, "+5")]):
        candy_number("Step 2 points %d" % i, s, cx, y + 430, 84, "Gold")
    # 3) fly out of the red rings: cannonballs stun you
    x, y = 0, 512
    sea_window("Step 3", x, y, sea="#E8B46A", deep="#B97A3A")
    ring = layer("Step 3 red ring"); sel(("ell", x + 70, y + 360, 280, 90)); sel(("ell", x + 92, y + 372, 236, 66), "sub")
    fill(ring, "Red"); none()
    sticker("Step 3 cannonball", [(("circ", x + 210, y + 230, 40), "Outline"), (("ell", x + 186, y + 206, 24, 12), "White", 40.0)], border=6, outline=3)
    for i in range(3):
        shape_fill("Step 3 fall line %d" % i, [("rr", x + 180 + i * 30, y + 120 + (i % 2) * 20, 10, 60, 5)], "Icing")
    copter("Step 3 copter", x + 380, y + 120, 0.7)
    arrow("Step 3 fly away arrow", x + 290, y + 260, x + 440, y + 260, t=20, hw=28, hl=34, border=7)
    # picture: a candy copter
    x, y = 512, 512
    picture_disc("Picture", x, y, "Gold")
    copter("Picture copter", x + 120, y + 70, 0.75)

# ---------------- build ----------------
SHEETS = {"Marshmallow": marshmallow_sheet, "Cocoa": cocoa_sheet, "Donut": donut_sheet, "Taffy": taffy_sheet, "Caramel": caramel_sheet}

def build_more(names=None):
    for name in names or list(SHEETS):
        asset("UI_Minigame_" + name, 1024, 1024, "Minigames", SHEETS[name])
        print("saved UI_Minigame_" + name)
