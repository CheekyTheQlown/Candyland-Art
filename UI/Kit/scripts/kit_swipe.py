# Butterscotch Swipe's on-screen pictures (2026-12-23, PenguinoDolphino: "Make a GIMP image of a helicopter bumping and make it appear as a
# cooldown button. All small text like 'press E to bump' should be replaced with large visuals made in GIMP."). No words (UI-STYLE).
# Needs gimp_ui_kit.py, howto_1.py's helpers (star_pts) and kit_howto.py's part above "build everything" (save, asset, cell, C).
#   Icons/UI_Icons_Swipe.png: 1024 x 1024, 256-px cells (names in UIAssets.SwipeIcon):
#     row 0: ButtonBump (red hard candy: a blue copter rams a mint one, a gold boom between them), ButtonBumpPressed (the same, sunk:
#            no thickness), Fly (a copter with four mint arrows), Hook (a copter drops its candy-cane hook onto a sunhat)
#     row 1: Stunned (a tipped copter, dizzy stars round its rotor), Bumped (a copter knocked away: boom, speed lines),
#            Seagull, BeachBall

def rot_pts(pts, a, cx=0.0, cy=0.0):
    c, s = math.cos(a), math.sin(a)
    out = []
    for i in range(0, len(pts), 2):
        x, y = pts[i], pts[i + 1]
        out += [cx + x * c - y * s, cy + x * s + y * c]
    return out

def oval(cx, cy, rx, ry, n=28):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        pts += [cx + math.cos(a) * rx, cy + math.sin(a) * ry]
    return pts

def copter(body, ox, oy, k=1.0, tilt=0.0, flip=False, rotor=True):
    """A side-on candy copter facing right (flip: left), around its body's middle, k = scale, tilt = radians (nose down when +)."""
    f = -1 if flip else 1
    def P(pts):
        pts = [p * f if i % 2 == 0 else p for i, p in enumerate(pts)]
        return ("poly", rot_pts([v * k for v in pts], tilt * f, ox, oy))
    deep = shade(body)["Deep"]
    out = [
        (P([-22, -7, -66, -4, -66, 3, -22, 7]), body),                 # tail boom
        (P([-70, -19, -58, -19, -55, 5, -70, 5]), deep),               # tail fin
        (P(oval(-62, -1, 5, 5, 12)), "Gold"),                           # gumdrop on the tail
        (P([-13, 18, -8, 18, -8, 29, -13, 29]), "Outline"),            # skid legs
        (P([11, 18, 16, 18, 16, 29, 11, 29]), "Outline"),
        (P([-26, 27, 28, 27, 31, 31, -26, 31]), "Outline"),            # skid
        (P(oval(0, 0, 31, 23)), body),                                  # body
        (P([-31, 2, 31, 2, 29, 9, -29, 9]), deep),                      # a stripe round it
        (P(oval(13, -6, 13, 11, 20)), "#BDEBFF"),                       # window
        (P(oval(9, -11, 5, 3, 12)), "White"),                           # its shine
        (P(oval(-12, -12, 9, 4, 14)), "White", 55.0),                   # body shine
    ]
    if rotor:
        out += [
            (P([-3, -31, 3, -31, 3, -21, -3, -21]), "Outline"),        # mast
            (P([-46, -37, 46, -37, 46, -31, -46, -31]), "#5A4650"),    # blades
            (P(oval(0, -34, 6, 5, 12)), "Red"),                         # hub
        ]
    return out

def boom(cx, cy, r, inner=0.45):
    return [(("poly", star_pts(cx, cy, r, r * inner, n=8, rot=0.2)), "Gold"),
            (("poly", star_pts(cx, cy, r * 0.55, r * 0.26, n=8, rot=0.6)), "White")]

def bump_picture(cx, cy, k):
    """A blue copter rams a mint one: a gold boom where they meet, the mint one tipped back, knocked away (2nd draft: bigger, closer,
    blue + mint so they stand out on the red candy, everything inside the circle)."""
    out = copter("Blue", cx - 42 * k, cy + 10 * k, 0.84 * k, tilt=0.22)
    out += copter("Mint", cx + 42 * k, cy - 4 * k, 0.84 * k, tilt=-0.45, flip=True)
    out += boom(cx, cy, 30 * k)
    return out

def pressed_candy(name, x, y, w, h, r, token, rim=8):
    """The button held down: drawn sunk (no thickness edge, a little lower, no drop shadow)."""
    s = shade(token)
    t = max(6, int(h * 0.1))
    body = layer(name + " body")
    sel(("rr", x, y + t, w, h - t, r))
    grad(body, s["Base"], s["Light"], x, y + t, x, y + h)  # lit from below: pushed in
    none()
    rl = layer(name + " rim")
    sel(("rr", x, y + t, w, h - t, r))
    stroke(rl, "Icing", rim)
    none()

