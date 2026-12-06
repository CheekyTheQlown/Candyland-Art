# Candyland UI drawing helpers for GIMP 3.2 (run inside GIMP via gimp-mcp: exec(open(path).read())).
# Colors and shades come from shared/Common/UITheme.luau (same values as UI/Candyland-UI.gpl).
from gi.repository import Gimp, Gegl, Gio
import math

COL = {
    "Frosting": "#FFF1D7", "Icing": "#FFF6F0", "Wafer": "#E8B46A", "Cookie": "#F2D2A0",
    "Ink": "#4A2412", "InkSoft": "#844A28", "Outline": "#2B1E24", "White": "#FFFFFF",
    "Pink": "#FF4FA3", "Gold": "#FFC21A", "Green": "#3DDC6B", "Red": "#FF3B5C",
    "Purple": "#A45CFF", "Blue": "#3FA9FF", "Mint": "#5BE7C4", "Choc": "#4A2412",
    "PieceRed": "#E63C3C", "PieceBlue": "#3C78EB", "PieceGreen": "#46BE5A", "PieceYellow": "#F5CD32",
}

def _hex(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def _mix(a, b, t):
    A, B = _hex(COL.get(a, a)), _hex(COL.get(b, b))
    return "#%02X%02X%02X" % tuple(round(A[i] + (B[i] - A[i]) * t) for i in range(3))

def shade(token):
    return {"Light": _mix(token, "Icing", 0.5), "Base": COL[token], "Deep": _mix(token, "Outline", 0.4)}

def color(c):
    return Gegl.Color.new(COL.get(c, c))

FONT = Gimp.Font.get_by_name("Fredoka One Regular")
W, H = 1920, 1080
img = None
parent = None  # current group

def start(width=W, height=H):
    global img, parent
    img = Gimp.Image.new(width, height, Gimp.ImageBaseType.RGB)
    parent = None
    return img

def group(name, under=None):
    global parent
    g = Gimp.GroupLayer.new(img, name)
    img.insert_layer(g, under, 0)
    parent = g
    return g

def end_group():
    global parent
    parent = None

def layer(name, opacity=100.0):
    l = Gimp.Layer.new(img, name, img.get_width(), img.get_height(), Gimp.ImageType.RGBA_IMAGE, opacity, Gimp.LayerMode.NORMAL)
    img.insert_layer(l, parent, 0)
    return l

def none():
    Gimp.Selection.none(img)

OPS = {"set": Gimp.ChannelOps.REPLACE, "add": Gimp.ChannelOps.ADD, "sub": Gimp.ChannelOps.SUBTRACT, "and": Gimp.ChannelOps.INTERSECT}

def sel(shape, op="set"):
    kind = shape[0]
    o = OPS[op]
    if kind == "rr":
        _, x, y, w, h, r = shape[:6]
        r = min(r, w / 2, h / 2)
        img.select_round_rectangle(o, x, y, w, h, r, r)
    elif kind == "ell":
        _, x, y, w, h = shape[:5]
        img.select_ellipse(o, x, y, w, h)
    elif kind == "circ":
        _, cx, cy, r = shape[:4]
        img.select_ellipse(o, cx - r, cy - r, 2 * r, 2 * r)
    elif kind == "poly":
        img.select_polygon(o, [float(v) for v in shape[1]])
    elif kind == "rect":
        _, x, y, w, h = shape[:5]
        img.select_rectangle(o, x, y, w, h)

def fill(l, c):
    Gimp.context_set_foreground(color(c))
    l.edit_fill(Gimp.FillType.FOREGROUND)

def grad(l, c1, c2, x1, y1, x2, y2):
    Gimp.context_set_foreground(color(c1))
    Gimp.context_set_background(color(c2))
    Gimp.context_set_gradient_fg_bg_rgb()
    l.edit_gradient_fill(Gimp.GradientType.LINEAR, 0.0, False, 1, 0.0, True, x1, y1, x2, y2)

def stroke(l, c, width):
    Gimp.context_set_foreground(color(c))
    Gimp.context_set_line_width(width)
    Gimp.context_set_stroke_method(Gimp.StrokeMethod.LINE)
    Gimp.context_set_antialias(True)
    l.edit_stroke_selection()

def shape_fill(name, shapes, c, opacity=100.0, feather=0, grow=0):
    l = layer(name, opacity)
    for i, s in enumerate(shapes):
        sel(s, "set" if i == 0 else "add")
    if grow:
        Gimp.Selection.grow(img, grow)
    if feather:
        Gimp.Selection.feather(img, feather)
    fill(l, c)
    none()
    return l

# ---------- kit pieces ----------
def candy(name, x, y, w, h, r, token, rim=5, shine=True, shadow=True):
    """A glossy hard-candy plate (pressable): shadow, thickness, body gradient, shine, icing rim."""
    s = shade(token)
    t = max(6, int(h * 0.1))
    if shadow:
        shape_fill(name + " shadow", [("rr", x + 2, y + 10, w, h, r)], "Outline", 30, feather=10)
    shape_fill(name + " thickness", [("rr", x, y, w, h, r)], s["Deep"])
    body = layer(name + " body")
    sel(("rr", x, y, w, h - t, r))
    grad(body, s["Light"], s["Base"], x, y, x, y + (h - t) * 0.9)
    none()
    if shine:
        shape_fill(name + " shine", [("rr", x + w * 0.14, y + h * 0.07, w * 0.72, h * 0.22, r * 0.5)], "White", 55, feather=5)
    rl = layer(name + " rim")
    sel(("rr", x, y, w, h, r))
    stroke(rl, "Icing", rim)
    none()

def frosting_panel(name, x, y, w, h, r=28, base="Wafer", body="Frosting"):
    """A calm window / panel: wafer base peeking out under a frosting body, icing rim, soft shadow."""
    shape_fill(name + " shadow", [("rr", x + 2, y + 14, w, h, r)], "Outline", 25, feather=12)
    shape_fill(name + " wafer", [("rr", x, y + 8, w, h, r)], base)
    shape_fill(name + " frosting", [("rr", x, y, w, h, r)], body)
    rl = layer(name + " rim")
    sel(("rr", x, y, w, h, r))
    stroke(rl, "Icing", 5)
    none()

def sticker(name, shapes, border=8, outline=4):
    """Die-cut sticker: white border + dark outline around the union of the shapes, then each shape.
    shapes = [(shape_tuple, color, opacity?)]"""
    union = [s[0] for s in shapes if not (len(s) > 3 and s[3] == "inner")]
    shape_fill(name + " border", union, "Icing", grow=border + outline)
    shape_fill(name + " outline", union, "Outline", grow=outline)
    for i, s in enumerate(shapes):
        shape_fill("%s part %d" % (name, i), [s[0]], s[1], s[2] if len(s) > 2 and s[2] else 100.0)

def text(name, s, x, y, size, c="White", outline="Outline", ow=4, anchor="left"):
    tl = Gimp.TextLayer.new(img, s, FONT, size, Gimp.Unit.pixel())
    img.insert_layer(tl, parent, 0)
    tl.set_name(name)
    tl.set_color(color(c))
    tl.set_antialias(True)
    w, h = tl.get_width(), tl.get_height()
    if anchor == "center":
        x -= w / 2
    elif anchor == "right":
        x -= w
    y -= h / 2  # y = vertical centre
    tl.set_offsets(int(x), int(y))
    if outline:
        img.select_item(Gimp.ChannelOps.REPLACE, tl)
        Gimp.Selection.grow(img, ow)
        ol = Gimp.Layer.new(img, name + " outline", img.get_width(), img.get_height(), Gimp.ImageType.RGBA_IMAGE, 100.0, Gimp.LayerMode.NORMAL)
        pos = img.get_item_position(tl)
        img.insert_layer(ol, parent, pos + 1)
        fill(ol, outline)
        none()
    return tl

def flush():
    Gimp.displays_flush()

print("kit loaded", FONT is not None)
