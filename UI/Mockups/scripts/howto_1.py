# Mockup 3: minigame how-to card (Jellybean Crane Catch), over the real fly-over screenshot.
# Needs gimp_ui_kit.py and candy_number (candy_digits.py, function part) loaded first.
BG = r'C:/Users/Thursday/AppData/Local/Temp/claude/s/512996862322/scratchpad/howto_bg.jpg'
OUT = r'C:/Users/Thursday/Documents/Projects/Candyland-Art/UI/Mockups/Mockup_HowTo'

# ---------------- little helpers (same as the HUD / unlocks mockups) ----------------
def pawn(cx, cy, s=1.0, c="Icing"):
    return [
        (("circ", cx, cy - 14 * s, 10 * s), c),
        (("poly", [cx - 9 * s, cy - 5 * s, cx + 9 * s, cy - 5 * s, cx + 15 * s, cy + 13 * s, cx - 15 * s, cy + 13 * s]), c),
        (("rr", cx - 19 * s, cy + 11 * s, 38 * s, 10 * s, 5 * s), c),
    ]

def star_pts(cx, cy, r_out, r_in, n=5, rot=-math.pi / 2):
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / n
        pts += [cx + math.cos(a) * r, cy + math.sin(a) * r]
    return pts

def lollipop(n, cx, cy, s=1.0):
    sticker(n, [
        (("rr", cx - 4 * s, cy + 10 * s, 8 * s, 26 * s, 4 * s), "Icing"),
        (("circ", cx, cy, 20 * s), "Pink"), (("circ", cx, cy, 14 * s), "Icing"), (("circ", cx, cy, 9 * s), "Pink"), (("circ", cx, cy, 4 * s), "Icing"),
    ], border=int(5 * s ** 0.5), outline=3)

def check_mark(n, cx, cy, r, c="White"):
    shape_fill(n, [("poly", [cx - r * .5, cy, cx - r * .2, cy - r * .3, cx - r * .05, cy + r * .05, cx + r * .4, cy - r * .5,
                             cx + r * .6, cy - r * .2, cx - r * .05, cy + r * .5])], c)

def arrow_poly(x0, y0, x1, y1, t, hw, hl):
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    bx, by = x1 - ux * hl, y1 - uy * hl
    p = [(x0 + nx * t / 2, y0 + ny * t / 2), (bx + nx * t / 2, by + ny * t / 2), (bx + nx * hw, by + ny * hw), (x1, y1),
         (bx - nx * hw, by - ny * hw), (bx - nx * t / 2, by - ny * t / 2), (x0 - nx * t / 2, y0 - ny * t / 2)]
    return [v for xy in p for v in xy]

def arrow(n, x0, y0, x1, y1, c="Mint", t=16, hw=22, hl=26, border=5):
    sticker(n, [(("poly", arrow_poly(x0, y0, x1, y1, t, hw, hl)), c)], border=border, outline=3)

def double_arrow(n, x0, x1, y, c="Mint", t=14, hw=20, hl=24):
    m = (x0 + x1) / 2
    sticker(n, [(("poly", arrow_poly(m, y, x1, y, t, hw, hl)), c), (("poly", arrow_poly(m + 1, y, x0, y, t, hw, hl)), c)], border=5, outline=3)

def carriage(n, cx, by, w, bean):
    """Side view of a jelly-bean carriage standing on y = by."""
    s = w / 200.0
    sticker(n, [
        (("circ", cx - 60 * s, by - 14 * s, 14 * s), "Red"), (("circ", cx + 60 * s, by - 14 * s, 14 * s), "Red"),
        (("rr", cx - 100 * s, by - 34 * s, 200 * s, 16 * s, 6 * s), "Outline"),
        (("ell", cx - 86 * s, by - 112 * s, 172 * s, 84 * s), bean),
        (("ell", cx - 56 * s, by - 104 * s, 70 * s, 22 * s), "White", 55.0),
        (("circ", cx - 60 * s, by - 14 * s, 5 * s), "Gold"), (("circ", cx + 60 * s, by - 14 * s, 5 * s), "Gold"),
    ], border=6, outline=3)

