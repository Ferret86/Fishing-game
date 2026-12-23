"""Triangles, normals and a small software renderer for the blonde character (used for checks and for baking her paint)."""
import math
import numpy as np
import bpy, bmesh
from mathutils.bvhtree import BVHTree
import blonde_shape as S

class Model: pass
def lifted(n, up): n = n+up; return n/np.linalg.norm(n, axis=-1, keepdims=True)
def weld(parts):
    """torso and arm become one skin: the arm is cut along the line where it leaves the torso, the crease is evened out, both sides keep the same corners there"""
    by = {p.name: p for p in parts if p.src is None}; T, A = by['torso'], by['arm']; obs = []
    for p in (T, A):
        bm = bmesh.new(); vs = [bm.verts.new(v) for v in p.v]
        for f in p.f: bm.faces.new([vs[i] for i in f])
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(p.name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(p.name, me); bpy.context.scene.collection.objects.link(ob); obs.append(ob)
    tree = [BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons]) for o in obs]
    k = obs[0].modifiers.new('u', 'BOOLEAN'); k.operation = 'UNION'; k.solver = 'EXACT'; k.object = obs[1]
    me = bpy.data.meshes.new_from_object(obs[0].evaluated_get(bpy.context.evaluated_depsgraph_get())); bm = bmesh.new(); bm.from_mesh(me); arm = bm.faces.layers.int.new('arm')
    for o in obs: bpy.data.objects.remove(o)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for f in bm.faces: c = f.calc_center_median(); f[arm] = int(tree[1].find_nearest(c)[3] < tree[0].find_nearest(c)[3])
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x < 0], context='FACES')
    seam = lambda: [e for e in bm.edges if len({f[arm] for f in e.link_faces}) == 2]
    pts = np.array([v.co for e in seam() for v in e.verts]); far = lambda c: np.sqrt(((pts-np.array(c))**2).sum(1).min())
    for _ in range(3):   # small triangles near the joint are merged, long ones divided
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 9 and min(far(v.co) for v in e.verts) < 14 and all(v.co.x > 1 for v in e.verts)], cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces[:])
        near = [v for v in bm.verts if far(v.co) < 14 and v.co.x > 1]; bmesh.ops.remove_doubles(bm, verts=near, dist=2.6); bmesh.ops.dissolve_degenerate(bm, dist=.05, edges=bm.edges[:]); bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bmesh.ops.beautify_fill(bm, faces=[f for f in bm.faces if far(f.calc_center_median()) < 14], edges=[e for e in bm.edges if min(far(v.co) for v in e.verts) < 14 and len({f[arm] for f in e.link_faces}) == 1])
    for _ in range(14):
        new = {v: v.co+(sum((e.other_vert(v).co for e in v.link_edges), v.co*0)/len(v.link_edges)-v.co)*(.55*(1-S.step(3, 15, far(v.co)))) for v in bm.verts if v.link_edges and v.co.x > 1 and far(v.co) < 15}
        for v, c in new.items(): v.co = c
    bm.verts.index_update(); V = [tuple(v.co) for v in bm.verts]; rim = np.array([v.co for e in seam() for v in e.verts])
    T.v, A.v = [], []; T.f, A.f = [], []; at = [{}, {}]
    for f in bm.faces:
        o = f[arm]; p = (T, A)[o]; ids = []
        for v in f.verts:
            if v.index not in at[o]: at[o][v.index] = len(p.v); p.v.append(V[v.index])
            ids.append(at[o][v.index])
        p.f.append(tuple(ids))
    n = len(T.v); T.v += [(-x, y, z) for x, y, z in T.v]; T.f += [tuple(i+n for i in f[::-1]) for f in T.f]; T.g, A.g = {}, {}; T.open = A.open = True; wt, wa = T.wf, A.wf; T.rim = rim
    def share(a, b):
        def f(q):
            d = np.sqrt(((rim-[abs(q[0]), q[1], q[2]])**2).sum(1).min()); k = .5*(1-S.step(0, 26, d)); w = {}
            for h, m_ in ((a, 1-k), (b, k)):
                if m_ > 0:
                    for n_, x in h(q).items(): w[n_] = w.get(n_, 0)+x*m_
            return w
        return f
    T.wf, A.wf = share(wt, wa), share(wa, wt)
    for p in parts:
        if p.src is A: p.wf = A.wf
