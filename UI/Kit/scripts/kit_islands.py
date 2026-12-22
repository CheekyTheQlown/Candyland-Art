# The island icons + the fun achievements' pictures (Gumdrop, 2026-12-22, island cosmetics batch).
# PenguinoDolphino: "make a signature trail on theme from each island. Use GIMP to create some sort of signature icon for each trail so
# that the trail is just a colorful glowing trail dropping small images down." UI-STYLE.md stickers (die-cut: icing border, outline).
# Needs the same helpers as kit_messages.py loaded first (see its header) and kit_messages.py's functions (it reuses some).
#   Icons/Islands/Island_<Id>.png (256 x 256 each, one image per island: a Roblox ParticleEmitter can only use a whole image): the
#     falling pictures of the island trails, and the island badge (Unlocks cards, the island achievements). UIAssets.IslandIcon.
#   UI_Icons_Achievements2 (Icons/, 1024 x 512): ach_event_fan ach_shortcut_pro ach_molasses_magnet ach_big_spender /
#     ach_sweet_saver ach_marathon. UIAssets.Achievement.

def i_quarry(x, y):  # a birthday cake slice with a candle
    cx, cy = x + 128, y + 158
    sticker("Cake slice", [(("poly", [cx - 100, cy - 20, cx + 100, cy - 60, cx + 100, cy + 70, cx - 100, cy + 70]), "#F7DDB0"),
                           (("poly", [cx - 100, cy - 20, cx + 100, cy - 60, cx + 100, cy - 30, cx - 100, cy + 8]), "Pink"),
                           (("poly", [cx - 100, cy + 28, cx + 100, cy + 22, cx + 100, cy + 38, cx - 100, cy + 44]), "Pink"),
                           (("rr", cx + 10, cy - 104, 20, 58, 8), "Blue"),
                           (("ell", cx + 4, cy - 136, 32, 40), "Gold")], border=B, outline=O)

def i_meadows(x, y):  # a marshmallow
    cx, cy = x + 128, y + 128
    sticker("Marshmallow", [(("rr", cx - 84, cy - 70, 168, 150, 48), "Icing"),
                            (("ell", cx - 84, cy - 96, 168, 64), "White"),
                            (("ell", cx - 60, cy - 86, 120, 40), "#FFE3EE"),
                            (("rr", cx - 70, cy + 20, 140, 40, 20), "#F4E6D6")], border=B, outline=O)

def i_mines(x, y):  # a gold nugget
    cx, cy = x + 128, y + 136
    sticker("Nugget", [(("poly", [cx - 96, cy + 10, cx - 60, cy - 70, cx + 20, cy - 92, cx + 90, cy - 40, cx + 100, cy + 40,
                                  cx + 30, cy + 80, cx - 60, cy + 70]), "Gold"),
                       (("poly", [cx - 50, cy - 50, cx + 16, cy - 70, cx + 40, cy - 20, cx - 20, cy]), shade("Gold")["Light"]),
                       (("poly", [cx + 40, cy + 10, cx + 90, cy - 10, cx + 70, cy + 50, cx + 20, cy + 60]), shade("Gold")["Deep"]),
                       (("ell", cx - 36, cy - 44, 30, 16), "White", 70.0)], border=B, outline=O)

def i_junction(x, y):  # two jelly beans
    cx, cy = x + 128, y + 128
    sticker("Bean back", [(("ell", cx - 40, cy - 100, 110, 160), "Green"), (("ell", cx - 10, cy - 84, 30, 50), "White", 50.0)], border=B, outline=O)
    sticker("Bean front", [(("ell", cx - 104, cy - 30, 170, 110), "Pink"), (("ell", cx - 80, cy - 18, 60, 26), "White", 55.0)], border=B, outline=O)

def i_springs(x, y):  # soda bubbles
    cx, cy = x + 120, y + 140
    sticker("Bubble", [(("circ", cx, cy, 86), "#9FE4FF"), (("circ", cx + 8, cy + 8, 70), "#C8F1FF"),
                       (("ell", cx - 56, cy - 60, 46, 28), "White", 85.0)], border=B, outline=O)
    sticker("Bubble small", [(("circ", cx + 92, cy - 92, 28), "#9FE4FF"), (("ell", cx + 76, cy - 108, 16, 10), "White", 85.0)], border=8, outline=6)

def i_tundra(x, y):  # a sour gummy worm, curled
    cx, cy = x + 128, y + 140
    sticker("Worm", [(arc(cx, cy, 96, 66, 150, 390), "#FF8A3D"), (arc(cx, cy, 66, 38, 150, 390), "Green")], border=B, outline=O)
    sticker("Worm head", [(("circ", cx - 80, cy + 50, 34), "#FF8A3D"), (("circ", cx - 90, cy + 42, 7), "Outline"),
                          (("circ", cx - 68, cy + 42, 7), "Outline")], border=8, outline=6)