def hook(n, cx, cy, s=1.0, c="Pink"):
    """The crane hook (pink = yours): a candy cap with gold claws, centre at cx, cy."""
    sticker(n, [
        (("poly", [cx - 34 * s, cy - 4 * s, cx - 22 * s, cy + 26 * s, cx - 14 * s, cy + 26 * s, cx - 20 * s, cy - 4 * s]), "Gold"),
        (("poly", [cx + 34 * s, cy - 4 * s, cx + 22 * s, cy + 26 * s, cx + 14 * s, cy + 26 * s, cx + 20 * s, cy - 4 * s]), "Gold"),
        (("rr", cx - 38 * s, cy - 18 * s, 76 * s, 22 * s, 10 * s), c),
        (("rr", cx - 26 * s, cy - 14 * s, 30 * s, 6 * s, 3 * s), "White", 55.0),
        (("circ", cx, cy - 22 * s, 7 * s), "Gold"),
    ], border=5, outline=3)

def cable(n, cx, y0, y1):
    shape_fill(n, [("rr", cx - 3, y0, 6, y1 - y0, 3)], "Outline")

def arm(n, x0, x1, y):
    """The crane's lattice arm (gold), seen from the side."""
    sticker(n, [(("rr", x0, y - 10, x1 - x0, 20, 6), "Gold")], border=5, outline=3)
    l = layer(n + " lattice", 70); none()
    x = x0 + 6
    while x < x1 - 14:
        img.select_polygon(Gimp.ChannelOps.ADD, [x, y + 7, x + 4, y + 7, x + 16, y - 7, x + 12, y - 7])
        x += 18
    fill(l, shade("Gold")["Deep"]); none()

def scene_panel(n, x, y, w, h, digit):
    """A cookie step card with a sky + grass window and its candy step number."""
    shape_fill(n + " card", [("rr", x, y + 7, w, h, 26)], "Wafer")
    shape_fill(n + " card body", [("rr", x, y, w, h, 26)], "Cookie")
    win = layer(n + " window")
    sel(("rr", x + 16, y + 16, w - 32, h - 32, 18))
    grad(win, "#FFE3F0", "#CFF3E6", x, y + 16, x, y + h * 0.62); none()
    shape_fill(n + " grass", [("rr", x + 16, y + h * 0.62, w - 32, h * 0.38 - 16, 18), ("rect", x + 16, y + h * 0.62, w - 32, 30)], "#A9E8CF")
    rl = layer(n + " window rim"); sel(("rr", x + 16, y + 16, w - 32, h - 32, 18)); stroke(rl, "Icing", 4); none()
    sticker(n + " number badge", [(("circ", x + 18, y + 18, 34), "Icing")], border=0, outline=4)
    candy_number(n + " number", digit, x + 18, y + 20, 58, "Pink", on_light=True)

def track(n, x0, x1, y):
    shape_fill(n, [("rr", x0, y - 5, x1 - x0, 10, 4)], "#8A5A44")

# ---------------- background ----------------
img = start()
bg = Gimp.file_load_layer(Gimp.RunMode.NONINTERACTIVE, img, Gio.File.new_for_path(BG))
img.insert_layer(bg, None, 0)
bg.set_name('Game: the fly-over behind the card (screenshot, not part of the UI)')
bg.scale(1920, int(1920 * bg.get_height() / bg.get_width()), False)
bg.set_offsets(0, -520)
shape_fill("Dim behind the card", [("rect", 0, 0, 1920, 1080)], "Outline", 35)

WX, WY, WW, WH = 330, 196, 1260, 724
CX = WX + WW / 2

# ---------------- card ----------------
group("Card")
frosting_panel("Card", WX, WY, WW, WH, r=40)
end_group()

# ---------------- banner: the minigame's picture + name ----------------
group("Banner: minigame picture + name")
bx, by, bw, bh = CX - 380, WY - 52, 760, 104
pink = shade("Pink")
for side in (-1, 1):
    tx = bx - 60 if side < 0 else bx + bw - 30
    shape_fill("Ribbon tail %d" % side, [("poly", [tx, by + 28, tx + 90, by + 28, tx + 90, by + bh + 14, tx, by + bh + 14,
                                                    tx + (30 if side < 0 else 60), by + 28 + (bh - 14) / 2])], pink["Deep"])
