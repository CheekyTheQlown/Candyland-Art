# One-off (2026-12-12, Gumdrop): split the old all-in-one board file (now Board/Archive/CandyPathTiles.blend)
# into one file per piece. Kept as the record of how the pieces were made; normal work never needs it again
# (running it again OVERWRITES the split files with the old art).
#
#   blender -b <CandyPathTiles.blend> --factory-startup --python split_board.py -- <Board folder> <target>
#   target: props | tiles | landmarks | pawns | region:<Name> | map      (run in that order)
#
# Reused props: a loose piece of >= MIN_TRIS triangles that appears >= MIN_COUNT times (same shape; moved,
# turned or stretched) is stored once in Props.blend; regions hold "Use_*" objects that link to that mesh.
import bpy, bmesh, sys, os, json, math, collections
import numpy as np
from mathutils import Matrix, Vector

MIN_TRIS, MIN_COUNT, FIT = 90, 4, 0.01
OUT, TARGET = sys.argv[sys.argv.index("--") + 1:][:2]
D = bpy.data
REGIONS = sorted(o.name for o in D.objects if o.name.startswith("Region_"))
TILES = ["Tile_Red", "Tile_Orange", "Tile_Yellow", "Tile_Green", "Tile_Blue", "Tile_Purple", "Tile_Finish",
         "Tile_LoseATurn", "Tile_Bitten_Red", "Tile_Bitten_Blue"]
LANDMARKS = ["Start_Pedestal", "Tile_MarshmallowMeadow", "Cocoa_A_Tile", "Cocoa_B_Tile", "Cocoa_C_Tile",
             "Tile_JellybeanJunction", "Tile_TaffyTower", "Tile_DonutFactory", "Tile_CaramelCove",
             "SprinkleBridge", "GummySlide", "Decor_CandyCane"]
PAWNS = ["Pawns", "PawnConcepts", "PremiumPawns"]


def islands(me):
    n = len(me.vertices); p = list(range(n))
    def f(x):
        while p[x] != x: p[x] = p[p[x]]; x = p[x]
        return x
    for e in me.edges:
        a, b = f(e.vertices[0]), f(e.vertices[1])
        if a != b: p[max(a, b)] = min(a, b)
    vs = collections.defaultdict(list); fc = collections.defaultdict(list)
    for i in range(n): vs[f(i)].append(i)
    for q in me.polygons: fc[f(q.vertices[0])].append(q)
    for r, v in vs.items():
        m = {x: i for i, x in enumerate(v)}
        yield v, fc[r], tuple(tuple(m[x] for x in q.vertices) for q in fc[r])


def find_props():
    """-> [{name, mat, verts (centred template), src (object, polygon indices), uses: [(region, object, verts, 4x4)]}]"""
    groups = collections.defaultdict(list)
    for reg in REGIONS:
        for o in sorted(D.objects[reg].children_recursive, key=lambda o: o.name):
            if o.type != "MESH" or "_Slot_" in o.name or len([s for s in o.data.materials if s]) != 1: continue
            co = np.array([o.matrix_world @ v.co for v in o.data.vertices])
            for v, polys, key in islands(o.data):
                if sum(len(q) - 2 for q in key) >= MIN_TRIS:
                    groups[(len(v), key, o.data.materials[0].name)].append((reg, o.name, v, co[v], [q.index for q in polys]))
    out, names = [], collections.Counter()
    for (nv, key, mat), rem in groups.items():
        while len(rem) >= MIN_COUNT:
            A = rem[0][3]; c = A.mean(0)
            U, s, Vt = np.linalg.svd(A - c, full_matrices=False)
            if s[2] < 1e-5 * s[0]: rem = rem[1:]; continue
            if np.linalg.det(Vt) < 0: Vt[2] *= -1
            T = (A - c) @ Vt.T
            T = T - (T.max(0) + T.min(0)) / 2      # centre = the middle of its box, like a Roblox MeshPart
            H = np.c_[T, np.ones(len(T))]; ok, bad = [], []
            for it in rem:
                B = it[3]; X = np.linalg.lstsq(H, B, rcond=None)[0]; M, t = X[:3].T, X[3]
                sc = np.linalg.norm(M, axis=0); R = M / sc
                good = (np.abs(H @ X - B).max() / np.ptp(B, axis=0).max() < FIT
                        and np.abs(R.T @ R - np.eye(3)).max() < .02 and np.linalg.det(M) > 0)
                if good:
                    u, _, w = np.linalg.svd(R); m = np.eye(4); m[:3, :3] = (u @ w) * sc; m[:3, 3] = t
                    ok.append((it[0], it[1], it[2], m))
                else: bad.append(it)
            if len(ok) >= MIN_COUNT:
                base = rem[0][1].split("_", 1)[1]; names[base] += 1
                out.append({"name": f"Prop_{base}_{names[base]:02d}", "mat": mat, "verts": T,
                            "src": (rem[0][1], rem[0][2], rem[0][4]), "uses": ok})
            rem = bad if ok else rem[1:]
    return out


