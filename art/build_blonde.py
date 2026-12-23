"""Builds the blonde character (public/assets/blonde.glb): one fixed mesh, skeleton, weights and painted textures, all from art/reference/next_character_sheet.png.
usage: python art/build_blonde.py            (metres, facing -Y in Blender, +Z in glTF; bones as in the player)"""
import math, os, sys, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R+'/art/lib')
import numpy as np, bpy
from PIL import Image, ImageFilter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import geo, blonde_shape as S, blonde_mesh as M, blonde_paint as P
TMP = os.environ.get('ART_TMP', '/tmp/art_tex')+'/blonde'; os.makedirs(TMP, exist_ok=True); SIZE = int(os.environ.get('BLONDE_TEX', 2048)); FACE = 1024
REF = Image.open(R+'/art/reference/next_character_sheet.png').convert('RGB'); T0 = time.time()
say = lambda *a: print('%5.1fs' % (time.time()-T0), *a, flush=True)

def face_uv(q, side):
    a = np.degrees(np.arctan2(np.abs(q[:, 0]), 752-q[:, 1])); u = np.interp(a, [0, 90, 180], [0, .43, .495]); z = q[:, 2].copy()
    for _ in range(12): z = q[:, 2]+[S.jaw(y, k) for y, k in zip(q[:, 1], z)]
    s = np.where(np.abs(q[:, 0]) < 1e-6, side, np.sign(q[:, 0])); return np.stack([.5+s*u, 1-(z-56)/(210-56)], 1)
def unwrap(m):
    """own chart for the head, everything else cut into flat islands and packed; the right half of a pair shares the paint of the left"""
    uv = np.zeros((len(m.tri), 3, 2)); src = [i for i, p in enumerate(m.parts) if p.src is None and p.tex == 'body' and p.paint != 'hair']; keep = np.isin(m.pid, src); idx = np.where(keep)[0]
    used, inv = np.unique(m.tri[idx], return_inverse=True); me = bpy.data.meshes.new('uv'); me.from_pydata([tuple(v) for v in m.v[used]], [], [tuple(map(int, t)) for t in inv.reshape(-1, 3)]); me.update(); ob = bpy.data.objects.new('uv', me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    me.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.002); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    q = np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv', q); q = q.reshape(-1, 3, 2); d = np.array([p.dens for p in m.parts])[m.pid[idx]]; q *= d[:, None, None]; me.uv_layers[0].data.foreach_set('uv', q.ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin=.0028, margin_method='FRACTION'); bpy.ops.object.mode_set(mode='OBJECT')
    q = np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv', q); uv[idx] = q.reshape(-1, 3, 2)*[1, 1-20/SIZE]+[0, 20/SIZE]; bpy.data.objects.remove(ob); first = {}
    for i in range(len(m.parts)): first[i] = np.where(m.pid == i)[0]
    for i, p in enumerate(m.parts):
        if p.src is not None: j = m.parts.index(p.src); uv[first[i]] = uv[first[j]][:, ::-1]
        if p.tex == 'face':
            for t in first[i]: g = m.px[m.tri[t]]; uv[t] = face_uv(g, 1 if g[:, 0].mean() >= 0 else -1); mid = np.linalg.norm(g-[0, 722, 187], axis=1) < .01; uv[t][mid] = [uv[t][~mid, 0].mean(), 1-(209-56)/(210-56)]   # the underside of the chin is laid out below the jaw line
    for k, f in enumerate(planes(m)): uv[m.fac == f] = [(k+.5)*field(m)/SIZE, 8/SIZE]   # every plane of the hair has one colour: one small field in the lowest row
    return uv
