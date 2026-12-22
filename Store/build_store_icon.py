# build_store_icon.py: the Roblox store icon (512 x 512) for Candyland, rendered in Blender.
# PenguinoDolphino 2026-12-22: "Create a store page game icon. Make it detailed, fun, chaotic, and colorful but on theme."
#
# What it builds (a fresh file, Store/StoreIcon.blend): the game's own board pieces and pets (appended from
# Board/IslandPieces.blend and Pets/IslandPets.blend) piled onto a frosted cake platform in front of a giant swirl
# lollipop and a candy sunburst, with gumballs, sprinkles, wrapped candies and stars flying everywhere.
# No words (docs/art/UI-STYLE.md: no words in art).
# Run in Blender (MCP execute_blender_code or the Text editor):  exec(open(r"<this file>").read())
# Then render: render() writes Store/StoreIcon_1024.png; GIMP finishes it (Store/README.md).
# Tuning: HEROES / PETS lists (which characters, where, how big), CONFETTI_COUNT, SEED, the colors in PAL.

import bpy, bmesh, math, random
from mathutils import Vector, Euler

BASE = r"C:\Users\Thursday\Documents\Projects\Candyland-Art"
OUT = BASE + r"\Store\StoreIcon_1024.png"
SEED = 7
CONFETTI_COUNT = 140

PAL = {
    "pink": "#FF4FA3", "hotpink": "#FF2E88", "mint": "#3DE0C0", "blue": "#3FA9FF", "yellow": "#FFD23F",
    "orange": "#FF8A2B", "purple": "#9B5CFF", "red": "#FF3B4E", "green": "#4CDB6B", "cream": "#FFF3E0",
    "white": "#FFFFFF", "sky1": "#7FD8FF", "sky2": "#FF9ED8", "choc": "#7A3E2B",
}

# (name, x, y, z, scale, turn degrees, tilt degrees): the camera looks down +Y from y = -9
HEROES = [
    ("Piece_CandyClown", 0.0, -0.6, 0.1, 3.9, 0, 0),
    ("Piece_Gumball", -2.9, -1.4, 0.1, 3.0, 25, 0),
    ("Piece_SugarKing", 3.0, -1.2, 0.1, 3.0, -25, 0),
    ("Piece_CupcakeKnight", -4.3, 1.4, 0.1, 2.4, 30, 8),
    ("Piece_PartyCake", 4.4, 1.5, 0.1, 2.4, -30, -8),
    ("Piece_Astronaut", -1.7, 1.8, 0.1, 2.2, 10, 0),
    ("Piece_GingerSoldier", 1.8, 1.9, 0.1, 2.2, -10, 0),
]
PETS = [
    ("Pet_RoyalGummy", -1.45, -3.0, 0.1, 0.95, 20, 0),
    ("Pet_MallowLamb", 1.5, -3.1, 0.1, 0.85, -20, 0),
    ("Pet_CrownUnicorn", -4.6, -2.2, 4.4, 1.15, 35, 18),
    ("Pet_BananaRocket", 4.7, -2.0, 4.6, 1.15, -40, -25),
    ("Pet_TaffyGull", 2.8, 2.5, 7.3, 0.8, -20, 10),
    ("Pet_FizzFrog", -2.9, 2.4, 7.2, 0.8, 30, -12),
]


def hexcol(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x ** 2.2 for x in c] + [a]  # sRGB -> linear


_mats = {}


def mat(key, rough=0.35, emit=0.0, metal=0.0, trans=0.0):
    k = (key, rough, emit, metal, trans)
    if k in _mats:
        return _mats[k]
    m = bpy.data.materials.new("Icon_" + key)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    col = hexcol(PAL.get(key, key))
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit > 0:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = emit
    if trans > 0:
        b.inputs["Transmission Weight"].default_value = trans
    m.diffuse_color = col
    _mats[k] = m
    return m


