"""Paint of the head seen from the front: the drawing itself is laid on face, ear and hairband, corner by corner.
All of them share the soft light of one round form, so the painted planes of the drawing are the only planes that show."""
import math
import numpy as np
from PIL import Image,ImageDraw
from geo import *
import views as PS
from project import blur,box,fill
W,H,K=1024,1024,4                       # sheet for ear and band; four texels per pixel of the drawing
ZONE=dict(band=(8,8,556,480),under=(8,520,556,480),ear=(600,8,240,320))
AT=dict(band=(434,36),under=(434,36),ear=(540,142))   # corner of each zone on the drawing
# outlines on the drawing, in units of the enlarged head (U,V)
SKIN=[(803,476),(893,470),(886,398),(1000,410),(1080,440),(1180,530),(1240,610),(1278,700),(1308,772),(1271,833),(1239,918),(1244,983),(1234,1041),(1197,1147),(1160,1179),(938,1318),(798,1323),(638,1179),(601,1094),(558,1004),(548,844),(545,780),(622,717),(670,664)]
BAND=[(723,265),(808,233),(936,220),(1032,228),(1127,257),(1266,360),(1319,440),(1363,531),(1380,621),(1377,695),(1363,770),(1313,772),(1297,706),(1271,632),(1234,557),(1180,499),(1095,435),(1010,403),(883,379)]
EAR=[(1286,792),(1330,762),(1372,760),(1398,800),(1407,890),(1386,960),(1343,1003),(1298,1039),(1246,1038),(1261,985),(1274,900)]
SCALP=srgb('#d8d4dc'); CEN=V((0,.065,1.55))
def ball(p): n=V((p.x*1.25,p.y-CEN.y,(p.z-CEN.z)*.75)); return n.normalized()
def paint(m,uvp,d,ref,start):
    """start: first faces of the left ear, the right ear and the band (see heroine.py)"""
    R=np.asarray(Image.open(ref).convert('RGB'),np.float32); h,w=R.shape[:2]; back=np.array([85,101,124.]); px=lambda p:(lambda q:(300+q[0]/5,q[1]/5))(uvp(p))
    def mask(P,q=4):
        im=Image.new('L',(w*q,h*q)); ImageDraw.Draw(im).polygon([((300+a/5)*q,b/5*q) for a,b in P],fill=255); return np.asarray(im.resize((w,h),Image.BOX),np.float32)/255
    solid=np.abs(R-back).sum(-1)>70; solid=(box(solid.astype(np.float32),1)>.99)|(sum(mask(q) for q in (SKIN,BAND,EAR))>.9)
    A=dict(band=mask(BAND)>.98,ear=box((mask(EAR)>.98).astype(np.float32),2)>.99,under=solid,face=solid&(box((mask(SKIN)>.98).astype(np.float32),1)>.99))
    A['under']=solid&~(box((mask(EAR)>.02).astype(np.float32),2)>.01)   # the ear is not part of the band's inside
    orange=(R[...,0]>R[...,2]*2)&(R[...,0]>140); A['band']&=box((orange&A['band']).astype(np.float32),2)>.99
    lin,srgb_=PS.lin,PS.srgb_; c,s=math.cos(math.radians(18)),math.sin(math.radians(18))
    view=lambda n:np.stack([n[...,0]*c+n[...,1]*s,n[...,2],n[...,0]*s-n[...,1]*c],-1)
    y0,y1,x0,x1=20,300,400,620; F={k:(lambda q:np.where(q[...,None],R[y0:y1,x0:x1],fill(R[y0:y1,x0:x1]*q[...,None],q.astype(np.float32),(1,2,3,4,8,16,32,64))))(a[y0:y1,x0:x1]) for k,a in A.items()}
    def sample(k,Q):
        x=np.clip(Q[...,0]-.5-x0,0,x1-x0-1.01); y=np.clip(Q[...,1]-.5-y0,0,y1-y0-1.01); i,j=x.astype(int),y.astype(int); u,v=(x-i)[...,None],(y-j)[...,None]; I=F[k]; return (I[j,i]*(1-u)+I[j,i+1]*u)*(1-v)+(I[j+1,i]*(1-u)+I[j+1,i+1]*u)*v
    lit=lambda C,n,wr=.22:srgb_(np.clip(lin(C/255)/np.maximum(PS.light(view(n/np.linalg.norm(n,axis=-1,keepdims=True)),wr),.05),0,1))*255
    vn=[V() for _ in m.v]; fn=[]
    for f in m.f:
        n=fnormal([m.v[k] for k in f]); fn.append(n)
        for k in f: vn[k]+=n
    m.nrm={}
    # ---- ear and band: a sheet that simply is the drawing
    O=np.zeros((H,W,3),np.float32)
    for k,(X,Y,w_,h_) in ZONE.items():
        yy,xx=np.mgrid[0:h_,0:w_]; Q=np.stack([AT[k][0]+(xx+.5)/K,AT[k][1]+(yy+.5)/K],-1); O[Y:Y+h_,X:X+w_]=sample(k,Q)
    hair=np.median(R[141:148,553:557].reshape(-1,3),0); X,Y=ZONE['under'][:2]; O[Y+400:Y+464,X+440:X+512]=hair
    el,er,bd,end=start
    for i in range(el,end):
        f=m.f[i]; j=(i-bd)%6 if bd<=i<end else -1; k='ear' if i<bd else 'under' if j in (0,5) else 'band'; q=[]; X,Y,w_,h_=ZONE[k]; nn=[]
        for a in f:
            p=m.v[a]; p=V((abs(p.x),p.y,p.z if p.x>0 else (p.z-1.55)/.62+1.55)) if k=='ear' else p; u,v=px(p); nn.append(ball(m.v[a])); q.append(((X+min(max((u-AT[k][0])*K,1),w_-1))/W,1-(Y+min(max((v-AT[k][1])*K,1),h_-1))/H))
        if j==5: q=[u if (a-min(m.f[bd]))%6==0 else ((X+476)/W,1-(Y+432)/H) for a,u in zip(f,q)]   # the inside of the band lies in the dark of the hair
        if i<bd and (i-(el if i<er else er)) in (1,2): q=[((ZONE['under'][0]+476)/W,1-(ZONE['under'][1]+432)/H)]*len(f)   # back of the ear, seen only through the gap between temple and band
        m.uv[i]=q; m.mat[i]='front'; m.col[i]=(1,1,1); m.noao[i]=True; m.nrm[i]=nn
    # the light is taken out with the normal of the surface point that shows each texel
    N=np.zeros((H,W,3),np.float32)
    for i in range(el,end):
        if el<=i<bd and i>=er: continue
        raster(N,[(a*W,(1-b)*H) for a,b in m.uv[i]],[np.array(n) for n in m.nrm[i]])
    g=np.abs(N).sum(-1)>0; N=np.where(g[...,None],N,fill(N,g.astype(np.float32))); N[np.abs(N).sum(-1)<1e-6]=(0,-1,0)
    Image.fromarray(lit(O,N).clip(0,255).astype(np.uint8)).save(d+'/front.png')
    # ---- face: drawing where it can be seen, older paint (its light adapted) everywhere else
    T=np.asarray(Image.open(d+'/face.png').convert('RGB'),np.float32); h,w=T.shape[:2]; P=np.zeros((h,w,3),np.float32); N0=np.zeros((h,w,3),np.float32); N1=np.zeros((h,w,3),np.float32); X3=np.zeros((h,w,3),np.float32); eye=V((s,-c,0))
    for i,f in enumerate(m.f):
        if m.mat[i]=='body' and m.col[i]==SCALP: m.nrm[i]=[ball(m.v[k]) for k in f]; m.noao[i]=True   # the scalp under the band goes with the sideburn
        if m.mat[i]!='face': continue
        U=[(a*w,(1-b)*h) for a,b in m.uv[i]]; old=[(fn[i].lerp(vn[k].normalized(),m.sm[i])).normalized() for k in f]; m.nrm[i]=[ball(m.v[k]) for k in f]; m.noao[i]=True
        raster(X3,U,[np.array(tuple(m.v[k])) for k in f]); raster(P,U,[np.array((*px(m.v[k]),vn[k].normalized().dot(eye)+2)) for k in f]); raster(N0,U,[np.array(n) for n in old]); raster(N1,U,[np.array(n) for n in m.nrm[i]])
    g=P[...,2]>0; N0[~g]=(0,-1,0); N1[~g]=(0,-1,0); L=lambda n:PS.light(view(n/np.linalg.norm(n,axis=-1,keepdims=True)))
    old=srgb_(np.clip(lin(T/255)*np.clip(L(N0)/L(N1),.5,1.8),0,1))*255; new=lit(sample('face',P),N1)
    M=blur((box((mask(SKIN)>.5).astype(np.float32),2)>.02).astype(np.float32),1)
    x=np.clip(P[...,0].astype(int),0,M.shape[1]-1); y=np.clip(P[...,1].astype(int),0,M.shape[0]-1); a=M[y,x]*np.clip((P[...,2]-2-.03)/.07,0,1)*g; a=np.clip(blur(a,2)/np.maximum(blur(g.astype(np.float32),2),.05),0,1)*g   # full strength up to the seams
    # beyond the drawn edge on her left the skin runs on evenly, and the sideburn reaches back under the band
    u=(P[...,0]-300)*5; v=P[...,1]*5; seen=a>.9; run=fill(new*seen[...,None],seen.astype(np.float32)); sm=lambda x:x*x*(3-2*x); b=sm(np.clip((X3[...,0]-.045)/.02,0,1)); old=old*(1-b[...,None])+run*b[...,None]
    vis=g&(P[...,2]>2)&(X3[...,0]>0); near=lambda u0,v0:(lambda q:q<=np.partition(q[vis],30)[30])(np.where(vis,np.hypot(u-u0,v-v0),1e9))
    at=lambda u0,v0,ax:float(np.median(X3[...,ax][near(u0,v0)])); V_=(640,700,760); ys=[at(q,z,1) for q,z in zip((1232,1238,1242),V_)]; zs=[at(q,z,2) for q,z in zip((1232,1238,1242),V_)]; low=zs[2]-(zs[1]-zs[2])*1.2
    edge=np.interp(X3[...,2],zs[::-1],ys[::-1]); dk=np.clip((X3[...,1]-edge)/.0015,0,1)*np.clip((X3[...,2]-low)/.0015,0,1)*g*(np.abs(X3[...,0])>.05); old=old*(1-dk[...,None])+lit(np.broadcast_to(hair,new.shape),N1)*dk[...,None]
    out=old*(1-a[...,None])+new*a[...,None]
    # sideburn on her left: one clean shape with a straight lower end, plain cheek below it
    X_,Y_,Z_=X3[...,0],X3[...,1],X3[...,2]; hr=lit(np.broadcast_to(hair,new.shape),N1); lf=g*np.clip((X_-.050)/.004,0,1); q=g&(X_>.05)&(np.abs(Z_-low+.026)<.006)&(Y_>edge-.012)&(Y_<edge+.004); ck=np.median(out[q],0) if q.sum()>20 else None; print('cheek',int(q.sum()),ck)
    pu,pv=P[...,0],P[...,1]; Ey=[-.034,-.039,-.026,-.022]; Ez=[1.618,1.5956,1.571,1.5446]; low=Ez[3]; e2=np.interp(Z_,Ez[::-1],Ey[::-1]); 
    if ck is not None: k=lf*np.clip((Y_-Ey[3]+.006)/.004,0,1)*np.clip((low-Z_)/.0012,0,1)*np.clip((Z_-low+.034)/.014,0,1); out=out*(1-k[...,None])+ck*k[...,None]
    # forehead: skin runs up to the band, only the drawn strip beside the bang is hair
    zone=g&(X_>.0)&((pv<121)|(X_>.05))&(Z_>Ez[1]-.004)&(Y_<np.interp(Z_,Ez[::-1],Ey[::-1])+.05); dark=zone&((out.max(-1)<82)|((out[...,0]>out[...,2]*2.9)&(pv<112))|((pv<101)&(pu>506))); clean=zone&~(box(dark.astype(np.float32),5)>.001); base=fill(out*clean[...,None],clean.astype(np.float32),(4,8,16,32,64)); dk2=box(dark.astype(np.float32),4)>.001
    out=np.where((zone&dk2)[...,None],base,out)
    k=(X_>-.03)*g*np.clip((514.5-pu)/.4,0,1)*np.clip((np.interp(pu,[440,458.6,472.9,514.3],[95.3,95,94.7,89.3])-pv)/.3,0,1); out=out*(1-k[...,None])+hr*k[...,None]
    k=lf*np.clip((Y_-e2)/.0012,0,1)*np.clip((Z_-Ez[3])/.0012,0,1)*np.clip((Ez[0]-Z_)/.0012,0,1); out=out*(1-k[...,None])+hr*k[...,None]
    f=fill(out*g[...,None],g.astype(np.float32),(1,2,4,8)); Image.fromarray(np.where(g[...,None],out,np.where(f.sum(-1,keepdims=True)>0,f,T)).clip(0,255).astype(np.uint8)).save(d+'/face.png')
def raster(O,U,A):
    """spread the corner values A over the polygon U"""
    for t in range(1,len(U)-1):
        P=np.array([U[0],U[t],U[t+1]]); Q=np.array([A[0],A[t],A[t+1]]); D=(P[1,0]-P[0,0])*(P[2,1]-P[0,1])-(P[2,0]-P[0,0])*(P[1,1]-P[0,1])
        if abs(D)<1e-4: continue
        x0,y0=np.maximum(np.floor(P.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(P.max(0)).astype(int)+2,(O.shape[1],O.shape[0])); yy,xx=np.mgrid[y0:y1,x0:x1]; xx=xx+.5; yy=yy+.5
        b1=((xx-P[0,0])*(P[2,1]-P[0,1])-(P[2,0]-P[0,0])*(yy-P[0,1]))/D; b2=((P[1,0]-P[0,0])*(yy-P[0,1])-(xx-P[0,0])*(P[1,1]-P[0,1]))/D; b0=1-b1-b2; k=np.minimum(np.minimum(b0,b1),b2)>=-1e-3
        O[y0:y1,x0:x1][k]=(np.stack([b0,b1,b2],-1)@Q)[k]
