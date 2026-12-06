# shared helpers (from build_pirates.py): needs sc, M, SPOTS defined first
def R(x, y, z):
    return Vector((-x, z, y))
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
def cube(size, loc, bev=0.0, seg=2):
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
def torus_axis(c, axis, R_, r, maj=16, mnr=6):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r, major_segments=maj, minor_segments=mnr, location=c)
    o = bpy.context.active_object
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(axis).normalized())
    return applied(o)
def mesh_obj(vs, fs, name="M"):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.validate()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def tube(points, r, segs=8, closed=False, stripe=None, step=0.28):
    """A tube along points. With stripe: returns (red, white) objects with twisted candy-cane bands."""
    fine = [points[0]]
    for p in points[1:]:
        n = max(1, int((p - fine[-1]).length / step))
        q0 = fine[-1]; fine += [q0.lerp(p, (i + 1) / n) for i in range(n)]
    pts = fine
    if closed and (pts[0] - pts[-1]).length < 1e-4: pts = pts[:-1]
    vs, rows, prev, L = [], [], None, 0.0
    N = len(pts)
    for k, p in enumerate(pts):
        if k: L += (p - pts[k - 1]).length
        if closed: t = (pts[(k + 1) % N] - pts[k - 1]).normalized()
        else: t = (pts[min(k + 1, N - 1)] - pts[max(k - 1, 0)]).normalized()
        a = (t.cross(Vector((0, 0, 1))) if abs(t.z) < 0.9 else t.cross(Vector((1, 0, 0)))) if prev is None else prev - t * prev.dot(t)
        a.normalize(); prev = a; b = t.cross(a)
        rows.append([len(vs) + s for s in range(segs)])
        for s in range(segs):
            th = 2 * math.pi * s / segs + (math.pi * L / stripe if stripe else 0)
            vs.append(p + r * (math.cos(th) * a + math.sin(th) * b))
    A, B = [], []
    nrow = N if closed else N - 1
    for k in range(nrow):
        k2 = (k + 1) % N
        for s in range(segs):
            f = (rows[k][s], rows[k][(s + 1) % segs], rows[k2][(s + 1) % segs], rows[k2][s])
            (A if (not stripe or (s * 4 // segs) % 2 == 0) else B).append(f)
    if not closed:
        (B if stripe else A).extend([tuple(rows[0][::-1]), tuple(rows[-1])])
    out = []
    for faces in ((A, B) if stripe else (A,)):
        o = mesh_obj(vs, faces, "T")
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bm.to_mesh(o.data); bm.free()
        out.append(o)
    return out if stripe else out[0]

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
    sx, sy = SPOTS[name]; root.location = (sx, sy, 0)
    print("MODEL", name, [o.name for o in objs], sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons), "tris; lowest", round(minz, 3))
    return root