# shapes without bpy.ops (operators need a window context the MCP call doesn't always have)
def _shape(kind, kw):
    bm = bmesh.new()
    if kind == "sphere":
        bmesh.ops.create_uvsphere(bm, u_segments=kw.get("segments", 24), v_segments=kw.get("ring_count", 12), radius=kw["radius"])
    elif kind == "cylinder":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=kw.get("vertices", 32), radius1=kw["radius"], radius2=kw["radius"], depth=kw["depth"])
    elif kind == "cone":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=kw.get("vertices", 32), radius1=kw["radius1"], radius2=0, depth=kw["depth"])
    elif kind == "star":  # a puffy 5-point star
        r1, r2, d = kw["radius1"], kw["radius1"] * 0.45, kw["depth"]
        top = []
        for i in range(10):
            a = math.pi / 2 + i * math.pi / 5
            r = r1 if i % 2 == 0 else r2
            top.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0)))
        f = bm.faces.new(top)
        ext = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, 0, d), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    elif kind == "plane":
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=kw.get("size", 1) / 2)
    me = bpy.data.meshes.new(kind)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = kind not in ("plane", "star")
    return me


def obj(kind, name, loc, material, **kw):
    me = _shape(kind, kw)
    me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    bpy.data.collections["Set"].objects.link(o)
    o.location = loc
    if "rotation" in kw:
        o.rotation_euler = kw["rotation"]
    return o


def append_root(blend, root_name):
    with bpy.data.libraries.load(BASE + blend) as (src, dst):
        dst.objects = list(src.objects)
    keep = None
    for o in dst.objects:
        if o is None:
            continue
        if o.name == root_name or o.name.startswith(root_name + "."):
            keep = o
    return dst.objects, keep


def place_group(all_objs, name, x, y, z, s, turn, tilt):
    """Move a character (its root object and children) so its bottom centre sits at (x, y, z), scaled and turned."""
    from mathutils import Matrix
    root = bpy.data.objects.get(name)
    parts = [root] + list(root.children_recursive)
    col = bpy.data.collections["Cast"]
    for p in parts:
        if p.name not in col.objects:
            col.objects.link(p)
    bpy.context.view_layer.update()
    pts = []
    for p in parts:
        if p.type == "MESH":
            pts += [p.matrix_world @ Vector(c) for c in p.bound_box]
    mn = Vector([min(q[i] for q in pts) for i in range(3)])
    mx = Vector([max(q[i] for q in pts) for i in range(3)])
    bottom = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    rot = Euler((math.radians(tilt * 0.3), math.radians(tilt), math.radians(turn)), "XYZ").to_matrix().to_4x4()
    m = Matrix.Translation((x, y, z)) @ rot @ Matrix.Scale(s, 4) @ Matrix.Translation(-bottom)
    root.matrix_world = m @ root.matrix_world


