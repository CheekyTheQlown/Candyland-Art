# Modelling helpers the board regions were built with (box, cyl, sph, torus, tube, ...). Until 2026-12-12 this
# only existed as a text block inside CandyPathTiles.blend; nothing in it was changed.
# Use:  exec(open(r"<art repo>/Board/tools/claude_lib.py").read())
# Careful: Acc.build() shifts everything by (0, -360, 0), the old all-in-one file's world offset. The split
# region files (Board/Regions) are centred on 0, 0, 0: undo that shift, or build with mk() instead.
import bpy,bmesh,math,builtins
from mathutils import Vector,Matrix
L={}
def ss(a,b,x):
    if b==a: return 1.0 if x>=b else 0.0
    t=max(0.0,min(1.0,(x-a)/(b-a))); return t*t*(3-2*t)
def getmat(name,hexc="#FFFFFF",rough=0.5,spec=0.5):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True
    h=hexc.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    c=[x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in c]
    b=m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=rough
    m.diffuse_color=(*c,1); return m
def _finish(me,smooth):
    for p in me.polygons: p.use_smooth=True
    try: me.set_sharp_from_angle(angle=math.radians(smooth))
    except Exception: pass
def mk(name,bm,mat,parent=None,smooth=50,replace=True):
    root=bpy.data.objects.get(parent) if isinstance(parent,str) else parent
    ob=bpy.data.objects.get(name)
    if ob and replace:
        me=ob.data; bpy.data.objects.remove(ob)
        if me.users==0: bpy.data.meshes.remove(me)
        ob=None
    if ob is None:
        me=bpy.data.meshes.new(name); bm.to_mesh(me)
        me.materials.append(getmat(mat) if isinstance(mat,str) else mat)
        ob=bpy.data.objects.new(name,me)
        cols=root.users_collection if root else [bpy.context.scene.collection]
        for c in cols: c.objects.link(ob)
        if root:
            ob.parent=root; ob.matrix_parent_inverse=root.matrix_world.inverted()
        _finish(me,smooth)
    else:
        mi=ob.matrix_world.inverted()
        bm2=bmesh.new(); bm2.from_mesh(ob.data)
        bmesh.ops.transform(bm,matrix=mi,verts=bm.verts)
        tmp=bpy.data.meshes.new("tmp"); bm.to_mesh(tmp); bm2.from_mesh(tmp); bpy.data.meshes.remove(tmp)
        bm2.to_mesh(ob.data); bm2.free(); _finish(ob.data,smooth)
    return ob
class Acc:
    def __init__(s): s.d={}
    def bm(s,name,mat,root):
        k=name
        if k not in s.d: s.d[k]=(bmesh.new(),mat,root)
        return s.d[k][0]
    def build(s,replace=True,smooth=50):
        out=[]
        for name,(bm,mat,root) in s.d.items():
            bmesh.ops.translate(bm,vec=(0,-360,0),verts=bm.verts)
            out.append(mk(name,bm,mat,root,smooth,replace)); bm.free()
        s.d={}; return out
def box(bm,c,size,M=None):
    M=M or Matrix()
    r=bmesh.ops.create_cube(bm,size=1.0,matrix=M@Matrix.Translation(c)@Matrix.Diagonal((size[0],size[1],size[2],1)))
    return r
def cyl(bm,c,r1,r2,h,seg=12,yaw=0,M=None,cap=True,tilt=None):
    M=M or Matrix()
    T=Matrix.Translation(c) if not isinstance(c,Matrix) else c
    R=Matrix.Rotation(yaw,4,'Z')
    if tilt is not None: R=R@tilt
    bmesh.ops.create_cone(bm,cap_ends=cap,cap_tris=False,segments=seg,radius1=r1,radius2=r2,depth=h,matrix=M@T@R@Matrix.Translation((0,0,h/2)))
def sph(bm,c,r,u=12,v=8,M=None,R3=None):
    M=M or Matrix(); S=Matrix.Diagonal((*(R3 or (1,1,1)),1))
    bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=r,matrix=M@Matrix.Translation(c)@S)
