# Mockup 2: Unlocks window (Pets tab). Needs gimp_ui_kit.py + candy_number (mock_v4) + star_pts/pawn loaded.
img = start()
bg = Gimp.file_load_layer(Gimp.RunMode.NONINTERACTIVE, img, Gio.File.new_for_path(r'C:/Users/Thursday/AppData/Local/Temp/claude/s/512996862322/scratchpad/board_bg.jpg'))
img.insert_layer(bg, None, 0)
bg.set_name('Game (screenshot, not part of the UI)')
bg.scale(int(1920 * 1080 / 1048), 1080, False)
bg.set_offsets(int((1920 - bg.get_width()) / 2), 0)
shape_fill("Dim behind the window", [("rect", 0, 0, 1920, 1080)], "Outline", 45)

GUMMY, MALLOW = "#EB2D46", "#FFFAF5"

# ---------------- pet stickers ----------------
def eyes(cx, cy, dx, r, s):
    return [(("circ", cx - dx * s, cy, r * s), "Outline"), (("circ", cx + dx * s, cy, r * s), "Outline"),
            (("circ", cx - dx * s + r * s * 0.35, cy - r * s * 0.35, r * s * 0.35), "White"),
            (("circ", cx + dx * s + r * s * 0.35, cy - r * s * 0.35, r * s * 0.35), "White")]

def pet_gummy_bear(n, cx, cy, s=1.0):
    sticker(n, [
        (("circ", cx - 30 * s, cy - 52 * s, 15 * s), GUMMY), (("circ", cx + 30 * s, cy - 52 * s, 15 * s), GUMMY),
        (("ell", cx - 40 * s, cy - 4 * s, 80 * s, 70 * s), GUMMY),
        (("circ", cx - 40 * s, cy + 18 * s, 13 * s), GUMMY), (("circ", cx + 40 * s, cy + 18 * s, 13 * s), GUMMY),
        (("circ", cx - 22 * s, cy + 62 * s, 14 * s), GUMMY), (("circ", cx + 22 * s, cy + 62 * s, 14 * s), GUMMY),
        (("circ", cx, cy - 30 * s, 36 * s), GUMMY),
        (("ell", cx - 16 * s, cy - 24 * s, 32 * s, 22 * s), "#FF8A9C"),
        (("ell", cx - 6 * s, cy - 22 * s, 12 * s, 8 * s), "Outline"),
    ] + eyes(cx, cy - 38 * s, 14, 5, s) + [
        (("ell", cx - 26 * s, cy - 58 * s, 22 * s, 12 * s), "White", 55.0),
        (("ell", cx - 24 * s, cy + 6 * s, 14 * s, 30 * s), "White", 35.0),
    ])

def pet_bunny(n, cx, cy, s=1.0):
    sticker(n, [
        (("ell", cx - 32 * s, cy - 112 * s, 24 * s, 66 * s), MALLOW), (("ell", cx + 8 * s, cy - 112 * s, 24 * s, 66 * s), MALLOW),
        (("ell", cx - 26 * s, cy - 104 * s, 12 * s, 48 * s), "#FFB3CF"), (("ell", cx + 14 * s, cy - 104 * s, 12 * s, 48 * s), "#FFB3CF"),
        (("ell", cx - 42 * s, cy - 2 * s, 84 * s, 72 * s), MALLOW),
        (("circ", cx + 40 * s, cy + 46 * s, 14 * s), MALLOW),
        (("circ", cx, cy - 30 * s, 36 * s), MALLOW),
        (("ell", cx - 30 * s, cy - 22 * s, 14 * s, 9 * s), "#FFB3CF"), (("ell", cx + 16 * s, cy - 22 * s, 14 * s, 9 * s), "#FFB3CF"),
        (("ell", cx - 4 * s, cy - 24 * s, 8 * s, 6 * s), "Pink"),
    ] + eyes(cx, cy - 36 * s, 13, 5, s))

