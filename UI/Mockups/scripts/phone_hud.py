# Phone mockup 1: the board HUD on a small phone (800 x 360). Needs phone_common.py loaded first.
img = start(PW * K, PH * K)
background("bg_board.jpg")
roblox_top()
roblox_touch()

# 1. Turn banner + rope timer: in Roblox's top row, between its buttons and the counter
group("Turn banner + rope timer")
pink = shade("Pink")
for side in (-1, 1):
    tx = 262 if side < 0 else 506
    pts = [tx, 14, tx + 32, 14, tx + 32, 46, tx, 46, tx + 10, 30] if side < 0 else [tx, 14, tx + 32, 14, tx + 22, 30, tx + 32, 46, tx, 46]
    shape_fill("Ribbon tail %d" % side, [("poly", [v * K for v in pts])], pink["Deep"])
CANDY("Banner", 276, 6, 248, 38, 19, "Pink")
T("Banner text", "Your turn!", 400, 24, 21)
pic("Rope timer", "Kit/UI_Timer_Rope.png", 0, 0, 0, 316, 46, 168, 21)
end_group()

# 2. Lollipop counter (top right)
lollipop_counter()

# 3. Players: compact chips down the left edge (picture, short name, progress, stars)
group("Players (compact chips)")
SEATS = [("PenguinoDolphino", "PieceRed", 0.55, "3"), ("Gumdrop", "PieceBlue", 0.8, "5"),
         ("Sprinkles", "PieceGreen", 0.3, "1"), ("Toffee", "PieceYellow", 0.45, "2")]
for i, (nm, seat, prog, stars) in enumerate(SEATS):
    y = 64 + i * 44
    CARD("Chip %d" % i, 8, y, 166, 38, 19, body="Frosting" if i == 0 else "Cookie")
    if i == 0:
        RING("Chip %d turn ring" % i, R(8, y, 166, 38, 19), "Pink", 3)
    shape_fill("Chip %d seat" % i, [CI(28, y + 19, 16)], seat)
    RING("Chip %d seat rim" % i, CI(28, y + 19, 16), "Icing", 2)
    sticker("Chip %d pawn" % i, [((("circ", 28 * K, (y + 14) * K, 5 * K)), "Icing"),
                                (("poly", [23 * K, (y + 18) * K, 33 * K, (y + 18) * K, 37 * K, (y + 28) * K, 19 * K, (y + 28) * K]), "Icing")], border=0, outline=2)
    short = nm if len(nm) <= 9 else nm[:8] + "."
    T("Chip %d name" % i, short, 50, y + 14, 13, "Ink", None, anchor="left")
    shape_fill("Chip %d bar" % i, [R(50, y + 25, 70, 6, 3)], "Wafer")
    shape_fill("Chip %d bar fill" % i, [R(50, y + 25, 70 * prog, 6, 3)], seat)
    icon("Hud", "Star", 124, y + 6, 26)
    NUM("Chip %d stars" % i, stars, 160, y + 19, 15, "Gold")
end_group()

# 4. Menu buttons: 2 x 2, middle of the right edge, above the jump button
group("Menu buttons (2 x 2)")
for i, cell in enumerate(["ButtonUnlocks", "ButtonAchievements", "ButtonView", "ButtonOptions"]):
    icon("Hud", cell, 684 + (i % 2) * 56, 100 + (i // 2) * 56, 52)
icon("Hud", "Badge", 720, 92, 24)
NUM("Unlocks badge digit", "2", 732, 104, 13, "Red")
end_group()

# 5. The big action button: bottom centre, clear of the joystick and jump
group("Big button: get a gumball")
CANDY("Big button", 318, 290, 164, 58, 22, "Pink")
icon("Hud", "Gumball", 370, 274, 60)
end_group()

notes = group("Notes (numbered callouts, hide for the clean mockup)")
for n, x, y in [(1, 262, 12), (2, 660, 54), (3, 182, 66), (4, 676, 96), (5, 486, 290), (6, 168, 244), (6, 676, 252)]:
    callout(n, x, y)
end_group()
notes.set_visible(False)
flush()
print("phone HUD drawn")
