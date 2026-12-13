# Region_TaffyTower (Board/CandyPathTiles.blend) updated for Taffy Tower Fling (2026-12-06):
# removes the old pointed twisted tower (with its balcony, rail, windows, door, lollipop disc), the taffy-pull
# hook machine with its hose, and the rope ring; adds the minigame's tower (tower_lib.py, scale 0.4, door
# facing +X), the slingshot on its deck (scale 0.4, aimed +X) and a candy fish flying off it with a puff trail.
# Only Region_TaffyTower changes. blender -b CandyPathTiles.blend --python build_region.py -- <Taffy.blend> <palette.blend> <preview_dir>
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

TAFFY, PALETTE, PREV = sys.argv[sys.argv.index("--") + 1:][:3]
HERE = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("--python") + 1]))
exec(open(os.path.join(HERE, "tower_lib.py")).read())
sc = bpy.context.scene
reg = bpy.data.objects["Region_TaffyTower"]; RL = reg.matrix_world.translation.copy()
T = Vector((-2.0, 2.0)); HOOK = Vector((11.0, 2.8)); RING = Vector((9.5, -4.0)); GZ = 4.6
S = 0.4

# ---- 1. whole old objects ----
GONE = ["TowerPink", "TowerWhite", "WinFrame", "WinGlass", "WinMull", "Door", "DoorFrame", "DoorPlank", "DoorStep",
        "BalconyRail", "TaffyDisc", "DiscGold", "StrandP", "StrandW"]
for n in GONE:
    o = bpy.data.objects.get("RegTT_" + n)
    if o: bpy.data.objects.remove(o, do_unlink=True)

# ---- 2. old pieces inside the combined meshes (by loose island) ----
removed = []
for n in ("Mint", "Gold", "Lilac", "Pink", "White"):
    o = bpy.data.objects["RegTT_" + n]; mw = o.matrix_world
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    seen, kill = set(), []
    for v in bm.verts:
        if v in seen: continue
        isl, stack = [], [v]; seen.add(v)
        while stack:
            x = stack.pop(); isl.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); stack.append(y)
        ws = [mw @ x.co - RL for x in isl]
        a = Vector([min(w[i] for w in ws) for i in range(3)]); b = Vector([max(w[i] for w in ws) for i in range(3)])
        c, sz = (a + b) / 2, b - a
        tower = (c.xy - T).length < 9.5 and n in ("Mint", "Gold")
        hook = (c.xy - HOOK).length < 3.5 and n in ("Mint", "Gold", "Lilac")
        ring = (c.xy - RING).length < 1.5 and sz.x > 5 and n in ("Pink", "White")
        hose = n == "Pink" and sz.z > 10 and (c.xy - Vector((7.9, 2.6))).length < 1.5
        if tower or hook or ring or hose:
            kill += isl; removed.append((n, tuple(round(q, 1) for q in c)))
    bmesh.ops.delete(bm, geom=list(set(kill)), context="VERTS")
    bm.to_mesh(o.data); bm.free()
print("REMOVED", len(removed), removed)

# ---- 3. the new tower ----
C = RL + Vector((T.x, T.y, GZ))
parts = make_tower(C, S, segs=36, rings=20, drips=18, rim=12, door_dir=(1, 0))
DECK_TOP = C.z + 82 * S

# ---- 4. slingshot on the deck + a fish flying off it ----
with bpy.data.libraries.load(TAFFY, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n in ("Taffy_Slingshot", "Candy_Fish") or n.startswith(("Slingshot_", "Fish_"))]
lib = {o.name: o for o in dst.objects}
def place(rootname, prefix, scale, M):
    root = lib[rootname]; out = []
    for n, o in lib.items():
        if not n.startswith(prefix): continue
        sc.collection.objects.link(o)
        local = root.matrix_world.inverted() @ o.matrix_world
        o.parent = None; o.matrix_world = M @ Matrix.Scale(scale, 4) @ local
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        out.append(o)
    return out