def assemble(parts=None):
    """all parts as one triangle soup: px (sheet position), v (metres), tri, pid (part), nrm (corner normals), weights per vertex"""
    parts = parts or S.parts(); weld(parts); px, wv, wt, tri, pid, nrm, fac = [], [], [], [], [], [], []; base = 0
    done = {}
    for pi_, p in enumerate(parts):
        if p.src is not None:   # the other side: same triangles, seen in the mirror
            P, T, N = done[id(p.src)]; P = P*[-1, 1, 1]; V = np.array([S.world(q, p.kind) for q in P]); px.append(P); wv.append(V); wt += [p.wf(q) for q in P]; tri.append(T[:, ::-1]+base); pid.append(np.full(len(T), pi_)); nrm.append(N[:, ::-1]*[-1, 1, 1]); fac.append(np.zeros(len(T), int)); base += len(V); continue
        bm = bmesh.new(); vs = [bm.verts.new(S.world(q, p.kind)) for q in p.v]; bm.verts.index_update()
        pl = bm.faces.layers.int.new('plane')
        for fi, f in enumerate(p.f):
            g = [i for k, i in enumerate(f) if i != f[k-1]]
            if len(set(g)) < 3: continue
            try: bm.faces.new([vs[i] for i in g])[pl] = p.g.get(fi, -1)+1
            except ValueError: pass
        for i, v in enumerate(bm.verts): v.index = i
        pos = {i: q for i, q in enumerate(p.v)}; lay = bm.verts.layers.int.new('o')
        for v in bm.verts: v[lay] = v.index
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); bmesh.ops.dissolve_degenerate(bm, dist=2e-5, edges=bm.edges[:]); bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS'); bm.verts.index_update(); bm.faces.index_update(); bm.normal_update()
        V = np.array([v.co for v in bm.verts]); T = np.array([[l.vert.index for l in f.loops] for f in bm.faces]); fn = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
        if p.open:   # an open shell: outward = away from its middle
            c = V.mean(0); 
            if (fn*(V[T].mean(1)-c)).sum() < 0: T = T[:, ::-1]; fn = -fn
        elif np.einsum('ij,ij->i', V[T[:, 0]]-V.mean(0), fn).sum() < 0: T = T[:, ::-1]; fn = -fn
        F_ = np.array([f[pl] for f in bm.faces]); ar = np.linalg.norm(fn, axis=1); fu = fn/np.maximum(ar, 1e-14)[:, None]; lim = math.cos(math.radians(p.lim)); inc = [[] for _ in V]
        for i, t in enumerate(T):
            for k in range(3): a, b = V[t[k-1]]-V[t[k]], V[t[(k+1) % 3]]-V[t[k]]; inc[t[k]].append((i, math.acos(max(-1, min(1, a.dot(b)/(np.linalg.norm(a)*np.linalg.norm(b)+1e-14))))))
        N = np.zeros((len(T), 3, 3))
        for i, t in enumerate(T):
            for k in range(3):
                q = sum(fu[j]*w for j, w in inc[t[k]] if fu[j].dot(fu[i]) > lim); q = q/np.linalg.norm(q); r = fu[i]*(1-p.sm)+q*p.sm; N[i, k] = r/np.linalg.norm(r)
        for k in set(F_[F_ > 0]): N[F_ == k] = (lambda q: q/np.linalg.norm(q))(fn[F_ == k].sum(0))
        fac.append(np.where(F_ > 0, F_+pi_*1000, 0)); P = np.array([p.v[v[lay]] for v in bm.verts]); done[id(p)] = (P, T, N); px.append(P); wv.append(V); wt += [p.wf(q) for q in P]; tri.append(T+base); pid.append(np.full(len(T), pi_)); nrm.append(N); base += len(V); bm.free()
    m = Model(); m.parts, m.px, m.v, m.w, m.tri, m.pid, m.nrm = parts, np.concatenate(px), np.concatenate(wv), wt, np.concatenate(tri), np.concatenate(pid), np.concatenate(nrm); m.fac = np.concatenate(fac)
    # around the joint torso and arm take the direction of the common skin, fading out over the next planes
    join = np.where(np.isin(m.pid, [i for i, p in enumerate(parts) if p.name in ('torso', 'arm')]))[0]; rim = parts[0].rim; K = np.round(m.v[m.tri]*2e4).astype(int); fn = np.cross(m.v[m.tri[:, 1]]-m.v[m.tri[:, 0]], m.v[m.tri[:, 2]]-m.v[m.tri[:, 0]]); tot = {}; back = {}
    for t in join:
        for k in range(3): q = tuple(K[t, k]); tot[q] = tot.get(q, 0)+fn[t]; back[q] = m.px[m.tri[t, k]]
    keys = list(tot); X = np.array([back[q] for q in keys])*1.; X[:, 0] = np.abs(X[:, 0]); D = np.sqrt(((X[:, None]-rim[None])**2).sum(2).min(1)); U = np.array([tot[q] for q in keys]); U /= np.linalg.norm(U, axis=1)[:, None]; at = {q: i for i, q in enumerate(keys)}; soft = U.copy(); sx = np.array([back[q][0] for q in keys])
    P_ = np.array([back[q] for q in keys]); near = np.where(D < 34)[0]
    for i in near: g = np.exp(-((P_-P_[i])**2).sum(1)/(2*7.**2))*(U@U[i] > 0); q = (U*g[:, None]).sum(0); soft[i] = q/np.linalg.norm(q)
    for t in join:
        for k in range(3):
            i = at[tuple(K[t, k])]; f = 1-S.step(6, 28, D[i])
            if f > 0: q = m.nrm[t, k]*(1-f)+soft[i]*f; m.nrm[t, k] = q/np.linalg.norm(q)
    # the drawn figure is lit softly from above: lift the shading normals a little, as one would by hand (a fixed property of the mesh)
    m.geo = m.nrm; m.nrm = np.stack([lifted(m.geo[:, k], np.array([p.lift for p in parts])[m.pid]) for k in range(3)], 1)
    for w in m.w:
        t = sum(w.values())
        for k in list(w): w[k] /= t; 
        for k in [k for k in w if w[k] < .004]: del w[k]
    return m