candy("Ribbon", bx, by, bw, bh, 30, "Pink", rim=6)
# the minigame's picture (UI_Minigame_Jellybean): the crane hook holding a jelly bean
px_, py_ = bx + 70, by + bh / 2 - 4
sticker("Minigame picture", [
    (("circ", px_, py_, 66), "Blue"),
    (("ell", px_ - 40, py_ - 6, 80, 50), "Green"),
    (("ell", px_ - 26, py_ + 2, 30, 12), "White", 55.0),
], border=8, outline=4)
hook("Minigame picture hook", px_, py_ - 26, 0.75)
text("Minigame name (live text)", "Jellybean Crane Catch", bx + 150, by + bh / 2 - 6, 50, "White", "Outline", 5)
end_group()

# ---------------- the three steps ----------------
group("Steps: three pictures")
PW, PH, PY = 340, 330, WY + 96
GAP = (WW - 80 - 3 * PW) / 2
PX = [WX + 40 + i * (PW + GAP) for i in range(3)]

# 1) your hook sweeps over the rails by itself
x, y = PX[0], PY
scene_panel("Step 1", x, y, PW, PH, "1")
arm("Step 1 arm", x + 30, x + PW - 30, y + 66)
cable("Step 1 cable", x + PW / 2, y + 70, y + 132)
for i, rx in enumerate([x + 80, x + PW / 2, x + PW - 80]):
    track("Step 1 rail %d" % i, rx - 34, rx + 34, y + PH - 52)
carriage("Step 1 carriage", x + PW / 2, y + PH - 56, 120, "#FF8AC8")
hook("Step 1 hook", x + PW / 2, y + 150, 0.95)
double_arrow("Step 1 sweep arrows", x + 52, x + PW - 52, y + 196)

# 2) drop it on a carriage to grab it (purple ones go boom)
x = PX[1]
scene_panel("Step 2", x, y, PW, PH, "2")
arm("Step 2 arm", x + 30, x + PW - 30, y + 66)
cable("Step 2 cable", x + PW / 2, y + 70, y + 168)
track("Step 2 rail", x + 50, x + PW - 50, y + PH - 52)
carriage("Step 2 carriage", x + PW / 2, y + PH - 56, 190, "Green")
hook("Step 2 hook", x + PW / 2, y + 186, 0.95)
arrow("Step 2 drop arrow", x + 82, y + 100, x + 82, y + 190, t=14, hw=20, hl=24)
for i, (sx, sy, r) in enumerate([(x + PW / 2 - 64, y + 178, 11), (x + PW / 2 + 66, y + 170, 13), (x + PW / 2 + 54, y + 206, 8)]):
    sticker("Step 2 grab sparkle %d" % i, [(("poly", star_pts(sx, sy, r, r * 0.3, n=4, rot=0)), "Icing")], border=0, outline=3)
# warning badge: purple pop rocks = don't
wx, wy = x + PW - 30, y + 28
sticker("Step 2 pop rocks badge", [(("circ", wx, wy, 44), "Icing")], border=0, outline=4)
sticker("Step 2 pop rocks bean", [(("ell", wx - 28, wy - 18, 56, 36), "Purple"), (("ell", wx - 18, wy - 12, 22, 8), "White", 60.0)], border=0, outline=3)
for i, (sx, sy, r) in enumerate([(wx - 26, wy - 24, 9), (wx + 24, wy - 20, 7)]):
    sticker("Step 2 pop rocks sparkle %d" % i, [(("poly", star_pts(sx, sy, r, r * 0.3, n=4, rot=0)), "#FF78E6")], border=0, outline=2)
sticker("Step 2 pop rocks no", [(("circ", wx + 30, wy + 28, 20), "Red")], border=3, outline=3)
shape_fill("Step 2 pop rocks no X", [("poly", arrow_poly(wx + 20, wy + 18, wx + 40, wy + 38, 6, 3, 1)),
                                       ("poly", arrow_poly(wx + 40, wy + 18, wx + 20, wy + 38, 6, 3, 1))], "White")

