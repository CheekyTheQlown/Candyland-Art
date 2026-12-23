# The minigames' on-screen pictures (2026-12-23, PenguinoDolphino, after Butterscotch Swipe's: "Do this same review for all other
# minigames" = "All small text like 'press E to bump' should be replaced with large visuals made in GIMP"). No words (UI-STYLE).
# Drawn with the how-to cards' noob kit (kit_howto_noob.py: noob, ghost, taxi, crown...), so the stickers match the cards.
# Run inside GIMP via gimp-mcp:
#   exec(open(r'<art>/UI/Kit/scripts/kit_howto_noob.py').read()); exec(open(r'<art>/UI/Kit/scripts/kit_games.py').read())
#   build_games()        (draws + saves Icons/UI_Icons_Games1 and Icons/UI_Icons_Games2, .xcf + .png)
# Sheets: 1024 x 1024 of 256-px cells, names in UIAssets.GameIcon (both sheets in one table):
#   Games1: ButtonWriggle, ButtonThrow, ButtonCamera, ButtonBoost (round candy buttons) / Out, TimeUp, Shuffle, YourTurn /
#           Grabbed, Free, Frosted, Bonk / Splash, CrownGot, CrownLost, Strike
#   Games2: JellySplat, Safe, Geyser, Boo / PopRocks, Chewing, Full, Chicken / Honk, Tail, Perfect, Weak / Crash, Wheee,
#           ButtonFire, Reverse (Gumball Go-Round, 2026-12-23)

def g_round_button(n, i, token):
    x, y = cell(i)
    candy(n, x + 16, y + 16, 224, 224, 112, token, rim=8)
    return x, y

def g_boom(n, cx, cy, r):
    sticker(n, [(("poly", star_pts(cx, cy, r, r * 0.5, n=8, rot=0.2)), "Gold"),
                (("poly", star_pts(cx, cy, r * 0.55, r * 0.28, n=8, rot=0.6)), "Icing")], border=5, outline=4)

def g_stars(n, cx, cy, w):
    """Dizzy stars in a little arc over (cx, cy)."""
    for k, (dx, dy, r) in enumerate(((-w * 0.5, 10, 16), (0, -6, 20), (w * 0.5, 10, 16))):
        sticker("%s %d" % (n, k), [(("poly", star_pts(cx + dx, cy + dy, r, r * 0.45)), "Gold")], border=4, outline=4)

def g_down(n, cx, cy, c="Red", L=70):
    arrow(n, cx, cy - L / 2, cx, cy + L / 2, c, t=18, hw=26, hl=28, border=5)

def g_camera(n, cx, cy, k=1.0):
    sticker(n, [(("rr", cx - 70 * k, cy - 40 * k, 140 * k, 96 * k, 18 * k), "Icing"),
                (("rr", cx - 30 * k, cy - 60 * k, 60 * k, 28 * k, 8 * k), "Icing"),
                (("circ", cx, cy + 8 * k, 38 * k), "Outline"), (("circ", cx, cy + 8 * k, 26 * k), "#7FC8F8"),
                (("rr", cx + 38 * k, cy - 30 * k, 20 * k, 12 * k, 4 * k), "Gold")], border=6, outline=5)
    shape_fill(n + " shine", [("ell", cx - 14 * k, cy - 8 * k, 14 * k, 9 * k)], "White", 80)

def g_splash(n, cx, cy, k=1.0):
    drops = [(("ell", cx - 90 * k, cy - 4 * k, 180 * k, 44 * k), "#6FD3E8")]
    for dx, dy, r in ((-70, -40, 16), (-36, -70, 20), (8, -86, 18), (52, -64, 20), (84, -30, 14)):
        drops.append((("circ", cx + dx * k, cy + dy * k, r * k), "#6FD3E8"))
    sticker(n, drops, border=5, outline=4)
    shape_fill(n + " foam", [("ell", cx - 70 * k, cy + 2 * k, 140 * k, 18 * k)], "Icing", 85)

def g_frosting_splat(n, cx, cy, r, c="Pink"):
    pts = []
    for i in range(14):
        rr = r if i % 2 == 0 else r * 0.66
        a = i * math.pi / 7
        pts += [cx + math.cos(a) * rr, cy + math.sin(a) * rr]
    sticker(n, [(("poly", pts), c), (("rr", cx - r * 0.5, cy + r * 0.4, r * 0.22, r * 0.8, r * 0.11), c),
                (("rr", cx + r * 0.25, cy + r * 0.4, r * 0.2, r * 0.6, r * 0.1), c)], border=0, outline=4)
    shape_fill(n + " shine", [("ell", cx - r * 0.45, cy - r * 0.5, r * 0.45, r * 0.25)], "White", 70)