def template_mesh(p):
    src = D.objects[p["src"][0]].data; me = src.copy(); me.name = p["name"]
    keep = set(p["src"][1]); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    order = {v: i for i, v in enumerate(p["src"][1])}
    for v in bm.verts:
        if v.index in order: v.co = Vector(p["verts"][order[v.index]])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context="VERTS")
    bm.to_mesh(me); bm.free(); me.update(); return me


def coll(name, parent=None):
    c = D.collections.new(name); (parent or bpy.context.scene.collection).children.link(c); return c


def move_to(c, root):
    for o in [root] + list(root.children_recursive):
        for x in list(o.users_collection): x.objects.unlink(o)
        c.objects.link(o)


def finish(path, keep):
    """delete every object not in keep, keep the sun for previews, purge, save"""
    sun = D.objects.get("Preview_Sun")
    for o in list(D.objects):
        if o not in keep and o != sun: D.objects.remove(o, do_unlink=True)
    if sun:
        for x in list(sun.users_collection): x.objects.unlink(sun)
        coll("Ref_Preview").objects.link(sun)
    for t in list(D.texts): D.texts.remove(t)
    for _ in range(4): D.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=True)
    if D.libraries:                       # links between the files must work on every PC
        bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
        assert all(l.filepath.startswith("//") for l in D.libraries)
    print("SAVED", path, len(D.objects), "objects")


def link_colls(path, names):
    with D.libraries.load(path, link=True, relative=False) as (a, b): b.collections = [n for n in a.collections if n in names]
    return {c.name: c for c in b.collections}


def stage(name, inst, matrix, c, **props):
    o = D.objects.new(name, None); o.instance_type = "COLLECTION"; o.instance_collection = inst
    o.empty_display_size = 1.0; o.matrix_world = matrix; c.objects.link(o)
    for k, v in props.items():
        if v is not None: o[k] = v
    return o


def group_file(path, roots):
    keep = set()
    for n in roots:
        r = D.objects[n]; c = coll(n); move_to(c, r); c.instance_offset = r.matrix_world.translation
        keep |= {r, *r.children_recursive}
    finish(path, keep)


if TARGET == "props":
    props = find_props(); root = D.objects.new("BoardProps", None); keep = {root}; c = coll("Props"); x = 0.0; c.objects.link(root)
    for p in props:
        o = D.objects.new(p["name"], template_mesh(p)); w = float(np.ptp(p["verts"], axis=0)[0])
        o.parent = root; o.location = (x + w / 2, 0, 0); x += w + 1; c.objects.link(o); keep.add(o)
    print("PROPS", len(props), "uses", sum(len(p["uses"]) for p in props))
    finish(os.path.join(OUT, "Props.blend"), keep)