# 3) it drives off on your track: +1 lollipop
x = PX[2]
scene_panel("Step 3", x, y, PW, PH, "3")
track("Step 3 your track", x + 30, x + PW - 30, y + PH - 52)
for i, sy in enumerate([y + PH - 120, y + PH - 96, y + PH - 72]):
    shape_fill("Step 3 speed line %d" % i, [("rr", x + 36 + i * 8, sy, 46 - i * 8, 7, 3)], "Icing")
carriage("Step 3 carriage", x + PW / 2 + 30, y + PH - 56, 170, "Green")
lollipop("Step 3 lollipop", x + PW / 2 - 44, y + 112, 1.9)
candy_number("Step 3 plus one", "+1", x + PW / 2 + 58, y + 112, 84, "Gold")

# candy arrows between the steps
for i in range(2):
    ax = PX[i] + PW + GAP / 2
    arrow("Arrow %d" % (i + 1), ax - 28, PY + PH / 2, ax + 30, PY + PH / 2, c="Pink", t=18, hw=26, hl=30)
end_group()

# ---------------- controls (for the device you're using) ----------------
group("Controls: your device (PC shown)")
cy = PY + PH + 72
shape_fill("Controls strip", [("rr", CX - 330, cy - 50, 660, 100, 50)], "Cookie")
rl = layer("Controls strip rim"); sel(("rr", CX - 330, cy - 50, 660, 100, 50)); stroke(rl, "Icing", 4); none()
# mouse, left button pressed
mx = CX - 230
sticker("Mouse", [(("rr", mx - 30, cy - 40, 60, 80, 30), "Icing"), (("poly", [mx - 30, cy - 10, mx - 30, cy - 18, mx - 24, cy - 32, mx - 12, cy - 39, mx - 2, cy - 40, mx - 2, cy - 10]), "Pink"),
                  (("rr", mx - 2, cy - 40, 4, 30, 2), "Outline")], border=5, outline=4)
sticker("Mouse click sparkle", [(("poly", star_pts(mx - 44, cy - 42, 13, 4, n=4, rot=0)), "Gold")], border=0, outline=3)
# a dot between the two choices
shape_fill("Controls or-dot", [("circ", CX - 160, cy, 7)], "InkSoft")
# the Space key: a wide candy key with the space symbol
kx = CX - 50
candy("Space key", kx - 85, cy - 38, 170, 76, 20, "Mint", rim=4)
shape_fill("Space key symbol", [("rect", kx - 38, cy + 2, 76, 7), ("rect", kx - 38, cy - 12, 7, 18), ("rect", kx + 31, cy - 12, 7, 18)], "Outline")
arrow("Controls arrow", CX + 60, cy, CX + 140, cy, c="Pink", t=16, hw=22, hl=26)
# the action: the hook drops
hx = CX + 230
hook("Controls action hook", hx, cy - 8, 0.8)
arrow("Controls action drop", hx + 50, cy - 34, hx + 50, cy + 30, t=10, hw=15, hl=18, border=4)
end_group()

# ---------------- ready row: players, Got it, the time limit ----------------
group("Ready: players + Got it + time limit")
ry = WY + WH - 92
SEATS = [("Red", "PieceRed", True), ("Blue", "PieceBlue", True), ("Green", "PieceGreen", False), ("Yellow", "PieceYellow", False)]
for i, (nm, col, ready) in enumerate(SEATS):
    sx = WX + 110 + i * 100
    c = COL[col] if ready else "#CDBFAE"
    sticker("Player %s" % nm, [(("circ", sx, ry, 36), c)] + [(s[0], s[1] if ready else "#F3ECE2") for s in pawn(sx, ry + 2, 1.15)], border=6, outline=4)
    if ready:
        sticker("Player %s ready" % nm, [(("circ", sx + 28, ry - 28, 16), "Green")], border=3, outline=3)
        check_mark("Player %s ready mark" % nm, sx + 28, ry - 28, 16)
    else:
        for k in range(3):
            shape_fill("Player %s waiting dot %d" % (nm, k), [("circ", sx - 12 + k * 12, ry + 52, 4)], "InkSoft")
