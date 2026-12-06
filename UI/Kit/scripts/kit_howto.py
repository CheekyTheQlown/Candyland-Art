# The UI kit pieces for the how-to card (Mockup_HowTo) + the Jellybean Crane Catch pictures.
# Needs gimp_ui_kit.py, candy_number (Mockups/scripts/candy_digits.py, function part) and the helpers of
# Mockups/scripts/howto_1.py (pawn, star_pts, lollipop, check_mark, arrow_poly, ...) loaded first.
# Every asset: <name>.xcf (layers) + <name>.png in Candyland-Art/UI/Kit or UI/Icons or UI/Minigames.
# Sheets (sprite atlases, 1024 x 1024 of 256-px cells) are listed with their cells in UIAssets.luau.
ART = r'C:/Users/Thursday/Documents/Projects/Candyland-Art/UI/'

def save(name, folder):
    Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, img, Gio.File.new_for_path(ART + folder + '/' + name + '.xcf'), None)
    dup = img.duplicate(); dup.merge_visible_layers(Gimp.MergeType.CLIP_TO_IMAGE)
    Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, dup, Gio.File.new_for_path(ART + folder + '/' + name + '.png'), None); dup.delete()

def asset(name, w, h, folder, draw):
    global img
    start(w, h)
    draw()
    flush()
    save(name, folder)
    out = img
    return out

# ================= 9-slice kit (one image each; slice margins in UIAssets) =================
def panel():
    frosting_panel("Panel", 20, 12, 216, 216, r=44)

def plate(token):
    def d():
        candy("Plate", 16, 12, 224, 150, 48, token, rim=6)
    return d

def card():
    shape_fill("Card wafer", [("rr", 16, 22, 224, 216, 30)], "Wafer")
    shape_fill("Card body", [("rr", 16, 14, 224, 216, 30)], "Cookie")

def pill():  # drawn white: tinted by code (ImageColor3)
    shape_fill("Pill body", [("rr", 8, 8, 240, 96, 48)], "White")
    rl = layer("Pill rim"); sel(("rr", 8, 8, 240, 96, 48)); stroke(rl, "#EDEDED", 6); none()

def ribbon_tail():  # the left tail; the right one is the same image turned 180 degrees
    shape_fill("Tail", [("poly", [8, 8, 112, 8, 112, 120, 8, 120, 44, 64])], shade("Pink")["Deep"])

def rope():
    # a candy rope 480 long, bitten at the right end (the code slides it left as time runs out)
    RX, RY, RL, RH = 8, 12, 480, 40
    REND = RX + RL
    bites = [(REND, RY + 4, 17), (REND - 12, RY + RH / 2, 14), (REND, RY + RH - 4, 17), (REND + 4, RY + RH / 2, 12)]
    def rope_sel(op="set"):
        sel(("rr", RX, RY, RL, RH, 12), op)
        for bx_, by_, br in bites:
            img.select_ellipse(Gimp.ChannelOps.SUBTRACT, bx_ - br, by_ - br, 2 * br, 2 * br)
    for nm, c, g in [("Rope border", "Icing", 6), ("Rope outline", "Outline", 3)]:
        l = layer(nm); rope_sel(); Gimp.Selection.grow(img, g); fill(l, c); none()
    body = layer("Rope body"); rope_sel()
    grad(body, shade("Pink")["Light"], shade("Pink")["Deep"], RX, RY, RX, RY + RH); none()
    for nm, c, off in [("Rope stripes white", "Icing", 0), ("Rope stripes red", "Red", 16)]:
        l = layer(nm); none()
        x = RX - 50 + off
        while x < REND + 30:
            img.select_polygon(Gimp.ChannelOps.ADD, [x, RY + RH, x + 11, RY + RH, x + 35, RY, x + 24, RY])
            x += 32
        rope_sel("and"); fill(l, c); none()
    fl = layer("Rope bite edge"); none()
    for bx_, by_, br in bites:
        img.select_ellipse(Gimp.ChannelOps.ADD, bx_ - br - 6, by_ - br - 6, 2 * br + 12, 2 * br + 12)
    rope_sel("and"); fill(fl, "#FFD0E6"); none()
    sh = layer("Rope shine", 55); sel(("rr", RX + 12, RY + 6, RL - 50, 8, 4)); fill(sh, "White"); none()

