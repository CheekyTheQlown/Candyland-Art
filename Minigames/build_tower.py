# Adds Taffy_Tower and Taffy_Slingshot to Minigames/Taffy.blend (Taffy Tower Fling arena).
# blender -b Taffy.blend --python build_tower.py -- <palette.blend> <preview_dir>
# Matches Taffy.luau's buildArena: tower radius 12 from arena y -12 to 70 (82 tall), deck 32 across and
# 2 thick on top (top surface = arena y 70). Slingshot on the deck: fork at 6 up, tips 3.2 either side
# at 10 up (= COURSE.launchY). Blender +X = Roblox -X, so Slingshot_TipL (Roblox -X) is at Blender +X.
# Fish fly toward Roblox +Z = Blender +Y.
import bpy, bmesh, sys, os, math
from mathutils import Vector

palette, PREV = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(PREV, exist_ok=True)
sc = bpy.context.scene
SPOTS = {"Taffy_Tower": Vector((-70, 0, 0)), "Taffy_Slingshot": Vector((-35, 0, 0))}
for n in SPOTS:
    old = bpy.data.objects.get(n)
    if old:
        for o in list(old.children_recursive) + [old]: bpy.data.objects.remove(o, do_unlink=True)
need = ["Taffy_Pink", "Icing_White", "Marshmallow_Pink", "Candy_PinkHot"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n not in bpy.data.materials]
M = {n: bpy.data.materials[n] for n in need}

def _apply(o, loc=False):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=loc, rotation=True, scale=True)

def blob(size, loc, seg=12, rings=6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=0.5, location=Vector(loc))
    o = bpy.context.active_object; o.scale = (size,) * 3 if isinstance(size, (int, float)) else size
    _apply(o, True); return o

def mesh_obj(name, vs, fs, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    return o

def join(objs, name, matname):
    objs = [o for o in objs if o]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True); _apply(o, True)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name; o.data.name = name
    o.data.materials.clear(); o.data.materials.append(M[matname])
    for p in o.data.polygons: p.use_smooth = True
    return o

def tube(points, r, segs=12, cap=True):
    vs, fs = [], []
    prev_a = None
    for k, p in enumerate(points):
        t = (points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)]).normalized()
        if prev_a is None:
            a = t.cross(Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))).normalized()
        else:
            a = (prev_a - t * prev_a.dot(t)).normalized()
        prev_a = a; b = t.cross(a)
        for s in range(segs):
            th = 2 * math.pi * s / segs
            vs.append(p + r * (math.cos(th) * a + math.sin(th) * b))
    for k in range(len(points) - 1):
        for s in range(segs):
            fs.append((k * segs + s, k * segs + (s + 1) % segs, (k + 1) * segs + (s + 1) % segs, (k + 1) * segs + s))
    if cap:
        n = len(points) - 1
        fs.append(tuple(range(segs))[::-1]); fs.append(tuple(n * segs + s for s in range(segs)))
    return mesh_obj("Tube", vs, fs)

def model(name, objs):
    S = SPOTS[name]
    minz = min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices)
    sc.cursor.location = S
    root = bpy.data.objects.new(name, None); sc.collection.objects.link(root); root.location = S
    for o in objs:
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); bpy.context.view_layer.update()
        mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
    tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    print("MODEL", name, [o.name for o in objs], tris, "tris", "lowest z", round(minz, 3))
    return root

# =========================== TOWER: twisted pink / white taffy, deck on top ===========================
S = SPOTS["Taffy_Tower"]
R, BODY_H, DECK_R, DECK_T = 12.0, 80.0, 16.0, 2.0
SEGS, STRIPES, PITCH, RINGS = 36, 6, 60.0, 20
vs = []
for k in range(RINGS + 1):
    z = BODY_H * k / RINGS
    rr = R * (1 + 0.04 * math.sin(math.pi * k / RINGS))          # a slight belly, like pulled taffy
    for s in range(SEGS):
        th = 2 * math.pi * (s / SEGS + z / PITCH)
        vs.append(S + Vector((rr * math.cos(th), rr * math.sin(th), z)))
