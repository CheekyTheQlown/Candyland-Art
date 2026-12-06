# Adds the Jelly Donut Roulette factory machines to Minigames/Donut.blend (decoration round the hall walls):
# Donut_Oven (14 x 11 x 8), Donut_Fryer (40 long x 8 deep x 4, hood at 13-15), Donut_Conveyor (44 long x 5 deep,
# belt top ~4.5, glaze tank 6 x 5 x 6 above it with the glaze fall), Donut_Mixer (bowl 10 across, ~14 tall).
# blender -b Donut.blend --python build_machines.py -- <palette.blend> <preview_dir>
# Every machine: front (the side facing the middle of the hall) = Blender -Y (Roblox -Z); long ones run along X.
# Origin = floor under the middle. Glowing parts use materials with roblox_material = Neon (look file).
import bpy, bmesh, sys, os, math
from mathutils import Vector

palette, PREV = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
SPOTS = {"Donut_Oven": Vector((40, 0, 0)), "Donut_Fryer": Vector((40, 40, 0)), "Donut_Conveyor": Vector((40, 80, 0)),
         "Donut_Mixer": Vector((80, 0, 0))}
for n in SPOTS:
    old = bpy.data.objects.get(n)
    if old:
        for o in list(old.children_recursive) + [old]: bpy.data.objects.remove(o, do_unlink=True)
need = ["Candy_Gold", "Metal_Lilac", "Candy_PinkHot", "Candy_Pink", "Icing_Pink", "Icing_White", "Licorice_Black", "Candy_Orange",
        "Candy_Butter", "Dough", "Candy_Mint", "Candy_Yellow", "Marshmallow_White"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n not in bpy.data.materials]
M = {n: bpy.data.materials[n] for n in need}
def neon(name, base, transp=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = M[base].copy(); m.name = name
    m["roblox_material"] = "Neon"
    if transp: m["roblox_transparency"] = transp
    M[name] = m
neon("Oven_Glow", "Candy_Orange"); neon("Fryer_Oil", "Candy_Gold"); neon("Glaze_Fall", "Icing_Pink", 0.2)

def applied(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o
def bevel(o, w, seg=3):
    b = o.modifiers.new("B", "BEVEL"); b.width = w; b.segments = seg; b.limit_method = "ANGLE"
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="B"); return o
def cube(size, loc, bev=0.0, seg=3, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=[math.radians(r) for r in rot])
    o = bpy.context.active_object; o.scale = size; applied(o)
    return bevel(o, bev, seg) if bev else o
def cyl(r, depth, loc, verts=24, rot=(0, 0, 0), bev=0.0, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=[math.radians(x) for x in rot])
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc, rotation=[math.radians(x) for x in rot])
    o = applied(bpy.context.active_object)
    return bevel(o, bev, 2) if bev else o
def blob(size, loc, seg=12, rings=6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=0.5, location=loc)
    o = bpy.context.active_object; o.scale = (size,) * 3 if isinstance(size, (int, float)) else size; return applied(o)
def torus(R, r, loc, maj=16, mnr=8, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=maj, minor_segments=mnr, location=loc,
                                     rotation=[math.radians(x) for x in rot])
    return applied(bpy.context.active_object)
def tube(points, r, segs=8):
    vs, fs, prev = [], [], None
    for k, p in enumerate(points):
        t = (points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)]).normalized()
        a = (t.cross(Vector((0, 0, 1))) if abs(t.z) < 0.9 else t.cross(Vector((1, 0, 0)))) if prev is None else prev - t * prev.dot(t)
        a.normalize(); prev = a; b = t.cross(a)
        for s in range(segs):
            th = 2 * math.pi * s / segs; vs.append(p + r * (math.cos(th) * a + math.sin(th) * b))
    for k in range(len(points) - 1):
        for s in range(segs):
            fs.append((k * segs + s, k * segs + (s + 1) % segs, (k + 1) * segs + (s + 1) % segs, (k + 1) * segs + s))
    me = bpy.data.meshes.new("T"); me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new("T", me); sc.collection.objects.link(o); return o
def drips(x0, x1, y, z, n, size=0.6):          # icing drips hanging along a top front edge
    out = [cube((x1 - x0, size * 0.7, size * 0.6), ((x0 + x1) / 2, y, z), bev=size * 0.28, seg=2)]
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n; L = size * (0.9 + 0.8 * ((i * 5) % 3) / 2)
        out.append(blob((size * 0.7, size * 0.7, L + size * 0.5), (x, y, z - L / 2), seg=10, rings=6))
    return out
