# The minigame how-to pictures, redrawn with a classic Roblox noob showing the rules (PenguinoDolphino,
# 2026-12-22: "simple visual instructions drawn in GIMP, a cartoon of a Roblox noob"; pictures only, no
# words; a classic noob: yellow head and arms, blue torso, green legs).
# Sheet layout (same as before, UIAssets.Minigame): UI_Minigame_<Landmark>, 1024 x 1024: steps 1-3 as
# 512 x 512 scenes (top-left, top-right, bottom-left); the minigame's round picture in the 256 cell at (512, 512).
# Run inside GIMP via gimp-mcp:
#   exec(open(r'<art>/UI/Kit/scripts/kit_howto_noob.py').read())   (loads the kit helpers it needs)
#   build_noob(["Tundra", ...]) or build_noob()                       (draws, saves .xcf + .png)
# Helpers here: noob(n, cx, by, s, pose, face, facing, tilt) -> anchors (hands, head top, ...);
# scene(); burst(); plus(); arc_arrow(); and one <name>_sheet() per minigame (SHEETS at the bottom).
import ast, math
from gi.repository import Gimp, Gegl, Gio

ART = r'C:/Users/Thursday/Documents/Projects/Candyland-Art/UI/'
_S = ART + 'Mockups/scripts/'
exec(open(_S + 'gimp_ui_kit.py', encoding='utf-8').read(), globals())

def _defs_only(path):
    """Runs only the function definitions of a script (its build steps are left out)."""
    tree = ast.parse(open(path, encoding='utf-8').read())
    body = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
    exec(compile(ast.Module(body=body, type_ignores=[]), path, 'exec'), globals())

for _p in [_S + 'howto_1.py', _S + 'candy_digits.py', ART + 'Kit/scripts/kit_howto.py', ART + 'Kit/scripts/kit_howto_more.py']:
    _defs_only(_p)

_fill_all = fill
def fill(l, c):
    """As the kit's fill, but an empty selection (a shape off the picture) fills nothing, not the whole layer."""
    if Gimp.Selection.is_empty(img):
        return
    _fill_all(l, c)

# ---------------- the noob ----------------
NOOB = {"skin": "#F8D33C", "torso": "#2F8CEB", "legs": "#56C25A"}
# limb angles in radians (0 = hanging straight down; + turns the limb's end toward -x on screen):
# arm L, arm R, leg L, leg R. "L" is the limb on the left of the picture.
POSES = {
    "stand": (0.12, -0.12, 0.03, -0.03),
    "cheer": (2.5, -2.5, 0.12, -0.12),
    "jump": (2.75, -2.75, 0.4, -0.4),
    "run": (0.95, -1.15, 0.5, -0.55),   # running toward +x (flip with facing=-1); leans forward by itself
    "point": (0.15, -1.45, 0.03, -0.03), # right arm out to +x
    "throw": (0.35, -2.6, 0.08, -0.2),
    "carry": (2.95, -2.95, 0.03, -0.03), # both hands over the head (holding something)
    "fall": (1.2, -1.6, 0.5, -0.7),      # use with tilt
}

def _rr_pts(x0, y0, w, h, r, seg=3):
    pts = []
    for cx, cy, a0 in [(x0 + w - r, y0 + r, -90), (x0 + w - r, y0 + h - r, 0), (x0 + r, y0 + h - r, 90), (x0 + r, y0 + r, 180)]:
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def _rot(pts, a, px=0.0, py=0.0):
    c, s = math.cos(a), math.sin(a)
    return [(px + (x - px) * c - (y - py) * s, py + (x - px) * s + (y - py) * c) for x, y in pts]

def _limb(px, py, w, l, a):
    return _rot(_rr_pts(px - w / 2, py - 2, w, l, w * 0.35), a, px, py)

def noob(n, cx, by, s=2.2, pose="stand", face="smile", facing=1, tilt=0.0, only=None):
    """A classic Roblox noob, feet on y = by (when tilt = 0). s = 1 is 86 px tall.
    face: smile / grin / o / dizzy. facing -1 mirrors the pose. tilt turns the whole body about its feet.
    Returns anchors in picture space: hand_l, hand_r, head_top, head, chest, feet."""
    aL, aR, lL, lR = POSES[pose]
    if pose == "run" and tilt == 0.0:
        tilt = 0.16
    parts = [  # local units, y down, feet at 0
        ("leg L", _limb(-7.5, -30, 14, 30, lL), NOOB["legs"]),
        ("leg R", _limb(7.5, -30, 14, 30, lR), NOOB["legs"]),
        ("torso", _rr_pts(-15, -61, 30, 32, 3), NOOB["torso"]),
        ("arm L", _limb(-21.5, -59, 13, 29, aL), NOOB["skin"]),
        ("arm R", _limb(21.5, -59, 13, 29, aR), NOOB["skin"]),
        ("head", _rr_pts(-13.5, -87, 27, 25, 6), NOOB["skin"]),
    ]
    marks = {"hand_l": _rot([(-21.5, -59 + 27)], aL, -21.5, -59)[0], "hand_r": _rot([(21.5, -59 + 27)], aR, 21.5, -59)[0],
             "head_top": (0, -88), "head": (0, -74), "chest": (0, -46), "feet": (0, 0),
             "eye_l": (-5.5, -76), "eye_r": (5.5, -76), "mouth": (0, -70)}
    def tf(pts):
        out = []
        for x, y in _rot(pts, tilt):
            out.append((cx + x * facing * s, by + y * s))
        return out
    prev = globals()["parent"]
    g = Gimp.GroupLayer.new(img, n)
    img.insert_layer(g, prev, 0)
    globals()["parent"] = g
    polys = [(nm, [v for xy in tf(p) for v in xy], c) for nm, p, c in parts if only is None or nm in only]
    bw, ow = max(4, round(3.2 * s)), max(3, round(1.9 * s))
    shape_fill(n + " border", [("poly", p) for _, p, _ in polys], "Icing", grow=bw + ow)
    shape_fill(n + " outline", [("poly", p) for _, p, _ in polys], "Outline", grow=ow)
    seam = max(2, round(1.3 * s))
    for nm, p, c in polys:
        shape_fill("%s %s line" % (n, nm), [("poly", p)], "Outline", grow=seam)
        shape_fill("%s %s" % (n, nm), [("poly", p)], c)
    shape_fill(n + " head shine", [("poly", [v for xy in tf(_rr_pts(-10, -84, 8, 7, 3)) for v in xy])], "White", 45)
    A = {k: tf([v])[0] for k, v in marks.items()}
    ex, ey = A["eye_l"]; fx, fy = A["eye_r"]; mx, my = A["mouth"]
    r = 2.3 * s
    if face == "dizzy":
        for i, (x, y) in enumerate([(ex, ey), (fx, fy)]):
            shape_fill("%s eye %d" % (n, i), [("poly", arrow_poly(x - r, y - r, x + r, y + r, 1.4 * s, 0.7 * s, 1)),
                                                ("poly", arrow_poly(x + r, y - r, x - r, y + r, 1.4 * s, 0.7 * s, 1))], "Outline")
    else:
        shape_fill(n + " eyes", [("ell", ex - r * 0.8, ey - r, r * 1.6, r * 2), ("ell", fx - r * 0.8, fy - r, r * 1.6, r * 2)], "Outline")
    mouth = layer(n + " mouth")
    if face in ("o", "dizzy"):
        sel(("ell", mx - 2.6 * s, my - 2.2 * s, 5.2 * s, 5.2 * s))
    else:
        w = (13 if face == "grin" else 11) * s
        h = (7 if face == "grin" else 5.5) * s
        sel(("ell", mx - w / 2, my - h * 0.75, w, h))
        img.select_ellipse(Gimp.ChannelOps.SUBTRACT, mx - w / 2 - 0.5 * s, my - h * 1.25, w + s, h * 0.95)
    fill(mouth, "Outline"); none()
    globals()["parent"] = prev
    return A

# ---------------- scenery and signs ----------------
def scene(n, x, y, sky=("#FFE3F0", "#E6F6FF"), ground="#A9E8CF", gy=0.66, S=512):
    win = layer(n + " window")
    sel(("rr", x, y, S, S, 40)); grad(win, sky[0], sky[1], x, y, x, y + S * gy); none()
    if ground:
        shape_fill(n + " ground", [("rr", x, y + S * gy, S, S * (1 - gy), 40), ("rect", x, y + S * gy, S, 50)], ground)
    rl = layer(n + " rim"); sel(("rr", x + 3, y + 3, S - 6, S - 6, 38)); stroke(rl, "Icing", 7); none()

def burst(n, cx, cy, r, c="Gold", inner="Icing"):
    sticker(n, [(("poly", star_pts(cx, cy, r, r * 0.55, n=9)), c), (("poly", star_pts(cx, cy, r * 0.55, r * 0.3, n=9)), inner)], border=4, outline=4)

def plus(n, s, cx, cy, size=96, token="Gold"):
    candy_number(n, s, cx, cy, size, token)

def arc_arrow(n, x0, y0, x1, y1, lift, c="Mint", dots=6):
    """A dotted arc from (x0, y0) to (x1, y1), bulging up by lift, ending in an arrow head."""
    def at(t):
        return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - lift * 4 * t * (1 - t)
    for i in range(dots):
        px, py = at(0.06 + 0.64 * i / max(1, dots - 1))
        sticker("%s dot %d" % (n, i), [(("circ", px, py, 9), c)], border=3, outline=3)
    ax, ay = at(0.76)
    arrow(n + " head", ax, ay, x1, y1, c, t=16, hw=24, hl=30, border=5)

def motion(n, x, y, n_lines=3, length=60, gap=22, vertical=False):
    for i in range(n_lines):
        if vertical:
            shape_fill("%s %d" % (n, i), [("rr", x + i * gap, y + (i % 2) * 16, 11, length - (i % 2) * 16, 5)], "Icing")
        else:
            shape_fill("%s %d" % (n, i), [("rr", x + (i % 2) * 16, y + i * gap, length - (i % 2) * 16, 11, 5)], "Icing")

def shadow_spot(n, cx, cy, w, h=None, op=35):
    shape_fill(n, [("ell", cx - w / 2, cy - (h or w * 0.28) / 2, w, h or w * 0.28)], "Outline", op, feather=3)