# Got it: green candy with a big check
gw, gh = 300, 118
gx, gy = WX + WW - gw - 56, ry - gh / 2 - 6
candy("Got it button", gx, gy, gw, gh, 40, "Green", rim=6)
sticker("Got it check", [(("poly", [gx + gw / 2 - 42, gy + 52, gx + gw / 2 - 18, gy + 30, gx + gw / 2 - 2, gy + 50, gx + gw / 2 + 36, gy + 6,
                                       gx + gw / 2 + 58, gy + 28, gx + gw / 2 - 2, gy + 92]), "White")], border=0, outline=5)
# the 12 s limit: a candy rope being eaten (same as the board's turn timer)
RX, RY, RFULL, RH = WX + 520, ry - 16, 380, 32
left = 0.55
REND = RX + RFULL * left
bites = [(REND + 8, RY + 3, 12), (REND + 1, RY + RH / 2, 10), (REND + 8, RY + RH - 3, 12)]
def rope_sel(op="set"):
    sel(("rr", RX, RY, REND - RX + 8, RH, 10), op)
    for bx_, by_, br in bites:
        img.select_ellipse(Gimp.ChannelOps.SUBTRACT, bx_ - br, by_ - br, 2 * br, 2 * br)
ghost = layer("Rope eaten part (ghost)", 40); none()
for i in range(int((RX + RFULL - REND - 30) / 20)):
    img.select_ellipse(Gimp.ChannelOps.ADD, REND + 30 + i * 20, RY + RH / 2 - 4, 8, 8)
fill(ghost, "InkSoft"); none()
for nm, c, g in [("Rope border", "Icing", 8), ("Rope outline", "Outline", 4)]:
    l = layer(nm); rope_sel(); Gimp.Selection.grow(img, g); fill(l, c); none()
body = layer("Rope body"); rope_sel()
grad(body, shade("Pink")["Light"], shade("Pink")["Deep"], RX, RY, RX, RY + RH); none()
for nm, c, off in [("Rope stripes white", "Icing", 0), ("Rope stripes red", "Red", 14)]:
    l = layer(nm); none()
    x = RX - 40 + off
    while x < REND + 30:
        img.select_polygon(Gimp.ChannelOps.ADD, [x, RY + RH, x + 9, RY + RH, x + 29, RY, x + 20, RY])
        x += 28
    rope_sel("and"); fill(l, c); none()
fl = layer("Rope bite edge"); none()
for bx_, by_, br in bites:
    img.select_ellipse(Gimp.ChannelOps.ADD, bx_ - br - 5, by_ - br - 5, 2 * br + 10, 2 * br + 10)
rope_sel("and"); fill(fl, "#FFD0E6"); none()
sh = layer("Rope shine", 55); sel(("rr", RX + 10, RY + 5, REND - RX - 34, 7, 3)); fill(sh, "White"); none()
for i, (cx_, cy_, r_) in enumerate([(REND + 26, RY + 6, 4), (REND + 36, RY + 26, 3.5), (REND + 46, RY + 12, 3)]):
    sticker("Rope crumb %d" % i, [(("circ", cx_, cy_, r_), "Pink")], border=0, outline=2)
end_group()
flush()
print("how-to card drawn")

# ---------------- notes (numbered callouts for the review; hidden in the saved mockup) ----------------
notes = group("Notes (numbered callouts, hide for the clean mockup)")
CALLOUTS = [
    (1, bx + 70 - 70, by - 18),            # minigame picture + name
    (2, PX[0] + PW - 10, PY + 40),         # step pictures
    (3, PX[0] - 22, PY - 22),              # candy step numbers
    (4, PX[1] + PW + 26, PY - 10),         # pop rocks warning
    (5, CX - 360, cy),                     # controls for your device
    (6, WX + 60, ry - 54),                 # players ready
    (7, RX - 30, ry - 40),                 # time limit rope
    (8, gx + gw + 18, gy - 8),             # Got it
]
for n, x_, y_ in CALLOUTS:
    shape_fill("Note %d" % n, [("circ", x_, y_, 24)], "Outline")
    text("Note %d number" % n, str(n), x_, y_ - 2, 30, "Gold", None, anchor="center")
end_group()
flush()
print("notes drawn")