def games1():
    # 0-3: round buttons
    x, y = g_round_button("Button Wriggle", 0, "Gold")
    noob("Wriggle noob", x + 128, y + 196, 1.55, "jump", "grin")
    motion("Wriggle left", x + 40, y + 70, n_lines=3, length=34, gap=26, vertical=False)
    motion("Wriggle right", x + 182, y + 70, n_lines=3, length=34, gap=26, vertical=False)
    x, y = g_round_button("Button Throw", 1, "Pink")
    motion("Throw lines", x + 44, y + 92, n_lines=3, length=60, gap=26)
    frosting_ball("Throw ball", x + 150, y + 118, 50, "Mint")
    x, y = g_round_button("Button Camera", 2, "Blue")
    g_camera("Camera", x + 128, y + 128, 0.95)
    x, y = g_round_button("Button Boost", 3, "Purple")
    motion("Boost lines", x + 34, y + 96, n_lines=3, length=56, gap=24)
    plane("Boost plane", x + 140, y + 118, 0.85, -0.25, "Pink")
    # 4: out (falling, dizzy)
    x, y = cell(4)
    noob("Out noob", x + 104, y + 226, 1.7, "fall", "dizzy", tilt=1.2)
    g_down("Out arrow", x + 222, y + 70, "Red", 90)
    # 5: time's up
    x, y = cell(5)
    clock("Time clock", x + 128, y + 128, 92)
    burst("Time ring", x + 210, y + 50, 26, "Red")
    # 6: shuffle (two arrows swapping)
    x, y = cell(6)
    box("Shuffle box L", x + 64, y + 170, 84)
    box("Shuffle box R", x + 192, y + 170, 84)
    arc_arrow("Shuffle over", x + 64, y + 100, x + 196, y + 96, 50, "Mint", dots=5)
    arc_arrow("Shuffle under", x + 192, y + 196, x + 60, y + 200, -22, "Pink", dots=5)
    # 7: your turn (the noob points at a box, a star over its head)
    x, y = cell(7)
    noob("Turn noob", x + 82, y + 226, 1.9, "point", "grin")
    box("Turn box", x + 200, y + 226, 80)
    winner_star("Turn star", x + 82, y + 40, 32)
    # 8: grabbed (a claw holds the noob up; it wriggles)
    x, y = cell(8)
    noob("Grabbed noob", x + 128, y + 236, 1.75, "carry", "o")
    claw("Grabbed claw", x + 128, y + 0, y + 86)
    motion("Grabbed L", x + 26, y + 120, n_lines=3, length=36, gap=26)
    motion("Grabbed R", x + 196, y + 120, n_lines=3, length=36, gap=26)
    # 9: free (cheering, sparkles)
    x, y = cell(9)
    noob("Free noob", x + 128, y + 232, 2.2, "cheer", "grin")
    for k, (sx, sy, r) in enumerate(((x + 40, y + 60, 24), (x + 216, y + 70, 28), (x + 210, y + 180, 18), (x + 46, y + 170, 18))):
        sparkle("Free sparkle %d" % k, sx, sy, r, "Gold")
    # 10: frosting in the face
    x, y = cell(10)
    noob("Frosted noob", x + 128, y + 240, 2.5, "stand", "o")
    g_frosting_splat("Frosted splat", x + 116, y + 62, 52, "Pink")
    frosting_ball("Frosted ball", x + 210, y + 40, 24, "Pink")
    # 11: bonk (a chocolate ball hits the noob)
    x, y = cell(11)
    noob("Bonk noob", x + 110, y + 236, 1.9, "fall", "dizzy", tilt=-0.5)
    sticker("Bonk ball", [(("circ", x + 196, y + 64, 44), "#7A4426")], border=5, outline=4)
    shape_fill("Bonk ball shine", [("ell", x + 168, y + 36, 24, 14)], "White", 50)
    g_boom("Bonk boom", x + 148, y + 86, 30)
    # 12: splash (the river sweeps the noob back)
    x, y = cell(12)
    noob("Splash noob", x + 128, y + 186, 1.8, "fall", "o", tilt=-0.4)
    g_splash("Splash water", x + 128, y + 206, 1.15)
    # 13: you have the crown
    x, y = cell(13)
    noob("Crown noob", x + 128, y + 244, 2.1, "cheer", "grin")
    crown("Crown on", x + 128, y + 66, 84)
    sparkle("Crown sparkle", x + 210, y + 40, 22, "Gold")
    # 14: crown taken (it flies off)
    x, y = cell(14)
    noob("Lost noob", x + 96, y + 244, 2.1, "stand", "o")
    crown("Lost crown", x + 196, y + 64, 70)
    arc_arrow("Lost arc", x + 96, y + 52, x + 166, y + 56, 26, "Icing", dots=4)
    # 15: strike (a bowling ball knocks the noob over)
    x, y = cell(15)
    noob("Strike noob", x + 128, y + 236, 1.45, "fall", "dizzy", tilt=0.75)
    bowling_ball("Strike ball", x + 54, y + 192, 44)
    g_boom("Strike boom", x + 96, y + 160, 26)