def pet_chick(n, cx, cy, s=1.0):
    sticker(n, [
        (("poly", [cx, cy - 70 * s, cx + 56 * s, cy + 52 * s, cx - 56 * s, cy + 52 * s]), "Gold"),
        (("circ", cx, cy + 18 * s, 50 * s), "Gold"),
        (("poly", [cx, cy - 70 * s, cx + 38 * s, cy + 12 * s, cx - 38 * s, cy + 12 * s]), "#FF8A1F"),
        (("poly", [cx, cy - 70 * s, cx + 17 * s, cy - 34 * s, cx - 17 * s, cy - 34 * s]), "Icing"),
        (("poly", [cx - 10 * s, cy - 6 * s, cx + 10 * s, cy - 6 * s, cx, cy + 8 * s]), "#D99A00"),
        (("ell", cx + 22 * s, cy + 22 * s, 26 * s, 18 * s), "#FFD95C"),
        (("rr", cx - 24 * s, cy + 64 * s, 16 * s, 8 * s, 4 * s), "#FF8A1F"), (("rr", cx + 8 * s, cy + 64 * s, 16 * s, 8 * s, 4 * s), "#FF8A1F"),
    ] + eyes(cx, cy - 18 * s, 14, 5, s))

def pet_sheep(n, cx, cy, s=1.0):
    fluff = [(-40, 0), (-24, -26), (4, -34), (32, -24), (44, 4), (30, 30), (0, 38), (-30, 30)]
    sticker(n, [
        (("rr", cx - 28 * s, cy + 40 * s, 12 * s, 30 * s, 6 * s), "InkSoft"), (("rr", cx + 16 * s, cy + 40 * s, 12 * s, 30 * s, 6 * s), "InkSoft"),
    ] + [(("circ", cx + dx * s, cy + dy * s, 26 * s), "#FFB3D9") for dx, dy in fluff] + [
        (("circ", cx, cy, 36 * s), "#FFB3D9"),
        (("ell", cx - 50 * s, cy - 40 * s, 46 * s, 52 * s), "#F2D2A0"),
        (("ell", cx - 64 * s, cy - 38 * s, 20 * s, 12 * s), "#E8B46A"),
        (("circ", cx - 18 * s, cy - 50 * s, 12 * s), "#FFD6EB"), (("circ", cx - 36 * s, cy - 48 * s, 11 * s), "#FFD6EB"),
        (("ell", cx - 36 * s, cy - 12 * s, 8 * s, 5 * s), "InkSoft"),
    ] + eyes(cx - 27 * s, cy - 22 * s, 9, 4, s) + [
        (("circ", cx + 10 * s, cy - 12 * s, 14 * s), "White", 40.0),
    ])

def pet_pup(n, cx, cy, s=1.0):
    C, D, L = "#7B4A2A", "#4A2412", "#C68A5A"
    sticker(n, [
        (("ell", cx - 40 * s, cy - 4 * s, 80 * s, 68 * s), C),
        (("circ", cx - 22 * s, cy + 60 * s, 13 * s), C), (("circ", cx + 22 * s, cy + 60 * s, 13 * s), C),
        (("circ", cx + 40 * s, cy + 6 * s, 10 * s), C),
        (("circ", cx, cy - 30 * s, 38 * s), C),
        (("ell", cx - 52 * s, cy - 56 * s, 26 * s, 50 * s), D), (("ell", cx + 26 * s, cy - 56 * s, 26 * s, 50 * s), D),
        (("ell", cx - 20 * s, cy - 26 * s, 40 * s, 28 * s), L),
        (("ell", cx - 9 * s, cy - 26 * s, 18 * s, 11 * s), "Outline"),
        (("ell", cx - 6 * s, cy - 50 * s, 20 * s, 10 * s), "#FFE3C2", 55.0),
    ] + eyes(cx, cy - 40 * s, 15, 5, s))