def i_sundae(x, y):  # a little rocket
    cx, cy = x + 128, y + 116
    sticker("Rocket", [(("poly", [cx - 70, cy + 70, cx - 40, cy + 20, cx - 40, cy + 80]), "Red"),
                       (("poly", [cx + 70, cy + 70, cx + 40, cy + 20, cx + 40, cy + 80]), "Red"),
                       (("rr", cx - 42, cy - 50, 84, 140, 40), "Icing"),
                       (("poly", [cx - 42, cy - 36, cx, cy - 92, cx + 42, cy - 36]), "Red"),
                       (("circ", cx, cy + 6, 24), "#7FD0FF"),
                       (("poly", [cx - 24, cy + 90, cx + 24, cy + 90, cx, cy + 116]), "Gold")], border=B, outline=O)

def i_city(x, y):  # a candy apple on a stick
    cx, cy = x + 128, y + 146
    sticker("Apple", [(("rr", cx - 9, cy - 130, 18, 80, 8), "#E7C48F"),
                      (("circ", cx - 34, cy, 72), "Red"), (("circ", cx + 34, cy, 72), "Red"),
                      (("ell", cx + 10, cy - 98, 60, 30), "Green"),
                      (("ell", cx - 74, cy - 46, 40, 26), "White", 70.0)], border=B, outline=O)

def i_airport(x, y):  # a little plane
    cx, cy = x + 128, y + 128
    sticker("Plane", [(("poly", [cx - 20, cy - 10, cx + 30, cy - 10, cx - 10, cy - 100, cx - 40, cy - 100]), "Blue"),
                      (("poly", [cx - 20, cy + 10, cx + 30, cy + 10, cx - 10, cy + 100, cx - 40, cy + 100]), "Blue"),
                      (("rr", cx - 110, cy - 26, 210, 52, 26), "Icing"),
                      (("poly", [cx - 110, cy - 10, cx - 90, cy - 70, cx - 66, cy - 70, cx - 70, cy - 10]), "Pink"),
                      (("circ", cx + 70, cy - 4, 10), "#7FD0FF"), (("circ", cx + 40, cy - 4, 10), "#7FD0FF"),
                      (("circ", cx + 10, cy - 4, 10), "#7FD0FF")], border=B, outline=O)

def i_manor(x, y):  # a friendly ghost
    cx, cy = x + 128, y + 128
    body = [(("rr", cx - 74, cy - 96, 148, 170, 74), "#F4EEFF")]
    for k in range(4):
        body.append((("circ", cx - 56 + k * 37, cy + 74, 20), "#F4EEFF"))
    body += [(("ell", cx - 38, cy - 40, 22, 34), "Outline"), (("ell", cx + 16, cy - 40, 22, 34), "Outline"),
             (("ell", cx - 16, cy + 4, 32, 14), "Purple"), (("ell", cx - 54, cy - 80, 36, 20), "White", 80.0)]
    sticker("Ghost", body, border=B, outline=O)

def i_glaze(x, y):  # a sprinkle donut
    cx, cy = x + 128, y + 128
    sp = []
    for k, (a, c) in enumerate([(20, "Gold"), (80, "Blue"), (140, "Green"), (200, "White"), (260, "Gold"), (320, "Blue")]):
        r = math.radians(a); px, py = cx + math.cos(r) * 64, cy + math.sin(r) * 64
        sp.append((("rr", px - 12, py - 5, 24, 10, 5), c))
    sticker("Donut", [(("circ", cx, cy, 104), "#E3A866"), (("circ", cx, cy - 4, 92), "Pink")] + sp +
            [(("circ", cx, cy, 30), "Icing")], border=B, outline=O)

def i_beach(x, y):  # a seashell
    cx, cy = x + 128, y + 150
    pts = [cx, cy + 60]
    for k in range(9):
        a = math.radians(200 + k * 17.5)
        pts += [cx + math.cos(a) * 110, cy + math.sin(a) * 110]
    shapes = [(("poly", pts), "#FFC27A")]
    for k in range(1, 8):
        a = math.radians(200 + k * 17.5)
        shapes.append((("poly", [cx - 3, cy + 56, cx + 3, cy + 56, cx + math.cos(a) * 104 + 5, cy + math.sin(a) * 104,
                                 cx + math.cos(a) * 104 - 5, cy + math.sin(a) * 104]), shade("Gold")["Deep"]))
    shapes.append((("rr", cx - 30, cy + 44, 60, 30, 12), "#FFB0C8"))
    sticker("Shell", shapes, border=B, outline=O)