def games2():
    # 0: jelly donut splat
    x, y = cell(0)
    splat("Jelly splat", x + 128, y + 128, 94)
    donut("Jelly donut", x + 128, y + 128, 66, "Pink", jelly=True)
    # 1: safe (glazed + a tick)
    x, y = cell(1)
    donut("Safe donut", x + 118, y + 134, 92, "Pink")
    ok_badge("Safe tick", x + 200, y + 200, 40)
    # 2: geyser (launched up)
    x, y = cell(2)
    vent("Geyser vent", x + 128, y + 226, 150)
    sticker("Geyser jet", [(("poly", [x + 100, y + 222, x + 156, y + 222, x + 176, y + 120, x + 80, y + 120]), "#CFEFFF")], border=0, outline=4)
    noob("Geyser noob", x + 128, y + 130, 1.35, "jump", "grin")
    # 3: boo (the ghost; candy corn flies off)
    x, y = cell(3)
    ghost("Boo ghost", x + 112, y + 120, 1.3)
    candy_corn("Boo corn 1", x + 214, y + 196, 0.9)
    candy_corn("Boo corn 2", x + 40, y + 210, 0.8)
    # 4: pop rocks (stunned)
    x, y = cell(4)
    g_boom("Pop boom", x + 128, y + 146, 84)
    for k, (dx, dy, r, c) in enumerate(((-60, -10, 16, "Pink"), (52, -24, 14, "Purple"), (-30, 60, 13, "Blue"), (60, 56, 15, "Pink"), (0, -64, 12, "Mint"))):
        sticker("Pop rock %d" % k, [(("poly", star_pts(x + 128 + dx, y + 146 + dy, r, r * 0.6, n=5, rot=k)), c)], border=3, outline=3)
    g_stars("Pop stars", x + 128, y + 36, 140)
    # 5: chewing (stuck: a marshmallow at the mouth)
    x, y = cell(5)
    noob("Chew noob", x + 112, y + 244, 2.3, "stand", "o")
    mm_marshmallow("Chew marshmallow", x + 176, y + 116, 78, bite=True)
    # 6: full (slower)
    x, y = cell(6)
    noob("Full noob", x + 100, y + 236, 2.1, "run", "o")
    g_down("Full arrow", x + 214, y + 128, "Red", 110)
    # 7: chicken bonk
    x, y = cell(7)
    mm_chicken("Chicken", x + 150, y + 232, 0.95)
    g_boom("Chicken boom", x + 50, y + 70, 34)
    # 8: honk (a cab)
    x, y = cell(8)
    taxi("Honk taxi", x + 128, y + 210, 1.35)
    g_boom("Honk boom", x + 46, y + 70, 34)
    motion("Honk lines", x + 186, y + 50, n_lines=3, length=46, gap=22)
    # 9: tail sweep
    x, y = cell(9)
    noob("Tail noob", x + 128, y + 176, 1.8, "fall", "o", tilt=-0.9)
    tail("Tail worm", x + 30, x + 236, y + 236, 22)
    motion("Tail lines", x + 12, y + 150, n_lines=3, length=48, gap=22)
    # 10: perfect fling (stars)
    x, y = cell(10)
    plane("Perfect plane", x + 128, y + 150, 1.2, -0.15, "Pink")
    for k, (sx, sy, r) in enumerate(((x + 56, y + 50, 26), (x + 128, y + 30, 32), (x + 200, y + 50, 26))):
        winner_star("Perfect star %d" % k, sx, sy, r)
    # 11: weak fling (drooping)
    x, y = cell(11)
    plane("Weak plane", x + 110, y + 120, 1.1, 0.55, "Blue")
    g_down("Weak arrow", x + 210, y + 160, "Red", 90)
    # 12: crash
    x, y = cell(12)
    plane("Crash plane", x + 120, y + 150, 1.15, 0.9, "Pink")
    g_boom("Crash boom", x + 180, y + 206, 40)
    g_stars("Crash stars", x + 110, y + 40, 120)
    games2_go_round()
    # 13: wheee (a pixy stick boost)
    x, y = cell(13)
    motion("Wheee lines", x + 18, y + 150, n_lines=3, length=64, gap=24)
    plane("Wheee plane", x + 140, y + 124, 1.15, -0.45, "Pink")
    for k, (sx, sy, r) in enumerate(((x + 56, y + 70, 20), (x + 220, y + 40, 24), (x + 216, y + 200, 18))):
        sparkle("Wheee sparkle %d" % k, sx, sy, r, "Gold")

def games2_go_round():
    """Cells 14-15 of Games2 (2026-12-23, Gumball Go-Round): the round Fire button and the Reverse sticker."""
    x, y = g_round_button("Button Fire", 14, "Mint")
    gumball_gun("Fire gun", x + 84, y + 160, 0.95, -0.55)
    gumball("Fire gumball", x + 186, y + 74, 22, "Pink", trail=False)
    g_boom("Fire puff", x + 150, y + 104, 22)
    x, y = cell(15)
    carousel("Reverse carousel", x + 128, y + 238, 130, guns=False)
    arc_arrow("Reverse one way", x + 30, y + 62, x + 226, y + 62, 34, "Mint")
    arc_arrow("Reverse other way", x + 226, y + 100, x + 30, y + 100, -20, "Pink")

def build_games():
    asset("UI_Icons_Games1", 1024, 1024, "Icons", games1)
    asset("UI_Icons_Games2", 1024, 1024, "Icons", games2)
    print("saved games")
