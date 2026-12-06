# Board HUD mockup: bottom centre big action (draw a gumball), enticing because it's your turn.
def sparkle(name, cx, cy, r, c="Icing"):
    pts = star_pts(cx, cy, r, r * 0.28, n=4, rot=0)
    sticker(name, [(("poly", pts), c)], border=0, outline=3)

group("Bottom: big action (your turn: enticing)")
bw, bh = 300, 168
bx, by = (1920 - bw) / 2, 1080 - bh - 26
candy("Roll button", bx, by, bw, bh, 48, "Pink", rim=7)
# shine sweep band (enticing): a diagonal band inside the button
band = layer("Roll button shine sweep", 40)
sel(("rr", bx, by, bw, bh - 16, 48))
img.select_polygon(Gimp.ChannelOps.INTERSECT, [bx + 150, by - 10, bx + 205, by - 10, bx + 135, by + bh, bx + 80, by + bh])
Gimp.Selection.feather(img, 6)
fill(band, "White")
none()
# gumball machine picture
cx, cy = bx + bw / 2, by + bh / 2 - 12
balls = [(-18, -14, "Red"), (6, -22, "Blue"), (20, -2, "Gold"), (-6, 2, "Green"), (-24, 8, "Purple"), (12, 16, "Pink"), (-8, 20, "Mint")]
sticker("Gumball machine", [
    (("rr", cx - 34, cy + 30, 68, 40, 12), "Red"),
    (("rr", cx - 40, cy + 62, 80, 14, 7), "#AA2F46"),
    (("circ", cx, cy - 2, 46), "#E8F6FF"),
] + [(("circ", cx + dx, cy - 2 + dy, 11), c) for dx, dy, c in balls] + [
    (("rr", cx - 10, cy + 42, 20, 16, 4), "Outline"),
    (("circ", cx + 3, cy + 50, 5), "Gold"),
    (("ell", cx - 30, cy - 40, 30, 16), "White", 80.0),
    (("circ", cx, cy - 52, 9), "Red"),
], border=7, outline=4)
# PC controls picture: a candy Space key (shown only on keyboards)
kx, ky, kw, kh = bx + bw - 30, by - 14, 92, 46
candy("Space key", kx - kw / 2, ky - kh / 2, kw, kh, 14, "Purple", rim=4, shadow=False)
shape_fill("Space key glyph", [("poly", [kx - 24, ky - 8, kx - 20, ky - 8, kx - 20, ky + 2, kx + 20, ky + 2, kx + 20, ky - 8, kx + 24, ky - 8, kx + 24, ky + 6, kx - 24, ky + 6])], "White")
# sparkles around it (enticing)
sparkle("Sparkle 1", bx - 26, by + 30, 22, "Icing")
sparkle("Sparkle 2", bx + bw + 20, by + 96, 16, "Gold")
sparkle("Sparkle 3", bx + 36, by - 22, 14, "Gold")
sparkle("Sparkle 4", bx - 14, by + 126, 12, "Icing")
end_group()
flush()
print("bottom done")
