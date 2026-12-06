# Mockup v4: candy digits everywhere (lollipop counter, toast, badge). Border/outline scale with size.
def candy_number(name, s, cx, cy, size, token="Mint", on_light=False):
    k = size / 84.0
    src = Gimp.TextLayer.new(img, s, FONT, size, Gimp.Unit.pixel())
    img.insert_layer(src, parent, 0)
    src.set_name(name + " shape source (hidden)")
    w, h = src.get_width(), src.get_height()
    src.set_offsets(int(cx - w / 2), int(cy - h / 2))
    x0, y0 = cx - w / 2, cy - h / 2
    def shape(op=Gimp.ChannelOps.REPLACE):
        img.select_item(op, src)
    base, deep = (shade(token)["Light"], COL[token]) if on_light else (COL[token], shade(token)["Deep"])
    passes = [("shadow", "Outline", 12, 25.0), ("outline", "Outline", 7, 100.0)] if on_light else [("shadow", "Outline", 16, 30.0), ("border", "Icing", 12, 100.0), ("outline", "Outline", 5, 100.0)]
    for nm, c, g, op in passes:
        l = layer("%s %s" % (name, nm), op); shape(); Gimp.Selection.grow(img, max(4 if nm == "outline" else 2, round(g * k)))
        if nm == "shadow":
            Gimp.Selection.translate(img, 0, round(8 * k)); Gimp.Selection.feather(img, max(2, 8 * k))
        fill(l, c); none()
    body = layer(name + " body"); shape()
    grad(body, base, deep, x0, y0 + h * 0.15, x0, y0 + h * 0.9); none()
    st = layer(name + " twist stripes", 45); none()
    x, step, bw = x0 - h, 24 * k, 9 * k
    while x < x0 + w + h:
        img.select_polygon(Gimp.ChannelOps.ADD, [x, y0 + h, x + bw, y0 + h, x + bw + h * 0.7, y0, x + h * 0.7, y0])
        x += step
    shape(Gimp.ChannelOps.INTERSECT); fill(st, "Icing"); none()
    sh = layer(name + " shine", 60); shape()
    img.select_rectangle(Gimp.ChannelOps.INTERSECT, x0, y0 + h * 0.18, w, h * 0.2)
    Gimp.Selection.shrink(img, max(1, round(2 * k)))
    if not Gimp.Selection.is_empty(img):  # an empty selection would fill the whole layer (",", "+", "x")
        fill(sh, "White")
    none()
    src.set_visible(False)

def swap(group_name, prefix, s, token, size_scale=1.15):
    global parent
    g = [l for l in img.get_layers() if l.get_name().startswith(group_name)][0]
    old = [c for c in g.get_children() if c.get_name().startswith(prefix)]
    tl = [c for c in old if isinstance(c, Gimp.TextLayer)][0]
    ox, oy = tl.get_offsets()[1:]
    cx, cy = ox + tl.get_width() / 2, oy + tl.get_height() / 2
    size = tl.get_font_size()[0] * size_scale
    for c in old:
        img.remove_layer(c)
    parent = g
    candy_number(prefix, s, cx, cy, size, token, on_light=True)
    parent = None

swap("Top right: lollipop counter", "Lollipops number", "1,250", "Pink")
swap("Top: toast", "Toast number", "+10", "Gold")
swap("Right middle: menu buttons", "Unlocks badge number", "2", "Red", 1.05)
flush()
print("v4 done")
