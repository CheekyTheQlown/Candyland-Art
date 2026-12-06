# Adds Sky_Lollipop, Sky_CandyCane, Sky_CottonCloud to Sky/Sky.blend (next to Gumdrop's Sky_Gumdrop).
# blender -b Sky.blend --python build_sky.py -- <palette.blend> <preview_dir>
# Built at 1/100 of the game's footprint (the game scales them to fit; only proportions matter):
#   lollipop 210 x 550 x 50 -> 2.1 x 5.5 x 0.5; candy cane 220 x 600 x 65 -> 2.2 x 6.0 x 0.65;
#   cloud ~380 x 160 x 210 -> 3.8 x 1.6 x 2.1. Front = Blender -Y (= Roblox -Z, toward the players).
import bpy, bmesh, sys, os, math, random
from mathutils import Vector

palette, PREV = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
SPOTS = {"Sky_Lollipop": Vector((6, 0, 0)), "Sky_CandyCane": Vector((10, 0, 0)), "Sky_CottonCloud": Vector((15, 0, 0))}
for n in SPOTS:
    old = bpy.data.objects.get(n)
    if old:
        for o in list(old.children_recursive) + [old]: bpy.data.objects.remove(o, do_unlink=True)
need = ["Icing_White", "Candy_Red", "Marshmallow_White"]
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

def mesh_obj(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o

# =========================== LOLLIPOP: tinted candy disc, white swirl on both faces, white stick ===========
CUR = "Sky_Lollipop"
S = SPOTS[CUR]
R, TH, CZ = 1.05, 0.36, 5.5 - 1.05
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=R, depth=TH, location=S + Vector((0, 0, CZ)), rotation=(math.pi / 2, 0, 0))
disc = bpy.context.active_object; _apply(disc)
b = disc.modifiers.new("B", "BEVEL"); b.width = 0.12; b.segments = 3; b.limit_method = "ANGLE"
bpy.ops.object.modifier_apply(modifier="B")
put(disc, "Tint", "Icing_White")
for p in disc.data.polygons:
    if len(p.vertices) > 4: p.use_smooth = False
# swirl: a flat spiral ribbon lying on each face, slightly raised
turns, steps, w, lift = 2.3, 80, 0.22, 0.02
for side in (-1, 1):
    verts, faces = [], []
    for k in range(steps + 1):
        t = k / steps
        a = t * turns * 2 * math.pi * side
        r = 0.1 + (R - 0.28) * t
        for dr in (-w / 2, w / 2):
            rr = max(0.0, r + dr * (0.4 + 0.6 * t))      # ribbon gets wider outwards
            verts.append(S + Vector((rr * math.cos(a), side * (TH / 2 + lift), CZ + rr * math.sin(a))))
        if k:
            i = 2 * k
            faces.append((i - 2, i - 1, i + 1, i))
    o = mesh_obj("Swirl", verts, faces)
    s_ = o.modifiers.new("T", "SOLIDIFY"); s_.thickness = 0.045; s_.offset = -side
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier="T")
    put(o, "White", "Icing_White")
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.11, depth=CZ, location=S + Vector((0, 0, CZ / 2)))
put(bpy.context.active_object, "White", "Icing_White")
for p in bpy.context.active_object.data.polygons:
    if len(p.vertices) > 4: p.use_smooth = False

# =========================== CANDY CANE: red / white spiral stripes along a hooked tube ===========
CUR = "Sky_CandyCane"
S = SPOTS[CUR]
TR, HR, H = 0.325, 0.775, 4.9                       # tube radius, hook radius, straight part
path = [Vector((0, 0, z)) for z in [H * i / 24 for i in range(25)]]
for i in range(1, 25):                               # the hook: half circle over to x = 2 * HR
    a = math.pi - math.pi * i / 24
    path.append(Vector((HR + HR * math.cos(a), 0, H + HR * math.sin(a))))
for i in range(1, 5):                                # a short tail down
    path.append(Vector((2 * HR, 0, H - 0.12 * i)))
segs, pitch = 16, 1.3
verts, red, white = [], [], []
arc = 0.0
for k, p in enumerate(path):
    if k: arc += (p - path[k - 1]).length
    t = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
    n = t.cross(Vector((0, 1, 0))).normalized()
    for s in range(segs):
        th = 2 * math.pi * (s / segs + arc / pitch)
        verts.append(S + p + TR * (math.cos(th) * n + math.sin(th) * Vector((0, 1, 0))))
for k in range(len(path) - 1):
    for s in range(segs):
        f = (k * segs + s, k * segs + (s + 1) % segs, (k + 1) * segs + (s + 1) % segs, (k + 1) * segs + s)
        (red if (s % 8) < 4 else white).append(f)
