# Builds Board/LollipopPull.blend: the start-of-game lollipop and the modular flowerbed.
# blender -b --factory-startup --python build_pull.py -- <palette.blend> <out.blend> <preview_dir>
# Blender X = Roblox -X, Blender -Y = Roblox -Z (front, toward the camera), Z up. 1 m = 1 stud.
import bpy, bmesh, sys, os, math, random
from mathutils import Vector

palette, OUT, PREV = sys.argv[sys.argv.index("--") + 1:][:3]
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
need = ["Icing_White", "Choc_Melt", "Choc_Milk", "Cookie_Tan", "Candy_Gold", "Candy_PinkHot", "Candy_Yellow",
        "Candy_Mint", "Candy_Lilac", "Ground_Meadow", "Sprinkle_Pink", "Sprinkle_Blue", "Sprinkle_Yellow"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n in src.materials]
M = {n: bpy.data.materials[n] for n in need}
SPOTS = {"LollipopPull_Lollipop": Vector((0, 0, 0)), "LollipopPull_BedMiddle": Vector((12, 0, 0)),
         "LollipopPull_BedEnd": Vector((20, 0, 0))}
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

def cyl(part, mat, r, depth, loc, axis="Z", verts=16, bevel=0.0, bseg=2):
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=Vector(loc) + SPOTS[CUR], rotation=rot)
    o = bpy.context.active_object; _apply(o)
    if bevel:
        b = o.modifiers.new("B", "BEVEL"); b.width = bevel; b.segments = bseg; b.limit_method = "ANGLE"
        bpy.ops.object.modifier_apply(modifier="B")
    put(o, part, mat)
    for p in o.data.polygons:
        if len(p.vertices) > 4: p.use_smooth = False
    return o

def blob(part, mat, size, loc, rot=(0, 0, 0), seg=10, rings=5):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=0.5, location=Vector(loc) + SPOTS[CUR],
                                         rotation=[math.radians(r) for r in rot])
    o = bpy.context.active_object; o.scale = size; _apply(o)
    return put(o, part, mat)

# =========================== LOLLIPOP (1st-place size: candy 4.2 across, stick 5 long) ===========================
# Origin = the stick's bottom end (the code places a lollipop by that end). Stick runs up +Z, the candy's
# middle sits at 5 + 4.2/2 - 0.3 = 6.8 like the placeholder; the flat faces look toward -Y (= -Z in Roblox).
# Smaller places = the same model scaled (head 3.2 / 2.4 / 1.7). Candy = _Tint (the player's color).
CUR = "LollipopPull_Lollipop"
D, TH, STICK = 4.2, 0.7, 5.0
R, CZ = D / 2, STICK + D / 2 - 0.3
cyl("Candy_Tint", "Icing_White", R, TH, (0, 0, CZ), axis="Y", verts=32, bevel=0.2, bseg=2)
turns, steps, w = 2.4, 72, 0.42
for side in (-1, 1):
    verts, faces = [], []
    for k in range(steps + 1):
        t = k / steps; a = t * turns * 2 * math.pi * side; r = 0.18 + (R - 0.5) * t
        for dr in (-w / 2, w / 2):
            rr = max(0.0, r + dr * (0.35 + 0.65 * t))
            verts.append(SPOTS[CUR] + Vector((rr * math.cos(a), side * (TH / 2 + 0.02), CZ + rr * math.sin(a))))
        if k: faces.append((2 * k - 2, 2 * k - 1, 2 * k + 1, 2 * k))
    me = bpy.data.meshes.new("Swirl"); me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new("Swirl", me); sc.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    s_ = o.modifiers.new("T", "SOLIDIFY"); s_.thickness = 0.06; s_.offset = -side
    bpy.ops.object.modifier_apply(modifier="T")
    put(o, "Swirl", "Icing_White")