# ---------------- test ----------------
def noob_test():
    scene("Test", 0, 0)
    noob("Stand", 90, 400, 1.6, "stand")
    noob("Run", 200, 400, 1.6, "run", "grin")
    noob("Jump", 310, 330, 1.6, "jump", "grin")
    noob("Fall", 360, 470, 1.6, "fall", "dizzy", tilt=1.35)
    noob("Point", 120, 180, 1.2, "point")
    noob("Throw", 240, 180, 1.2, "throw")
    noob("Carry", 360, 180, 1.2, "carry", "o")

# ---------------- props ----------------
def rot_poly(cx, cy, pts, a, s=1.0, flip=1):
    """pts in local units around (0, 0) -> a flat list in picture space, turned by a, scaled by s."""
    c, si = math.cos(a), math.sin(a)
    out = []
    for px, py in pts:
        px *= flip
        out += [cx + (px * c - py * si) * s, cy + (px * si + py * c) * s]
    return out

def blob_pts(cx, cy, r, k=10, wobble=(1.0, 0.82, 0.95, 0.86, 1.0, 0.8, 0.93, 0.88, 0.97, 0.84)):
    pts = []
    for i in range(k):
        a = i * 2 * math.pi / k
        rr = r * wobble[i % len(wobble)]
        pts += [cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.85]
    return pts

def nugget(n, cx, cy, r):
    sticker(n, [(("poly", blob_pts(cx, cy, r)), "#C8862E")], border=5, outline=4)
    shape_fill(n + " light", [("poly", blob_pts(cx - r * 0.15, cy - r * 0.2, r * 0.55))], "#F0B860")
    shape_fill(n + " shine", [("ell", cx - r * 0.45, cy - r * 0.45, r * 0.4, r * 0.22)], "White", 60)

def cart(n, cx, by, w):
    h = w * 0.5
    sticker(n, [(("poly", [cx - w / 2, by - h - 18, cx + w / 2, by - h - 18, cx + w * 0.4, by - 22, cx - w * 0.4, by - 22]), "#8A5A44"),
                (("rr", cx - w / 2 - 8, by - h - 30, w + 16, 22, 8), "#6A4434"),
                (("circ", cx - w * 0.26, by - 18, 20), "Outline"), (("circ", cx + w * 0.26, by - 18, 20), "Outline")], border=5, outline=4)
    shape_fill(n + " band", [("rect", cx - w * 0.44, by - h * 0.62, w * 0.88, 12)], "#C8A070")

def plane(n, cx, cy, s=1.0, a=0.0, c="Pink", rider=True):
    """A candy plane facing right, a noob's head in the cockpit when rider."""
    body = [(-70, -10), (40, -16), (78, -4), (78, 8), (40, 18), (-70, 14)]
    wing = [(-6, 0), (34, 0), (4, 52), (-26, 52)]
    tail = [(-70, -10), (-52, -10), (-70, -46), (-84, -46)]
    if rider:
        hx, hy = rot_poly(cx, cy, [(12, -24)], a, s)
        noob(n + " pilot", hx, hy + 74 * s * 0.95, s * 0.95, only=("head",), face="grin")
    sticker(n, [(("poly", rot_poly(cx, cy, tail, a, s)), shade(c)["Deep"]), (("poly", rot_poly(cx, cy, body, a, s)), c),
                (("poly", rot_poly(cx, cy, wing, a, s)), shade(c)["Deep"])], border=5, outline=4)
    shape_fill(n + " stripe", [("poly", rot_poly(cx, cy, [(-40, -4), (40, -8), (40, 0), (-40, 4)], a, s))], "Icing", 85)

def beach_ball(n, cx, cy, r):
    sticker(n, [(("circ", cx, cy, r), "White")], border=5, outline=4)
    for i, c in enumerate(["Red", "Blue", "Gold"]):
        a0 = i * 2 * math.pi / 3
        pts = [cx, cy] + [v for k in range(6) for v in (cx + math.cos(a0 + k * 0.2) * r, cy + math.sin(a0 + k * 0.2) * r)]
        shape_fill("%s stripe %d" % (n, i), [("poly", pts)], c)
    shape_fill(n + " shine", [("ell", cx - r * 0.55, cy - r * 0.6, r * 0.5, r * 0.28)], "White", 70)

def frosting_ball(n, cx, cy, r, c="Pink"):
    sticker(n, [(("circ", cx, cy, r), c), (("circ", cx + r * 0.1, cy - r * 0.1, r * 0.6), shade(c)["Light"]), (("circ", cx + r * 0.15, cy - r * 0.15, r * 0.25), "Icing")], border=4, outline=4)

def cherry_bomb(n, cx, cy, r):
    sticker(n, [(("circ", cx, cy, r), "Red"), (("rr", cx - 4, cy - r - 26, 8, 30, 4), "#4A8A3A")], border=5, outline=4)
    shape_fill(n + " shine", [("ell", cx - r * 0.55, cy - r * 0.55, r * 0.45, r * 0.25)], "White", 70)
    burst(n + " spark", cx, cy - r - 30, 18, "Gold")

def claw(n, cx, ty, by):
    sticker(n, [(("rr", cx - 6, ty, 12, by - ty - 30, 4), "#8A8A96"), (("rr", cx - 36, by - 44, 72, 22, 8), "#B8B8C8"),
                (("poly", [cx - 36, by - 30, cx - 22, by - 30, cx - 30, by + 16, cx - 44, by + 6]), "#B8B8C8"),
                (("poly", [cx + 36, by - 30, cx + 22, by - 30, cx + 30, by + 16, cx + 44, by + 6]), "#B8B8C8")], border=4, outline=4)

def bubble(n, cx, cy, r, gold=False):
    c = "#FFE07A" if gold else "#CFEFFF"
    sticker(n, [(("circ", cx, cy, r), c, 80.0)], border=0, outline=5)
    shape_fill(n + " shine", [("ell", cx - r * 0.55, cy - r * 0.6, r * 0.5, r * 0.3)], "White", 85)
    shape_fill(n + " glint", [("circ", cx + r * 0.45, cy + r * 0.4, r * 0.1)], "White", 85)

def vent(n, cx, cy, w, glow=True):
    if glow:
        shape_fill(n + " glow", [("ell", cx - w * 0.75, cy - w * 0.25, w * 1.5, w * 0.5)], "#FF8A3D", 55, feather=12)
    sticker(n, [(("ell", cx - w / 2, cy - w * 0.16, w, w * 0.32), "#5A2E3A"), (("ell", cx - w * 0.36, cy - w * 0.1, w * 0.72, w * 0.2), "#FF8A3D" if glow else "#3A1E28")], border=0, outline=4)
    if glow:
        for i in range(3):
            shape_fill("%s steam %d" % (n, i), [("circ", cx - w * 0.25 + i * w * 0.25, cy - w * 0.35 - (i % 2) * 26, w * 0.12)], "Icing", 80)

def hole(n, cx, cy, w):
    sticker(n, [(("ell", cx - w / 2, cy - w * 0.14, w, w * 0.28), "#2B1A14")], border=0, outline=3)

WORM = ["Red", "Gold", "Green", "Blue", "Purple", "Pink"]

def worm(n, cx, by, segs=4, r=24, gold=False, face=True):
    """A gummy worm standing up out of the ground at (cx, by)."""
    shapes = []
    for i in range(segs):
        c = "Gold" if gold else WORM[i % len(WORM)]
        shapes.append((("circ", cx + math.sin(i * 0.9) * 6, by - r * 0.6 - i * r * 1.25, r), c))
    sticker(n, shapes, border=4, outline=4)
    tx, ty = cx + math.sin((segs - 1) * 0.9) * 6, by - r * 0.6 - (segs - 1) * r * 1.25
    if face:
        shape_fill(n + " eyes", [("circ", tx - r * 0.32, ty - r * 0.1, r * 0.15), ("circ", tx + r * 0.32, ty - r * 0.1, r * 0.15)], "Outline")
    if gold:
        sparkle(n + " sparkle", tx + r * 1.3, ty - r * 0.6, r * 0.55, "Icing")

def tail(n, x0, x1, by, r=20):
    shapes = []
    k = 0
    x = x0
    while x < x1:
        shapes.append((("circ", x, by - r, r), WORM[k % len(WORM)]))
        x += r * 1.5
        k += 1
    sticker(n, shapes, border=4, outline=4)

def pad(n, cx, cy, w, lit=False, bright=False):
    if lit:
        shape_fill(n + " glow", [("ell", cx - w * 0.7, cy - w * 0.24, w * 1.4, w * 0.48)], "Gold" if not bright else "#FFF07A", 60 if bright else 40, feather=10)
    ring = "Gold" if lit else "#C8B8D0"
    sticker(n, [(("ell", cx - w / 2, cy - w * 0.17, w, w * 0.34), ring), (("ell", cx - w * 0.4, cy - w * 0.12, w * 0.8, w * 0.24), "#FFF07A" if bright else ("#FFE07A" if lit else "#9A90A8"))], border=0, outline=4)

def taxi(n, cx, by, s=1.0, facing=1):
    f = facing
    def X(v):
        return cx + v * s * f
    sticker(n, [(("rr", cx - 80 * s, by - 62 * s, 160 * s, 42 * s, 12 * s), "Gold"),
                (("poly", [X(-48), by - 60 * s, X(-34), by - 96 * s, X(34), by - 96 * s, X(52), by - 60 * s]), "Gold"),
                (("rr", cx - 14 * s, by - 112 * s, 28 * s, 16 * s, 5 * s), "Red"),
                (("circ", X(-46), by - 20 * s, 18 * s), "Outline"), (("circ", X(46), by - 20 * s, 18 * s), "Outline")], border=5, outline=4)
    shape_fill(n + " windows", [("poly", [X(-38), by - 64 * s, X(-28), by - 88 * s, X(-4), by - 88 * s, X(-4), by - 64 * s]),
                                ("poly", [X(4), by - 64 * s, X(4), by - 88 * s, X(28), by - 88 * s, X(42), by - 64 * s])], "#CFF3E6")
    shape_fill(n + " checks", [("rect", cx - 70 * s, by - 44 * s, 140 * s, 8 * s)], "Outline", 70)

def candy_corn(n, cx, cy, s=1.0):
    sticker(n, [(("poly", [cx, cy - 34 * s, cx + 26 * s, cy + 26 * s, cx - 26 * s, cy + 26 * s]), "Icing"),
                (("poly", [cx - 17 * s, cy + 6 * s, cx + 17 * s, cy + 6 * s, cx + 26 * s, cy + 26 * s, cx - 26 * s, cy + 26 * s]), "Gold"),
                (("poly", [cx - 9 * s, cy - 12 * s, cx + 9 * s, cy - 12 * s, cx + 17 * s, cy + 6 * s, cx - 17 * s, cy + 6 * s]), "#FF8A3D")], border=4, outline=4)

