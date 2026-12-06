# Adds the Marshmallow Munch bin and chicken to Minigames/Marshmallow.blend.
# blender -b Marshmallow.blend --python build_bin_chicken.py -- <palette.blend> <preview_dir>
# Blender X = Roblox -X, Blender -Y = Roblox -Z (front), Z up. 1 m = 1 stud.
import bpy, sys, os, math
from mathutils import Vector

palette, PREV = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
SPOTS = {"Marshmallow_Bin": Vector((20, 0, 0)), "Marshmallow_Chicken": Vector((34, 0, 0))}
PREFIX = {"Marshmallow_Bin": "Bin", "Marshmallow_Chicken": "Chicken"}
for n in SPOTS:
    old = bpy.data.objects.get(n)
    if old:
        for o in list(old.children_recursive) + [old]: bpy.data.objects.remove(o, do_unlink=True)

need = ["Icing_White", "Licorice_Black", "Choc_Melt", "Candy_Red", "Candy_Orange", "Candy_Gold", "Marshmallow_White"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n in src.materials and n not in bpy.data.materials]
M = {n: bpy.data.materials[n] for n in need}
groups, CUR = {}, None

def put(o, part, matname, smooth=True):
    o.data.materials.clear(); o.data.materials.append(M[matname])
    for p in o.data.polygons: p.use_smooth = smooth
    groups.setdefault(CUR, {}).setdefault(part, []).append(o); return o