def donut(c, size=2.4):                          # a small decoration donut lying flat (dough + pink glaze top)
    R, r = size * 0.3, size * 0.18
    d = torus(R, r, c, maj=14, mnr=7)
    g = torus(R, r + 0.04, c + Vector((0, 0, 0.02)), maj=14, mnr=7)
    bm = bmesh.new(); bm.from_mesh(g.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=c + Vector((0, 0, r * 0.25)), plane_no=(0, 0, 1), clear_inner=True)
    bm.to_mesh(g.data); bm.free()
    return d, g

def build(name, groups):
    S = SPOTS[name]; objs = []
    part = name.split("_", 1)[1]
    for pname, (mat, items) in groups.items():
        items = [o for o in items if o]
        if not items: continue
        bpy.ops.object.select_all(action="DESELECT")
        for o in items: o.select_set(True)
        bpy.context.view_layer.objects.active = items[0]
        if len(items) > 1: bpy.ops.object.join()
        o = bpy.context.active_object; o.name = o.data.name = part + "_" + pname
        o.data.materials.clear(); o.data.materials.append(M[mat])
        for p in o.data.polygons: p.use_smooth = True
        for v in o.data.vertices: v.co += S                 # built round the world origin, moved to its spot
        objs.append(o)
    bpy.context.view_layer.update()
    minz = min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices)
    sc.cursor.location = S
    root = bpy.data.objects.new(name, None); sc.collection.objects.link(root); root.location = S
    for o in objs:
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); bpy.context.view_layer.update()
        mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
    print("MODEL", name, [o.name for o in objs], sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons), "tris; lowest z", round(minz, 3))

# =========================== OVEN 14 x 11 x 8 ===========================
W, H, D = 14, 11, 8
body = [cube((W, D, H - 0.6), (0, 0, 0.6 + (H - 0.6) / 2), bev=1.0)]
feet = [cyl(0.55, 0.6, (sx * (W / 2 - 1.3), sy * (D / 2 - 1.2), 0.3), verts=12) for sx in (-1, 1) for sy in (-1, 1)]
frame = [cube((10.4, 0.5, 5.4), (0, -D / 2 - 0.05, 6), bev=0.6)]
glow = [cube((9, 0.3, 4), (0, -D / 2 - 0.25, 6), bev=0.4)]
handle = [tube([Vector((-3.5, -D / 2 - 0.15, 8.8)), Vector((-3.4, -D / 2 - 0.6, 8.8)), Vector((3.4, -D / 2 - 0.6, 8.8)), Vector((3.5, -D / 2 - 0.15, 8.8))], 0.3, 10)]
dials = [cyl(0.55, 0.4, (x, -D / 2 - 0.1, 2.6), verts=16, rot=(90, 0, 0), bev=0.1) for x in (-4.5, -3, 4.5)]
knobs = [cube((0.18, 0.2, 0.7), (x, -D / 2 - 0.35, 2.75)) for x in (-4.5, -3, 4.5)]
pipe = [cyl(1.0, 4.0, (3, 2, H + 2.0), verts=16), torus(1.0, 0.3, Vector((3, 2, H + 4.0)), maj=16, mnr=6)]
icing = drips(-W / 2 + 0.8, W / 2 - 0.8, -D / 2 + 0.1, H - 0.4, 9)
icing += [cube((W - 1.4, D - 1.4, 0.5), (0, 0, H - 0.15), bev=0.24, seg=2)]           # frosting on the lid
build("Donut_Oven", {"Body": ("Metal_Lilac", body + feet + pipe[:1]), "Trim": ("Candy_PinkHot", frame + pipe[1:]),
                     "Window": ("Oven_Glow", glow), "Handle": ("Licorice_Black", handle + knobs),
                     "Dials": ("Candy_Mint", dials), "Icing": ("Icing_Pink", icing)})

# =========================== FRYER 40 x 8 x 4 + hood ===========================
L, D, H = 40, 8, 4
vat = [cube((L, D, H), (0, 0, H / 2), bev=0.8)]
rim = [cube((L + 0.6, D + 0.6, 0.6), (0, 0, H - 0.1), bev=0.28, seg=2)]
oil = [cube((L - 1.2, D - 1.2, 0.3), (0, 0, H + 0.05))]
bubbles = [blob(0.5 + 0.2 * (i % 3), Vector((-17 + i * 3.1, (-1.8 if i % 2 else 2.0), H + 0.2)), seg=8, rings=4) for i in range(12)]
dough, glaze = [], []
for k, x in enumerate(range(-16, 17, 5)):
    d, g = donut(Vector((x, (k % 2) * 3 - 1.5, H + 0.35))); dough.append(d); glaze.append(g)
