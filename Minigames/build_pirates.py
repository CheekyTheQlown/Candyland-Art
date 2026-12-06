# Caramel Cove Copters pirate set -> Minigames/Caramel.blend:
#   Caramel_LootBoat, Caramel_CannonBoat (hull 6 wide, round bow to -9, stern to +7; deck top 2.6 above the pivot,
#   deck clear from -6.75 to +6.75 except the mast (z 5.6) and the pirate (z 6.3) at the back),
#   Caramel_Coin, Caramel_Bag, Caramel_Chest (+ separate lid), Caramel_Cannonball.
# blender -b Caramel.blend --python build_pirates.py -- <palette.blend> <preview_dir>
# Built in ROBLOX coordinates through R(): Roblox (x, y, z) -> Blender (-x, z, y). Bow / front = Roblox -Z.
# Boat pivot = the boat's middle (x 0, z 0: what the code's item offsets count from) at the hull's bottom (y 0).
import bpy, bmesh, sys, os, math
from mathutils import Vector

palette, PREV = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
NAMES = ["Caramel_LootBoat", "Caramel_CannonBoat", "Caramel_Coin", "Caramel_Bag", "Caramel_Chest", "Caramel_Cannonball"]
SPOTS = {"Caramel_LootBoat": (20, 0), "Caramel_CannonBoat": (32, 0), "Caramel_Coin": (20, 20), "Caramel_Bag": (24, 20),
         "Caramel_Chest": (28, 20), "Caramel_Cannonball": (32, 20)}
for n in NAMES:
    old = bpy.data.objects.get(n)
    if old:
        for o in list(old.children_recursive) + [old]: bpy.data.objects.remove(o, do_unlink=True)
need = ["Icing_White", "Licorice_Black", "Candy_Cane_Red", "Candy_Gold", "Choc_Milk", "Caramel", "Wafer", "Candy_Pink",
        "Candy_Peach", "Cookie_Tan", "Candy_Orange", "Candy_Yellow", "Choc_Melt"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n not in bpy.data.materials]
M = {n: bpy.data.materials[n] for n in need}

def R(x, y, z):
    return Vector((-x, z, y))
def applied(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o
def mod(o, kind, **kw):
    m = o.modifiers.new("M", kind)
    for k, v in kw.items(): setattr(m, k, v)
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="M"); return o
def blob(size, loc, seg=16, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=0.5, location=loc)
    o = bpy.context.active_object; o.scale = (size,) * 3 if isinstance(size, (int, float)) else size; return applied(o)
def cube(size, loc, bev=0.0, seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.scale = size; applied(o)
    return mod(o, "BEVEL", width=bev, segments=seg, limit_method="ANGLE") if bev else o
def cyl_between(a, b, r, verts=12, r2=None):
    d = b - a
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(a + b) / 2)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=d.length, location=(a + b) / 2)
    o = bpy.context.active_object
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return applied(o)
def torus_axis(c, axis, R_, r, maj=16, mnr=6):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r, major_segments=maj, minor_segments=mnr, location=c)
    o = bpy.context.active_object
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(axis).normalized())
    return applied(o)