for part, mat, fl in (("Red", "Candy_Red", red), ("White", "Icing_White", white)):
    o = mesh_obj(part, verts, fl); put(o, part, mat)
# caps: flat at the bottom, round at the hook's end
bpy.ops.mesh.primitive_circle_add(vertices=segs, radius=TR, fill_type="NGON", location=S + Vector((0, 0, 0.0)))
put(bpy.context.active_object, "White", "Icing_White", smooth=False)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=TR, location=S + path[-1])
put(bpy.context.active_object, "White", "Icing_White")

# =========================== COTTON-CANDY CLOUD: one puffy tinted shape ===========
CUR = "Sky_CottonCloud"
S = SPOTS[CUR]
random.seed(11)
puffs = [(-1.2, 0.0, 0.55, 0.62), (-0.35, -0.1, 0.8, 0.85), (0.6, 0.05, 0.72, 0.78), (1.35, 0.0, 0.5, 0.55),
         (0.1, 0.45, 0.95, 0.7), (-0.8, 0.4, 0.7, 0.6), (0.9, 0.4, 0.75, 0.6), (-0.1, -0.5, 0.55, 0.6),
         (0.25, 0.1, 1.2, 0.62)]
objs = []
for x, y, z, r in puffs:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=r, location=S + Vector((x, y, z)))
    objs.append(bpy.context.active_object)
bpy.ops.mesh.primitive_cube_add(size=1, location=S + Vector((0, 0, 0.35)))   # flat-ish bottom
c = bpy.context.active_object; c.scale = (3.0, 1.5, 0.5); _apply(c); objs.append(c)
bpy.ops.object.select_all(action="DESELECT")
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); cl = bpy.context.active_object
for mod, kw in (("REMESH", dict(mode="VOXEL", voxel_size=0.05)), ("CORRECTIVE_SMOOTH", dict(iterations=6, factor=0.5, use_only_smooth=True)),
                ("DECIMATE", dict(ratio=0.04))):
    m_ = cl.modifiers.new("M", mod)
    for k, v in kw.items(): setattr(m_, k, v)
    bpy.ops.object.modifier_apply(modifier="M")
minz = min((cl.matrix_world @ v.co).z for v in cl.data.vertices)
for v in cl.data.vertices: v.co.z -= minz - S.z
put(cl, "Tint", "Marshmallow_White")

# ---- join per part, origin at the bottom centre of each model's spot, under an Empty ----
for model, parts in groups.items():
    root = bpy.data.objects.new(model, None); sc.collection.objects.link(root); root.location = SPOTS[model]
    sc.cursor.location = SPOTS[model]
    for part, objs in parts.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1: bpy.ops.object.join()
        o = bpy.context.active_object; o.name = model + "_" + part; o.data.name = o.name
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); bpy.context.view_layer.update()
        mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
    print("MODEL", model, sorted(c.name for c in root.children),
          sum(len(p.vertices) - 2 for c in root.children for p in c.data.polygons), "tris")
bpy.ops.wm.save_mainfile()
print("SAVED")

# ---- preview (not saved): the four sky pieces, tints painted like the game would, faded toward the haze ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 700, 450
w = bpy.data.worlds.new("W"); w.use_nodes = True
bgn = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bgn.inputs[0].default_value = (1.0, 0.62, 0.75, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.0; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
for o in bpy.data.objects:
    if o.type in ("CAMERA", "LIGHT") and o is not sun: o.hide_render = True
def lin(c): return (c / 255) ** 2.2
def paint(o, rgb):
    m = bpy.data.materials.new("P"); m.use_nodes = True
    nb = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    nb.inputs["Base Color"].default_value = (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), 1)
    o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
for name, rgb in (("Sky_Lollipop_Tint", (140, 210, 255)), ("Sky_CottonCloud_Tint", (255, 140, 190)), ("Sky_Gumdrop_Tint", (170, 235, 160))):
    if name in bpy.data.objects: paint(bpy.data.objects[name], rgb)
cloud = bpy.data.objects["Sky_CottonCloud"]; cloud.location = (3.5, 3.0, 6.0)   # just for the picture
cd = bpy.data.cameras.new("C"); cd.lens = 50; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
ctr = Vector((7.5, 0, 3.2)); dv = Vector((0.15, -1, 0.12)).normalized(); cam.location = ctr + dv * 24
cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(PREV, "sky_set.png"); bpy.ops.render.render(write_still=True)
ctr = Vector((8, 0, 3)); dv = Vector((-0.5, -1, 0.3)).normalized(); cam.location = ctr + dv * 16
cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(PREV, "sky_close.png"); bpy.ops.render.render(write_still=True)