def pumpkin(n, cx, cy, r):
    sticker(n, [(("ell", cx - r * 1.15, cy - r * 0.85, r * 1.1, r * 1.7), "Gold"), (("ell", cx + r * 0.05, cy - r * 0.85, r * 1.1, r * 1.7), "Gold"),
                (("ell", cx - r * 0.55, cy - r * 0.9, r * 1.1, r * 1.8), shade("Gold")["Light"]), (("rr", cx - r * 0.12, cy - r * 1.2, r * 0.24, r * 0.4, 4), "#4A8A3A")], border=5, outline=4)
    sparkle(n + " sparkle", cx + r * 1.1, cy - r * 0.9, r * 0.45, "Icing")

def ghost(n, cx, cy, s=1.0, light_to=None):
    """A sheet ghost; light_to = (x, y): its lantern's light cone points there."""
    if light_to:
        lx, ly = cx + 54 * s, cy + 10 * s
        tx, ty = light_to
        dx, dy = tx - lx, ty - ly
        L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
        shape_fill(n + " light", [("poly", [lx, ly, tx + nx * 90, ty + ny * 90, tx - nx * 90, ty - ny * 90])], "#FFF07A", 55, feather=6)
    pts = [cx - 50 * s, cy + 60 * s]
    for i in range(5):
        pts += [cx - 50 * s + (i + 0.5) * 20 * s, cy + (70 if i % 2 == 0 else 52) * s]
    pts += [cx + 50 * s, cy + 60 * s]
    sticker(n, [(("ell", cx - 50 * s, cy - 70 * s, 100 * s, 110 * s), "White"), (("rect", cx - 50 * s, cy - 20 * s, 100 * s, 80 * s), "White"), (("poly", pts), "White"),
                (("rr", cx + 44 * s, cy - 6 * s, 22 * s, 30 * s, 6 * s), "Gold")], border=5, outline=4)
    shape_fill(n + " eyes", [("ell", cx - 26 * s, cy - 34 * s, 16 * s, 22 * s), ("ell", cx + 8 * s, cy - 34 * s, 16 * s, 22 * s)], "Outline")
    shape_fill(n + " mouth", [("ell", cx - 10 * s, cy - 2 * s, 20 * s, 14 * s)], "Outline")

def pillar(n, x, y, w, h, c="#7A5AA8"):
    sticker(n, [(("rect", x, y, w, h), c), (("rr", x - 10, y - 18, w + 20, 24, 6), shade("Purple")["Deep"]), (("rr", x - 10, y + h - 6, w + 20, 24, 6), shade("Purple")["Deep"])], border=4, outline=4)
    shape_fill(n + " shine", [("rect", x + w * 0.15, y + 10, w * 0.15, h - 20)], "White", 30)

def crown(n, cx, by, w):
    h = w * 0.6
    sticker(n, [(("poly", [cx - w / 2, by, cx - w / 2, by - h, cx - w / 4, by - h * 0.55, cx, by - h * 1.1, cx + w / 4, by - h * 0.55, cx + w / 2, by - h, cx + w / 2, by]), "Gold"),
                (("circ", cx, by - h * 0.35, w * 0.09), "Red")], border=4, outline=4)

def bowling_ball(n, cx, cy, r):
    sticker(n, [(("circ", cx, cy, r), "#5A3A8A")], border=5, outline=4)
    shape_fill(n + " holes", [("circ", cx - r * 0.25, cy - r * 0.35, r * 0.13), ("circ", cx + r * 0.1, cy - r * 0.45, r * 0.13), ("circ", cx + r * 0.05, cy - r * 0.08, r * 0.14)], "Outline")
    shape_fill(n + " shine", [("ell", cx - r * 0.7, cy - r * 0.2, r * 0.3, r * 0.5)], "White", 35)

def clock(n, cx, cy, r):
    sticker(n, [(("circ", cx, cy, r), "Icing")], border=4, outline=5)
    shape_fill(n + " hands", [("poly", arrow_poly(cx, cy, cx, cy - r * 0.7, r * 0.14, r * 0.07, 1)), ("poly", arrow_poly(cx, cy, cx + r * 0.5, cy, r * 0.14, r * 0.07, 1))], "Outline")
    shape_fill(n + " middle", [("circ", cx, cy, r * 0.12)], "Red")

def cake_slab(n, x, y, w, top, hole_at=None):
    """A slab of cake seen from the side: sponge from y = top down to the bottom of the panel, frosting on top."""
    shapes = [("rect", x, top, w, y + 512 - top)]
    l = layer(n + " sponge")
    sel(("rr", x, top, w, y + 512 - top, 40)); sel(("rect", x, top, w, 50), "add")
    if hole_at:
        img.select_rectangle(Gimp.ChannelOps.SUBTRACT, hole_at[0] - hole_at[1] / 2, top - 10, hole_at[1], 140)
    grad(l, "#FFE3C8", "#F2C090", x, top, x, y + 512); none()
    fl = layer(n + " frosting")
    sel(("rr", x, top - 14, w, 34, 14))
    if hole_at:
        img.select_rectangle(Gimp.ChannelOps.SUBTRACT, hole_at[0] - hole_at[1] / 2, top - 20, hole_at[1], 60)
    fill(fl, "#FF9CC8"); none()
    if hole_at:
        shape_fill(n + " hole", [("rect", hole_at[0] - hole_at[1] / 2, top - 10, hole_at[1], 130)], "#5A2E18")

def winner_star(n, cx, cy, r=46):
    sticker(n, [(("poly", star_pts(cx, cy, r, r * 0.45)), "Gold")], border=6, outline=4)

def road(n, x, y):
    """Rush Hour, seen from the side and a little above: far sidewalk, two lanes with the yellow strip, near sidewalk."""
    win = layer(n + " window"); sel(("rr", x, y, 512, 512, 40)); grad(win, "#FFE3F0", "#E6F6FF", x, y, x, y + 140); none()
    shape_fill(n + " far sidewalk", [("rect", x, y + 140, 512, 60)], "#E8D8E8")
    shape_fill(n + " road", [("rect", x, y + 200, 512, 220)], "#8A8098")
    shape_fill(n + " middle strip", [("rect", x, y + 296, 512, 28)], "Gold")
    shape_fill(n + " near sidewalk", [("rr", x, y + 420, 512, 92, 40), ("rect", x, y + 420, 512, 50)], "#E8D8E8")
    for i in range(6):
        shape_fill("%s crossing %d" % (n, i), [("rect", x + 200 + i * 0, y + 210 + i * 34, 112, 16)], "Icing", 70) if i not in (2, 3) else None
    rl = layer(n + " rim"); sel(("rr", x + 3, y + 3, 506, 506, 38)); stroke(rl, "Icing", 7); none()

# ---------------- the sheets: three steps + the round picture ----------------
STEP_AT = [(0, 0), (512, 0), (0, 512)]
PIC = (512, 512)
GROUND = 512 * 0.66

def mini_mallow(n, cx, cy, w=46, gold=False, a=0.0):
    """A small marshmallow seen from the side (a soft rounded block), centred on (cx, cy), turned by a."""
    h = w * 0.78
    pts = [v for xy in _rot(_rr_pts(cx - w / 2, cy - h / 2, w, h, w * 0.28), a, cx, cy) for v in xy]
    sticker(n, [(("poly", pts), "Gold" if gold else "White")], border=4, outline=4)
    shape_fill(n + " shine", [("rr", cx - w * 0.32, cy - h * 0.3, w * 0.16, h * 0.5, w * 0.08)], "White" if gold else "#FFE3F0", 70)

def mallow_stack(n, cx, by, k, w=46):
    """k marshmallows stacked up, the bottom one sitting on y = by."""
    h = w * 0.78
    for i in range(k):
        mini_mallow("%s %d" % (n, i), cx + (6 if i % 2 else -4), by - h / 2 - i * (h - 4), w, gold=(i == k - 1 and k > 3))

def flame(n, cx, by, s=1.0):
    sticker(n, [(("poly", [cx - 34 * s, by, cx - 30 * s, by - 50 * s, cx - 12 * s, by - 34 * s, cx, by - 86 * s, cx + 14 * s, by - 40 * s,
                           cx + 28 * s, by - 60 * s, cx + 34 * s, by]), "#FF8A3C")], border=4, outline=4)
    shape_fill(n + " core", [("poly", [cx - 16 * s, by - 2, cx - 8 * s, by - 34 * s, cx + 2 * s, by - 52 * s, cx + 12 * s, by - 30 * s, cx + 18 * s, by - 2])], "Gold")

def campfire(n, cx, by, s=1.0, ring="Red"):
    flame(n + " flame", cx, by - 14 * s, s)
    sticker(n + " logs", [(("poly", rot_poly(cx, by - 10 * s, [(-50, -7), (50, -7), (50, 7), (-50, 7)], 0.25, s)), "#8A5A44"),
                          (("poly", rot_poly(cx, by - 10 * s, [(-50, -7), (50, -7), (50, 7), (-50, 7)], -0.25, s)), "#8A5A44")], border=3, outline=3)
    for i in range(5):
        sticker("%s stone %d" % (n, i), [(("circ", cx + (i - 2) * 24 * s, by - 2 * s, 11 * s), ring)], border=3, outline=3)

def little_barn(n, cx, by, w, h, roof="Red"):
    """The open barn over a campfire, seen from the field: two posts, a back wall, a gable roof."""
    sticker(n + " back", [(("rect", cx - w / 2 + 10, by - h, w - 20, h), "#FFC2CF")], border=0, outline=4)
    for sx in (-1, 1):
        sticker("%s post %d" % (n, sx), [(("rr", cx + sx * (w / 2 - 6) - 9, by - h, 18, h, 4), "#FFF0F6")], border=4, outline=4)
    sticker(n + " roof", [(("poly", [cx - w / 2 - 34, by - h + 6, cx, by - h - w * 0.42, cx + w / 2 + 34, by - h + 6]), roof)], border=6, outline=4)
    shape_fill(n + " roof trim", [("poly", [cx - w / 2 - 20, by - h - 2, cx, by - h - w * 0.36, cx + w / 2 + 20, by - h - 2, cx + w / 2 + 6, by - h - 2,
                                             cx, by - h - w * 0.3, cx - w / 2 - 6, by - h - 2])], "White", 70)

