# The 26 island pets (Gumdrop, 2026-12-22, island cosmetics batch; names + ids: the game repo's shared/Common/IslandItems.luau).
# PenguinoDolphino: "Create themed pets in Blender. Two themed pets per island theme. Artstyle: increase resolution compared to
# current pets. Their faces should be cute but simple smileyface art. Color is colorful and they are on theme."
# Run in Blender (MCP): exec(open(r"C:/Users/Thursday/Documents/Projects/Candyland-Art/Pets/build_island_pets.py").read())
# It rebuilds the top-level Empty "IslandPets" with one child Empty per pet (Pet_<Key>, on a grid), each pet = one mesh per color
# (<Key>_<n>), then exports IslandPets.fbx + IslandPets.look.json with the shared export tool (one upload for all 26; Studio splits
# them by name into ServerStorage.ArtCatalog.Pet_<Key>).
# Higher resolution than the first six pets: 32 x 16 spheres for the big shapes (fewer for small bits), 32-sided cones, smooth
# shading; about 2-4k faces a pet. The face is the same simple smiley on
# every pet: two dark dot eyes with a white glint, a thin smile, pink cheeks (face(): on the head's front, -Y).
# Units: 1 m = 1 stud, front -Y, feet at z = 0. Pets are 1.5-2.4 studs tall.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Euler

ART = r"C:/Users/Thursday/Documents/Projects/Candyland-Art/Pets/"
GRID = 4.0
DARK, WHITE, CHEEK = "#2B1E24", "#FFF6F0", "#FF9EC4"


def _lin(h):
    h = h.lstrip("#")
    def c(v):
        v = int(v, 16) / 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (c(h[0:2]), c(h[2:4]), c(h[4:6]), 1.0)


def material(hexc, rob="SmoothPlastic", tr=0.0):
    name = "IP_%s_%s_%d" % (hexc.lstrip("#"), rob, round(tr * 100))
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs[0].default_value = _lin(hexc)
        m.diffuse_color = _lin(hexc)
        m["roblox_material"], m["roblox_transparency"] = rob, tr
    return m


def M(loc=(0, 0, 0), rot=(0, 0, 0), size=(1, 1, 1)):
    return Matrix.Translation(Vector(loc)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*size, 1))


