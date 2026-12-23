"""The skipper, third playable character: skipper_shape = one fixed mesh in the pixels of art/reference/skipper_sheet.png, skipper_paint = colour.  python art/build_skipper.py"""
import sys,os,math,json
sys.argv,ARGS=sys.argv[:1],sys.argv[1:]
R=os.path.abspath(os.path.dirname(__file__)+'/..'); sys.path[:0]=[R+'/art',R+'/art/lib']
import numpy as np, bpy
from PIL import Image
from geo import *
import build_characters as BC, build_player as BP, girl_paint as GP, skipper_shape as S, skipper_paint as P
SM=dict(face=.6,skin=.5,ear=.55,cup=.3,neck=.6,hand=.55,thumb=.6,jumper=.75,rib=.4,boot=.25,rope=.5,brass=.1,trousers=.12)
def face_uv(p,side):
    a=math.degrees(math.atan2(abs(p[0]),744-p[1])); return .5+(math.copysign(1,p[0]) if abs(p[0])>1e-6 else side)*float(np.interp(a,[0,90,180],[0,.47,.5])),1-(p[2]-103)/(206-103)
def build():
    reset(); d=f'{BC.TMP}/skipper'; os.makedirs(d,exist_ok=True); s=S.build(); V_,F,T=s.v,s.f,s.tag; A=np.array(V_); W=np.array([S.world(p) for p in V_]); BP.pos=S.world
    N=np.array([np.cross(W[b]-W[a],W[c]-W[a]) for a,b,c in F]); N/=np.linalg.norm(N,axis=1)[:,None]; ff=[i for i,t in enumerate(T) if t=='face']; bb=[i for i,t in enumerate(T) if t!='face' and t not in P.PLAIN]; UV=[None]*len(F); draw=P.Sheet(R+'/art/reference/skipper_sheet.png',A,F,s.part); P.settle(draw,T,A,F,N)
    FS,BS=1024,2048; tri=lambda ix:np.array([[A[k] for k in F[i]] for i in ix])
    for i in ff: sd=np.sign(sum(V_[k][0] for k in F[i])) or 1; UV[i]=[face_uv(V_[k],sd) for k in F[i]]
    fu=np.array([[(a*FS,(1-b)*FS) for a,b in UV[i]] for i in ff])
    for mode,out in (('open',d+'/face.png'),('blink',f'{R}/public/assets/skipper_blink.jpg'),('happy',f'{R}/public/assets/skipper_happy.jpg')):
        L=P.features(mode); GP.raster(FS,ff,fu,tri(ff),lambda i,q:P.face(q,N[ff[i]],L,draw),P.C['skin']).save(out,**({'quality':92} if out.endswith('jpg') else {}))
    su=BP.smart_uv(V_,F,bb,BS,3)
    q=P.STRIP/BS; su=[[(a,q+b*(1-q)) for a,b in u] for u in su]
    for j,i in enumerate(bb): UV[i]=su[j]
    for i,t in enumerate(T):
        if t in P.PLAIN: UV[i]=P.plain_uv(t,A[list(F[i])],BS)
    P.plain(GP.raster(BS,bb,np.array([[(a*BS,(1-b)*BS) for a,b in u] for u in su]),tri(bb),lambda i,q:P.body(T[bb[i]],q,N[bb[i]],draw),P.C['coat'],1)).save(d+'/body.png')
    m=Mesh(); m.add([tuple(w) for w in W],F,'body',[list(u) for u in UV],sm=lambda i:SM.get(T[i],0),w=[{k:v/sum(w.values()) for k,v in w.items() if v>.004} for w in s.w]); m.mat=['face' if t=='face' else 'body' for t in T]
    a=ao(m,.16,28,.5,floor=0,tint=(.60,.50,.52)); a=[[tuple(1-(1-c)*(.35 if t=='face' else .75) for c in q) for q in r] for r,t in zip(a,T)]
    ob=to_object(m,'skipper',images(['body','face'],d),a)
    ad=bpy.data.armatures.new('skipper_rig'); rg=bpy.data.objects.new('skipper_rig',ad); bpy.context.scene.collection.objects.link(rg); bpy.context.view_layer.objects.active=rg; bpy.ops.object.mode_set(mode='EDIT'); par={}
    for k in BC.BONES:   # same names and order as the other heroes, so every movement fits
        p,h,t=S.BONES[k[:-1]+'L' if k[-2:]=='.R' else k]; sg=-1 if k[-2:]=='.R' else 1; b=ad.edit_bones.new(k); b.head,b.tail=[S.world((q[0]*sg,q[1],q[2])) for q in (h,t)]; b.roll=0; par[k]=p[:-1]+k[-1] if p and p[-2:]=='.L' else p
    for k,p in par.items():
        if p: ad.edit_bones[k].parent=ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); ob.parent=rg; mod=ob.modifiers.new('rig','ARMATURE'); mod.object=rg
    me=ob.data; me.calc_loop_triangles(); n=len(me.loop_triangles); g=f'{R}/public/assets/skipper.glb'; export(g,f'{R}/art/blend/skipper.blend'); p=f'{R}/docs/triangle-counts.json'; o=json.load(open(p)); o['skipper']=n; json.dump(o,open(p,'w'),indent=1); print(f'TRIS skipper: {n} triangles, {len(par)} bones, {os.path.getsize(g)//1024} KB')
if __name__=='__main__': build()
