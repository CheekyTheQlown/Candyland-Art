# Builds Minigames/Jellybean.blend: crane, train engine, carriage, hook for Jellybean Crane Catch.
# blender -b --factory-startup --python build_jellybean.py -- <palette.blend> <out.blend> <preview_dir>
# Blender X = Roblox X (rail direction), Blender -Y = Roblox -Z (front), Z up. 1 m = 1 stud.
import bpy, bmesh, sys, os, math
from mathutils import Vector

palette, OUT, PREV = sys.argv[sys.argv.index("--") + 1:][:3]
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)

need = ["Candy_Red", "Icing_White", "Candy_Gold", "Candy_Blue", "Candy_Mint", "Licorice_Black", "Candy_Purple", "Candy_Yellow"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n in src.materials]
M = {n: bpy.data.materials[n] for n in need}

SPOTS = {"Jellybean_Crane": Vector((0, 0, 0)), "Jellybean_TrainEngine": Vector((30, 0, 0)),
         "Jellybean_TrainCarriage": Vector((42, 0, 0)), "Jellybean_CraneHook": Vector((52, 0, 0))}
groups = {}  # model -> part name -> [objects]
CUR = None

def put(o, part, matname, smooth=True):
    o.data.materials.clear(); o.data.materials.append(M[matname])
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    groups.setdefault(CUR, {}).setdefault(part, []).append(o)
    return o

def _apply(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

def box(part, mat, size, loc, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=Vector(loc) + SPOTS[CUR], rotation=[math.radians(r) for r in rot])
    o = bpy.context.active_object; o.scale = size; _apply(o)
    if bevel:
        b = o.modifiers.new("B", "BEVEL"); b.width = bevel; b.segments = 2
        bpy.ops.object.modifier_apply(modifier="B")
    return put(o, part, mat, smooth=bool(bevel))

def cyl(part, mat, r, depth, loc, axis="Z", verts=16):
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=Vector(loc) + SPOTS[CUR], rotation=rot)
    o = bpy.context.active_object; _apply(o)
    put(o, part, mat)
    for p in o.data.polygons:
        if len(p.vertices) > 4: p.use_smooth = False   # flat caps
    return o

def blob(part, mat, size, loc, rot=(0, 0, 0), seg=16, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=0.5, location=Vector(loc) + SPOTS[CUR],
                                         rotation=[math.radians(r) for r in rot])
    o = bpy.context.active_object; o.scale = size; _apply(o)
    return put(o, part, mat)

def ring(part, mat, major, minor, loc, axis="Y", seg=16, mseg=6):
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=seg, minor_segments=mseg,
                                     location=Vector(loc) + SPOTS[CUR], rotation=rot)
    o = bpy.context.active_object; _apply(o)
    return put(o, part, mat)

def rod(part, mat, a, b, t):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cube_add(size=1, location=(a + b) / 2 + SPOTS[CUR])
    o = bpy.context.active_object
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    o.scale = (t, t, d.length); _apply(o)
    return put(o, part, mat, smooth=False)

