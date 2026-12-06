# Caramel Cove Copters art -> Minigames/Caramel.blend: Caramel_Copter (the player's copter, no main rotor: the
# code draws it) and Caramel_Hook (the hook on the end of the rope; the rope is code).
# blender -b --factory-startup --python build_copter.py -- <out.blend> <palette.blend> <preview_dir>
# Built in ROBLOX coordinates through R(): Roblox (x, y, z) -> Blender (-x, z, y), so Roblox -Z (front) = Blender -Y.
# Copter: body centre (the code's Body part) is BODY_Y above the pivot (bottom of the skids). Code attachments,
# from the body centre: Rotor (0, 5.6, 2.4) = top of the mast; HookPoint (0, -2, 0) = under the winch.
# The parts the code tints the player's color end in _Player (cabin, nose, tail boom), modelled white.
import bpy, bmesh, sys, os, math
from mathutils import Vector

OUT, palette, PREV = sys.argv[sys.argv.index("--") + 1:][:3]
os.makedirs(PREV, exist_ok=True)
if os.path.exists(OUT):
    bpy.ops.wm.open_mainfile(filepath=OUT)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for n in ("Caramel_Copter", "Caramel_Hook"):
    old = bpy.data.objects.get(n)
    if old:
        for o in list(old.children_recursive) + [old]: bpy.data.objects.remove(o, do_unlink=True)
need = ["Icing_White", "Licorice_Black", "Candy_Cane_Red", "Candy_Gold", "RockCandy_Blue", "Candy_PinkHot", "Candy_Mint"]
with bpy.data.libraries.load(palette, link=False) as (src, dst):
    dst.materials = [n for n in need if n not in bpy.data.materials]
M = {n: bpy.data.materials[n] for n in need}
g = bpy.data.materials.get("Copter_Glass") or M["RockCandy_Blue"].copy()
g.name = "Copter_Glass"; g["roblox_material"] = "Glass"; g["roblox_transparency"] = 0.45; M["Copter_Glass"] = g

BODY_Y = 2.45
def R(x, y, z, base=BODY_Y):            # Roblox body-space -> Blender world (pivot at the skids' bottom)
    return Vector((-x, z, y + base))
def applied(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o
def mod(o, kind, **kw):
    m = o.modifiers.new("M", kind)
    for k, v in kw.items(): setattr(m, k, v)
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="M"); return o
def blob(size, loc, seg=16, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=0.5, location=loc)
    o = bpy.context.active_object; o.scale = (size,) * 3 if isinstance(size, (int, float)) else size; return applied(o)
def cube(size, loc, bev=0.0, seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.scale = size; applied(o)
    return mod(o, "BEVEL", width=bev, segments=seg, limit_method="ANGLE") if bev else o
def cyl_between(a, b, r, verts=12, r2=None):
    d = b - a
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(a + b) / 2)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=d.length, location=(a + b) / 2)
    o = bpy.context.active_object
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return applied(o)
def torus(R_, r, loc, maj=16, mnr=8, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r, major_segments=maj, minor_segments=mnr, location=loc,
                                     rotation=[math.radians(x) for x in rot])
    return applied(bpy.context.active_object)