class Pet:
    def __init__(self, key):
        self.key, self.groups, self.flat = key, {}, set()

    def bm(self, col, rob="SmoothPlastic", tr=0.0):
        k = (col, rob, tr)
        if k not in self.groups:
            self.groups[k] = bmesh.new()
        return self.groups[k]

    def ball(self, col, size, loc, rot=(0, 0, 0), **kw):  # an ellipsoid: size = diameters
        size = (size,) * 3 if isinstance(size, (int, float)) else size
        big = max(size)
        seg = 32 if big >= 0.7 else 20 if big >= 0.3 else 12 if big >= 0.12 else 8  # (detail where it shows)
        bmesh.ops.create_uvsphere(self.bm(col, **kw), u_segments=seg, v_segments=seg // 2, radius=0.5, matrix=M(loc, rot, size))

    def cone(self, col, r1, r2, depth, loc, rot=(0, 0, 0), seg=32, **kw):  # along local Z, centred on loc
        bmesh.ops.create_cone(self.bm(col, **kw), cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2,
                              depth=depth, matrix=M(loc, rot))

    def box(self, col, size, loc, rot=(0, 0, 0), **kw):
        bmesh.ops.create_cube(self.bm(col, **kw), size=1.0, matrix=M(loc, rot, size))

    def torus(self, col, R, r, loc, rot=(0, 0, 0), u=32, v=10, arc=360, **kw):
        bm, mat = self.bm(col, **kw), M(loc, rot)
        full = arc >= 360
        nu = u if full else u + 1
        rows = []
        for i in range(nu):
            a = math.radians(arc * i / u)
            row = []
            for j in range(v):
                b = 2 * math.pi * j / v
                p = Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
                row.append(bm.verts.new(mat @ p))
            rows.append(row)
        for i in range(u if full else u):
            a, b = rows[i], rows[(i + 1) % nu]
            for j in range(v):
                bm.faces.new((a[j], b[j], b[(j + 1) % v], a[(j + 1) % v]))
        if not full:  # round ends
            for row, ang in ((rows[0], 0), (rows[-1], arc)):
                a = math.radians(ang)
                self.ball(col, 2 * r, (mat @ Vector((R * math.cos(a), R * math.sin(a), 0)))[:], **kw)

    def tube(self, col, pts, r, seg=8, **kw):  # a round tube through points, round ends
        bm = self.bm(col, **kw)
        pts = [Vector(p) for p in pts]
        rings = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            n = t.orthogonal().normalized()
            b = t.cross(n)
            rings.append([bm.verts.new(p + (n * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg)) * r)
                          for k in range(seg)])
        for a, b in zip(rings, rings[1:]):
            for k in range(seg):
                # wound so the faces point OUT (2026-12-22: was inside-out; Roblox draws one side, so tubes showed their inner wall)
                bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
        for p in (pts[0], pts[-1]):
            self.ball(col, 2 * r, p[:], **kw)

    def face(self, c, r, look=(0, -1, 0), smile=1.0, cheeks=True, eye=1.0, up=0.12):
        """the simple smiley on a head of radius r centred on c, looking along `look` (default front)"""
        c, f = Vector(c), Vector(look).normalized()
        side = f.cross(Vector((0, 0, 1))).normalized() * -1  # +X when looking -Y
        upv = side.cross(f).normalized() * -1
        def on(x, z, depth=0.97):
            d = (f + side * x + upv * z).normalized()
            return c + d * r * depth
        for s in (-1, 1):
            p = on(0.36 * s, up)
            self.ball(DARK, (0.2 * r * eye, 0.2 * r * eye, 0.27 * r * eye), p[:], rot=self._face_rot(f))
            g = p + f * 0.06 * r + side * 0.04 * r * eye + upv * 0.07 * r * eye
            self.ball(WHITE, 0.08 * r * eye, g[:])
            if cheeks:
                self.ball(CHEEK, (0.22 * r, 0.1 * r, 0.13 * r), on(0.62 * s, -0.16, 0.93)[:], rot=self._face_rot(f))
        pts = []
        for i in range(11):
            t = -1 + 2 * i / 10
            pts.append(on(0.2 * t * smile, -0.22 + 0.09 * t * t, 1.0)[:])
        self.tube(DARK, pts, 0.035 * r)

    @staticmethod
    def _face_rot(f):  # turn a front-facing ellipsoid to face along f (yaw only)
        return (0, 0, math.degrees(math.atan2(f.x, -f.y)))

    def build(self, parent, origin, prefix="Pet_", scale=1.0):
        root = bpy.data.objects.new(prefix + self.key, None)
        root.location = origin
        root.parent = parent
        bpy.context.scene.collection.objects.link(root)
        for i, ((col, rob, tr), bm) in enumerate(sorted(self.groups.items(), key=lambda kv: kv[0])):
            me = bpy.data.meshes.new("%s_%d" % (self.key, i + 1))
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)  # every face points out (Roblox draws one side only)
            if scale != 1.0:
                bmesh.ops.scale(bm, vec=(scale, scale, scale), verts=bm.verts)
            bm.to_mesh(me)
            bm.free()
            for p in me.polygons:
                p.use_smooth = True
            me.materials.append(material(col, rob, tr))
            o = bpy.data.objects.new("%s_%d" % (self.key, i + 1), me)
            o.parent = root
            bpy.context.scene.collection.objects.link(o)
        return root


# ---------------- the pets ----------------
def puppy(p, body, ear, head_z=1.3, head_r=0.6, ears="floppy", snout=False):
    """the shared chibi puppy: round body, big head, stubby feet, floppy or pointy ears"""
    p.ball(body, (1.1, 1.0, 0.95), (0, 0.05, 0.55))
    for s in (-1, 1):
        p.ball(body, (0.34, 0.42, 0.28), (0.3 * s, -0.32, 0.14))
    p.ball(body, 2 * head_r, (0, -0.12, head_z))
    if ears == "floppy":
        for s in (-1, 1):
            p.ball(ear, (0.24, 0.36, 0.6), (0.6 * s, -0.02, head_z + 0.02), rot=(0, 25 * s, 0))
    else:
        for s in (-1, 1):
            p.cone(ear, 0.2, 0.0, 0.42, (0.36 * s, -0.04, head_z + 0.6), rot=(0, 20 * s, 0))
    if snout:
        p.ball("#FFFFFF" if body != "#FFFFFF" else "#FFE3EE", (0.42, 0.3, 0.26), (0, -0.12 - head_r * 0.88, head_z - 0.24))
        p.ball(DARK, (0.14, 0.1, 0.1), (0, -0.12 - head_r * 1.02, head_z - 0.17))
    p.ball(body, (0.18, 0.4, 0.18), (0, 0.55, 0.75), rot=(-40, 0, 0))  # tail
    p.face((0, -0.12, head_z), head_r, up=0.2)


