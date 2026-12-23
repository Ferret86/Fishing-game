"""The player, modelled from scratch as one fixed body: girl_head + girl_body = shape, girl_paint = colour.  python art/build_player.py"""
import sys,os,math,json
sys.argv,ARGS=sys.argv[:1],sys.argv[1:]
R=os.path.abspath(os.path.dirname(__file__)+'/..'); sys.path[:0]=[R+'/art',R+'/art/lib']
import numpy as np, bpy
from geo import *
import build_characters as BC, girl_head, girl_body, girl_paint as PT
M=.001367
def pos(p): return (p[0]*M,(p[1]-252)*M,(1368-p[2])*M)
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def leg_w(x,sx,sy):
    """hips -> thigh -> shin -> foot, left and right shared across the middle"""
    t=ss(690,752,sy); sh=ss(945,1008,sy); ft=ss(1252,1282,sy); toe=ss(205,180,sx)*ss(1300,1322,sy) if sx<205 else 0; l=ss(-9,9,x); o={'hips':1-t}
    for q,s in ((l,'L'),(1-l,'R')):
        if q>0: o.update({f'thigh.{s}':t*q*(1-sh),f'shin.{s}':t*q*sh*(1-ft),f'foot.{s}':t*q*sh*ft*(1-toe),f'toe.{s}':t*q*sh*ft*toe})
    return o
def torso_w(x,sx,sy):
    hp=ss(570,640,sy); sp=ss(490,560,sy)*(1-hp); nk=ss(384,350,sy) if sy<384 else 0; ax=abs(x); s='L' if x>0 else 'R'; cl=ss(38,92,ax)*ss(500,440,sy) if sy<500 else 0
    ch=1-hp-sp; o={'hips':hp,'spine':sp,'neck':ch*nk}; r=ch*(1-nk); ar=cl*ss(74,97,ax)*.42; o['clav.'+s]=r*cl*(1-ar)*.62; o['arm.'+s]=r*ar; o['chest']=max(0,r-o['clav.'+s]-o['arm.'+s]); return o
def arm_w(x,sx,sy,tag):
    ax=abs(x); s='L' if x>0 else 'R'; d=ax*.30+sy   # runs down the arm
    a=ss(392,512,sy+max(0,ax-84)*.75); f=ss(560+46,628+46,d); h=ss(705+62,757+62,d); o={}
    base=torso_w(x,sx,sy)
    if a<1: o={k:v*(1-a) for k,v in base.items()}
    for k,v in (('arm',a*(1-f)),('fore',a*f*(1-h)),('hand',a*f*h)): o[f'{k}.{s}']=o.get(f'{k}.{s}',0)+v
    if tag=='hand' and sy>740:
        th=sx<266 and ax<214.5 and sy<823 and (ax<200 or sx<258) ; q=o.pop(f'hand.{s}',0)
        if th: k=ss(752,790,sy); o[f'thumb.{s}']=q*k
        else: k=ss(784,812,sy); o[f'fing.{s}']=q*k
        o[f'hand.{s}']=q*(1-k)
    return o
def hair_w(x,sx,sy):
    a=ss(-70,-124,x)*.55 if x<-70 else 0; k='hair2' if sy>200 else 'hair1'; return {'head':1-a,k:a}
