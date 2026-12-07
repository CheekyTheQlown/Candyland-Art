# Phone mockup 3: the minigame how-to card on a small phone (800 x 360). Needs phone_common.py loaded first.
img = start(PW * K, PH * K)
background("bg_jelly.jpg", dim=35)
roblox_top()  # joystick + jump hidden while the card is up
JB = "Minigames/UI_Minigame_Jellybean.png"

group("Card")
PANEL("Card", 8, 56, 784, 296, 20)
end_group()

# 1. Title ribbon in Roblox's top row (the HUD's own banner hides while the card is up)
group("Title: minigame picture + name")
pink = shade("Pink")
for side in (-1, 1):
    tx = 250 if side < 0 else 518
    pts = [tx, 14, tx + 32, 14, tx + 32, 46, tx, 46, tx + 10, 30] if side < 0 else [tx, 14, tx + 32, 14, tx + 22, 30, tx + 32, 46, tx, 46]
    shape_fill("Ribbon tail %d" % side, [("poly", [v * K for v in pts])], pink["Deep"])
CANDY("Ribbon", 264, 6, 272, 38, 19, "Pink")
T("Ribbon text", "Jellybean Crane Catch", 400, 24, 19)
sticker("Picture badge", [(CI(218, 28, 25), "Icing")], border=0, outline=3)
pic("Minigame picture", JB, 512, 512, 256, 196, 6, 44)
end_group()

# 2. Controls for this device: a tap
group("Controls (touch)")
shape_fill("Controls pill", [R(300, 64, 200, 32, 16)], "Cookie")
icon("Icon", "Tap", 304, 60, 40)
T("Controls text", "drop the hook", 418, 80, 16, "Ink", None)
end_group()

# 3. Three steps: bigger pictures and text
group("Steps")
STEPS = [("Your crane's hook sweeps", "over the rails", 0, 0),
         ("Drop it on a carriage", "to grab it", 512, 0),
         ("+1 lollipop per carriage", "(purple ones go boom!)", 0, 512)]
for i, (l1, l2, ox, oy) in enumerate(STEPS):
    x, y = 22 + i * 265, 104
    CARD("Step %d" % i, x, y, 226, 166, 16)
    pic("Step %d picture" % i, JB, ox, oy, 512, x + 55, y + 6, 116)
    T("Step %d line 1" % i, l1, x + 113, y + 133, 14, "Ink", None)
    T("Step %d line 2" % i, l2, x + 113, y + 151, 14, "Ink", None)
    sticker("Step %d number badge" % i, [(CI(x + 6, y + 6, 15), "Icing")], border=0, outline=2)
    NUM("Step %d number" % i, str(i + 1), x + 6, y + 7, 19, "Pink")
    if i < 2:
        icon("Unlock", "Arrow", x + 229, y + 66, 34)
end_group()

# 4. Got it + who's ready
group("Got it + players ready")
CANDY("Got it", 318, 278, 164, 46, 20, "Green")
T("Got it text", "Got it!", 384, 299, 20)
icon("Icon", "BadgeCheck", 432, 285, 30)
for i, (seat, ready) in enumerate([("PieceRed", True), ("PieceBlue", True), ("PieceGreen", False), ("PieceYellow", False)]):
    cx = 510 + i * 30
    shape_fill("Ready %d" % i, [CI(cx, 301, 12)], seat, 100 if ready else 35)
    RING("Ready %d rim" % i, CI(cx, 301, 12), "Icing", 2)
    if ready:
        icon("Icon", "BadgeCheck", cx + 2, 296, 16)
end_group()

# 5. Time left: the candy rope
pic("Rope timer", "Kit/UI_Timer_Rope.png", 0, 0, 0, 306, 326, 188, 23)

notes = group("Notes (numbered callouts, hide for the clean mockup)")
for n, x, y in [(1, 182, 12), (2, 294, 64), (3, 16, 186), (4, 310, 278), (5, 296, 332)]:
    callout(n, x, y)
end_group()
notes.set_visible(False)
flush()
print("phone how-to drawn")
