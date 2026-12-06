# Board/TaffyTower.blend: the board's Taffy Tower landmark tile, updated for Taffy Tower Fling (2026-12-06).
# Starts from the original Board/TaffyTower.fbx (2026-11-27, no .blend existed): removes the taffy-pull hook
# machine (gold post, arms, lilac sling, pink hose), the twisted rope ring and the old pointed tower; adds the
# minigame's tower (tower_lib.py, 1/20 scale, small door) and a mini slingshot with a candy fish in its band.
# The mini models are copies of the minigame models in Minigames/Taffy.blend, scaled down and lightened.
# blender -b --factory-startup --python build_tile.py -- <TaffyTower.fbx> <Taffy.blend> <out.blend> <preview_dir> <palette.blend>
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

FBX, TAFFY, OUT, PREV, PALETTE = sys.argv[sys.argv.index("--") + 1:][:5]
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=FBX); bpy.context.view_layer.update()
for o in [o for o in bpy.data.objects if o.type != "MESH"]: bpy.data.objects.remove(o, do_unlink=True)

def sel(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

orig = list(bpy.data.objects)
for o in orig:
    o.parent = None
    sel([o]); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.separate(type="LOOSE"); bpy.ops.object.mode_set(mode="OBJECT")

def box(o):
    vs = [v.co for v in o.data.vertices]
    a = Vector([min(v[i] for v in vs) for i in range(3)]); b = Vector([max(v[i] for v in vs) for i in range(3)])
    return (a + b) / 2, b - a

HOOK = Vector((-1.22, 1.18)); TOWER = Vector((1.22, 1.22))
GROUND = min(v.co.z for o in bpy.data.objects for v in o.data.vertices)
removed = []
for o in list(bpy.data.objects):
    c, s = box(o); m = o.data.materials[0].name
    near_hook = (c.xy - HOOK).length < 0.75 and m in ("Candy_Gold", "Candy_Lilac")
    hose = m == "Taffy_Pink" and abs(c.x + 0.09) < 0.05 and abs(c.y - 1.27) < 0.05
    ring = m in ("Taffy_Pink", "Icing_White") and c.xy.length < 0.05 and s.x > 1.5 and s.z < 0.3
    tower = (c.xy - TOWER).length < 0.95          # the old pointed tower, its mint base / balcony, rail, windows, door
    if near_hook or hose or ring or tower:
        removed.append((m, [round(x, 2) for x in c])); bpy.data.objects.remove(o, do_unlink=True)
print("REMOVED", len(removed), removed)
pad = next(o for o in bpy.data.objects if o.data.materials[0].name == "Candy_Mint" and (box(o)[0].xy - HOOK).length < 0.1)
PAD_TOP = box(pad)[0].z + box(pad)[1].z / 2

# ---- the minigame models, copied in small ----
with bpy.data.libraries.load(TAFFY, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n in ("Taffy_Slingshot", "Candy_Fish")
                   or n.startswith(("Slingshot_", "Fish_"))]
lib = {o.name: o for o in dst.objects}
def place(rootname, prefix, scale, at, rot_z=0.0, ratio=1.0):
    root = lib[rootname]
    out = []
    for n, o in lib.items():
        if not n.startswith(prefix): continue
        sc.collection.objects.link(o)
        mw = root.matrix_world.inverted() @ o.matrix_world if o.parent == root else o.matrix_world.copy()
        o.parent = None
        o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Scale(scale, 4) @ mw
        sel([o]); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if ratio < 1 and len(o.data.polygons) > 60 and "Ribbon" not in n:
            d = o.modifiers.new("D", "DECIMATE"); d.ratio = ratio; bpy.ops.object.modifier_apply(modifier="D")
        out.append(o)
    return out

SL = 0.16                                           # slingshot 10.8 tall -> ~1.7, like the old hook machine
sling = place("Taffy_Slingshot", "Slingshot_", SL, Vector((HOOK.x, HOOK.y, PAD_TOP)), ratio=1.0)
TIP_Z = PAD_TOP + 10 * SL; TIP_X = 3.2 * SL
FS = 0.2                                            # fish ~1 long, sitting in the band, nose to the front (-Y)
fish = place("Candy_Fish", "Fish_", FS, Vector((HOOK.x, HOOK.y + 0.05, TIP_Z - 0.933 * FS)), ratio=0.35)
# the new tower (the minigame's design at 1/20 scale, door facing the tile centre)
exec(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('--python') + 1])), 'tower_lib.py')).read())
parts = make_tower(Vector((TOWER.x, TOWER.y, GROUND)), 0.05, segs=24, rings=16, drips=12, rim=10, door_dir=(-1, -1))
for mname, objs in parts.items():
    mat = bpy.data.materials.get(mname)
    if mat is None:
        with bpy.data.libraries.load(PALETTE, link=False) as (src2, dst2): dst2.materials = [mname]
        mat = bpy.data.materials[mname]
    for o in objs: o.data.materials.clear(); o.data.materials.append(mat)