def planes(m): return np.unique(m.fac[m.fac > 0])
def field(m): return SIZE//len(planes(m))
def hair_colours(m, img):
    """one flat colour per plane of the hair; the light does the rest"""
    a = np.asarray(img).copy(); w = field(m); base = M.lin(P.C['hair'])/M.light(M.lifted(np.array([0, -1., 0]), np.array([0, 0, .42])))
    for k, f in enumerate(planes(m)): c = base*np.exp(m.parts[int(f)//1000].tone[int(f) % 1000-1]*np.array([.94, 1.02, 1.14])); a[SIZE-16:, k*w:k*w+w] = M.srgb(c/max(1, c.max()))
    return Image.fromarray(a)

def smooth(a, w, s):
    """blur that ignores empty texels"""
    r = max(1, round((math.sqrt(4*s*s+1)-1)/2))   # three box blurs
    def f(q):
        q = q.astype(float)
        for ax in (0, 1)*3: c = np.cumsum(np.pad(q, [(r+1, r) if k == ax else (0, 0) for k in (0, 1)]), ax); n = c.shape[ax]; q = (np.take(c, range(2*r+1, n), ax)-np.take(c, range(0, n-2*r-1), ax))/(2*r+1)
        return q
    d = f(w); return np.stack([f(a[..., i]*w) for i in range(a.shape[-1])], -1)/np.maximum(d, 1e-5)[..., None], d
class Drawings:
    """tone of the three drawings. Asked for a texel, it answers how much lighter or darker than flat paint the drawing is there, with the light taken out"""
    def __init__(s, m, K=3):
        s.K = K; s.z = {}; s.im = {}; ref = np.asarray(REF, float); back = np.abs(ref-[77, 99, 137]).sum(-1) < 46; bad = Image.fromarray((back*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)); s.bad = np.asarray(bad)/255.
        for k, med in (('fine', 0), ('soft', 9)): s.im[k] = M.lin(np.asarray(REF.filter(ImageFilter.MedianFilter(med)) if med else REF.filter(ImageFilter.GaussianBlur(.5)), float))
        for v, (yaw, x0) in M.VIEW.items(): q = M.project(m.v, yaw, x0, K); lo = int(q[:, 0].min())-3; q[:, 0] -= lo; I, B, Z = M.raster(q, m.tri, int(q[:, 0].max())+4, int(q[:, 1].max())+4); s.z[v] = (Z, lo)
    def ask(s, v, W, N, G, flat, kind, edge=.28):
        yaw, x0 = M.VIEW[v]; q = M.project(W, yaw, x0, 1.); a = math.radians(yaw); n, face = [np.stack([V[:, 0]*math.cos(a)+V[:, 1]*math.sin(a), -V[:, 0]*math.sin(a)+V[:, 1]*math.cos(a), V[:, 2]], 1) for V in (N, G)]; Z, lo = s.z[v]
        i = np.clip((q[:, 0]*s.K-lo).astype(int), 0, Z.shape[1]-1); j = np.clip((q[:, 1]*s.K).astype(int), 0, Z.shape[0]-1); seen = q[:, 2] < Z[j, i]+2.5; c = P.sample(s.im[kind], q[:, 0]-.5, q[:, 1]-.5); bad = P.sample(s.bad, q[:, 0]-.5, q[:, 1]-.5)[:, 0]
        r = c/np.maximum(flat*M.light(n), 1e-4); l = np.log(np.maximum(r, 1e-3)); d = l.max(1)-l.min(1); u = (l@[.4, .45, .15])[:, None]; l = u+(l-u)*.25; ok = seen & (bad < .02) & (d < .75) & (np.abs(l.mean(1)) < 1.0); return l, ok*np.clip(-face[:, 1]-edge, 0, 1)**1.4
TONE = dict(skin=('fine', 1.0, .95), torso=('soft', 3.2, .75), shorts=('soft', 4, .75), shoe=('soft', 2.6, .6), sole=('soft', 2, .6), belt=('soft', 3, .5), cuff=('soft', 3, .5))
def occlusion(m, W, N, reach=.11, rays=20):
    bvh = BVHTree.FromPolygons([tuple(v) for v in m.v], [tuple(map(int, t)) for t in m.tri]); out = np.ones(len(W)); D = []
    for i in range(rays): z = 1-(i+.5)/rays; a = i*2.399963; q = math.sqrt(1-z*z); D.append((q*math.cos(a), q*math.sin(a), z))
    for i in range(len(W)):
        n = Vector(N[i]); t = n.orthogonal().normalized(); b = n.cross(t); o = Vector(W[i])+n*.0025; h = 0.
        for d in D:
            k = bvh.ray_cast(o, t*d[0]+b*d[1]+n*d[2], reach)
            if k[0] is not None: h += 1-k[3]/reach
        out[i] = h/rays
    return out
def fill(img, have, rounds=24):
    """grow the paint past the borders of every island"""
    for _ in range(rounds):
        s = np.zeros_like(img); c = np.zeros(have.shape)
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)): h = np.roll(have, (dy, dx), (0, 1)); s += np.roll(img, (dy, dx), (0, 1))*h[..., None]; c += h
        g = ~have & (c > 0); img[g] = s[g]/c[g][:, None]; have = have | g
    img[~have] = img[have].mean(0) if have.any() else 0; return img
