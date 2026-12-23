"""Tiny polygon-modelling toolkit used by every asset script (runs inside Blender's Python, `bpy`)."""
import math, random
import numpy as np
import bpy
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

V = Vector

def srgb(h):
    """'#rrggbb' -> linear rgb tuple"""
    if not isinstance(h, str): return tuple(h)
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)

def lerp(a, b, t): return a+(b-a)*t
def sstep(a, b, x):
    t = max(0, min(1, (x-a)/(b-a))) if a != b else float(x > a)
    return t*t*(3-2*t)

class Mesh:
    """verts + faces with per-face material, tint, smoothness (0 flat..1 smooth), per-corner uv, per-vertex weights."""
    def __init__(s, rng=None):
        s.v=[]; s.f=[]; s.uv=[]; s.mat=[]; s.col=[]; s.sm=[]; s.w=[]; s.M=[Matrix()]; s.noao=[]
        s.rng = rng or random.Random(1)
    # transform stack ---------------------------------------------------
    def push(s, loc=(0,0,0), rot=(0,0,0), scale=1):
        sc = Matrix.Diagonal((scale,)*3+(1,)) if not hasattr(scale,'__len__') else Matrix.Diagonal(tuple(scale)+(1,))
        s.M.append(s.M[-1] @ Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ sc); return s
    def pop(s): s.M.pop(); return s
    def __enter__(s): return s
    def __exit__(s,*a): s.pop()
    # raw add -------------------------------------------------------------
    def add(s, verts, faces, mat, uv=None, col=(1,1,1), sm=0, w=None, noao=False, fix=None):
        """uv: callable(local_pos, local_normal, face_index)->(u,v) or list per face. fix: centre fn to orient outward"""
        M=s.M[-1]; base=len(s.v); verts=[V(p) for p in verts]
        flip = M.determinant()<0
        for i,p in enumerate(verts):
            s.v.append(M@p); s.w.append(w[i] if w else None)
        cols = col if callable(col) else (lambda i,c=srgb(col): c)
        for i,f in enumerate(faces):
            f=list(f); n=fnormal([verts[k] for k in f])
            u = uv[i] if isinstance(uv,list) else [uv(verts[k],n,i) for k in f] if uv else [(0,0)]*len(f)
            u=list(u)
            if flip: f.reverse(); u.reverse()
            s.f.append([base+k for k in f]); s.uv.append(u); s.mat.append(mat); s.col.append(srgb(cols(i))); s.sm.append(sm if not callable(sm) else sm(i)); s.noao.append(noao)
        return base
    # primitives ------------------------------------------------------------
    def box(s, size, c=(0,0,0), rot=(0,0,0), mat='wood', col='#ffffff', uv=None, taper=(1,1), jit=0, sm=0, skip=()):
        x,y,z=[a/2 for a in size]; tx,ty=taper; r=s.rng
        vs=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x*tx,-y*ty,z),(x*tx,-y*ty,z),(x*tx,y*ty,z),(-x*tx,y*ty,z)]
        if jit: vs=[tuple(a+r.uniform(-jit,jit) for a in p) for p in vs]
        fs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        fs=[f for i,f in enumerate(fs) if i not in skip]
        s.push(c,rot); b=s.add(vs,fs,mat,uv or s.boxuv(mat),col,sm); s.pop(); return b
    def plank(s, a, b, w, t, mat='wood', col='#ffffff', up=(0,0,1), jit=.0, twist=0, ends=1):
        """board from a to b; each gets its own strip of the plank texture (8 strips, grain along U)"""
        a,b=V(a),V(b); d=b-a; L=d.length; d.normalize(); up=V(up); sd=d.cross(up)
        if sd.length<1e-3: sd=d.cross(V((1,0,0)))
        sd.normalize(); up=sd.cross(d).normalized(); r=s.rng
        k=r.randrange(8); uo=r.random(); usc=1/2.2
        vs=[]
        for p in (a,b):
            for q,h in ((-1,-1),(1,-1),(1,1),(-1,1)):
                vs.append(p+sd*q*w/2*(1+r.uniform(-jit,jit))+up*(h*t/2+r.uniform(-jit,jit)*t)+d*r.uniform(-jit,jit)*w)
        v0=k/8+.008; v1=(k+1)/8-.008; m=(v1-v0)*min(1,t/w)
        uL=uo+L*usc
        side=lambda lo,hi:[(uo,lo),(uL,lo),(uL,hi),(uo,hi)]
        fs=[(3,7,6,2),(0,1,5,4),(1,2,6,5),(0,4,7,3)]
        uv=[[(uo,v0),(uL,v0),(uL,v1),(uo,v1)],[(uo,v0),(uo,v1),(uL,v1),(uL,v0)],[(uo,v0),(uo,v0+m),(uL,v0+m),(uL,v0)],[(uo,v0),(uL,v0),(uL,v0+m),(uo,v0+m)]]
        if ends:
            e=min(.06,w*usc); fs+=[(0,3,2,1),(4,5,6,7)]; uv+=[[(uo,v0),(uo+.02,v0),(uo+.02,v1),(uo,v1)]]*2
        return s.add(vs,[f[::-1] for f in fs],mat,[u[::-1] for u in uv],col,0)
    def boxuv(s, mat):
        sc=TEXSCALE.get(mat,1/2.0); ox,oy=s.rng.random(),s.rng.random()
        M=s.M[-1]; S=M.to_scale()
        def f(p,n,i):
            a=[abs(q) for q in n]; p=V((p.x*S.x,p.y*S.y,p.z*S.z))
            if a[2]>=max(a[0],a[1]): u,v=p.x,p.y
            elif a[0]>a[1]: u,v=p.y,p.z
            else: u,v=p.x,p.z
            return (u*sc+ox,v*sc+oy)
        return f
    def cyl(s, r0, r1, h, c=(0,0,0), rot=(0,0,0), n=8, mat='wood', col='#ffffff', sm=0, caps=(1,1), uv=None, jit=0, vs=None, phase=0):
        """vertical (local z) polygonal cylinder, base at c"""
        rings=[]
        prof = vs or [(0,r0),(h,r1)]
        for z,r in prof:
            rings.append([V((math.cos(2*math.pi*(i+phase)/n)*r*(1+s.rng.uniform(-jit,jit)), math.sin(2*math.pi*(i+phase)/n)*r*(1+s.rng.uniform(-jit,jit)), z)) for i in range(n)])
        s.push(c,rot); b=s.loft(rings,mat,col,sm,caps,uv); s.pop(); return b
    def loft(s, rings, mat, col='#ffffff', sm=0, caps=(1,1), uv=None, w=None, close=True, capsm=0, noao=False):
        """skin a list of equal-length rings. uv: None -> wraps around/along in metres"""
        n=len(rings[0]); R=len(rings); vs=[V(p) for r in rings for p in r]; fs=[]; fuv=[]
        sc=TEXSCALE.get(mat,.5); ou,ov=s.rng.random(),s.rng.random()
        cs=[sum((V(p) for p in r),V())/n for r in rings]
        per=max(sum((V(r[i])-V(r[(i+1)%n])).length for i in range(n)) for r in rings)*sc
        al=[0]
        for i in range(1,R): al.append(al[-1]+max((cs[i]-cs[i-1]).length, .3*sum((V(rings[i][k])-V(rings[i-1][k])).length for k in range(n))/n)*sc)
        N=n if close else n-1
        for i in range(R-1):
            for j in range(N):
                k=(j+1)%n; fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
                fuv.append([(ou+per*j/n,ov+al[i]),(ou+per*(j+1)/n,ov+al[i]),(ou+per*(j+1)/n,ov+al[i+1]),(ou+per*j/n,ov+al[i+1])])
        sgn=0
        for t,f in enumerate(fs):
            i=t//N; P=[vs[k] for k in f]; c=sum(P,V())/4; sgn+=fnormal(P).dot(c-(cs[i]+cs[i+1])/2)
        if sgn<0: fs=[f[::-1] for f in fs]; fuv=[u[::-1] for u in fuv]
        nb=len(fs)
        for which,ri in ((0,0),(1,R-1)):   # caps continue the winding of the side walls
            if caps[which] and close:
                f=[ri*n+j for j in range(n)]
                if (which==0)==(sgn>=0): f=f[::-1]
                fs.append(f); q=[vs[k]-cs[ri] for k in f]; fuv.append([(p.x*sc+p.y*sc*.3+ou,p.z*sc+p.y*sc+ov) for p in q])
        smf=(lambda i:sm if i<nb else capsm)
        return s.add(vs,fs,mat,fuv if uv is None else uv,col,smf,w,noao)
    def tube(s, pts, r, n=6, mat='rope', col='#ffffff', sm=.6, caps=(1,1), close=False):
        pts=[V(p) for p in pts]; rings=[]; up=V((0,0,1))
        for i,p in enumerate(pts):
            d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            a=d.cross(up); a=a.normalized() if a.length>.05 else V((1,0,0)); b=a.cross(d)
            rr=r[i] if hasattr(r,'__len__') else r
            rings.append([p+(a*math.cos(2*math.pi*k/n)+b*math.sin(2*math.pi*k/n))*rr for k in range(n)])
        return s.loft(rings,mat,col,sm,caps)
    def quad(s, pts, mat, uv=((0,0),(1,0),(1,1),(0,1)), col='#ffffff', two=False, noao=False):
        s.add(pts,[(0,1,2,3)],mat,[list(uv)],col,0,noao=noao)
        if two: s.add([p for p in pts],[(3,2,1,0)],mat,[list(uv)[::-1]],col,0,noao=noao)
    def icosphere(s, r, c=(0,0,0), sub=1, mat='leaf', col='#ffffff', sm=.4, scale=(1,1,1), jit=.1, rot=(0,0,0), flatbase=None):
        t=(1+5**.5)/2
        vs=[V(p).normalized() for p in [(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]]
        fs=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
        for _ in range(sub):
            m={}; nf=[]
            def mid(a,b):
                k=(min(a,b),max(a,b))
                if k not in m: m[k]=len(vs); vs.append(((vs[a]+vs[b])/2).normalized())
                return m[k]
            for a,b,c_ in fs:
                x,y,z=mid(a,b),mid(b,c_),mid(c_,a); nf+=[(a,x,z),(b,y,x),(c_,z,y),(x,y,z)]
            fs=nf
        vs=[V((p.x*scale[0],p.y*scale[1],p.z*scale[2]))*r*(1+s.rng.uniform(-jit,jit)) for p in vs]
        if flatbase is not None: vs=[V((p.x,p.y,max(p.z,flatbase))) for p in vs]
        s.push(c,rot); b=s.add(vs,fs,mat,s.boxuv(mat),col,sm); s.pop(); return b
    def merge(s, o, M=None):
        M=M or Matrix(); b=len(s.v); M=s.M[-1]@M; fl=M.determinant()<0
        s.v+=[M@p for p in o.v]; s.w+=o.w
        s.f+=[[b+k for k in (f[::-1] if fl else f)] for f in o.f]; s.uv+=[u[::-1] if fl else u for u in o.uv]
        s.mat+=o.mat; s.col+=o.col; s.sm+=o.sm; s.noao+=o.noao
    # analysis ----------------------------------------------------------------
    def tris(s): return sum(len(f)-2 for f in s.f)
    def bvh(s): return BVHTree.FromPolygons(s.v,s.f)

def fnormal(P):
    n=V()
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)]; n+=V(a).cross(V(b))
    return n.normalized() if n.length>1e-12 else V((0,0,1))

