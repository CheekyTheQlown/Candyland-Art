# Taffy Tower Fling tower, buildable at any scale (the minigame's Taffy_Tower design, 2026-12-06):
# a twisted pink / white taffy pole with a slight belly, frosting drips under a pink deck, candy rim balls,
# and (optional) a small chocolate door with a gold frame at the bottom (board tile + region only).
# Full size (s = 1): pole radius 12, 80 tall; deck 32 across, 2 thick; top of the deck at 82.
# Used by build_tile.py (s 0.05) and build_region.py (s 0.4). Load with exec(open(path).read()).
import bpy, bmesh, math
from mathutils import Vector

def _mesh(name, vs, fs, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    return o

def _applied(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o

def _sphere(r, loc, scale=(1, 1, 1), seg=10, rings=5):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=loc)
    o = bpy.context.active_object; o.scale = scale; return _applied(o)

def make_tower(C, s, segs=36, rings=20, drips=18, rim=12, door_dir=None, door_mats=False):
    """C = ground centre (Vector), s = scale. Returns {material name: [objects]} (world-space meshes)."""
    R, H, DR, DT, PITCH, STRIPES = 12 * s, 80 * s, 16 * s, 2 * s, 60 * s, 6
    out = {"Taffy_Pink": [], "Icing_White": [], "Marshmallow_Pink": [], "Choc_Milk": [], "Candy_Gold": []}
    vs = []
    for k in range(rings + 1):
        z = H * k / rings
        rr = R * (1 + 0.04 * math.sin(math.pi * k / rings))
        for i in range(segs):
            th = 2 * math.pi * (i / segs + z / PITCH)
            vs.append(C + Vector((rr * math.cos(th), rr * math.sin(th), z)))
    fp, fw = [], []
    for k in range(rings):
        for i in range(segs):
            f = (k * segs + i, k * segs + (i + 1) % segs, (k + 1) * segs + (i + 1) % segs, (k + 1) * segs + i)
            (fp if (i * STRIPES // segs) % 2 == 0 else fw).append(f)
    out["Taffy_Pink"].append(_mesh("TP", vs, fp)); out["Icing_White"].append(_mesh("TW", vs, fw))
    # frosting ring + drips under the deck
    bpy.ops.mesh.primitive_torus_add(major_radius=R + 0.6 * s, minor_radius=1.0 * s, major_segments=max(16, segs),
                                     minor_segments=6, location=C + Vector((0, 0, H - 0.6 * s)))
    out["Icing_White"].append(_applied(bpy.context.active_object))
    for i in range(drips):
        a = 2 * math.pi * (i + 0.5) / drips; L = (1.6 + 1.4 * ((i * 7) % 5) / 4) * s
        p = C + Vector(((R + 0.75 * s) * math.cos(a), (R + 0.75 * s) * math.sin(a), H - 0.8 * s - L / 2))
        out["Icing_White"].append(_sphere(0.5, p, (1.1 * s, 1.1 * s, L + 0.9 * s), seg=8, rings=4))
    # deck
    bpy.ops.mesh.primitive_cylinder_add(vertices=max(24, segs + 12), radius=DR, depth=DT, location=C + Vector((0, 0, H + DT / 2)))
    deck = bpy.context.active_object
    bv = deck.modifiers.new("B", "BEVEL"); bv.width = 0.5 * s; bv.segments = 2; bv.limit_method = "ANGLE"
    bpy.ops.object.select_all(action="DESELECT"); deck.select_set(True); bpy.context.view_layer.objects.active = deck
    bpy.ops.object.modifier_apply(modifier="B"); _applied(deck)
    for p in deck.data.polygons: p.use_smooth = abs(p.normal.z) < 0.99
    out["Marshmallow_Pink"].append(deck)
    for i in range(rim):
        a = 2 * math.pi * i / rim
        b = _sphere(0.8 * s, C + Vector(((DR - 0.6 * s) * math.cos(a), (DR - 0.6 * s) * math.sin(a), H + DT + 0.6 * s)), seg=10, rings=5)
        out["Taffy_Pink" if i % 2 == 0 else "Icing_White"].append(b)
    # door: an arched chocolate slab in a gold frame, with a gold knob, facing door_dir
    if door_dir is not None:
        d = Vector((door_dir[0], door_dir[1], 0)).normalized(); ang = math.atan2(d.y, d.x)
        W, DH, T = 5.0 * s, 8.0 * s, 1.2 * s
        base = C + d * (R - 0.4 * s)
        def arch(w, h, t, push):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); bx = bpy.context.active_object
            bx.scale = (t, w, h - w / 2); bx.location = (push, 0, (h - w / 2) / 2)
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=w / 2, depth=t, location=(push, 0, h - w / 2), rotation=(0, math.pi / 2, 0))
            cy = bpy.context.active_object
            for o in (bx, cy):
                o.location = base + Vector((math.cos(ang) * o.location.x, math.sin(ang) * o.location.x, o.location.z))
                o.rotation_euler = (o.rotation_euler.x, o.rotation_euler.y, ang)
                _applied(o)
            return [bx, cy]
        out["Candy_Gold"] += arch(W + 1.0 * s, DH + 0.6 * s, T, 0.0)
        out["Choc_Milk"] += arch(W, DH, T, 0.25 * s)
        side = Vector((-d.y, d.x, 0))
        out["Candy_Gold"].append(_sphere(0.45 * s, base + d * (T / 2 + 0.35 * s) + side * (W * 0.28) + Vector((0, 0, DH * 0.45)), seg=8, rings=4))
    return out