def build():
    random.seed(SEED)
    # start from nothing (no bpy.ops: see _shape)
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.collections):
        for item in list(coll):
            coll.remove(item)
    _mats.clear()
    scn = bpy.context.scene
    for name in ("Cast", "Set"):
        scn.collection.children.link(bpy.data.collections.new(name))

    # the characters: append both files, keep only the picked ones
    for blend, picks in ((r"\Board\IslandPieces.blend", HEROES), (r"\Pets\IslandPets.blend", PETS)):
        objs, _ = append_root(blend, "x")
        wanted = set()
        for row in picks:
            r = bpy.data.objects[row[0]]
            wanted |= {r.name} | {c.name for c in r.children_recursive}
            r.parent = None
        for o in objs:
            if o and o.name not in wanted:
                bpy.data.objects.remove(o, do_unlink=True)
        for row in picks:
            place_group(None, *row)

    # cake platform: two tiers of frosting with drips and a candle ring of gumballs
    obj("cylinder", "Cake", (0, 0.6, -0.9), mat("cream", 0.5), radius=5.6, depth=1.8, vertices=96)
    obj("cylinder", "Frosting", (0, 0.6, -0.02), mat("pink", 0.25), radius=5.75, depth=0.3, vertices=96)
    for i in range(28):
        a = i / 28 * math.tau
        r = 5.72
        d = obj("sphere", "Drip", (math.cos(a) * r, 0.6 + math.sin(a) * r, -0.35 - random.random() * 0.4),
                mat("pink", 0.25), radius=0.32, segments=16, ring_count=8)
        d.scale = (1, 1, 1.8 + random.random())
    cols = ["red", "yellow", "blue", "mint", "purple", "orange", "green"]
    for i in range(22):
        a = i / 22 * math.tau
        obj("sphere", "RimBall", (math.cos(a) * 5.35, 0.6 + math.sin(a) * 5.35, 0.3),
            mat(cols[i % len(cols)], 0.15), radius=0.36, segments=20, ring_count=10)

    # giant swirl lollipop behind (a flat spiral of stripes)
    stick = obj("cylinder", "LolliStick", (0, 7.8, 2), mat("white", 0.3), radius=0.35, depth=10)
    for k in range(9, 0, -1):
        obj("cylinder", "Lolli%d" % k, (0, 7.2 + k * 0.03, 7.2), mat(["hotpink", "white", "yellow", "mint", "purple"][k % 5], 0.2),
            radius=k * 0.62, depth=0.4, vertices=96, rotation=(math.radians(90), 0, 0))
    # candy canes and side lollipops
    for sx in (-1, 1):
        obj("cylinder", "Cane", (sx * 6.4, 3.5, 1.5), mat("red", 0.25), radius=0.28, depth=7, rotation=(0, math.radians(-sx * 12), 0))
        for k in range(5, 0, -1):
            obj("cylinder", "SideLolli", (sx * 6.6, 4.0 + k * 0.03, 5.3), mat(["blue", "white", "mint", "yellow", "pink"][k % 5], 0.2),
                radius=k * 0.38, depth=0.3, vertices=64, rotation=(math.radians(90), 0, 0))

    # sunburst rays behind everything
    for i in range(24):
        a = i / 24 * math.tau
        ray = obj("plane", "Ray", (0, 14, 5), mat(["sky2", "pink", "yellow", "sky1"][i % 4], 1.0, emit=0.7), size=1)
        ray.scale = (2.2, 40, 1)
        ray.rotation_euler = (math.radians(90), a, 0)
        ray.location = (0, 14, 5)

    # confetti: gumballs, sprinkles, wrapped candies, stars
    for i in range(CONFETTI_COUNT):
        x = random.uniform(-7, 7)
        z = random.uniform(-1, 11)
        y = random.uniform(-4, 5)
        if abs(x) < 5.2 and z < 4.6 and y < 2.5:
            continue  # keep the heroes' faces clear
        c = random.choice(cols + ["pink", "hotpink"])
        kind = random.random()
        if kind < 0.35:
            obj("sphere", "Gumball", (x, y, z), mat(c, 0.12), radius=random.uniform(0.18, 0.45), segments=20, ring_count=10)
        elif kind < 0.75:
            s = obj("cylinder", "Sprinkle", (x, y, z), mat(c, 0.3), radius=0.08, depth=0.5, vertices=12)
            s.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
        elif kind < 0.9:
            w = obj("sphere", "Wrapped", (x, y, z), mat(c, 0.15), radius=0.3, segments=16, ring_count=8)
            w.scale = (1.4, 1, 1)
            for sx in (-1, 1):
                t = obj("cone", "Twist", (x + sx * 0.55, y, z), mat(c, 0.2), radius1=0.25, depth=0.35, vertices=8,
                        rotation=(0, math.radians(90 * sx), 0))
                t.rotation_euler = (0, math.radians(-90 * sx), 0)
            w.rotation_euler = (0, random.uniform(-1, 1), random.uniform(-1, 1))
        else:
            st = obj("star", "Star", (x, y, z), mat("yellow", 0.3, emit=1.5), radius1=0.42, depth=0.18)
            st.rotation_euler = (math.radians(90), 0, random.uniform(0, 1))

    # camera + lights
    cam_data = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_data)
    scn.collection.objects.link(cam)
    cam.location = (0, -14.5, 7.0)
    cam.rotation_euler = (math.radians(75), 0, 0)
    cam_data.lens = 36
    scn.camera = cam
    for name, loc, energy, col in (("Key", (-6, -8, 12), 900, "#FFF4E0"), ("Fill", (7, -6, 4), 500, "#FFD0F0"), ("Rim", (0, 6, 9), 700, "#B0E8FF")):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 6
        ld.color = hexcol(col)[:3]
        lo = bpy.data.objects.new(name, ld)
        scn.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = (Vector((0, 0, 2)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("Sky")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = hexcol("#FFB8E6")
    bg.inputs["Strength"].default_value = 0.45
    scn.world = w

    r = scn.render
    try:
        r.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        r.engine = "BLENDER_EEVEE"
    r.resolution_x = r.resolution_y = 1024
    r.film_transparent = False
    scn.view_settings.view_transform = "Standard"
    scn.view_settings.look = "None"
    scn.eevee.taa_render_samples = 128
    bpy.ops.wm.save_as_mainfile(filepath=BASE + r"\Store\StoreIcon.blend")


def render():
    bpy.context.scene.render.filepath = OUT
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__" or True:
    pass