def bake(m, uv, tex, size, draw, modes=('open',)):
    ids = [i for i, p in enumerate(m.parts) if p.src is None and p.tex == tex and p.paint != 'hair']; sel = np.where(np.isin(m.pid, ids))[0]; q = uv[sel].reshape(-1, 2); scr = np.stack([q[:, 0]*size, (1-q[:, 1])*size, np.zeros(len(q))], 1); I, B, _ = M.raster(scr, np.arange(len(q)).reshape(-1, 3), size, size, cull=False)
    have = I >= 0; t = sel[I[have]]; b = B[have][:, :, None]; pos = (m.px[m.tri[t]]*b).sum(1); W = (m.v[m.tri[t]]*b).sum(1); N, G = [q/np.linalg.norm(q, axis=1)[:, None] for q in ((m.nrm[t]*b).sum(1), (m.geo[t]*b).sum(1))]; pid = m.pid[t]; out = {}; say(tex, 'texels', len(t))
    ups = np.array([p.lift for p in m.parts], float); frontl = M.light(M.lifted(np.array([0, -1., 0]), ups))[pid]; lay = {}
    for mode in modes:
        c = np.zeros((len(t), 3))
        for i in ids:
            k = pid == i
            if k.any(): p = m.parts[i]; c[k] = P.PAINT[p.paint](pos[k], G[k], p, **({'mode': mode} if tex == 'face' else {}))
        lay[mode] = M.lin(c)/frontl
    say('paint'); tone = np.zeros((size, size, 3)); conf = np.zeros((size, size)); base = lay['open']
    if draw:
        for kind in sorted({m.parts[i].paint for i in ids}):
            if kind not in TONE: continue
            how, blur, amount = TONE[kind]; k = np.isin(pid, [i for i in ids if m.parts[i].paint == kind]); w_, n_, g_, f_, p_ = W[k], N[k], G[k], base[k], pos[k]; num = np.zeros((k.sum(), 3)); wt = np.zeros(k.sum())+1e-9; den = np.zeros(k.sum())+1e-9; mir = np.array([-1, 1, 1]); pair = np.array([m.parts[i].kind for i in pid[k]]); two = np.isin(pid[k], [m.parts.index(p.src) for p in m.parts if p.src is not None])
            other = np.array([0.]*len(p_)); lean = w_[:, 0]*S.PX-p_[:, 0]; wm = w_.copy(); wm[:, 0] = (-p_[:, 0]+lean)/S.PX
            if kind == 'face': f_ = np.broadcast_to(M.lin(P.C['skin'])/frontl[k][0], f_.shape); plain = np.abs(np.log(base[k]/f_)).max(1) < .06
            for v in M.VIEW:
                l, a = draw.ask(v, w_, n_, g_, f_, how)
                if kind == 'face': a = a*plain*(p_[:, 1] < 742)
                if v == 'side' and kind == 'skin': a = a*(1-P.ss(722, 738, p_[:, 1])*P.ss(690, 640, p_[:, 2])*(np.array([m.parts[i].name == 'leg' for i in range(len(m.parts))])[pid[k]]))   # not the shadow of the hand
                g = a**3; num += l*g[:, None]; wt += g; den += a
                if v == 'side': l, a = draw.ask(v, wm, M.lifted(g_*mir, ups[pid[k]]), g_*mir, f_, how); a = a*(p_[:, 0] < 0); a = a*(plain if kind == 'face' else 1)
                else: l, a = draw.ask(v, wm, M.lifted(g_*mir, ups[pid[k]]), g_*mir, f_, how); a = a*two*.999
                g = a**3; num += l*g[:, None]; wt += g; den += a
            g = np.zeros((size, size, 3)); h = np.zeros((size, size)); at = tuple(q[k] for q in np.where(have)); g[at] = num/wt[:, None]; h[at] = np.minimum(den*4, 1); dens = size/np.sqrt(1.9e6) if tex == 'body' else 8.
            s, d = smooth(g, h, blur*(2.6 if tex == 'body' else 8)); j = 1-np.exp(-5*d[at]); mid = np.median(s[at][d[at] > .2], 0) if (d[at] > .2).any() else 0; tone[at] = (s[at]*j[:, None]+mid*(1-j)[:, None])*amount*np.where(np.isin(pid[k], [i for i in ids if m.parts[i].name in ('hand', 'thumb')]), .3, 1)[:, None]; conf[at] = j
        say('tone')
    step = 4 if tex == 'body' else 3; lo = np.zeros((size, size), bool); lo[::step, ::step] = True; k = lo[have]; ao = np.zeros((size, size)); kk = tuple(q[k] for q in np.where(have)); ao[kk] = occlusion(m, W[k], G[k]); w = (have & lo)*1.; s, d = smooth(ao[..., None], w, step*.9); ao = s[..., 0]; say('occlusion', int(k.sum()))
    shade = np.exp(-np.clip(ao*1.5, 0, 1)[..., None]*np.array([.75, 1.0, 1.05])*(1-.62*conf[..., None]))
    for mode in modes:
        img = np.zeros((size, size, 3)); img[have] = lay[mode]; img = img*np.exp(tone)*shade; img /= np.maximum(1, img.max(-1))[..., None]; img = M.srgb(img); out[mode] = Image.fromarray(np.clip(fill(img, have.copy()), 0, 255).astype('uint8'))
    return out