def marshmallow_noob():
    x, y = STEP_AT[0]   # 1) the tractor's bin pops marshmallows out: run over them and they stack on your head
    scene("Step 1", x, y)
    mm_bin("Step 1 bin", x + 22, y + 300, 170)
    arc_arrow("Step 1 pop", x + 110, y + 170, x + 300, y + 420, 150, "Pink", dots=5)
    mini_mallow("Step 1 popped", x + 260, y + 92, 40, a=0.5)
    mini_mallow("Step 1 loose", x + 300, y + 448, 48)
    A = noob("Step 1 noob", x + 410, y + 480, 1.55, "run", "grin", facing=-1)
    mallow_stack("Step 1 stack", A["head_top"][0] + 8, A["head_top"][1] - 2, 3, 40)
    motion("Step 1 run lines", x + 458, y + 360, length=40, gap=20)
    x, y = STEP_AT[1]   # 2) bring the stack home to your campfire under your barn: roasted = points
    scene("Step 2", x, y)
    little_barn("Step 2 barn", x + 175, y + 430, 200, 150)
    campfire("Step 2 fire", x + 175, y + 430, 0.95)
    A = noob("Step 2 noob", x + 390, y + 480, 1.55, "carry", "grin", facing=-1)
    mallow_stack("Step 2 stack", A["head_top"][0], A["head_top"][1] - 4, 4, 40)
    arrow("Step 2 home", x + 330, y + 470, x + 260, y + 470, "Mint", t=18, hw=26, hl=30, border=6)
    plus("Step 2 points", "+4", x + 410, y + 90, 92)
    x, y = STEP_AT[2]   # 3) the tractor, a chicken or the stampede knocks you over: your stack spills for anyone to grab
    scene("Step 3", x, y)
    mm_chicken("Step 3 chicken", x + 400, y + 470, 0.85)
    motion("Step 3 charge lines", x + 455, y + 340, length=45, gap=22)
    noob("Step 3 noob", x + 210, y + 470, 1.45, "fall", "dizzy", tilt=-1.1)
    burst("Step 3 hit", x + 285, y + 400, 34, "Red")
    for i, (mx, my, a) in enumerate([(x + 90, y + 150, -0.5), (x + 180, y + 95, 0.3), (x + 280, y + 150, 0.8), (x + 60, y + 260, 1.2)]):
        mini_mallow("Step 3 spill %d" % i, mx, my, 40, gold=(i == 1), a=a)
    no_badge("Step 3 no", x + 430, y + 100)
    x, y = PIC
    picture_disc("Picture", x, y, "Pink")
    flame("Picture flame", x + 128, y + 222, 1.0)
    mallow_stack("Picture stack", x + 128, y + 150, 3, 50)

def cocoa_noob():
    x, y = STEP_AT[0]   # 1) stand on a shadow to catch the falling nugget
    scene("Step 1", x, y)
    shadow_spot("Step 1 shadow", x + 256, y + 462, 190, 52, op=45)
    noob("Step 1 noob", x + 256, y + 466, 1.8, "carry", "grin")
    nugget("Step 1 nugget", x + 256, y + 100, 46)
    motion("Step 1 fall lines", x + 210, y + 10, n_lines=3, length=50, gap=40, vertical=True)
    ok_badge("Step 1 ok", x + 430, y + 120)
    x, y = STEP_AT[1]   # 2) on the bridge, chocolate balls knock nuggets off
    win = layer("Step 2 window"); sel(("rr", x, y, 512, 512, 40)); grad(win, "#FFE3F0", "#E6F6FF", x, y, x, y + 300); none()
    river = layer("Step 2 river"); sel(("rr", x, y + 330, 512, 182, 40)); sel(("rect", x, y + 330, 512, 50), "add")
    grad(river, "#8A4A28", "#5A2E18", x, y + 330, x, y + 512); none()
    sticker("Step 2 bridge", [(("rr", x + 10, y + 330, 492, 36, 10), "Wafer")], border=5, outline=4)
    for i in range(8):
        shape_fill("Step 2 plank line %d" % i, [("rect", x + 60 + i * 56, y + 332, 5, 32)], shade("Wafer")["Deep"])
    noob("Step 2 noob", x + 340, y + 330, 1.5, "carry", "o")
    nugget("Step 2 knocked nugget", x + 450, y + 110, 30)
    motion("Step 2 fly lines", x + 380, y + 70, n_lines=2, length=40)
    sticker("Step 2 ball", [(("circ", x + 140, y + 286, 42), "Choc"), (("ell", x + 114, y + 260, 28, 14), "White", 40.0)], border=6, outline=4)
    motion("Step 2 roll lines", x + 30, y + 256, length=50)
    rl = layer("Step 2 rim"); sel(("rr", x + 3, y + 3, 506, 506, 38)); stroke(rl, "Icing", 7); none()
    x, y = STEP_AT[2]   # 3) drop your nuggets in the mine cart: most nuggets wins
    scene("Step 3", x, y)
    cart("Step 3 cart", x + 170, y + 470, 210)
    for i, (sx, sy) in enumerate([(x + 130, y + 330), (x + 205, y + 325)]):
        nugget("Step 3 cart nugget %d" % i, sx, sy, 30)
    A = noob("Step 3 noob", x + 400, y + 470, 1.8, "carry", "grin", facing=-1)
    nugget("Step 3 held nugget", A["head_top"][0], A["head_top"][1] - 30, 30)
    arc_arrow("Step 3 drop", x + 360, y + 140, x + 190, y + 250, 70, "Mint", dots=4)
    plus("Step 3 plus", "+1", x + 110, y + 120, 90)
    x, y = PIC
    picture_disc("Picture", x, y, "Mint")
    for i, (sx, sy, r) in enumerate([(x + 96, y + 150, 44), (x + 160, y + 150, 44), (x + 128, y + 96, 44)]):
        nugget("Picture nugget %d" % i, sx, sy, r)

def jellybean_noob():
    k = 512 / 330.0
    x, y = STEP_AT[0]   # 1) your crane's hook sweeps over the rails
    scene_window("Step 1", x, y)
    j_arm("Step 1 arm", x + 30, x + 482, y + 80, k)
    cable("Step 1 cable", x + 300, y + 86, y + 186)
    hook("Step 1 hook", x + 300, y + 214, 1.5)
    double_arrow("Step 1 sweep arrows", x + 150, x + 470, y + 290, t=22, hw=30, hl=36)
    j_track("Step 1 rail", x + 160, x + 480, y + 440, k)
    noob("Step 1 noob", x + 90, y + 480, 1.6, "point", "smile")
    x, y = STEP_AT[1]   # 2) drop it on a carriage to grab it
    scene_window("Step 2", x, y)
    j_arm("Step 2 arm", x + 30, x + 482, y + 80, k)
    cable("Step 2 cable", x + 300, y + 86, y + 244)
    j_track("Step 2 rail", x + 150, x + 480, y + 440, k)
    carriage("Step 2 carriage", x + 310, y + 436, 260, "Green")
    hook("Step 2 hook", x + 300, y + 268, 1.5)
    arrow("Step 2 drop arrow", x + 440, y + 120, x + 440, y + 260, t=22, hw=30, hl=36, border=7)
    noob("Step 2 noob", x + 90, y + 480, 1.6, "cheer", "grin")
    x, y = STEP_AT[2]   # 3) +1 lollipop per carriage; purple ones go boom
    scene_window("Step 3", x, y)
    j_track("Step 3 track", x + 30, x + 330, y + 440, k)
    carriage("Step 3 carriage", x + 200, y + 436, 220, "Green")
    lollipop("Step 3 lollipop", x + 110, y + 130, 2.6)
    plus("Step 3 plus one", "+1", x + 240, y + 130, 110)
    noob("Step 3 noob", x + 420, y + 480, 1.5, "cheer", "grin")
    sticker("Step 3 purple bean", [(("ell", x + 360, y + 70, 110, 70), "Purple"), (("ell", x + 380, y + 82, 44, 16), "White", 60.0)], border=5, outline=5)
    burst("Step 3 boom", x + 470, y + 90, 26, "#FF78E6")
    no_badge("Step 3 no", x + 450, y + 190, 34)
    x, y = PIC
    sticker("Picture", [(("circ", x + 128, y + 128, 110), "Blue"), (("ell", x + 62, y + 118, 132, 82), "Green"),
                        (("ell", x + 84, y + 132, 50, 20), "White", 55.0)], border=12, outline=7)
    hook("Picture hook", x + 128, y + 92, 1.25)

def taffy_noob():
    x, y = STEP_AT[0]   # 1) hold, then let go in the green zone for a full-power fling
    scene("Step 1", x, y)
    plane("Step 1 plane", x + 220, y + 200, 1.7, -0.3)
    arrow("Step 1 fling arrow", x + 340, y + 150, x + 470, y + 70, t=20, hw=28, hl=34, border=7)
    bx, bw, by_, bh = x + 56, 400, y + 370, 60
    sticker("Step 1 bar", [(("rr", bx, by_, bw, bh, 30), "Icing")], border=0, outline=6)
    shape_fill("Step 1 bar pink", [("rr", bx + 8, by_ + 6, 240, bh - 12, 24)], "#FFB8DC")
    shape_fill("Step 1 bar green", [("rr", bx + 250, by_ + 6, 90, bh - 12, 12)], "Green")
    sticker("Step 1 marker", [(("poly", [bx + 296, by_ - 6, bx + 276, by_ - 44, bx + 316, by_ - 44]), "Gold"), (("rr", bx + 290, by_ - 6, 12, bh + 12, 6), "Gold")], border=4, outline=4)
    ok_badge("Step 1 ok", x + 400, y + 470, 34)
    x, y = STEP_AT[1]   # 2) clouds bounce you, dodge the licorice, grab Pixy Sticks
    scene("Step 2", x, y, ground=None)
    cloud("Step 2 cloud", x + 130, y + 420, 1.1)
    arrow("Step 2 bounce arrow", x + 130, y + 350, x + 170, y + 240, t=18, hw=26, hl=30, border=6)
    plane("Step 2 plane", x + 230, y + 170, 1.1, -0.5)
    sticker("Step 2 licorice", [(("poly", arrow_poly(x + 330, y + 320, x + 470, y + 440, 34, 17, 1)), "Outline")], border=6, outline=3)
    no_badge("Step 2 no licorice", x + 440, y + 320, 30)
    sticker("Step 2 pixy stick", [(("poly", arrow_poly(x + 360, y + 160, x + 480, y + 60, 30, 15, 1)), "Purple")], border=6, outline=4)
    for i in range(3):
        px, py = x + 380 + i * 34, y + 143 - i * 29
        shape_fill("Step 2 stick stripe %d" % i, [("poly", arrow_poly(px - 10, py - 12, px + 10, py + 12, 8, 4, 1))], "Icing")
    sparkle("Step 2 sparkle", x + 450, y + 200, 22, "Gold")
    x, y = STEP_AT[2]   # 3) fly again and again: your best flight counts
    scene("Step 3", x, y, ground="#FFD9EC")
    for i, d in enumerate([170, 300, 430]):
        sticker("Step 3 flag pole %d" % i, [(("rr", x + d - 4, y + 270, 8, 80, 4), "Outline")], border=0, outline=2)
        sticker("Step 3 flag %d" % i, [(("poly", [x + d + 4, y + 270, x + d + 56, y + 290, x + d + 4, y + 310]), "Gold" if i == 2 else "Icing")], border=3, outline=3)
    dots = [(x + 60 + t * 38, y + 380 - math.sin(t / 10.0 * math.pi) * 230) for t in range(11)]
    for i, (px, py) in enumerate(dots):
        if i not in (4, 5, 6):
            shape_fill("Step 3 path %d" % i, [("circ", px, py, 7)], "Icing")
    plane("Step 3 plane", dots[5][0], dots[5][1] - 30, 0.9, 0.1)
    winner_star("Step 3 star", x + 456, y + 200, 38)
    x, y = PIC
    picture_disc("Picture", x, y, "Mint")
    plane("Picture plane", x + 128, y + 130, 1.15, -0.2)