def pet_cake_mole(p):
    p.ball("#F7DDB0", (1.2, 1.3, 1.05), (0, 0, 0.52))
    p.ball("#FF82BE", (1.24, 1.34, 0.42), (0, 0, 0.86))  # frosting cap
    for i, (x, y) in enumerate([(-0.3, -0.2), (0.25, 0.1), (0, 0.4), (0.35, -0.35), (-0.4, 0.3)]):
        p.box(["#FFD24A", "#6FD3FF", "#7BE07B", "#FFFFFF", "#B784FF"][i], (0.05, 0.16, 0.05), (x, y, 1.07), rot=(0, 0, 40 * i))
    p.ball("#FF6FA8", 0.14, (0, -0.66, 0.6))  # nose, between the eyes and the smile
    for s in (-1, 1):
        p.ball("#FFF1DC", (0.34, 0.3, 0.16), (0.42 * s, -0.42, 0.12))
    p.face((0, -0.02, 0.55), 0.64, up=0.12, smile=0.9)


def pet_candle_pup(p):
    puppy(p, "#FFCDE1", "#FF8EBF")
    p.cone("#6FC7FF", 0.07, 0.07, 0.42, (0, -0.1, 2.08))
    for k in range(3):
        p.torus("#FFFFFF", 0.075, 0.018, (0, -0.1, 1.94 + k * 0.12))
    p.ball("#FFD24A", (0.16, 0.16, 0.26), (0, -0.1, 2.4), rob="Neon")


def pet_mallow_lamb(p):
    for x, y, z in [(0, 0.1, 0.6), (-0.4, 0.1, 0.55), (0.4, 0.1, 0.55), (0, 0.45, 0.6), (-0.25, -0.2, 0.75), (0.25, -0.2, 0.75),
                    (0, 0.15, 0.95), (-0.3, 0.4, 0.85), (0.3, 0.4, 0.85)]:
        p.ball("#FFFCF5", 0.62, (x, y, z))
    for s in (-1, 1):
        for fy in (-0.25, 0.4):
            p.cone("#FFD6E6", 0.09, 0.08, 0.36, (0.3 * s, fy, 0.18))
    p.ball("#FFE3EE", (0.9, 0.85, 0.82), (0, -0.48, 1.2))
    for x in (-0.18, 0, 0.18):
        p.ball("#FFFCF5", 0.3, (x, -0.42, 1.6))
    for s in (-1, 1):
        p.ball("#FFB0CF", (0.36, 0.14, 0.18), (0.5 * s, -0.4, 1.3), rot=(0, 30 * s, 0))
    p.face((0, -0.48, 1.18), 0.43, up=0.15)


def pet_toasted_chick(p):
    p.ball("#F0B95F", (1.3, 1.25, 1.35), (0, 0, 0.68))
    p.ball("#FFF5E1", (0.8, 0.4, 0.7), (0, -0.45, 0.5))
    p.ball("#D98A3A", (1.24, 1.2, 0.5), (0, 0, 1.26))  # toasted top
    for s in (-1, 1):
        p.ball("#E0A04A", (0.18, 0.6, 0.45), (0.66 * s, 0.05, 0.7), rot=(0, 20 * s, 0))
        p.cone("#FF9A3D", 0.07, 0.05, 0.2, (0.22 * s, -0.25, 0.08))
    p.cone("#FF9A3D", 0.12, 0.0, 0.26, (0, -0.72, 0.8), rot=(90, 0, 0))
    p.ball("#FFF5E1", 0.26, (0, 0.05, 1.48))
    p.face((0, 0, 0.82), 0.66, up=0.18, smile=0.8)


def pet_cocoa_bat(p):
    p.ball("#7D4B2D", (1.0, 0.95, 1.05), (0, 0, 0.95))
    p.ball("#FFC850", (0.6, 0.3, 0.6), (0, -0.36, 0.78))
    for s in (-1, 1):
        p.cone("#7D4B2D", 0.2, 0.0, 0.42, (0.3 * s, 0.0, 1.55), rot=(0, 15 * s, 0))
        p.cone("#FF9EC4", 0.1, 0.0, 0.26, (0.3 * s, -0.08, 1.52), rot=(0, 15 * s, 0))
        p.ball("#5A3320", (1.0, 0.12, 0.62), (0.85 * s, 0.1, 1.05), rot=(0, -25 * s, 10 * s))
        p.ball("#5A3320", (0.22, 0.26, 0.2), (0.22 * s, -0.1, 0.42))
    p.face((0, 0, 1.02), 0.5, up=0.12)


def pet_nugget_golem(p):
    p.box("#FFC846", (1.0, 0.8, 0.9), (0, 0, 0.75), rot=(0, 0, 4))
    p.box("#FFDF7A", (0.86, 0.76, 0.74), (0, -0.04, 1.55), rot=(0, 0, -5))
    for s in (-1, 1):
        p.box("#E7A92E", (0.36, 0.36, 0.5), (0.7 * s, 0, 0.8), rot=(0, 15 * s, 0))
        p.box("#7D4B2D", (0.38, 0.42, 0.3), (0.26 * s, 0, 0.15))
    for x, z in [(-0.25, 0.95), (0.3, 0.55), (0.1, 1.85)]:
        p.box("#FFF3B0", (0.18, 0.06, 0.14), (x, -0.43 if z < 1.2 else -0.42, z), rot=(0, 30, 0))
    p.face((0, -0.02, 1.55), 0.42, up=0.1)


