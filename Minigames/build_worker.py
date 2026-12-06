# Builds Minigames/Donut.blend: the Jelly Donut Roulette factory worker (Donut_Worker), carrying a donut box.
# blender -b --factory-startup --python build_worker.py -- <palette.blend> <out.blend> <preview_dir>
# Matches Donut.luau's buildWorker: torso 2 x 2 x 1 centred 3 above the floor, head above it, chef's hat to
# ~7.1, arms forward to a box 2.4 x 1.2 x 1.9 centred 1.8 in front at torso height + 0.2, lid on top.
# Front = Blender -Y (Roblox -Z). Origin = floor under the torso centre.
# Parts: Worker_Shirt_Tint (torso + arms: tinted by code), Worker_Skin, Worker_White (hat, apron),
# Worker_Pants, Worker_Shoes, Worker_Face, Worker_Cheeks, Worker_Box, Worker_BoxStripe, Worker_BoxDonut,
# Worker_Lid (its own part: the code pops it off).
import bpy, bmesh, sys, os, math
from mathutils import Vector

palette, OUT, PREV = sys.argv[sys.argv.index("--") + 1:][:3]
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
need = ["Icing_White", "Cookie_Tan", "Choc_Milk", "Licorice_Black", "Candy_Pink", "Candy_PinkHot", "Dough",
        "Taffy_Pink", "Marshmallow_White"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n in src.materials]
M = {n: bpy.data.materials[n] for n in need if n in bpy.data.materials}
TZ = 3.0                                  # torso centre height
BOX = Vector((0, -1.8, TZ + 0.2))         # box centre

def applied(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o
def blob(size, loc, rot=(0, 0, 0), seg=16, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=0.5, location=loc,
                                         rotation=[math.radians(r) for r in rot])
    o = bpy.context.active_object; o.scale = (size,) * 3 if isinstance(size, (int, float)) else size; return applied(o)
def cube(size, loc, bevel=0.0, seg=3, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=[math.radians(r) for r in rot])
    o = bpy.context.active_object; o.scale = size; applied(o)
    if bevel:
        b = o.modifiers.new("B", "BEVEL"); b.width = bevel; b.segments = seg
        bpy.ops.object.modifier_apply(modifier="B")
    return o
def cyl(r, depth, loc, verts=20, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=[math.radians(x) for x in rot])
    o = applied(bpy.context.active_object)
    if bevel:
        b = o.modifiers.new("B", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = "ANGLE"
        bpy.ops.object.modifier_apply(modifier="B")
    return o
def tube(points, r, segs=10):
    vs, fs, prev = [], [], None
    for k, p in enumerate(points):
        t = (points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)]).normalized()
        a = (t.cross(Vector((0, 0, 1))) if prev is None else prev - t * prev.dot(t)).normalized(); prev = a
        b = t.cross(a)
        for s in range(segs):
            th = 2 * math.pi * s / segs; vs.append(p + r * (math.cos(th) * a + math.sin(th) * b))
    for k in range(len(points) - 1):
        for s in range(segs):
            fs.append((k * segs + s, k * segs + (s + 1) % segs, (k + 1) * segs + (s + 1) % segs, (k + 1) * segs + s))
    me = bpy.data.meshes.new("T"); me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new("T", me); sc.collection.objects.link(o); return o
def join(objs, name, mat, smooth=True):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = o.data.name = name
    o.data.materials.clear(); o.data.materials.append(M[mat])
    for p in o.data.polygons: p.use_smooth = smooth
    return o
def soften(o, voxel, ratio, it=4):
    for mod, kw in (("REMESH", dict(mode="VOXEL", voxel_size=voxel)),
                    ("CORRECTIVE_SMOOTH", dict(iterations=it, factor=0.5, use_only_smooth=True)),
                    ("DECIMATE", dict(ratio=ratio))):
        bpy.context.view_layer.objects.active = o
        m_ = o.modifiers.new("M", mod)
        for k, v in kw.items(): setattr(m_, k, v)
        bpy.ops.object.modifier_apply(modifier="M")
    for p in o.data.polygons: p.use_smooth = True
    return o