def pet_cat(n, cx, cy, s=1.0):
    G, L = "#5FD86A", "#B4F5A8"
    sticker(n, [
        (("rr", cx + 30 * s, cy - 10 * s, 14 * s, 60 * s, 7 * s), G),
        (("ell", cx - 40 * s, cy - 2 * s, 80 * s, 70 * s), G),
        (("ell", cx - 20 * s, cy + 56 * s, 14 * s, 24 * s), G),
        (("poly", [cx - 36 * s, cy - 76 * s, cx - 8 * s, cy - 58 * s, cx - 36 * s, cy - 40 * s]), G),
        (("poly", [cx + 36 * s, cy - 76 * s, cx + 8 * s, cy - 58 * s, cx + 36 * s, cy - 40 * s]), G),
        (("circ", cx, cy - 30 * s, 37 * s), G),
        (("poly", [cx - 5 * s, cy - 24 * s, cx + 5 * s, cy - 24 * s, cx, cy - 18 * s]), "Pink"),
        (("ell", cx - 24 * s, cy - 60 * s, 24 * s, 12 * s), L, 70.0),
        (("ell", cx - 26 * s, cy + 8 * s, 14 * s, 28 * s), L, 45.0),
    ] + eyes(cx, cy - 36 * s, 15, 5.5, s))

PETS = [  # name, draw, state, price
    ("Gummy Bear", pet_gummy_bear, "equipped", 200),
    ("Marshmallow Bunny", pet_bunny, "owned", 250),
    ("Candy Corn Chick", pet_chick, "buy", 300),
    ("Cotton Candy Sheep", pet_sheep, "buy", 400),
    ("Chocolate Pup", pet_pup, "poor", 500),
    ("Ooze Gummy Cat", pet_cat, "poor", 600),
]
LOLLIPOPS = 450
SELECTED = 2

def lollipop(n, cx, cy, s=1.0):
    sticker(n, [
        (("rr", cx - 4 * s, cy + 10 * s, 8 * s, 26 * s, 4 * s), "Icing"),
        (("circ", cx, cy, 20 * s), "Pink"), (("circ", cx, cy, 14 * s), "Icing"), (("circ", cx, cy, 9 * s), "Pink"), (("circ", cx, cy, 4 * s), "Icing"),
    ], border=5, outline=3)

def check_sticker(n, cx, cy, r=26):
    sticker(n, [(("circ", cx, cy, r), "Green")], border=5, outline=3)
    shape_fill(n + " mark", [("poly", [cx - r * .5, cy, cx - r * .2, cy - r * .3, cx - r * .05, cy + r * .05, cx + r * .4, cy - r * .5,
                                         cx + r * .6, cy - r * .2, cx - r * .05, cy + r * .5])], "White")

# ---------------- window ----------------
WX, WY, WW, WH = 330, 214, 1260, 744
TABS = [("Name effects", False), ("Titles", False), ("Board pieces", False), ("Pets", True), ("Trails", False)]
TW, TH, TG = 132, 104, 14
tab_x = [WX + 48 + i * (TW + TG) for i in range(len(TABS))]