def mesh_obj(vs, fs, name="M"):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.validate()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def tube(points, r, segs=8, closed=False, stripe=None, step=0.28):
    """A tube along points. With stripe: returns (red, white) objects with twisted candy-cane bands."""
    fine = [points[0]]
    for p in points[1:]:
        n = max(1, int((p - fine[-1]).length / step))
        q0 = fine[-1]; fine += [q0.lerp(p, (i + 1) / n) for i in range(n)]
    pts = fine
    if closed and (pts[0] - pts[-1]).length < 1e-4: pts = pts[:-1]
    vs, rows, prev, L = [], [], None, 0.0
    N = len(pts)
    for k, p in enumerate(pts):
        if k: L += (p - pts[k - 1]).length
        if closed: t = (pts[(k + 1) % N] - pts[k - 1]).normalized()
        else: t = (pts[min(k + 1, N - 1)] - pts[max(k - 1, 0)]).normalized()
        a = (t.cross(Vector((0, 0, 1))) if abs(t.z) < 0.9 else t.cross(Vector((1, 0, 0)))) if prev is None else prev - t * prev.dot(t)
        a.normalize(); prev = a; b = t.cross(a)
        rows.append([len(vs) + s for s in range(segs)])
        for s in range(segs):
            th = 2 * math.pi * s / segs + (math.pi * L / stripe if stripe else 0)
            vs.append(p + r * (math.cos(th) * a + math.sin(th) * b))
    A, B = [], []
    nrow = N if closed else N - 1
    for k in range(nrow):
        k2 = (k + 1) % N
        for s in range(segs):
            f = (rows[k][s], rows[k][(s + 1) % segs], rows[k2][(s + 1) % segs], rows[k2][s])
            (A if (not stripe or (s * 4 // segs) % 2 == 0) else B).append(f)
    if not closed:
        (B if stripe else A).extend([tuple(rows[0][::-1]), tuple(rows[-1])])
    out = []
    for faces in ((A, B) if stripe else (A,)):
        o = mesh_obj(vs, faces, "T")
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bm.to_mesh(o.data); bm.free()
        out.append(o)
    return out if stripe else out[0]

def build(name, groups, prefix):
    objs = []
    for pname, (mat, items) in groups.items():
        items = [o for o in items if o]
        if not items: continue
        bpy.ops.object.select_all(action="DESELECT")
        for o in items: o.select_set(True)
        bpy.context.view_layer.objects.active = items[0]
        if len(items) > 1: bpy.ops.object.join()
        o = bpy.context.active_object; o.name = o.data.name = prefix + "_" + pname
        o.data.materials.clear(); o.data.materials.append(M[mat])
        for p in o.data.polygons: p.use_smooth = True
        objs.append(o)
    bpy.context.view_layer.update()
    minz = min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices)
    sc.cursor.location = (0, 0, 0)
    root = bpy.data.objects.new(name, None); sc.collection.objects.link(root)
    for o in objs:
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); o.parent = root
    sx, sy = SPOTS[name]; root.location = (sx, sy, 0)
    print("MODEL", name, [o.name for o in objs], sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons), "tris; lowest", round(minz, 3))
    return root

# =========================== BOAT HULL ===========================
DECK = 2.6
def half_w(z):
    if z < -3: return 3.0 * math.sqrt(max(0.0, 1 - ((z + 3) / 6) ** 2))
    if z > 5: return 3.0 - 0.25 * (z - 5)
    return 3.0
def top_y(z):
    return 3.05 + 0.9 * (max(0.0, (-3 - z) / 6)) ** 2 + 0.25 * max(0.0, (z - 4) / 3)
def bot_y(z):
    return 1.6 * (max(0.0, (-3 - z) / 6)) ** 2 + 0.2 * max(0.0, (z - 5) / 2)
ZS = [-9 + 16 * (i / 20) for i in range(21)]
ZS = sorted(set([round(z, 3) for z in ZS] + [-8.9, -8.7, -8.4]))
NA = 10
def hull_section(z, inset=0.0):
    w, t, b = max(half_w(z) - inset, 0.02), top_y(z), bot_y(z) + inset
    return [R(w * math.sin(th), b + (t - b) * (1 - math.cos(th)), z) for th in
            [-math.pi / 2 + math.pi * j / NA for j in range(NA + 1)]]
def make_hull():
    vs, fs = [], []
    for z in ZS: vs += hull_section(z)
    W = NA + 1
    for i in range(len(ZS) - 1):
        for j in range(NA):
            fs.append((i * W + j, i * W + j + 1, (i + 1) * W + j + 1, (i + 1) * W + j))
    last = (len(ZS) - 1) * W
    fs.append(tuple(range(last, last + W)))           # flat transom at the stern
    o = mesh_obj(vs, fs, "Hull")
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return mod(o, "SOLIDIFY", thickness=0.25, offset=-1)
def deck_x(z, y=DECK):
    w, t, b = half_w(z), top_y(z), bot_y(z)
    c = 1 - (y - b) / (t - b)
    return w * math.sqrt(max(0.0, 1 - c * c)) - 0.2
def make_deck():
    zs = [z for z in ZS if z > -7.6] ; vs, fs = [], []
    for z in zs:
        x = deck_x(z); vs += [R(-x, DECK, z), R(x, DECK, z)]
    for i in range(len(zs) - 1):
        fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    o = mesh_obj(vs, fs, "Deck")
    return mod(o, "SOLIDIFY", thickness=0.25, offset=-1)
def make_rim():
    left = [R(-half_w(z) + 0.05, top_y(z), z) for z in ZS[1:]]
    right = [R(half_w(z) - 0.05, top_y(z), z) for z in reversed(ZS[1:])]
    return tube([R(0, top_y(-9) - 0.05, -8.95)] + left + right + [R(0, top_y(-9) - 0.05, -8.95)], 0.2, segs=6, closed=True, step=0.7)