def neck_w(x,sx,sy): h=ss(352,300,sy) if sy<352 else 0; return {'head':h,'neck':1-h} if sy<344 else torso_w(x,sx,sy)
W=dict(cap=torso_w,top=torso_w,skin2=torso_w,denim=leg_w,lining=leg_w,hem=leg_w,leg=leg_w,shoe=leg_w,sole=leg_w,neck=neck_w,hair=hair_w)
SM=dict(cap=.5,skin=.93,ear=.6,cup=.3,neck=.95,top=.72,skin2=.85,arm=.88,hand=.8,denim=.72,hem=0,lining=.5,leg=.62,shoe=.2,sole=0,hair=0,band=.1)
def mesh():
    P=girl_body.build(girl_head.build()); T=list(P.tag); L=list(P.pl); nk=0; ring=12
    for i,t in enumerate(T):   # neck: broad front and back, narrow sides
        if t=='neck' and nk<ring*4: k=nk//2%ring; L[i]='mid neck True' if k in (0,1,10,11) else 'mid neck False' if 4<=k<=7 else 'neck L' if k in (2,3) else 'R neck L'; nk+=1
    for i,(f,t) in enumerate(zip(P.f,P.tag)):
        if t=='skin' and i>=N_HEAD(P): T[i]='skin2'
    # one skin from neck to fingers: corners that touch are shared
    weld={}; mp=list(range(len(P.v))); soft={'neck','skin2','top','arm','hand'}; used={k for f,t in zip(P.f,T) if t in soft for k in f}
    for k in used: mp[k]=weld.setdefault(tuple(round(c,1) for c in P.v[k]),k)
    F=[]; TT=[]; LL=[]
    for f,t,l in zip(P.f,T,L):
        g=tuple(mp[k] for k in f)
        if len(set(g))==3: F.append(g); TT.append(t); LL.append(l)
    return P.v,F,TT,LL
def planes(V_,F,L):
    """one common normal for all triangles of a drawn plane: flat inside, a hard edge to the next"""
    s={}; o={}
    for i,l in enumerate(L):
        if l:
            a,b,c=(np.array(pos(V_[k])) for k in F[i]); o[i]=np.cross(b-a,c-a)
            for g in ([(l,k) for k in F[i]] if l[0]=='~' else [l]): s[g]=s.get(g,0)+o[i]   # '~': rounded inside, but still a hard edge around it
    # the narrow strip behind the jaw is lit like the jaw itself
    for i,l in enumerate(L):
        if l=='~wall': g='jaw' if V_[F[i][0]][0]+V_[F[i][1]][0]+V_[F[i][2]][0]>0 else 'R jaw'; L[i]=g
    u=lambda g:s[g]/np.linalg.norm(s[g]); return {i:[u((L[i],k)) for k in F[i]] if L[i][0]=='~' else [u(L[i])]*3 for i in o}
def N_HEAD(P):
    if not hasattr(P,'nh'): P.nh=len(girl_head.build().f)
    return P.nh
def face_uv(p):
    a=math.atan2(p[0],296-p[1]); return 1024+a*560,60+(p[2]-160)*10.9
def smart_uv(V_,F,idx,size,margin=4):
    me=bpy.data.meshes.new('u'); me.from_pydata([pos(V_[k]) for i in idx for k in F[i]],[],[(3*j,3*j+1,3*j+2) for j in range(len(idx))]); ob=bpy.data.objects.new('u',me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=margin/size,area_weight=0); bpy.ops.object.mode_set(mode='OBJECT')
    u=me.uv_layers.active.data; o=[]
    # remove_doubles keeps the face order
    assert len(me.polygons)==len(idx),(len(me.polygons),len(idx))
    for j,p in enumerate(me.polygons):
        q={tuple(round(c,5) for c in me.vertices[me.loops[l].vertex_index].co):tuple(u[l].uv) for l in p.loop_indices}; r=[]
        for k in F[idx[j]]: w=pos(V_[k]); r.append(q[min(q,key=lambda c:sum((a-b)**2 for a,b in zip(c,w)))])
        o.append(r)
    bpy.data.objects.remove(ob); return o