def pet_bean_bunny(p):
    p.ball("#FF6E96", (1.0, 0.95, 1.5), (0, 0, 0.78), rob="Glass", tr=0.15)
    for s in (-1, 1):
        p.ball("#6FC7FF", (0.26, 0.2, 0.9), (0.24 * s, 0.05, 1.85), rot=(0, 12 * s, 0), rob="Glass", tr=0.15)
        p.ball("#FFFFFF", (0.14, 0.1, 0.6), (0.24 * s, -0.04, 1.85), rot=(0, 12 * s, 0))
        p.ball("#FF6E96", (0.32, 0.4, 0.22), (0.26 * s, -0.3, 0.1), rob="Glass", tr=0.15)
    p.ball("#FFFFFF", 0.32, (0, 0.5, 0.5))
    p.ball("#FFFFFF", (0.3, 0.1, 0.4), (-0.22, -0.42, 1.15), rot=(0, 20, 0))  # shine
    p.face((0, 0, 1.0), 0.5, up=0.12)


def pet_caboose_pup(p):
    puppy(p, "#FF7A5A", "#C9452F")
    p.cone("#FFDC50", 0.4, 0.4, 0.2, (0, -0.1, 1.86))
    p.ball("#FFDC50", (0.82, 0.82, 0.4), (0, -0.1, 1.95))
    p.box("#FFDC50", (0.6, 0.4, 0.05), (0, -0.55, 1.8), rot=(-15, 0, 0))


def pet_bubble_fish(p):
    p.ball("#6ED2FF", (0.95, 1.2, 0.9), (0, 0, 1.0))
    p.ball("#FF965A", (0.5, 0.12, 0.6), (0, 0.72, 1.0), rot=(0, 0, 90))
    for s in (-1, 1):
        p.cone("#FF965A", 0.22, 0.0, 0.5, (0.86 * 0.5 * s + 0.1 * s, 0.75, 1.0 + 0.18 * s), rot=(0, 90 * s, 0))
        p.ball("#FF965A", (0.1, 0.36, 0.24), (0.48 * s, 0.05, 0.85), rot=(0, 0, 30 * s))
    p.ball("#FFFFFF", (0.5, 0.6, 0.2), (0, 0.05, 1.42))  # back stripe
    p.ball("#BDF0FF", 1.7, (0, 0.05, 1.0), rob="Glass", tr=0.65)  # the bubble
    p.ball("#FFFFFF", (0.3, 0.1, 0.18), (-0.42, -0.62, 1.5), rot=(0, 30, 0))
    p.face((0, 0, 1.0), 0.47, up=0.1)


def pet_fizz_frog(p):
    p.ball("#96EB5A", (1.4, 1.15, 0.95), (0, 0, 0.5))
    p.ball("#FFF5C8", (0.9, 0.45, 0.6), (0, -0.4, 0.42))
    for s in (-1, 1):
        p.ball("#96EB5A", 0.5, (0.36 * s, -0.24, 1.0))
        p.ball(WHITE, 0.36, (0.36 * s, -0.36, 1.04))
        p.ball(DARK, (0.16, 0.12, 0.2), (0.36 * s, -0.53, 1.06))
        p.ball(WHITE, 0.06, (0.33 * s, -0.59, 1.12))
        p.ball("#96EB5A", (0.5, 0.6, 0.24), (0.55 * s, -0.25, 0.1))
        p.ball(CHEEK, (0.2, 0.1, 0.12), (0.5 * s, -0.53, 0.66))
    pts = [(0.32 * t, -0.6 + 0.04 * abs(t), 0.62 + 0.1 * t * t) for t in [i / 5 - 1 for i in range(11)]]
    p.tube(DARK, pts, 0.03)
    for x, z in [(0.6, 1.4), (0.8, 1.75), (0.55, 1.95)]:
        p.ball("#DFF8FF", 0.16 + 0.05 * z, (x, 0.1, z), rob="Glass", tr=0.5)


