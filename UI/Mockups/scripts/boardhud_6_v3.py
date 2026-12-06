# Mockup v3: candy-number timer + menu buttons as a 2x2 grid, middle of the right edge.
def find_group(name):
    return [l for l in img.get_layers() if l.get_name().startswith(name)][0]

# ---------- candy digits (picture, not live text) ----------
def candy_number(name, s, cx, cy, size, token="Mint"):
    """Draws s as candy pictures: a hidden Fredoka text layer gives the shape only."""
    src = Gimp.TextLayer.new(img, s, FONT, size, Gimp.Unit.pixel())
    img.insert_layer(src, parent, 0)
    src.set_name(name + " shape source (hidden)")
    w, h = src.get_width(), src.get_height()
    src.set_offsets(int(cx - w / 2), int(cy - h / 2))
    x0, y0 = cx - w / 2, cy - h / 2
    def shape(op=Gimp.ChannelOps.REPLACE):
        img.select_item(op, src)
    s_ = shade(token)
    for nm, c, g, op in [("shadow", "Outline", 16, 30.0), ("border", "Icing", 12, 100.0), ("outline", "Outline", 5, 100.0)]:
        l = layer("%s %s" % (name, nm), op); shape(); Gimp.Selection.grow(img, g)
        if nm == "shadow":
            Gimp.Selection.translate(img, 0, 8); Gimp.Selection.feather(img, 8)
        fill(l, c); none()
    body = layer(name + " body"); shape()
    grad(body, s_["Light"], s_["Deep"], x0, y0 + h * 0.15, x0, y0 + h * 0.9); none()
    st = layer(name + " twist stripes", 70); none()
    x = x0 - h
    while x < x0 + w + h:
        img.select_polygon(Gimp.ChannelOps.ADD, [x, y0 + h, x + 9, y0 + h, x + 9 + h * 0.7, y0, x + h * 0.7, y0])
        x += 24
    shape(Gimp.ChannelOps.INTERSECT); fill(st, "Icing"); none()
    sh = layer(name + " shine", 60); shape()
    img.select_rectangle(Gimp.ChannelOps.INTERSECT, x0, y0 + h * 0.18, w, h * 0.2)
    Gimp.Selection.shrink(img, 2); fill(sh, "White"); none()
    src.set_visible(False)

top = find_group("Top: turn banner")
global parent
parent = top
for c in list(top.get_children()):
    if c.get_name().startswith("Rope"):
        img.remove_layer(c)
# rope shifted right to make room for the number at its start
exec(open(r'C:/Users/Thursday/AppData/Local/Temp/claude/s/512996862322/mock_rope.py').read()
     .replace("RX, RY, RFULL, RH = 700, 144, 520, 40", "RX, RY, RFULL, RH = 776, 144, 470, 40")
     .replace("end_group()\nflush()", "flush()"))
parent = top
candy_number("Timer number", "12", 712, 164, 64)
end_group()

# ---------- menu buttons: 2x2 grid, middle of the right edge ----------
g = find_group("Bottom right: menu buttons")
g.set_name("Right middle: menu buttons")
gap = 20
gx0 = 1920 - 24 - (2 * BW + gap)
gy0 = 540 - (2 * BW + gap) / 2
old_x = {"Unlocks": 1388, "Achievements": 1520, "View": 1652, "Options": 1784, "Gift": 1388, "Cupcake": 1520, "Eye": 1652, "Cookie gear": 1784}
new = {"Unlocks": (gx0, gy0), "Achievements": (gx0 + BW + gap, gy0), "View": (gx0, gy0 + BW + gap), "Options": (gx0 + BW + gap, gy0 + BW + gap)}
icon_of = {"Gift": "Unlocks", "Cupcake": "Achievements", "Eye": "View", "Cookie gear": "Options"}
OLD_Y = 938
moved = 0
for c in g.get_children():
    n = c.get_name()
    for key, ox in old_x.items():
        if n.startswith(key):
            nx, ny = new[icon_of.get(key, key)]
            c.transform_translate(nx - ox, ny - OLD_Y); moved += 1
            break

# ---------- review numbers ----------
img.remove_layer(find_group("Notes (review numbers, not UI)"))
parent = None
notes = group("Notes (review numbers, not UI)")
marks = [(1, 600, 40), (2, 640, 196), (3, 846, 210), (4, 22, 214), (5, 1612, 26)]
for i, k in enumerate(["Unlocks", "Achievements", "View", "Options"]):
    x, y = new[k]
    marks.append((6 + i, x - 6, y + 10))
marks.append((10, 784, 1000))
for n, x, y in marks:
    shape_fill("Mark %d" % n, [("circ", x, y, 21)], "Outline", grow=3)
    shape_fill("Mark %d fill" % n, [("circ", x, y, 21)], "#3C78EB")
    text("Mark %d number" % n, str(n), x, y + 1, 26, "White", None, anchor="center")
end_group()
flush()
print("v3 done", moved, gx0, gy0)
