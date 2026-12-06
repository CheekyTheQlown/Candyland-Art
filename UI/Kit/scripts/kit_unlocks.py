# The Unlocks window's pieces (Mockup_Unlocks), drawn at 2x the size they're shown at.
# Needs gimp_ui_kit.py, kit_howto.py's part above "build everything" (save, asset, cell) and
# kit_hud.py's scaled() + LOLLIPOP loaded, plus pawn / star_pts (Mockups/scripts/howto_1.py).
#   UI_Icons_Unlocks (Icons/): 1024 x 1024, 256-px cells (names in UIAssets.UnlockIcon):
#     row 0: the tab pictures: TabNameEffects (rainbow name tag + sparkle), TabTitles (pink ribbon),
#            TabPieces (blue pawn), TabPets (chocolate paw)
#     row 1: TabTrails (lollipop comet), Close (round red candy with a white X), Arrow (mint
#            triangle pointing right: turn it 180 for left), Turntable (the plate a cosmetic stands on)
#     row 2: None (the "nothing" card: a grey ring with a red slash)
#   UI_Tab_On / UI_Tab_Off (Kit/): 256 x 256 tab shapes, flat at the bottom (they stand on the
#     window); 9-slice. On = frosting with a pink rim (the open tab), Off = cookie on a wafer edge.

def ico_tab_name_effects(x, y):
    cx, cy = x + 128, y + 132
    sticker("Name tag", [(("rr", cx - 92, cy - 40, 184, 80, 40), "Purple"),
                         (("rr", cx - 70, cy - 18, 40, 36, 18), "Gold"),
                         (("rr", cx - 20, cy - 18, 40, 36, 18), "Mint"),
                         (("rr", cx + 30, cy - 18, 40, 36, 18), "Pink"),
                         (("ell", cx - 70, cy - 34, 80, 16), "White", 45.0)], border=12, outline=8)
    sticker("Name sparkle", [(("poly", star_pts(cx + 78, cy - 52, 34, 10, n=4, rot=0)), "Gold")], border=8, outline=6)

def ico_tab_titles(x, y):
    cx, cy = x + 128, y + 128
    sticker("Ribbon", [
        (("poly", [cx - 108, cy - 10, cx - 70, cy - 10, cx - 70, cy + 54, cx - 108, cy + 54, cx - 88, cy + 22]), "#C9306F"),
        (("poly", [cx + 108, cy - 10, cx + 70, cy - 10, cx + 70, cy + 54, cx + 108, cy + 54, cx + 88, cy + 22]), "#C9306F"),
        (("rr", cx - 80, cy - 42, 160, 70, 18), "Pink"),
        (("rr", cx - 52, cy - 14, 104, 14, 7), "#FFC7E0"),
        (("ell", cx - 66, cy - 36, 70, 14), "White", 50.0)], border=12, outline=8)

def ico_tab_pieces(x, y):
    sticker("Pawn", [(sh, "Blue") for sh, _ in pawn(x + 128, y + 134, 3.6)], border=12, outline=8)

def ico_tab_pets(x, y):
    cx, cy = x + 128, y + 140
    sticker("Paw", [(("ell", cx - 48, cy - 16, 96, 78), "Choc")] +
            [(("circ", cx + dx, cy + dy, 22), "Choc") for dx, dy in [(-60, -36), (-24, -70), (24, -70), (60, -36)]] +
            [(("ell", cx - 30, cy - 6, 34, 14), "White", 35.0)], border=12, outline=8)

def ico_tab_trails(x, y):
    cx, cy = x + 158, y + 112
    sticker("Comet", [
        (("poly", [cx - 112, cy + 56, cx + 6, cy - 16, cx + 10, cy + 26]), "Mint"),
        (("poly", [cx - 100, cy + 86, cx + 2, cy + 18, cx + 18, cy + 42]), "#BFF7E8"),
        (("circ", cx, cy, 52), "Pink"), (("circ", cx, cy, 34), "Icing"), (("circ", cx, cy, 16), "Pink"),
        (("ell", cx - 30, cy - 40, 30, 14), "White", 60.0)], border=12, outline=8)

def ico_close(x, y):
    candy("Close", x + 24, y + 24, 208, 208, 104, "Red", rim=8)
    cx, cy, a, b = x + 128, y + 122, 52, 18   # an X from two thick bars
    shape_fill("Close X", [("poly", [cx - a, cy - a + b, cx - a + b, cy - a, cx, cy - b, cx + a - b, cy - a, cx + a, cy - a + b,
                                     cx + b, cy, cx + a, cy + a - b, cx + a - b, cy + a, cx, cy + b, cx - a + b, cy + a,
                                     cx - a, cy + a - b, cx - b, cy])], "White")

def ico_arrow_right(x, y):
    sticker("Arrow", [(("poly", [x + 70, y + 40, x + 210, y + 128, x + 70, y + 216]), "Mint"),
                      (("poly", [x + 84, y + 70, x + 150, y + 112, x + 84, y + 100]), "White", 50.0)], border=12, outline=8)

def ico_turntable(x, y):
    shape_fill("Turntable shadow", [("ell", x + 8, y + 150, 240, 64)], "Outline", 25, feather=10)
    shape_fill("Turntable side", [("ell", x + 12, y + 120, 232, 70)], "Wafer")
    shape_fill("Turntable top", [("ell", x + 12, y + 106, 232, 66)], "Frosting")
    shape_fill("Turntable shine", [("ell", x + 50, y + 116, 110, 18)], "White", 55)

def ico_none(x, y):
    cx, cy = x + 128, y + 128
    rl = layer("None ring")
    sel(("circ", cx, cy, 96)); sel(("circ", cx, cy, 66), "sub"); fill(rl, "#BFC4CC"); none()
    sticker("None slash", [(("poly", [cx - 74, cy + 56, cx + 56, cy - 74, cx + 74, cy - 56, cx - 56, cy + 74]), "Red")], border=10, outline=7)
    ol = layer("None ring outline"); sel(("circ", cx, cy, 96)); stroke(ol, "Outline", 6); sel(("circ", cx, cy, 66)); stroke(ol, "Outline", 6); none()

def unlocks_sheet():
    for i, f in enumerate([ico_tab_name_effects, ico_tab_titles, ico_tab_pieces, ico_tab_pets,
                           ico_tab_trails, ico_close, ico_arrow_right, ico_turntable, ico_none]):
        x, y = cell(i)
        f(x, y)

def tab_on():
    shape_fill("Tab rim", [("rr", 8, 8, 240, 290, 44)], "Pink")
    shape_fill("Tab body", [("rr", 18, 18, 220, 290, 36)], "Frosting")

def tab_off():
    shape_fill("Tab wafer", [("rr", 12, 20, 232, 290, 40)], "Wafer")
    shape_fill("Tab body", [("rr", 12, 12, 232, 280, 40)], "Cookie")

for nm, w, h, folder, fn in [
    ("UI_Icons_Unlocks", 1024, 1024, "Icons", unlocks_sheet),
    ("UI_Tab_On", 256, 256, "Kit", tab_on),
    ("UI_Tab_Off", 256, 256, "Kit", tab_off),
]:
    asset(nm, w, h, folder, fn)
    print("saved", nm)
