# Phone mockup 2: the Unlocks window on a small phone (800 x 360). Needs phone_common.py loaded first.
img = start(PW * K, PH * K)
background("bg_board.jpg", dim=55)
roblox_top()  # the joystick and jump are hidden while a window is open

DARK = shade("Purple")["Deep"]
TX, TW, TG = 250, 56, 6  # tabs: in Roblox's top row, centred

# 1. Tabs (closed ones first, so the window covers their feet)
group("Tabs")
TABS = ["TabNameEffects", "TabTitles", "TabBoardPieces", "TabPets", "TabTrails"]
for i, cell in enumerate(TABS[1:], start=1):
    x = TX + i * (TW + TG)
    CARD("Tab %d" % i, x, 12, TW, 52, 14)
    icon("Unlock", cell, x + 9, 15, 38)
end_group()

group("Window")
PANEL("Window", 8, 54, 784, 298, 20)
end_group()

group("Open tab (joins the window)")
x = TX
shape_fill("Open tab body", [R(x, 6, TW, 58, 14)], "Frosting")
RING("Open tab rim", R(x, 6, TW, 58, 14), "Pink", 3)
shape_fill("Open tab join", [("rect", (x + 1.5) * K, 54 * K, (TW - 3) * K, 12 * K)], "Frosting")
icon("Unlock", "TabNameEffects", x + 7, 8, 42)
end_group()


# 3. Cards: 3 x 2, bigger than at 1080p shrunk down
group("Cards")
ITEMS = [  # name, state, price, letter colour
    ("Classic", "equipped", None, "White"),
    ("Bubblegum", "buy", "50", "#FF8CC6"),
    ("Mint Glow", "buy", "150", "Mint"),
    ("Sunset Sherbet", "poor", "250", "#FFB15C"),
    ("Rainbow Swirl", "poor", "500", "Gold"),
    ("Candy Cane", "locked", None, "Red"),
]
CW, CH, CG = 104, 134, 8
for i, (nm, state, price, letters) in enumerate(ITEMS):
    x, y = 20 + (i % 3) * (CW + CG), 66 + (i // 3) * (CH + CG)
    CARD("Card %d" % i, x, y, CW, CH, 14)
    shape_fill("Card %d name pill" % i, [R(x + 6, y + 14, CW - 12, 26, 13)], DARK)
    T("Card %d name effect" % i, "PenguinoDolphino", x + CW / 2, y + 27, 9.5, letters, "Outline", 1)
    T("Card %d item" % i, nm, x + CW / 2, y + 72, 13, "Ink", None)
    py = y + 96
    if state == "equipped":
        CANDY("Card %d equipped" % i, x + 12, py, CW - 24, 28, 14, "Green", rim=2)
        icon("Icon", "BadgeCheck", x + CW / 2 - 15, py - 2, 30)
    else:
        shape_fill("Card %d pill" % i, [R(x + 8, py, CW - 16, 28, 14)], "Frosting")
        RING("Card %d pill rim" % i, R(x + 8, py, CW - 16, 28, 14), "Icing", 1.5)
        if state == "locked":
            icon("Hud", "Lock", x + 10, py + 1, 26)
            T("Card %d lock text" % i, "Christmas", x + 64, py + 14, 12, "InkSoft", None)
        else:
            icon("Hud", "Lollipop", x + 10, py - 1, 30)
            NUM("Card %d price" % i, price, x + 64, py + 15, 17, "Gold" if state == "buy" else "Red")
    if state in ("poor", "locked"):
        shape_fill("Card %d faded veil" % i, [R(x, y, CW, CH, 14)], "Frosting", 45)
    if i == 1:
        RING("Card %d selected ring" % i, R(x - 2, y - 2, CW + 4, CH + 4, 16), "Pink", 3)
end_group()

# 4. Preview: the selected item big, arrows, hold to buy
group("Preview")
CARD("Preview", 358, 66, 420, 276, 18)
shape_fill("Big name pill", [R(452, 92, 234, 48, 24)], DARK)
T("Big name effect", "PenguinoDolphino", 569, 115, 21, "#FF8CC6", "Outline", 2)
icon("Unlock", "Arrow", 368, 96, 42, flip=True)
icon("Unlock", "Arrow", 728, 96, 42)
T("Item name", "Bubblegum", 568, 180, 26, "Ink", None)
T("Item info", "Sweet bubblegum pink.", 568, 208, 15, "InkSoft", None)
CANDY("Buy button", 474, 232, 188, 58, 22, "Green")
icon("Hud", "Lollipop", 506, 232, 50)
NUM("Buy price", "50", 590, 259, 32, "Gold", on_light=False)
T("Hold hint", "Hold to buy", 568, 312, 15, "InkSoft", None)
end_group()

# 2. Close (over the window corner)
icon("Unlock", "Close", 748, 44, 46)

# 5. Lollipop counter stays bright on top
lollipop_counter("180")

notes = group("Notes (numbered callouts, hide for the clean mockup)")
for n, x, y in [(1, 236, 14), (2, 736, 52), (3, 14, 70), (4, 364, 72), (5, 640, 26)]:
    callout(n, x, y)
end_group()
notes.set_visible(False)
flush()
print("phone Unlocks drawn")