def donut_noob():
    x, y = STEP_AT[0]   # 1) on your turn, run to any worker and open their box
    scene("Step 1", x, y)
    noob("Step 1 noob", x + 120, y + 470, 1.6, "run", "grin")
    motion("Step 1 run lines", x + 20, y + 360, length=50)
    arrow("Step 1 run arrow", x + 190, y + 250, x + 300, y + 250, t=20, hw=28, hl=34, border=7)
    player("Step 1 worker", x + 400, y + 470, 3.2, "Icing")
    box("Step 1 box", x + 400, y + 310, 150, open_=True)
    sparkle("Step 1 sparkle", x + 470, y + 160, 22, "Gold")
    x, y = STEP_AT[1]   # 2) glazed = safe, jelly = splat, you're out
    scene("Step 2", x, y)
    A = noob("Step 2 safe noob", x + 130, y + 470, 1.5, "carry", "grin")
    donut("Step 2 glazed", A["head_top"][0], A["head_top"][1] - 60, 56)
    ok_badge("Step 2 safe", x + 130, y + 80, 38)
    noob("Step 2 out noob", x + 370, y + 460, 1.5, "fall", "dizzy", tilt=1.4)
    splat("Step 2 splat", x + 390, y + 300, 62)
    donut("Step 2 jelly", x + 390, y + 200, 50, icing="#FFD9B8", jelly=True)
    no_badge("Step 2 out", x + 390, y + 80, 38)
    x, y = STEP_AT[2]   # 3) more jelly every round: last one standing wins
    scene("Step 3", x, y)
    A = noob("Step 3 winner", x + 256, y + 470, 1.9, "cheer", "grin")
    crown("Step 3 crown", A["head_top"][0], A["head_top"][1] - 4, 70)
    for i, (sx, sy) in enumerate([(x + 80, y + 440), (x + 430, y + 440), (x + 90, y + 150), (x + 420, y + 140)]):
        splat("Step 3 splat %d" % i, sx, sy, 38)
    x, y = PIC
    picture_disc("Picture", x, y, "Blue")
    donut("Picture donut", x + 128, y + 128, 80)

# Butterscotch Swipe's loot and seagull (the "Mix" retheme, PenguinoDolphino 2026-12-23: beach toys and sunhats, seagulls swoop)
def sand_bucket(n, cx, by, w):
    h = w * 0.85
    sticker(n, [(("poly", [cx - w / 2, by - h, cx + w / 2, by - h, cx + w * 0.4, by, cx - w * 0.4, by]), "#FF78B4"),
                (("rr", cx - w * 0.55, by - h - w * 0.08, w * 1.1, w * 0.16, w * 0.08), "Icing"),
                (("ell", cx - w * 0.42, by - h - w * 0.06, w * 0.84, w * 0.14), "#F0D080"),
                (("poly", [cx + w * 0.15, by - h - w * 0.05, cx + w * 0.28, by - h - w * 0.05, cx + w * 0.52, by - h - w * 0.75, cx + w * 0.4, by - h - w * 0.78]), "Gold"),
                (("rr", cx + w * 0.3, by - h - w * 1.05, w * 0.32, w * 0.34, w * 0.1), "Gold")], border=5, outline=4)

def sunhat(n, cx, by, w):
    sticker(n, [(("ell", cx - w / 2, by - w * 0.22, w, w * 0.3), "#F0D080"),
                (("ell", cx - w * 0.27, by - w * 0.52, w * 0.54, w * 0.5), "#F0D080"),
                (("rr", cx - w * 0.27, by - w * 0.22, w * 0.54, w * 0.1, w * 0.05), "Pink"),
                (("circ", cx + w * 0.3, by - w * 0.18, w * 0.07), "Pink")], border=5, outline=4)

def gold_duck(n, cx, by, w):
    sticker(n, [(("ell", cx - w / 2, by - w * 0.6, w, w * 0.6), "Gold"),
                (("poly", [cx + w * 0.3, by - w * 0.45, cx + w * 0.62, by - w * 0.75, cx + w * 0.5, by - w * 0.3]), "Gold"),
                (("circ", cx - w * 0.22, by - w * 0.78, w * 0.26), "Gold"),
                (("poly", [cx - w * 0.44, by - w * 0.82, cx - w * 0.72, by - w * 0.74, cx - w * 0.44, by - w * 0.66]), "#FF8C28"),
                (("circ", cx - w * 0.28, by - w * 0.86, w * 0.045), "Outline"),
                (("ell", cx - w * 0.1, by - w * 0.5, w * 0.4, w * 0.18), shade("Gold")["Light"])], border=5, outline=4)
    sparkle(n + " sparkle", cx + w * 0.55, by - w * 0.95, max(10, w * 0.12))

def seagull(n, cx, cy, s=1.0, dive=False):
    """A cartoon seagull facing left; dive: nose down, wings swept back."""
    a = -0.6 if dive else 0.0
    def R(pts):
        return [v for xy in _rot(pts, a, cx, cy) for v in xy]
    W, G, O = "White", "#96A0AF", "#FF8C28"
    body = [(cx - 50 * s, cy - 10 * s), (cx - 20 * s, cy - 26 * s), (cx + 40 * s, cy - 18 * s), (cx + 80 * s, cy - 8 * s),
            (cx + 40 * s, cy + 16 * s), (cx - 20 * s, cy + 20 * s), (cx - 50 * s, cy + 8 * s)]
    head = [(cx - 78 * s, cy - 22 * s), (cx - 58 * s, cy - 40 * s), (cx - 36 * s, cy - 34 * s), (cx - 30 * s, cy - 8 * s), (cx - 60 * s, cy - 2 * s)]
    beak = [(cx - 76 * s, cy - 20 * s), (cx - 106 * s, cy - 14 * s), (cx - 74 * s, cy - 8 * s)]
    if dive:
        wing = [(cx - 10 * s, cy - 16 * s), (cx + 50 * s, cy - 60 * s), (cx + 110 * s, cy - 50 * s), (cx + 40 * s, cy - 10 * s)]
    else:
        wing = [(cx - 14 * s, cy - 16 * s), (cx + 20 * s, cy - 90 * s), (cx + 70 * s, cy - 96 * s), (cx + 40 * s, cy - 14 * s)]
    sticker(n, [(("poly", R(wing)), G), (("poly", R(body)), W), (("poly", R(head)), W), (("poly", R(beak)), O),
                (("poly", R([(cx - 56 * s, cy - 28 * s), (cx - 50 * s, cy - 31 * s), (cx - 47 * s, cy - 25 * s), (cx - 53 * s, cy - 22 * s)])), "Outline")],
            border=6, outline=4)

def caramel_noob():
    def rider(n, cx, cy, s):
        copter(n, cx, cy, s)
        noob(n + " pilot", cx - 24 * s, cy + 58 * s + 74 * s * 1.3, s * 1.3, only=("head",), face="grin")
    x, y = STEP_AT[0]   # 1) drop early: the hook only grabs at the bottom (a sunhat off a beach-goer's head)
    sea_window("Step 1", x, y, sea="#E8B46A", deep="#B97A3A")
    A = noob("Step 1 beach-goer", x + 180, y + 500, 1.25, "carry", "o")
    rider("Step 1 copter", x + 180, y + 30, 0.85)
    cable("Step 1 cable", x + 180, y + 135, y + 300)
    hook("Step 1 hook", x + 180, y + 324, 1.2, "Gold")
    sunhat("Step 1 sunhat", A["head_top"][0], A["head_top"][1] + 6, 130)
    arrow("Step 1 drop arrow", x + 390, y + 140, x + 390, y + 380, t=22, hw=30, hl=36, border=7)
    sparkle("Step 1 grab sparkle", x + 262, y + 330, 20)
    x, y = STEP_AT[1]   # 2) buckets +1, sunhats +3, golden ducks +5
    scene("Step 2", x, y)
    sand_bucket("Step 2 bucket", x + 96, y + 340, 84)
    sunhat("Step 2 sunhat", x + 256, y + 340, 140)
    gold_duck("Step 2 duck", x + 416, y + 340, 130)
    for i, (cx, s) in enumerate([(x + 96, "+1"), (x + 256, "+3"), (x + 416, "+5")]):
        plus("Step 2 points %d" % i, s, cx, y + 430, 84)
    x, y = STEP_AT[2]   # 3) fly out of the red rings: swooping seagulls stun you
    sea_window("Step 3", x, y, sea="#E8B46A", deep="#B97A3A")
    ring = layer("Step 3 red ring"); sel(("ell", x + 60, y + 380, 280, 90)); sel(("ell", x + 82, y + 392, 236, 66), "sub")
    fill(ring, "Red"); none()
    seagull("Step 3 seagull", x + 200, y + 250, 1.0, dive=True)
    motion("Step 3 swoop lines", x + 250, y + 110, n_lines=3, length=60, gap=30, vertical=True)
    rider("Step 3 copter", x + 380, y + 120, 0.65)
    arrow("Step 3 fly away arrow", x + 290, y + 330, x + 450, y + 330, t=20, hw=28, hl=34, border=7)
    x, y = PIC
    picture_disc("Picture", x, y, "Gold")
    copter("Picture copter", x + 120, y + 70, 0.75)