# the rubber band: pink taffy from one tip, round the back of the fish, to the other tip
def tube(points, r, segs=8):
    vs, fs = [], []
    prev = None
    for k, p in enumerate(points):
        t = (points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)]).normalized()
        a = (t.cross(Vector((0, 0, 1))) if prev is None else prev - t * prev.dot(t)).normalized(); prev = a
        b = t.cross(a)
        for s in range(segs):
            th = 2 * math.pi * s / segs
            vs.append(p + r * (math.cos(th) * a + math.sin(th) * b))
    for k in range(len(points) - 1):
        for s in range(segs):
            fs.append((k * segs + s, k * segs + (s + 1) % segs, (k + 1) * segs + (s + 1) % segs, (k + 1) * segs + s))
    me = bpy.data.meshes.new("Band"); me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new("Band", me); sc.collection.objects.link(o); return o
L = Vector((HOOK.x + TIP_X, HOOK.y, TIP_Z)); R = Vector((HOOK.x - TIP_X, HOOK.y, TIP_Z)); back = Vector((HOOK.x, HOOK.y + 0.55, TIP_Z))
pts = [(1 - t) ** 2 * L + 2 * (1 - t) * t * back + t * t * R for t in (i / 16 for i in range(17))]
band = tube(pts, 0.045)
band.data.materials.append(bpy.data.materials.get("Taffy_Pink") or next(o for o in bpy.data.objects if o.data.materials[0].name == "Taffy_Pink").data.materials[0])

for o in list(dst.objects):
    if o.type == "EMPTY": bpy.data.objects.remove(o, do_unlink=True)
# ---- rejoin by material; names: the old ones (Taffy_<Color>) + new ones for the new materials ----
NAMES = {"Choc_Milk": "Taffy_Choc", "Candy_Gold": "Taffy_Gold", "Candy_Lilac": "Taffy_Lilac", "Candy_Mint": "Taffy_Mint",
         "Taffy_Pink": "Taffy_Pink", "Icing_White": "Taffy_White", "Taffy_Yellow": "Taffy_Yellow",
         "Candy_PinkHot": "Taffy_SlingshotFrame", "Gummy_Red": "Taffy_Fish", "Licorice_Black": "Taffy_Black",
         "Marshmallow_Pink": "Taffy_Deck"}
groups = {}
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    m = o.data.materials[0]
    groups.setdefault(m.name.split(".")[0], []).append(o)
final = []
for mname, objs in groups.items():
    keep = bpy.data.materials.get(mname) or objs[0].data.materials[0]
    for o in objs: o.data.materials[0] = keep
    sel(objs); bpy.ops.object.join(); j = bpy.context.active_object
    j.name = j.data.name = NAMES.get(mname, "Taffy_" + mname)
    final.append(j)
for m in list(bpy.data.materials):
    if m.users == 0: bpy.data.materials.remove(m)

# origin: the tile centre on the ground (bottom = z 0); x / y kept (the old ring sat on the tile centre)
for o in final:
    for v in o.data.vertices: v.co.z -= GROUND
sc.cursor.location = (0, 0, 0)
root = bpy.data.objects.new("TaffyTower", None); sc.collection.objects.link(root)
for o in final:
    sel([o]); bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); o.parent = root
for o in [o for o in bpy.data.objects if o.type == "EMPTY" and o != root]: bpy.data.objects.remove(o, do_unlink=True)
tris = sum(len(p.vertices) - 2 for o in final for p in o.data.polygons)
print("MODEL TaffyTower", sorted(o.name for o in final), tris, "tris; ground was z", round(GROUND, 3), "pad top", round(PAD_TOP - GROUND, 3))
bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT)

# ---- preview (not saved): three-quarter front view like the old landmark preview ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 900, 600
w = bpy.data.worlds.new("W"); w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.95, 0.95, 0.97, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.5; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(45), 0, math.radians(-30))
fm = bpy.data.materials.get("Gummy_Red")
if fm:
    nb = next(n for n in fm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); nb.inputs["Alpha"].default_value = 0.8
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.5)); base = bpy.context.active_object; base.scale = (4.2, 4.2, 1.0)
bm_ = bpy.data.materials.new("Cake"); bm_.use_nodes = True
next(n for n in bm_.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.98, 0.85, 0.6, 1)
base.data.materials.append(bm_)
cd = bpy.data.cameras.new("C"); cd.lens = 50; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
ctr = Vector((0.1, 0.3, 1.7)); dv = Vector((0.75, -1, 0.75)).normalized(); cam.location = ctr + dv * 13
cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(PREV, "tile.png"); bpy.ops.render.render(write_still=True)
ctr = Vector((HOOK.x, HOOK.y, PAD_TOP - GROUND + 1.0)); dv = Vector((-0.3, -1, 0.35)).normalized(); cam.location = ctr + dv * 5.5
cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(PREV, "tile_sling.png"); bpy.ops.render.render(write_still=True)