def tube_striped(points, r, segs=10, stripe=0.55, twist=1.0, caps=True):
    """A round tube along points, split into two objects by candy-cane twisted stripes: (red, white)."""
    fine = [points[0]]                                   # resample: short steps so the stripes stay smooth
    for p in points[1:]:
        n = max(1, int((p - fine[-1]).length / 0.28))
        q0 = fine[-1]
        fine += [q0.lerp(p, (i + 1) / n) for i in range(n)]
    points = fine
    vs, rows, prev, L, lens = [], [], None, 0.0, []
    for k, p in enumerate(points):
        if k: L += (p - points[k - 1]).length
        lens.append(L)
        t = (points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)]).normalized()
        a = (t.cross(Vector((0, 0, 1))) if abs(t.z) < 0.9 else t.cross(Vector((1, 0, 0)))) if prev is None else prev - t * prev.dot(t)
        a.normalize(); prev = a; b = t.cross(a)
        rows.append([len(vs) + s for s in range(segs)])
        for s in range(segs):
            th = 2 * math.pi * s / segs + twist * math.pi * L / stripe   # the grid itself spirals
            vs.append(p + r * (math.cos(th) * a + math.sin(th) * b))
    red, white = [], []
    for k in range(len(points) - 1):
        for s in range(segs):
            f = (rows[k][s], rows[k][(s + 1) % segs], rows[k + 1][(s + 1) % segs], rows[k + 1][s])
            (red if (s * 4 // segs) % 2 == 0 else white).append(f)          # two red + two white bands
    if caps:
        for k, rev in ((0, True), (len(points) - 1, False)):
            ring = rows[k][::-1] if rev else rows[k]
            white.append(tuple(ring))
    out = []
    for faces in (red, white):
        me = bpy.data.meshes.new("T"); me.from_pydata(vs, [], faces); me.validate()
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new("T", me); sc.collection.objects.link(o); out.append(o)
    return out

def build(name, groups, prefix):
    objs = []
    for pname, (mat, items) in groups.items():
        items = [o for o in items if o]
        if not items: continue
        bpy.ops.object.select_all(action="DESELECT")
        for o in items: o.select_set(True)
        bpy.context.view_layer.objects.active = items[0]
        if len(items) > 1: bpy.ops.object.join()
        o = bpy.context.active_object; o.name = o.data.name = prefix + "_" + pname
        o.data.materials.clear(); o.data.materials.append(M[mat])
        for p in o.data.polygons: p.use_smooth = True
        objs.append(o)
    bpy.context.view_layer.update()
    minz = min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices)
    sc.cursor.location = (0, 0, 0)
    root = bpy.data.objects.new(name, None); sc.collection.objects.link(root)
    for o in objs:
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); o.parent = root
    print("MODEL", name, [o.name for o in objs], sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons), "tris; lowest z", round(minz, 3))
    return root

# =========================== COPTER ===========================
# cabin tub: a rounded box 4.6 x 2.2 x 6, the seat sits on its top (code Seat at 0, 1.2, 0.6)
cabin = cube((4.6, 6.0, 2.2), R(0, 0, 0.4), bev=0.9, seg=3)
for v in cabin.data.vertices:                                   # rounder belly
    if v.co.z < BODY_Y - 0.4: v.co.x *= 0.92
nose = blob((4.4, 4.0, 3.6), R(0, 0.3, -2.7), seg=20, rings=10)   # nose bubble to about -4.9
boom = cyl_between(R(0, 0.5, 2.8), R(0, 1.0, 10.0), 0.62, verts=14, r2=0.38)
boom_end = blob(0.8, R(0, 1.0, 10.0), seg=12, rings=6)
# windscreen: the upper front of a slightly larger nose bubble
ws = blob((4.55, 4.15, 3.75), R(0, 0.3, -2.7), seg=20, rings=10)
bm = bmesh.new(); bm.from_mesh(ws.data)
c0 = R(0, 0.3, -2.7)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=c0 + Vector((0, 0, 0.2)), plane_no=(0, 0, 1), clear_inner=True)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=c0 + Vector((0, 0.9, 0)), plane_no=(0, 1, 0), clear_outer=True)
bm.to_mesh(ws.data); bm.free()
ws = mod(ws, "SOLIDIFY", thickness=0.08, offset=1)
ws_rim = []
# trim: a hot-pink band round the cabin's middle + round door window rims
band = cube((4.75, 6.15, 0.35), R(0, -0.15, 0.4), bev=0.17, seg=2)
# tail fin (white with a red tip) and a little tail rotor on the +X (Roblox) side
fin = blob((0.4, 1.7, 3.0), R(0, 2.0, 10.4), seg=16, rings=8)      # a swept-back rounded fin
zc = R(0, 2.0, 10.4).z
for v in fin.data.vertices: v.co.y += (v.co.z - zc) * 0.45                    # lean it back
fin_tip = blob(0.55, R(0, 3.5, 11.05), seg=12, rings=6)                     # a gumdrop on the top
stab = blob((2.6, 1.1, 0.25), R(0, 1.0, 9.4), seg=14, rings=6)              # small tail wings
tr_hub = cyl_between(R(0.25, 1.8, 10.4), R(0.65, 1.8, 10.4), 0.25, verts=10)
tr_blades = [cube((0.12, 0.45, 2.6), R(0.6, 1.8, 10.4), bev=0.05, seg=1)]
tr_blades[0].rotation_euler = (0, 0, 0); applied(tr_blades[0])
# mast to the rotor (code draws blades at 0, 5.6, 2.4) + a gumdrop-shaped hub cap under them
mast = cyl_between(R(0, 0.9, 2.4), R(0, 5.4, 2.4), 0.32, verts=12)
collar = blob((1.6, 1.6, 0.8), R(0, 1.15, 2.4), seg=16, rings=6)
# skids: candy canes curling up at the front, licorice struts
skid_red, skid_white, struts = [], [], []
for x in (-2.3, 2.3):
    pts = [R(x, -2.2, z) for z in (3.4, 2.0, 0.6, -0.8, -2.2)]
    for k in range(1, 9):                                       # the curl at the front
        a = math.pi * k / 8
        pts.append(R(x, -2.2 + 0.55 * (1 - math.cos(a)), -2.2 - 0.55 * math.sin(a)))
    red, white = tube_striped(pts, 0.25, segs=8, stripe=0.7)
    skid_red.append(red); skid_white.append(white)
    for z in (-1.5, 1.5):
        struts.append(cyl_between(R(x * 0.95, -2.1, z), R(x * 0.78, -0.6, z), 0.17, verts=8))
