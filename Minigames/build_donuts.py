# Adds the Jelly Donut Roulette donuts to Minigames/Donut.blend: Donut_Glazed (safe) and Donut_Jelly (out).
# blender -b Donut.blend --python build_donuts.py -- <palette.blend> <preview_dir>
# Glazed: 2.2 across x ~0.8 thick dough ring, wavy pink glaze on top, sprinkles. Jelly: a puffy powdered bun
# ~2.1 x 2.1 x 1.6 with a dough band and a red jelly blob oozing out of the front (-Y, = Roblox -Z).
# Origin = bottom centre (lowest point z = 0). The code spins / wobbles them about their middle.
import bpy, bmesh, sys, os, math, random
from mathutils import Vector

palette, PREV = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
SPOTS = {"Donut_Glazed": Vector((6, 0, 0)), "Donut_Jelly": Vector((10, 0, 0))}
for n in SPOTS:
    old = bpy.data.objects.get(n)
    if old:
        for o in list(old.children_recursive) + [old]: bpy.data.objects.remove(o, do_unlink=True)
need = ["Dough", "Icing_Pink", "Sprinkle_Yellow", "Sprinkle_Blue", "Sprinkle_Green", "Icing_White", "Marshmallow_White", "Candy_Red"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n not in bpy.data.materials]
M = {n: bpy.data.materials[n] for n in need}

def applied(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o
def blob(size, loc, rot=(0, 0, 0), seg=12, rings=6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=0.5, location=loc, rotation=[math.radians(r) for r in rot])
    o = bpy.context.active_object; o.scale = (size,) * 3 if isinstance(size, (int, float)) else size; return applied(o)
def join(objs, name, mat, smooth=True):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = o.data.name = name
    o.data.materials.clear(); o.data.materials.append(M[mat])
    for p in o.data.polygons: p.use_smooth = smooth
    return o
def model(name, objs):
    S = SPOTS[name]
    minz = min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices)
    for o in objs:
        for v in o.data.vertices: v.co.z -= minz - S.z
    sc.cursor.location = S
    root = bpy.data.objects.new(name, None); sc.collection.objects.link(root); root.location = S
    for o in objs:
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); bpy.context.view_layer.update()
        mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
    print("MODEL", name, [o.name for o in objs], sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons), "tris; middle z", round(S.z - minz, 3))

# =========================== GLAZED (safe) ===========================
C = SPOTS["Donut_Glazed"] + Vector((0, 0, 0.4))
R, r = 0.72, 0.38                                   # outer 2.2 across, ~0.76 thick (a little puffy on top)
bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=24, minor_segments=10, location=C)
dough = applied(bpy.context.active_object)
for v in dough.data.vertices:                       # puffier on top, flatter underneath
    if v.co.z > C.z: v.co.z = C.z + (v.co.z - C.z) * 1.08
    else: v.co.z = C.z + (v.co.z - C.z) * 0.9
dough = join([dough], "Glazed_Dough", "Dough")
# glaze: the top of a slightly fatter torus, with a wavy drippy edge
bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r + 0.045, major_segments=24, minor_segments=10, location=C)
gl = applied(bpy.context.active_object)
bm = bmesh.new(); bm.from_mesh(gl.data)
def edge_z(p):                                     # where the glaze stops: lower on the outside, wavy
    a = math.atan2(p.y - C.y, p.x - C.x)
    out = (Vector((p.x - C.x, p.y - C.y)).length - R) / (r + 0.05)   # -1 inside .. +1 outside
    wave = 0.05 * math.sin(a * 6) + 0.03 * math.sin(a * 11 + 1)
    return C.z + (0.05 if out < 0 else 0.06) + wave
res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=C + Vector((0, 0, 0.06)), plane_no=(0, 0, 1), clear_inner=True)
for v in bm.verts:
    if v.co.z > C.z: v.co.z = C.z + (v.co.z - C.z) * 1.08
bm.to_mesh(gl.data); bm.free()
sol = gl.modifiers.new("S", "SOLIDIFY"); sol.thickness = 0.025; sol.offset = 1
bpy.ops.object.select_all(action="DESELECT"); gl.select_set(True); bpy.context.view_layer.objects.active = gl
bpy.ops.object.modifier_apply(modifier="S")
drips = []
for i in range(7):                                  # round drips over the outside edge
    a = 2 * math.pi * (i + 0.3 * (i % 2)) / 7
    L = 0.14 + 0.06 * (i % 3)
    p = C + Vector(((R + r + 0.02) * math.cos(a), (R + r + 0.02) * math.sin(a), 0.06 - L / 2))
    drips.append(blob((0.2, 0.2, L + 0.12), p, seg=8, rings=5))