SL_AT = C + Vector((4 * S, 0, 0)); SL_AT.z = DECK_TOP
sling = place("Taffy_Slingshot", "Slingshot_", S, Matrix.Translation(SL_AT) @ Matrix.Rotation(-math.pi / 2, 4, "Z"))
LAUNCH = SL_AT + Vector((0, 0, 10 * S))
FS = 0.6
FISH_AT = LAUNCH + Vector((16, 0, 7))             # body centre, nose to +X, tilted up
fish = place("Candy_Fish", "Fish_", FS, Matrix.Translation(FISH_AT) @ Matrix.Rotation(math.radians(-18), 4, "Y")
             @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation((0, 0, -0.933 * FS)))
trail = []
tail = FISH_AT - Vector((2.2, 0, 0.6)); mid = (LAUNCH + tail) / 2 + Vector((0, 0, 3.0))
for i, t in enumerate((0.2, 0.38, 0.55, 0.7, 0.84)):
    p = (1 - t) ** 2 * LAUNCH + 2 * (1 - t) * t * mid + t * t * tail
    trail.append(_sphere(0.3 + 0.12 * i, p, seg=16, rings=8))
for o in lib.values():
    if o.type == "EMPTY": bpy.data.objects.remove(o, do_unlink=True)

# ---- 5. join by material under the region, with region names ----
def mat(name):
    m = bpy.data.materials.get(name)
    if m is None:
        with bpy.data.libraries.load(PALETTE, link=False) as (s2, d2): d2.materials = [name]
        m = bpy.data.materials[name]
    return m
groups = {
    "RegTT_TowerPink": ("Taffy_Pink", parts["Taffy_Pink"]),
    "RegTT_TowerWhite": ("Icing_White", parts["Icing_White"]),
    "RegTT_Deck": ("Marshmallow_Pink", parts["Marshmallow_Pink"]),
    "RegTT_Door": ("Choc_Milk", parts["Choc_Milk"]),
    "RegTT_DoorFrame": ("Candy_Gold", parts["Candy_Gold"]),
    "RegTT_SlingFrame": ("Candy_PinkHot", [o for o in sling if "Frame" in o.name]),
    "RegTT_SlingWhite": ("Icing_White", [o for o in sling if "Frame" not in o.name]),
    "RegTT_Fish": ("Gummy_Red", [o for o in fish if "_Tint" in o.name]),
    "RegTT_FishEyes": ("Icing_White", [o for o in fish if "Eyes" in o.name] + trail),
    "RegTT_FishPupils": ("Licorice_Black", [o for o in fish if "Pupils" in o.name]),
}
made = []
for name, (mname, objs) in groups.items():
    m = mat(mname)
    for o in objs: o.data.materials.clear(); o.data.materials.append(m)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    j = bpy.context.active_object; j.name = name; j.data.name = name
    mw = j.matrix_world.copy(); j.parent = reg; j.matrix_world = mw
    made.append(j)
for m in list(bpy.data.materials):
    if m.users == 0 and "." in m.name: bpy.data.materials.remove(m)
tris = sum(len(p.vertices) - 2 for o in reg.children_recursive if o.type == "MESH" for p in o.data.polygons)
print("REGION", [o.name for o in made], "new tris", sum(len(p.vertices) - 2 for o in made for p in o.data.polygons), "region tris", tris)
bpy.ops.wm.save_mainfile(); print("SAVED")

# ---- preview (not saved) ----
keep = set(reg.children_recursive)
for o in bpy.data.objects:
    if o.type == "MESH": o.hide_render = o not in keep or "Slot" in o.name
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1000, 700
cd = bpy.data.cameras.new("C"); cd.lens = 35; cam = bpy.data.objects.new("CC", cd); sc.collection.objects.link(cam); sc.camera = cam
for fn, ctr, dv, dist in (("region_taffy.png", RL + Vector((4, 0, 20)), Vector((0.6, -1, 0.6)), 100),
                          ("region_taffy_top.png", LAUNCH + Vector((7, 0, 0)), Vector((0.2, -1, 0.3)), 30)):
    dv = dv.normalized(); cam.location = ctr + dv * dist; cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(PREV, fn); bpy.ops.render.render(write_still=True)