# a candy-striped hood held by two posts at the back
hood_p, hood_w = [], []
n = 14
for i in range(n):
    x0 = -21 + 42 * i / n
    (hood_p if i % 2 == 0 else hood_w).append(cube((42 / n, 9, 2), (x0 + 21 / n, 0, 14), bev=0.25, seg=1))
posts = [cyl(0.5, 10, (x, 3.5, 9), verts=12) for x in (-19, 19)]
scallops = [blob((42 / n * 0.95, 0.9, 1.1), (-21 + 42 * (i + 0.5) / n, -4.5, 13.0), seg=8, rings=4) for i in range(n)]
build("Donut_Fryer", {"Body": ("Metal_Lilac", vat + posts), "Rim": ("Candy_PinkHot", rim), "Oil": ("Fryer_Oil", oil + bubbles),
                      "Dough": ("Dough", dough), "Glaze": ("Icing_Pink", glaze),
                      "HoodPink": ("Candy_PinkHot", hood_p + scallops[0::2]), "HoodWhite": ("Icing_White", hood_w + scallops[1::2])})

# =========================== CONVEYOR 44 x 5, glaze tank above ===========================
L, D, BZ = 44, 5, 4.0
belt = [cube((L, D - 0.6, 0.6), (0, 0, BZ + 0.2), bev=0.25, seg=2)]
ends = [cyl(0.75, D - 0.4, (sx * L / 2, 0, BZ), verts=16, rot=(90, 0, 0)) for sx in (-1, 1)]
rails = [cube((L, 0.4, 1.0), (0, sy * (D / 2 - 0.1), BZ + 0.1), bev=0.15, seg=2) for sy in (-1, 1)]
legs = [cube((0.6, 0.6, BZ - 0.3), (x, sy * 2, (BZ - 0.3) / 2), bev=0.12, seg=1) for x in (-20, -10, 0, 10, 20) for sy in (-1, 1)]
dough, glaze = [], []
for x in range(-18, 19, 6):
    if abs(x) < 3: continue                                  # under the glaze fall
    d, g = donut(Vector((x, 0, BZ + 0.85))); dough.append(d); glaze.append(g)
# glaze tank over the middle, on a bracket from the back
tank = [cyl(3.0, 5.0, (0, 0, 13), verts=24, bev=0.6)]
band = [torus(3.0, 0.35, Vector((0, 0, 13 + 0.6)), maj=24, mnr=6), torus(3.0, 0.35, Vector((0, 0, 13 - 1.2)), maj=24, mnr=6)]
nozzle = [cyl(1.2, 1.5, (0, 0, 13 - 3.1), verts=16, r2=0.6)]
lid = [cyl(2.6, 0.5, (0, 0, 15.75), verts=24, bev=0.2), blob(1.0, (0, 0, 16.3), seg=12, rings=6)]
bracket = [cube((0.8, 0.8, 15.5 - BZ), (sx * 1.6, D / 2 + 0.6, BZ + (15.5 - BZ) / 2), bev=0.15, seg=1) for sx in (-1, 1)]
bracket += [cube((4.0, 3.5, 0.8), (0, D / 2 - 1.0, 15.1), bev=0.15, seg=1)]
# glaze fall: a wavy ribbon from the nozzle down onto the belt
vs, fs = [], []
rows, cols = 10, 6
for i in range(rows + 1):
    z = 9.3 - (9.3 - (BZ + 0.5)) * i / rows; w = 1.0 + 1.0 * i / rows
    for j in range(cols + 1):
        x = -w + 2 * w * j / cols
        vs.append(Vector((x, 0.15 * math.sin(i * 1.3 + j * 0.9), z)))
for i in range(rows):
    for j in range(cols):
        fs.append((i * (cols + 1) + j, i * (cols + 1) + j + 1, (i + 1) * (cols + 1) + j + 1, (i + 1) * (cols + 1) + j))