def cake_noob():
    sky = ("#FFE3F0", "#FFF6F0")
    x, y = STEP_AT[0]   # 1) diggers bite holes in the cake: don't fall in, don't fall off
    scene("Step 1", x, y, sky=sky, ground=None)
    cake_slab("Step 1 cake", x, y, 512, y + 330, hole_at=(x + 256, 130))
    noob("Step 1 noob", x + 270, y + 400, 1.5, "fall", "o", tilt=0.6)
    motion("Step 1 fall lines", x + 300, y + 170, n_lines=3, length=50, gap=26, vertical=True)
    no_badge("Step 1 no", x + 420, y + 110)
    x, y = STEP_AT[1]   # 2) dodge the cherry bombs and the crane claws
    scene("Step 2", x, y, sky=sky, ground=None)
    cake_slab("Step 2 cake", x, y, 512, y + 400)
    claw("Step 2 claw", x + 120, y, y + 170)
    cherry_bomb("Step 2 cherry bomb", x + 400, y + 160, 40)
    motion("Step 2 bomb lines", x + 380, y + 30, n_lines=2, length=50, gap=40, vertical=True)
    noob("Step 2 noob", x + 256, y + 330, 1.6, "jump", "o")
    motion("Step 2 jump lines", x + 220, y + 345, n_lines=3, length=40, gap=26, vertical=True)
    x, y = STEP_AT[2]   # 3) grab a frosting swirl and throw it to knock a player down
    scene("Step 3", x, y, sky=sky, ground=None)
    cake_slab("Step 3 cake", x, y, 512, y + 400)
    A = noob("Step 3 noob", x + 130, y + 400, 1.6, "throw", "grin")
    arc_arrow("Step 3 throw", A["hand_r"][0] + 20, A["hand_r"][1] - 10, x + 360, y + 330, 110, "Pink", dots=5)
    frosting_ball("Step 3 frosting ball", x + 250, y + 150, 24)
    noob("Step 3 hit noob", x + 400, y + 410, 1.5, "fall", "dizzy", facing=-1, tilt=0.9)
    burst("Step 3 hit", x + 400, y + 330, 30, "Pink")
    x, y = PIC
    picture_disc("Picture", x, y, "Pink")
    sticker("Picture cake", [(("rr", x + 48, y + 120, 160, 80, 14), "#FFE3C8"), (("rr", x + 70, y + 70, 116, 60, 12), "#FFE3C8"),
                             (("rr", x + 40, y + 112, 176, 22, 10), "#FF9CC8"), (("rr", x + 62, y + 62, 132, 20, 10), "#FF9CC8"),
                             (("circ", x + 128, y + 52, 16), "Red")], border=6, outline=4)

def springs_noob():
    sky = ("#FFD9EC", "#E6F6FF")
    syrup = "#B8304A"
    x, y = STEP_AT[0]   # 1) walk into a bubble to pop it
    scene("Step 1", x, y, sky=sky, ground=syrup)
    noob("Step 1 noob", x + 170, y + 470, 1.8, "run", "grin")
    burst("Step 1 pop", x + 330, y + 300, 70, "#CFEFFF")
    bubble("Step 1 bubble", x + 400, y + 170, 50)
    plus("Step 1 plus", "+1", x + 340, y + 300, 80)
    x, y = STEP_AT[1]   # 2) gold bubbles count triple
    scene("Step 2", x, y, sky=sky, ground=syrup)
    bubble("Step 2 bubble", x + 140, y + 180, 70)
    bubble("Step 2 gold bubble", x + 372, y + 180, 70, gold=True)
    plus("Step 2 one", "+1", x + 140, y + 320, 84)
    plus("Step 2 three", "+3", x + 372, y + 320, 84)
    noob("Step 2 noob", x + 256, y + 480, 1.0, "cheer", "grin")
    x, y = STEP_AT[2]   # 3) a glowing vent is about to erupt: step off
    scene("Step 3", x, y, sky=sky, ground=syrup)
    vent("Step 3 vent", x + 190, y + 440, 200)
    noob("Step 3 noob", x + 390, y + 470, 1.7, "run", "o")
    arrow("Step 3 step off", x + 260, y + 280, x + 450, y + 280, t=20, hw=28, hl=34, border=7)
    no_badge("Step 3 no", x + 120, y + 120)
    x, y = PIC
    picture_disc("Picture", x, y, "Blue")
    bubble("Picture bubble", x + 110, y + 140, 70)
    bubble("Picture gold bubble", x + 178, y + 86, 38, gold=True)

# ---- gumball guns (Tundra's minigame since 2026-12-23: Gumball Go-Round, then Gummy Worm Battle) ----
def gumball_gun(n, cx, cy, s=1.0, a=0.0, c="Red"):
    """A candy-cane gumball gun on a round base at (cx, cy), the barrel pointing at angle a (0 = right, radians, + = down)."""
    sticker(n + " base", [(("circ", cx, cy, 30 * s), c)], border=5, outline=4)
    barrel = [(0, -15), (104, -15), (104, 15), (0, 15)]
    sticker(n + " barrel", [(("poly", rot_poly(cx, cy, barrel, a, s)), "White"),
                            (("poly", rot_poly(cx, cy, [(98, -21), (118, -21), (118, 21), (98, 21)], a, s)), "Gold")], border=5, outline=4)
    for k in range(3):
        x0 = 14 + k * 28
        shape_fill("%s stripe %d" % (n, k), [("poly", rot_poly(cx, cy, [(x0, -15), (x0 + 13, -15), (x0 + 5, 15), (x0 - 8, 15)], a, s))], "Red")
    shape_fill(n + " shine", [("ell", cx - 18 * s, cy - 20 * s, 18 * s, 10 * s)], "White", 70)

def gumball(n, cx, cy, r=16, c="Pink", trail=True):
    if trail:
        motion(n + " trail", cx - r * 4.2, cy - r * 0.9, n_lines=2, length=r * 2.6, gap=r * 1.1)
    sticker(n, [(("circ", cx, cy, r), c)], border=4, outline=4)
    shape_fill(n + " shine", [("ell", cx - r * 0.55, cy - r * 0.6, r * 0.5, r * 0.3)], "White", 80)

def snowman(n, cx, by, s=1.0):
    sticker(n, [(("circ", cx, by - 40 * s, 42 * s), "White"), (("circ", cx, by - 104 * s, 32 * s), "White"), (("circ", cx, by - 152 * s, 24 * s), "White"),
                (("rr", cx - 28 * s, by - 180 * s, 56 * s, 10 * s, 4 * s), "Outline"), (("rr", cx - 18 * s, by - 214 * s, 36 * s, 38 * s, 6 * s), "Outline")], border=5, outline=4)
    shape_fill(n + " scarf", [("rr", cx - 30 * s, by - 132 * s, 60 * s, 13 * s, 6 * s), ("rr", cx + 10 * s, by - 128 * s, 13 * s, 36 * s, 6 * s)], "Red")
    shape_fill(n + " nose", [("poly", [cx - 2 * s, by - 158 * s, cx + 30 * s, by - 150 * s, cx - 2 * s, by - 144 * s])], "#FF8A3D")
    shape_fill(n + " eyes", [("circ", cx - 9 * s, by - 160 * s, 4 * s), ("circ", cx + 9 * s, by - 160 * s, 4 * s)], "Outline")
    shape_fill(n + " buttons", [("circ", cx, by - 112 * s, 4 * s), ("circ", cx, by - 96 * s, 4 * s)], "Outline")

def bell(n, cx, cy, s=1.0):
    body = [cx - 10 * s, cy - 44 * s, cx + 10 * s, cy - 44 * s, cx + 30 * s, cy - 18 * s, cx + 36 * s, cy + 18 * s, cx + 48 * s, cy + 30 * s,
            cx - 48 * s, cy + 30 * s, cx - 36 * s, cy + 18 * s, cx - 30 * s, cy - 18 * s]
    sticker(n, [(("poly", body), "Gold"), (("circ", cx, cy + 36 * s, 11 * s), "Red"),
                (("poly", [cx, cy - 46 * s, cx - 30 * s, cy - 66 * s, cx - 30 * s, cy - 40 * s]), "Red"),
                (("poly", [cx, cy - 46 * s, cx + 30 * s, cy - 66 * s, cx + 30 * s, cy - 40 * s]), "Red")], border=5, outline=4)
    shape_fill(n + " shine", [("ell", cx - 22 * s, cy - 24 * s, 12 * s, 30 * s)], "White", 70)
    sparkle(n + " sparkle", cx + 48 * s, cy - 40 * s, 14 * s, "Icing")

def carousel(n, cx, by, w=300, guns=True):
    """The merry-go-round seen from the side: striped canopy, pole, a pink deck; little guns pointing out."""
    h = w * 0.62
    shape_fill(n + " pole", [("rr", cx - w * 0.04, by - h, w * 0.08, h - w * 0.06, 6)], "Gold")
    stripes = []
    for k in range(6):
        x0 = cx - w / 2 + k * w / 6
        stripes.append((("poly", [cx, by - h - w * 0.2, x0, by - h + w * 0.04, x0 + w / 6, by - h + w * 0.04]), "Pink" if k % 2 == 0 else "Icing"))
    sticker(n + " canopy", stripes, border=5, outline=4)
    sticker(n + " top", [(("circ", cx, by - h - w * 0.2, w * 0.05), "Gold")], border=3, outline=3)
    sticker(n + " deck", [(("ell", cx - w / 2, by - w * 0.1, w, w * 0.2), "Pink"), (("rr", cx - w / 2, by - w * 0.04, w, w * 0.06, 8), "Icing")], border=5, outline=4)
    if guns:
        gumball_gun(n + " gun left", cx - w * 0.34, by - w * 0.14, w / 520, math.pi + 0.15)
        gumball_gun(n + " gun right", cx + w * 0.34, by - w * 0.14, w / 520, -0.15, "Blue")

# ---- Gummy Worm Battle (2026-12-23: replaced Gumball Go-Round, whose spinning made PenguinoDolphino dizzy; "option 3 (slide rails);
# gummy worm battle theme") ----
def rail_cart(n, cx, by, w=360, c="Pink"):
    """A candy-cane rail across the picture at by, and a little cart on it at cx."""
    sticker(n + " rail", [(("rr", cx - w / 2, by - 10, w, 20, 10), "White")], border=4, outline=4)
    stripes = []
    for k in range(int(w / 40)):
        x0 = cx - w / 2 + 14 + k * 40
        stripes.append(("poly", [x0, by - 10, x0 + 16, by - 10, x0 + 8, by + 10, x0 - 8, by + 10]))
    shape_fill(n + " stripes", stripes, "Red")
    sticker(n + " cart", [(("rr", cx - 56, by - 52, 112, 40, 10), c), (("circ", cx - 34, by - 8, 14), "Outline"), (("circ", cx + 34, by - 8, 14), "Outline")], border=5, outline=4)