def build():
    reset(); d=f'{BC.TMP}/player'; os.makedirs(d,exist_ok=True); V_,F,T,L=mesh(); NP=planes(V_,F,L); tone=lambda i:1 if L[i] is None or T[i] in ('sole','shoe') or L[i][0]=='~' else 1+(.10*NP[i][0][2]-.11*abs(NP[i][0][0]))*(.35 if 'digit' in L[i] else 1); A=np.array(V_,float); FS=2048; BS=2048
    ff=[i for i,t in enumerate(T) if t=='skin']; bb=[i for i,t in enumerate(T) if t not in('skin','hair')]; UV=[None]*len(F)
    fu=np.array([[face_uv(V_[k]) for k in F[i]] for i in ff])
    for j,i in enumerate(ff):   # the floor of the jaw gets its own strip along the top, or its paint would show through on the chin
        if 'under' in (L[i] or ''): fu[j]=[(1024+V_[k][0]*6,6+(V_[k][1]-185)*.4) for k in F[i]]
    fp=np.array([[A[k] for k in F[i]] for i in ff])
    for mode,out in (('open',d+'/face.png'),('blink',f'{R}/public/assets/player_blink.jpg'),('happy',f'{R}/public/assets/player_happy.jpg')):
        Q=PT.features(mode); im=PT.raster(FS,ff,fu,fp,lambda i,P:PT.face(P,Q)*tone(ff[i])*(1.17 if 'jaw' in (L[ff[i]] or '') else 1),PT.SKIN); im.save(out,**({'quality':92} if out.endswith('jpg') else {}))
    su=smart_uv(V_,F,bb,BS); bu=np.array([[(a*BS,(1-b)*BS) for a,b in u] for u in su]); PT.raster(BS,bb,bu,np.array([[A[k] for k in F[i]] for i in bb]),lambda i,P:PT.FN[T[bb[i]]](P)*tone(bb[i]),PT.SKIN).save(d+'/body.png')
    for j,i in enumerate(ff): UV[i]=[(a/FS,1-b/FS) for a,b in fu[j]]
    for j,i in enumerate(bb): UV[i]=su[j]
    from PIL import Image; hr=Image.new('RGB',(128,16)); [hr.paste(tuple(int(c*(.62+.62*k/7)) for c in PT.HAIR),(k*16,0,k*16+16,16)) for k in range(8)]; hr.save(d+'/hair.png')   # eight shades: every facet of the hair has its own
    for i,t in enumerate(T):
        if t=='hair': A_,B_,C_=(np.array(pos(V_[k])) for k in F[i]); w=np.cross(B_-A_,C_-A_); w/=np.linalg.norm(w)+1e-9; k=int(np.clip(4.1+2.6*w[2]-.9*w[1]*0+((i*7919)%5-2)*.42,0,7)); UV[i]=[((k+.5)/8,.5)]*3
    m=Mesh(); tagv={}
    for f,t in zip(F,T):
        for k in f: tagv.setdefault(k,t)
    keep=sorted(tagv); ix={k:i for i,k in enumerate(keep)}; ws=[]
    for k in keep:
        x,sx,sy=V_[k]; t=tagv[k]; w=(arm_w(x,sx,sy,t) if t in('arm','hand') else W[t](x,sx,sy) if t in W else {'head':1}); w={a:b for a,b in w.items() if b>.004}; n=sum(w.values()); ws.append({a:b/n for a,b in w.items()})
    m.add([pos(V_[k]) for k in keep],[tuple(ix[k] for k in f) for f in F],'body',[(0,0)]*0 or [UV[i] or [(.5,.5)]*3 for i in range(len(F))],sm=lambda i:SM[T[i]],w=ws)
    m.mat=['face' if t=='skin' else 'hair' if t=='hair' else 'body' for t in T]
    m.nrm={i:[V(q) for q in n] for i,n in NP.items() if T[i] not in ('shoe',)}
    a=ao(m,.16,32,.55,floor=0,tint=(.56,.46,.56)); a=[[tuple(1-(1-c)*.4 for c in q) for q in r] if t=='skin' else r for r,t in zip(a,T)]   # little shade on the face, so the eyes stay clear
    ob=to_object(m,'player',images(['body','face','hair'],d),a); BC.HERO[0]=1; hz=BC.HDZ; BC.HDZ=0; BC.rig('player',ob); BC.HDZ=hz
    me=ob.data; me.calc_loop_triangles(); n=len(me.loop_triangles); export(f'{R}/public/assets/player.glb',f'{R}/art/blend/player.blend')
    p=f'{R}/docs/triangle-counts.json'; o=json.load(open(p)); o['player']=n; json.dump(o,open(p,'w'),indent=1)
    print(f'TRIS player: {n} triangles, {os.path.getsize(f"{R}/public/assets/player.glb")//1024} KB')
if __name__=='__main__': build()