def _apply(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

def box(part, mat, size, loc, bevel=0.0, rot=(0, 0, 0), seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=Vector(loc) + SPOTS[CUR], rotation=[math.radians(r) for r in rot])
    o = bpy.context.active_object; o.scale = size; _apply(o)
    if bevel:
        b = o.modifiers.new("B", "BEVEL"); b.width = bevel; b.segments = seg
        bpy.ops.object.modifier_apply(modifier="B")
    return put(o, part, mat, smooth=bool(bevel))

def cyl(part, mat, r, depth, loc, axis="Z", verts=16, bevel=0.0, r2=None, rot=None):
    base = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0), "-Y": (-math.pi / 2, 0, 0)}[axis]
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=Vector(loc) + SPOTS[CUR], rotation=rot or base)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=Vector(loc) + SPOTS[CUR], rotation=rot or base)
    o = bpy.context.active_object; _apply(o)
    if bevel:
        b = o.modifiers.new("B", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = "ANGLE"
        bpy.ops.object.modifier_apply(modifier="B")
    put(o, part, mat)
    for p in o.data.polygons:
        if len(p.vertices) > 4: p.use_smooth = False
    return o

def blob(part, mat, size, loc, rot=(0, 0, 0), seg=12, rings=6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=0.5, location=Vector(loc) + SPOTS[CUR],
                                         rotation=[math.radians(r) for r in rot])
    o = bpy.context.active_object; o.scale = size; _apply(o)
    return put(o, part, mat)

def wheel(x, y, zc, d, width, ridges):
    r = d / 2
    cyl("Tyre", "Choc_Melt", r - 0.1, width, (x, y, zc), axis="X", verts=16, bevel=0.1)
    for k in range(ridges):
        a = 2 * math.pi * k / ridges
        box("Tyre", "Choc_Melt", (width - 0.1, 0.3, 0.18), (x, y + (r - 0.08) * math.sin(a), zc + (r - 0.08) * math.cos(a)), rot=(-math.degrees(a), 0, 0))
    out = 1 if x > 0 else -1
    cyl("White", "Icing_White", r * 0.5, 0.16, (x + out * width / 2, y, zc), axis="X", verts=14)
    cyl("Gold", "Candy_Gold", r * 0.18, 0.26, (x + out * width / 2, y, zc), axis="X", verts=8)

# =========================== BIN: open candy trailer, 10 x 3.5 x 13 (walls), painted by code ===========================
# origin = ground under the base's centre. Base: z 1.0..1.6 (like the code), walls 0.6 thick up to z 5.1,
# wheels d2.6 at x +-5.6, y +-4.0 (centre z 1.3, so they touch the ground), hitch bar to the front (-Y).
CUR = "Marshmallow_Bin"
W, L, T, Z0, H = 10.0, 13.0, 0.6, 1.0, 3.5
box("Body_Tint", "Marshmallow_White", (W, L, T), (0, 0, Z0 + T / 2), bevel=0.1)
for sy in (-1, 1):
    box("Body_Tint", "Marshmallow_White", (W - 0.2, T, H), (0, sy * (L / 2 - T / 2), Z0 + T + H / 2), bevel=0.12)
for sx in (-1, 1):
    box("Body_Tint", "Marshmallow_White", (T, L - 0.2, H), (sx * (W / 2 - T / 2), 0, Z0 + T + H / 2), bevel=0.12)
    for yy in (-3.25, 0.0, 3.25):     # raised boards on the long sides
        box("Body_Tint", "Marshmallow_White", (0.16, 2.3, H - 0.9), (sx * (W / 2 + 0.02), yy, Z0 + T + H / 2), bevel=0.06, seg=1)
for yy in (-1, 1):
    for xx in (-2.5, 2.5):            # boards on the ends
        box("Body_Tint", "Marshmallow_White", (3.6, 0.16, H - 0.9), (xx, yy * (L / 2 + 0.02), Z0 + T + H / 2), bevel=0.06, seg=1)
# icing trim: rim along the top, corner posts
top = Z0 + T + H
for sy in (-1, 1):
    box("White", "Icing_White", (W + 0.1, 0.8, 0.4), (0, sy * (L / 2 - 0.35), top + 0.1), bevel=0.17, seg=2)
for sx in (-1, 1):
    box("White", "Icing_White", (0.8, L + 0.1, 0.4), (sx * (W / 2 - 0.35), 0, top + 0.1), bevel=0.17, seg=2)
    for sy in (-1, 1):
        box("White", "Icing_White", (0.8, 0.8, H + 0.6), (sx * (W / 2 - 0.35), sy * (L / 2 - 0.35), Z0 + (H + 0.6) / 2 + 0.1), bevel=0.2, seg=2)
# chassis, axles, wheels, hitch
for sx in (-1, 1):
    box("Dark", "Licorice_Black", (0.6, L - 1.0, 0.5), (sx * 3.2, 0, 0.75), bevel=0.08)
for yy in (-4.0, 4.0):
    cyl("Dark", "Licorice_Black", 0.2, 10.6, (0, yy, 1.3), axis="X", verts=8)
    for sx in (-1, 1):
        wheel(sx * 5.6, yy, 1.3, 2.6, 1.2, 10)
box("Dark", "Licorice_Black", (0.5, 3.5, 0.5), (0, -L / 2 - 1.75, 1.3), bevel=0.08)       # hitch bar (code: 2.5 gap + 1)
bpy.ops.mesh.primitive_torus_add(major_radius=0.38, minor_radius=0.1, major_segments=12, minor_segments=6,
                                 location=Vector((0, -L / 2 - 3.6, 1.3)) + SPOTS[CUR])
put(bpy.context.active_object, "Gold", "Candy_Gold")

# =========================== CHICKEN: marshmallow chicken, front (beak) = -Y ===========================
# Body + head + tail and both wings are white and painted by code (white, red while it warns / charges).
CUR = "Marshmallow_Chicken"
body = [blob("Body_Tint", "Marshmallow_White", (1.95, 2.3, 1.55), (0, 0.15, 1.3), seg=20, rings=10),
        blob("Body_Tint", "Marshmallow_White", (1.25, 1.2, 1.25), (0, -0.75, 2.05), seg=16, rings=8)]
for x, z, ry in ((0, 2.15, 0), (-0.28, 1.95, -18), (0.28, 1.95, 18)):   # tail feathers
    body.append(blob("Body_Tint", "Marshmallow_White", (0.32, 0.5, 0.75), (x, 1.15, z), rot=(-28, ry, 0)))
for o in body: groups[CUR]["Body_Tint"].remove(o)
bpy.ops.object.select_all(action="DESELECT")
for o in body: o.select_set(True)
bpy.context.view_layer.objects.active = body[0]; bpy.ops.object.join(); b = bpy.context.active_object
r = b.modifiers.new("R", "REMESH"); r.mode = "VOXEL"; r.voxel_size = 0.04; bpy.ops.object.modifier_apply(modifier="R")
s = b.modifiers.new("S", "CORRECTIVE_SMOOTH"); s.iterations = 4; s.factor = 0.5; s.use_only_smooth = True; bpy.ops.object.modifier_apply(modifier="S")
d = b.modifiers.new("D", "DECIMATE"); d.ratio = 0.028; bpy.ops.object.modifier_apply(modifier="D")
put(b, "Body_Tint", "Marshmallow_White")
# wings: right = Roblox +X = Blender -X (the chicken looks toward -Z, so its right is +X)
blob("WingR_Tint", "Marshmallow_White", (0.3, 1.2, 0.75), (-0.98, 0.25, 1.4), rot=(-12, 8, 0))
blob("WingL_Tint", "Marshmallow_White", (0.3, 1.2, 0.75), (0.98, 0.25, 1.4), rot=(-12, -8, 0))
# beak, comb, wattle
cyl("Orange", "Candy_Orange", 0.26, 0.6, (0, -1.55, 2.0), axis="Y", verts=10, r2=0.02)
for y, z, sz in ((-1.0, 2.75, 0.42), (-0.72, 2.82, 0.48), (-0.45, 2.72, 0.4)):
    blob("Red", "Candy_Red", (0.22, sz, sz), (0, y, z), seg=8, rings=5)
blob("Red", "Candy_Red", (0.22, 0.25, 0.4), (0, -1.38, 1.65), seg=8, rings=5)
# eyes, glints, cross eyebrows (it charges at you)
for x in (-0.33, 0.33):
    blob("Dark", "Licorice_Black", (0.22, 0.12, 0.3), (x, -1.33, 2.2), seg=10, rings=5)
    blob("White", "Icing_White", (0.07, 0.04, 0.08), (x - 0.04, -1.39, 2.28), seg=8, rings=4)
    box("Dark", "Licorice_Black", (0.34, 0.1, 0.09), (x, -1.33, 2.48), bevel=0.03, seg=1, rot=(0, -24 if x > 0 else 24, 0))
# legs + feet
for x in (-0.42, 0.42):
    cyl("Orange", "Candy_Orange", 0.1, 0.7, (x, 0.15, 0.4), verts=8)
    for ry in (-30, 0, 30):
        box("Orange", "Candy_Orange", (0.12, 0.45, 0.08), (x + 0.18 * math.sin(math.radians(ry)), 0.15 - 0.2 * math.cos(math.radians(ry)), 0.05),
            rot=(0, 0, ry))

# ---- join per part, origins at the model's spot (ground), under an Empty ----
for model, parts in groups.items():
    root = bpy.data.objects.new(model, None); sc.collection.objects.link(root); root.location = SPOTS[model]
    sc.cursor.location = SPOTS[model]
    for part, objs in parts.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1: bpy.ops.object.join()
        o = bpy.context.active_object; o.name = PREFIX[model] + "_" + part; o.data.name = o.name
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); bpy.context.view_layer.update()
        mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
    print("MODEL", model, sorted(c.name for c in root.children),
          sum(len(p.vertices) - 2 for c in root.children for p in c.data.polygons), "tris")
