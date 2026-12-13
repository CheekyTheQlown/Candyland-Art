# kit.py: from Blender to Roblox for the board map. ONE command; only what changed is exported.
#
#   blender -b --factory-startup --python Board/tools/kit.py -- build      what changed since the last upload?
#   blender -b --factory-startup --python Board/tools/kit.py -- done       after the packs are in Studio
#
# build  opens every kit file, finds the models whose shape or colors changed, and writes
#          Board/Upload/<File>.fbx                    only the changed models (one upload per file that changed)
#          <game>/board/src/ServerStorage/KitData.json   sizes, colors, settings of every model (Rojo syncs it)
#          Board/kit.json                             the list: every model, its version, what is live in Roblox
# done   marks the exported versions as live.
# In Studio: ServerStorage.MapKit.pull({ asset ids }). Every placed copy updates in place. Step by step: Board/README.md.
#
# What is a model:
#   Kit/*.blend      each object in the collection "Models" (its origin = the pivot; up +Z, front -Y, 1 m = 1 stud).
#                    Use as many materials as you like: the colors are painted into the mesh, so any object is ONE
#                    part in Roblox. A model with one material stays plain, so Studio can give each copy its own color.
#                    Custom property see_through = 1: its Gummy_ materials become a second, see-through part.
#   Kit/<Region>     the collection "Ground" = the model Ground_<Region>: one part per object (players walk on these).
#   Tiles, Landmarks each top-level Empty or mesh.
# Two models with exactly the same shape (the colored tiles) share one mesh in Roblox.
import bpy, os, sys, re, json, hashlib, pathlib
import numpy as np
from mathutils import Matrix

BOARD = pathlib.Path(__file__).resolve().parent.parent
GAME = pathlib.Path(os.environ.get("CANDYLAND_GAME") or BOARD.parent.parent / "Candyland")   # the game repo: beside the art repo, or set CANDYLAND_GAME
LIST, UP = BOARD / "kit.json", BOARD / "Upload"
FILES = [*sorted((BOARD / "Kit").glob("*.blend")), BOARD / "Tiles.blend", BOARD / "Landmarks.blend"]
NOT_USED = {"GummySlide", "Cocoa_B_Tile", "Cocoa_C_Tile", "Decor_CandyCane"}   # in Landmarks.blend, but the board has other versions
MAX_TRIS = 20000                                       # Roblox's limit for one mesh
SKIP = re.compile(r"^(Ref[A-Z]*_|World_Ref|Preview_|Blockout)")


def rgb(mat):
    c = mat.diffuse_color
    b = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if mat.node_tree else None
    if b: c = b.inputs["Base Color"].default_value
    return tuple(12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055 for x in (max(0., min(1., v)) for v in c[:3]))


def hexa(c): return "#" + "".join("%02X" % round(x * 255) for x in c)


def sheets(V, F):
    """has thin sheets (sails, leaves)? Roblox must draw those from both sides"""
    par = list(range(len(V)))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    edges = {}
    for q in F:
        for a, b in zip(q, q[1:] + q[:1]):
            edges[(min(a, b), max(a, b))] = edges.get((min(a, b), max(a, b)), 0) + 1
            if f(a) != f(b): par[f(a)] = f(b)
    n, o = {}, {}
    for (a, _), c in edges.items():
        r = f(a); n[r] = n.get(r, 0) + 1; o[r] = o.get(r, 0) + (c == 1)
    return any(o[r] / n[r] > .3 for r in n)


def bake(objs, origin, see):
    """the meshes of objs as one or two parts: {part name: arrays}"""
    out, dg = {}, bpy.context.evaluated_depsgraph_get()
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh(); M = np.array(Matrix.Translation(-origin) @ o.matrix_world)
        co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        no = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get("vector", no); no = no.reshape(-1, 3) @ np.linalg.inv(M[:3, :3])
        no /= np.linalg.norm(no, axis=1, keepdims=True) + 1e-12; flip = np.linalg.det(M[:3, :3]) < 0
        for p in me.polygons:
            mat = o.material_slots[p.material_index].material; name = "See" if see and mat.name.startswith("Gummy_") else "Solid"
            d = out.setdefault(name, dict(V=[], F=[], N=[], C=[], ix={}, mats=[])); li = list(p.loop_indices)
            if flip: li.reverse()
            f = []
            for l in li:
                k = (o.name, me.loops[l].vertex_index)
                if k not in d["ix"]: d["ix"][k] = len(d["V"]); d["V"].append(co[k[1]])
                f.append(d["ix"][k]); d["N"].append(no[l])
            if mat.name not in d["mats"]: d["mats"].append(mat.name)
            d["F"].append(tuple(f)); d["C"].append(rgb(mat))
        e.to_mesh_clear()
    return out


def models():
    """-> name, {part: arrays}, walk"""
    S = bpy.context.scene; bpy.context.view_layer.update()
    def real(o): return o.type == "MESH" and len(o.data.polygons) and not o.hide_render and not SKIP.match(o.name) and not any(SKIP.match(c.name) for c in o.users_collection)
    if "Models" in bpy.data.collections:
        for o in bpy.data.collections["Models"].objects:
            if o.parent is None: yield o.name, bake([x for x in [o, *o.children_recursive] if real(x)], o.matrix_world.translation, o.get("see_through")), False
        if "Ground" in bpy.data.collections:
            zero = Matrix().translation; parts = {}
            for o in bpy.data.collections["Ground"].objects: parts[o.name.replace(".", "_")] = bake([o], zero, False)["Solid"]
            yield "Ground_" + pathlib.Path(bpy.data.filepath).stem, parts, True
    else:
        for o in S.objects:
            if o.parent is None and o.name not in NOT_USED:
                ms = [x for x in [o, *o.children_recursive] if real(x)]
                if ms: yield o.name, bake(ms, o.matrix_world.translation, o.get("see_through")), False