def i_castle(x, y):  # a crown
    cx, cy = x + 128, y + 140
    sticker("Crown", [(("poly", [cx - 100, cy + 50, cx - 100, cy - 70, cx - 50, cy - 10, cx, cy - 96, cx + 50, cy - 10,
                                 cx + 100, cy - 70, cx + 100, cy + 50]), "Gold"),
                      (("rr", cx - 100, cy + 30, 200, 36, 10), shade("Gold")["Deep"]),
                      (("circ", cx, cy + 48, 14), "Red"), (("circ", cx - 56, cy + 48, 11), "Blue"), (("circ", cx + 56, cy + 48, 11), "Green"),
                      (("circ", cx, cy - 96, 14), "Pink"), (("circ", cx - 100, cy - 70, 12), "Pink"), (("circ", cx + 100, cy - 70, 12), "Pink"),
                      (("ell", cx - 70, cy - 30, 36, 18), "White", 70.0)], border=B, outline=O)

ISLAND_ICONS = [("Quarry", i_quarry), ("Meadows", i_meadows), ("Mines", i_mines), ("Junction", i_junction), ("Springs", i_springs),
                ("Tundra", i_tundra), ("Sundae", i_sundae), ("City", i_city), ("Airport", i_airport), ("Manor", i_manor),
                ("Glaze", i_glaze), ("Beach", i_beach), ("Castle", i_castle)]

# ---------- the fun achievements ----------
def a_event_fan(x, y):
    m_party(x, y)

def a_shortcut_pro(x, y):  # a rainbow
    cx, cy = x + 128, y + 170
    sticker("Rainbow", [(arc(cx, cy, 112, 92, 180, 360), "Red"), (arc(cx, cy, 92, 72, 180, 360), "Gold"),
                        (arc(cx, cy, 72, 52, 180, 360), "Green"), (arc(cx, cy, 52, 32, 180, 360), "Blue")], border=B, outline=O)
    sticker("Cloud", [(("circ", cx - 92, cy + 4, 30), "White"), (("circ", cx + 92, cy + 4, 30), "White")], border=8, outline=6)

def a_molasses_magnet(x, y):  # a honey pot, dripping
    cx, cy = x + 128, y + 140
    sticker("Pot", [(("circ", cx, cy + 10, 84), "#E39A3B"), (("rr", cx - 70, cy - 90, 140, 40, 18), "#C77A25"),
                    (("poly", [cx - 84, cy - 56, cx + 84, cy - 56, cx + 80, cy - 20, cx + 40, cy - 10, cx + 30, cy + 30, cx + 16, cy - 8,
                               cx - 20, cy - 10, cx - 40, cy + 20, cx - 56, cy - 14, cx - 80, cy - 20]), "Gold"),
                    (("ell", cx - 60, cy + 10, 34, 50), "White", 50.0)], border=B, outline=O)

def a_big_spender(x, y):
    m_shop(x, y)
    sticker("Gold star", [(("poly", star_pts(x + 200, y + 56, 44, 20)), "Gold")], border=8, outline=6)

def a_sweet_saver(x, y):  # a big lollipop with gold sparkles
    m_lollipop(x, y)
    sticker("Sparkle 1", [(("poly", star_pts(x + 206, y + 60, 34, 12, 4)), "Gold")], border=6, outline=5)
    sticker("Sparkle 2", [(("poly", star_pts(x + 48, y + 196, 26, 9, 4)), "Gold")], border=6, outline=5)

def a_marathon(x, y):  # a clock
    cx, cy = x + 128, y + 136
    sticker("Clock", [(("circ", cx - 70, cy - 86, 26), "Red"), (("circ", cx + 70, cy - 86, 26), "Red"),
                      (("circ", cx, cy, 100), "Blue"), (("circ", cx, cy, 80), "Icing"),
                      (("rr", cx - 7, cy - 62, 14, 68, 7), "Outline"), (("rr", cx - 4, cy - 7, 54, 14, 7), "Outline"),
                      (("circ", cx, cy, 12), "Red")], border=B, outline=O)

FUN = [a_event_fan, a_shortcut_pro, a_molasses_magnet, a_big_spender, a_sweet_saver, a_marathon]

def fun_sheet():
    for i, f in enumerate(FUN):
        x, y = cell(i)
        f(x, y)

for name, f in ISLAND_ICONS:
    asset("Island_" + name, 256, 256, "Icons/Islands", (lambda f=f: f(0, 0)))
asset("UI_Icons_Achievements2", 1024, 512, "Icons", fun_sheet)
print("saved 13 island icons + UI_Icons_Achievements2")