def make_band(y_frac=0.55):
    pts = []
    for z in ZS[3:]:
        w, t, b = half_w(z), top_y(z), bot_y(z)
        y = b + (t - b) * y_frac + 0.12 * math.sin(z * 1.6)
        c = 1 - (y - b) / (t - b); x = w * math.sqrt(max(0.0, 1 - c * c)) + 0.06
        pts.append((x, y, z))
    L = [R(-x, y, z) for x, y, z in pts]; Rr = [R(x, y, z) for x, y, z in reversed(pts)]
    return tube(L, 0.16, segs=6), tube(Rr, 0.16, segs=6)
def portholes():                                   # round gold candy buttons flush on the hull sides
    out = []
    for side in (-1, 1):
        for z in (-3.0, 0.0, 3.0):
            w, t, b = half_w(z), top_y(z), bot_y(z); y = 1.9
            c = 1 - (y - b) / (t - b); x = w * math.sqrt(max(0.0, 1 - c * c))
            out.append(blob((0.18, 0.62, 0.62), R(side * (x - 0.02), y, z), seg=12, rings=6))
    return out
def mast_and_flag(flag_mat_key):
    red, white = tube([R(0, DECK - 0.1, 5.6), R(0, DECK + 10.0, 5.6)], 0.35, segs=8, stripe=0.9)
    knob = blob(0.8, R(0, DECK + 10.2, 5.6), seg=12, rings=6)
    yards = [cyl_between(R(-3.0, y, 5.6 - 0.45), R(3.0, y, 5.6 - 0.45), 0.16, verts=8) for y in (DECK + 4.3, DECK + 9.3)]
    vs = [R(0, DECK + 9.0, 5.6), R(0, DECK + 9.9, 5.6), R(0, DECK + 9.4, 7.8)]       # pennant flying back
    fl = mod(mesh_obj(vs, [(0, 1, 2)], "Flag"), "SOLIDIFY", thickness=0.1, offset=0)
    return red, white, knob, yards, fl
def sail_sheet(y0, y1, z0, belly=0.8, rows=8, cols=8):
    """A sail bellied forward (-z). Returns (vs, faces by row) so stripes can be split by row."""
    vs, rowfaces = [], []
    for i in range(rows + 1):
        y = y0 + (y1 - y0) * i / rows
        for j in range(cols + 1):
            x = -2.75 + 5.5 * j / cols
            bz = belly * math.sin(math.pi * j / cols) * (0.4 + 0.6 * math.sin(math.pi * i / rows))
            vs.append(R(x, y, z0 - bz))
    for i in range(rows):
        rowfaces.append([(i * (cols + 1) + j, i * (cols + 1) + j + 1, (i + 1) * (cols + 1) + j + 1, (i + 1) * (cols + 1) + j) for j in range(cols)])
    return vs, rowfaces
PIRATE_X, PIRATE_DZ = 1.3, 0.1
def pirate(bandana_key):
    Z = 6.3; base = DECK
    body = blob((1.5, 1.3, 1.9), R(0, base + 0.95, Z), seg=12, rings=6)
    stripes = [torus_axis(R(0, base + y, Z), (0, 0, 1), rr, 0.12, maj=12, mnr=4) for y, rr in ((0.7, 0.72), (1.25, 0.66))]
    head = blob(1.3, R(0, base + 2.45, Z), seg=14, rings=7)
    cap = blob((1.38, 1.38, 0.9), R(0, base + 2.72, Z), seg=14, rings=7)
    bm = bmesh.new(); bm.from_mesh(cap.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=R(0, base + 2.6, Z), plane_no=(0, 0, 1), clear_inner=True)
    bm.to_mesh(cap.data); bm.free()
    knot = [blob((0.35, 0.35, 0.35), R(0, base + 2.75, Z + 0.7), seg=8, rings=5),
            blob((0.22, 0.6, 0.22), R(0.15, base + 2.45, Z + 0.78), seg=8, rings=5)]
    eyes = [blob((0.16, 0.1, 0.2), R(sx * 0.24, base + 2.5, Z - 0.62), seg=8, rings=5) for sx in (-1, 1)]
    smile = tube([R(-0.2, base + 2.2, Z - 0.6), R(0, base + 2.12, Z - 0.63), R(0.2, base + 2.2, Z - 0.6)], 0.04, segs=5)
    arms = [blob((0.4, 0.4, 0.9), R(sx * 0.82, base + 1.2, Z - 0.1), seg=8, rings=5) for sx in (-1, 1)]
    shift = R(PIRATE_X, 0, PIRATE_DZ) - R(0, 0, 0)          # stand beside the mast, not against it
    for o in [body, head, cap, smile] + stripes + knot + eyes + arms:
        for v in o.data.vertices: v.co += shift
    return {"PirateShirt": ("Icing_White", [body]), "PirateStripes": ("Candy_Cane_Red", stripes),
            "PirateSkin": ("Candy_Peach", [head] + arms), "PirateBandana": (bandana_key, [cap] + knot),
            "PirateFace": ("Licorice_Black", eyes + [smile])}