def pet_wormling(p):
    cols = ["#FF8A3D", "#FFDC50", "#78E66E"]
    pts = [(0, 0.7, 0.22), (0.18, 0.4, 0.24), (0.2, 0.08, 0.3), (0.05, -0.2, 0.42), (-0.05, -0.38, 0.7), (0, -0.4, 1.05)]
    for i, q in enumerate(pts[:-1]):
        p.ball(cols[i % 3], 0.5 - 0.02 * i, q)
    p.ball("#FF8A3D", 0.84, (0, -0.4, 1.3))
    p.ball("#FFFFFF", 0.05, (0.2, 0.7, 0.42))  # sugar crystals
    for x, y, z in [(-0.2, 0.3, 0.45), (0.3, 0.1, 0.5), (0.25, -0.3, 1.65), (-0.3, -0.5, 1.6)]:
        p.box("#FFFFFF", (0.05, 0.05, 0.05), (x, y, z), rot=(30, 45, 0))
    p.face((0, -0.4, 1.3), 0.42, up=0.12)


def pet_ginger_pup(p):
    puppy(p, "#C8824A", "#A8622E", ears="pointy", snout=False)
    p.tube(WHITE, [(-0.42, -0.62, 1.55), (-0.2, -0.7, 1.68), (0.2, -0.7, 1.68), (0.42, -0.62, 1.55)], 0.03)
    for z in (0.45, 0.7):
        p.ball("#FF5A78", 0.12, (0, -0.47, z))
    p.tube(WHITE, [(-0.48, -0.25, 0.3), (-0.3, -0.42, 0.3)], 0.025)
    p.tube(WHITE, [(0.48, -0.25, 0.3), (0.3, -0.42, 0.3)], 0.025)


def pet_scoop_pup(p):
    p.cone("#E7B46A", 0.1, 0.45, 0.6, (0, 0, 0.3))
    p.ball("#96EBBE", (0.95, 0.9, 0.75), (0, 0, 0.75))
    p.ball("#FFF1DC", (0.88, 0.84, 0.72), (0, 0, 1.2))
    p.ball("#FF96B4", 1.1, (0, -0.05, 1.75))
    for s in (-1, 1):
        p.ball("#FF96B4", (0.24, 0.3, 0.5), (0.55 * s, 0, 1.78), rot=(0, 25 * s, 0))
    p.ball("#E8213B", 0.26, (0, 0, 2.38))
    p.tube("#5A8A2E", [(0, 0, 2.48), (0.05, 0.03, 2.62), (0.12, 0.05, 2.7)], 0.02)
    for i in range(6):
        a = i * 1.05
        p.box(["#FFD24A", "#6FC7FF", "#FFFFFF"][i % 3], (0.04, 0.12, 0.04), (math.cos(a) * 0.38, math.sin(a) * 0.38, 1.47),
              rot=(0, 0, math.degrees(a) + 30))
    p.face((0, -0.05, 1.75), 0.55, up=0.12)


def pet_banana_rocket(p):
    p.ball("#FFE65A", (0.8, 0.8, 1.7), (0, 0, 1.05))
    p.cone("#FF7890", 0.3, 0.0, 0.42, (0, 0, 1.98))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        p.box("#FF7890", (0.06, 0.4, 0.5), (math.cos(a) * 0.36, math.sin(a) * 0.36, 0.42), rot=(0, 0, math.degrees(a) + 90))
    p.cone("#FFB43C", 0.18, 0.04, 0.28, (0, 0, 0.12), rob="Neon")
    p.torus("#8C5A32", 0.33, 0.04, (0, 0, 1.55))
    p.face((0, 0, 1.05), 0.42, up=0.05)


def pet_apple_cat(p):
    p.ball("#EB2D3C", (1.0, 0.95, 0.85), (0, 0.05, 0.48))
    p.ball("#EB2D3C", 1.2, (0, -0.1, 1.2))
    for s in (-1, 1):
        p.cone("#EB2D3C", 0.2, 0.0, 0.4, (0.36 * s, -0.1, 1.82), rot=(0, 20 * s, 0))
        p.cone("#FFDC6E", 0.1, 0.0, 0.24, (0.36 * s, -0.18, 1.8), rot=(0, 20 * s, 0))
        p.ball("#EB2D3C", (0.3, 0.36, 0.24), (0.26 * s, -0.3, 0.12))
    p.cone("#E7C48F", 0.05, 0.05, 0.6, (0, -0.1, 2.0))
    p.ball("#FFFFFF", (0.3, 0.1, 0.18), (-0.3, -0.62, 1.48), rot=(0, 30, 0))
    p.tube("#EB2D3C", [(0, 0.45, 0.4), (0.15, 0.7, 0.55), (0.1, 0.75, 0.9)], 0.07)
    p.face((0, -0.1, 1.2), 0.6, up=0.12)