TEXSCALE={'wood':1/2.2,'plaster':1/3.0,'stone':1/2.4,'cobble':1/3,'grass':1/5,'sand':1/5,'rock':1/4,'leaf':1/1.6,'roof':1/2.4,'metal':1/1.5,'rope':1/.5,'cloth':1/1.5}

def ao(m, dist=2.0, rays=20, strength=.6, bvh=None, floor=None, tint=(.55,.62,.85), seed=3, eps=.004):
    """per-corner ambient occlusion, painted as a cool tint. returns list(face)->list(corner)->rgb multiplier"""
    bvh=bvh or m.bvh(); r=random.Random(seed); dirs=[]
    for i in range(rays):
        z=1-(i+.5)/rays; a=i*2.399963; q=math.sqrt(1-z*z); dirs.append((q*math.cos(a),q*math.sin(a),z))
    out=[]; cache={}
    for f,na in zip(m.f,m.noao):
        P=[m.v[k] for k in f]; n=fnormal(P)
        if na: out.append([(1,1,1)]*len(f)); continue
        t=n.orthogonal().normalized(); b=n.cross(t); D=[t*d[0]+b*d[1]+n*d[2] for d in dirs]; c=sum(P,V())/len(P)
        nk=(round(n.x,1),round(n.y,1),round(n.z,1)); row=[]
        for k,p in zip(f,P):
            key=(round(p.x,2) if dist>1 else k,round(p.y,2),round(p.z,2),nk)
            if key not in cache:
                o=p+(c-p)*.06+n*eps*3; h=0
                for d,dl in zip(D,dirs):
                    hit=bvh.ray_cast(o,d,dist)
                    if hit[0] is not None: h+=(1-hit[3]/dist)
                    elif floor is not None and d.z<-.01 and (o.z-floor)/-d.z<dist: h+=1-((o.z-floor)/-d.z)/dist
                a=min(1,h/rays*1.6)*strength; cache[key]=tuple(1-a*(1-q) for q in tint)
            row.append(cache[key])
        out.append(row)
    return out

