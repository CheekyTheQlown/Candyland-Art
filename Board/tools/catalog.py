# catalog.py: a picture and a list of every board map model, so nobody has to open 15 files to find one.
#
#   blender -b --factory-startup --python Board/tools/catalog.py            all files
#   blender -b --factory-startup --python Board/tools/catalog.py -- Common  one picture (the list is always complete)
#
# Writes Board/Catalog/<File>.jpg (every model with its name) and Board/Catalog/README.md (sizes, triangles, where used).
# Run it after kit.py build when models were added, renamed or reshaped. It only reads the .blend files.
# placed.json = how often and how big each model stands on the board in Studio (a snapshot; its date is in the list).
import bpy, sys, json, math, pathlib, datetime
from mathutils import Matrix, Vector

BOARD = pathlib.Path(__file__).resolve().parent.parent
OUT = BOARD / "Catalog"; OUT.mkdir(exist_ok=True)
KIT = json.loads((BOARD / "kit.json").read_text())
PLACED = json.loads((BOARD / "placed.json").read_text()) if (BOARD / "placed.json").exists() else {}
PLACED_ON = "2026-12-13"
COLS, CELL, PIXELS = 7, 1.0, 230      # models per row; picture pixels per cell
only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def picture(path, names):
    bpy.ops.wm.open_mainfile(filepath=str(path)); S = bpy.context.scene; bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    look = Matrix.Rotation(math.radians(68), 3, "X"); right, up = look @ Vector((1, 0, 0)), look @ Vector((0, 1, 0))
    made = []; roots = {o.name: o for o in bpy.data.objects if o.parent is None and o.library is None}
    for i, n in enumerate(names):
        root = roots[n]; parts = [o for o in [root, *root.children_recursive] if o.type == "MESH" and len(o.data.polygons) and not o.hide_render]
        back = Matrix.Translation(-root.matrix_world.translation); turn = Matrix.Rotation(math.radians(-28), 4, "Z"); copies = []
        for o in parts:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
            for k, sl in enumerate(o.material_slots):
                if k < len(me.materials): me.materials[k] = sl.material
            me.transform(turn @ back @ o.matrix_world); copies.append(me)
        pts = [v.co for me in copies for v in me.vertices]
        a = [(p.dot(right), p.dot(up)) for p in pts]; x0, x1 = min(p[0] for p in a), max(p[0] for p in a); y0, y1 = min(p[1] for p in a), max(p[1] for p in a)
        k = .80 / max(x1 - x0, (y1 - y0) * 1.12, 1e-6)
        mid = right * (i % COLS * CELL) - up * (i // COLS * CELL * 1.12)
        shift = Matrix.Translation(mid - (right * (x0 + x1) / 2 + up * (y0 + y1) / 2) * k) @ Matrix.Scale(k, 4)
        for me in copies: ob = bpy.data.objects.new("CAT", me); ob.matrix_world = shift; made.append(ob)
        t = bpy.data.curves.new("CATT", "FONT"); t.body = n; t.align_x = "CENTER"; t.size = min(.095, 1.55 / max(len(n), 1)); ob = bpy.data.objects.new("CATT", t)
        ob.matrix_world = Matrix.Translation(mid - up * .53 + look @ Vector((0, 0, 5))) @ look.to_4x4()
        m = bpy.data.materials.get("CATInk") or bpy.data.materials.new("CATInk"); m.diffuse_color = (.08, .03, .05, 1); t.materials.append(m); made.append(ob)
    for m in bpy.data.materials:                                       # the preview renderer uses the viewport color
        b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None) if m.node_tree and m.name != "CATInk" else None
        if b: m.diffuse_color = b.inputs["Base Color"].default_value
    N = bpy.data.scenes.new("CAT"); rows = math.ceil(len(names) / COLS); w, h = COLS * CELL, rows * CELL * 1.12
    for ob in made: N.collection.objects.link(ob)
    cam = bpy.data.objects.new("CATCam", bpy.data.cameras.new("CATCam")); N.collection.objects.link(cam); N.camera = cam
    cam.data.type = "ORTHO"; cam.data.ortho_scale = max(w, h); cam.data.clip_end = 500
    cam.matrix_world = Matrix.Translation(right * (w / 2 - .5) - up * (h / 2 - .53) + look @ Vector((0, 0, 100))) @ look.to_4x4()
    r = N.render; r.engine = "BLENDER_WORKBENCH"; r.resolution_x, r.resolution_y = int(w * PIXELS), int(h * PIXELS); r.film_transparent = False
    sh = N.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_backface_culling = False
    N.world = bpy.data.worlds.new("CATWorld"); N.world.color = (.9, .88, .92); sh.background_type = "WORLD"
    N.view_settings.view_transform = "Standard"; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 88; N.view_settings.exposure = .7
    r.filepath = str(OUT / (path.stem + ".jpg")); bpy.ops.render.render(write_still=True, scene=N.name); print("CAT", path.stem, len(names))


files = {}
for n, m in KIT.items(): files.setdefault(m["file"], []).append(n)
for f, names in files.items():
    if not only or f in only:
        path = BOARD / "Kit" / f"{f}.blend"; picture(path if path.exists() else BOARD / f"{f}.blend", sorted(x for x in names if not x.startswith("Ground_")))

L = ["# Every model of the board map", "",
     "Generated by `Board/tools/catalog.py` (don't edit by hand). Sizes are in Blender metres = studs at **kit size**; the board shows them",
     f"bigger: see *on the board* (how many copies x how much bigger, measured in Studio on {PLACED_ON}). How to change a model: [../README.md](../README.md).", ""]
for f in sorted(files, key=lambda x: (x != "Common", x)):
    names = sorted(x for x in files[f] if not x.startswith("Ground_"))
    L += [f"## {f} ({len(names)})", "", f"![{f}]({f}.jpg)", "", "| Model | Size W x H x D | Triangles | Colors | On the board |", "|---|---|---|---|---|"]
    for n in names:
        ps = KIT[n]["parts"].values(); lo = [min(p["center"][i] - p["size"][i] / 2 for p in ps) for i in range(3)]; hi = [max(p["center"][i] + p["size"][i] / 2 for p in ps) for i in range(3)]
        mono = len(ps) == 1 and next(iter(ps))["color"] != "#FFFFFF"; c = PLACED.get(n)
        big = f"{c[0]} x {c[1]:g}" + (f" to {c[2]:g}" if c[2] - c[1] > .06 else "") if c else "not placed"
        L.append(f"| {n} | {' x '.join(f'{b - a:.2g}' if b - a < 10 else f'{b - a:.0f}' for a, b in zip(lo, hi))} | {sum(p['tris'] for p in ps):,} | {'one: ' + next(iter(ps))['color'] + ' (recolor in Studio)' if mono else 'painted in'} | {big} |")
    L.append("")
(OUT / "README.md").write_text("\n".join(L), encoding="utf-8", newline="\n"); print("CAT list", sum(len(v) for v in files.values()))