def pet_taxi_gumball(p):
    p.ball("#FFD732", 1.5, (0, 0, 0.88))
    p.torus("#28282F", 0.74, 0.07, (0, 0, 0.62))
    for k in range(16):
        a = 2 * math.pi * k / 16
        if k % 2 == 0:
            p.box("#FFFFFF", (0.1, 0.06, 0.08), (math.cos(a) * 0.8, math.sin(a) * 0.8, 0.62), rot=(0, 0, math.degrees(a)))
    p.box("#FFF5C8", (0.44, 0.2, 0.22), (0, 0, 1.68))
    for s in (-1, 1):
        for y in (-0.4, 0.4):
            p.torus("#28282F", 0.14, 0.06, (0.62 * s, y, 0.17), rot=(0, 90, 0))
    p.ball("#FFFFFF", (0.36, 0.1, 0.22), (-0.38, -0.6, 1.3), rot=(0, 30, 0))
    p.face((0, 0, 0.95), 0.75, up=0.12)


def pet_taffy_gull(p):
    p.ball("#FFFFFF", (0.95, 1.2, 0.95), (0, 0.05, 0.62))
    p.ball("#FFFFFF", 0.95, (0, -0.25, 1.32))
    p.cone("#FFAA46", 0.1, 0.0, 0.26, (0, -0.8, 1.36), rot=(90, 0, 0))  # beak, above the smile
    for s in (-1, 1):
        p.ball("#B9C3D2", (0.2, 0.8, 0.5), (0.5 * s, 0.15, 0.7), rot=(0, 15 * s, 0))
        p.cone("#FFAA46", 0.05, 0.05, 0.22, (0.2 * s, -0.1, 0.1))
    p.torus("#FF9EC4", 0.15, 0.05, (0, -0.25, 1.85), arc=300)
    p.ball("#B9C3D2", (0.4, 0.5, 0.14), (0, 0.6, 0.75), rot=(25, 0, 0))
    p.face((0, -0.25, 1.32), 0.47, up=0.14, smile=0.8)


def pet_jet_pup(p):
    puppy(p, "#FFAAC8", "#FF7AA8")
    for s in (-1, 1):
        p.box("#82BEFF", (0.8, 0.36, 0.06), (0.75 * s, 0.15, 0.82), rot=(0, -10 * s, 15 * s))
        p.torus("#8C5A32", 0.14, 0.04, (0.22 * s, -0.6, 1.72), rot=(80, 0, 0))
        p.ball("#BDF0FF", (0.24, 0.06, 0.24), (0.22 * s, -0.63, 1.72), rob="Glass", tr=0.3)
    p.torus("#8C5A32", 0.58, 0.04, (0, -0.12, 1.66), rot=(10, 0, 0))


def pet_licorice_ghost(p):
    p.ball("#F4EEFF", (1.1, 1.05, 1.2), (0, 0, 1.25))
    p.cone("#F4EEFF", 0.55, 0.62, 0.8, (0, 0, 0.62))
    for k in range(6):
        a = 2 * math.pi * k / 6
        p.ball("#F4EEFF", 0.36, (math.cos(a) * 0.5, math.sin(a) * 0.5, 0.25))
    p.tube("#9A5ADC", [(math.cos(t) * 0.58, math.sin(t) * 0.58, 0.9 + 0.12 * math.sin(3 * t)) for t in
                       [i * 2 * math.pi / 30 for i in range(31)]], 0.06)
    for s in (-1, 1):
        p.ball("#F4EEFF", (0.2, 0.3, 0.5), (0.6 * s, -0.1, 1.0), rot=(0, -35 * s, 0))
    p.face((0, 0, 1.3), 0.55, up=0.1)


def pet_corn_bat(p):
    p.cone("#FFFFFF", 0.22, 0.0, 0.4, (0, 0, 1.7))
    p.cone("#FFA028", 0.42, 0.22, 0.5, (0, 0, 1.25))
    p.cone("#FFD732", 0.48, 0.42, 0.42, (0, 0, 0.8))
    p.ball("#FFD732", (0.96, 0.96, 0.5), (0, 0, 0.6))
    for s in (-1, 1):
        p.ball("#3C2846", (1.0, 0.12, 0.6), (0.85 * s, 0.1, 1.1), rot=(0, -25 * s, 10 * s))
        p.cone("#3C2846", 0.14, 0.0, 0.3, (0.2 * s, 0.0, 1.98), rot=(0, 25 * s, 0))
        p.ball("#3C2846", (0.2, 0.24, 0.2), (0.2 * s, -0.1, 0.38))
    p.face((0, 0, 1.12), 0.46, up=0.05, smile=0.8)


def pet_donut_pup(p):
    puppy(p, "#FF8CC3", "#DC6EA5")
    p.torus("#DCA064", 0.42, 0.15, (0, -0.05, 0.95))
    p.torus("#FF5A9A", 0.42, 0.11, (0, -0.05, 1.0))
    for k in range(10):
        a = 2 * math.pi * k / 10
        p.box(["#FFD24A", "#6FC7FF", "#FFFFFF", "#7BE07B"][k % 4], (0.04, 0.1, 0.04),
              (math.cos(a) * 0.42, -0.05 + math.sin(a) * 0.42, 1.1), rot=(0, 0, math.degrees(a) + 60))


