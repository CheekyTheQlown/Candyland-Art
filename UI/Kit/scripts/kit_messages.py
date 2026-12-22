# The message icons (Gumdrop, 2026-12-22, polish batch job 13: "our own icons instead of emoji").
# PenguinoDolphino: a set of ~20 reused icons grouped by meaning, at the start of toasts, hints, counters, scoreboards, buttons and
# windows (not chat); UI-STYLE.md stickers. The game swaps every emoji for one of these (shared/Common/MessageIcons.luau has the map).
# Needs the same helpers as kit_achievements.py loaded first (gimp_ui_kit.py, candy_digits.py's function part, howto_1.py's helpers,
# kit_howto.py above "build everything", kit_hud.py above "def hud_button") and kit_achievements.py's functions (it reuses some).
#   Two sheets (Roblox shrinks any image over 1024 px), 256-px cells, 4 per row, named in UIAssets.MessageIcon:
#   UI_Icons_Messages (Icons/, 1024 x 1024): Lollipop Trophy Medal Crown / Star Check Boom Party / Treasure Candy Fly Whoosh /
#     Strong Bot Dice Mail
#   UI_Icons_Messages2 (Icons/, 1024 x 512): Oops Camera Shop Point / Swap Vehicle Game Friends

def m_lollipop(x, y):
    sticker("Lollipop", scaled(LOLLIPOP, 3.0, x + 128, y + 104), border=B, outline=O)

def m_trophy(x, y):
    a_mg_master(x, y)

def m_medal(x, y):
    a_first_win(x, y)

def m_crown(x, y):
    a_champion(x, y)

def m_star(x, y):
    cx, cy = x + 128, y + 132
    sticker("Star", [(("poly", star_pts(cx, cy, 100, 44)), "Gold"),
                     (("poly", star_pts(cx, cy + 4, 60, 27)), shade("Gold")["Light"]),
                     (("ell", cx - 40, cy - 54, 30, 18), "White", 60.0)], border=B, outline=O)
    sticker("Sparkle", [(("poly", star_pts(cx + 84, cy - 82, 24, 6, 4)), "Pink")], border=6, outline=5)

def m_check(x, y):
    cx, cy = x + 128, y + 128
    sticker("Check ball", [(("circ", cx, cy, 96), "Green"), (("ell", cx - 60, cy - 76, 70, 26), "White", 50.0)], border=B, outline=O)
    check_mark("Check", cx - 6, cy + 4, 150)

def m_boom(x, y):
    cx, cy = x + 128, y + 128
    sticker("Boom", [(("poly", star_pts(cx, cy, 108, 62, 10, 0.1)), "Red"),
                     (("poly", star_pts(cx, cy, 70, 40, 8, 0.4)), "Gold"),
                     (("circ", cx, cy, 26), "Icing")], border=B, outline=O)

def m_party(x, y):
    cx, cy = x + 128, y + 128
    sticker("Popper", [(("poly", [cx - 96, cy + 96, cx - 20, cy - 34, cx + 34, cy + 20]), "Pink"),
                       (("poly", [cx - 70, cy + 52, cx - 46, cy + 10, cx - 8, cy + 42, cx - 50, cy + 70]), "Gold"),
                       (("ell", cx - 30, cy - 40, 70, 70), "Purple")], border=B, outline=O)
    for i, (px, py, c) in enumerate([(cx + 40, cy - 80, "Blue"), (cx + 80, cy - 36, "Green"), (cx + 70, cy - 100, "Red"),
                                     (cx + 92, cy + 20, "Gold"), (cx + 8, cy - 104, "Mint")]):
        sticker("Confetti %d" % (i + 1), [(("rr", px - 10, py - 18, 20, 36, 8), c)], border=5, outline=5)

def m_treasure(x, y):
    cx, cy = x + 128, y + 140
    for i, (dx, dy) in enumerate([(-44, 40), (44, 40), (0, -10)]):
        px, py = cx + dx, cy + dy
        sticker("Coin %d" % (i + 1), [(("circ", px, py, 54), "Gold"), (("circ", px, py, 40), shade("Gold")["Light"]),
                                      (("poly", star_pts(px, py, 22, 10)), "Gold"),
                                      (("ell", px - 32, py - 42, 30, 12), "White", 60.0)], border=8, outline=6)
    sticker("Gem", [(("poly", [cx + 46, cy - 104, cx + 94, cy - 104, cx + 112, cy - 82, cx + 70, cy - 30, cx + 28, cy - 82]), "Mint"),
                    (("poly", [cx + 46, cy - 104, cx + 60, cy - 82, cx + 28, cy - 82]), "White", 60.0)], border=6, outline=5)

