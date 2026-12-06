# Builds Minigames/Marshmallow.blend: the Marshmallow Munch tractor (more Marshmallow models can join it later).
# blender -b [--factory-startup | Marshmallow.blend] --python build_tractor.py -- <palette.blend> <out.blend> <preview_dir>
# Blender X = Roblox -X, Blender -Y = Roblox -Z (front), Z up. 1 m = 1 stud.
# Layout follows the code's placeholder (Marshmallow.luau buildTractor): body 6 x 3.5 x 10 from 1.2 above the
# ground; cab + roof on the back of the body; rear wheels d5 at y +2.8, front wheels d3 at y -3.2, at x +-3.6.
import bpy, sys, os, math
from mathutils import Vector

palette, OUT, PREV = sys.argv[sys.argv.index("--") + 1:][:3]
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
NAME = "Marshmallow_Tractor"
old = bpy.data.objects.get(NAME)
if old:
    for o in list(old.children_recursive) + [old]: bpy.data.objects.remove(o, do_unlink=True)
if not bpy.data.filepath:   # fresh file: clear the factory scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

need = ["Candy_Red", "Icing_White", "Candy_Blue", "Licorice_Black", "Choc_Melt", "Choc_Milk", "Candy_Gold", "Candy_Yellow"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n in src.materials and n not in bpy.data.materials]
M = {n: bpy.data.materials[n] for n in need}
SPOT = Vector((0, 0, 0))
parts = {}

def put(o, part, matname, smooth=True):
    o.data.materials.clear(); o.data.materials.append(M[matname])
    for p in o.data.polygons: p.use_smooth = smooth
    parts.setdefault(part, []).append(o); return o