cyl("Stick", "Icing_White", 0.175, STICK + 0.5, (0, 0, (STICK + 0.5) / 2), verts=12, bevel=0.06)
# a gold ribbon bow at the neck (the winner's prize look; same on every size)
bz = CZ - R - 0.15
cyl("Bow", "Candy_Gold", 0.26, 0.22, (0, 0, bz), verts=12, bevel=0.05)
for sx in (-1, 1):
    blob("Bow", "Candy_Gold", (0.7, 0.22, 0.45), (sx * 0.42, -0.02, bz + 0.05), rot=(0, sx * 20, 0))
    blob("Bow", "Candy_Gold", (0.16, 0.12, 0.6), (sx * 0.22, -0.05, bz - 0.35), rot=(0, sx * -18, 0))

# =========================== FLOWERBED, modular: middle (5 wide, one per player) + end cap (2 wide) ===========
# Patch is 6 deep (y -3..3) like the placeholder, chocolate-cookie soil, top at z 0.12; a low icing border
# runs along the front and back edges (y +-3); the end cap closes one side (the code mirrors it for the other)
# and carries a little candy-flower clump. Middle pieces butt together seamlessly (border and soil run to
# x = +-2.5). Origin = ground under the piece's centre. Sticks go in at x = 0 of each middle piece.
DEPTH, SOIL_Z = 6.0, 0.12

def soil(width, x0, seed, holes=True):
    rnd = random.Random(seed)
    box("Soil", "Choc_Melt", (width, DEPTH - 0.4, SOIL_Z), (x0, 0, SOIL_Z / 2))
    for _ in range(int(width * 3.2)):                        # cookie crumbs and clods on top
        x = rnd.uniform(-width / 2 + 0.25, width / 2 - 0.25) + x0; y = rnd.uniform(-2.5, 2.5)
        if holes and abs(x) < 0.5 and abs(y) < 0.5: continue    # keep the stick's spot clear
        s = rnd.uniform(0.18, 0.42)
        blob("Crumbs", rnd.choice(["Choc_Milk", "Choc_Melt", "Choc_Melt"]) if False else "Choc_Milk",
             (s, s * rnd.uniform(0.8, 1.2), s * 0.45), (x, y, SOIL_Z), rot=(0, 0, rnd.uniform(0, 180)), seg=6, rings=3)

def border(width, x0):
    for sy in (-1, 1):
        box("Border", "Icing_White", (width, 0.4, 0.3), (x0, sy * (DEPTH / 2 - 0.2), 0.15), bevel=0.12, seg=2)

CUR = "LollipopPull_BedMiddle"
soil(5.0, 0, 3); border(5.0, 0)
for sy in (-1, 1):                                           # sprinkles pressed into the border
    rnd = random.Random(7 + sy)
    for k in range(6):
        x = -2.2 + k * 0.88 + rnd.uniform(-0.1, 0.1)
        box(rnd.choice(["SprinklePink", "SprinkleBlue", "SprinkleYellow"]), "Sprinkle_Pink", (0.28, 0.09, 0.09),
            (x, sy * (DEPTH / 2 - 0.2), 0.31), rot=(0, 0, rnd.uniform(-60, 60)))
CUR = "LollipopPull_BedEnd"     # the end cap: x -1..+1; its outer side is +X in Blender (= -X in Roblox)
soil(1.6, -0.2, 9, holes=False); border(2.0, 0)
box("Border", "Icing_White", (0.4, DEPTH, 0.3), (0.8, 0, 0.15), bevel=0.12, seg=2)
rnd = random.Random(21)
for (x, y) in ((0.15, -1.6), (-0.35, -0.2), (0.2, 1.2), (-0.4, 2.1)):   # candy flowers: stem, gumdrop petals, centre
    h = rnd.uniform(0.6, 1.0)
    cyl("Stem", "Candy_Mint", 0.05, h, (x, y, SOIL_Z + h / 2), verts=6)
    petal = rnd.choice(["Candy_PinkHot", "Candy_Lilac", "Candy_PinkHot"])
    for k in range(5):
        a = 2 * math.pi * k / 5
        blob("Petals_" + petal, petal, (0.26, 0.26, 0.14), (x + 0.17 * math.cos(a), y + 0.17 * math.sin(a), SOIL_Z + h), seg=8, rings=4)
    blob("FlowerMiddles", "Candy_Yellow", (0.18, 0.18, 0.14), (x, y, SOIL_Z + h + 0.04), seg=8, rings=4)