def striped_tube(parts, r, z0, z1, center, segs=20, step=0.5, pitch=6.0, frac=0.42):
    """Candy-cane tube: two meshes (stripe / base) split per face along a spiral."""
    rings = int(round((z1 - z0) / step))
    def ang(s, k): return 2 * math.pi * (s / segs + (z0 + (z1 - z0) * k / rings) / pitch)   # the grid twists
    vs = [(center[0] + r * math.cos(ang(s, k)), center[1] + r * math.sin(ang(s, k)),
           z0 + (z1 - z0) * k / rings) for k in range(rings + 1) for s in range(segs)]
    faces = [[], []]
    for k in range(rings):
        for s in range(segs):
            f = (k * segs + s, k * segs + (s + 1) % segs, (k + 1) * segs + (s + 1) % segs, (k + 1) * segs + s)
            faces[0 if (s % (segs // 2)) < frac * (segs // 2) else 1].append(f)   # two spiral stripes
    for (part, mat), fl in zip(parts, faces):
        me = bpy.data.meshes.new(part); me.from_pydata([Vector(v) + SPOTS[CUR] for v in vs], [], fl)
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(part, me); sc.collection.objects.link(o)
        put(o, part, mat)

# =========================== CRANE (south crane layout; north cranes = turned 180) ===========================
# origin: ground, on the arm's line (x = 0) and the tower's line (y = 0). Arm at height 14 runs y -37..+13
# (-Y = front = out over the rails). Tower at x = +5, cab (5 x 5 x 4, players stand on its roof) at x = +9.
CUR = "Jellybean_Crane"
ARM_Y0, ARM_Y1, ARM_Z, AW, AH = -37.0, 13.0, 14.0, 1.6, 1.4
TX, CX = 5.0, 9.0
striped_tube([("Red", "Candy_Red"), ("White", "Icing_White")], 1.05, 0.4, 12.9, (TX, 0))
box("Gold", "Candy_Gold", (2.8, 2.8, 0.4), (TX, 0, 0.2), bevel=0.1)                   # foot
cyl("Gold", "Candy_Gold", 1.35, 0.4, (TX, 0, 13.1), verts=20)                         # turntable
box("Gold", "Candy_Gold", (TX + 1.8, 2.4, 0.35), ((TX - 0.6) / 2 + 0.3, 0, 13.12), bevel=0.08)  # deck under the arm
# arm: gold truss, 4 chords + zigzag on every face
hx, hz = AW / 2 - 0.09, AH / 2 - 0.09
corners = [(-hx, -hz), (hx, -hz), (hx, hz), (-hx, hz)]
for cx_, cz_ in corners:
    rod("Gold", "Candy_Gold", (cx_, ARM_Y0, ARM_Z + cz_), (cx_, ARM_Y1, ARM_Z + cz_), 0.2)
bays = 30; bay = (ARM_Y1 - ARM_Y0) / bays
for i in range(4):
    (ax, az), (bx, bz) = corners[i], corners[(i + 1) % 4]
    for k in range(bays):
        y0 = ARM_Y0 + k * bay; y1 = y0 + bay
        p, q = ((ax, az), (bx, bz)) if k % 2 == 0 else ((bx, bz), (ax, az))
        rod("Gold", "Candy_Gold", (p[0], y0, ARM_Z + p[1]), (q[0], y1, ARM_Z + q[1]), 0.12)
for y in (ARM_Y0, ARM_Y1):
    box("Red", "Candy_Red", (AW + 0.1, 0.3, AH + 0.1), (0, y, ARM_Z), bevel=0.06)       # end caps
# A-frame over the tower line + tie rods to both ends of the arm
TOP = Vector((0, 0, 17.6))
for sx in (-hx, hx):
    rod("Gold", "Candy_Gold", (sx, -1.2, ARM_Z + hz), TOP, 0.2)
    rod("Gold", "Candy_Gold", (sx, 1.2, ARM_Z + hz), TOP, 0.2)
blob("Red", "Candy_Red", (0.7, 0.7, 0.7), TOP)                                         # gumball on top
for y in (ARM_Y0 + 6, ARM_Y1 - 2):
    rod("Gold", "Candy_Gold", TOP, (0, y, ARM_Z + hz), 0.1)
# cab: white walls, blue windows, mint roof (flat top at z = 4 to stand on)
box("White", "Icing_White", (5, 5, 3.6), (CX, 0, 1.8), bevel=0.15)
box("Mint", "Candy_Mint", (5.2, 5.2, 0.4), (CX, 0, 3.8), bevel=0.12)
box("Mint", "Candy_Mint", (5.15, 5.15, 0.3), (CX, 0, 0.15), bevel=0.08)
box("Blue", "Candy_Blue", (3.4, 0.1, 1.5), (CX, -2.5, 2.3), bevel=0.04)               # front window (to the rails)
for sx in (-1, 1):
    box("Blue", "Candy_Blue", (0.1, 3.4, 1.5), (CX + sx * 2.5, 0, 2.3), bevel=0.04)
box("Red", "Candy_Red", (1.4, 0.1, 2.4), (CX, 2.5, 1.5), bevel=0.04)                  # back door

# =========================== TRAIN ENGINE (front = +X; code turns it) ===========================
CUR = "Jellybean_TrainEngine"
for x in (-2.5, 0.0, 2.5):
    for y in (-1.6, 1.6):
        cyl("Red", "Candy_Red", 0.55, 0.3, (x, y, 0.55), axis="Y", verts=16)
        cyl("Gold", "Candy_Gold", 0.22, 0.38, (x, y, 0.55), axis="Y", verts=8)
box("Dark", "Licorice_Black", (7.6, 3.8, 0.45), (-0.15, 0, 0.95), bevel=0.08)
cyl("Red", "Candy_Red", 1.35, 4.2, (1.2, 0, 2.5), axis="X", verts=20)                 # boiler
for x in (0.2, 1.3, 2.4):
    cyl("White", "Icing_White", 1.4, 0.32, (x, 0, 2.5), axis="X", verts=20)            # peppermint bands
cyl("White", "Icing_White", 1.25, 0.2, (3.38, 0, 2.5), axis="X", verts=20)            # face plate
for y in (-0.45, 0.45):
    blob("Dark", "Licorice_Black", (0.12, 0.32, 0.42), (3.5, y, 2.75), seg=10, rings=6)  # eyes
blob("Red", "Candy_Red", (0.1, 0.5, 0.18), (3.5, 0, 2.05), seg=10, rings=5)           # smile
cyl("Dark", "Licorice_Black", 0.38, 0.9, (2.5, 0, 4.0), verts=12)                     # chimney
cyl("Gold", "Candy_Gold", 0.5, 0.14, (2.5, 0, 4.45), verts=12)
blob("Purple", "Candy_Purple", (1.0, 1.0, 1.0), (2.5, 0, 4.5), seg=14, rings=7)       # gumdrop on the chimney
blob("Gold", "Candy_Gold", (0.9, 0.9, 0.75), (0.9, 0, 3.8), seg=12, rings=6)          # steam dome
blob("Yellow", "Candy_Yellow", (0.45, 0.45, 0.45), (3.25, 0, 3.9), seg=10, rings=5)   # lamp
box("Gold", "Candy_Gold", (0.45, 3.0, 0.7), (3.58, 0, 0.55), bevel=0.1, rot=(0, -25, 0))  # cowcatcher
box("White", "Icing_White", (3.0, 3.8, 3.05), (-2.4, 0, 2.7), bevel=0.12)             # cab
for y in (-1.92, 1.92):
    box("Blue", "Candy_Blue", (1.5, 0.08, 1.0), (-2.4, y, 3.2), bevel=0.03)
box("Mint", "Candy_Mint", (3.3, 4.8, 0.4), (-2.35, 0, 4.4), bevel=0.14)                # roof

# =========================== CARRIAGE: a giant jelly bean on a licorice flatbed ===========================
# The bean (Carriage_Bean_Tint) is white: the game paints it a jelly-bean color (or pop rocks purple).
CUR = "Jellybean_TrainCarriage"
for x in (-2.2, 2.2):
    for y in (-1.6, 1.6):
        cyl("Red", "Candy_Red", 0.45, 0.28, (x, y, 0.45), axis="Y", verts=14)
        cyl("Gold", "Candy_Gold", 0.18, 0.34, (x, y, 0.45), axis="Y", verts=8)
box("Dark", "Licorice_Black", (6.4, 3.8, 0.38), (0, 0, 0.84), bevel=0.08)
for sx in (-1, 1):
    box("Dark", "Licorice_Black", (0.35, 0.6, 0.25), (sx * 3.32, 0, 0.8), bevel=0.05)  # couplers
bean = blob("Bean_Tint", "Icing_White", (6.3, 4.5, 2.6), (0, 0, 2.25), seg=24, rings=12)
for v in bean.data.vertices:
    v.co.z += 0.05 * v.co.x * v.co.x            # a little jelly-bean curve
for y in (-1, 1):
    blob("Shine", "Icing_White", (1.7, 0.2, 0.4), (-1.0, y * 1.52, 3.2), rot=(y * 42, 0, 0), seg=10, rings=5)
ring("Gold", "Candy_Gold", 0.3, 0.08, (0, 0, 3.62), axis="Y")                          # grab loop on the roof

# =========================== HOOK (moved by code; tinted per player) ===========================
CUR = "Jellybean_CraneHook"
box("Body_Tint", "Icing_White", (2.8, 2.8, 0.7), (0, 0, 0.8), bevel=0.25)
cyl("Gold", "Candy_Gold", 0.28, 0.12, (0, 0, 1.14), verts=10)
for x in (-1, 1):
    for y in (-1, 1):
        cyl("Gold", "Candy_Gold", 0.14, 0.5, (x * 1.0, y * 1.0, 0.3), verts=8)
        blob("Gold", "Candy_Gold", (0.36, 0.36, 0.3), (x * 1.0, y * 1.0, 0.15), seg=8, rings=4)

# ---- join each part, origins at the model's spot, under an Empty ----
PREFIX = {"Jellybean_Crane": "Crane", "Jellybean_TrainEngine": "TrainEngine", "Jellybean_TrainCarriage": "TrainCarriage",
          "Jellybean_CraneHook": "CraneHook"}
for model, parts in groups.items():
    root = bpy.data.objects.new(model, None); sc.collection.objects.link(root); root.location = SPOTS[model]
    sc.cursor.location = SPOTS[model]
    for part, objs in parts.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1: bpy.ops.object.join()
        o = bpy.context.active_object; o.name = PREFIX[model] + "_" + part; o.data.name = o.name
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
        bpy.context.view_layer.update()
        mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
    print("MODEL", model, sorted(c.name for c in root.children),
          sum(len(p.vertices) - 2 for c in root.children for p in c.data.polygons), "tris")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)

# ---- preview renders (not saved): crane, and a train (engine + 3 painted carriages) ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 900, 600
w = bpy.data.worlds.new("W"); w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (0.75, 0.82, 0.92, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.0; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); g = bpy.context.active_object
gm = bpy.data.materials.new("G"); gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.35, 0.7, 0.55, 1)
g.data.materials.append(gm)
# a train for the picture: engine at x=30 (front +X), carriages behind it, painted like the game would
car = bpy.data.objects["Jellybean_TrainCarriage"]
def paint(o, rgb):
    m = bpy.data.materials.new("P"); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = 0.25
    o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
for i, rgb in enumerate([(1.0, 0.05, 0.12), (0.1, 0.6, 1.0), (0.55, 0.12, 1.0)]):
    root = bpy.data.objects.new("PrevCar", None); sc.collection.objects.link(root)
    root.location = (30 - 4 - 3.5 - 1 - i * 8, 0, 0)
    for c in car.children:
        d = c.copy(); d.data = c.data; sc.collection.objects.link(d)
        d.parent = root; d.matrix_parent_inverse = c.matrix_parent_inverse.copy()
        if c.name.endswith("_Tint"): paint(d, rgb)
car.hide_render = True
for c in car.children: c.hide_render = True
hook = bpy.data.objects["Jellybean_CraneHook"]
cd = bpy.data.cameras.new("C"); cd.lens = 50; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
def shoot(name, ctr, dvec, dist, hide):
    for o in bpy.data.objects:
        if o.type == "MESH" and o is not g:
            top = o.parent if o.parent else o
            o.hide_render = any(top.name.startswith(h) for h in hide) or (top is car)
    dv = Vector(dvec).normalized(); cam.location = Vector(ctr) + dv * dist
    cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(PREV, name + ".png"); bpy.ops.render.render(write_still=True)
shoot("crane", (4, -12, 8), (1.0, -0.7, 0.45), 58, ["Jellybean_Train", "PrevCar"])
shoot("train", (18, 0, 2.2), (0.55, -1, 0.35), 34, ["Jellybean_Crane"])
shoot("engine", (30, 0, 2.4), (0.9, -0.8, 0.35), 15, ["Jellybean_Crane", "PrevCar"])
hook.location = (14, -10, 9)   # hook over a carriage, just for the picture
shoot("hook", (14, -10, 9), (0.6, -1, 0.5), 9, ["Jellybean_Train", "PrevCar"])