# ================= icon sheet: controls + common marks (UI_Icons_Common) =================
C = 256  # cell
def cell(i):
    return (i % 4) * C, (i // 4) * C

def key(n, x, y, w, h, token="Icing"):
    """A candy keyboard key: thickness, body, shine, outline + icing border."""
    sticker(n + " edge", [(("rr", x, y, w, h, 28), shade(token)["Deep"] if token != "Icing" else "#D9CBBF")], border=8, outline=5)
    body = layer(n + " top"); sel(("rr", x + 6, y + 4, w - 12, h - 22, 22))
    grad(body, "White", COL[token] if token != "Icing" else "#F3E9E0", x, y, x, y + h); none()
    shape_fill(n + " shine", [("rr", x + 18, y + 10, w - 36, 12, 6)], "White", 70)

def letter(n, s, cx, cy, size):
    text(n, s, cx, cy, size, "Ink", None, anchor="center")

def ico_mouse(x, y):
    mx, my = x + 128, y + 136
    sticker("Mouse", [(("rr", mx - 56, my - 80, 112, 160, 56), "Icing"),
                      (("poly", [mx - 56, my - 18, mx - 56, my - 30, mx - 46, my - 58, mx - 24, my - 76, mx - 4, my - 80, mx - 4, my - 18]), "Pink"),
                      (("rr", mx - 4, my - 80, 8, 62, 4), "Outline")], border=10, outline=6)
    sticker("Mouse click", [(("poly", star_pts(mx - 76, my - 82, 26, 8, n=4, rot=0)), "Gold")], border=0, outline=4)

def ico_key_space(x, y):
    key("Space key", x + 16, y + 80, 224, 104, "Mint")
    shape_fill("Space symbol", [("rect", x + 72, y + 138, 112, 10), ("rect", x + 72, y + 116, 10, 30), ("rect", x + 174, y + 116, 10, 30)], "Outline")

def ico_key_e(x, y):
    key("E key", x + 48, y + 48, 160, 160, "Icing")
    letter("E key letter", "E", x + 128, y + 114, 96)

def ico_wasd(x, y):
    for i, (dx, dy, ch) in enumerate([(92, 26, "W"), (16, 128, "A"), (92, 128, "S"), (168, 128, "D")]):
        key("Key " + ch, x + dx, y + dy, 72, 90, "Icing")
        letter("Key %s letter" % ch, ch, x + dx + 36, y + dy + 36, 46)

def ico_tap(x, y):
    cx, cy = x + 128, y + 128
    for r, op in [(92, 30.0), (66, 55.0)]:
        l = layer("Tap ring %d" % r, op); sel(("circ", cx - 10, cy - 30, r)); sel(("circ", cx - 10, cy - 30, r - 12), "sub"); fill(l, "Pink"); none()
    sticker("Tap finger", [(("rr", cx - 34, cy - 50, 44, 130, 22), "#FFD9C2"), (("rr", cx - 40, cy + 30, 100, 90, 40), "#FFD9C2"),
                           (("ell", cx - 26, cy - 44, 28, 20), "White", 60.0)], border=10, outline=6)

def ico_joystick(x, y):
    cx, cy = x + 128, y + 128
    sticker("Joystick base", [(("circ", cx, cy, 104), "#E8DDF5")], border=8, outline=5)
    for a in range(4):
        ang = a * math.pi / 2
        shape_fill("Joystick arrow %d" % a, [("poly", [cx + math.cos(ang) * 92, cy + math.sin(ang) * 92,
                                                       cx + math.cos(ang + 0.25) * 70, cy + math.sin(ang + 0.25) * 70,
                                                       cx + math.cos(ang - 0.25) * 70, cy + math.sin(ang - 0.25) * 70])], "InkSoft")
    sticker("Joystick knob", [(("circ", cx + 18, cy - 14, 50), "Purple"), (("ell", cx - 4, cy - 46, 36, 20), "White", 55.0)], border=0, outline=5)

def ico_touch_button(x, y):
    cx, cy = x + 128, y + 128
    candy("Touch button", cx - 96, cy - 70, 192, 140, 70, "Blue", rim=6)
    shape_fill("Touch button dot", [("circ", cx, cy - 6, 26)], "White", 85)

def pad_button(n, x, y, ch, token):
    cx, cy = x + 128, y + 128
    sticker(n, [(("circ", cx, cy + 8, 90), shade(token)["Deep"]), (("circ", cx, cy, 90), token), (("ell", cx - 54, cy - 72, 90, 36), "White", 50.0)], border=8, outline=6)
    text(n + " letter", ch, cx, cy - 4, 110, "White", "Outline", 7, anchor="center")

def ico_pad_r2(x, y):
    sticker("R2 trigger", [(("rr", x + 40, y + 70, 176, 140, 40), "#6B5A70"), (("rr", x + 40, y + 46, 176, 60, 30), "#8C7A92"),
                           (("rr", x + 60, y + 56, 120, 16, 8), "White", 45.0)], border=8, outline=6)
    text("R2 label", "R2", x + 128, y + 150, 90, "White", "Outline", 6, anchor="center")

def ico_pad_stick(x, y):
    cx, cy = x + 128, y + 136
    sticker("Stick base", [(("circ", cx, cy, 96), "#6B5A70")], border=8, outline=5)
    sticker("Stick top", [(("circ", cx, cy - 18, 70), "#8C7A92"), (("circ", cx, cy - 18, 46), "#6B5A70"), (("ell", cx - 40, cy - 74, 60, 24), "White", 40.0)], border=0, outline=5)
    text("Stick label", "L", cx, cy - 20, 70, "White", "Outline", 5, anchor="center")

def ico_arrow(x, y):
    sticker("Arrow", [(("poly", arrow_poly(x + 28, y + 128, x + 228, y + 128, 64, 92, 100)), "Pink")], border=10, outline=6)

def ico_check(x, y):
    cx, cy = x + 128, y + 128
    sticker("Check", [(("poly", [cx - 92, cy + 4, cx - 44, cy - 42, cx - 8, cy - 4, cx + 70, cy - 90, cx + 114, cy - 46, cx - 8, cy + 88]), "White")], border=0, outline=10)

def ico_badge_check(x, y):
    cx, cy = x + 128, y + 128
    sticker("Badge check", [(("circ", cx, cy, 100), "Green"), (("ell", cx - 60, cy - 84, 100, 40), "White", 40.0)], border=12, outline=8)
    check_mark("Badge check mark", cx, cy, 100)

def ico_badge_round(x, y):
    sticker("Badge round", [(("circ", x + 128, y + 128, 104), "Icing")], border=0, outline=10)

def ico_pawn(x, y):  # white: tinted by code
    sticker("Pawn", [(s[0], "White") for s in pawn(x + 128, y + 136, 5.2)], border=0, outline=9)

def ico_piece_ring(x, y):  # a white disc with the licorice outline + icing border: tinted by code
    sticker("Piece disc", [(("circ", x + 128, y + 128, 96), "White")], border=14, outline=9)

COMMON = [("Mouse", ico_mouse), ("Space", ico_key_space), ("E", ico_key_e), ("WASD", ico_wasd),
          ("Tap", ico_tap), ("Joystick", ico_joystick), ("TouchButton", ico_touch_button), ("PadA", lambda x, y: pad_button("Pad A", x, y, "A", "Green")),
          ("PadX", lambda x, y: pad_button("Pad X", x, y, "X", "Blue")), ("PadR2", ico_pad_r2), ("PadStick", ico_pad_stick), ("Arrow", ico_arrow),
          ("Check", ico_check), ("BadgeCheck", ico_badge_check), ("BadgeRound", ico_badge_round), ("Pawn", ico_pawn)]

def common_sheet():
    for i, (nm, fn) in enumerate(COMMON):
        group("Cell %d %s" % (i, nm))
        x, y = cell(i)
        fn(x, y)
        end_group()

# ================= Jellybean Crane Catch sheet (UI_Minigame_Jellybean) =================
# 1024 x 1024: steps 1-3 as 512 x 512 scenes (top-left, top-right, bottom-left); the bottom-right
# quadrant holds four 256 cells: the minigame picture, the "hook drops" action, the pop rocks badge, spare.
def scene_window(n, x, y, S=512):
    win = layer(n + " window")
    sel(("rr", x, y, S, S, 40)); grad(win, "#FFE3F0", "#CFF3E6", x, y, x, y + S * 0.6); none()
    shape_fill(n + " grass", [("rr", x, y + S * 0.6, S, S * 0.4, 40), ("rect", x, y + S * 0.6, S, 50)], "#A9E8CF")
    rl = layer(n + " rim"); sel(("rr", x + 3, y + 3, S - 6, S - 6, 38)); stroke(rl, "Icing", 7); none()

def j_arm(n, x0, x1, y, k):
    sticker(n, [(("rr", x0, y - 16 * k, x1 - x0, 32 * k, 10 * k), "Gold")], border=int(6 * k), outline=int(4 * k))
    l = layer(n + " lattice", 70); none()
    x = x0 + 10 * k
    while x < x1 - 24 * k:
        img.select_polygon(Gimp.ChannelOps.ADD, [x, y + 11 * k, x + 6 * k, y + 11 * k, x + 26 * k, y - 11 * k, x + 20 * k, y - 11 * k])
        x += 28 * k
    fill(l, shade("Gold")["Deep"]); none()

def j_track(n, x0, x1, y, k):
    shape_fill(n, [("rr", x0, y - 8 * k, x1 - x0, 16 * k, 6 * k)], "#8A5A44")

def jelly_steps():
    k = 512 / 330.0
    # 1) the hook sweeps by itself
    x, y = 0, 0
    scene_window("Step 1", x, y)
    j_arm("Step 1 arm", x + 30, x + 482, y + 80, k)
    cable("Step 1 cable", x + 256, y + 86, y + 186)
    for i, rx in enumerate([x + 110, x + 256, x + 402]):
        j_track("Step 1 rail %d" % i, rx - 56, rx + 56, y + 440, k)
    carriage("Step 1 carriage", x + 256, y + 436, 190, "#FF8AC8")
    hook("Step 1 hook", x + 256, y + 214, 1.5)
    double_arrow("Step 1 sweep arrows", x + 64, x + 448, y + 286, t=22, hw=30, hl=36)
    # 2) drop it on a carriage to grab it
    x, y = 512, 0
    scene_window("Step 2", x, y)
    j_arm("Step 2 arm", x + 30, x + 482, y + 80, k)
    cable("Step 2 cable", x + 256, y + 86, y + 244)
    j_track("Step 2 rail", x + 60, x + 452, y + 440, k)
    carriage("Step 2 carriage", x + 256, y + 436, 300, "Green")
    hook("Step 2 hook", x + 256, y + 268, 1.5)
    arrow("Step 2 drop arrow", x + 104, y + 130, x + 104, y + 270, t=22, hw=30, hl=36, border=7)
    for i, (sx, sy, r) in enumerate([(x + 150, y + 262, 17), (x + 360, y + 250, 20), (x + 346, y + 306, 12)]):
        sticker("Step 2 grab sparkle %d" % i, [(("poly", star_pts(sx, sy, r, r * 0.3, n=4, rot=0)), "Icing")], border=0, outline=4)
    # 3) it drives off on your track: +1 lollipop
    x, y = 0, 512
    scene_window("Step 3", x, y)
    j_track("Step 3 your track", x + 40, x + 472, y + 440, k)
    for i, sy in enumerate([y + 340, y + 376, y + 412]):
        shape_fill("Step 3 speed line %d" % i, [("rr", x + 48 + i * 12, sy, 72 - i * 12, 11, 5)], "Icing")
    carriage("Step 3 carriage", x + 300, y + 436, 270, "Green")
    lollipop("Step 3 lollipop", x + 186, y + 150, 3.0)
    candy_number("Step 3 plus one", "+1", x + 340, y + 150, 130, "Gold")

def jelly_icons():
    # bottom-right quadrant: cells (2,2) picture, (3,2) action, (2,3) pop badge
    x, y = 512, 512   # the minigame picture: hook holding a jelly bean
    sticker("Minigame picture", [(("circ", x + 128, y + 128, 110), "Blue"), (("ell", x + 62, y + 118, 132, 82), "Green"),
                                 (("ell", x + 84, y + 132, 50, 20), "White", 55.0)], border=12, outline=7)
    hook("Minigame picture hook", x + 128, y + 92, 1.25)
    x, y = 768, 512   # action: the hook drops
    hook("Action hook", x + 104, y + 112, 1.6)
    arrow("Action drop arrow", x + 206, y + 50, x + 206, y + 206, t=22, hw=30, hl=36, border=7)
    x, y = 512, 768   # pop rocks badge: purple sparkly bean = don't
    wx, wy = x + 128, y + 128
    sticker("Pop badge", [(("circ", wx, wy, 104), "Icing")], border=0, outline=8)
    sticker("Pop bean", [(("ell", wx - 66, wy - 42, 132, 84), "Purple"), (("ell", wx - 42, wy - 28, 52, 18), "White", 60.0)], border=0, outline=6)
    for i, (sx, sy, r) in enumerate([(wx - 60, wy - 56, 20), (wx + 56, wy - 48, 16)]):
        sticker("Pop sparkle %d" % i, [(("poly", star_pts(sx, sy, r, r * 0.3, n=4, rot=0)), "#FF78E6")], border=0, outline=4)
    sticker("Pop no", [(("circ", wx + 66, wy + 62, 44), "Red")], border=6, outline=6)
    shape_fill("Pop no X", [("poly", arrow_poly(wx + 44, wy + 40, wx + 88, wy + 84, 14, 7, 1)), ("poly", arrow_poly(wx + 88, wy + 40, wx + 44, wy + 84, 14, 7, 1))], "White")

def jelly_sheet():
    jelly_steps()
    jelly_icons()

# ================= build everything =================
built = []
for nm, w, h, folder, fn in [
    ("UI_Panel_Frosting", 256, 256, "Kit", panel),
    ("UI_Plate_Green", 256, 192, "Kit", plate("Green")),
    ("UI_Plate_Pink", 256, 192, "Kit", plate("Pink")),
    ("UI_Card_Cookie", 256, 256, "Kit", card),
    ("UI_Pill", 256, 112, "Kit", pill),
    ("UI_Ribbon_Tail", 120, 128, "Kit", ribbon_tail),
    ("UI_Timer_Rope", 512, 64, "Kit", rope),
    ("UI_Icons_Common", 1024, 1024, "Icons", common_sheet),
    ("UI_Minigame_Jellybean", 1024, 1024, "Minigames", jelly_sheet),
]:
    built.append(asset(nm, w, h, folder, fn))
    print("saved", nm)