parts = []
# ---- shirt: a round torso + sleeves reaching forward to the box (tinted by code) ----
shirt = [blob((2.0, 1.15, 2.15), (0, 0, TZ)), blob((1.9, 1.05, 0.9), (0, 0, TZ + 0.75))]     # shoulders
HAND = {}
for sx in (-1, 1):
    sh = Vector((sx * 0.85, -0.05, TZ + 0.7)); el = Vector((sx * 1.12, -0.75, TZ + 0.25)); hd = Vector((sx * 1.28, -1.45, TZ + 0.2))
    pts = [sh.lerp(el, t / 5) for t in range(5)] + [el.lerp(hd, t / 5) for t in range(6)]
    shirt.append(tube(pts, 0.33)); shirt.append(blob(0.66, sh))
    HAND[sx] = hd
sh = soften(join(shirt, "Worker_Shirt_Tint", "Marshmallow_White" if "Marshmallow_White" in M else "Icing_White"), 0.05, 0.035)
parts.append(sh)

# ---- skin: head, ears, nose, hands ----
skin = [blob(1.55, (0, 0, TZ + 1.78), seg=14, rings=8), blob(0.22, (0, -0.76, TZ + 1.68), seg=8, rings=4)]
for sx in (-1, 1):
    skin.append(blob((0.18, 0.3, 0.34), (sx * 0.76, 0, TZ + 1.78), seg=8, rings=4))
    skin.append(blob((0.5, 0.42, 0.5), HAND[sx] + Vector((0, -0.05, 0)), seg=8, rings=5))    # mitten hands on the box sides
parts.append(join(skin, "Worker_Skin", "Cookie_Tan"))

# ---- face: dot eyes with a glint (glints on Worker_White), a smile; pink cheeks ----
face, glints, cheeks = [], [], []
for sx in (-1, 1):
    face.append(blob((0.2, 0.12, 0.26), (sx * 0.28, -0.7, TZ + 1.92), seg=8, rings=4))
    glints.append(blob(0.07, (sx * 0.28 + 0.04, -0.77, TZ + 1.99), seg=6, rings=3))
    cheeks.append(blob((0.26, 0.08, 0.16), (sx * 0.47, -0.62, TZ + 1.62), seg=8, rings=4))
bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.035, major_segments=16, minor_segments=5,
                                 location=(0, -0.74, TZ + 1.55), rotation=(math.pi / 2, 0, 0))
sm = applied(bpy.context.active_object)
bm = bmesh.new(); bm.from_mesh(sm.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > TZ + 1.53], context="VERTS"); bm.to_mesh(sm.data); bm.free()
face.append(sm)
parts.append(join(face, "Worker_Face", "Licorice_Black"))
parts.append(join(cheeks, "Worker_Cheeks", "Candy_Pink"))

# ---- white: chef's hat (band + puffy top), apron with straps, eye glints ----
white = [cyl(0.62, 0.5, (0, 0, TZ + 2.62), verts=24, bevel=0.06)]
for (x, y, z, s) in ((0, 0, 3.45, 1.25), (-0.38, 0.05, 3.3, 0.85), (0.38, 0.05, 3.3, 0.85), (0, -0.3, 3.3, 0.8), (0, 0.32, 3.3, 0.8)):
    white.append(blob(s, (x, y, TZ + z), seg=14, rings=7))
hat = soften(join(white, "Hat", "Icing_White"), 0.05, 0.035)
apron = cube((1.5, 0.12, 1.6), (0, -0.62, TZ - 0.25), bevel=0.05)
bm = bmesh.new(); bm.from_mesh(apron.data)                 # bend it round the belly
for v in bm.verts: v.co.y += 0.3 * (v.co.x / 0.75) ** 2
bm.to_mesh(apron.data); bm.free()
straps = [tube([Vector((sx * 0.55, -0.6, TZ + 0.5)), Vector((sx * 0.6, -0.55, TZ + 0.85)), Vector((sx * 0.62, -0.2, TZ + 1.08))], 0.07, 6) for sx in (-1, 1)]
parts.append(join([hat, apron] + straps + glints, "Worker_White", "Icing_White"))