def parachute(n, cx, cy, w, c="Green"):
    """A gumdrop parachute: a dome with a sugar rim, two strings down to (cx, cy + w * 0.55)."""
    pts = []
    for k in range(13):
        t = math.pi * k / 12
        pts += [cx - math.cos(t) * w / 2, cy - math.sin(t) * w * 0.42]
    hang = cy + w * 0.55
    shape_fill(n + " strings", [("poly", [cx - w * 0.42, cy, cx - w * 0.42 + 5, cy, cx + 3, hang, cx - 3, hang]),
                                ("poly", [cx + w * 0.42 - 5, cy, cx + w * 0.42, cy, cx + 3, hang, cx - 3, hang])], "Outline")
    sticker(n, [(("poly", pts), c), (("rr", cx - w / 2 - 4, cy - 8, w + 8, 16, 8), "Icing")], border=5, outline=4)
    shape_fill(n + " shine", [("ell", cx - w * 0.3, cy - w * 0.32, w * 0.16, w * 0.1)], "White", 70)

def para_worm(n, cx, by, s=1.0):
    worm(n + " worm", cx, by, 3, 20 * s)
    parachute(n + " chute", cx, by - 70 * s - 60 * s - 30 * s, 130 * s)

def balloon_worm(n, cx, by, s=1.0):
    top = by - 3 * 18 * s * 1.25 - 10 * s
    shape_fill(n + " string", [("rr", cx - 2, top - 60 * s, 4, 60 * s, 2)], "Outline")
    sticker(n + " balloon", [(("ell", cx - 34 * s, top - 140 * s, 68 * s, 84 * s), "Red"),
                             (("poly", [cx, top - 58 * s, cx - 10 * s, top - 46 * s, cx + 10 * s, top - 46 * s]), "Red")], border=5, outline=4)
    shape_fill(n + " balloon shine", [("ell", cx - 20 * s, top - 126 * s, 14 * s, 22 * s)], "White", 70)
    worm(n + " worm", cx, by, 3, 18 * s, gold=True)

def crawler(n, x0, x1, by, r=22):
    """A big gummy worm crawling along the ground toward the left (its head at x0)."""
    tail(n, x0, x1, by, r)
    shape_fill(n + " eyes", [("circ", x0 - r * 0.35, by - r * 1.15, r * 0.15), ("circ", x0 + r * 0.25, by - r * 1.15, r * 0.15)], "Outline")

def tundra_noob():
    sky = ("#FFD9EC", "#E6F6FF")
    dirt = "#8A5A3C"
    x, y = STEP_AT[0]   # 1) slide your gumball gun along the rail
    scene("Step 1", x, y, sky=sky, ground=dirt)
    rail_cart("Step 1 rail", x + 256, y + 440, 420)
    noob("Step 1 noob", x + 256, y + 400, 0.95, "stand", "grin")
    gumball_gun("Step 1 gun", x + 256, y + 350, 0.85, -math.pi / 2 + 0.25)
    arrow("Step 1 left", x + 180, y + 120, x + 50, y + 120, "Mint", t=20, hw=30, hl=36, border=7)
    arrow("Step 1 right", x + 332, y + 120, x + 462, y + 120, "Mint", t=20, hw=30, hl=36, border=7)
    x, y = STEP_AT[1]   # 2) parachute worms +1, crawlers +2, golden balloon worms +5
    scene("Step 2", x, y, sky=sky, ground=dirt)
    para_worm("Step 2 para", x + 96, y + 330, 0.85)
    crawler("Step 2 crawler", x + 200, x + 330, y + 470, 20)
    balloon_worm("Step 2 balloon", x + 420, y + 330, 0.9)
    plus("Step 2 one", "+1", x + 96, y + 400, 70)
    plus("Step 2 two", "+2", x + 265, y + 380, 70)
    plus("Step 2 five", "+5", x + 420, y + 400, 70)
    x, y = STEP_AT[2]   # 3) hold fire and lead the movers
    scene("Step 3", x, y, sky=sky, ground=dirt)
    rail_cart("Step 3 rail", x + 150, y + 470, 260, "Blue")
    gumball_gun("Step 3 gun", x + 150, y + 412, 0.8, -0.8)
    gumball("Step 3 shot one", x + 250, y + 260, 13, "Pink", trail=False)
    gumball("Step 3 shot two", x + 300, y + 205, 13, "Blue", trail=False)
    gumball("Step 3 shot three", x + 350, y + 150, 13, "Gold", trail=False)
    para_worm("Step 3 para", x + 420, y + 230, 0.7)
    x, y = PIC
    picture_disc("Picture", x, y, "Purple")
    gumball_gun("Picture gun", x + 96, y + 150, 1.0, -0.45)
    gumball("Picture gumball", x + 196, y + 82, 20, "Pink", trail=False)

# ---- Zero-G Station (2026-12-23: replaced Launch Pad Scramble; PenguinoDolphino picked "Zero-G Space Station") ----
CABIN = ("#FFF0F7", "#EEE4FF")
CABIN_FLOOR = "#E8B47A"

def porthole(n, cx, cy, r):
    sticker(n, [(("circ", cx, cy, r), "Pink"), (("circ", cx, cy, r * 0.78), "#1E1840")], border=4, outline=4)
    for k, (dx, dy) in enumerate([(-0.3, -0.25), (0.25, -0.35), (0.35, 0.2), (-0.15, 0.3), (0.0, -0.02)]):
        shape_fill("%s star %d" % (n, k), [("circ", cx + dx * r, cy + dy * r, r * 0.05)], "White")

def gold_star(n, cx, cy, r):
    sticker(n, [(("poly", star_pts(cx, cy, r, r * 0.45)), "Gold")], border=5, outline=4)
    shape_fill(n + " shine", [("ell", cx - r * 0.3, cy - r * 0.35, r * 0.25, r * 0.15)], "White", 70)

def cherries(n, cx, cy, s=1.0):
    shape_fill(n + " stems", [("poly", [cx - 18 * s, cy - 6 * s, cx - 13 * s, cy - 6 * s, cx + 4 * s, cy - 52 * s, cx - 1 * s, cy - 52 * s]),
                              ("poly", [cx + 18 * s, cy - 6 * s, cx + 23 * s, cy - 6 * s, cx + 4 * s, cy - 52 * s, cx - 1 * s, cy - 52 * s])], "#4FA63C")
    sticker(n, [(("circ", cx - 18 * s, cy, 22 * s), "Red"), (("circ", cx + 22 * s, cy + 6 * s, 22 * s), "Red")], border=5, outline=4)
    shape_fill(n + " shine", [("ell", cx - 30 * s, cy - 12 * s, 9 * s, 6 * s), ("ell", cx + 10 * s, cy - 6 * s, 9 * s, 6 * s)], "White", 70)

def gold_banana(n, cx, cy, s=1.0):
    pts = []
    for k in range(9):   # the outer curve
        t = math.pi * (0.15 + 0.7 * k / 8)
        pts += [cx - math.cos(t) * 64 * s, cy + math.sin(t) * 54 * s - 30 * s]
    for k in range(9):   # the inner curve, back
        t = math.pi * (0.85 - 0.7 * k / 8)
        pts += [cx - math.cos(t) * 54 * s, cy + math.sin(t) * 16 * s - 30 * s]
    sticker(n, [(("poly", pts), "Gold")], border=5, outline=4)
    sparkle(n + " sparkle", cx + 52 * s, cy - 34 * s, 14 * s, "Icing")

def jet_puff(n, cx, cy, s=1.0):
    sticker(n, [(("circ", cx, cy, 22 * s), "Icing"), (("circ", cx - 26 * s, cy + 14 * s, 16 * s), "Icing"), (("circ", cx - 46 * s, cy + 26 * s, 11 * s), "Icing")], border=4, outline=3)

def airlock_door(n, cx, cy, w, h):
    sticker(n + " frame", [(("rr", cx - w / 2 - 14, cy - h / 2 - 14, w + 28, h + 28, 12), "Gold"), (("rr", cx - w / 2, cy - h / 2, w, h, 8), "#1E1840")], border=5, outline=4)
    stripes = []
    for k in range(5):
        y0 = cy - h / 2 - 14 + k * (h + 28) / 5
        stripes.append(("poly", [cx - w / 2 - 14, y0, cx - w / 2, y0 + 10, cx - w / 2, y0 + 24, cx - w / 2 - 14, y0 + 14]))
    shape_fill(n + " stripes", stripes, "Outline")
    for k, (dx, dy) in enumerate([(-0.2, -0.3), (0.15, 0.1), (-0.1, 0.32)]):
        shape_fill("%s star %d" % (n, k), [("circ", cx + dx * w, cy + dy * h, 4)], "White")
    sticker(n + " light", [(("circ", cx, cy - h / 2 - 34, 16), "Red")], border=4, outline=4)

def sundae_noob():
    x, y = STEP_AT[0]   # 1) float and fly with the jetpack
    scene("Step 1", x, y, sky=CABIN, ground=CABIN_FLOOR, gy=0.84)
    porthole("Step 1 porthole", x + 400, y + 120, 64)
    jet_puff("Step 1 puff", x + 200, y + 372, 1.2)
    noob("Step 1 noob", x + 260, y + 370, 1.4, "jump", "grin", tilt=0.45)
    motion("Step 1 lines", x + 60, y + 190, n_lines=3, length=60, gap=30)
    arrow("Step 1 up", x + 400, y + 380, x + 400, y + 250, "Mint", t=20, hw=28, hl=34, border=7)
    x, y = STEP_AT[1]   # 2) stars +1, cherries +3, golden bananas +5
    scene("Step 2", x, y, sky=CABIN, ground=CABIN_FLOOR, gy=0.84)
    gold_star("Step 2 star", x + 96, y + 240, 56)
    cherries("Step 2 cherries", x + 256, y + 260, 1.2)
    gold_banana("Step 2 banana", x + 416, y + 250, 1.0)
    plus("Step 2 one", "+1", x + 96, y + 380, 76)
    plus("Step 2 three", "+3", x + 256, y + 380, 76)
    plus("Step 2 five", "+5", x + 416, y + 380, 76)
    x, y = STEP_AT[2]   # 3) the alarm: fly away from the open airlock
    scene("Step 3", x, y, sky=("#FFD6DE", "#FFE9EE"), ground=CABIN_FLOOR, gy=0.84)
    airlock_door("Step 3 airlock", x + 430, y + 250, 110, 220)
    for k in range(3):
        motion("Step 3 suck %d" % k, x + 230, y + 170 + k * 70, n_lines=1, length=110, gap=0)
    noob("Step 3 noob", x + 170, y + 380, 1.25, "run", "o", facing=-1, tilt=0.2)
    arrow("Step 3 away", x + 150, y + 110, x + 30, y + 110, "Mint", t=20, hw=28, hl=34, border=7)
    sticker("Step 3 alarm glow", [(("circ", x + 430, y + 106, 8), "Icing")], border=0, outline=0)
    x, y = PIC
    picture_disc("Picture", x, y, "Purple")
    porthole("Picture porthole", x + 128, y + 128, 92)
    gold_star("Picture star", x + 128, y + 128, 50)

