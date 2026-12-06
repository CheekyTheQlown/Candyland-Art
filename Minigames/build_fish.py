# Builds Minigames/Taffy.blend: the Taffy Tower Fling candy fish (more Taffy models can join it later).
# blender -b --factory-startup --python build_fish.py -- <palette.blend> <out.blend> <preview_dir>
# Blender X = Roblox -X, Blender -Y = Roblox -Z (front = the eyes / nose), Z up. 1 m = 1 stud.
# Body 1.8 wide x 1.7 tall x 3.8 long like the code's placeholder; tail fin out to ~5 long in all.
import bpy, sys, os, math
from mathutils import Vector

palette, OUT, PREV = sys.argv[sys.argv.index("--") + 1:][:3]
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
need = ["Gummy_Red", "Icing_White", "Licorice_Black"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n in src.materials]
M = {n: bpy.data.materials[n] for n in need}
NAME = "Candy_Fish"
BC = Vector((0, 0, 1.0))           # body centre (the code's placeholder is centred here)
parts = {}

def blob(size, loc, rot=(0, 0, 0), seg=16, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=0.5, location=Vector(loc),
                                         rotation=[math.radians(r) for r in rot])
    o = bpy.context.active_object; o.scale = size
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return o

def fuse(objs, name, voxel, ratio, smooth_it=6):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.active_object
    for mod, kw in (("REMESH", dict(mode="VOXEL", voxel_size=voxel)),
                    ("CORRECTIVE_SMOOTH", dict(iterations=smooth_it, factor=0.5, use_only_smooth=True)),
                    ("DECIMATE", dict(ratio=ratio))):
        m_ = o.modifiers.new("M", mod)
        for k, v in kw.items(): setattr(m_, k, v)
        bpy.ops.object.modifier_apply(modifier="M")
    for p in o.data.polygons: p.use_smooth = True
    o.name = name; o.data.name = name
    return o

def mat(o, name):
    o.data.materials.clear(); o.data.materials.append(M[name]); return o

# ---- body + dorsal fin + side fins + belly fin, fused into one soft gummy shape ----
body = [blob((1.8, 3.6, 1.7), BC + Vector((0, -0.05, 0)), seg=24, rings=12),
        blob((1.35, 1.6, 1.3), BC + Vector((0, 1.35, 0.0))),                              # taper toward the tail
        blob((0.28, 1.5, 0.75), BC + Vector((0, 0.25, 0.78)), rot=(-18, 0, 0)),           # dorsal fin, swept back
        blob((0.22, 0.75, 0.42), BC + Vector((0, 0.95, -0.72)), rot=(20, 0, 0))]           # belly fin
for sx in (-1, 1):                                                                         # side fins
    body.append(blob((0.5, 0.62, 0.14), BC + Vector((sx * 0.74, -0.3, -0.4)), rot=(0, sx * -28, sx * 18)))
b = mat(fuse(body, "Fish_Body_Tint", 0.04, 0.026), "Gummy_Red")

# ---- forked tail (separate, so code can wag it; hinge at y = TAIL_HINGE) ----
TAIL_HINGE = 1.95
tail = [blob((0.3, 0.8, 0.55), BC + Vector((0, TAIL_HINGE - 0.05, 0))),
        blob((0.26, 1.45, 0.6), BC + Vector((0, TAIL_HINGE + 0.7, 0.4)), rot=(-40, 0, 0)),
        blob((0.26, 1.45, 0.6), BC + Vector((0, TAIL_HINGE + 0.7, -0.4)), rot=(40, 0, 0))]
t = mat(fuse(tail, "Fish_Tail_Tint", 0.035, 0.1), "Gummy_Red")

