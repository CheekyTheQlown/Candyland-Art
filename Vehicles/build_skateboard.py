# The VIP gingerbread skateboard (PenguinoDolphino 2026-12-23: "Remake the skateboard in blender. Very detailed.").
# Run inside Blender (MCP / Python console): exec(open(r"<this file>").read())  -> builds GingerbreadSkateboard in a clean scene
# and saves Vehicles/GingerbreadSkateboard.blend. Then export with the game repo's docs/art/tools/export_fbx.py.
# 1 m = 1 stud. Front (the nose) = Blender -Y (Roblox -Z). Origin: bottom centre (the wheels stand on z = 0).
# One material per mesh (a Roblox part has one color): deck, icing, trucks, wheels, wheel stripes, gumdrops x3, sprinkles x3.

import bpy, bmesh, math, random
from mathutils import Vector, Matrix

OUT = r"C:/Users/Thursday/Documents/Projects/Candyland-Art/Vehicles/GingerbreadSkateboard.blend"
NAME = "GingerbreadSkateboard"

# ---------- sizes ----------
L, W, T = 2.0, 0.62, 0.16      # deck half-length (along Y), half-width, thickness
DECK_Z = 0.62                  # deck centre height (flat middle)
KICK_START, KICK_K = 1.30, 0.75  # kicktails: from |y| = 1.30 the deck curves up (z += K * d^2)
TRUCK_Y = 1.18
WHEEL_R, WHEEL_HW, WHEEL_X = 0.21, 0.09, 0.52

def bend(y):
    d = max(0.0, abs(y) - KICK_START)
    return KICK_K * d * d

def half_width(y):
    c = L - W
    if abs(y) <= c:
        return W
    return math.sqrt(max(W * W - (abs(y) - c) ** 2, 0.0009))

def top_z(y):
    return DECK_Z + bend(y) + T / 2

# ---------- scene + materials ----------
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.meshes):
    bpy.data.meshes.remove(m)

