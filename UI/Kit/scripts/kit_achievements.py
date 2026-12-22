# The Achievements and Options windows' pictures (Gumdrop, 2026-12-06), drawn at 2x the size they're shown at.
# Needs gimp_ui_kit.py, kit_howto.py's part above "build everything" (save, asset, cell), kit_hud.py's
# part above "def hud_button" (scaled, LOLLIPOP) and howto_1.py's helpers (pawn, star_pts) loaded first.
#   UI_Icons_Achievements (Icons/): 1024 x 1024, 256-px cells, named by achievement id in
#     UIAssets.Achievement (the minigame achievements use the minigame's own picture instead):
#     row 0: ach_first_game (pawn on the start tile), ach_regular (ticket), ach_veteran (candy castle),
#            ach_first_win (gold medal)
#     row 1: ach_champion (crown), ach_legend (golden lollipop + stars), ach_shortcuts (rainbow),
#            ach_sticky (pawn sinking in molasses)
#     row 2: ach_pictures (picture card), ach_full_week (calendar, 7 days), ach_shopper (shopping bag),
#            ach_mg_first (game controller)
#     row 3: ach_mg_fan (arcade joystick), ach_mg_master (trophy), ach_fair_tourist (candy ferris wheel, 2026-12-22)
#   UI_Icons_Options (Icons/): 512 x 512, 256-px cells (UIAssets.OptionIcon): Music (two notes),
#     Sound (speaker + waves), Shake (camera + shake marks), Motion (a bouncing candy button).