def boat_common():
    hull = make_hull(); deck = make_deck(); rim = make_rim(); holes = portholes()
    return hull, deck, rim, [], holes

# ---- loot boat: pink and white striped sail, pink pennant ----
hull, deck, rim, band, holes = boat_common()
red, white, knob, yards, flag = mast_and_flag("Candy_Pink")
vs, rowfaces = sail_sheet(DECK + 4.4, DECK + 9.2, 5.6 - 0.55)
pink = [f for i, r in enumerate(rowfaces) if (i // 2) % 2 == 1 for f in r]
wht = [f for i, r in enumerate(rowfaces) if (i // 2) % 2 == 0 for f in r]   # 4 bands of 2 rows
sp = mod(mesh_obj(vs, pink, "SailP"), "SOLIDIFY", thickness=0.12, offset=0)
sw = mod(mesh_obj(vs, wht, "SailW"), "SOLIDIFY", thickness=0.12, offset=0)
g = {"Hull": ("Choc_Milk", [hull]), "Deck": ("Wafer", [deck]), "Rim": ("Caramel", [rim] + yards),
     "Icing": ("Icing_White", band + [white, sw]), "Portholes": ("Candy_Gold", holes + [knob]),
     "MastRed": ("Candy_Cane_Red", [red]), "SailPink": ("Candy_Pink", [sp, flag])}
g.update(pirate("Candy_Cane_Red"))
build("Caramel_LootBoat", g, "LootBoat")

# ---- cannon boat: black sail with a skull and crossbones, cannon on the bow ----
hull, deck, rim, band, holes = boat_common()
red, white, knob, yards, flag = mast_and_flag("Licorice_Black")
vs, rowfaces = sail_sheet(DECK + 4.4, DECK + 9.2, 5.6 - 0.55)
sail = mod(mesh_obj(vs, [f for r in rowfaces for f in r], "Sail"), "SOLIDIFY", thickness=0.12, offset=0)
SZ = 5.6 - 0.55 - 0.8 * 1.0 - 0.3                # in front of the sail at its middle
skull = blob((1.7, 0.3, 1.55), R(0, DECK + 7.25, SZ), seg=14, rings=7)
jaw = blob((1.0, 0.3, 0.6), R(0, DECK + 6.45, SZ + 0.05), seg=10, rings=5)
sockets = [blob((0.45, 0.2, 0.5), R(sx * 0.38, DECK + 7.3, SZ - 0.14), seg=10, rings=5) for sx in (-1, 1)]
nosehole = blob((0.2, 0.15, 0.22), R(0, DECK + 6.9, SZ - 0.13), seg=8, rings=4)
bones = []
for sgn in (-1, 1):
    a, b = R(-1.5 * sgn, DECK + 5.3, SZ + 0.05), R(1.5 * sgn, DECK + 6.3, SZ + 0.05)
    a2, b2 = R(-1.5 * sgn, DECK + 5.3, SZ + 0.05), R(1.5 * sgn, DECK + 6.3, SZ + 0.05)
    bones.append(cyl_between(a, b, 0.17, verts=8))
    for e in (a, b):
        for dz in (-0.17, 0.17):
            bones.append(blob((0.36, 0.3, 0.36), e + Vector((0, 0, dz)), seg=8, rings=4))
# the cannon: caramel carriage + wheels on the bow, licorice barrel aimed up and forward, gold rings
cz = -4.2
carriage = cube((2.2, 2.4, 0.9), R(0, DECK + 0.45, cz), bev=0.2)
wheels = [cyl_between(R(sx * 1.1, DECK + 0.55, z), R(sx * 1.4, DECK + 0.55, z), 0.55, verts=14) for sx in (-1, 1) for z in (cz - 0.8, cz + 0.8)]
ang = math.radians(55)
d = Vector((0, math.sin(ang), -math.cos(ang)))
p0 = Vector((0, DECK + 1.2, cz + 0.7)); p1 = p0 + d * 3.6
barrel = cyl_between(R(*p0), R(*p1), 0.75, verts=16, r2=0.6)
breech = blob(1.5, R(*p0), seg=14, rings=7)
muzzle = torus_axis(R(*(p1 - d * 0.05)), R(*d) - R(0, 0, 0), 0.62, 0.17, maj=16, mnr=6)
bore = cyl_between(R(*(p1 - d * 0.02)), R(*(p1 + d * 0.01)), 0.45, verts=14)
rings = [torus_axis(R(*(p0 + d * t)), R(*d) - R(0, 0, 0), 0.78 - 0.04 * t, 0.12, maj=16, mnr=5) for t in (1.2, 2.4)]
g = {"Hull": ("Choc_Milk", [hull]), "Deck": ("Wafer", [deck]), "Rim": ("Caramel", [rim] + yards + [carriage]),
     "Icing": ("Icing_White", band + [white, skull, jaw] + bones), "Portholes": ("Candy_Gold", holes + [knob, muzzle] + rings),
     "MastRed": ("Candy_Cane_Red", [red]), "Sail": ("Licorice_Black", [sail, flag, barrel, breech, bore] + sockets + [nosehole]),
     "Wheels": ("Choc_Melt", wheels)}
g.update(pirate("Licorice_Black"))
build("Caramel_CannonBoat", g, "CannonBoat")

# =========================== LOOT ===========================
# coin: 2 across x 0.4, standing on its edge, faces toward +-X (like the code's cylinder); a lollipop swirl on both faces
coin = cyl_between(R(-0.2, 1.0, 0), R(0.2, 1.0, 0), 1.0, verts=20)
coin = mod(coin, "BEVEL", width=0.08, segments=2, limit_method="ANGLE")
rimc = [torus_axis(R(sx * 0.2, 1.0, 0), (1, 0, 0), 0.82, 0.07, maj=20, mnr=4) for sx in (-1, 1)]
swirl = []
for sx in (-1, 1):
    pts = [R(sx * 0.23, 1.0 + 0.55 * (k / 20) * math.sin(k * 0.6), 0.55 * (k / 20) * math.cos(k * 0.6)) for k in range(1, 21)]
    swirl.append(tube(pts, 0.06, segs=4, step=0.15))
build("Caramel_Coin", {"Gold": ("Candy_Gold", [coin] + rimc), "Swirl": ("Candy_Yellow", swirl)}, "Coin")

# bag: a tied sack ~2.4 round, a gold coin peeking out of the top
sack = blob((2.3, 2.2, 2.1), R(0, 0.942, 0), seg=18, rings=9)
for v in sack.data.vertices:
    if v.co.z < 0.35: v.co.z = 0.35 - (0.35 - v.co.z) * 0.75          # flatter where it sits
    f = 1 + 0.06 * math.sin(math.atan2(v.co.y, v.co.x) * 5)          # lumpy, soft folds
    v.co.x *= f; v.co.y *= f
neck = cyl_between(R(0, 1.95, 0), R(0, 2.35, 0), 0.38, verts=12, r2=0.3)
frill = blob((1.1, 1.1, 0.55), R(0, 2.5, 0), seg=14, rings=6)
for v in frill.data.vertices:
    a = math.atan2(v.co.y, v.co.x); v.co.z += 0.1 * math.sin(a * 6)
tie = [torus_axis(R(0, 2.1, 0), (0, 0, 1), 0.42, 0.11, maj=14, mnr=5),
       blob((0.3, 0.3, 0.55), R(0.45, 1.85, -0.2), seg=8, rings=5), blob((0.3, 0.3, 0.5), R(0.2, 1.8, -0.35), seg=8, rings=5)]
peek = cyl_between(R(-0.06, 2.75, 0.1), R(0.06, 2.75, 0.1), 0.38, verts=16)
build("Caramel_Bag", {"Sack": ("Cookie_Tan", [sack, neck, frill]), "Tie": ("Candy_Gold", tie + [peek])}, "Bag")

# chest: body 2.8 x 1.8 x 2 (chocolate, gold bands), separate domed lid 3 x 0.7 x 2.2 resting on top
body = cube((2.8, 2.0, 1.8), R(0, 0.9, 0), bev=0.12)
bands = [cube((0.3, 2.08, 1.82), R(x, 0.91, 0), bev=0.05) for x in (-1.0, 1.0)]
bands += [cube((2.86, 2.06, 0.22), R(0, 0.18, 0), bev=0.05)]
lock = cube((0.6, 0.2, 0.7), R(0, 1.45, -1.05), bev=0.08)
hole = blob((0.15, 0.08, 0.28), R(0, 1.42, -1.15), seg=8, rings=4)
lid = cyl_between(R(-1.5, 1.8, 0), R(1.5, 1.8, 0), 1.1, verts=24)
bm = bmesh.new(); bm.from_mesh(lid.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=R(0, 1.8, 0), plane_no=(0, 0, 1), clear_inner=True)
bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
bm.to_mesh(lid.data); bm.free()
for v in lid.data.vertices:
    if v.co.z > 1.8: v.co.z = 1.8 + (v.co.z - 1.8) * 0.64                 # dome 0.7 tall
lid_bands = [cube((0.3, 2.24, 0.1), R(x, 1.8, 0), bev=0.03) for x in (-1.0, 1.0)]
for o in lid_bands:
    bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts:                                                        # bend the strap over the dome
        if v.co.z > 1.8: v.co.z = 1.8 + 0.72 * math.sqrt(max(0.0, 1 - (v.co.y / 1.12) ** 2)) + 0.04
    bm.to_mesh(o.data); bm.free()
gems = [blob((0.35, 0.2, 0.35), R(0, 2.35, -0.75), seg=8, rings=4)]
build("Caramel_Chest", {"Body": ("Choc_Milk", [body]), "Gold": ("Candy_Gold", bands + [lock]), "Keyhole": ("Licorice_Black", [hole]),
                        "Lid": ("Caramel", [lid]), "LidGold": ("Candy_Gold", lid_bands), "Gem": ("Candy_Cane_Red", gems)}, "Chest")

# cannonball: 2.2 round licorice ball with a shine and a short lit fuse
ball = blob(2.2, R(0, 1.1, 0), seg=20, rings=10)
shine = blob((0.5, 0.25, 0.35), R(-0.45, 1.7, -0.85), seg=8, rings=5)
fuse = tube([R(0, 2.1, 0), R(0.1, 2.45, 0.05), R(0.25, 2.7, 0.15)], 0.1, segs=6)
cap = cyl_between(R(0, 2.0, 0), R(0, 2.22, 0), 0.32, verts=12)
spark = [blob(0.32, R(0.27, 2.8, 0.17), seg=8, rings=5), blob(0.18, R(0.27, 3.02, 0.17), seg=8, rings=4)]
build("Caramel_Cannonball", {"Ball": ("Licorice_Black", [ball]), "Shine": ("Icing_White", [shine]), "Fuse": ("Caramel", [fuse, cap]),
                             "Spark": ("Candy_Orange", spark)}, "Cannonball")

bpy.ops.wm.save_mainfile(); print("SAVED")

# ---- preview (not saved) ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1200, 700
w = bpy.data.worlds.new("W"); w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.85, 0.93, 0.98, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.5; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
for o in bpy.data.objects:
    if o.type == "MESH": o.hide_render = not (o.parent and o.parent.name in NAMES)
lay = {"Caramel_LootBoat": (-8, 0, 0), "Caramel_CannonBoat": (8, 0, 0), "Caramel_Coin": (-6, -13, 0), "Caramel_Bag": (-2, -13, 0),
       "Caramel_Chest": (2.5, -13, 0), "Caramel_Cannonball": (7, -13, 0)}
for n_, p in lay.items(): bpy.data.objects[n_].location = p
cd = bpy.data.cameras.new("C"); cd.lens = 35; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
for fn, ctr, dv, dist in (("pirates.png", Vector((0, -4, 4)), Vector((0.35, -1, 0.6)), 40),
                          ("pirates_back.png", Vector((0, 0, 5)), Vector((-0.6, 1, 0.55)), 36),
                          ("loot.png", Vector((0.5, -13, 1.2)), Vector((0.25, -1, 0.45)), 16)):
    dv = dv.normalized(); cam.location = ctr + dv * dist; cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(PREV, fn); bpy.ops.render.render(write_still=True)