def images(names, folder, alias={}):
    """create one blender material per texture name (PNG base colour, matte)"""
    mats={}
    for n in names:
        mt=bpy.data.materials.get(n) or bpy.data.materials.new(n)
        try: mt.use_nodes=True
        except Exception: pass
        nt=mt.node_tree; bs=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); bs.inputs['Roughness'].default_value=1; bs.inputs['Metallic'].default_value=0
        im=bpy.data.images.load(f'{folder}/{alias.get(n,n)}.png',check_existing=True); tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=im
        nt.links.new(tx.outputs['Color'],bs.inputs['Base Color']); mats[n]=mt
    return mats

def to_object(m, name, mats, aoc=None, parent=None):
    """convert to a blender object with blended custom normals, uv map and linear vertex colour"""
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in m.v],[],m.f)
    used=[]; [used.append(x) for x in m.mat if x not in used]
    for u in used: me.materials.append(mats[u])
    me.polygons.foreach_set('material_index',[used.index(x) for x in m.mat])
    nl=len(me.loops); uvl=me.uv_layers.new(name='UVMap')
    uvl.data.foreach_set('uv',[c for u in m.uv for q in u for c in q])
    ca=me.color_attributes.new('Color','FLOAT_COLOR','CORNER'); cols=[]
    for i,f in enumerate(m.f):
        c=m.col[i]
        for k in range(len(f)):
            a=aoc[i][k] if aoc else (1,1,1); cols+= [c[0]*a[0],c[1]*a[1],c[2]*a[2],1]
    ca.data.foreach_set('color',cols); me.color_attributes.active_color=ca
    # vertex normals inside each connected part
    vn=[V() for _ in m.v]; fn=[]
    for f in m.f:
        P=[m.v[k] for k in f]; n=fnormal(P); fn.append(n)
        for i,k in enumerate(f):
            a=(P[i-1]-P[i]); b=(P[(i+1)%len(P)]-P[i])
            if a.length>1e-7 and b.length>1e-7: vn[k]+=n*a.angle(b)
    ln=[]
    for f,n,sm in zip(m.f,fn,m.sm):
        for k in f:
            q=vn[k].normalized() if vn[k].length>1e-9 else n
            r=n.lerp(q,sm); ln.append(r.normalized() if r.length>1e-6 else n)
    j=0
    for i,f in enumerate(m.f):
        if i in getattr(m,'nrm',{}): ln[j:j+len(f)]=m.nrm[i]
        j+=len(f)
    me.polygons.foreach_set('use_smooth',[True]*len(m.f)); me.normals_split_custom_set([tuple(x) for x in ln])
    me.update(); ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
    if any(w for w in m.w):
        for i,w in enumerate(m.w):
            for b,x in (w or {}).items():
                if x>0.001: (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([i],x,'REPLACE')
    if parent: ob.parent=parent
    return ob

def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)

def export(path, blend=None, jpeg=True, **k):
    if blend: bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=blend,compress=True)
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_yup=True,export_normals=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,
        export_image_format='JPEG' if jpeg else 'AUTO',export_image_quality=90,export_animations=False,export_extras=True,export_attributes=True,**k)
