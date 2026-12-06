# Cocoa Scoop Dash art -> Minigames/Cocoa.blend:
#   Cocoa_Scoop (chocolate ice cream scoop, 2.4 round; ONE mesh Scoop_Player so the code can tint it in the bowl),
#   Cocoa_ChocBall (3 round chocolate ball, stays round; code scales it to 7 for the big ones),
#   Cocoa_Plank (wafer plank 4.9 x 1 x 1.9, one cheap mesh: copied 36 times, code alternates two shades),
#   Cocoa_Post (candy-cane post 1 thick x 4.5 tall), Cocoa_Rope (licorice rope rail, 38 long along Z),
#   Cocoa_Bowl (sundae bowl 14 across, top 5 up, open + flat inside).
# blender -b --factory-startup --python build_cocoa.py -- <out.blend> <palette.blend> <preview_dir>
# Built in ROBLOX coordinates through R(): Roblox (x, y, z) -> Blender (-x, z, y). Pivot = bottom centre.
import bpy, bmesh, sys, os, math, random
from mathutils import Vector

OUT, palette, PREV = sys.argv[sys.argv.index("--") + 1:][:3]
HERE = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("--python") + 1]))
os.makedirs(PREV, exist_ok=True)
if os.path.exists(OUT): bpy.ops.wm.open_mainfile(filepath=OUT)
else: bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
NAMES = ["Cocoa_Scoop", "Cocoa_ChocBall", "Cocoa_Plank", "Cocoa_Post", "Cocoa_Rope", "Cocoa_Bowl"]
SPOTS = {"Cocoa_Scoop": (0, 0), "Cocoa_ChocBall": (4, 0), "Cocoa_Plank": (9, 0), "Cocoa_Post": (14, 0), "Cocoa_Rope": (18, 0),
         "Cocoa_Bowl": (32, 0)}
for n in NAMES:
    old = bpy.data.objects.get(n)
    if old:
        for o in list(old.children_recursive) + [old]: bpy.data.objects.remove(o, do_unlink=True)
need = ["Choc_Milk", "Choc_Melt", "Icing_White", "Wafer", "Candy_Cane_Red", "Licorice_Black", "Candy_Pink", "Icing_Pink",
        "Sprinkle_Yellow", "Sprinkle_Blue", "Sprinkle_Green", "Candy_Gold", "Marshmallow_White"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n not in bpy.data.materials]
M = {n: bpy.data.materials[n] for n in need}
exec(open(os.path.join(HERE, "art_lib.py")).read())

# =========================== SCOOP (one mesh) ===========================
# a scooped ball: lumpy top, a ridge where the scoop curled, a drippy skirt round the bottom
Rs = 1.2
sc_o = blob(2 * Rs, R(0, Rs, 0), seg=24, rings=12)
rnd = random.Random(3)
bumps = [(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.2, 1))).normalized(), rnd.uniform(0.05, 0.1)) for _ in range(7)]
C = R(0, Rs, 0)
for v in sc_o.data.vertices:
    d = (v.co - C); n = d.normalized()
    k = 1.0
    for b, h in bumps: k += h * max(0.0, n.dot(b) - 0.75) * 4
    a = math.atan2(n.y, n.x)
    ruff = math.exp(-((n.z + 0.3) / 0.13) ** 2)                       # the ruffled lip where the scoop curled
    k += ruff * (0.1 + 0.07 * math.sin(a * 9))
    if n.z < -0.45: k *= 0.86                                          # tucked under the lip
    v.co = C + d * k
drips = []
for i in range(0):
    a = 2 * math.pi * (i + 0.2 * (i % 2)) / 6
    L = 0.25 + 0.1 * (i % 3)                                    # short drips hugging the side, above the bottom
    zc = -0.15 - L / 2
    rr = math.sqrt(max(0.0, Rs * Rs - zc * zc)) * 0.97
    p = C + Vector((math.cos(a) * rr, math.sin(a) * rr, zc))
    drips.append(blob((0.36, 0.36, L + 0.3), p, seg=10, rings=6))