def material(name, hexcol, rough, coat=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    h = hexcol.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    bsdf.inputs["Base Color"].default_value = (*lin, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0
    for key in ("Coat Weight", "Coat"):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = coat
            break
    m.diffuse_color = (*lin, 1)
    return m

MAT = {
    "Gingerbread": material("Gingerbread", "#B8733A", 0.5, 0.2),
    "Icing_White": material("Icing_White", "#FFF6F0", 0.35, 0.4),
    "Candy_Gold": material("Candy_Gold", "#FFC21A", 0.25, 0.8),
    "Candy_Red": material("Candy_Red", "#FF3B5C", 0.25, 0.6),
    "Gummy_Red": material("Gummy_Red", "#FF2E4D", 0.12, 1.0),
    "Gummy_Green": material("Gummy_Green", "#4BE36B", 0.12, 1.0),
    "Gummy_Yellow": material("Gummy_Yellow", "#FFD000", 0.12, 1.0),
    "Candy_PinkHot": material("Candy_PinkHot", "#FF4FA3", 0.25, 0.6),
    "Candy_Blue": material("Candy_Blue", "#3FA9FF", 0.25, 0.6),
    "Candy_Mint": material("Candy_Mint", "#5BE7C4", 0.25, 0.6),
}

root = bpy.data.objects.new(NAME, None)
bpy.context.scene.collection.objects.link(root)

def finish(bm, part, mat):
    me = bpy.data.meshes.new(NAME + "_" + part)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(MAT[mat])
    ob = bpy.data.objects.new(NAME + "_" + part, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = root
    return ob

def ring_faces(bm, rings, closed_ring=True):
    for a, b in zip(rings, rings[1:]):
        n = len(a)
        for i in range(n if closed_ring else n - 1):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))

def cap(bm, ring, center):
    c = bm.verts.new(center)
    n = len(ring)
    for i in range(n):
        bm.faces.new((ring[i], ring[(i + 1) % n], c))

# ---------- the deck: lofted rounded cross-sections along Y, kicktails bent up ----------
bm = bmesh.new()
N, M, P = 44, 18, 0.35
rings = []
for i in range(N):
    u = -math.pi / 2 + math.pi * i / (N - 1)
    y = L * math.sin(u) * 0.997
    w = half_width(y)
    zc = DECK_Z + bend(y)
    ring = []
    for j in range(M):
        a = 2 * math.pi * j / M
        ca, sa = math.cos(a), math.sin(a)
        x = w * math.copysign(abs(ca) ** P, ca)
        z = (T / 2) * math.copysign(abs(sa) ** P, sa)
        ring.append(bm.verts.new((x, y, zc + z)))
    rings.append(ring)
ring_faces(bm, rings)
cap(bm, rings[0][::-1], (0, rings[0][0].co.y - 0.004, DECK_Z + bend(rings[0][0].co.y)))
cap(bm, rings[-1], (0, rings[-1][0].co.y + 0.004, DECK_Z + bend(rings[-1][0].co.y)))
finish(bm, "Deck", "Gingerbread")

# ---------- tubes (icing piping) ----------
def tube(bm, pts, radius_fn, sides=6, closed=True):
    n = len(pts)
    rings = []
    for i, p in enumerate(pts):
        a = pts[(i - 1) % n] if closed or i > 0 else pts[i]
        b = pts[(i + 1) % n] if closed or i < n - 1 else pts[i]
        t = (b - a).normalized()
        side = t.cross(Vector((0, 0, 1)))
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        side.normalize()
        up = side.cross(t).normalized()
        r = radius_fn(i)
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            ring.append(bm.verts.new(p + (side * math.cos(ang) + up * math.sin(ang)) * r))
        rings.append(ring)
    if closed:
        rings.append(rings[0])
    ring_faces(bm, rings)
    if not closed:
        cap(bm, rings[0][::-1], pts[0] - (pts[1] - pts[0]).normalized() * radius_fn(0) * 0.6)
        cap(bm, rings[-1], pts[-1] + (pts[-1] - pts[-2]).normalized() * radius_fn(n - 1) * 0.6)

bm = bmesh.new()
# piped border: an inset stadium just inside the deck's edge, beaded like piped icing
inset = 0.075
Wi, c = W - inset, L - W
edge = []
step = 0.06
def add_line(x0, y0, x1, y1):
    d = math.hypot(x1 - x0, y1 - y0)
    k = max(1, int(d / step))
    for s in range(k):
        f = s / k
        edge.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f))
def add_arc(cy, a0, a1):
    k = max(2, int(abs(a1 - a0) * Wi / step))
    for s in range(k):
        a = a0 + (a1 - a0) * s / k
        edge.append((Wi * math.cos(a), cy + Wi * math.sin(a)))
add_line(Wi, -c, Wi, c)
add_arc(c, 0, math.pi)
add_line(-Wi, c, -Wi, -c)
add_arc(-c, math.pi, 2 * math.pi)
pts = [Vector((x, y, top_z(y) + 0.012)) for x, y in edge]
tube(bm, pts, lambda i: 0.042 * (1 + 0.28 * abs(math.sin(i * math.pi / 2.0))), sides=6)

# a piped icing wave down the middle (a smooth squiggle, beaded like the border)
WAVE_A, WAVE_K, WAVE_Y = 0.24, 2 * math.pi * 3.5 / 2.2, 1.1
def wave_x(y):
    return WAVE_A * math.sin((y + WAVE_Y) * WAVE_K)
zz = []
for k in range(90):
    y = -WAVE_Y + 2 * WAVE_Y * k / 89
    zz.append(Vector((wave_x(y), y, top_z(y) + 0.012)))
tube(bm, zz, lambda i: 0.032 * (1 + 0.22 * abs(math.sin(i * math.pi / 2.0))), sides=6, closed=False)

# icing dots: two rows on each kicktail
def dot(bm, center, r):
    res = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=r)
    for v in res["verts"]:
        v.co.z *= 0.6
        v.co += center