bpy.ops.wm.save_mainfile()
print("SAVED")

# ---- previews (not saved): tractor + three painted bins; chicken white and red ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 600, 400
w = bpy.data.worlds.new("W"); w.use_nodes = True
bgn = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bgn.inputs[0].default_value = (0.75, 0.82, 0.92, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.0; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); g = bpy.context.active_object
gm = bpy.data.materials.new("G"); gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.45, 0.75, 0.45, 1)
g.data.materials.append(gm)
def lin(c): return (c / 255) ** 2.2
def paint(o, rgb):
    m = bpy.data.materials.new("P"); m.use_nodes = True
    nb = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    nb.inputs["Base Color"].default_value = (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), 1)
    o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
def copy_model(name, at, rgb):
    src = bpy.data.objects[name]
    root = bpy.data.objects.new("Prev", None); sc.collection.objects.link(root); root.location = at
    for c in src.children:
        dd = c.copy(); dd.data = c.data; sc.collection.objects.link(dd)
        dd.parent = root; dd.matrix_parent_inverse = c.matrix_parent_inverse.copy()
        if c.name.endswith("_Tint"): paint(dd, rgb)
    return root
bin_colors = [(255, 175, 205), (160, 230, 200), (255, 230, 140)]   # BIN_COLORS in Marshmallow.luau
tr = bpy.data.objects["Marshmallow_Tractor"]
for i, rgb in enumerate(bin_colors):    # tractor at y 0 faces -Y; bins follow behind (+Y)
    copy_model("Marshmallow_Bin", tr.location + Vector((0, 5 + 2.5 + 6.5 + i * 15.5, 0)), rgb)
copy_model("Marshmallow_Chicken", Vector((60, 0, 0)), (255, 252, 240))
copy_model("Marshmallow_Chicken", Vector((63.5, 1.0, 0)), (235, 60, 60))
for n in SPOTS:
    for c in bpy.data.objects[n].children: c.hide_render = True
cd = bpy.data.cameras.new("C"); cd.lens = 50; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
def shoot(name, ctr, dvec, dist):
    dv = Vector(dvec).normalized(); cam.location = Vector(ctr) + dv * dist
    cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(PREV, name + ".png"); bpy.ops.render.render(write_still=True)
shoot("train", tr.location + Vector((0, 20, 3)), (1, -0.55, 0.6), 62)
shoot("bin", tr.location + Vector((0, 14, 3)), (1, 0.4, 0.9), 26)
shoot("chicken", (61.7, 0.4, 1.4), (0.6, -1, 0.3), 11)
shoot("chicken_back", (61.7, 0.4, 1.4), (-0.6, 1, 0.4), 11)