def m_candy(x, y):
    cx, cy = x + 128, y + 128
    sticker("Wrapped candy", [(("poly", [cx - 50, cy, cx - 112, cy - 46, cx - 100, cy, cx - 112, cy + 46]), "Pink"),
                              (("poly", [cx + 50, cy, cx + 112, cy - 46, cx + 100, cy, cx + 112, cy + 46]), "Pink"),
                              (("circ", cx, cy, 62), "Red"),
                              (("poly", [cx - 40, cy - 48, cx - 12, cy - 60, cx + 40, cy + 48, cx + 12, cy + 60]), "Icing"),
                              (("ell", cx - 40, cy - 48, 34, 16), "White", 60.0)], border=B, outline=O)

def m_fly(x, y):
    cx, cy = x + 128, y + 128
    # a rocket leaning to the top right
    pts = lambda l: [v for p in l for v in (cx + p[0] * 0.7071 + p[1] * 0.7071, cy - p[0] * 0.7071 + p[1] * 0.7071)]
    sticker("Flame", [(("poly", pts([(-18, 60), (18, 60), (0, 110)])), "Gold"), (("poly", pts([(-9, 60), (9, 60), (0, 88)])), "Red")],
            border=6, outline=5)
    sticker("Rocket", [(("poly", pts([(-34, 60), (-30, -30), (0, -100), (30, -30), (34, 60)])), "Icing"),
                       (("poly", pts([(-34, 30), (-64, 70), (-30, 60)])), "Red"), (("poly", pts([(34, 30), (64, 70), (30, 60)])), "Red"),
                       (("poly", pts([(-24, -46), (0, -100), (24, -46)])), "Red"),
                       (("circ", cx, cy, 18), "Blue")], border=B, outline=O)

def m_whoosh(x, y):
    cx, cy = x + 128, y + 128
    for i, (dy, w, c) in enumerate([(-60, 150, "Mint"), (0, 190, "Blue"), (60, 130, "Mint")]):
        sticker("Wind %d" % (i + 1), [(("rr", cx - 96, cy + dy - 14, w, 28, 14), c),
                                      (("circ", cx - 96 + w, cy + dy - 18, 18), c)], border=8, outline=6)

def m_strong(x, y):
    cx, cy = x + 128, y + 128
    sticker("Dumbbell", [(("rr", cx - 60, cy - 12, 120, 24, 10), "#BFC4CC"),
                         (("rr", cx - 86, cy - 60, 36, 120, 16), "Pink"), (("rr", cx + 50, cy - 60, 36, 120, 16), "Pink"),
                         (("rr", cx - 100, cy - 36, 18, 72, 8), shade("Pink")["Deep"]), (("rr", cx + 82, cy - 36, 18, 72, 8), shade("Pink")["Deep"]),
                         (("rr", cx - 78, cy - 52, 9, 56, 5), "White", 50.0)], border=B, outline=O)

def m_bot(x, y):
    cx, cy = x + 128, y + 140
    sticker("Antenna", [(("rr", cx - 5, cy - 110, 10, 40, 5), "#BFC4CC"), (("circ", cx, cy - 110, 14), "Red")], border=6, outline=5)
    sticker("Bot head", [(("rr", cx - 90, cy - 76, 180, 150, 36), "Blue"),
                         (("rr", cx - 66, cy - 50, 132, 80, 22), "Icing"),
                         (("circ", cx - 30, cy - 10, 14), "Outline"), (("circ", cx + 30, cy - 10, 14), "Outline"),
                         (("rr", cx - 30, cy + 44, 60, 12, 6), "Outline"),
                         (("rr", cx - 106, cy - 20, 18, 50, 8), shade("Blue")["Deep"]), (("rr", cx + 88, cy - 20, 18, 50, 8), shade("Blue")["Deep"])],
            border=B, outline=O)

def m_dice(x, y):
    cx, cy = x + 128, y + 128
    parts = [(("rr", cx - 90, cy - 90, 180, 180, 34), "Icing"), (("ell", cx - 70, cy - 80, 80, 20), "White", 70.0)]
    for dx, dy in [(-46, -46), (46, -46), (0, 0), (-46, 46), (46, 46)]:
        parts.append((("circ", cx + dx, cy + dy, 16), "Pink"))
    sticker("Die", parts, border=B, outline=O)

def m_mail(x, y):
    cx, cy = x + 128, y + 136
    sticker("Envelope", [(("rr", cx - 104, cy - 70, 208, 140, 16), "Icing"),
                         (("poly", [cx - 104, cy - 66, cx, cy + 10, cx + 104, cy - 66, cx + 104, cy - 50, cx, cy + 28, cx - 104, cy - 50]), "#E9D9CF")],
            border=B, outline=O)
    sticker("Heart", [(("circ", cx - 18, cy + 4, 22), "Pink"), (("circ", cx + 18, cy + 4, 22), "Pink"),
                      (("poly", [cx - 39, cy + 12, cx + 39, cy + 12, cx, cy + 52]), "Pink")], border=6, outline=5)