def torus(bm,M,R,r,u=16,v=8):
    rings=[]
    for i in range(u):
        a=2*math.pi*i/u; ca,sa=math.cos(a),math.sin(a); row=[]
        for j in range(v):
            b=2*math.pi*j/v; rr=R+r*math.cos(b)
            row.append(bm.verts.new(M@Vector((rr*ca,rr*sa,r*math.sin(b)))))
        rings.append(row)
    for i in range(u):
        for j in range(v):
            a,b=rings[i],rings[(i+1)%u]
            bm.faces.new([a[j],b[j],b[(j+1)%v],a[(j+1)%v]])
def tube(bm,pts,r,seg=8,closed=False,cap=True):
    pts=[Vector(p) for p in pts]; n=len(pts); rings=[]
    prev=None
    for i,p in enumerate(pts):
        if closed: t=(pts[(i+1)%n]-pts[(i-1)%n])
        else: t=pts[min(i+1,n-1)]-pts[max(i-1,0)]
        t.normalize()
        if prev is None:
            a=Vector((0,0,1)) if abs(t.z)<0.9 else Vector((1,0,0))
            nx=t.cross(a).normalized()
        else:
            nx=(prev-t*prev.dot(t)).normalized()
        prev=nx; ny=t.cross(nx)
        rr=r(i/(n-1) if n>1 else 0) if callable(r) else r
        rings.append([bm.verts.new(p+(nx*math.cos(2*math.pi*k/seg)+ny*math.sin(2*math.pi*k/seg))*rr) for k in range(seg)])
    m=n if closed else n-1
    for i in range(m):
        a,b=rings[i],rings[(i+1)%n]
        for k in range(seg): bm.faces.new([a[k],a[(k+1)%seg],b[(k+1)%seg],b[k]])
    if cap and not closed:
        try:
            bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
        except Exception: pass
    return rings
def islands(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    seen=set(); out=[]
    for v in bm.verts:
        if v.index in seen: continue
        st=[v]; comp=[]; seen.add(v.index)
        while st:
            x=st.pop(); comp.append(x)
            for e in x.link_edges:
                y=e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        out.append(comp)
    return bm,out
def desc(root):
    out=[root]; st=[root]
    while st:
        x=st.pop()
        for c in x.children: out.append(c); st.append(c)
    return out
def shot2(rootnames,target,camloc,lens,path,res=(1200,900)):
    sc=bpy.context.scene
    cam=bpy.data.objects.get("Claude_Cam")
    if cam is None:
        cd=bpy.data.cameras.new("Claude_Cam"); cam=bpy.data.objects.new("Claude_Cam",cd); sc.collection.objects.link(cam)
    cam.data.lens=lens; cam.data.clip_end=2000; cam.data.clip_start=0.1
    cam.location=camloc
    d=(Vector(target)-Vector(camloc)); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    keep=set()
    for n in rootnames:
        r=bpy.data.objects.get(n)
        if r:
            for o in desc(r): keep.add(o.name)
    saved={}
    for o in sc.objects:
        if o.type in('LIGHT','CAMERA'): continue
        saved[o.name]=o.hide_render; o.hide_render=o.name not in keep
    oldcam=sc.camera; sc.camera=cam
    r=sc.render; old=(r.resolution_x,r.resolution_y,r.resolution_percentage,r.filepath)
    r.resolution_x,r.resolution_y=res; r.resolution_percentage=100; r.filepath=path
    try: bpy.ops.render.render(write_still=True)
    finally:
        for n,h in saved.items():
            o=sc.objects.get(n)
            if o: o.hide_render=h
        sc.camera=oldcam; r.resolution_x,r.resolution_y,r.resolution_percentage,r.filepath=old
for k,v in list(globals().items()):
    if k in("ss","getmat","mk","Acc","box","cyl","sph","torus","tube","islands","desc","shot2"): L[k]=v
builtins._L=L
