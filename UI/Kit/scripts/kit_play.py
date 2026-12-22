# The hub's play buttons (2026-12-22, PenguinoDolphino: "a large Play Solo and Play with Friends button
# on the bottom of the UI"; the party pads and the Party pill are gone).
# Needs gimp_ui_kit.py, howto_1.py's helpers and kit_howto.py's part above "build everything" (save,
# asset), like kit_hud.py.
#   UI_Play_Buttons (Icons/): 1024 x 768, 512 x 256 cells (names in UIAssets.PlayButton), whole candy
#   buttons with their picture (the words go on top in code, the one place buttons carry words: asked for):
#     row 0: Solo (Mint, one gumball buddy), Friends (Pink, three buddies)
#     row 1: Bots (Blue, a gumball robot: play with bots now), Players (Gold, two buddies + a ?: find real players)
#     row 2: Wait (Purple, an hourglass: keep waiting), Cancel (Red, a cross: stop searching)

PW, PH = 512, 256

def pcell(i):
    return (i % 2) * PW, (i // 2) * PH

def buddy(cx, cy, r, token, bot=False):
    """A gumball buddy: the board's default piece as a face (body, shine, eyes, smile, cheeks)."""
    s = [(("circ", cx, cy, r), token),
         (("ell", cx - r * 0.62, cy - r * 0.78, r * 0.7, r * 0.38), "White", 70.0)]
    if bot:
        s = [(("rr", cx - 4, cy - r - 26, 8, 30, 4), "#BFC4CC"), (("circ", cx, cy - r - 28, 9), "Gold")] + s
        s += [(("rr", cx - r * 0.55, cy - r * 0.32, r * 0.34, r * 0.3, 6), "Mint"),
              (("rr", cx + r * 0.21, cy - r * 0.32, r * 0.34, r * 0.3, 6), "Mint")]
    else:
        s += [(("ell", cx - r * 0.44, cy - r * 0.34, r * 0.24, r * 0.34), "Outline"),
              (("ell", cx + r * 0.2, cy - r * 0.34, r * 0.24, r * 0.34), "Outline"),
              (("circ", cx - r * 0.3, cy - r * 0.24, r * 0.07), "White"),
              (("circ", cx + r * 0.34, cy - r * 0.24, r * 0.07), "White")]
    s += [(("ell", cx - r * 0.78, cy + r * 0.02, r * 0.26, r * 0.16), "#FF9EC4"),
          (("ell", cx + r * 0.52, cy + r * 0.02, r * 0.26, r * 0.16), "#FF9EC4")]
    pts, ro, ri = [], r * 0.42, r * 0.28  # the smile: a crescent
    for k in range(9):
        a = math.radians(20 + 140 * k / 8)
        pts += [cx + math.cos(a) * ro, cy + r * 0.02 + math.sin(a) * ro]
    for k in range(9):
        a = math.radians(160 - 140 * k / 8)
        pts += [cx + math.cos(a) * ri, cy + r * 0.12 + math.sin(a) * ri * 0.8]
    s.append((("poly", pts), "Outline"))
    return s

def play_button(nm, i, token, shapes):
    x, y = pcell(i)
    candy(nm, x + 16, y + 14, PW - 32, PH - 28, 70, token, rim=8)
    sticker(nm + " picture", shapes(x + 28, y), border=10, outline=6)  # the words sit right of it (x 260..480)

def solo(x, y):
    return buddy(x + 100, y + 118, 58, "Pink")

def friends(x, y):
    return buddy(x + 70, y + 128, 40, "Blue") + buddy(x + 170, y + 128, 40, "Gold") + buddy(x + 120, y + 104, 46, "Mint")

def bots(x, y):
    return buddy(x + 100, y + 126, 54, "#BFC4CC", bot=True)

def players(x, y):
    q = [(("circ", x + 172, y + 84, 26), "White"),
         (("poly", [x + 160, y + 76, x + 172, y + 66, x + 186, y + 74, x + 186, y + 86, x + 176, y + 94,
                    x + 176, y + 102, x + 166, y + 102, x + 166, y + 90, x + 176, y + 82, x + 170, y + 76]), "Gold")]
    return buddy(x + 70, y + 136, 44, "Pink") + buddy(x + 140, y + 146, 40, "Blue") + q

def wait(x, y):
    cx, top, bot = x + 110, y + 44, y + 210
    return [(("rr", cx - 56, top - 8, 112, 18, 8), "Choc"), (("rr", cx - 56, bot - 10, 112, 18, 8), "Choc"),
            (("poly", [cx - 44, top + 8, cx + 44, top + 8, cx + 6, (top + bot) / 2, cx - 6, (top + bot) / 2]), "#DFF8FF"),
            (("poly", [cx - 6, (top + bot) / 2, cx + 6, (top + bot) / 2, cx + 44, bot - 8, cx - 44, bot - 8]), "#DFF8FF"),
            (("poly", [cx - 26, top + 34, cx + 26, top + 34, cx + 4, (top + bot) / 2 - 4, cx - 4, (top + bot) / 2 - 4]), "Gold"),
            (("poly", [cx, bot - 46, cx + 36, bot - 10, cx - 36, bot - 10]), "Gold")]

def cancel(x, y):
    cx, cy, L, T = x + 110, y + 126, 62, 18
    out = []
    for a in (math.pi / 4, -math.pi / 4):
        c, s_ = math.cos(a), math.sin(a)
        pts = []
        for dx, dy in ((-L, -T), (L, -T), (L, T), (-L, T)):
            pts += [cx + dx * c - dy * s_, cy + dx * s_ + dy * c]
        out.append((("poly", pts), "Icing"))
    return out

def play_sheet():
    play_button("Solo", 0, "Mint", solo)
    play_button("Friends", 1, "Pink", friends)
    play_button("Bots", 2, "Blue", bots)
    play_button("Players", 3, "Gold", players)
    play_button("Wait", 4, "Purple", wait)
    play_button("Cancel", 5, "Red", cancel)

asset("UI_Play_Buttons", 1024, 768, "Icons", play_sheet)
print("saved UI_Play_Buttons")