def m_oops(x, y):
    cx, cy = x + 128, y + 128
    sticker("Oops face", [(("circ", cx, cy, 96), "Gold"),
                          (("circ", cx - 34, cy - 20, 13), "Outline"), (("circ", cx + 34, cy - 20, 13), "Outline"),
                          (("ell", cx - 20, cy + 22, 40, 44), "Outline"),
                          (("ell", cx - 62, cy - 74, 50, 20), "White", 55.0)], border=B, outline=O)
    sticker("Sweat drop", [(("circ", cx + 72, cy - 40, 18), "Blue"), (("poly", [cx + 56, cy - 46, cx + 72, cy - 84, cx + 88, cy - 46]), "Blue")],
            border=5, outline=5)

def m_camera(x, y):
    cx, cy = x + 128, y + 136
    sticker("Camera", [(("rr", cx - 40, cy - 92, 80, 36, 10), "Purple"),
                       (("rr", cx - 106, cy - 70, 212, 146, 26), "Purple"),
                       (("circ", cx, cy + 4, 54), "Outline"), (("circ", cx, cy + 4, 40), "Blue"),
                       (("circ", cx - 12, cy - 8, 12), "White"), (("circ", cx + 76, cy - 46, 10), "Gold")], border=B, outline=O)

def m_shop(x, y):
    a_shopper(x, y)

def m_point(x, y):
    cx = x + 128
    sticker("Point", [(("poly", arrow_poly(cx, y + 24, cx, y + 232, 70, 100, 96)), "Pink")], border=B, outline=O)

def m_swap(x, y):
    cx, cy = x + 128, y + 128
    def head(a):  # an arrowhead at angle a (degrees) of the ring, pointing along the ring (angles growing = clockwise)
        r = math.radians(a)
        px, py = cx + math.cos(r) * 76, cy + math.sin(r) * 76
        tx, ty, nx, ny = -math.sin(r), math.cos(r), math.cos(r), math.sin(r)
        return ("poly", [px + nx * 34, py + ny * 34, px + tx * 40, py + ty * 40, px - nx * 34, py - ny * 34])
    sticker("Swap top", [(arc(cx, cy, 90, 62, 195, 315), "Green"), (head(315), "Green")], border=8, outline=6)
    sticker("Swap bottom", [(arc(cx, cy, 90, 62, 15, 135), "Blue"), (head(135), "Blue")], border=8, outline=6)

def m_vehicle(x, y):
    cx, cy = x + 128, y + 128
    sticker("Wagon", [(("rr", cx - 106, cy - 70, 212, 120, 22), "Red"),
                      (("rr", cx - 84, cy - 50, 70, 50, 10), "#9FD8FF"), (("rr", cx + 14, cy - 50, 70, 50, 10), "#9FD8FF"),
                      (("rr", cx - 112, cy - 84, 224, 24, 12), "Gold"),
                      (("circ", cx - 58, cy + 62, 30), "Outline"), (("circ", cx + 58, cy + 62, 30), "Outline"),
                      (("circ", cx - 58, cy + 62, 12), "#BFC4CC"), (("circ", cx + 58, cy + 62, 12), "#BFC4CC")], border=B, outline=O)

def m_game(x, y):
    a_mg_first(x, y)

def m_friends(x, y):
    cx, cy = x + 128, y + 128
    sticker("Pawn back", [(sh, "Pink") for sh, _ in pawn(cx + 44, cy - 10, 3.6)], border=B, outline=O)
    sticker("Pawn front", [(sh, "Blue") for sh, _ in pawn(cx - 34, cy + 20, 3.6)] +
            [(("ell", cx - 54, cy - 46, 14, 20), "White", 55.0)], border=B, outline=O)

MESSAGE_ICONS = [m_lollipop, m_trophy, m_medal, m_crown, m_star, m_check, m_boom, m_party,
                 m_treasure, m_candy, m_fly, m_whoosh, m_strong, m_bot, m_dice, m_mail,
                 m_oops, m_camera, m_shop, m_point, m_swap, m_vehicle, m_game, m_friends]

def messages_sheet(first, last):
    def d():
        for i, f in enumerate(MESSAGE_ICONS[first:last]):
            x, y = cell(i)
            f(x, y)
    return d

asset("UI_Icons_Messages", 1024, 1024, "Icons", messages_sheet(0, 16))
asset("UI_Icons_Messages2", 1024, 512, "Icons", messages_sheet(16, 24))
print("saved UI_Icons_Messages + 2")