def raster(P, T, W, H, attr=None, cull=True):
    """z-buffer. P: screen x, y, depth (small = near). returns triangle index, barycentrics"""
    Z = np.full((H, W), 1e9); I = np.full((H, W), -1, int); B = np.zeros((H, W, 3))
    for i, t in enumerate(T):
        a, b, c = P[t[0]], P[t[1]], P[t[2]]; d = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d) < 1e-9 or (cull and d > 0): continue
        x0, x1 = max(0, int(min(a[0], b[0], c[0]))), min(W-1, int(max(a[0], b[0], c[0]))+1); y0, y1 = max(0, int(min(a[1], b[1], c[1]))), min(H-1, int(max(a[1], b[1], c[1]))+1)
        if x0 > x1 or y0 > y1: continue
        X, Y = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5); w1 = ((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/d; w2 = ((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/d; w0 = 1-w1-w2
        z = w0*a[2]+w1*b[2]+w2*c[2]; s = (slice(y0, y1+1), slice(x0, x1+1)); q = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (z < Z[s])
        if q.any(): Z[s][q] = z[q]; I[s][q] = i; B[s][q] = np.stack([w0, w1, w2], -1)[q]
    return I, B, Z
VIEW = {'front': (0, S.MID), 'side': (90, S.SIDE0), 'back': (180, 1206.5)}
def project(V, yaw, x0, k=1., oy=0.):
    """orthographic picture in sheet pixels; yaw 0 = front, 90 = her left side"""
    a = math.radians(yaw); X = V[:, 0]*math.cos(a)+V[:, 1]*math.sin(a); D = -V[:, 0]*math.sin(a)+V[:, 1]*math.cos(a); return np.stack([(x0+X*S.PX)*k, (S.FLOOR-V[:, 2]*S.PX-oy)*k, D*S.PX], 1)
def lin(c): c = np.asarray(c, float)/255; return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def srgb(c): c = np.clip(c, 0, 1); return 255*np.where(c <= .0031308, c*12.92, 1.055*c**(1/2.4)-.055)
SUN = np.array([-2.2, -4.2, 6.4]); SUN = SUN/np.linalg.norm(SUN); SUNC = lin([255, 240, 220])*1.75/math.pi; SKY = lin([223, 228, 242])*1.85/math.pi; GND = lin([141, 128, 120])*1.85/math.pi
def light(n):
    """what PaintedMaterial adds up for a normal (z up, light falling from the upper left in front of the viewer)"""
    s = np.clip((n@SUN+.22)/1.22, 0, 1); s = s*(s*.45+.55); h = (n[..., 2]*.5+.5)[..., None]; return s[..., None]*SUNC+GND*(1-h)+SKY*h
