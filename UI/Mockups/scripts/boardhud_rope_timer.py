# Redraw the candy-rope timer: thicker, with a big clear bite.
def find_group(name):
    return [l for l in img.get_layers() if l.get_name() == name][0]

top = find_group("Top: turn banner")
for c in list(top.get_children()):
    if c.get_name().startswith("Rope"):
        img.remove_layer(c)
parent = top

RX, RY, RFULL, RH = 700, 144, 520, 40
left = 0.6
REND = RX + RFULL * left
bites = [(REND + 10, RY + 4, 15), (REND + 1, RY + RH / 2, 13), (REND + 10, RY + RH - 4, 15)]

def rope_sel(op="set"):
    sel(("rr", RX, RY, REND - RX + 8, RH, 12), op)
    for bx_, by_, br in bites:
        img.select_ellipse(Gimp.ChannelOps.SUBTRACT, bx_ - br, by_ - br, 2 * br, 2 * br)

ghost = layer("Rope timer eaten part (ghost)", 35)
none()
for i in range(int((RX + RFULL - REND - 40) / 22)):
    img.select_ellipse(Gimp.ChannelOps.ADD, REND + 40 + i * 22, RY + RH / 2 - 4, 8, 8)
fill(ghost, "Icing"); none()

for nm, c, g in [("Rope timer border", "Icing", 10), ("Rope timer outline", "Outline", 4)]:
    l = layer(nm); rope_sel(); Gimp.Selection.grow(img, g); fill(l, c); none()
body = layer("Rope timer body"); rope_sel()
grad(body, shade("Pink")["Light"], shade("Pink")["Deep"], RX, RY, RX, RY + RH); none()
for nm, c, off in [("Rope timer stripes white", "Icing", 0), ("Rope timer stripes red", "Red", 16)]:
    l = layer(nm); none()
    x = RX - 50 + off
    while x < REND + 30:
        img.select_polygon(Gimp.ChannelOps.ADD, [x, RY + RH, x + 11, RY + RH, x + 35, RY, x + 24, RY])
        x += 32
    rope_sel("and"); fill(l, c); none()
# bitten edge: the light inside of the candy along the bite
fl = layer("Rope timer bite edge"); none()
for bx_, by_, br in bites:
    img.select_ellipse(Gimp.ChannelOps.ADD, bx_ - br - 6, by_ - br - 6, 2 * br + 12, 2 * br + 12)
rope_sel("and"); fill(fl, "#FFD0E6"); none()
sh = layer("Rope timer shine", 55)
sel(("rr", RX + 12, RY + 6, REND - RX - 40, 8, 4)); fill(sh, "White"); none()
for i, (cx_, cy_, r_) in enumerate([(REND + 32, RY + 8, 5), (REND + 42, RY + 32, 4), (REND + 54, RY + 16, 3), (REND + 28, RY + 46, 3.5)]):
    sticker("Rope crumb %d" % i, [(("circ", cx_, cy_, r_), "Pink")], border=0, outline=2)
end_group()
flush()
print("rope ok")