def city_noob():
    x, y = STEP_AT[0]   # 1) cross to the other sidewalk
    road("Step 1", x, y)
    taxi("Step 1 taxi", x + 400, y + 300, 0.9, facing=-1)
    noob("Step 1 noob", x + 150, y + 490, 1.3, "run", "grin")
    arrow("Step 1 cross arrow", x + 256, y + 400, x + 256, y + 180, t=22, hw=30, hl=36, border=7)
    ok_badge("Step 1 ok", x + 110, y + 80)
    x, y = STEP_AT[1]   # 2) then cross back: every crossing counts
    road("Step 2", x, y)
    noob("Step 2 noob", x + 150, y + 200, 1.1, "cheer", "grin")
    arrow("Step 2 back arrow", x + 256, y + 180, x + 256, y + 430, t=22, hw=30, hl=36, border=7)
    plus("Step 2 plus", "+1", x + 400, y + 80, 90)
    x, y = STEP_AT[2]   # 3) wait on the yellow middle strip if you need to
    road("Step 3", x, y)
    taxi("Step 3 taxi far", x + 110, y + 290, 0.8, facing=1)
    motion("Step 3 far lines", x + 10, y + 230, length=40)
    noob("Step 3 noob", x + 300, y + 316, 1.1, "stand", "smile")
    taxi("Step 3 taxi near", x + 400, y + 410, 0.9, facing=-1)
    motion("Step 3 near lines", x + 470, y + 340, length=40)
    ok_badge("Step 3 ok", x + 420, y + 80)
    x, y = PIC
    picture_disc("Picture", x, y, "Blue")
    taxi("Picture taxi", x + 128, y + 180, 1.1)

def manor_noob():
    sky = ("#5A3A8A", "#7A5AA8")
    floor = "#3A2A5A"
    x, y = STEP_AT[0]   # 1) grab candy corn; gold pumpkins are worth 3
    scene("Step 1", x, y, sky=sky, ground=floor)
    noob("Step 1 noob", x + 120, y + 470, 1.7, "run", "grin")
    candy_corn("Step 1 candy corn", x + 290, y + 410, 1.3)
    plus("Step 1 one", "+1", x + 290, y + 270, 76)
    pumpkin("Step 1 pumpkin", x + 420, y + 410, 40)
    plus("Step 1 three", "+3", x + 420, y + 270, 76)
    x, y = STEP_AT[1]   # 2) the ghost's light makes you drop half
    scene("Step 2", x, y, sky=sky, ground=floor)
    ghost("Step 2 ghost", x + 110, y + 150, 1.0, light_to=(x + 360, y + 380))
    noob("Step 2 noob", x + 370, y + 470, 1.6, "cheer", "o")
    for i, (cx, cy) in enumerate([(x + 300, y + 430), (x + 450, y + 410), (x + 420, y + 470)]):
        candy_corn("Step 2 dropped corn %d" % i, cx, cy, 0.8)
    no_badge("Step 2 no", x + 440, y + 100)
    x, y = STEP_AT[2]   # 3) hide behind a pillar
    scene("Step 3", x, y, sky=sky, ground=floor)
    ghost("Step 3 ghost", x + 100, y + 150, 0.9, light_to=(x + 300, y + 330))
    noob("Step 3 noob", x + 420, y + 470, 1.5, "stand", "grin")
    pillar("Step 3 pillar", x + 300, y + 180, 70, 300)
    ok_badge("Step 3 ok", x + 430, y + 110)
    x, y = PIC
    picture_disc("Picture", x, y, "Purple")
    ghost("Picture ghost", x + 118, y + 140, 0.95)

def throne(n, cx, by, s=1.0):
    sticker(n, [(("rr", cx - 50 * s, by - 160 * s, 24 * s, 160 * s, 6), "Gold"),
                (("rr", cx - 50 * s, by - 72 * s, 100 * s, 28 * s, 6), "Gold"),
                (("rr", cx - 40 * s, by - 94 * s, 84 * s, 26 * s, 10), "Pink"),
                (("rr", cx + 34 * s, by - 46 * s, 16 * s, 46 * s, 4), "Gold"),
                (("rr", cx - 50 * s, by - 46 * s, 16 * s, 46 * s, 4), "Gold"),
                (("circ", cx - 38 * s, by - 170 * s, 15 * s), "Red")], border=4, outline=4)

def ramp(n, x0, y0, x1, y1, t=30, c="Pink"):
    sticker(n, [(("poly", [x0, y0, x1, y1, x1, y1 + t, x0, y0 + t]), c)], border=4, outline=4)

def cannonball(n, cx, cy, r, c="#FF6FA8"):
    sticker(n, [(("circ", cx, cy, r), c)], border=5, outline=4)
    shape_fill(n + " shine", [("ell", cx - r * 0.65, cy - r * 0.6, r * 0.45, r * 0.35)], "White", 50)

def castle_wall(n, x, y, w, h, c="#FFF0F6"):
    pts = [("rect", x, y, w, h), c]
    merlons = [(("rect", x + i * w / 4 + 4, y - 26, w / 8, 28), "#FF6FA8") for i in range(4)]
    sticker(n, [(("rect", x, y, w, h), c)] + merlons, border=4, outline=4)

def drawbridge(n, hx, hy, length, a, t=22):
    ex, ey = hx - length * math.cos(a), hy - length * math.sin(a)
    nx, ny = math.sin(a) * t, -math.cos(a) * t
    sticker(n, [(("poly", [hx, hy, ex, ey, ex - nx, ey - ny, hx - nx, hy - ny]), "#96603C")], border=4, outline=4)

def caramel_pour(n, cx, top, by, w=34):
    sticker(n, [(("rr", cx - w / 2, top, w, by - top, w / 2), "#D68C32"), (("ell", cx - w * 1.7, by - 14, w * 3.4, 30), "#D68C32")], border=4, outline=4)
    shape_fill(n + " shine", [("rr", cx - w / 4, top + 10, w / 5, (by - top) * 0.6, 4)], "White", 40)

def castle_noob():
    sky = ("#FFE3F0", "#E6F6FF")
    floor = "#E8DDF0"
    x, y = STEP_AT[0]   # 1) race up the castle to the throne: first one there is crowned
    scene("Step 1", x, y, sky=sky, ground=floor)
    castle_wall("Step 1 keep", x + 300, y + 200, 212, 300)
    ramp("Step 1 ramp", x + 20, y + 470, x + 330, y + 200, t=34)
    throne("Step 1 throne", x + 430, y + 200, 0.75)
    crown("Step 1 crown", x + 420, y + 50, 70)
    noob("Step 1 noob", x + 170, y + 336, 1.35, "run", "grin", tilt=-0.25)
    arrow("Step 1 up", x + 150, y + 470, x + 300, y + 340, "Mint", t=20, hw=28, hl=34, border=7)
    x, y = STEP_AT[1]   # 2) the drawbridge lifts: off it, or into the moat
    scene("Step 2", x, y, sky=sky, ground="#78C8FF", gy=0.72)
    castle_wall("Step 2 gate", x + 380, y + 120, 132, 250)
    drawbridge("Step 2 bridge", x + 380, y + 368, 230, 1.05)
    noob("Step 2 noob", x + 170, y + 330, 1.25, "fall", "o", tilt=-1.0)
    burst("Step 2 splash", x + 160, y + 420, 46, "#B8E4FF", "Icing")
    motion("Step 2 fall lines", x + 230, y + 120, n_lines=3, length=50, gap=24, vertical=True)
    no_badge("Step 2 no", x + 80, y + 90)
    x, y = STEP_AT[2]   # 3) dodge the caramel and the rolling cannonballs
    scene("Step 3", x, y, sky=sky, ground=floor)
    sticker("Step 3 ceiling", [(("rect", x + 6, y + 30, 190, 50), "#FFF0F6"), (("rr", x + 70, y + 66, 44, 16, 4), "Outline")], border=4, outline=4)
    caramel_pour("Step 3 caramel", x + 92, y + 78, y + 400, w=38)
    sticker("Step 3 drop", [(("circ", x + 150, y + 200, 12), "#D68C32")], border=3, outline=3)
    sticker("Step 3 drop 2", [(("circ", x + 40, y + 260, 9), "#D68C32")], border=3, outline=3)
    ramp("Step 3 ramp", x + 170, y + 440, x + 512, y + 330, t=30)
    cannonball("Step 3 ball", x + 430, y + 313, 38)
    motion("Step 3 roll lines", x + 476, y + 270, n_lines=2, length=30)
    noob("Step 3 noob", x + 270, y + 330, 1.25, "jump", "grin")
    ok_badge("Step 3 ok", x + 430, y + 100)
    x, y = PIC
    picture_disc("Picture", x, y, "Purple")
    throne("Picture throne", x + 140, y + 210, 0.95)
    crown("Picture crown", x + 128, y + 66, 84)

SHEETS = {
    "Marshmallow": marshmallow_noob, "Cocoa": cocoa_noob, "Jellybean": jellybean_noob, "Taffy": taffy_noob,
    "Donut": donut_noob, "Caramel": caramel_noob, "Cake": cake_noob, "Springs": springs_noob, "Tundra": tundra_noob,
    "Sundae": sundae_noob, "City": city_noob, "Manor": manor_noob, "Castle": castle_noob,
}

def build_noob(names=None, save_it=True):
    """Draws the sheets (and saves .xcf + .png into UI/Minigames when save_it)."""
    global img
    for name in names or list(SHEETS):
        start(1024, 1024)
        SHEETS[name]()
        flush()
        if save_it:
            save("UI_Minigame_" + name, "Minigames")
        print("drew UI_Minigame_" + name)
    return img
