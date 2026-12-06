# Cocoa Falls (Cocoa Scoop Dash) -> Minigames/Cocoa.blend: Cocoa_Falls.
# A glossy milk-chocolate sheet 36 wide pouring over a rocky lip 42 up, rippling on the way down, with a foam ring
# where it lands. Static: the game's foam streaks run over it.
# Roblox space (through R): the cliff face is the plane z = 0, the falls come toward -Z (the front), the river surface
# is y = 0 = the pivot (bottom centre). The top runs back over the cliff top (y 42) to z = +5 to meet the upper river.
# blender -b Cocoa.blend --python build_falls.py -- <palette.blend> <preview_dir>
import bpy, bmesh, sys, os, math, random
from mathutils import Vector

palette, PREV = sys.argv[sys.argv.index("--") + 1:][:2]
HERE = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("--python") + 1]))
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
NAMES = ["Cocoa_Falls"]; SPOTS = {"Cocoa_Falls": (0, 60)}
for n in NAMES:
    old = bpy.data.objects.get(n)
    if old:
        for o in list(old.children_recursive) + [old]: bpy.data.objects.remove(o, do_unlink=True)
need = ["Choc_Milk", "Caramel", "Choc_Melt", "Candy_Butter", "Choc_Liquid"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n not in bpy.data.materials]
M = {n: bpy.data.materials[n] for n in need}
exec(open(os.path.join(HERE, "art_lib.py")).read())

W, H = 36.0, 42.0
# the path down the middle of the sheet: (y, z) by arc length; flat on top, rounds over the lip, falls bowing out a bit
path = []
for k in range(5):                      # the top, from the upper river to the edge
    path.append((H + 0.15, 5.0 - 5.0 * k / 5))
for k in range(1, 7):                   # rounding over the lip (radius 2.2)
    a = (math.pi / 2) * k / 6
    path.append((H + 0.15 - 2.2 + 2.2 * math.cos(a), -2.2 * math.sin(a) + 0.0))
y0 = path[-1][0]
NF = 22
for k in range(1, NF + 1):              # the fall: bows forward to about z -3.4 at the bottom
    t = k / NF
    y = y0 - (y0 - 0.0) * t
    z = -2.2 - 1.2 * t ** 1.5
    path.append((y, z))
COLS = 36
vs, faces, rows = [], [], len(path)
rnd = random.Random(5)
ph = [rnd.uniform(0, 6.28) for _ in range(4)]
for i, (y, z) in enumerate(path):
    fall = max(0.0, min(1.0, (H - y) / 4.0))           # 0 on top, 1 once it falls
    for j in range(COLS + 1):
        u = j / COLS; x = -W / 2 + W * u
        edge = min(u, 1 - u) * 2                          # 0 at the sides, 1 in the middle
        back = 1.6 * (1 - min(1.0, edge * 4)) ** 2       # the sides curl back into the cliff
        rib = fall * (0.35 * math.sin(x * 0.85 + ph[0]) + 0.18 * math.sin(x * 2.1 + ph[1]))   # chocolate ropes
        wave = fall * 0.15 * math.sin(y * 0.9 + x * 0.3 + ph[2])
        vs.append(R(x, y, z - rib - wave + back))
for i in range(rows - 1):
    for j in range(COLS):
        faces.append((i, j))
def quad(i, j): return (i * (COLS + 1) + j, i * (COLS + 1) + j + 1, (i + 1) * (COLS + 1) + j + 1, (i + 1) * (COLS + 1) + j)
def is_stream(i, j):                                # thin, uneven caramel streams that wander a little
    x = -W / 2 + W * (j + 0.5) / COLS
    y = path[i][0]
    n = math.sin(x * 0.47 + ph[3]) + 0.7 * math.sin(x * 1.31 + 1.7) + 0.35 * math.sin(x * 2.9)
    return n > 0.55 and path[i][0] < H - 0.5