body = [sc_o] + drips
bpy.ops.object.select_all(action="DESELECT")
for o in body: o.select_set(True)
bpy.context.view_layer.objects.active = sc_o; bpy.ops.object.join()
sc_o = mod(sc_o, "REMESH", mode="VOXEL", voxel_size=0.07)
sc_o = mod(sc_o, "CORRECTIVE_SMOOTH", iterations=3, factor=0.5)
sc_o = mod(sc_o, "DECIMATE", ratio=0.09)
low = min(v.co.z for v in sc_o.data.vertices)
for v in sc_o.data.vertices: v.co.z -= low
print('SCOOP_CENTRE', round(Rs - low, 3))
build("Cocoa_Scoop", {"Player": ("Choc_Milk", [sc_o])}, "Scoop")

# =========================== CHOCOLATE BALL ===========================
ball = blob(3.0, R(0, 1.5, 0), seg=24, rings=12)
dz = []
for k in range(3):                                   # white chocolate drizzle loops round the ball
    tilt = 0.6 + 0.5 * k; ph = k * 2.1
    pts = []
    for j in range(41):
        t = 2 * math.pi * j / 40
        d = Vector((math.cos(t), math.sin(t), 0.35 * math.sin(3 * t + ph)))
        d.rotate(__import__("mathutils").Euler((tilt, 0.4 * k, ph), "XYZ")); d.normalize()
        pts.append(R(0, 1.5, 0) + d * 1.52)
    dz.append(tube(pts, 0.08, segs=5, closed=True, step=0.3))
build("Cocoa_ChocBall", {"Body": ("Choc_Milk", [ball]), "Drizzle": ("Icing_White", dz)}, "ChocBall")

# =========================== WAFER PLANK (cheap, one mesh) ===========================
pl = cube((4.9, 1.9, 0.75), R(0, 0.375, 0), bev=0.12, seg=1)
cells = []
for i in range(5):                                   # raised wafer squares on top
    for j in range(2):
        cells.append(cube((0.78, 0.72, 0.25), R(-1.96 + i * 0.98, 0.75 + 0.125, -0.42 + j * 0.84), bev=0.06, seg=1))
build("Cocoa_Plank", {"Wafer": ("Wafer", [pl] + cells)}, "Plank")

# =========================== CANDY-CANE POST ===========================
red, white = tube([R(0, 0, 0), R(0, 4.2, 0)], 0.5, segs=10, stripe=1.2, step=0.2)
knob = blob((1.1, 1.1, 0.7), R(0, 4.2, 0), seg=14, rings=7)
bm = bmesh.new(); bm.from_mesh(knob.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=R(0, 4.15, 0), plane_no=(0, 0, 1), clear_inner=True)
bm.to_mesh(knob.data); bm.free()
build("Cocoa_Post", {"Red": ("Candy_Cane_Red", [red]), "White": ("Icing_White", [white, knob])}, "Post")

# =========================== LICORICE ROPE (look only) ===========================
LEN = 38.0; strands = []
for s_ in (0, 1):
    pts = []
    for j in range(121):
        z = -LEN / 2 + LEN * j / 120
        sag = -0.6 * (1 - (2 * z / LEN) ** 2)
        a = 2 * math.pi * z / 1.1 + s_ * math.pi
        pts.append(R(0.12 * math.cos(a), 0.24 + sag + 0.6 + 0.12 * math.sin(a), z))
    strands.append(tube(pts, 0.12, segs=5, step=0.45))
build("Cocoa_Rope", {"Licorice": ("Licorice_Black", strands)}, "Rope")

# =========================== SUNDAE BOWL ===========================
BR, TOP = 7.0, 5.0
prof = [(3.4, 0.0), (3.5, 0.5), (3.0, 0.9), (1.4, 1.2), (1.4, 1.6), (3.5, 1.9), (5.4, 2.6), (6.5, 3.6), (6.95, 4.5), (7.0, TOP)]
inner = [(6.6, TOP), (6.3, 4.4), (5.6, 3.7), (0.0, 3.5)]
vs, fs, NSEG = [], [], 48
ring = prof + inner
for (r, y) in ring:
    for k in range(NSEG):
        a = 2 * math.pi * k / NSEG; vs.append(R(r * math.cos(a), y, r * math.sin(a)))