fp, fw = [], []
for k in range(RINGS):
    for s in range(SEGS):
        f = (k * SEGS + s, k * SEGS + (s + 1) % SEGS, (k + 1) * SEGS + (s + 1) % SEGS, (k + 1) * SEGS + s)
        (fp if (s * STRIPES // SEGS) % 2 == 0 else fw).append(f)
pink = [mesh_obj("TP", vs, fp)]
white = [mesh_obj("TW", vs, fw)]
# frosting drips under the deck: a soft ring + drops of varying length
bpy.ops.mesh.primitive_torus_add(major_radius=R + 0.6, minor_radius=1.0, major_segments=40, minor_segments=8,
                                 location=S + Vector((0, 0, BODY_H - 0.6)))
white.append(bpy.context.active_object)
for i in range(18):
    a = 2 * math.pi * (i + 0.5) / 18; L = 1.6 + 1.4 * ((i * 7) % 5) / 4
    p = S + Vector(((R + 0.75) * math.cos(a), (R + 0.75) * math.sin(a), BODY_H - 0.8 - L / 2))
    white.append(blob((1.1, 1.1, L + 0.9), p, seg=10, rings=6))
# deck: a bevelled disc, top at BODY_H + DECK_T
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=DECK_R, depth=DECK_T, location=S + Vector((0, 0, BODY_H + DECK_T / 2)))
deck = bpy.context.active_object
bv = deck.modifiers.new("B", "BEVEL"); bv.width = 0.5; bv.segments = 3; bv.limit_method = "ANGLE"
bpy.ops.object.select_all(action="DESELECT"); deck.select_set(True); bpy.context.view_layer.objects.active = deck
bpy.ops.object.modifier_apply(modifier="B")
deck = join([deck], "Tower_Deck", "Marshmallow_Pink")
for p in deck.data.polygons: p.use_smooth = abs(p.normal.z) < 0.99
# rim balls round the deck edge, alternating (like the placeholder's RimBall ring)
for i in range(12):
    a = math.radians(30 * i)
    b = blob(1.6, S + Vector(((DECK_R - 0.6) * math.cos(a), (DECK_R - 0.6) * math.sin(a), BODY_H + DECK_T + 0.6)))
    (pink if i % 2 == 0 else white).append(b)
tp = join(pink, "Tower_Pink", "Taffy_Pink")
tw = join(white, "Tower_White", "Icing_White")
model("Taffy_Tower", [tp, tw, deck])

# =========================== SLINGSHOT: a hot-pink taffy Y with a white ribbon, white candy tips ===========
S = SPOTS["Taffy_Slingshot"]
FORK, TIP_UP, TIP_X = 6.0, 10.0, 3.2
def bez(p0, p1, p2, n):
    return [(1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2 for t in (i / n for i in range(n + 1))]
stem_pts = [S + Vector((0, 0, z)) for z in [0.4 + (FORK - 0.4) * i / 10 for i in range(11)]]
frame = [tube(stem_pts, 0.8, 12)]
ribbon_paths = [stem_pts]
for sx in (-1, 1):
    pts = bez(S + Vector((0, 0, FORK - 0.6)), S + Vector((sx * TIP_X * 0.95, 0, FORK + 0.2)), S + Vector((sx * TIP_X, 0, TIP_UP)), 10)
    frame.append(tube(pts, 0.6, 10))
    ribbon_paths.append(pts)
frame.append(blob((1.75, 1.75, 1.5), S + Vector((0, 0, FORK - 0.25)), seg=12, rings=6))     # knot where the arms join
# a white ribbon wound round the stem and arms
ribbon = []
for k, pts in enumerate(ribbon_paths):
    r = 0.82 if k == 0 else 0.62
    out, prev_a = [], None
    total = 0.0; lens = [0.0]
    for i in range(1, len(pts)): total += (pts[i] - pts[i - 1]).length; lens.append(total)
    dense = []
    for i in range(len(pts) - 1):
        for j in range(2): dense.append((pts[i].lerp(pts[i + 1], j / 2), lens[i] + (lens[i + 1] - lens[i]) * j / 2))
    dense.append((pts[-1], total))
    for i, (p, L) in enumerate(dense):
        t = (dense[min(i + 1, len(dense) - 1)][0] - dense[max(i - 1, 0)][0]).normalized()
        a = (t.cross(Vector((0, 1, 0))) if prev_a is None else prev_a - t * prev_a.dot(t)).normalized(); prev_a = a
        b = t.cross(a); th = L / 1.3 * 2 * math.pi
        out.append(p + r * (math.cos(th) * a + math.sin(th) * b))
    ribbon.append(tube(out, 0.16, 5))
# a round taffy foot so it stands on the deck
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1.6, depth=0.5, location=S + Vector((0, 0, 0.25)))
foot = bpy.context.active_object
bv = foot.modifiers.new("B", "BEVEL"); bv.width = 0.2; bv.segments = 2
bpy.ops.object.select_all(action="DESELECT"); foot.select_set(True); bpy.context.view_layer.objects.active = foot
bpy.ops.object.modifier_apply(modifier="B")
fr = join(frame + [foot], "Slingshot_Frame", "Candy_PinkHot")
rb = join(ribbon, "Slingshot_Ribbon", "Icing_White")
tipL = join([blob(1.6, S + Vector((TIP_X, 0, TIP_UP)), seg=12, rings=6)], "Slingshot_TipL", "Icing_White")   # Roblox -X
tipR = join([blob(1.6, S + Vector((-TIP_X, 0, TIP_UP)), seg=12, rings=6)], "Slingshot_TipR", "Icing_White")  # Roblox +X
model("Taffy_Slingshot", [fr, rb, tipL, tipR])

bpy.ops.wm.save_mainfile(); print("SAVED")

# ---- previews (not saved): the slingshot on the deck with a fish in it ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
w = bpy.data.worlds.new("W"); w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.72, 0.85, 1.0, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.0; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
for o in bpy.data.objects:
    if o.type == "MESH" and not (o.parent and o.parent.name in SPOTS): o.hide_render = True
T = SPOTS["Taffy_Tower"]
sl = bpy.data.objects["Taffy_Slingshot"]; sl.location = T + Vector((0, 4, BODY_H + DECK_T))   # Roblox z +4 = Blender y +4? see below
# Roblox +Z = Blender +Y here (the fish fly toward Blender +Y), so LAUNCH_Z = 4 is Blender y +4.
if "Candy_Fish" in bpy.data.objects:
    f = bpy.data.objects["Candy_Fish"]
    r = bpy.data.objects.new("PrevFish", None); sc.collection.objects.link(r)
    r.location = T + Vector((0, 4 - 0.4, BODY_H + DECK_T + TIP_UP - 0.95)); r.rotation_euler = (0, 0, math.pi)
    for c in f.children:
        d = c.copy(); sc.collection.objects.link(d); d.parent = r; d.hide_render = False
cd = bpy.data.cameras.new("C"); cd.lens = 35; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
def shot(ctr, dv, dist, fn, rx, ry):
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cam.location = ctr + dv.normalized() * dist
    cam.rotation_euler = (-dv.normalized()).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(PREV, fn); bpy.ops.render.render(write_still=True)
shot(T + Vector((0, 0, 44)), Vector((1, -0.8, 0.25)), 150, "tower.png", 600, 800)
shot(T + Vector((0, 3, BODY_H + 5)), Vector((1, -0.9, 0.45)), 30, "tower_top.png", 800, 600)
sl.location = SPOTS["Taffy_Slingshot"]
