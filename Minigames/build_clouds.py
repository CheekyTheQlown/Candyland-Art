# Adds the Taffy Tower Fling cotton candy cloud, licorice cloud and pixy stick to Minigames/Taffy.blend.
# blender -b Taffy.blend --python build_clouds.py -- <palette.blend> <preview_dir>
# Built for radius r = 1 (the code scales each one evenly by its r). The flight runs along X and the camera
# looks from the side, so both long sides (+-Y) are "fronts"; the licorice cloud has a face on each.
# Origin = ground under the middle (lowest point z = 0); the middle (the code's `at`) is at z = MID below.
import bpy, sys, os, math, random
from mathutils import Vector

palette, PREV = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
SPOTS = {"Taffy_CottonCloud": Vector((8, 0, 0)), "Taffy_LicoriceCloud": Vector((14, 0, 0)), "Taffy_PixyStick": Vector((20, 0, 0))}
for n in SPOTS:
    old = bpy.data.objects.get(n)
    if old:
        for o in list(old.children_recursive) + [old]: bpy.data.objects.remove(o, do_unlink=True)
need = ["Icing_Pink", "Marshmallow_Pink", "Goo_Licorice", "Licorice_Red", "Icing_White", "Licorice_Black",
        "Candy_PinkHot", "Candy_Yellow", "Candy_Blue"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n in src.materials and n not in bpy.data.materials]
M = {n: bpy.data.materials[n] for n in need}
if "Pixy_Glow" not in bpy.data.materials:           # glowing tips: white, Neon in Roblox (look file override)
    g = M["Icing_White"].copy(); g.name = "Pixy_Glow"
    g["roblox_material"] = "Neon"
M["Pixy_Glow"] = bpy.data.materials["Pixy_Glow"]

def _apply(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

def blob(size, loc, rot=(0, 0, 0), seg=16, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=0.5, location=Vector(loc),
                                         rotation=[math.radians(r) for r in rot])
    o = bpy.context.active_object
    o.scale = (size,) * 3 if isinstance(size, (int, float)) else size
    _apply(o); return o

def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name; o.data.name = name; return o

def soften(o, voxel, ratio, it=5):
    for mod, kw in (("REMESH", dict(mode="VOXEL", voxel_size=voxel)),
                    ("CORRECTIVE_SMOOTH", dict(iterations=it, factor=0.5, use_only_smooth=True)),
                    ("DECIMATE", dict(ratio=ratio))):
        bpy.context.view_layer.objects.active = o
        m_ = o.modifiers.new("M", mod)
        for k, v in kw.items(): setattr(m_, k, v)
        bpy.ops.object.modifier_apply(modifier="M")
    return o

def finish(o, matname, smooth=True):
    o.data.materials.clear(); o.data.materials.append(M[matname])
    for p in o.data.polygons: p.use_smooth = smooth
    return o

def tube(points, r, segs=8):
    verts, faces = [], []
    for k, p in enumerate(points):
        t = (points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)]).normalized()
        a = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized(); b = t.cross(a)
        for s in range(segs):
            th = 2 * math.pi * s / segs
            verts.append(p + r * (math.cos(th) * a + math.sin(th) * b))
    for k in range(len(points) - 1):
        for s in range(segs):
            faces.append((k * segs + s, k * segs + (s + 1) % segs, (k + 1) * segs + (s + 1) % segs, (k + 1) * segs + s))
    me = bpy.data.meshes.new("Tube"); me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new("Tube", me); sc.collection.objects.link(o); return o

def model(name, objs):
    S = SPOTS[name]
    minz = min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices)
    for o in objs:
        for v in o.data.vertices: v.co.z -= (minz - S.z) - 0  # mesh data is in world space here (objects at origin)
    sc.cursor.location = S
    root = bpy.data.objects.new(name, None); sc.collection.objects.link(root); root.location = S
    for o in objs:
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); bpy.context.view_layer.update()
        mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
    print("MODEL", name, [o.name for o in objs], sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons), "tris",
          "middle z", round(-minz + S.z, 3) if False else round(S.z - minz + 0, 3))
    return root

def at(name, v):
    return SPOTS[name] + Vector(v)