for i in range(len(ring) - 1):
    for k in range(NSEG):
        fs.append((i * NSEG + k, i * NSEG + (k + 1) % NSEG, (i + 1) * NSEG + (k + 1) % NSEG, (i + 1) * NSEG + k))
fs.append(tuple(range(NSEG))[::-1])
bowl = mesh_obj(vs, fs, "Bowl")
bm = bmesh.new(); bm.from_mesh(bowl.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(bowl.data); bm.free()
# flat "vanilla" floor inside at rim height for the scoops to pile on (code piles from y 5)
cream = cyl_between(R(0, TOP - 0.35, 0), R(0, TOP - 0.05, 0), 6.55, verts=48)
# white icing drips over the rim
drips = [torus_axis(R(0, TOP, 0), (0, 0, 1), 7.0, 0.3, maj=48, mnr=6)]
for i in range(16):
    a = 2 * math.pi * (i + 0.3 * (i % 2)) / 16
    L = 0.5 + 0.3 * ((i * 7) % 3)
    y = TOP - 0.15 - L / 2
    rr = 7.0 - 0.45 * (TOP - y) ** 1.6 - 0.05                       # follow the wall as it curves in
    p = R(rr * math.cos(a), y, rr * math.sin(a))
    drips.append(blob((0.6, 0.6, L + 0.5), p, seg=10, rings=6))
# a pink band and sprinkles round the outside
band = torus_axis(R(0, 2.95, 0), (0, 0, 1), 6.08, 0.22, maj=48, mnr=6)
spr = {"Sprinkle_Yellow": [], "Sprinkle_Blue": [], "Sprinkle_Green": []}; keys = list(spr)
rnd = random.Random(11)
for i in range(30):
    a = rnd.uniform(0, 2 * math.pi); y = rnd.uniform(3.3, 4.2)
    pr = [(5.4, 2.6), (6.5, 3.6), (6.95, 4.5)]                          # the outer wall at this height
    rr = next(r0 + (r1 - r0) * (y - y0) / (y1 - y0) for (r0, y0), (r1, y1) in zip(pr, pr[1:]) if y0 <= y <= y1) + 0.02
    s = blob((0.5, 0.16, 0.16), (0, 0, 0), seg=6, rings=3)          # turn it about its own middle, then place it
    s.rotation_euler = (rnd.uniform(0, 3), 0, rnd.uniform(0, 3)); s.location = R(rr * math.cos(a), y, rr * math.sin(a)); applied(s)
    spr[keys[i % 3]].append(s)
g = {"Glass": ("Candy_Pink", [bowl]), "Cream": ("Marshmallow_White", [cream]), "Drips": ("Icing_White", drips), "Band": ("Icing_Pink", [band])}
g.update({"Sprinkle" + k.split("_")[1]: (k, v) for k, v in spr.items()})
build("Cocoa_Bowl", g, "Bowl")

bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED")

# ---- preview (not saved) ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1200, 700
w = bpy.data.worlds.new("W"); w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.95, 0.9, 0.86, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.5; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
lay = {"Cocoa_Bowl": (0, 6, 0), "Cocoa_Scoop": (-4, -5, 0), "Cocoa_ChocBall": (-0.5, -5, 0), "Cocoa_Plank": (4, -5, 0),
       "Cocoa_Post": (8, -4, 0), "Cocoa_Rope": (11, 2, 0)}
for n_, p in lay.items(): bpy.data.objects[n_].location = p
cd = bpy.data.cameras.new("C"); cd.lens = 35; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
for fn, ctr, dv, dist in (("cocoa.png", Vector((2, 0, 2)), Vector((0.25, -1, 0.65)), 30),
                          ("cocoa_small.png", Vector((1.5, -5, 1.2)), Vector((0.2, -1, 0.5)), 13)):
    dv = dv.normalized(); cam.location = ctr + dv * dist; cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(PREV, fn); bpy.ops.render.render(write_still=True)