# ---- legs (pants) + shoes ----
legs = [cyl(0.42, 1.8, (sx * 0.48, 0, 1.35), verts=12) for sx in (-1, 1)]
legs += [blob((0.86, 0.9, 0.5), (sx * 0.48, 0, 2.05)) for sx in (-1, 1)]
parts.append(soften(join(legs, "Worker_Pants", "Choc_Milk"), 0.06, 0.025))
shoes = [blob((0.8, 1.15, 0.55), (sx * 0.5, -0.18, 0.27), seg=8, rings=4) for sx in (-1, 1)]
parts.append(join(shoes, "Worker_Shoes", "Licorice_Black"))

# ---- the donut box (box, a white band, a donut sticker on the front) and its separate lid ----
parts.append(join([cube((2.4, 1.9, 1.2), BOX, bevel=0.06, seg=2)], "Worker_Box", "Candy_Pink", smooth=False))
parts.append(join([cube((2.44, 1.94, 0.3), BOX, bevel=0.03, seg=1)], "Worker_BoxStripe", "Icing_White", smooth=False))
bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.14, major_segments=12, minor_segments=5,
                                 location=BOX + Vector((0, -0.99, 0)), rotation=(math.pi / 2, 0, 0))
dn = applied(bpy.context.active_object)
parts.append(join([dn], "Worker_BoxDonut", "Dough"))
bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.1, major_segments=12, minor_segments=4,
                                 location=BOX + Vector((0, -1.04, 0.04)), rotation=(math.pi / 2, 0, 0))
ic = applied(bpy.context.active_object)
parts.append(join([ic], "Worker_BoxIcing", "Taffy_Pink"))
parts.append(join([cube((2.5, 2.0, 0.2), BOX + Vector((0, 0, 0.7)), bevel=0.05, seg=2)], "Worker_Lid", "Icing_White", smooth=False))

# ---- under an Empty, origin on the floor under the torso centre ----
root = bpy.data.objects.new("Donut_Worker", None); sc.collection.objects.link(root)
sc.cursor.location = (0, 0, 0)
for o in parts:
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); o.parent = root
minz = min((o.matrix_world @ v.co).z for o in parts for v in o.data.vertices)
for o in parts: print("PART", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
print("MODEL Donut_Worker", [o.name for o in parts], sum(len(p.vertices) - 2 for o in parts for p in o.data.polygons), "tris; lowest z", round(minz, 3))
bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT)

# ---- preview (not saved): three workers in different shirt colors ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 900, 600
w = bpy.data.worlds.new("W"); w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.95, 0.9, 0.92, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.5; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
def lin(c): return (c / 255) ** 2.2
for i, rgb in enumerate([(90, 180, 255), (255, 210, 60), (120, 220, 140)]):
    r = bpy.data.objects.new("Prev", None); sc.collection.objects.link(r); r.location = ((i - 1) * 3.4, i % 2 * 1.5, 0)
    r.rotation_euler = (0, 0, math.radians((i - 1) * -18))
    m = bpy.data.materials.new("S"); m.use_nodes = True
    next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), 1)
    for c in parts:
        d = c.copy(); sc.collection.objects.link(d); d.parent = r
        if c.name.endswith("_Tint"): d.data = c.data.copy(); d.data.materials.clear(); d.data.materials.append(m)
for o in parts: o.hide_render = True
cd = bpy.data.cameras.new("C"); cd.lens = 50; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
ctr = Vector((0, 0.5, 3.4)); dv = Vector((0.45, -1, 0.35)).normalized(); cam.location = ctr + dv * 19
cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(PREV, "workers.png"); bpy.ops.render.render(write_still=True)
ctr = Vector((-3.4, 0, 4.2)); dv = Vector((0.15, -1, 0.15)).normalized(); cam.location = ctr + dv * 8
cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(PREV, "worker_face.png"); bpy.ops.render.render(write_still=True)