for side in (-1, 1):
    for k in range(4):
        y = side * (1.36 + 0.07 * k)
        for x in (-0.36, 0.36):
            dot(bm, Vector((x * (1 - 0.15 * k), y, top_z(y) + 0.01)), 0.035)
finish(bm, "Icing", "Icing_White")

# ---------- trucks (hard candy, gold) ----------
def rounded_box(bm, size, center, bevel=0.025):
    res = bmesh.ops.create_cube(bm, size=1.0)
    vs = res["verts"]
    for v in vs:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + center
    edges = list({e for v in vs for e in v.link_edges})
    bmesh.ops.bevel(bm, geom=vs + edges, offset=bevel, segments=3, affect="EDGES", profile=0.5)

def capsule_x(bm, x0, x1, y, z, r, segs=10):
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=x1 - x0)
    for v in res["verts"]:
        v.co = Matrix.Rotation(math.pi / 2, 3, "Y") @ v.co + Vector(((x0 + x1) / 2, y, z))

bm = bmesh.new()
deck_bottom = DECK_Z - T / 2
for ty in (-TRUCK_Y, TRUCK_Y):
    rounded_box(bm, (0.42, 0.46, 0.06), Vector((0, ty, deck_bottom - 0.03)))          # baseplate
    rounded_box(bm, (0.16, 0.2, 0.17), Vector((0, ty, deck_bottom - 0.14)), 0.04)      # kingpin block
    rounded_box(bm, (0.86, 0.13, 0.11), Vector((0, ty, WHEEL_R + 0.05)), 0.045)       # hanger
    capsule_x(bm, -0.64, 0.64, ty, WHEEL_R, 0.032, 8)                                 # axle
    for sx in (-1, 1):                                                                # little candy bushings
        res = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.055)
        for v in res["verts"]:
            v.co += Vector((sx * 0.1, ty, deck_bottom - 0.12))
finish(bm, "Trucks", "Candy_Gold")

# ---------- peppermint wheels: lathe, then the red swirl faces split off ----------
def lathe_profile():
    hw, cr = WHEEL_HW, 0.055
    prof = [(0.03, -hw - 0.012), (WHEEL_R - cr, -hw)]
    for k in range(1, 4):
        a = -math.pi / 2 + (math.pi / 2) * k / 3
        prof.append((WHEEL_R - cr + cr * math.cos(a), -hw + cr + cr * math.sin(a)))
    for k in range(1, 4):
        a = (math.pi / 2) * k / 3
        prof.append((WHEEL_R - cr + cr * math.cos(a), hw - cr + cr * math.sin(a)))
    prof.append((0.03, hw + 0.012))
    return prof

def wheel(bm_white, bm_red, center, flip):
    prof = lathe_profile()
    segs = 28
    sector = 2 * math.pi / 12
    grid = []
    for s in range(segs):
        th = 2 * math.pi * s / segs
        grid.append([(r, a, th) for r, a in prof])
    def pos(r, a, th):
        return center + Vector((a * flip, r * math.cos(th), r * math.sin(th)))
    for s in range(segs):
        s2 = (s + 1) % segs
        for k in range(len(prof) - 1):
            quad = [grid[s][k], grid[s2][k], grid[s2][k + 1], grid[s][k + 1]]
            r_mid = sum(q[0] for q in quad) / 4
            th_mid = (2 * math.pi * (s + 0.5) / segs)
            red = int(math.floor((th_mid + 3.0 * r_mid) / sector)) % 2 == 0
            target = bm_red if red else bm_white
            target.faces.new([target.verts.new(pos(*q)) for q in quad])
    for target, side in ((bm_white, 0), (bm_white, len(prof) - 1)):  # the hub caps (white)
        ring = [target.verts.new(pos(grid[s][side][0], grid[s][side][1], grid[s][side][2])) for s in range(segs)]
        cap(target, ring if side else ring[::-1], center + Vector(((prof[side][1] + (0.01 if side else -0.01)) * flip, 0, 0)))