# sprinkle parts got the same material above: fix each to its own colour
SPR = {"SprinklePink": "Sprinkle_Pink", "SprinkleBlue": "Sprinkle_Blue", "SprinkleYellow": "Sprinkle_Yellow"}
for part, mat in SPR.items():
    for o in groups.get("LollipopPull_BedMiddle", {}).get(part, []):
        o.data.materials.clear(); o.data.materials.append(M[mat])

# ---- join per part, origins at the spot, under an Empty ----
NAMES = {"Petals_Candy_PinkHot": "PetalsPink", "Petals_Candy_Lilac": "PetalsLilac"}
for model, parts in groups.items():
    root = bpy.data.objects.new(model, None); sc.collection.objects.link(root); root.location = SPOTS[model]
    sc.cursor.location = SPOTS[model]
    for part, objs in parts.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1: bpy.ops.object.join()
        o = bpy.context.active_object
        o.name = model.replace("LollipopPull_", "") + "_" + NAMES.get(part, part); o.data.name = o.name
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); bpy.context.view_layer.update()
        mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
    print("MODEL", model, sorted(c.name for c in root.children),
          sum(len(p.vertices) - 2 for c in root.children for p in c.data.polygons), "tris")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)

# ---- preview (not saved): a 4-player bed (end + 4 middles + end), 4 lollipops planted, painted, sized 1st..4th ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 800, 450
w = bpy.data.worlds.new("W"); w.use_nodes = True
bgn = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bgn.inputs[0].default_value = (0.75, 0.82, 0.92, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.0; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 40, -0.01)); g = bpy.context.active_object
gm = bpy.data.materials.new("G"); gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.45, 0.75, 0.45, 1)
g.data.materials.append(gm)
def lin(c): return (c / 255) ** 2.2
def copy_model(name, loc, rot_z=0.0, scale=1.0, rgb=None, tilt=(0, 0)):
    src = bpy.data.objects[name]
    root = bpy.data.objects.new("Prev", None); sc.collection.objects.link(root)
    root.location = loc; root.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), rot_z); root.scale = (scale,) * 3
    for c in src.children:
        d = c.copy(); d.data = c.data; sc.collection.objects.link(d)
        d.parent = root; d.matrix_parent_inverse = c.matrix_parent_inverse.copy()
        if rgb and c.name.endswith("_Tint"):
            m = bpy.data.materials.new("P"); m.use_nodes = True
            nb = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            nb.inputs["Base Color"].default_value = (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), 1)
            d.data = d.data.copy(); d.data.materials.clear(); d.data.materials.append(m)
O = Vector((0, 40, 0))
copy_model("LollipopPull_BedEnd", O + Vector((-11, 0, 0)), rot_z=math.pi)
for i in range(4):
    copy_model("LollipopPull_BedMiddle", O + Vector((-7.5 + 5 * i, 0, 0)))
copy_model("LollipopPull_BedEnd", O + Vector((11, 0, 0)))
heads = [4.2, 3.2, 2.4, 1.7]; sticks = [5, 4.1, 3.3, 2.6]
cols = [(255, 90, 140), (90, 180, 255), (255, 200, 60), (140, 220, 120)]
for i, (hd, st, cc) in enumerate(zip([2.4, 4.2, 1.7, 3.2], [3.3, 5, 2.6, 4.1], cols)):
    copy_model("LollipopPull_Lollipop", O + Vector((-7.5 + 5 * i, 0, -0.7)), scale=hd / 4.2, rgb=cc, tilt=(random.uniform(-6, 6), random.uniform(-6, 6)))
for n in SPOTS:
    for c in bpy.data.objects[n].children: c.hide_render = True
cd = bpy.data.cameras.new("C"); cd.lens = 45; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
ctr = O + Vector((0, 0, 3)); dv = Vector((0.25, -1, 0.45)).normalized(); cam.location = ctr + dv * 30
cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(PREV, "pull_bed.png"); bpy.ops.render.render(write_still=True)
ctr = O + Vector((-2.5, 0, 6.0)); dv = Vector((0.3, -1, 0.15)).normalized(); cam.location = ctr + dv * 13
cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(PREV, "pull_lollipop.png"); bpy.ops.render.render(write_still=True)
