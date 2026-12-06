# Board HUD mockup: right edge menu stack (lollipop counter + HUD buttons).
BX, BW = 1784, 112          # button column x, size
group("Right: menu stack")

# --- lollipop counter (top right) ---
px, py, pw, ph = 1636, 22, 260, 80
frosting_panel("Lollipops pill", px, py, pw, ph, r=40, base="Gold", body="Frosting")
cx, cy = px + 46, py + 36
sticker("Lollipop icon", [
    (("rr", cx - 5, cy + 14, 10, 34, 5), "Icing"),
    (("circ", cx, cy, 26), "Pink"),
    (("circ", cx, cy, 19), "Icing"),
    (("circ", cx, cy, 13), "Pink"),
    (("circ", cx, cy, 6), "Icing"),
    (("ell", cx - 16, cy - 20, 14, 9), "White", 70.0),
], border=6, outline=4)
text("Lollipops number", "1,250", px + 150, py + 38, 46, "White", "Outline", 5, anchor="center")

def hud_button(name, y, token, icon):
    candy(name, BX, y, BW, BW, 30, token)
    icon(BX + BW / 2, y + BW / 2 - 6)

def gift(cx, cy):
    sticker("Gift icon", [
        (("rr", cx - 30, cy - 6, 60, 38, 8), "Blue"),
        (("rr", cx - 35, cy - 20, 70, 18, 7), "#7FC4FF"),
        (("rect", cx - 7, cy - 20, 14, 52), "Gold"),
        (("ell", cx - 28, cy - 38, 26, 20), "Gold"),
        (("ell", cx + 2, cy - 38, 26, 20), "Gold"),
        (("circ", cx, cy - 26, 7), "#D99A00"),
    ])

def cupcake(cx, cy):
    sticker("Cupcake icon", [
        (("poly", [cx - 26, cy, cx + 26, cy, cx + 18, cy + 32, cx - 18, cy + 32]), "Pink"),
        (("rect", cx - 9, cy + 2, 5, 28), "#FF8CC4"),
        (("rect", cx + 5, cy + 2, 5, 28), "#FF8CC4"),
        (("ell", cx - 32, cy - 20, 64, 28), "Icing"),
        (("ell", cx - 22, cy - 36, 44, 26), "Icing"),
        (("circ", cx + 2, cy - 40, 9), "Red"),
        (("circ", cx - 12, cy - 12, 3), "Blue"),
        (("circ", cx + 12, cy - 8, 3), "Green"),
        (("circ", cx + 2, cy - 24, 3), "Gold"),
        (("circ", cx - 2, cy - 44, 3), "White"),
    ])

def cookie_gear(cx, cy):
    teeth = []
    for i in range(8):
        a = i * math.pi / 4
        teeth.append((("circ", cx + math.cos(a) * 28, cy + math.sin(a) * 28, 10), "Cookie"))
    sticker("Cookie gear icon", teeth + [
        (("circ", cx, cy, 29), "Cookie"),
        (("circ", cx, cy, 10), "#7443A7"),
        (("circ", cx - 16, cy - 8, 4), "Choc"),
        (("circ", cx + 14, cy + 12, 4), "Choc"),
        (("circ", cx + 8, cy - 18, 3), "Choc"),
        (("circ", cx - 10, cy + 18, 3), "Choc"),
    ])

def eye(cx, cy):
    sticker("Eye icon", [
        (("ell", cx - 34, cy - 20, 68, 40), "Icing"),
        (("circ", cx, cy, 15), "#3C78EB"),
        (("circ", cx, cy, 7), "Outline"),
        (("circ", cx + 5, cy - 5, 3.5), "White"),
    ])

ys = [126, 258, 390, 522]
hud_button("Unlocks button", ys[0], "Pink", gift)
hud_button("Achievements button", ys[1], "Gold", cupcake)
hud_button("Options button", ys[2], "Purple", cookie_gear)
hud_button("View button", ys[3], "Blue", eye)

# notification badge on Unlocks (state: notification)
bx, by = BX + BW - 8, ys[0] + 6
sticker("Unlocks badge", [(("circ", bx, by, 22), "Gold")], border=5, outline=3)
text("Unlocks badge number", "2", bx, by + 1, 30, "White", "Outline", 4, anchor="center")

end_group()
flush()
print("right stack done")
