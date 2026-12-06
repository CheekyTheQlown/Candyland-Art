# Mockup v2: candy-rope timer (being eaten) + menu buttons as a row at the bottom right.
def find_group(name):
    return [l for l in img.get_layers() if l.get_name() == name][0]

def remove_children(g, prefixes):
    gone = 0
    for c in list(g.get_children()):
        if any(c.get_name().startswith(p) for p in prefixes):
            img.remove_layer(c); gone += 1
    return gone

# ---- 1. timer: drop the mint coin, draw a candy rope under the banner ----
top = find_group("Top: turn banner")
remove_children(top, ["Timer"])
global parent
parent = top

RX, RY, RFULL, RH = 700, 146, 520, 30
left = 0.6                                  # 60% of the turn left
REND = RX + RFULL * left
bites = [(REND + 4, RY + 3, 11), (REND - 5, RY + RH / 2, 10), (REND + 4, RY + RH - 3, 11)]

def rope_sel(op="set"):
    sel(("rr", RX, RY, REND - RX + 8, RH, RH / 2), op)
    for bx_, by_, br in bites:
        img.select_ellipse(Gimp.ChannelOps.SUBTRACT, bx_ - br, by_ - br, 2 * br, 2 * br)

# eaten part: a faint dotted ghost so the full length still reads
ghost = layer("Rope timer eaten part (ghost)", 35)
for i in range(int((RX + RFULL - REND - 20) / 22)):
    img.select_ellipse(Gimp.ChannelOps.ADD, REND + 18 + i * 22, RY + RH / 2 - 4, 8, 8)
fill(ghost, "Icing"); none()

for nm, c, g in [("Rope timer border", "Icing", 10), ("Rope timer outline", "Outline", 4)]:
    l = layer(nm); rope_sel(); Gimp.Selection.grow(img, g); fill(l, c); none()
body = layer("Rope timer body"); rope_sel()
grad(body, shade("Pink")["Light"], shade("Pink")["Deep"], RX, RY, RX, RY + RH); none()
# twist stripes (white + red), clipped to the rope
for nm, c, off in [("Rope timer stripes white", "Icing", 0), ("Rope timer stripes red", "Red", 13)]:
    l = layer(nm); none()
    x = RX - 40 + off
    while x < REND + 20:
        img.select_polygon(Gimp.ChannelOps.ADD, [x, RY + RH, x + 9, RY + RH, x + 27, RY, x + 18, RY])
        x += 26
    rope_sel("and"); fill(l, c); none()
sh = layer("Rope timer shine", 55)
sel(("rr", RX + 10, RY + 5, REND - RX - 30, 7, 3.5)); fill(sh, "White"); none()
# bite edge: a darker inside of the rope + crumbs
for i, (cx_, cy_, r_) in enumerate([(REND + 22, RY + 8, 4), (REND + 30, RY + 24, 3), (REND + 40, RY + 13, 2.5), (REND + 16, RY + 34, 3)]):
    sticker("Rope crumb %d" % i, [(("circ", cx_, cy_, r_), "Pink")], border=0, outline=2)
end_group()

# move the toast down a little so the rope has room
toast = find_group("Top: toast (example)")
toast.transform_translate(0, 50)

# ---- 2. menu buttons: a row at the bottom right ----
right = find_group("Right: menu stack")
right.set_name("Top right: lollipop counter")
remove_children(right, ["Unlocks", "Achievements", "Options", "View", "Gift", "Cupcake", "Cookie gear", "Eye"])

group("Bottom right: menu buttons")
gap = 20
row_w = 4 * BW + 3 * gap
X0, Y0 = 1920 - 24 - row_w, 1080 - 30 - BW
xs = [X0 + i * (BW + gap) for i in range(4)]
def hud_at(name, x, token, icon):
    candy(name, x, Y0, BW, BW, 30, token)
    icon(x + BW / 2, Y0 + BW / 2 - 6)
hud_at("Unlocks button", xs[0], "Pink", gift)
hud_at("Achievements button", xs[1], "Gold", cupcake)
hud_at("View button", xs[2], "Blue", eye)
hud_at("Options button", xs[3], "Purple", cookie_gear)
bx, by = xs[0] + BW - 8, Y0 + 6
sticker("Unlocks badge", [(("circ", bx, by, 22), "Gold")], border=5, outline=3)
text("Unlocks badge number", "2", bx, by + 1, 30, "White", "Outline", 4, anchor="center")
end_group()

# ---- 3. review numbers ----
img.remove_layer(find_group("Notes (review numbers, not UI)"))
notes = group("Notes (review numbers, not UI)")
marks = [(1, 600, 40), (2, 680, 166), (3, 846, 210), (4, 22, 214), (5, 1612, 26)]
marks += [(6 + i, xs[i] + 8, Y0 - 14) for i in range(4)]
marks += [(10, 784, 1000)]
for n, x, y in marks:
    shape_fill("Mark %d" % n, [("circ", x, y, 21)], "Outline", grow=3)
    shape_fill("Mark %d fill" % n, [("circ", x, y, 21)], "#3C78EB")
    text("Mark %d number" % n, str(n), x, y + 1, 26, "White", None, anchor="center")
end_group()
flush()
print("v2 done", X0, Y0)
