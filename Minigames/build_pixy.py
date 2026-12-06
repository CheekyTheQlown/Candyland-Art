# Rebuilds Taffy_PixyStick in Minigames/Taffy.blend as a packaged candy straw: a striped paper tube,
# a white label band, both ends pinched flat into crimped (zigzag) seals that glow (Neon in Roblox).
# blender -b Taffy.blend --python build_pixy.py -- <palette.blend> <preview_dir>
# Standing up (Blender Z = Roblox Y). The seals are flat across Blender X (seen face-on from the side camera).
import bpy, bmesh, sys, os, math
from mathutils import Vector

palette, PREV = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
NAME = "Taffy_PixyStick"; S = Vector((20, 0, 0))
old = bpy.data.objects.get(NAME)
if old:
    for o in list(old.children_recursive) + [old]: bpy.data.objects.remove(o, do_unlink=True)
need = ["Candy_PinkHot", "Candy_Yellow", "Candy_Blue", "Icing_White"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n not in bpy.data.materials]
M = {n: bpy.data.materials[n] for n in need}
if "Pixy_Glow" not in bpy.data.materials:
    g = M["Icing_White"].copy(); g.name = "Pixy_Glow"; g["roblox_material"] = "Neon"
M["Pixy_Glow"] = bpy.data.materials["Pixy_Glow"]

R = 0.75            # tube radius (1.5 thick)
HB = 3.3            # half height of the round tube
PINCH = 0.7         # length of the pinch from round to flat
SEAL = 0.5          # height of the flat crimped seal
FLAT_W = 0.95       # half width of the flattened end
SEGS, PITCH = 24, 2.4
COLS = ["Candy_PinkHot", "Candy_Yellow", "Candy_Blue"]
LABEL = 0.55        # half height of the white label band

def ease(t): return t * t * (3 - 2 * t)

# ---- tube rings: round in the middle, pinching to a flat line at each end ----
zs = [-HB - PINCH + (2 * (HB + PINCH)) * k / 40 for k in range(41)]
for extra in (-LABEL, LABEL): zs.append(extra)
zs = sorted(set(round(z, 4) for z in zs))
def ring(z):
    u = max(0.0, (abs(z) - HB) / PINCH)               # 0 in the round part, 1 at the flat end
    e = ease(min(u, 1.0))
    rx = R + (FLAT_W - R) * e; ry = R * (1 - 0.94 * e)
    pts = []
    for s in range(SEGS):
        th = 2 * math.pi * (s / SEGS + z / PITCH)
        pts.append(S + Vector((rx * math.cos(th), ry * math.sin(th), z)))
    return pts
verts = []
for z in zs: verts += ring(z)
groups = {c: [] for c in COLS + ["Icing_White"]}
for k in range(len(zs) - 1):
    zm = (zs[k] + zs[k + 1]) / 2
    for s in range(SEGS):
        f = (k * SEGS + s, k * SEGS + (s + 1) % SEGS, (k + 1) * SEGS + (s + 1) % SEGS, (k + 1) * SEGS + s)
        if abs(zm) < LABEL or abs(zm) > HB + PINCH * 0.55:
            groups["Icing_White"].append(f)               # label band + the paper where it folds flat
        else:
            groups[COLS[(s * 6 // SEGS) % 3]].append(f)

def mesh_obj(name, vs, fs, matname, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    me.materials.append(M[matname])
    for p in me.polygons: p.use_smooth = smooth
    return o

objs = []
for c in COLS:
    objs.append(mesh_obj("PixyStick_" + c.split("_")[1], verts, groups[c], c))
objs.append(mesh_obj("PixyStick_Paper", verts, groups["Icing_White"], "Icing_White"))

# ---- crimped seals: a flat strip with ridges and a zigzag top edge, glowing ----
TEETH, T = 9, 0.07
def seal(sign):
    vs, fs = [], []
    z0 = sign * (HB + PINCH - 0.02)
    cols = []
    n = TEETH * 2
    for i in range(n + 1):
        x = -FLAT_W + 2 * FLAT_W * i / n
        top = SEAL if i % 2 == 0 else SEAL - 0.16                 # zigzag edge
        ridge = T * (1.0 if i % 2 == 0 else 0.55)                 # crimp ridges
        for (z, y) in ((0, ridge), (top, ridge), (top, -ridge), (0, -ridge)):
            vs.append(S + Vector((x, y, z0 + sign * z)))
    for i in range(n):
        a, b = i * 4, (i + 1) * 4
        for j in range(4):
            fs.append((a + j, a + (j + 1) % 4, b + (j + 1) % 4, b + j))
    fs.append((0, 1, 2, 3)); fs.append((n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4))
    return vs, fs
v1, f1 = seal(1); v2, f2 = seal(-1)
objs.append(mesh_obj("PixyStick_Glow", v1 + v2, f1 + [tuple(i + len(v1) for i in f) for f in f2], "Pixy_Glow", smooth=False))

# ---- under an Empty, origin on the ground under the middle ----
minz = min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices)
for o in objs:
    for v in o.data.vertices: v.co.z -= minz
sc.cursor.location = S
root = bpy.data.objects.new(NAME, None); sc.collection.objects.link(root); root.location = S
for o in objs:
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
print("MODEL", NAME, [o.name for o in objs], sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons), "tris",
      "middle z", round(-minz, 3))
bpy.ops.wm.save_mainfile(); print("SAVED")

# ---- preview (not saved) ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 500, 600
w = bpy.data.worlds.new("W"); w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.72, 0.85, 1.0, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.0; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
nb = next(n for n in M["Pixy_Glow"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
nb.inputs["Emission Color"].default_value = (1, 0.97, 0.7, 1); nb.inputs["Emission Strength"].default_value = 2.0
for o in bpy.data.objects:
    if o.type == "MESH" and o.parent != root: o.hide_render = True
cd = bpy.data.cameras.new("C"); cd.lens = 50; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
ctr = S + Vector((0, 0, -minz)); dv = Vector((0.35, -1, 0.25)).normalized(); cam.location = ctr + dv * 15
cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(PREV, "pixy_stick.png"); bpy.ops.render.render(write_still=True)