def pet_donut_bot(p):
    p.box("#BECDE1", (0.9, 0.7, 0.8), (0, 0, 0.6))
    p.box("#FF5A78", (0.36, 0.06, 0.26), (0, -0.36, 0.62))
    for s in (-1, 1):
        p.cone("#8C9BB4", 0.14, 0.14, 0.24, (0.3 * s, 0, 0.12))
        p.tube("#8C9BB4", [(0.48 * s, 0, 0.75), (0.65 * s, -0.1, 0.55), (0.62 * s, -0.25, 0.35)], 0.06)
        p.ball("#FF5A78", 0.18, (0.62 * s, -0.28, 0.3))
    p.torus("#DCA064", 0.38, 0.22, (0, -0.05, 1.45), rot=(90, 0, 0))
    p.torus("#FF8CC3", 0.38, 0.16, (0, -0.1, 1.45), rot=(90, 0, 0))
    p.ball("#E8213B", (0.34, 0.26, 0.34), (0, -0.05, 1.45))
    p.cone("#8C9BB4", 0.03, 0.03, 0.4, (0, -0.05, 2.08))
    p.ball("#FFD24A", 0.14, (0, -0.05, 2.3), rob="Neon")
    p.face((0, -0.05, 1.45), 0.6, up=0.25, cheeks=False, eye=0.8, smile=0.7)


def pet_scotch_crab(p):
    p.ball("#FFAA3C", (1.5, 1.05, 0.75), (0, 0, 0.62))
    p.ball("#FFF5DC", (1.0, 0.5, 0.4), (0, -0.25, 0.42))
    for s in (-1, 1):
        p.tube("#FFAA3C", [(0.7 * s, -0.2, 0.6), (1.0 * s, -0.55, 0.75)], 0.07)
        p.ball("#FFAA3C", (0.42, 0.36, 0.3), (1.05 * s, -0.68, 0.82))
        p.cone("#FFAA3C", 0.12, 0.0, 0.22, (1.05 * s, -0.95, 0.9), rot=(90, 0, 0))
        for k in range(3):
            p.tube("#E8892A", [(0.55 * s, 0.1 * k - 0.05, 0.42), (0.85 * s, 0.15 * k, 0.15)], 0.05)
    p.face((0, -0.02, 0.7), 0.5, up=0.05, smile=1.1)


def pet_taffy_turtle(p):
    p.ball("#FFBE5A", (1.4, 1.5, 0.95), (0, 0.1, 0.72))
    p.ball("#E8962E", (1.46, 1.56, 0.3), (0, 0.1, 0.42))
    for x, y in [(0, 0.1), (-0.35, -0.2), (0.35, -0.2), (-0.35, 0.4), (0.35, 0.4)]:
        p.ball("#FFDD96", (0.36, 0.36, 0.14), (x, y, 1.12 - 0.15 * (abs(x) > 0)))
    p.ball("#6EDCBE", 0.8, (0, -0.85, 0.85))
    for s in (-1, 1):
        for y in (-0.35, 0.55):
            p.ball("#6EDCBE", (0.36, 0.42, 0.26), (0.58 * s, y, 0.18))
    p.ball("#6EDCBE", (0.2, 0.3, 0.16), (0, 0.85, 0.42))
    p.face((0, -0.85, 0.85), 0.4, up=0.15)


def pet_royal_corgi(p):
    puppy(p, "#FFBE78", "#E8963E", ears="pointy")
    p.ball("#FFFFFF", (0.6, 0.4, 0.5), (0, -0.4, 0.55))
    p.ball("#C882FF", (1.15, 0.5, 0.9), (0, 0.38, 0.78))
    p.torus("#FFD24A", 0.4, 0.05, (0, 0.0, 0.98))
    p.cone("#FFD24A", 0.2, 0.22, 0.16, (0, -0.1, 1.96))
    for k in range(5):
        a = 2 * math.pi * k / 5
        p.cone("#FFD24A", 0.05, 0.0, 0.14, (math.cos(a) * 0.19, -0.1 + math.sin(a) * 0.19, 2.1))
    p.ball("#E8213B", 0.07, (0, -0.31, 1.97))