def describe(d, ground, part):
    V = np.array(d["V"]); lo, hi = V.min(0), V.max(0); c, s = (lo + hi) / 2, hi - lo; mono = len(set(d["C"])) == 1
    tris = sum(len(f) - 2 for f in d["F"]); assert tris <= MAX_TRIS, f"{part}: {tris} triangles, Roblox allows {MAX_TRIS}: split it or simplify it"
    h = hashlib.md5(np.round(V - c, 4).tobytes() + repr(d["F"]).encode() + np.round(np.array(d["N"]), 2).tobytes())
    if not mono: h.update(repr([hexa(x) for x in d["C"]]).encode())
    return {"mesh": h.hexdigest()[:10], "center": [round(float(x), 4) for x in (-c[0], c[2], c[1])], "size": [round(float(x), 4) for x in (s[0], s[2], s[1])],
            "color": hexa(d["C"][0]) if mono else "#FFFFFF", "see": part == "See", "thin": sheets(d["V"], d["F"]) and not (ground and part.startswith("Ground")), "tris": tris}


def mesh_object(name, d):
    me = bpy.data.meshes.new(name); V = np.array(d["V"]); me.from_pydata((V - (V.min(0) + V.max(0)) / 2).tolist(), [], d["F"])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if len(set(d["C"])) > 1:
        a = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
        for p, c in zip(me.polygons, d["C"]):
            for l in p.loop_indices: a.data[l].color_srgb = (*c, 1)
    me.normals_split_custom_set(d["N"]); o = bpy.data.objects.new(name, me); return o


def build():
    assert (GAME / "board/src/ServerStorage").is_dir(), f"the game repo is not at {GAME}: set the environment variable CANDYLAND_GAME to its folder"
    old = json.loads(LIST.read_text()) if LIST.exists() else {}
    live = {p["mesh"] for m in old.values() if m.get("live") for p in m["parts"].values()}   # meshes Roblox already has
    new, sent = {}, {}; UP.mkdir(exist_ok=True)
    for f in UP.glob("*.fbx"): f.unlink()
    for path in FILES:
        bpy.ops.wm.open_mainfile(filepath=str(path)); out = []
        for name, parts, walk in models():
            assert name not in new, f"two models are called {name}"
            assert re.fullmatch(r"\w+", name), f"{path.stem}: '{name}': use only letters, digits and _ in model names"
            info = {n: describe(d, walk, n) for n, d in parts.items()}
            ver = hashlib.md5(json.dumps(info, sort_keys=True).encode()).hexdigest()[:8]; was = old.get(name, {})
            new[name] = {"file": path.stem, "version": ver, "live": was.get("live"), "walk": walk, "parts": info}
            for n, i in info.items():
                if i["mesh"] not in live and i["mesh"] not in sent: sent[i["mesh"]] = f"{name}__{n}"; out.append((sent[i["mesh"]], parts[n]))
        if out:
            objs = [mesh_object(n, d) for n, d in out]
            for o in objs: bpy.context.scene.collection.objects.link(o)
            bpy.ops.object.select_all(action="DESELECT")
            for o in objs: o.select_set(True)
            bpy.ops.export_scene.fbx(filepath=str(UP / (path.stem + ".fbx")), use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE",
                global_scale=.01, apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", axis_forward="-Z", axis_up="Y", colors_type="SRGB", bake_anim=False, add_leaf_bones=False)
            print("KIT UPLOAD", path.stem, len(out), "meshes:", ", ".join(n for n, _ in out[:12]), "..." if len(out) > 12 else "")
    for n in sorted(set(old) - set(new)): print("KIT GONE", n, "(no longer in Blender; placed copies stay in Studio)")
    ch = [n for n in new if new[n]["version"] != new[n]["live"]]
    LIST.write_text("{\n" + ",\n".join(f" {json.dumps(n)}: {json.dumps(new[n])}" for n in sorted(new)) + "\n}\n")
    data = {n: {k: m[k] for k in ("file", "version", "walk", "parts")} for n, m in new.items()}
    (GAME / "board/src/ServerStorage/KitData.json").write_text("{\n" + ",\n".join(f" {json.dumps(n)}: {json.dumps(data[n])}" for n in sorted(data)) + "\n}\n")
    print("KIT", len(new), "models,", len(ch), "changed,", len({p["mesh"] for m in new.values() for p in m["parts"].values()}), "meshes,", sum({p["mesh"]: p["tris"] for m in new.values() for p in m["parts"].values()}.values()), "triangles stored")


def done():
    m = json.loads(LIST.read_text())
    for x in m.values(): x["live"] = x["version"]
    LIST.write_text("{\n" + ",\n".join(f" {json.dumps(n)}: {json.dumps(m[n])}" for n in sorted(m)) + "\n}\n"); print("KIT all", len(m), "models are live")


{"build": build, "done": done}[sys.argv[sys.argv.index("--") + 1]]()
