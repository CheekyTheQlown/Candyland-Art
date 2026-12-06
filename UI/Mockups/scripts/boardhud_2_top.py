# Board HUD mockup: top centre turn banner + timer + an example toast.
def pawn(cx, cy, s=1.0, c="Icing"):
    return [
        (("circ", cx, cy - 14 * s, 10 * s), c),
        (("poly", [cx - 9 * s, cy - 5 * s, cx + 9 * s, cy - 5 * s, cx + 15 * s, cy + 13 * s, cx - 15 * s, cy + 13 * s]), c),
        (("rr", cx - 19 * s, cy + 11 * s, 38 * s, 10 * s, 5 * s), c),
    ]

def piece_sticker(name, cx, cy, r, piece_color, border=6, outline=4):
    sticker(name, [(("circ", cx, cy, r), piece_color)] + [(s[0], s[1]) for s in pawn(cx, cy + 2, r / 30)], border, outline)

group("Top: turn banner")
x, y, w, h = 640, 18, 640, 104
pink = shade("Pink")
# ribbon tails (folded ends behind the banner)
for side in (-1, 1):
    ex = x if side < 0 else x + w
    out = ex + side * 70
    inn = ex - side * 40
    pts = [out, y + 34, inn, y + 34, inn, y + h + 18, out, y + h + 18, out - side * 22, y + (34 + h + 18) / 2]
    shape_fill("Banner tail", [("poly", pts)], pink["Deep"])
    shape_fill("Banner tail fold", [("poly", [inn, y + h + 18, ex, y + h - 4, ex, y + h + 18])], "#6E2549")
candy("Banner", x, y, w, h, 34, "Pink", rim=6)
piece_sticker("Turn piece", x + 70, y + 46, 34, "PieceRed")
text("Turn name", "PenguinoDolphino", x + 128, y + 46, 44, "White", "Outline", 5)

# timer (mint candy coin hanging off the right of the banner)
tx, ty = x + w + 4, y + 58
sticker("Timer", [(("circ", tx, ty, 42), "Mint")], border=6, outline=4)
shape_fill("Timer shine", [("ell", tx - 26, ty - 34, 52, 22)], "White", 45, feather=4)
text("Timer number", "12", tx, ty + 2, 44, "White", "Outline", 5, anchor="center")
end_group()

group("Top: toast (example)")
gx, gy, gw, gh = 870, 160, 200, 68
frosting_panel("Toast pill", gx, gy, gw, gh, r=34, base="Gold", body="Frosting")
lx, ly = gx + 40, gy + 30
sticker("Toast lollipop", [
    (("rr", lx - 4, ly + 10, 8, 26, 4), "Icing"),
    (("circ", lx, ly, 20), "Pink"), (("circ", lx, ly, 14), "Icing"), (("circ", lx, ly, 9), "Pink"), (("circ", lx, ly, 4), "Icing"),
], border=5, outline=3)
text("Toast number", "+10", gx + 128, gy + 33, 40, "Gold", "Outline", 5, anchor="center")
end_group()
flush()
print("top done")