def arc(cx, cy, ro, ri, a0, a1, steps=28):
    """A thick arc (part of a ring) as a polygon; angles in degrees, 0 = right, 90 = down."""
    pts = []
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts += [cx + math.cos(a) * ro, cy + math.sin(a) * ro]
    for i in range(steps, -1, -1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts += [cx + math.cos(a) * ri, cy + math.sin(a) * ri]
    return ("poly", pts)

def hill(x0, x1, top, base, steps=20):
    """A rounded hill (the top half of an ellipse) standing on a flat base line."""
    cx, rx = (x0 + x1) / 2, (x1 - x0) / 2
    pts = []
    for i in range(steps + 1):
        a = math.pi + math.pi * i / steps
        pts += [cx + math.cos(a) * rx, base + math.sin(a) * (base - top)]
    return ("poly", pts)

B, O = 12, 8  # sticker border, outline

# ---------- achievements ----------
def a_first_game(x, y):
    cx, cy = x + 128, y + 128
    sticker("Start tile", [(("rr", cx - 96, cy + 40, 192, 56, 18), shade("Pink")["Deep"]),
                           (("rr", cx - 96, cy + 30, 192, 50, 18), "Pink"),
                           (("rr", cx - 76, cy + 38, 110, 10, 5), "White", 45.0)], border=B, outline=O)
    sticker("Pawn", [(sh, "Blue") for sh, _ in pawn(cx, cy - 8, 3.5)] +
            [(("ell", cx - 22, cy - 76, 18, 24), "White", 55.0)], border=B, outline=O)

def a_regular(x, y):
    cx, cy = x + 128, y + 128
    sticker("Ticket", [(("rr", cx - 100, cy - 60, 200, 120, 18), "Gold"),
                       (("rr", cx - 76, cy - 40, 152, 80, 12), shade("Gold")["Light"]),
                       (("poly", star_pts(cx, cy, 34, 15)), "Pink"),
                       (("circ", cx - 100, cy, 18), "Icing", 100.0, "inner"),
                       (("circ", cx + 100, cy, 18), "Icing", 100.0, "inner"),
                       (("ell", cx - 70, cy - 54, 90, 12), "White", 55.0)], border=B, outline=O)

def a_veteran(x, y):
    cx, cy = x + 128, y + 136
    sticker("Castle", [
        (("rect", cx - 62, cy - 30, 124, 100), "Cookie"),
        (("rect", cx - 98, cy - 54, 46, 124), "Pink"), (("rect", cx + 52, cy - 54, 46, 124), "Pink"),
        (("poly", [cx - 106, cy - 52, cx - 75, cy - 112, cx - 44, cy - 52]), "Purple"),
        (("poly", [cx + 44, cy - 52, cx + 75, cy - 112, cx + 106, cy - 52]), "Purple"),
        (("rect", cx - 40, cy - 48, 22, 22), "Cookie"), (("rect", cx - 11, cy - 48, 22, 22), "Cookie"),
        (("rect", cx + 18, cy - 48, 22, 22), "Cookie"),
        (("rr", cx - 22, cy + 12, 44, 58, 22), "Choc"),
        (("rect", cx - 76, cy - 30, 10, 20), "Outline"), (("rect", cx + 66, cy - 30, 10, 20), "Outline"),
        (("ell", cx - 92, cy - 46, 12, 70), "White", 40.0)], border=B, outline=O)
    sticker("Flag", [(("rect", cx - 3, cy - 104, 6, 60), "Outline"),
                     (("poly", [cx + 3, cy - 104, cx + 46, cy - 92, cx + 3, cy - 78]), "Gold")], border=8, outline=6)

def a_first_win(x, y):
    cx, cy = x + 128, y + 150
    sticker("Medal", [
        (("poly", [cx - 56, cy - 126, cx - 22, cy - 126, cx + 10, cy - 46, cx - 22, cy - 40]), "Blue"),
        (("poly", [cx + 56, cy - 126, cx + 22, cy - 126, cx - 10, cy - 46, cx + 22, cy - 40]), "Red"),
        (("circ", cx, cy, 70), "Gold"), (("circ", cx, cy, 52), shade("Gold")["Light"]),
        (("poly", star_pts(cx, cy + 2, 40, 17)), "Gold"),
        (("ell", cx - 46, cy - 56, 50, 18), "White", 55.0)], border=B, outline=O)

def a_champion(x, y):
    cx, cy = x + 128, y + 136
    sticker("Crown", [
        (("poly", [cx - 100, cy + 40, cx - 100, cy - 60, cx - 50, cy - 10, cx, cy - 86, cx + 50, cy - 10,
                   cx + 100, cy - 60, cx + 100, cy + 40]), "Gold"),
        (("rr", cx - 104, cy + 30, 208, 38, 12), shade("Gold")["Deep"]),
        (("circ", cx - 100, cy - 64, 13), "Pink"), (("circ", cx, cy - 90, 15), "Pink"), (("circ", cx + 100, cy - 64, 13), "Pink"),
        (("circ", cx - 52, cy + 49, 11), "Red"), (("circ", cx, cy + 49, 12), "Blue"), (("circ", cx + 52, cy + 49, 11), "Green"),
        (("poly", [cx - 82, cy + 18, cx - 82, cy - 26, cx - 56, cy + 4]), "White", 45.0)], border=B, outline=O)

def a_legend(x, y):
    cx, cy = x + 128, y + 108
    gold = [(("rr", -5, 14, 10, 34, 5), "Icing"), (("circ", 0, 0, 26), "Gold"), (("circ", 0, 0, 19), "Icing"),
            (("circ", 0, 0, 13), "Purple"), (("circ", 0, 0, 6), "Icing"), (("ell", -16, -20, 14, 9), "White", 70.0)]
    sticker("Golden lollipop", scaled(gold, 2.7, cx, cy), border=B, outline=O)
    sticker("Star 1", [(("poly", star_pts(cx - 86, cy - 62, 28, 12)), "Gold")], border=8, outline=6)
    sticker("Star 2", [(("poly", star_pts(cx + 88, cy + 30, 24, 10)), "Pink")], border=8, outline=6)

def a_shortcuts(x, y):
    cx, cy = x + 128, y + 160
    parts = [(arc(cx, cy, 92, 73, 180, 360), "Red"), (arc(cx, cy, 73, 55, 180, 360), "Gold"),
             (arc(cx, cy, 55, 37, 180, 360), "Green"), (arc(cx, cy, 37, 20, 180, 360), "Blue")]
    sticker("Rainbow", parts, border=B, outline=O)
    for i, (px, py) in enumerate([(cx - 72, cy + 4), (cx + 68, cy + 4)]):
        sticker("Cloud %d" % i, [(("circ", px - 22, py + 8, 22), "Icing"), (("circ", px + 4, py - 6, 28), "Icing"),
                                 (("circ", px + 28, py + 10, 20), "Icing"), (("rr", px - 44, py + 8, 92, 30, 15), "Icing")],
                border=6, outline=6)

def a_sticky(x, y):
    cx, cy = x + 128, y + 128
    sticker("Pawn", [(sh, "Blue") for sh, _ in pawn(cx, cy - 28, 3.3)] +
            [(("ell", cx - 20, cy - 94, 16, 22), "White", 55.0)], border=B, outline=O)
    sticker("Molasses", [(("ell", cx - 108, cy + 28, 216, 70), "Choc"),
                         (("circ", cx - 40, cy + 32, 22), "Choc"), (("circ", cx + 36, cy + 30, 24), "Choc"),
                         (("rr", cx + 60, cy + 70, 18, 40, 9), "Choc"), (("rr", cx - 76, cy + 70, 16, 30, 8), "Choc"),
                         (("ell", cx - 70, cy + 40, 70, 14), "#8A4B2A"),
                         (("ell", cx + 20, cy + 52, 40, 10), "#8A4B2A")], border=B, outline=O)

def a_pictures(x, y):
    cx, cy = x + 128, y + 128
    sticker("Card back", [(("poly", [cx - 40, cy - 104, cx + 98, cy - 80, cx + 70, cy + 98, cx - 68, cy + 74]), "Pink")],
            border=8, outline=6)
    sticker("Card", [(("rr", cx - 80, cy - 96, 150, 190, 18), "Cookie"),
                     (("rr", cx - 64, cy - 80, 118, 118, 10), "#9FD8FF"),
                     (("circ", cx + 26, cy - 52, 16), "Gold"),
                     (hill(cx - 64, cx + 20, cy - 16, cy + 38), "Green"), (hill(cx - 20, cx + 54, cy - 2, cy + 38), "#2FB85A"),
                     (("rr", cx - 56, cy + 56, 100, 12, 6), "Wafer")], border=B, outline=O)

def a_full_week(x, y):
    cx, cy = x + 128, y + 132
    parts = [(("rr", cx - 96, cy - 84, 192, 180, 22), "Icing"),
             (("rr", cx - 96, cy - 84, 192, 52, 22), "Red"), (("rect", cx - 96, cy - 52, 192, 20), "Red"),
             (("rr", cx - 62, cy - 104, 16, 40, 8), "#BFC4CC"), (("rr", cx + 46, cy - 104, 16, 40, 8), "#BFC4CC")]
    for i in range(8):
        col, row = i % 4, i // 4
        px, py = cx - 80 + col * 42, cy - 20 + row * 52
        if i < 7:
            parts.append((("rr", px, py, 34, 40, 8), "Green"))
    sticker("Calendar", parts, border=B, outline=O)
    for i in range(7):
        col, row = i % 4, i // 4
        check_mark("Day %d check" % (i + 1), cx - 63 + col * 42, cy + row * 52, 22)
    sticker("Day 7 star", [(("poly", star_pts(cx + 62, cy + 52, 30, 13)), "Gold")], border=6, outline=6)

def a_shopper(x, y):
    cx, cy = x + 128, y + 140
    sticker("Bag", [(arc(cx, cy - 46, 44, 30, 180, 360), "Choc"),
                    (("poly", [cx - 84, cy - 50, cx + 84, cy - 50, cx + 96, cy + 86, cx - 96, cy + 86]), "Pink"),
                    (("rect", cx - 84, cy - 50, 168, 22), shade("Pink")["Deep"]),
                    (("circ", cx - 46, cy - 38, 7), "Outline"), (("circ", cx + 46, cy - 38, 7), "Outline"),
                    (("poly", star_pts(cx, cy + 22, 40, 18)), "Gold"),
                    (("rr", cx - 74, cy - 20, 14, 90, 7), "White", 40.0)], border=B, outline=O)

def a_mg_first(x, y):
    cx, cy = x + 128, y + 128
    sticker("Controller", [(("circ", cx - 66, cy + 16, 46), "Purple"), (("circ", cx + 66, cy + 16, 46), "Purple"),
                           (("rr", cx - 90, cy - 44, 180, 84, 40), "Purple"),
                           (("rr", cx - 86, cy - 10, 48, 16, 4), "Outline"), (("rr", cx - 70, cy - 26, 16, 48, 4), "Outline"),
                           (("circ", cx + 62, cy - 18, 11), "Red"), (("circ", cx + 84, cy + 2, 11), "Gold"),
                           (("circ", cx + 40, cy + 2, 11), "Blue"), (("circ", cx + 62, cy + 22, 11), "Green"),
                           (("ell", cx - 60, cy - 38, 110, 14), "White", 45.0)], border=B, outline=O)

def a_mg_fan(x, y):
    cx, cy = x + 128, y + 128
    sticker("Joystick", [(("rr", cx - 8, cy - 64, 16, 90, 8), "#BFC4CC"),
                         (("circ", cx, cy - 70, 34), "Red"), (("ell", cx - 20, cy - 92, 24, 14), "White", 65.0),
                         (("ell", cx - 100, cy + 10, 200, 58), shade("Blue")["Deep"]),
                         (("rr", cx - 100, cy + 30, 200, 64, 24), shade("Blue")["Deep"]),
                         (("ell", cx - 100, cy, 200, 58), "Blue"),
                         (("ell", cx - 26, cy + 12, 52, 24), "Outline"),
                         (("circ", cx - 70, cy + 30, 13), "Gold"), (("circ", cx + 70, cy + 30, 13), "Green")], border=B, outline=O)
    shape_fill("Stick", [("rr", cx - 8, cy - 50, 16, 76, 8)], "#BFC4CC")

def a_mg_master(x, y):
    cx, cy = x + 128, y + 120
    sticker("Trophy", [(arc(cx - 70, cy - 30, 38, 20, 90, 270), "Gold"), (arc(cx + 70, cy - 30, 38, 20, -90, 90), "Gold"),
                       (("poly", [cx - 76, cy - 80, cx + 76, cy - 80, cx + 60, cy + 10, cx, cy + 40, cx - 60, cy + 10]), "Gold"),
                       (("rect", cx - 12, cy + 30, 24, 40), shade("Gold")["Deep"]),
                       (("rr", cx - 54, cy + 64, 108, 22, 8), shade("Gold")["Deep"]),
                       (("rr", cx - 72, cy + 82, 144, 30, 10), "Choc"),
                       (("poly", star_pts(cx, cy - 26, 34, 15)), "White", 85.0),
                       (("rr", cx - 56, cy - 72, 14, 64, 7), "White", 45.0)], border=B, outline=O)

def a_fair_tourist(x, y):
    # a candy ferris wheel on its stand, with four gumdrop gondolas
    cx, cy = x + 128, y + 112
    sticker("Wheel stand", [(("poly", [cx - 8, cy, cx + 8, cy, cx + 74, cy + 118, cx + 50, cy + 118]), "Choc"),
                            (("poly", [cx - 8, cy, cx + 8, cy, cx - 50, cy + 118, cx - 74, cy + 118]), "Choc"),
                            (("rr", cx - 96, cy + 110, 192, 22, 10), "Pink")], border=B, outline=O)
    spokes = []
    for i in range(8):
        a = math.pi * i / 4
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy * 5, dx * 5
        spokes.append((("poly", [cx + px, cy + py, cx - px, cy - py, cx - px + dx * 80, cy - py + dy * 80,
                                 cx + px + dx * 80, cy + py + dy * 80]), "Icing"))
    sticker("Wheel", [(("circ", cx, cy, 88), "Gold"), (("circ", cx, cy, 74), "#9FD8FF")] + spokes +
            [(("circ", cx, cy, 18), "Pink"), (("circ", cx, cy, 8), "Icing"),
             (("ell", cx - 66, cy - 74, 60, 16), "White", 55.0)], border=B, outline=O)
    for i, (a, c) in enumerate([(-90, "Red"), (0, "Green"), (90, "Blue"), (180, "Purple")]):
        r = math.radians(a)
        gx, gy = cx + math.cos(r) * 88, cy + math.sin(r) * 88
        sticker("Gondola %d" % (i + 1), [(("circ", gx, gy + 10, 22), c), (("rr", gx - 22, gy + 8, 44, 16, 6), c),
                                         (("ell", gx - 12, gy - 4, 12, 8), "White", 60.0)], border=6, outline=6)

def achievements_sheet():
    for i, f in enumerate([a_first_game, a_regular, a_veteran, a_first_win,
                           a_champion, a_legend, a_shortcuts, a_sticky,
                           a_pictures, a_full_week, a_shopper, a_mg_first,
                           a_mg_fan, a_mg_master, a_fair_tourist]):
        x, y = cell(i)
        f(x, y)

# ---------- options ----------
def o_music(x, y):
    cx, cy = x + 128, y + 128
    sticker("Notes", [(("poly", [cx - 46, cy - 70, cx + 74, cy - 96, cx + 74, cy - 66, cx - 46, cy - 40]), "Pink"),
                      (("rect", cx - 46, cy - 64, 18, 120), "Pink"), (("rect", cx + 56, cy - 90, 18, 120), "Pink"),
                      (("ell", cx - 96, cy + 34, 70, 50), "Pink"), (("ell", cx + 6, cy + 8, 70, 50), "Pink"),
                      (("ell", cx - 82, cy + 40, 26, 12), "White", 55.0), (("ell", cx + 20, cy + 14, 26, 12), "White", 55.0)],
            border=B, outline=O)

def o_sound(x, y):
    cx, cy = x + 112, y + 128
    sticker("Speaker", [(("rr", cx - 84, cy - 30, 50, 60, 10), shade("Blue")["Deep"]),
                        (("poly", [cx - 44, cy - 30, cx + 10, cy - 76, cx + 10, cy + 76, cx - 44, cy + 30]), "Blue"),
                        (("ell", cx - 30, cy - 50, 20, 60), "White", 40.0)], border=B, outline=O)
    sticker("Waves", [(arc(cx + 22, cy, 54, 38, -45, 45), "Mint"), (arc(cx + 22, cy, 94, 78, -48, 48), "Mint")],
            border=8, outline=6)

def o_shake(x, y):
    cx, cy = x + 128, y + 136
    sticker("Camera", [(("rr", cx - 40, cy - 74, 54, 30, 8), "Purple"),
                       (("rr", cx - 86, cy - 52, 172, 116, 22), "Purple"),
                       (("circ", cx, cy + 6, 46), "Icing"), (("circ", cx, cy + 6, 34), "Outline"),
                       (("circ", cx, cy + 6, 22), "#3C78EB"), (("circ", cx - 9, cy - 4, 7), "White"),
                       (("rr", cx + 50, cy - 40, 24, 14, 5), "Gold"),
                       (("rr", cx - 72, cy - 44, 60, 10, 5), "White", 40.0)], border=B, outline=O)
    for i, sx in enumerate([-1, 1]):
        bx = cx + sx * 108
        pts = [bx, cy - 40, bx + sx * 12, cy - 20, bx, cy, bx + sx * 12, cy + 20, bx, cy + 40]
        thick = []
        for j in range(0, len(pts), 2):
            thick += [pts[j] - 5, pts[j + 1]]
        for j in range(len(pts) - 2, -1, -2):
            thick += [pts[j] + 5, pts[j + 1]]
        sticker("Shake %d" % i, [(("poly", thick), "Mint")], border=6, outline=5)

def o_motion(x, y):
    cx, cy = x + 128, y + 116
    shape_fill("Ground shadow", [("ell", cx - 60, cy + 92, 120, 22)], "Outline", 30, feather=6)
    candy("Button", cx - 70, cy - 40, 140, 100, 36, "Pink", rim=6)
    sticker("Bounce marks", [(arc(cx, cy + 10, 100, 88, 200, 240), "Gold"), (arc(cx, cy + 10, 100, 88, 300, 340), "Gold")],
            border=6, outline=5)
    sticker("Sparkle", [(("poly", star_pts(cx + 86, cy - 64, 26, 8, n=4, rot=0)), "Gold")], border=6, outline=5)

def options_sheet():
    for i, f in enumerate([o_music, o_sound, o_shake, o_motion]):
        f((i % 2) * 256, (i // 2) * 256)

for nm, w, h, folder, fn in [
    ("UI_Icons_Achievements", 1024, 1024, "Icons", achievements_sheet),
    ("UI_Icons_Options", 512, 512, "Icons", options_sheet),
]:
    asset(nm, w, h, folder, fn)
    print("saved", nm)