glaze = join([gl] + drips, "Glazed_Glaze", "Icing_Pink")
# sprinkles: little capsules lying on the glaze, three colors
rnd = random.Random(4)
spr = {"Sprinkle_Yellow": [], "Sprinkle_Blue": [], "Sprinkle_Green": []}
keys = list(spr)
for i in range(24):
    a = rnd.uniform(0, 2 * math.pi); t = rnd.uniform(-0.75, 0.75)
    rad = R + t * r * 0.85
    zt = C.z + math.sqrt(max(0.0, (r + 0.07) ** 2 - (rad - R) ** 2)) * 1.08
    p = Vector((C.x + rad * math.cos(a), C.y + rad * math.sin(a), zt + 0.01))
    s = blob((0.2, 0.065, 0.065), p, rot=(0, -math.degrees((rad - R) / r) * 0.6, math.degrees(rnd.uniform(0, math.pi))), seg=5, rings=3)
    spr[keys[i % 3]].append(s)
sprinkles = [join(v, "Glazed_" + k.split("_")[1], k) for k, v in spr.items()]
model("Donut_Glazed", [dough, glaze] + sprinkles)

# =========================== JELLY (out) ===========================
C = SPOTS["Donut_Jelly"] + Vector((0, 0, 0.8))
bun = blob((2.1, 2.1, 1.6), C, seg=28, rings=14)
for v in bun.data.vertices:                         # flatter bottom
    if v.co.z < C.z - 0.45: v.co.z = C.z - 0.45 - (C.z - 0.45 - v.co.z) * 0.6
bm = bmesh.new(); bm.from_mesh(bun.data)
band = [f for f in bm.faces if abs(f.calc_center_median().z - C.z + 0.02) < 0.14]
dough_faces = set(band)
bm.free()
# split: the middle band (dough showing between the sugared halves) vs the powdered rest
def split(obj, test, name_a, mat_a, name_b, mat_b):
    a = obj; b = obj.copy(); b.data = obj.data.copy(); sc.collection.objects.link(b)
    for o, keep in ((a, True), (b, False)):
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if test(f.calc_center_median()) != keep], context="FACES")
        bm.to_mesh(o.data); bm.free()
    return join([a], name_a, mat_a), join([b], name_b, mat_b)
powder, band_o = split(bun, lambda c: abs(c.z - C.z + 0.02) >= 0.14, "Jelly_Powder", "Marshmallow_White", "Jelly_Dough", "Dough")
# sugar specks: tiny white bumps on top (Icing_White, brighter than the powder)
rnd = random.Random(8); specks = []
for i in range(14):
    a = rnd.uniform(0, 2 * math.pi); el = rnd.uniform(0.35, 1.2)
    d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
    p = C + Vector((d.x * 1.05, d.y * 1.05, d.z * 0.8))
    specks.append(blob(0.09, p, seg=6, rings=3))
sugar = join(specks, "Jelly_Sugar", "Icing_White")
# the jelly: a glossy blob oozing out of the front with a drip
jam = [blob((0.62, 0.42, 0.5), C + Vector((0, -1.0, 0.12)), seg=16, rings=8),
       blob((0.3, 0.26, 0.42), C + Vector((0.08, -1.08, -0.15)), seg=10, rings=6),
       blob(0.16, C + Vector((0.12, -1.1, -0.38)), seg=8, rings=4)]
bpy.ops.object.select_all(action="DESELECT")
for o in jam: o.select_set(True)
bpy.context.view_layer.objects.active = jam[0]; bpy.ops.object.join(); j = bpy.context.active_object
for mod, kw in (("REMESH", dict(mode="VOXEL", voxel_size=0.03)), ("CORRECTIVE_SMOOTH", dict(iterations=4, factor=0.5)), ("DECIMATE", dict(ratio=0.12))):
    m_ = j.modifiers.new("M", mod)
    for k, v in kw.items(): setattr(m_, k, v)
    bpy.ops.object.modifier_apply(modifier="M")
jelly = join([j], "Jelly_Jam", "Candy_Red")
model("Donut_Jelly", [powder, band_o, sugar, jelly])

bpy.ops.wm.save_mainfile(); print("SAVED")

# ---- preview (not saved) ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 900, 500
w = bpy.data.worlds.new("W"); w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.95, 0.9, 0.92, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.5; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
for o in bpy.data.objects:
    if o.type == "MESH": o.hide_render = not (o.parent and o.parent.name in SPOTS)
cd = bpy.data.cameras.new("C"); cd.lens = 50; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
ctr = Vector((8, 0, 0.6)); dv = Vector((0.2, -1, 0.75)).normalized(); cam.location = ctr + dv * 11
cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(PREV, "donuts.png"); bpy.ops.render.render(write_still=True)