def tab_icon(i, cx, cy):
    if i == 0:   # name effects: a rainbow name tag
        sticker("Tab icon name effects", [
            (("rr", cx - 40, cy - 18, 80, 36, 18), "Purple"),
            (("rr", cx - 30, cy - 8, 18, 16, 8), "Gold"), (("rr", cx - 9, cy - 8, 18, 16, 8), "Mint"), (("rr", cx + 12, cy - 8, 18, 16, 8), "Pink")])
        sticker("Tab icon sparkle", [(("poly", star_pts(cx + 34, cy - 22, 14, 4, n=4, rot=0)), "Gold")], border=3, outline=2)
    elif i == 1:  # titles: a ribbon banner
        sticker("Tab icon titles", [
            (("poly", [cx - 46, cy - 6, cx - 30, cy - 6, cx - 30, cy + 22, cx - 46, cy + 22, cx - 38, cy + 8]), "#C9306F"),
            (("poly", [cx + 46, cy - 6, cx + 30, cy - 6, cx + 30, cy + 22, cx + 46, cy + 22, cx + 38, cy + 8]), "#C9306F"),
            (("rr", cx - 34, cy - 18, 68, 30, 8), "Pink"),
            (("rr", cx - 22, cy - 6, 44, 6, 3), "#FFC7E0")])
    elif i == 2:  # board pieces: a pawn
        sticker("Tab icon pieces", [(sh, "Blue") for sh, _ in pawn(cx, cy + 2, 1.7)])
    elif i == 3:  # pets: a paw
        sticker("Tab icon pets", [(("ell", cx - 20, cy - 4, 40, 32), "Choc")] +
                [(("circ", cx + dx, cy + dy, 9), "Choc") for dx, dy in [(-24, -14), (-9, -28), (9, -28), (24, -14)]])
    else:         # trails: a candy swirl comet
        sticker("Tab icon trails", [
            (("poly", [cx - 46, cy + 18, cx + 6, cy - 6, cx + 6, cy + 10]), "Mint"),
            (("poly", [cx - 40, cy + 30, cx + 4, cy + 6, cx + 8, cy + 16]), "#BFF7E8"),
            (("circ", cx + 16, cy + 2, 20), "Pink"), (("circ", cx + 16, cy + 2, 12), "Icing"), (("circ", cx + 16, cy + 2, 5), "Pink")])

group("Window")
# unselected tabs sit behind the window
for i, (nm, on) in enumerate(TABS):
    if not on:
        frosting_panel("Tab %s" % nm, tab_x[i], WY - TH + 30, TW, TH + 10, r=24, base="Wafer", body="Cookie")
        tab_icon(i, tab_x[i] + TW / 2, WY - TH / 2 + 22)
frosting_panel("Window panel", WX, WY, WW, WH, r=36)
# selected tab: raised, joined to the window
i = [k for k, t in enumerate(TABS) if t[1]][0]
sx = tab_x[i]
shape_fill("Tab selected", [("rr", sx, WY - TH - 6, TW, TH + 40, 26)], "Frosting")
rl = layer("Tab selected rim"); sel(("rr", sx, WY - TH - 6, TW, TH + 40, 26)); img.select_rectangle(Gimp.ChannelOps.SUBTRACT, sx - 10, WY + 4, TW + 20, 60); stroke(rl, "Pink", 6); none()
shape_fill("Tab selected join", [("rect", sx + 3, WY - 2, TW - 6, 30)], "Frosting")
tab_icon(i, sx + TW / 2, WY - TH / 2 - 4)

# close button
cx_, cy_ = WX + WW - 14, WY + 14
candy("Close button", cx_ - 40, cy_ - 40, 80, 80, 40, "Red", rim=5)
shape_fill("Close button X", [("poly", [cx_ - 18, cy_ - 26, cx_ - 4, cy_ - 12 - 6, cx_, cy_ - 16, cx_ + 4, cy_ - 18, cx_ + 18, cy_ - 26, cx_ + 26, cy_ - 18,
                                         cx_ + 10, cy_ - 4, cx_ + 26, cy_ + 10, cx_ + 18, cy_ + 18, cx_, cy_ + 2, cx_ - 18, cy_ + 18, cx_ - 26, cy_ + 10,
                                         cx_ - 10, cy_ - 4, cx_ - 26, cy_ - 18])], "White")
end_group()