me = bpy.data.meshes.new("Fall"); me.from_pydata(vs, [], fs); fall = bpy.data.objects.new("Fall", me); sc.collection.objects.link(fall)
sol = fall.modifiers.new("S", "SOLIDIFY"); sol.thickness = 0.3; sol.offset = 0
bpy.ops.object.select_all(action="DESELECT"); fall.select_set(True); bpy.context.view_layer.objects.active = fall
bpy.ops.object.modifier_apply(modifier="S")
puddle = [cyl(2.2, 0.15, (0, 0, BZ + 0.58), verts=20)]
build("Donut_Conveyor", {"Belt": ("Licorice_Black", belt), "Metal": ("Metal_Lilac", ends + rails + legs + bracket + nozzle),
                         "Dough": ("Dough", dough), "Glaze": ("Icing_Pink", glaze), "Tank": ("Candy_PinkHot", tank + lid),
                         "Bands": ("Icing_White", band), "GlazeFall": ("Glaze_Fall", [fall] + puddle)})

# =========================== MIXER: bowl 10 across, ~14 tall ===========================
bowl = [cyl(5.0, 6.0, (0, 0, 3.6), verts=32, r2=4.2, rot=(180, 0, 0), bev=0.7)]       # wider at the top
foot = [cyl(3.4, 0.6, (0, 0, 0.3), verts=32, bev=0.2)]
lip = [torus(5.0, 0.35, Vector((0, 0, 6.6)), maj=32, mnr=6)]
batter = [cyl(4.75, 0.3, (0, 0, 6.1), verts=32)]
batter += [blob((1.6, 1.6, 0.7), (x, y, 6.3), seg=12, rings=6) for (x, y) in ((1.2, 0.8), (-1.5, -0.6), (0.3, -1.8), (-0.6, 1.7))]
post = [cube((2, 2, 14), (0, 6, 7), bev=0.6), cube((3.2, 3.2, 0.8), (0, 6, 0.4), bev=0.3, seg=2)]
arm = [cube((2, 9.5, 2), (0, 1.8, 14.0), bev=0.6)]
head = [cyl(1.3, 1.4, (0, -1.6, 12.6), verts=20, bev=0.2)]
shaft = [cyl(0.3, 3.0, (0, -1.6, 10.6), verts=10)]
whisk = []
for a in (0, 45, 90, 135):                       # a balloon whisk: four loops round the shaft
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    pts = []
    for k in range(17):
        t = math.pi * k / 16
        rr = 1.4 * math.sin(t)
        pts.append(Vector((rr * c, -1.6 + rr * s_, 9.6 - 3.6 * (1 - math.cos(t)) / 2)))
    whisk.append(tube(pts, 0.12, 6))
dial = [cyl(0.7, 0.4, (0, 6 - 1.05, 9.5), verts=16, rot=(90, 0, 0), bev=0.1)]
icing = drips(-0.8, 0.8, 6 - 1.0, 13.3, 2, size=0.5)
build("Donut_Mixer", {"Bowl": ("Metal_Lilac", bowl + foot + shaft + whisk), "Rim": ("Icing_White", lip),
                      "Batter": ("Candy_Butter", batter), "Stand": ("Candy_PinkHot", post + arm + head),
                      "Dial": ("Candy_Mint", dial), "Icing": ("Icing_Pink", icing)})

bpy.ops.wm.save_mainfile(); print("SAVED")

# ---- preview (not saved): the four machines side by side ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1200, 700
w = bpy.data.worlds.new("W"); w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.98, 0.92, 0.95, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.5; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
for n_, col, st in (("Oven_Glow", (1, 0.45, 0.1, 1), 4), ("Fryer_Oil", (1, 0.75, 0.25, 1), 1.5), ("Glaze_Fall", (1, 0.55, 0.75, 1), 1.5)):
    nb = next(n for n in M[n_].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    nb.inputs["Emission Color"].default_value = col; nb.inputs["Emission Strength"].default_value = st
for o in bpy.data.objects:
    if o.type == "MESH": o.hide_render = not (o.parent and o.parent.name in SPOTS)
lay = {"Donut_Oven": (-34, 0), "Donut_Mixer": (-14, 0), "Donut_Fryer": (12, 14), "Donut_Conveyor": (12, -10)}
for n_, (x, y) in lay.items():
    bpy.data.objects[n_].location = Vector((x, y, 0))
cd = bpy.data.cameras.new("C"); cd.lens = 35; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
ctr = Vector((-6, 2, 4)); dv = Vector((0.15, -1, 0.6)).normalized(); cam.location = ctr + dv * 78
cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(PREV, "machines.png"); bpy.ops.render.render(write_still=True)