def blend_object(m, uv, tex):
    me = bpy.data.meshes.new('blonde'); me.from_pydata([tuple(v) for v in m.v], [], [tuple(map(int, t)) for t in m.tri]); face = np.array([p.tex == 'face' for p in m.parts])[m.pid]
    for n in ('blonde_body', 'blonde_face'):
        mt = bpy.data.materials.new(n); mt.use_nodes = True; nt = mt.node_tree; bs = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); bs.inputs['Roughness'].default_value = 1; bs.inputs['Metallic'].default_value = 0; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(f'{TMP}/{n}.png'); nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); me.materials.append(mt)
    me.polygons.foreach_set('material_index', face.astype(int)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel()); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.normals_split_custom_set([tuple(n) for n in m.nrm.reshape(-1, 3)]); me.update()
    ob = bpy.data.objects.new('blonde', me); bpy.context.scene.collection.objects.link(ob); ad = bpy.data.armatures.new('blonde_rig'); rg = bpy.data.objects.new('blonde_rig', ad); bpy.context.scene.collection.objects.link(rg); bpy.context.view_layer.objects.active = rg; bpy.ops.object.mode_set(mode='EDIT'); bones = S.bones()
    for k, (p, h, t) in bones.items(): b = ad.edit_bones.new(k); b.head, b.tail, b.roll = h, t, 0
    for k, (p, h, t) in bones.items():
        if p: ad.edit_bones[k].parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for k in bones: ob.vertex_groups.new(name=k)
    for i, w in enumerate(m.w):
        for b, x in w.items(): ob.vertex_groups[b].add([i], x, 'REPLACE')
    ob.parent = rg; mod = ob.modifiers.new('rig', 'ARMATURE'); mod.object = rg; return ob, len(bones)

def build():
    geo.reset(); m = M.assemble(); say(len(m.tri), 'triangles'); uv = unwrap(m); say('unwrapped'); draw = None if os.environ.get('NO_REF') else Drawings(m); body = bake(m, uv, 'body', SIZE, draw); fc = bake(m, uv, 'face', FACE, draw, ('open', 'blink', 'happy'))
    body['open'] = hair_colours(m, body['open']); body['open'].save(TMP+'/blonde_body.png'); fc['open'].save(TMP+'/blonde_face.png'); A = R+'/public/assets/'; [fc[k].save(f'{A}blonde_{k}.jpg', quality=92) for k in ('blink', 'happy')]
    ob, nb = blend_object(m, uv, None); ob.data.calc_loop_triangles(); n = len(ob.data.loop_triangles); os.makedirs(R+'/art/blend', exist_ok=True); geo.export(A+'blonde.glb', R+'/art/blend/blonde.blend'); print(f'TRIS blonde: {n} triangles, {nb} bones, {os.path.getsize(A+"blonde.glb")//1024} KB'); say('done')
if __name__ == '__main__': build()
