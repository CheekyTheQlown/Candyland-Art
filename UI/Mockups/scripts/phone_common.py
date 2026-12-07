# Phone mockups (Gumdrop, 2026-12-06): shared helpers. Run after gimp_ui_kit.py and candy_digits.py
# (function part). Everything is laid out in phone points (the small phone: 800 x 360 landscape,
# Samsung Galaxy A06) and drawn at K = 2x, so each screen image is 1600 x 720.
K = 2
PW, PH = 800, 360
ART = r'C:/Users/Thursday/Documents/Projects/Candyland-Art/UI/'
SCR = r'C:/Users/Thursday/AppData/Local/Temp/claude/s/512996862322/scratchpad/phone/'

def R(x, y, w, h, r):
    return ("rr", x * K, y * K, w * K, h * K, r * K)

def CI(cx, cy, r):
    return ("circ", cx * K, cy * K, r * K)

def T(name, s, x, y, size, c="White", outline="Outline", ow=2, anchor="center"):
    return text(name, s, x * K, y * K, size * K, c, outline, ow * K, anchor)

def NUM(name, s, cx, cy, size, token, on_light=True):
    candy_number(name, s, cx * K, cy * K, size * K, token, on_light)

def CANDY(name, x, y, w, h, r, token, rim=3):
    candy(name, x * K, y * K, w * K, h * K, r * K, token, rim=rim * K)

def PANEL(name, x, y, w, h, r=20, base="Wafer", body="Frosting"):
    frosting_panel(name, x * K, y * K, w * K, h * K, r * K, base, body)

def CARD(name, x, y, w, h, r=14, body="Cookie"):
    shape_fill(name + " base", [R(x, y + 3, w, h, r)], "Wafer")
    shape_fill(name + " body", [R(x, y, w, h, r)], body)

def RING(name, shape, c, width):
    l = layer(name); sel(shape); stroke(l, c, width * K); none()
    return l

def pic(name, path, ox, oy, cs, x, y, w, h=None, flip=False):
    """A cell (ox, oy, size cs) of a PNG sheet, placed at x, y (phone points) and sized w x h."""
    h = h or w
    l = Gimp.file_load_layer(Gimp.RunMode.NONINTERACTIVE, img, Gio.File.new_for_path(ART + path))
    img.insert_layer(l, parent, 0)
    l.set_name(name)
    if cs:
        l.resize(cs, cs, -ox, -oy)
    l.scale(int(w * K), int(h * K), False)
    if flip:
        l.transform_flip_simple(Gimp.OrientationType.HORIZONTAL, True, 0)
    l.set_offsets(int(x * K), int(y * K))
    return l

SHEETS = {
    "Icon": ("Icons/UI_Icons_Common.png", ["Mouse", "Space", "E", "WASD", "Tap", "Joystick", "TouchButton", "PadA",
                                            "PadX", "PadR2", "PadStick", "Arrow", "Check", "BadgeCheck", "BadgeRound", "Pawn"]),
    "Hud": ("Icons/UI_Icons_HUD.png", ["ButtonUnlocks", "ButtonAchievements", "ButtonView", "ButtonOptions",
                                         "Lollipop", "Star", "TurnArrow", "Badge", "Gumball", "Sparkle", "Home", "Lock"]),
    "Unlock": ("Icons/UI_Icons_Unlocks.png", ["TabNameEffects", "TabTitles", "TabBoardPieces", "TabPets",
                                                "TabTrails", "Close", "Arrow", "Turntable", "None"]),
}

def icon(sheet, cell, x, y, w, flip=False):
    path, names = SHEETS[sheet]
    i = names.index(cell)
    return pic("%s %s" % (sheet, cell), path, (i % 4) * 256, (i // 4) * 256, 256, x, y, w, flip=flip)

def background(path, dim=0):
    bg = Gimp.file_load_layer(Gimp.RunMode.NONINTERACTIVE, img, Gio.File.new_for_path(SCR + path))
    img.insert_layer(bg, None, 0)
    bg.set_name("Game (screenshot, not part of the UI)")
    bg.scale(PW * K, int(PW * K * bg.get_height() / bg.get_width()), False)
    bg.set_offsets(0, -(bg.get_height() - PH * K) // 2)
    if dim:
        shape_fill("Dim", [("rect", 0, 0, PW * K, PH * K)], "Outline", dim)

def roblox_top():
    """Roblox's own top-left buttons (menu, chat): not ours, keep that corner free."""
    group("Roblox: top-left menu + chat (not ours)")
    for i, x in enumerate((10, 58)):
        shape_fill("Roblox button %d" % i, [R(x, 8, 42, 42, 12)], "Outline", 55)
    shape_fill("Roblox logo", [("poly", [31 * K, 18 * K, 41 * K, 29 * K, 31 * K, 40 * K, 21 * K, 29 * K])], "White")
    shape_fill("Roblox logo hole", [R(28.5, 26.5, 5, 5, 1)], "#555555")
    shape_fill("Chat bubble", [R(68, 19, 22, 15, 5), ("poly", [72 * K, 33 * K, 80 * K, 33 * K, 72 * K, 40 * K])], "White")
    end_group()

def roblox_touch():
    """Roblox's touch controls while you can walk: joystick (bottom left, wherever the thumb lands) and jump."""
    group("Roblox: joystick + jump (not ours)")
    shape_fill("Joystick ring", [CI(105, 280, 54)], "White", 22)
    RING("Joystick ring edge", CI(105, 280, 54), "White", 2)
    shape_fill("Joystick knob", [CI(105, 280, 22)], "White", 45)
    shape_fill("Jump button", [CI(718, 292, 38)], "Outline", 40)
    RING("Jump button edge", CI(718, 292, 38), "White", 2)
    shape_fill("Jump arrow", [("poly", [700 * K, 300 * K, 718 * K, 278 * K, 736 * K, 300 * K, 730 * K, 305 * K, 718 * K, 290 * K, 706 * K, 305 * K])], "White")
    end_group()

def lollipop_counter(amount="1,250"):
    """Top right, in the free part of Roblox's top row; stays bright over windows."""
    group("Lollipop counter (top layer)")
    shape_fill("Counter base", [R(672, 10, 118, 38, 19)], "Wafer")
    shape_fill("Counter body", [R(672, 8, 118, 38, 19)], "Frosting")
    RING("Counter rim", R(672, 8, 118, 38, 19), "Icing", 2)
    icon("Hud", "Lollipop", 652, 2, 48)
    NUM("Counter digits", amount, 740, 27, 24, "Pink")
    end_group()

def callout(n, x, y):
    shape_fill("Note %d" % n, [CI(x, y, 11)], "Outline")
    T("Note %d number" % n, str(n), x, y - 1, 14, "Gold", None)

def save(name):
    flush()
    base = ART + "Mockups/" + name
    Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, img, Gio.File.new_for_path(base + ".xcf"), None)
    notes = [l for l in img.get_layers() if l.get_name().startswith("Notes")]
    for l in notes:
        l.set_visible(True)
    Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, img.duplicate(), Gio.File.new_for_path(base + "_numbered.png"), None)
    for l in notes:
        l.set_visible(False)
    Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, img.duplicate(), Gio.File.new_for_path(base + ".png"), None)
    print("saved", name)

print("phone helpers loaded")