main = [quad(i, j) for i, j in faces if not is_stream(i, j)]
light = [quad(i, j) for i, j in faces if is_stream(i, j)]
sheet = mesh_obj(vs, main, "Sheet"); streams = mesh_obj(vs, light, "Streams")
for o in (sheet, streams):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # face the viewer: the falls' front is -Z (Blender -Y), its top faces up
    if sum((f.normal.y < 0) - (f.normal.y > 0) for f in bm.faces if abs(f.normal.y) > 0.5) < 0:
        for f in bm.faces: f.normal_flip()
    bm.to_mesh(o.data); bm.free()
    mod(o, "SOLIDIFY", thickness=0.3, offset=0)

# rocky chocolate lip: chunky boulders framing both sides, a ledge of chunks under the top edge, rocks at the foot
def rock(size, at, seed):
    r_ = random.Random(seed)
    o = blob(size, at, seg=8, rings=5)
    c = Vector(at)
    for v in o.data.vertices:
        d = v.co - c; v.co = c + d * r_.uniform(0.75, 1.2)
    for p in o.data.polygons: p.use_smooth = False
    return o
rocks = []
for side in (-1, 1):
    y = H + 1.5; k = 0
    while y > 1.0:                                   # a tumbled column of flat chunks, overlapping, against the cliff
        s = 5.5 + 2.0 * ((k * 7 + (side > 0) * 3) % 4) / 3
        x = side * (W / 2 + 1.6 + 1.1 * ((k * 5) % 3) / 2)
        rocks.append(rock((s, s * 0.75, s * 0.85), R(x, y, -0.3 - 0.5 * (k % 2)), 10 + k + (side > 0) * 40))
        y -= s * 0.62; k += 1
for k in range(9):                                   # chunks along the brink (behind the flow, peeking over at the sides)
    x = -W / 2 + 2 + (W - 4) * k / 8
    rocks.append(rock((3.6, 2.6, 2.2), R(x, H - 0.6, 2.4), 50 + k))
for k in range(5):                                   # rocks in the pool at the foot
    x = -W / 2 + 3 + (W - 6) * (k + 0.5) / 5 + (1.5 if k % 2 else -1.5)
    rocks.append(rock((2.4, 2.0, 1.6), R(x, 0.3, -6.5 - 1.2 * (k % 2)), 80 + k))
# foam where it lands: a lumpy cream band along the foot + splash puffs
foam = []
for k in range(13):                                  # a frothy pile along the foot, half in the river
    x = -W / 2 + 1.5 + (W - 3) * k / 12
    hgt = 2.4 + 0.9 * (k % 3)
    foam.append(blob((4.4, 3.8, hgt), R(x, 0.15, -3.9 - 0.6 * (k % 2)), seg=8, rings=5))
for k in range(12):
    x = -W / 2 + 2 + (W - 4) * k / 11
    foam.append(blob(1.2 + 0.4 * (k % 3), R(x + 0.8, 1.7 + 0.7 * (k % 2), -5.6 - 0.5 * (k % 3)), seg=8, rings=5))
build("Cocoa_Falls", {"Sheet": ("Choc_Milk", [sheet]), "Streams": ("Caramel", [streams]), "Rocks": ("Choc_Melt", rocks),
                      "Foam": ("Candy_Butter", foam)}, "Falls")
bpy.ops.wm.save_mainfile(); print("SAVED")

# ---- preview (not saved) ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1000, 900
w = bpy.data.worlds.new("W"); w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.95, 0.9, 0.86, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.5; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
for o in bpy.data.objects:
    if o.type == "MESH": o.hide_render = not (o.parent and o.parent.name in NAMES)
root = bpy.data.objects["Cocoa_Falls"]
cd = bpy.data.cameras.new("C"); cd.lens = 35; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
for fn, ctr, dv, dist in (("falls.png", Vector((0, 0, 21)), Vector((0.45, -1, 0.25)), 80),
                          ("falls_side.png", Vector((0, 0, 21)), Vector((-1, -0.35, 0.2)), 75)):
    dv = dv.normalized(); cam.location = root.location + ctr + dv * dist
    cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(PREV, fn); bpy.ops.render.render(write_still=True)