# all builders put their objects' geometry in world space with the object origin at the world origin
def world_mesh(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o

# =========================== COTTON CANDY CLOUD (r = 1: ~2.8 long x 1.8 tall) ===========================
N = "Taffy_CottonCloud"; C = at(N, (0, 0, 0))
rnd = random.Random(5)
main = [blob(1.7, C), blob(1.2, C + Vector((0.75, 0, -0.25))), blob(1.2, C + Vector((-0.75, 0, -0.2))),
        blob(0.9, C + Vector((0.35, 0.25, 0.55))), blob(0.85, C + Vector((-0.4, -0.2, 0.5)))]
pink = world_mesh(soften(join(main, "CottonCloud_Pink"), 0.06, 0.08))
light = []
for (x, y, z, s) in ((0.95, -0.55, 0.1, 0.55), (-0.9, -0.5, 0.15, 0.5), (0.1, -0.75, 0.35, 0.6),
                     (0.9, 0.55, 0.1, 0.55), (-0.95, 0.5, 0.1, 0.5), (-0.1, 0.75, 0.3, 0.6), (0.2, 0.0, 0.95, 0.55)):
    light.append(blob(s, C + Vector((x, y, z)), seg=12, rings=6))
light = world_mesh(soften(join(light, "CottonCloud_Light"), 0.05, 0.12))
finish(pink, "Icing_Pink"); finish(light, "Marshmallow_Pink")
model(N, [pink, light])

# =========================== LICORICE CLOUD (r = 1: ~2.6 long x 1.7 tall), angry, two red ropes ==========
N = "Taffy_LicoriceCloud"; C = at(N, (0, 0, 0))
lumps = [blob(1.6, C), blob(1.1, C + Vector((0.7, 0, 0.2))), blob(1.1, C + Vector((-0.7, 0, -0.15)))]
rnd = random.Random(9)
for _ in range(9):                                     # extra knobbly lumps: rougher than the cotton cloud
    d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 1))).normalized()
    lumps.append(blob(rnd.uniform(0.45, 0.65), C + Vector((d.x * 1.05, d.y * 0.65, d.z * 0.65)), seg=10, rings=5))
dark = world_mesh(soften(join(lumps, "LicoriceCloud_Dark"), 0.05, 0.07, it=2))
finish(dark, "Goo_Licorice")
ropes = []
for ang, zoff in ((28, 0.05), (-28, -0.05)):
    a = math.radians(ang); L = 1.65
    axis = Vector((math.cos(a), 0, math.sin(a)))
    side = Vector((-math.sin(a), 0, math.cos(a)))
    for strand in (0, math.pi):                       # two strands twisted round each other
        pts = []
        for k in range(41):
            t = -L + 2 * L * k / 40
            tw = strand + t * 9.0
            pts.append(C + Vector((0, 0, zoff)) + axis * t + 0.07 * (math.cos(tw) * side + math.sin(tw) * Vector((0, 1, 0))))
        ropes.append(tube(pts, 0.085, segs=6))
red = world_mesh(join(ropes, "LicoriceCloud_Rope"))
finish(red, "Licorice_Red")
eyes, pupils = [], []
for sy in (-1, 1):                                     # an angry face on both long sides
    for sx in (-1, 1):
        eyes.append(blob((0.3, 0.12, 0.26), C + Vector((sx * 0.28, sy * 0.76, 0.3)), rot=(0, 0, 0), seg=10, rings=5))
        pupils.append(blob((0.14, 0.08, 0.14), C + Vector((sx * 0.25, sy * 0.81, 0.27)), seg=8, rings=4))
        bpy.ops.mesh.primitive_cube_add(size=1, location=C + Vector((sx * 0.29, sy * 0.8, 0.5)),
                                        rotation=(0, math.radians(-sx * 22), 0))
        bw = bpy.context.active_object; bw.scale = (0.38, 0.06, 0.07); _apply(bw); eyes.append(bw)
brows = [e for e in eyes if e.name.startswith("Cube")]
white = world_mesh(join([e for e in eyes if e.name.startswith("Sphere")], "LicoriceCloud_Eyes"))
redbrow = world_mesh(join(brows, "LicoriceCloud_Brows"))
pup = world_mesh(join(pupils, "LicoriceCloud_Pupils"))
finish(white, "Icing_White"); finish(redbrow, "Licorice_Red", smooth=False); finish(pup, "Licorice_Black")
model(N, [dark, red, white, redbrow, pup])