# ---------------- cards ----------------
group("Cards")
CW, CH, CG = 222, 318, 22
GX, GY = WX + 40, WY + 44
for k, (nm, draw, state, price) in enumerate(PETS):
    x = GX + (k % 3) * (CW + CG)
    y = GY + (k // 3) * (CH + CG)
    if k == SELECTED:
        shape_fill(nm + " selected ring", [("rr", x - 10, y - 10, CW + 20, CH + 20, 30)], "Pink")
        shape_fill(nm + " selected ring edge", [("rr", x - 4, y - 4, CW + 8, CH + 8, 26)], "Icing")
    shape_fill(nm + " card", [("rr", x, y + 6, CW, CH, 22)], "Wafer")
    shape_fill(nm + " card body", [("rr", x, y, CW, CH, 22)], "Cookie")
    shape_fill(nm + " picture plate", [("ell", x + 36, y + 166, CW - 72, 34)], "Wafer", 70)
    draw(nm + " picture", x + CW / 2, y + 112, 0.95)
    text(nm + " name", nm, x + CW / 2, y + 226, 22 if len(nm) > 15 else 24, "Ink", None, anchor="center")
    if state in ("buy", "poor"):
        px, py, pw, ph = x + 26, y + 252, CW - 52, 50
        shape_fill(nm + " price pill", [("rr", px, py, pw, ph, 25)], "Frosting")
        lollipop(nm + " price lollipop", px + 30, py + 22, 0.8)
        candy_number(nm + " price", str(price), px + pw / 2 + 18, py + 25, 38, "Gold" if state == "buy" else "Red", on_light=True)
        if state == "poor":
            shape_fill(nm + " too expensive dim", [("rr", x, y, CW, CH, 22)], "Icing", 35)
    elif state == "equipped":
        shape_fill(nm + " equipped glow", [("rr", x + 26, y + 252, CW - 52, 50, 25)], "Green", 85)
        check_sticker(nm + " equipped mark", x + CW / 2, y + 277, 18)
end_group()

# ---------------- preview ----------------
group("Preview")
PX, PY, PW, PH = GX + 3 * (CW + CG) + 8, GY, WX + WW - 40 - (GX + 3 * (CW + CG) + 8), 2 * CH + CG
shape_fill("Preview panel", [("rr", PX, PY, PW, PH, 28)], "Cookie")
rl = layer("Preview panel rim"); sel(("rr", PX, PY, PW, PH, 28)); stroke(rl, "Icing", 4); none()
pcx = PX + PW / 2
shape_fill("Turntable shadow", [("ell", pcx - 150, PY + 360, 300, 70)], "Outline", 20, feather=8)
shape_fill("Turntable", [("ell", pcx - 140, PY + 340, 280, 64)], "Wafer")
shape_fill("Turntable top", [("ell", pcx - 140, PY + 332, 280, 60)], "Frosting")
pet_chick("Preview picture", pcx, PY + 230, 2.0)
# spin hint: two candy arrows round the turntable
for side in (-1, 1):
    ax = pcx + side * 170
    sticker("Spin arrow %d" % side, [(("poly", [ax, PY + 340, ax + side * 26, PY + 372, ax - side * 6, PY + 384]), "Mint")], border=4, outline=3)
text("Preview name", "Candy Corn Chick", pcx, PY + 450, 38, "Ink", None, anchor="center")
# buy button (green candy, lollipop + candy digits)
bw_, bh_ = 300, 124
bx_, by_ = pcx - bw_ / 2, PY + PH - bh_ - 40
candy("Buy button", bx_, by_, bw_, bh_, 40, "Green", rim=6)
lollipop("Buy lollipop", bx_ + 78, by_ + 50, 1.3)
candy_number("Buy price", "300", bx_ + 182, by_ + 54, 66, "Gold")
end_group()

# ---------------- lollipop counter (top right, same as the HUD) ----------------
group("Top right: lollipop counter")
px, py, pw, ph = 1636, 22, 260, 80
frosting_panel("Lollipops pill", px, py, pw, ph, r=40, base="Gold", body="Frosting")
lollipop("Lollipop icon", px + 46, py + 34, 1.3)
candy_number("Lollipops number", str(LOLLIPOPS), px + 150, py + 40, 54, "Pink", on_light=True)
end_group()
flush()
print("unlocks drawn")