elif TARGET == "tiles": group_file(os.path.join(OUT, "Tiles.blend"), TILES)
elif TARGET == "landmarks": group_file(os.path.join(OUT, "Landmarks.blend"), LANDMARKS)
elif TARGET == "pawns": group_file(os.path.join(OUT, "Pawns.blend"), PAWNS)
elif TARGET.startswith("region:"):
    reg = "Region_" + TARGET.split(":")[1]; root = D.objects[reg]
    with D.libraries.load(os.path.join(OUT, "Props.blend"), link=True, relative=False) as (a, b): b.meshes = list(a.meshes)
    linked = {m.name: m for m in b.meshes}; cut = collections.defaultdict(set); uses = []
    for p in find_props():
        n = 0
        for r, ob, verts, m in p["uses"]:
            if r != reg: continue
            n += 1; cut[ob] |= set(verts); uses.append((f"Use_{p['name'][5:]}_{n:03d}", p["name"], Matrix(m.tolist()), ob))
    c = coll(reg)
    for ob, verts in cut.items():
        o = D.objects[ob]; bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in verts], context="VERTS")
        left = len(bm.verts); bm.to_mesh(o.data); bm.free()
        if not left: D.objects.remove(o, do_unlink=True)
    for o in list(root.children_recursive):
        if "_Slot_" in o.name or o.name == "Meadow_Bridge_SprinkleAnchor": D.objects.remove(o, do_unlink=True)
    for nme, prop, m, ob in uses:
        o = D.objects.new(nme, linked[prop]); c.objects.link(o); o.parent = root
        o.matrix_world = m; o["prop"] = prop; o["from"] = ob
    for o in list(root.children_recursive):      # one material per mesh: Roblox parts have one color
        if o.type != "MESH" or len(o.data.materials) < 2: continue
        used = sorted({q.material_index for q in o.data.polygons})
        for i in used:
            mat = o.data.materials[i]; q = o if i == used[-1] else o.copy()
            q.data = o.data.copy(); bm = bmesh.new(); bm.from_mesh(q.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != i], context="FACES")
            for f in bm.faces: f.material_index = 0
            bm.to_mesh(q.data); bm.free(); q.data.materials.clear(); q.data.materials.append(mat)
            if len(used) > 1:
                if q is not o: q.name = f"{o.name}_{mat.name}"; q.data.name = q.name
            if q is not o: c.objects.link(q)
            print("SPLITMAT", q.name, mat.name, len(q.data.polygons))
    move_to(c, root); root.location = (0, 0, 0)
    finish(os.path.join(OUT, "Regions", reg[7:] + ".blend"), {root, *root.children_recursive})
elif TARGET == "map":
    TYPE = {10: "Tile_MarshmallowMeadow", 21: "Cocoa_A_Tile", 45: "Tile_JellybeanJunction", 73: "Tile_TaffyTower",
            82: "Tile_DonutFactory", 90: "Tile_CaramelCove", 58: "Tile_LoseATurn", 99: "Tile_Finish"}
    tiles = {**link_colls(os.path.join(OUT, "Tiles.blend"), TILES), **link_colls(os.path.join(OUT, "Landmarks.blend"), LANDMARKS)}
    rc, tc, sc = coll("Regions"), coll("Track"), coll("Shortcuts"); keep = set()
    for reg in REGIONS:
        l = link_colls(os.path.join(OUT, "Regions", reg[7:] + ".blend"), [reg])
        keep.add(stage("Stage_" + reg[7:], l[reg], D.objects[reg].matrix_world.copy(), rc))
    for o in list(D.objects):
        if "_Slot_" in o.name and "tile_index" in o.keys():
            i, col = o["tile_index"], o["tile_color"]; t = TYPE.get(i, "Tile_" + col)
            ref = next(r for r in D.objects if r.name.startswith("Ref") and r.get("tile_index") == i)
            keep.add(stage(f"Space_{i + 2:03d}", tiles[t], ref.matrix_world.copy(), tc, space=i + 2, color=col, tile=t,
                           region=next(r for r in REGIONS if o in D.objects[r].children_recursive)[7:]))
    st = D.objects["RefW_Start_Pedestal"].matrix_world.copy()
    keep.add(stage("Space_001", tiles["Start_Pedestal"], st, tc, space=1, color="Start", tile="Start_Pedestal", region="FrostingPlains"))
    br = D.objects["RefBR_SprinkleBridge_Cookie"].matrix_world.copy(); a = D.objects["Meadow_Bridge_SprinkleAnchor"]
    nums = {o.name: o["tile_index"] + 2 for o in D.objects if "_Slot_" in o.name and "tile_index" in o.keys()}
    keep.add(stage("Shortcut_SprinkleBridge", tiles["SprinkleBridge"], br, sc, from_space=nums[a["from_slot"]], to_space=nums[a["to_slot"]]))
    top = next(o for o in D.objects if "slide_to" in o.keys())      # the slide's art is the GummySlide region
    g = D.objects["Stage_GummySlide"]; g["from_space"] = nums[top.name]; g["to_space"] = top["slide_to"] + 2
    finish(os.path.join(OUT, "BoardMap.blend"), keep)