# =========================== PIXY STICK (8 tall incl. tips, 1.5 thick) ===========================
N = "Taffy_PixyStick"; C = at(N, (0, 0, 0))
H, R = 7.2, 0.75
segs, rings, pitch = 20, 36, 2.4
cols = ["Candy_PinkHot", "Candy_Yellow", "Candy_Blue"]
verts = []
for k in range(rings + 1):
    z = -H / 2 + H * k / rings
    for s in range(segs):
        th = 2 * math.pi * (s / segs + z / pitch)
        verts.append(C + Vector((R * math.cos(th), R * math.sin(th), z)))
faces = {c: [] for c in cols}
for k in range(rings):
    for s in range(segs):
        f = (k * segs + s, k * segs + (s + 1) % segs, (k + 1) * segs + (s + 1) % segs, (k + 1) * segs + s)
        faces[cols[(s * 3 // segs) % 3]].append(f)
stripes = []
for c in cols:
    me = bpy.data.meshes.new(c); me.from_pydata(verts, [], faces[c])
    o = bpy.data.objects.new("PixyStick_" + c.split("_")[1], me); sc.collection.objects.link(o)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(me); bm.free()
    finish(o, c); stripes.append(o)
glow = []
for s in (-1, 1):                                       # crimped paper end + a glowing ball at each tip
    bpy.ops.mesh.primitive_cone_add(vertices=segs, radius1=R, radius2=0.35, depth=0.4, location=C + Vector((0, 0, s * (H / 2 + 0.2))),
                                    rotation=(0 if s > 0 else math.pi, 0, 0))
    cone = bpy.context.active_object; _apply(cone); glow.append(cone)
    glow.append(blob(0.95, C + Vector((0, 0, s * (H / 2 + 0.5))), seg=14, rings=7))
tips = world_mesh(join(glow, "PixyStick_Glow"))
finish(tips, "Pixy_Glow")
model(N, stripes + [tips])

bpy.ops.wm.save_mainfile()
print("SAVED")

# ---- preview (not saved): side view like the game camera, two cotton clouds, a licorice cloud, a pixy stick + fish ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 900, 420
w = bpy.data.worlds.new("W"); w.use_nodes = True
bgn = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bgn.inputs[0].default_value = (0.72, 0.85, 1.0, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.0; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
glowm = bpy.data.materials["Pixy_Glow"]
nb = next(n for n in glowm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
nb.inputs["Emission Color"].default_value = (1, 0.97, 0.7, 1); nb.inputs["Emission Strength"].default_value = 3.0
for o in bpy.data.objects:
    if o.type == "MESH": o.hide_render = True
def place(name, loc, scale):
    src = bpy.data.objects[name]
    r = bpy.data.objects.new("Prev", None); sc.collection.objects.link(r); r.location = loc; r.scale = (scale,) * 3
    for c in src.children:
        d = c.copy(); sc.collection.objects.link(d); d.parent = r; d.matrix_parent_inverse = c.matrix_parent_inverse.copy(); d.hide_render = False
place("Taffy_CottonCloud", (-20, 0, 2), 6.0)
place("Taffy_LicoriceCloud", (0, 0, 6), 6.5)
place("Taffy_PixyStick", (16, 0, 3), 1.0)
place("Taffy_CottonCloud", (30, 0, 0), 5.0)
if "Candy_Fish" in bpy.data.objects:
    f = bpy.data.objects["Candy_Fish"]
    r = bpy.data.objects.new("PrevFish", None); sc.collection.objects.link(r); r.location = (-6, -2, 16); r.rotation_euler = (0, 0, math.radians(-90))
    for c in f.children:
        d = c.copy(); sc.collection.objects.link(d); d.parent = r; d.hide_render = False
cd = bpy.data.cameras.new("C"); cd.lens = 35; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (5, -62, 10); cam.rotation_euler = (math.radians(88), 0, 0)
sc.render.filepath = os.path.join(PREV, "taffy_course.png"); bpy.ops.render.render(write_still=True)