def swipe_sheet():
    # 0, 1: the Bump button (round), and pressed
    x, y = cell(0)
    candy("Button Bump", x + 16, y + 16, 224, 224, 112, "Red", rim=8)
    sticker("Bump picture", bump_picture(x + 128, y + 118, 1.0), border=9, outline=6)
    x, y = cell(1)
    pressed_candy("Button Bump pressed", x + 16, y + 16, 224, 224, 112, "Red", rim=8)
    sticker("Bump picture pressed", bump_picture(x + 128, y + 132, 0.95), border=9, outline=6)
    # 2: fly (a copter with four arrows)
    x, y = cell(2)
    cx, cy = x + 128, y + 132
    arrows = []
    for a in (0, math.pi / 2, math.pi, -math.pi / 2):
        arrows.append((("poly", rot_pts([86, 0, 60, -22, 60, -9, 42, -9, 42, 9, 60, 9, 60, 22], a, cx, cy)), "Mint"))
    sticker("Fly", arrows + copter("Pink", cx, cy + 4, 0.95), border=10, outline=7)
    # 3: drop the hook onto a sunhat
    x, y = cell(3)
    cx = x + 128
    parts = copter("Pink", cx, y + 62, 0.95)
    parts += [(("rr", cx - 3, y + 90, 6, 70, 3), "Icing"),                       # rope
              (("rr", cx - 7, y + 150, 14, 34, 7), "White"),                     # hook shank
              (("poly", [cx - 7, y + 176, cx + 22, y + 176, cx + 26, y + 196, cx + 14, y + 200, cx + 10, y + 188, cx - 7, y + 188]), "Red"),
              (("ell", cx - 58, y + 206, 116, 26), "#F0D080"),                    # the sunhat: brim
              (("ell", cx - 30, y + 186, 60, 34), "#F0D080"),                     # crown
              (("rr", cx - 30, y + 204, 60, 9, 4), "Pink")]                       # ribbon
    for i, yy in enumerate((y + 112, y + 134)):                                    # "down" arrows
        parts.append((("poly", [cx + 44, yy, cx + 64, yy, cx + 54, yy + 14]), "Mint"))
    sticker("Hook", parts, border=10, outline=7)
    # 4: stunned (tipped, dizzy stars round the rotor)
    x, y = cell(4)
    cx, cy = x + 128, y + 150
    parts = copter("Pink", cx, cy, 1.15, tilt=0.45)
    for sx, sy, r in ((cx - 70, y + 62, 20), (cx - 4, y + 34, 25), (cx + 64, y + 56, 19)):   # dizzy stars
        parts.append((("poly", star_pts(sx, sy, r, r * 0.45)), "Gold"))
    for sx, sy in ((cx - 36, y + 44), (cx + 32, y + 40)):                                    # swirls between them
        parts.append((("circ", sx, sy, 9), "Purple"))
        parts.append((("circ", sx, sy, 4), "White"))
    sticker("Stunned", parts, border=10, outline=7)
    # 5: bumped (knocked away)
    x, y = cell(5)
    cx, cy = x + 140, y + 130
    parts = boom(x + 62, y + 126, 44)
    for dy, ln in ((-44, 50), (-14, 66), (16, 44)):
        parts.append((("rr", x + 96, cy + dy, ln, 10, 5), "White"))
    parts += copter("Pink", cx + 28, cy - 6, 1.05, tilt=-0.55, flip=True)
    sticker("Bumped", parts, border=10, outline=7)
    # 6: a seagull (gliding)
    x, y = cell(6)
    cx, cy = x + 128, y + 136
    gull = [(("poly", [cx - 6, cy - 6, cx - 104, cy - 52, cx - 92, cy - 30, cx - 20, cy + 10]), "#B8C0CC"),   # wings
            (("poly", [cx + 6, cy - 6, cx + 104, cy - 52, cx + 92, cy - 30, cx + 20, cy + 10]), "#B8C0CC"),
            (("poly", oval(cx, cy + 6, 46, 26)), "White"),                                                 # body
            (("poly", [cx - 44, cy + 2, cx - 74, cy - 8, cx - 70, cy + 20]), "#B8C0CC"),                  # tail
            (("circ", cx + 40, cy - 12, 22), "White"),                                                    # head
            (("poly", [cx + 58, cy - 12, cx + 92, cy - 4, cx + 58, cy - 2]), "Gold"),                     # beak
            (("circ", cx + 46, cy - 18, 5), "Outline")]
    sticker("Seagull", gull, border=10, outline=7)
    # 7: a beach ball
    x, y = cell(7)
    cx, cy, r = x + 128, y + 128, 96
    ball = [(("circ", cx, cy, r), "White")]
    for i, c in enumerate(("Pink", "Gold", "Blue")):
        a0 = -math.pi / 2 + i * 2 * math.pi / 3
        pts = [cx, cy]
        for kk in range(13):
            a = a0 + kk * (math.pi / 3) / 12
            pts += [cx + math.cos(a) * r, cy + math.sin(a) * r]
        ball.append((("poly", pts), c))
    ball += [(("circ", cx, cy, 18), "White"), (("ell", cx - 58, cy - 72, 50, 24), "White", 60.0)]
    sticker("Beach ball", ball, border=10, outline=8)