# ---- eyes: solid white with dark pupils + a glint, on the sides of the head looking forward ----
eyes, pupils = [], []
for sx in (-1, 1):
    eyes.append(blob((0.36, 0.52, 0.62), BC + Vector((sx * 0.7, -1.05, 0.32)), rot=(0, 0, sx * 25), seg=14, rings=7))
    pupils.append(blob((0.2, 0.3, 0.34), BC + Vector((sx * 0.84, -1.2, 0.34)), rot=(0, 0, sx * 30), seg=10, rings=5))
    eyes.append(blob((0.06, 0.09, 0.1), BC + Vector((sx * 0.94, -1.27, 0.43)), seg=6, rings=3))   # glint
# small smile at the nose
import bmesh
bpy.ops.mesh.primitive_torus_add(major_radius=0.26, minor_radius=0.045, major_segments=20, minor_segments=6,
                                 location=BC + Vector((0, -1.72, -0.02)), rotation=(math.pi / 2, 0, 0))
sm = bpy.context.active_object
bpy.ops.object.select_all(action="DESELECT"); sm.select_set(True); bpy.context.view_layer.objects.active = sm
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bm = bmesh.new(); bm.from_mesh(sm.data)                          # keep the lower half: a smile
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > -0.02], context="VERTS")
bm.to_mesh(sm.data); bm.free()
pupils.append(sm)
def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name; o.data.name = name
    for p in o.data.polygons: p.use_smooth = True
    return o
e = mat(join(eyes, "Fish_Eyes"), "Icing_White")
p = mat(join(pupils, "Fish_Pupils"), "Licorice_Black")

# ---- origin on the ground under the body centre (lowest point z = 0), under an Empty ----
objs = [b, t, e, p]
minz = min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices)
for o in objs:
    for v in o.data.vertices: v.co.z -= minz
sc.cursor.location = (0, 0, 0)
root = bpy.data.objects.new(NAME, None); sc.collection.objects.link(root)
for o in objs:
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); o.parent = root
print("MODEL", NAME, [o.name for o in objs], sum(len(q.vertices) - 2 for o in objs for q in o.data.polygons), "tris",
      "body centre z", round(BC.z - minz, 3), "tail hinge y", TAIL_HINGE)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)

# ---- previews (not saved): painted like the game (glassy, the player's color), side-on like the camera ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 700, 450
w = bpy.data.worlds.new("W"); w.use_nodes = True
bgn = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bgn.inputs[0].default_value = (0.72, 0.85, 1.0, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.0; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
def lin(c): return (c / 255) ** 2.2
def gummy(rgb):
    m = bpy.data.materials.new("P"); m.use_nodes = True
    nb = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    nb.inputs["Base Color"].default_value = (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), 1)
    nb.inputs["Roughness"].default_value = 0.1
    nb.inputs["Alpha"].default_value = 0.8
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    return m
for i, rgb in enumerate([(255, 90, 140), (90, 180, 255), (255, 200, 60)]):
    r = bpy.data.objects.new("Prev", None); sc.collection.objects.link(r); r.location = (0, -6 + 0 * i, 0) if i == 0 else (0, 0, 0)
    r.location = Vector((i * 3.0 - 3.0, i * 2.5, i * 1.2))
    r.rotation_euler = (math.radians(-12 + 10 * i), 0, 0)
    for c in objs:
        d = c.copy(); d.data = c.data.copy(); sc.collection.objects.link(d); d.parent = r
        if c.name.endswith("_Tint"):
            d.data.materials.clear(); d.data.materials.append(gummy(rgb))
for o in objs: o.hide_render = True
cd = bpy.data.cameras.new("C"); cd.lens = 50; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
ctr = Vector((0, 1.5, 2.0)); dv = Vector((1, -0.35, 0.25)).normalized(); cam.location = ctr + dv * 16
cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(PREV, "fish_group.png"); bpy.ops.render.render(write_still=True)
for o in bpy.data.objects:
    if o.name.startswith("Prev") and o.type == "EMPTY" and o.location.x != -3.0:
        for c in o.children: c.hide_render = True
ctr = Vector((-3, 0.5, 1.0)); dv = Vector((1, -0.8, 0.3)).normalized(); cam.location = ctr + dv * 8
cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(PREV, "fish_close.png"); bpy.ops.render.render(write_still=True)