bmw, bmr = bmesh.new(), bmesh.new()
for ty in (-TRUCK_Y, TRUCK_Y):
    for sx in (-1, 1):
        wheel(bmw, bmr, Vector((sx * WHEEL_X, ty, WHEEL_R)), sx)
for b in (bmw, bmr):
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
finish(bmw, "Wheels", "Icing_White")
finish(bmr, "WheelStripes", "Candy_Red")

# ---------- gumdrops on the kicktails ----------
def gumdrop(bm, base, slope):
    prof = [(0.0, 0.0), (0.12, 0.0), (0.128, 0.025), (0.12, 0.075), (0.098, 0.12), (0.065, 0.152), (0.03, 0.168), (0.0, 0.172)]
    segs = 14
    rings = []
    for r, h in prof[1:-1]:
        ring = []
        for s in range(segs):
            th = 2 * math.pi * s / segs
            ring.append(Vector((r * math.cos(th), r * math.sin(th), h)))
        rings.append(ring)
    rot = Matrix.Rotation(slope, 3, "X")
    vr = [[bm.verts.new(base + rot @ p) for p in ring] for ring in rings]
    ring_faces(bm, vr)
    cap(bm, vr[0][::-1], base + rot @ Vector((0, 0, 0)))
    cap(bm, vr[-1], base + rot @ Vector((0, 0, prof[-1][1])))
    # sugar crystals: a few tiny bumps
    for k in range(5):
        th = k * 1.3
        p = Vector((0.085 * math.cos(th), 0.085 * math.sin(th), 0.12))
        res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.014)
        for v in res["verts"]:
            v.co = base + rot @ (v.co + p)

GUMS = {"Gummy_Red": [], "Gummy_Green": [], "Gummy_Yellow": []}
order = ["Gummy_Red", "Gummy_Green", "Gummy_Yellow"]
spots = [(-0.3, 1.66), (0.3, 1.66), (0.0, 1.82)]
k = 0
for side in (-1, 1):
    for x, y in spots:
        GUMS[order[k % 3]].append((x * (0.85 if abs(y) > 1.7 else 1), side * y))
        k += 1
for mat, places in GUMS.items():
    bm = bmesh.new()
    for x, y in places:
        slope = math.atan(2 * KICK_K * (abs(y) - KICK_START)) * (1 if y > 0 else -1)
        gumdrop(bm, Vector((x, y, top_z(y) - 0.01)), slope)
    finish(bm, "Gumdrops" + mat.split("_")[1], mat)

# ---------- sprinkles on the flat middle (between the border and the zigzag) ----------
rng = random.Random(23)
SPR = {"Candy_PinkHot": [], "Candy_Blue": [], "Candy_Mint": []}
names = list(SPR)
placed = []
while sum(len(v) for v in SPR.values()) < 42:
    x = rng.uniform(-0.46, 0.46)
    y = rng.uniform(-1.25, 1.25)
    if any((x - px) ** 2 + (y - py) ** 2 < 0.012 for px, py in placed):
        continue
    if abs(y) < WAVE_Y + 0.05 and abs(x - wave_x(max(-WAVE_Y, min(WAVE_Y, y)))) < 0.09:  # not on the icing wave
        continue
    placed.append((x, y))
    SPR[names[len(placed) % 3]].append((x, y, rng.uniform(0, math.pi)))
for mat, items in SPR.items():
    bm = bmesh.new()
    for x, y, yaw in items:
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.02, radius2=0.02, depth=0.1)
        rot = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(math.pi / 2, 3, "Y")
        for v in res["verts"]:
            v.co = rot @ v.co + Vector((x, y, top_z(y) + 0.02))
    finish(bm, "Sprinkles" + mat.split("_")[1], mat)

tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in root.children)
print("built", NAME, len(root.children), "meshes,", tris, "triangles")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