def _apply(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

def box(part, mat, size, loc, bevel=0.0, rot=(0, 0, 0), seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=Vector(loc) + SPOT, rotation=[math.radians(r) for r in rot])
    o = bpy.context.active_object; o.scale = size; _apply(o)
    if bevel:
        b = o.modifiers.new("B", "BEVEL"); b.width = bevel; b.segments = seg
        bpy.ops.object.modifier_apply(modifier="B")
    return put(o, part, mat, smooth=bool(bevel))

def cyl(part, mat, r, depth, loc, axis="Z", verts=16, bevel=0.0):
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=Vector(loc) + SPOT, rotation=rot)
    o = bpy.context.active_object; _apply(o)
    if bevel:
        b = o.modifiers.new("B", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = "ANGLE"
        bpy.ops.object.modifier_apply(modifier="B")
    put(o, part, mat)
    for p in o.data.polygons:
        if len(p.vertices) > 4: p.use_smooth = False
    return o

def blob(part, mat, size, loc, seg=12, rings=6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=0.5, location=Vector(loc) + SPOT)
    o = bpy.context.active_object; o.scale = size; _apply(o)
    return put(o, part, mat)

def wheel(x, y, d, width, ridges):
    r = d / 2; zc = r
    cyl("Tyre", "Choc_Melt", r - 0.12, width, (x, y, zc), axis="X", verts=24, bevel=0.12)
    for k in range(ridges):                                           # chocolate tread blocks
        a = 2 * math.pi * k / ridges
        box("Tyre", "Choc_Melt", (width - 0.1, 0.32 * d / 3, 0.22), (x, y + (r - 0.1) * math.sin(a), zc + (r - 0.1) * math.cos(a)),
            rot=(-math.degrees(a), 0, 0))
    out = 1 if x > 0 else -1
    cyl("White", "Icing_White", r * 0.5, 0.2, (x + out * (width / 2), y, zc), axis="X", verts=16)    # hub
    cyl("Red", "Candy_Red", r * 0.2, 0.3, (x + out * (width / 2 + 0.05), y, zc), axis="X", verts=10)
    for k in range(5):                                                # gold wheel nuts
        a = 2 * math.pi * k / 5
        cyl("Gold", "Candy_Gold", 0.09 * d / 3, 0.32, (x + out * (width / 2), y + r * 0.33 * math.sin(a), zc + r * 0.33 * math.cos(a)), axis="X", verts=6)

BODY_Z0, BODY_Z1 = 1.2, 4.7          # body: 6 x 3.5 x 10, y -5..5
# chassis + body
box("Dark", "Licorice_Black", (4.4, 10.0, 0.9), (0, 0, 1.55), bevel=0.1)
box("Red", "Candy_Red", (5.0, 5.9, 3.2), (0, -2.05, 3.1), bevel=0.55, seg=3)           # hood
box("Red", "Candy_Red", (6.0, 4.1, 2.9), (0, 2.95, 3.25), bevel=0.35, seg=3)           # rear body under the cab
box("White", "Icing_White", (0.8, 5.95, 0.08), (0, -2.05, 4.71), bevel=0.03)            # stripe on the hood
# chocolate-bar grille + gold bumper + headlights
box("Grille", "Choc_Milk", (3.8, 0.3, 2.5), (0, -5.0, 3.0), bevel=0.08)
for gx in (-1.2, 0, 1.2):
    for gz in (2.4, 3.6):
        box("Grille", "Choc_Milk", (1.0, 0.16, 1.0), (gx, -5.2, gz), bevel=0.12)
box("Gold", "Candy_Gold", (5.6, 0.5, 0.6), (0, -5.25, 1.6), bevel=0.2)
for x in (-1.95, 1.95):
    blob("Yellow", "Candy_Yellow", (0.7, 0.4, 0.7), (x, -5.05, 4.15))
# cab: white with blue windows, red roof
box("White", "Icing_White", (5.4, 3.8, 3.5), (0, 2.8, 6.45), bevel=0.15)
box("Blue", "Candy_Blue", (4.2, 0.1, 2.0), (0, 0.88, 6.9), bevel=0.05)                   # front window
box("Blue", "Candy_Blue", (4.2, 0.1, 2.0), (0, 4.72, 6.9), bevel=0.05)                   # back window
for x in (-2.72, 2.72):
    box("Blue", "Candy_Blue", (0.1, 2.6, 2.0), (x, 2.8, 6.9), bevel=0.05)
box("Red", "Candy_Red", (6.0, 4.4, 0.45), (0, 2.8, 8.42), bevel=0.18)
# exhaust (Roblox +X side = Blender -X), fenders, hitch
cyl("Dark", "Licorice_Black", 0.33, 3.2, (-1.6, -3.0, 6.2), verts=12)
cyl("Gold", "Candy_Gold", 0.42, 0.25, (-1.6, -3.0, 7.8), verts=12)
for x in (-3.6, 3.6):
    box("Red", "Candy_Red", (1.5, 4.4, 0.35), (x, 2.8, 5.25), bevel=0.15)                 # rear fenders
    box("Red", "Candy_Red", (1.2, 2.4, 0.3), (x, -3.2, 3.25), bevel=0.12)                 # front fenders
box("Dark", "Licorice_Black", (0.8, 0.9, 0.5), (0, 5.3, 1.5), bevel=0.1)                 # hitch
# wheels: big at the back, small at the front
for x in (-3.6, 3.6):
    wheel(x, 2.8, 5.0, 1.2, 16)
    wheel(x, -3.2, 3.0, 1.0, 12)

# ---- join per part, origin = ground under the body's centre, under an Empty ----
root = bpy.data.objects.new(NAME, None); sc.collection.objects.link(root); root.location = SPOT
sc.cursor.location = SPOT
tris = 0
for part, objs in parts.items():
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = "Tractor_" + part; o.data.name = o.name
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
    tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
print("MODEL", NAME, sorted(c.name for c in root.children), tris, "tris")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)

# ---- previews (not saved) ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 600, 450
w = bpy.data.worlds.new("W"); w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (0.75, 0.82, 0.92, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.0; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0)); g = bpy.context.active_object
gm = bpy.data.materials.new("G"); gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.45, 0.75, 0.45, 1)
g.data.materials.append(gm)
for o in bpy.data.objects:
    if o.type == "MESH" and o is not g and o.parent is not root: o.hide_render = True
cd = bpy.data.cameras.new("C"); cd.lens = 50; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
ctr = Vector((0, 0, 3.8))
for name, dvec in {"front_three_quarter": (0.8, -1, 0.45), "side": (1, 0, 0.12), "back_three_quarter": (-0.8, 1, 0.5)}.items():
    dv = Vector(dvec).normalized(); cam.location = ctr + dv * 26
    cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(PREV, "tractor_" + name + ".png"); bpy.ops.render.render(write_still=True)