def pet_crown_unicorn(p):
    puppy(p, "#FFF5FF", "#FFF5FF", ears="pointy", snout=False)
    p.cone("#FFD24A", 0.1, 0.0, 0.5, (0, -0.42, 1.95), rot=(-25, 0, 0))
    for k, (y, z) in enumerate([(0.05, 1.85), (0.3, 1.65), (0.45, 1.35), (0.5, 1.0)]):
        p.ball(["#FF9EC4", "#B784FF", "#6FC7FF", "#FF9EC4"][k], 0.36, (0, y, z))
    p.tube("#FF9EC4", [(0, 0.55, 0.75), (0, 0.75, 0.55), (0, 0.8, 0.3)], 0.1)
    p.cone("#FFD24A", 0.17, 0.19, 0.14, (0.25, -0.05, 1.93), rot=(0, 15, 0))
    for s in (-1, 1):
        for y in (-0.32, 0.38):
            p.ball("#FFD24A", (0.36, 0.4, 0.1), (0.3 * s, y, 0.04))


# THE VIP PET (2026-12-22, PenguinoDolphino: a VIP game pass "for people who want to support our studio. they can get a cool title,
# name color, and pet"; picked the Royal Gummy Bear): a gold see-through gummy bear with a crown, a gold collar and a red cape.
def pet_royal_gummy(p):
    G = dict(rob="Glass", tr=0.15)
    gold = "#FFB81C"
    p.ball("#E8213B", (1.2, 0.3, 1.05), (0, 0.42, 0.8), rot=(-8, 0, 0))   # the cape (behind)
    p.ball(gold, (1.0, 0.85, 1.0), (0, 0.05, 0.62), **G)
    for s in (-1, 1):
        p.ball(gold, (0.34, 0.42, 0.3), (0.28 * s, -0.2, 0.15), **G)
        p.ball(gold, (0.28, 0.3, 0.46), (0.5 * s, -0.08, 0.72), rot=(0, 28 * s, 0), **G)
        p.ball(gold, 0.38, (0.42 * s, 0.02, 1.95), **G)
    p.ball(gold, 1.15, (0, -0.05, 1.45), **G)
    p.ball("#FFFFFF", (0.3, 0.1, 0.36), (-0.3, -0.5, 1.7), rot=(0, 20, 0))  # shine
    p.torus("#FFD24A", 0.36, 0.06, (0, 0.0, 0.98))                      # the collar
    p.cone("#FFD24A", 0.28, 0.3, 0.2, (0, -0.05, 2.08))                  # the crown
    for k in range(5):
        a = 2 * math.pi * k / 5 + math.pi / 2
        p.cone("#FFD24A", 0.07, 0.0, 0.18, (math.cos(a) * 0.26, -0.05 + math.sin(a) * 0.26, 2.26))
    p.ball("#E8213B", 0.1, (0, -0.33, 2.09))
    p.face((0, -0.05, 1.45), 0.575, up=0.12)


PETS = [("CakeMole", pet_cake_mole), ("CandlePup", pet_candle_pup), ("MallowLamb", pet_mallow_lamb), ("ToastedChick", pet_toasted_chick),
        ("CocoaBat", pet_cocoa_bat), ("NuggetGolem", pet_nugget_golem), ("BeanBunny", pet_bean_bunny), ("CaboosePup", pet_caboose_pup),
        ("BubbleFish", pet_bubble_fish), ("FizzFrog", pet_fizz_frog), ("Wormling", pet_wormling), ("GingerPup", pet_ginger_pup),
        ("ScoopPup", pet_scoop_pup), ("BananaRocket", pet_banana_rocket), ("AppleCat", pet_apple_cat), ("TaxiGumball", pet_taxi_gumball),
        ("TaffyGull", pet_taffy_gull), ("JetPup", pet_jet_pup), ("LicoriceGhost", pet_licorice_ghost), ("CornBat", pet_corn_bat),
        ("DonutPup", pet_donut_pup), ("DonutBot", pet_donut_bot), ("ScotchCrab", pet_scotch_crab), ("TaffyTurtle", pet_taffy_turtle),
        ("RoyalCorgi", pet_royal_corgi), ("CrownUnicorn", pet_crown_unicorn), ("RoyalGummy", pet_royal_gummy)]


def build_all(only=None):
    old = bpy.data.objects.get("IslandPets")
    if old:
        for o in [old] + list(old.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
    for me in [m for m in bpy.data.meshes if m.users == 0]:
        bpy.data.meshes.remove(me)
    root = bpy.data.objects.new("IslandPets", None)
    bpy.context.scene.collection.objects.link(root)
    for i, (key, fn) in enumerate(PETS):
        if only and key not in only:
            continue
        p = Pet(key)
        fn(p)
        p.build(root, ((i % 7) * GRID, -(i // 7) * GRID, 0))
    print("built", len(root.children), "pets")
    return root


if not globals().get("PETS_LIBRARY_ONLY"):  # (Board/build_island_pieces.py loads the shapes without building)
    build_all()