# winch under the body (code: HookPoint 0, -2, 0): a red drum with white end caps
drum = cyl_between(R(-0.8, -1.3, 0), R(0.8, -1.3, 0), 0.7, verts=16)
caps = [cyl_between(R(sx * 0.8, -1.3, 0), R(sx * 0.95, -1.3, 0), 0.85, verts=16) for sx in (-1, 1)]
bracket = cube((0.5, 0.6, 0.8), R(0, -0.85, 0), bev=0.15, seg=1)
light = blob((0.7, 0.4, 0.5), R(0, -0.95, -4.3), seg=12, rings=6)
build("Caramel_Copter", {
    "Body_Player": ("Icing_White", [cabin, nose, boom, boom_end]),
    "Windscreen": ("Copter_Glass", [ws]),
    "Trim": ("Candy_PinkHot", [band, fin_tip, collar]),
    "Fin": ("Icing_White", [fin, stab]),
    "SkidRed": ("Candy_Cane_Red", skid_red + [drum]),
    "SkidWhite": ("Icing_White", skid_white + caps),
    "Dark": ("Licorice_Black", struts + [mast, bracket, tr_hub] + tr_blades),
    "Light": ("Candy_Gold", [light]),
}, "Copter")

# =========================== HOOK ===========================
# a candy-cane J: shank 1.8 up/down, the hook bends to Roblox +X and up (code: tip at +0.5, -0.9;
# curl at +1.1, -0.55). Built about the shank's middle, then dropped so its bottom is at z = 0.
HY = 1.369
pts = [R(0, y, 0, base=HY) for y in (0.9, 0.5, 0.1, -0.3, -0.6)]
for k in range(1, 13):
    a = math.pi * k / 12
    pts.append(R(0.55 - 0.55 * math.cos(a), -0.6 - 0.55 * math.sin(a), 0, base=HY))
pts.append(R(1.1, -0.3, 0, base=HY))
hr, hw = tube_striped(pts, 0.22, segs=10, stripe=0.6)
point = cyl_between(R(1.1, -0.3, 0, base=HY), R(1.1, 0.05, 0, base=HY), 0.22, verts=12, r2=0.04)   # the sharp end
eye = torus(0.28, 0.09, R(0, 1.2, 0, base=HY), maj=16, mnr=6, rot=(0, 90, 0))
cap = blob(0.5, R(0, 0.92, 0, base=HY), seg=12, rings=6)
build("Caramel_Hook", {"Red": ("Candy_Cane_Red", [hr]), "White": ("Icing_White", [hw, point]),
                       "Eye": ("Candy_Gold", [eye, cap])}, "Hook")

bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED")

# ---- preview (not saved) ----
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1000, 600
w = bpy.data.worlds.new("W"); w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.85, 0.93, 0.98, 1); sc.world = w
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.5; sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
# show the player tint as pink in the preview only
pb = M["Icing_White"].copy(); pb.name = "PreviewTint"
next(n for n in pb.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (1.0, 0.55, 0.15, 1)
bpy.data.objects["Copter_Body_Player"].data.materials[0] = pb
bpy.data.objects["Caramel_Hook"].location = (-9, 0, 0); bpy.data.objects["Caramel_Hook"].scale = (2, 2, 2)
cd = bpy.data.cameras.new("C"); cd.lens = 40; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
for fn, ctr, dv, dist in (("copter.png", Vector((-2, 2, 2.5)), Vector((-0.8, -1, 0.45)), 26),
                          ("copter_back.png", Vector((0, 3, 2.5)), Vector((0.9, 0.8, 0.5)), 24)):
    dv = dv.normalized(); cam.location = ctr + dv * dist; cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(PREV, fn); bpy.ops.render.render(write_still=True)
