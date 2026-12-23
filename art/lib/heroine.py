"""Head, ear, hair and hairband of the player character.
Every silhouette point is given as (U,V) on the concept drawing (its head region enlarged to 1650x1500) and cast
through a reconstruction of the drawing's camera onto a plane of the head, so the model lands on the drawn edges.
Head space: x = her left, -y = forwards, z = up."""
import math
from geo import *
import views as PS
TH=math.radians(18); SX=-.0229; CY,CT=.87,.845; K=math.tan(math.radians(11))/768; D=768*.00118/math.tan(math.radians(11))
_f=V((0,CT-CY,-D)).normalized(); _r=V((1,0,0)); _u=_r.cross(_f)
_c,_s=math.cos(TH),math.sin(TH)
def _loc(p): X,Y,Z=p; X=X-SX; return V((X*_c+Z*_s, X*_s-Z*_c, Y))       # viewer space -> head space
def _view(p): return V((p[0]*_c+p[1]*_s+SX, p[2], p[0]*_s-p[1]*_c))
EYE=_loc((0,CY,D)); MPP=.001367; DZ=.016   # scale of the side and back drawing; the head is built this much above its final place
def ray(U,V_):
    d=_f+_r*((300+U/5-512)*K)+_u*((768-V_/5)*K); p=_loc(tuple(V((0,CY,D))+d)); return (p-EYE).normalized()
def py(U,V_,y): d=ray(U,V_); return EYE+d*((y-EYE.y)/d.y)
def px(U,V_,x): d=ray(U,V_); return EYE+d*((x-EYE.x)/d.x)
def pz(U,V_,Z):
    """point on the drawing at distance Z in front of (+) or behind (-) the head axis, seen by the viewer"""
    n=V((_s,-_c,0)); d=ray(U,V_); return EYE+d*((Z-EYE.dot(n))/d.dot(n))
def uvp(p):
    v=_view(p)-V((0,CY,D)); t=v.dot(_f); return ((512+v.dot(_r)/t/K-300)*5,(768-v.dot(_u)/t/K)*5)
def zat(V_,x,y):
    lo,hi=1.3,1.8
    for _ in range(40):
        m=(lo+hi)/2
        if uvp((x,y,m))[1]>V_: lo=m
        else: hi=m
    return lo
#      centre            nose plane          nose side / chin     inner cheek         outer cheek         side plane          in front of ear
ROWS=[[(0,-.0755,1328),(.009,-.0755,1327),(.0178,-.074,1322),(.034,-.066,1276),(.048,-.056,1222),(.0680,-.043,1146),(.0725,-.010,1036)],
 [(0,-.0825,1237),(.010,-.082,1236),(.021,-.079,1230),(.040,-.071,1195),(.060,-.060,1150),(.0735,-.0445,1095),(.0785,-.010,990)],
 [(0,-.0915,1140),(.010,-.0905,1136),(.021,-.0875,1128),(.0425,-.0775,1092),(.0655,-.0650,1062),(.0815,-.0455,1025),(.0805,-.008,935)],
 [(0,-.0940,1062),(.008,-.0932,1056),(.0205,-.0885,1026),(.043,-.0825,1000),(.067,-.0705,985),(.0862,-.0460,970),(.0810,-.006,880)],
 [(0,-.1125,1003),(.0125,-.1085,1002),(.0205,-.0915,988),(.041,-.0850,960),(.066,-.0730,940),(.0870,-.0465,905),(.0812,-.004,830)],
 [(0,-.1010,900),(.0075,-.0988,900),(.0165,-.0875,895),(.038,-.0830,890),(.065,-.0740,882),(.0862,-.0465,852),(.0812,-.003,780)],
 [(0,-.0935,800),(.0085,-.0922,796),(.021,-.0862,788),(.040,-.0825,800),(.066,-.0720,790),(.0852,-.0455,770),(.0812,-.002,700)],
 [(0,-.0975,700),(.0095,-.0970,700),(.021,-.0950,695),(.042,-.0900,655),(.0655,-.0755,665),(.0835,-.0455,675),(.0815,-.002,620)],
 [(0,-.0960,570),(.012,-.0955,570),(.024,-.0930,565),(.044,-.0850,552),(.063,-.0680,560),(.0790,-.0410,580),(.0815,.000,520)],
 [(0,-.0850,440),(.012,-.0845,440),(.024,-.0810,445),(.042,-.0720,452),(.059,-.0550,470),(.0730,-.0330,490),(.0790,.003,430)],
 [(0,-.0600,330),(.012,-.0590,330),(.022,-.0565,332),(.036,-.0490,338),(.048,-.0370,350),(.0580,-.0200,372),(.0620,.006,335)]]
# profile of the side drawing: depth of the centre line, and of the plane in front of the ear
MIDY=[-.0815,-.0875,-.0965,-.0970,-.1115,-.1000,-.0905,-.0905,-.0880,-.0790,-.0580]
SIDEY=[.020,.020,.020,.022,.022,.024,.024,.024,.024,.022,.012]
for row,mid,side in zip(ROWS,MIDY,SIDEY):
    d=mid-row[0][1]
    for j,k in ((0,1),(1,1),(2,.7),(3,.3)): row[j]=(row[j][0],row[j][1]+d*k,row[j][2])
    x,y,v=row[6]; row[6]=(x-(side-y)*math.tan(TH),side,v)
def slide(p,y): return (p[0]-(y-p[1])*math.tan(TH),y,p[2])
# the temple turns early, so the sideburn sits where the side drawing has it; her right cheek keeps the outline of the front drawing
for i,(a,b) in {7:(-.052,-.008),8:(-.045,-.006),9:(-.034,-.002),10:(-.024,.0)}.items(): ROWS[i][4]=slide(ROWS[i][4],a); ROWS[i][5]=slide(ROWS[i][5],b)
RIGHT=[r[5] for r in ROWS]
for i,b in {0:-.014,1:-.016,2:-.020,3:-.022,4:-.016,5:-.005,6:-.003}.items(): ROWS[i][5]=slide(ROWS[i][5],b)
BACK=[(.80,.052),(.46,.080),(0,.088)],[(.84,.058),(.52,.090),(0,.099)]
def head(fuv,crown=True):
    m=Mesh(random.Random(6)); rows=[]
    U0=[(0,-.040,1.439),(.006,-.040,1.439),(.013,-.039,1.440),(.024,-.036,1.445),(.035,-.030,1.452),(.043,-.022,1.462),(.050,.004,1.490),(.046,.030,1.500),(.028,.045,1.500),(0,.050,1.500)]
    rows.append([V(p) for p in U0])
    for i,r in enumerate(ROWS):
        P=[V((x,y,zat(v,x,y))) for x,y,v in r]; k=min(1,i/3); w=P[-1].x; z=P[-1].z
        s=1 if i<8 else (.96,.90,.72)[i-8]
        for (a,b),(c,d) in zip(*BACK): P.append(V((w*lerp(a,c,k),lerp(b,d,k)*s,z+(.074 if i==0 else .040 if i==1 else 0 if i<8 else .004*(i-7)))))
        rows.append(P)
    q,f=[],[]; b=[py(*k) for k in BB]; a=[py(*k) for k in BF]; b[0].x=a[0].x=0
    for i,(s_,t_) in enumerate(zip(a,b)): d=(s_-t_).normalized()*.022; q+=[s_+d,t_-d]; f+=[(2*i-2,2*i-1,2*i+1,2*i)] if i else []
    bv=BVHTree.FromPolygons(q,f)
    for r in rows[5:]:
        for p in r:
            c=V((0,.03,min(p.z,1.60))); d=p-c; h=bv.ray_cast(c,d.normalized())[3]
            if h and h<d.length+.007: p.xyz=c+d.normalized()*(h-.007)
    rows.append([V((p.x*.42,p.y*.35,1.690)) for p in rows[-1]])
    n=len(rows[0]); full=[r+[V((-p.x,p.y,p.z)) for p in r[-2:0:-1]] for r in rows]
    for r,q in zip(full[1:],RIGHT): r[-5]=V((-q[0],q[1],r[-5].z))
    N=len(full[0]); par=list(range(len(full)-1))
    # extra rows for the lips, the mouth line and the bridge of the nose: flat in the front shape, needed by the side shape
    for i,t in ((5,.47),(4,.5),(3,.5),(2,.45),(1,.5)): full.insert(i+1,[a.lerp(b,t) for a,b in zip(full[i],full[i+1])]); par.insert(i,par[i])
    vs=[p for r in full for p in r]
    fs=[]
    for i in range(len(full)-1):
        for j in range(N):
            a,b,c,d=i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j
            # split quads along the shorter, convex diagonal, mirrored on both sides, so the facets are symmetrical
            fs+=[(a,b,c),(a,c,d)] if (j<N//2)==(par[i] in (1,2,5,6)) else [(a,b,d),(b,c,d)]
    if fnormal([vs[k] for k in fs[8*N*2]]).y>0: fs=[f[::-1] for f in fs]
    top=[(len(full)-1)*N+j for j in range(N)]; fs.append(top if fnormal([vs[k] for k in top]).z>0 else top[::-1])
    # broad planes stay crisp; only the lids and lips are blended a little
    # scalp under and behind the band is hair-coloured, everything else uses the face sheet
    def scalp(f): c=sum((vs[k] for k in f),V())/len(f); return (c.x<-.045 and c.z>1.60) or (c.z>1.605 and c.y>(.008 if c.x>.055 and c.z<1.63 else -.010)) or (c.z>1.566 and c.y>.024) or (c.z>1.468 and c.y>.034)
    bf=BVHTree.FromPolygons(vs,fs); side=PS.head(full,lambda U,V_:bf.ray_cast(EYE,ray(U,V_))[0],DZ,N)
    w=[PS.tag({'head':1},p.x,q) for p,q in zip(vs,side)]
    first=len(m.f); m.add(vs,fs,'face',fuv,'#ffffff',.72,w); m.skull=(first,len(fs)); m.ring=N; m.skin_uv=[list(u) for u in m.uv[first:]]
    hairy(m,[first+i for i,f in enumerate(fs) if scalp(f)]); return m
def hairy(m,faces):
    """these planes of the skull lie under the hair"""
    for i in faces: m.mat[i]='body'; m.uv[i]=[(.10+m.v[k].x*.2,1-(1400+(1.76-m.v[k].z)*600)/2048) for k in m.f[i]]; m.col[i]=srgb('#d8d4dc'); m.sm[i]=.34
def poly(m,vs,fs,mat,uv,col,sm,w,inside):
    """closed facet body: every face is turned to look away from `inside`"""
    P=[V(p) for p in vs]; o=[]
    for f in fs:
        c=sum((P[k] for k in f),V())/len(f); q=inside(c) if callable(inside) else V(inside); o.append(f if fnormal([P[k] for k in f]).dot(c-q)>0 else f[::-1])
    if col=='lit':   # hair: painted light from above and her right, so neighbouring facets separate clearly
        k=[fnormal([P[q] for q in f]).dot(V((-.45,-.35,.82))) for f in o]; col=lambda i:(lambda t:(t,t,t*1.02))(.62+.62*max(0,.5+.5*k[i])**1.3)
    m.add(P,o,mat,uv,col,sm,w)
def ears(m,uvr):
    """angled shell: base on the skull, sharp rim, carved bowl"""
    out=[(u,v,-.014+(u-1243)/166*.082) for u,v in ((1286,792),(1330,760),(1372,756),(1398,800),(1409,890),(1388,960),(1345,1005),(1300,1042),(1243,1041),(1258,985),(1272,900))]
    bowl=[(1312,826),(1345,808),(1374,797),(1381,815),(1386,862),(1366,890),(1343,908),(1338,940),(1292,966),(1288,925),(1298,878)]
    sk=lambda p,n,i:(lambda q:uvr('ear',10+(q[0]-1215)*1.15,10+(q[1]-745)*.78))(uvp((abs(p.x),p.y,p.z if p.x>0 else (p.z-1.55)/.62+1.55)))   # laid out as the drawing sees it, so no two layers share paint
    m.front=[]
    for sd in (1,-1):
        m.front.append(len(m.f)); A=[py(*q) for q in out]; n=len(A); B=[py(u,v,q[2]+.0035) for (u,v),q in zip(bowl,out)]; base=[V((p.x-.013,p.y+.040,p.z)) if i in (0,1,9,10) else V((.056,p.y+.006,p.z)) for i,p in enumerate(A)]; mid=py(1330,880,.050)
        vs=[V((sd*p.x,p.y,p.z if sd>0 else 1.55+(p.z-1.55)*.62)) for p in base+A+B+[mid]]; r=lambda a,b:[(a+i,a+(i+1)%n,b+(i+1)%n,b+i) for i in range(n)]; w=[{'head':1}]*len(vs)
        e=PS.EAR; o=(281,262); I=[(lerp(x,o[0],.33),lerp(y,o[1],.33)) for x,y in e]; w=[PS.tag({'head':1},sd*x_,q) for x_,q in zip([.080]*11+[.101]*11+[.096]*11+[.088],[(x*.94+o[0]*.06,y*.94+o[1]*.06) for x,y in e]+e+I+[o])]
        cols=lambda i:'#ffffff' if i<n else ('#fff2ea' if i<2*n else ('#d8bcae' if (i-2*n) in (0,1,2,3) else '#b99a8c') if sd<0 else '#f0ded4')
        poly(m,vs,r(0,n),'body',sk,cols,.12,w,(sd*.084,.0,1.53)); poly(m,vs,r(n,2*n),'body',sk,lambda i:cols(n+i),.12,w,lambda c:c-V((sd*.6,-.8,0)))
        poly(m,vs[2*n:],[(i,(i+1)%n,n) for i in range(n)],'body',sk,lambda i:cols(2*n+i),.12,w[2*n:],(sd*.035,.075,1.53))
BB=[(924,219,-.020),(1050,232,-.012),(1135,260,-.002),(1265,360,.018),(1330,455,.034),(1366,540,.046),(1383,640,.055),(1366,772,.073)]
BF=[(872,380,-.0735),(965,393,-.0705),(1065,437,-.0630),(1180,522,-.0450),(1232,580,-.0330),(1268,632,-.0200),(1300,712,.0000),(1313,777,.0330)]
BBR=[(705,275,-.004),(808,232,-.014)]; BFR=[(690,400,-.0600),(780,376,-.0700)]   # the far end under the bang
def band(m,uvr):
    m.front.append(len(m.f))
    b=[py(*q) for q in BB]; f=[py(*q) for q in BF]; b[0].x=f[0].x=0
    b=[py(*q) for q in BBR]+b; f=[py(*q) for q in BFR]+f; c0=V((0,.0,1.56)); rs=[]
    for p,q in zip(b,f):
        o=((p+q)/2-c0); o.y*=.6; o.normalize(); rs.append([q-o*.0055+V((0,.006,0)),q+o*.0005,q*.86+p*.14+o*.0035,q*.12+p*.88+o*.0035,p+o*.0002,p-o*.012])
    m.loft(rs,'body',lambda i:srgb('#b8806a' if i%6==0 else '#ffffff'),.22,(1,1),lambda p,n,i:uvr('band',128+p.x*1100,64+(p.y+.03)*900),[PS.tag({'head':1},p.x*1.07+(.003 if p.x>.02 else 0),q) for p,q in zip([p for r in rs for p in r],PS.band())]); m.front.append(len(m.f))
def lock(m,uvr,out,ridge,fr,back,b2=None,tip=()):
    """hair wedge: drawn outline (U,V,Z), drawn inner ridge points, explicit front facets, and a hidden back ridge"""
    P=[py(*q) for q in out+ridge]+[V((x,y,z+DZ)) for x,y,z in back]; n=len(out); r=len(ridge); k=len(back); fs=list(fr); g=n+r
    if k==1: fs+=[(i,(i+1)%n,g) for i in range(n)]
    else:
        near=[min(range(k),key=lambda j:(P[i]-P[g+j]).length) for i in range(n)]
        for i in range(n):
            a,b=near[i],near[(i+1)%n]; fs.append((i,(i+1)%n,g+a)); 
            if a!=b: fs.append(((i+1)%n,g+b,g+a))
    c=sum(P,V())/len(P); w=[{'head':1} for _ in P]
    if b2:
        for t,a in tip: w[t]={'head':1-a,b2:a}
    B=len(m.f)
    def huv(p,nn,i): return uvr('hair',30+((i*97+B*13)%7)*60+(p.x+p.y)*160,60+(1.76-p.z)*1150)
    poly(m,P,fs,'body',huv,'lit',0,w,c)
# hair sheet: the hair of the three drawings side by side; every facet takes its paint from the view that sees it best
SHEET=dict(front=(0,0,330,280,300,0),side=(0,284,265,230,130,100),back=(269,284,262,252,614,100)); SW,SH=600,540
def hair_sheet(front,sides,path):
    import numpy as np; from PIL import Image; import project
    K=3; out=np.zeros((SH*K,SW*K,3),np.float32); known=np.zeros((SH*K,SW*K),np.float32)
    for v,(X,Y,w,h,x,y) in SHEET.items():
        a=np.asarray(Image.open(front if v=='front' else sides).convert('RGB').crop((x,y,x+w,y+h)).resize((w*K,h*K),3),np.float32); mx=a.max(-1)
        ok=(mx<66)&(a[...,0]<a[...,2]*1.5+6)&(a[...,2]<a[...,0]*1.35+4); ok=project.box(ok.astype(np.float32),4)>.985; s=np.s_[Y*K:(Y+h)*K,X*K:(X+w)*K]; known[s]=ok
        f=project.fill(a*ok[...,None],ok.astype(np.float32),(2,4,8,16,32,64,128)); f[f.max(-1)<8]=(34,31,34); out[s]=f
    l=((out/255+.055)/1.055)**2.4*3.0; l=np.clip(l,0,1); out=(1.055*l**(1/2.4)-.055)*255; Image.fromarray(out.clip(0,255).astype(np.uint8)).save(path)
def facets(m,first,only=None):
    S_=V((-2.2,5.5,4.2)).normalized()
    see=dict(front=lambda n:V((n.x*_c+n.y*_s,n.z,n.x*_s-n.y*_c)),side=lambda n:V((n.y,n.z,abs(n.x))),back=lambda n:V((-n.x,n.z,n.y)))
    def at(v,p):
        if v=='front': u,w=uvp(p); a,b=300+u/5,w/5
        else: a,b=(252+p.y/MPP if v=='side' else 727-p.x/MPP),1368-(p.z-DZ)/MPP
        X,Y,w,h,x,y=SHEET[v]; return ((X+min(max(a-x,1),w-1))/SW,1-(Y+min(max(b-y,1),h-1))/SH)
    for i in only or range(first,len(m.f)):
        P=[m.v[k] for k in m.f[i]]; n=fnormal(P).normalized(); q={v:f(n) for v,f in see.items()}; sc={v:q[v].z for v in q}
        if n.x<0: sc['side']-=.35
        v=max(sc,key=sc.get); plain=only is not None and (v!='front' or sc['front']<.45); L=1.75*max(0,q[v].dot(S_))+1.85*(.52+.18*(1+q[v].y)); g=min(1,.95/L); m.mat[i]='hair'; m.uv[i]=[at(v,p) for p in P]; m.col[i]=(g,g,g)
        if plain or v=='side' and n.x<0: m.uv[i]=[(424/SW,1-404/SH)]*len(P); g=min(1,g*(.84+.11*((i*37)%4))); m.col[i]=(g,g,g)   # beyond the front drawing the hair is plain facets
def hull(m,uvr,front,free,light=(-.1,.35,.85),b2=None,ax=None):
    """broad faceted hair mass: front = (U,V,y) on the front drawing, free = (x,y,z) measured in the side and back drawing"""
    import bmesh
    bm=bmesh.new(); [bm.verts.new(p) for p in [py(*q) for q in front]+[V((x,y,z+DZ)) for x,y,z in free]]
    bmesh.ops.convex_hull(bm,input=list(bm.verts)); bm.verts.index_update(); bm.normal_update(); used=sorted({v.index for f in bm.faces for v in f.verts}); k={a:i for i,a in enumerate(used)}; bm.verts.ensure_lookup_table()
    P=[V(bm.verts[a].co) for a in used]; fs=[[k[v.index] for v in f.verts] for f in bm.faces]; bm.free(); c=sum(P,V())/len(P); L=V(light).normalized(); B=len(m.f)
    fs=[f if fnormal([P[q] for q in f]).dot(sum((P[q] for q in f),V())/len(f)-c)>0 else f[::-1] for f in fs]; t=[.80+.95*max(0,.5+.5*fnormal([P[q] for q in f]).dot(L))**1.4+((i*37+B)%5-2)*.035 for i,f in enumerate(fs)]
    w=[{'head':1} for _ in P]
    if b2:
        for i,p in enumerate(P): a=sstep(ax[0],ax[1],-p.x if ax[2]=='x' else -p.z); w[i]={'head':1-a,b2:a} if a>0 else {'head':1}
    m.add(P,fs,'body',lambda p,n,i:uvr('hair',30+((i*97+B*13)%7)*60+(p.x+p.y)*160,60+(1.76-p.z)*1150),lambda i:(t[i],t[i]*.985,t[i]),0,w)
LOCK=lock
def split(m,first,a,b):
    """new vertex in the middle of the hull edge whose ends lie nearest to a and b in the side view"""
    near=lambda q:min(range(first,len(m.v)),key=lambda k:math.dist(PS.cur(m.v[k],DZ),q)); a,b=near(a),near(b); n=len(m.v); m.v.append((m.v[a]+m.v[b])/2); m.w.append(dict(m.w[a])); hit=0
    for i in range(len(m.f)-1,-1,-1):
        f=m.f[i]
        for j in range(len(f)):
            if {f[j],f[(j+1)%len(f)]}=={a,b}:
                r=f[j+1:]+f[:j+1]; T=[[n,p,q] for p,q in zip(r,r[1:])]; hit+=1
                for t in T[1:]:
                    m.f.append(t)
                    for L in (m.uv,m.mat,m.col,m.sm,m.noao): L.append(list(L[i][:3]) if L is m.uv else L[i])
                m.f[i]=T[0]; m.uv[i]=list(m.uv[i][:3]); break
    print('fold',hit,[tuple(round(c) for c in PS.cur(m.v[k],DZ)) for k in (a,b)]); return n
def hair(m,uvr,backlock):
    n0=[]; folds=[]; first=len(m.f)
    def H(*a,**k): n0.append((f'H{len(n0)}',len(m.v))); hull(m,uvr,*a,**k)
    def lock(*a,**k): n0.append((f'L{len(n0)}',len(m.v))); LOCK(*a,**k)
    # back of the head: one big mass, deepest at ear height
    H([],[(.037,.066,1.672),(.018,.075,1.688),(.012,.127,1.668),(-.018,.134,1.651),(.030,.156,1.610),(.040,.1845,1.575),(-.057,.160,1.521),(.030,.158,1.501),(.012,.119,1.448),(-.030,.072,1.419),(-.066,.060,1.436),(-.127,.050,1.5147),
        (-.081,.100,1.6144),(.055,.054,1.437),(.058,.092,1.465),(.092,.098,1.535),(-.062,.108,1.452),(-.06,.02,1.66),(0,.02,1.450),(.02,.03,1.66)])
    # two folds in the outline of the side drawing; flat in every other view
    for a,b,q in PS.FOLD: folds.append((split(m,n0[0][1],a,b),q))
    # her left side: three overlapping wedges behind band and ear
    H([(1225,185,.040),(1467,400,.055),(1472,562,.070),(1375,560,.052),(1262,370,.022),(1132,262,.004)],[(.022,.072,1.688),(.05,.095,1.668),(.066,.105,1.615),(.02,.100,1.62)],(.35,.1,.85))
    H([(1360,540,.060),(1472,558,.076),(1601,768,.085),(1480,962,.080),(1360,986,.076),(1385,800,.074)],[(.072,.115,1.598),(.080,.125,1.550),(.058,.125,1.500),(.02,.09,1.55)],(.35,.1,.85))
    H([(1225,1010,.050),(1378,960,.078),(1363,1152,.052),(1254,1219,.060),(1160,1192,.045),(1150,1050,.040)],[(.046,.135,1.487),(.042,.119,1.452),(.01,.07,1.445)],(.35,.1,.85))
    # her right side under the sweep
    H([],[(-.078,.095,1.618),(-.124,.052,1.5147),(-.068,.058,1.452),(-.110,-.010,1.655),(-.120,-.030,1.540),(-.092,-.020,1.462),(-.060,.0,1.690),(-.05,.02,1.55),(-.104,-.060,1.645),(-.118,-.072,1.565),(-.062,-.050,1.680)],(-.4,.2,.85),'hair2',(.09,.14,'x'))
    # crown sweep and side sweep: solid bodies behind the drawn facets
    H([(125,486,-.108),(300,220,-.093),(685,56,-.028),(960,156,.002),(1010,204,.002),(712,268,-.062)],[(-.079,.100,1.6145),(-.068,.036,1.7195),(.010,.045,1.702),(.037,.068,1.674)],(-.1,.35,.85),'hair1',(.10,.17,'x'))
    H([(112,672,-.128),(238,496,-.113),(80,990,-.136),(415,705,-.118)],[(-.081,.096,1.612),(-.126,.052,1.516),(-.09,.0,1.56)],(-.3,.35,.85),'hair1',(.12,.17,'x'))
    # crown sweep
    lock(m,uvr,[(120,488,-.120),(300,215,-.105),(685,50,-.040),(965,150,-.010),(1016,210,-.012),(930,221,-.030),(800,248,-.050),(712,280,-.078),(430,480,-.110),(235,496,-.112)],[(285,382,-.122),(705,140,-.062)],
         [(0,1,11,10),(1,2,11),(2,3,11),(3,4,11),(4,5,11),(5,6,11),(6,7,11),(7,10,11),(0,10,9),(10,8,9),(10,7,8)],[(-.078,.098,1.622),(-.066,.040,1.7195),(.010,.045,1.702),(.036,.066,1.678)],'hair1',[(0,1),(1,.6),(9,.7),(10,.5)])
    # bang across the forehead
    lock(m,uvr,[(688,250,-.074),(885,378,-.0830),(895,395,-.0825),(868,470,-.0965),(790,478,-.106),(655,703,-.113),(547,778,-.120),(335,886,-.138),(428,482,-.124)],[(776,362,-.106)],
         [(8,0,9),(8,9,6,7),(0,1,9),(1,2,3,9),(3,4,9),(4,5,9),(5,6,9)],[(-.075,-.060,1.60),(-.05,-.06,1.645)],'hair1',[(7,.7),(6,.3)])
    # side sweep
    lock(m,uvr,[(108,668,-.140),(238,490,-.125),(430,470,-.118),(420,700,-.132),(335,886,-.138),(70,1004,-.150)],[(202,690,-.146)],
         [(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)],[(-.125,.0,1.600),(-.115,-.02,1.55)],'hair1',[(5,1),(0,.6),(6,.5),(4,.3)])
    # long lock hanging behind the cheek
    lock(m,uvr,[(272,860,-.060),(420,640,-.075),(600,700,-.040),(640,1000,-.014),(612,1138,.000),(463,1330,-.006),(270,998,-.050)],[(458,1000,-.072)],
         [(i,(i+1)%7,7) for i in range(7)],[(-.100,.030,1.54)],'hair2',[(5,1),(6,.5),(7,.4),(4,.5)])
    facets(m,first); back={}; m.pieces={k:(a,b) for (k,a),b in zip(n0,[q[1] for q in n0[1:]]+[len(m.v)])}
    for (k,a),b in zip(n0,[q[1] for q in n0[1:]]+[len(m.v)]):
        for i in range(a,b): m.w[i]=PS.tag(m.w[i],m.v[i].x,PS.HAIR.get(k,{}).get(i-a) or PS.cur(m.v[i],DZ))
        for i,q in PS.BHAIR.get(k,{}).items(): back[a+i]=q
    for i,q in folds: m.w[i].update(_s=(m.v[i].x,*q))
    f=PS.loose([(PS.curb(m.v[i],DZ),q) for i,q in back.items()])
    for i in range(n0[0][1],len(m.v)): m.w[i]['_b']=back.get(i) or f(PS.curb(m.v[i],DZ))
# ------------------------------------------------------------------ face paint, traced from the drawing
def face(c,cfg,mode,fuv,shade,mix):
    """c: 2048 canvas. Everything is given in drawing coordinates and lands on the face sheet through the head mesh."""
    h=head(fuv); bv=h.bvh(); sk=cfg['skin']; W=2048; r=c.r
    def T(U,V_,mir=0):
        a=ray(U,V_); hit=bv.ray_cast(EYE,a)[0]
        if hit is None: hit=bv.find_nearest(EYE+a*((V((0,-.02,1.55))-EYE).dot(a)))[0]
        u,v=fuv(V((-hit.x if mir else hit.x,hit.y,hit.z))); return (u*W,(1-v)*W)
    def P(pts,col,a=1,bl=1.2,sides=(0,1),curve=False):
        for k in sides: c.poly([T(*q,k) for q in pts],col,a,bl,curve)
    def L(pts,col,w,a=1,bl=0,sides=(0,1),curve=True):
        for k in sides: c.line([T(*q,k) for q in pts],col,w,a,bl,curve)
    lt=shade(sk,.10); dk=shade(sk,-.26); warm=mix(sk,'#b5522a',.4)
    # broad painted planes with crisp edges
    P([(1185,800),(1155,965),(1125,1080),(1010,1250),(935,1330),(1100,1420),(1330,1200),(1330,800)],dk,.62,1,(0,)); P([(1185,800),(1155,965),(1125,1080),(1010,1250),(935,1330),(1100,1420),(1330,1200),(1330,800)],dk,.32,1.5,(1,))      # side of the face
    P([(1230,940),(1155,965),(1125,1080),(1200,1140),(1290,1000)],dk,.20,1.5)
    P([(1070,445),(1180,520),(1240,700),(1230,800),(1185,800),(1150,700),(1085,590)],dk,.40,1.5)                       # temple
    P([(835,470),(1070,445),(1085,590),(1000,625),(835,640)],lt,.30,1.5)                                              # forehead
    P([(900,735),(1170,712),(1185,800),(1165,775),(1060,745),(985,760),(930,860),(880,870)],dk,.24,3)                  # socket
    P([(930,900),(1130,890),(1155,965),(1020,985),(920,960)],lt,.42,1.5); P([(1020,985),(1155,965),(1125,1080),(1040,1060)],warm,.30,1.5)
    P([(838,1240),(950,1230),(930,1322),(838,1328)],lt,.32,1.5); P([(838,1205),(935,1195),(950,1230),(838,1240)],dk,.32,2)
    c.dabs(420,[lt,dk,warm],(30,90),(.012,.035),(0,3.1),3,(0,200,2048,1400),blur=9,wrap=False)
    # nose: lit bridge, shaded flank on both sides (stronger on her right), dark underside
    P([(828,860),(856,862),(884,997),(828,1000)],lt,.36,1.5)
    P([(856,862),(884,997),(916,1002),(908,975),(880,870)],dk,.24,1.5,(0,)); P([(856,862),(884,997),(916,1002),(908,975),(880,870)],dk,.38,2,(1,))
    P([(828,1014),(866,1006),(902,999),(917,1004),(899,1027),(862,1046),(830,1058)],shade(sk,-.34),.95,2.5); P([(828,1010),(858,1008),(848,1034),(828,1042)],shade(sk,-.18),.55,4)
    P([(866,1026),(906,1010),(893,1027),(872,1036)],shade(sk,-.62),.75,2)
    # brow
    up=-16 if mode=='happy' else 0; bc=cfg.get('brow','#1f1d22')
    P([(900,735+up),(912,675+up),(1078,630+up),(1168,706+up),(1084,680+up)],bc,1,1); L([(925,688+up),(1074,645+up)],shade(bc,.12),8,.4,3,curve=False)
    # eyes
    ink='#17121a'; ir=cfg.get('iris','#4e2a17')
    L([(952,770),(990,742),(1050,728),(1118,748)],shade(sk,-.45),7,.6)
    lid=[(933,882),(948,835),(985,790),(1050,768),(1125,776)]; low=[(1132,822),(1112,852),(1075,876),(1010,887)]
    if mode=='open':
        for k in (0,1):
            shp=c.path([T(*q,k) for q in lid+low],True,True); c.c.drawPath(shp,c.P('#fbeeda')); c.c.save(); c.c.clipPath(shp,doAntiAlias=True)
            m,cx,cy=(0,1019,827) if k==0 else (0,681,836)
            C=lambda ox,oy,q,col,a=1,bl=0:c.poly([T(cx+ox+q*1.0*math.cos(t*math.pi/12)*(1 if k==0 else .93),cy+oy+q*math.sin(t*math.pi/12)) for t in range(24)],col,a,bl,True)
            C(0,0,58,shade(ir,-.72)); C(0,0,51,ir); C(-4,20,26,mix(ir,'#a8602f',.5),.6,7); C(2,-3,28,'#130d10')
            c.poly([T(*q,k) for q in ((925,880),(950,825),(985,780),(1050,758),(1130,766),(1130,800),(1050,797),(990,818),(955,862))],'#2a1a26',.55,5); c.c.restore()
            q=(1048,806) if k==0 else (707,831); c.poly([T(q[0]+13*math.cos(t*math.pi/8),q[1]+13*math.sin(t*math.pi/8)) for t in range(16)],'#fff8ee',1,0,True)
        P([(930,884),(938,840),(962,795),(1000,766),(1055,751),(1112,763),(1170,778),(1146,800),(1130,832),(1121,802),(1090,784),(1045,779),(995,797),(960,832)],ink,1,.8)
        L(low[1:]+[(945,884)],shade(sk,-.6),4,.7)
    else:
        a=[(932,868),(975,888),(1035,893),(1095,872),(1135,838)] if mode=='blink' else [(935,872),(972,826),(1035,806),(1098,820),(1138,852)]
        P([(928,870),(950,815),(1000,775),(1070,765),(1140,790),(1130,860),(1060,890),(980,890)],shade(sk,-.12),.8,4,curve=True)
        L(a,ink,17); L([a[-1],(1168,802 if mode=='blink' else 838)],ink,9,curve=False)
    # mouth
    lu,ll='#6a2c20','#a34b33'
    if mode=='happy':
        P([(838,1112),(930,1104),(1010,1080),(985,1150),(925,1205),(838,1222)],'#46141a',1,1); P([(838,1116),(930,1108),(1000,1088),(982,1122),(920,1142),(838,1150)],'#f4eadb',1,1); P([(838,1186),(890,1180),(925,1198),(838,1218)],'#bd564a',1,2)
        L([(1024,1072),(935,1098),(868,1104),(838,1110)],lu,15); L([(992,1140),(925,1206),(838,1222)],ll,15)
    else:
        P([(838,1112),(868,1097),(940,1093),(1024,1075),(985,1102),(910,1130),(838,1142)],lu,1,1)
        P([(838,1140),(910,1127),(990,1098),(945,1163),(890,1191),(838,1198)],ll,1,1); P([(838,1160),(900,1150),(938,1140),(890,1176),(838,1182)],shade(ll,.18),.35,4)
        L([(1030,1072),(985,1097),(910,1127),(838,1139)],shade(lu,-.65),5,.9)
    P([(1014,1066),(1042,1086),(1026,1078)],shade(sk,-.62),.8,1.5)
    # shaved hairline: strip under the band, angular sideburn
    hc=cfg['hair']; P([(838,474),(895,469),(1072,446),(1178,522),(1186,626),(1236,704),(1248,886),(1266,886),(1330,760),(1330,500),(1150,300),(838,200)],hc,1,1.2)

def fuse(m,views):
    """one solid shape from three drawings: width and height come from the front view, depth from the side view, the back of the hair from the back view"""
    import numpy as np; from PIL import Image,ImageDraw
    S=np.array(views['side']).reshape(-1,3); B=np.array(views['back']).reshape(-1,3); j=0; Y={}; X={}; kind={}; ZS={}
    for f,r,p in zip(m.f,m.reg,m.part):
        for k in f: Y[k]=-S[j][2]; X[k]=V((B[j][0],Y[k],B[j][1]+DZ)); kind[k]='body' if p else r; ZS[k]=S[j][1]+DZ; j+=1
    # hair corners inside the outline of the front drawing are free to follow the back drawing
    im=Image.new('L',(500,400)); d=ImageDraw.Draw(im); at=lambda p:(lambda q:(q[0]/5+100,q[1]/5+20))(uvp(p))
    for f,p in zip(m.f,m.part):
        if not p: d.polygon([at(m.v[k]) for k in f],fill=255)
    a=np.asarray(im)>0; inner=a.copy()
    for _ in range(5): inner[1:-1,1:-1]&=inner[:-2,1:-1]&inner[2:,1:-1]&inner[1:-1,:-2]&inner[1:-1,2:]
    b0=min(k for k in kind if kind[k]=='band')   # the two rings behind her head's far side keep their own depth
    for r in (0,1):
        for t in range(6): Y[b0+6*r+t]=m.v[b0+6*r+t].y+Y[b0+12+t]-m.v[b0+12+t].y
    out=[V(p) for p in m.v]; v0=min(k for i in range(m.skull[0],sum(m.skull)) for k in m.f[i])
    for k,p in enumerate(m.v):
        if k not in Y: continue
        if kind[k]=='body': out[k]=V((p.x,Y[k],p.z)); continue
        out[k]=py(*uvp(p),Y[k])
        if v0<=k<v0+m.ring: out[k]=V((p.x,Y[k],ZS[k]))   # under the chin only the side view shows the height
        if kind[k]=='hair':
            x,y=(int(round(q)) for q in at(p)); free=0<=x<500 and 0<=y<400 and inner[y,x]; out[k]=out[k].lerp(X[k],sstep(.03,.09,Y[k])*(1 if free else 0))
    m.v=out; F=lambda t:[i for i in range(len(m.f)) if t(m.reg[i],m.part[i])]
    skull=F(lambda r,p:not p and r in('face','scalp','hair_','body')); band=F(lambda r,p:r=='band'); short=F(lambda r,p:p=='shorts')
    tuck(m,skull,band,.0035); tuck(m,F(lambda r,p:p=='leg'),short,.005); tuck(m,F(lambda r,p:p=='torso'),short,.004)
    # hair sweeps: behind the drawn facets lies a closed body made of the same corners
    drop([m,'H5']); drop([m,'H6']); H=m.gone
    crown=solid(m,['L7'],H['H5'],.005); crown+=solid(m,['L9'],H['H6'],.005); solid(m,['L8'],[],.004,.030)
    o={n:m.pieces[n][0] for n in ('L7','L8','L9')}; solid(m,[],[],.010,.02,[o['L8']+i for i in (0,8,7)]+[o['L9']+i for i in (1,2,3)]+[o['L7']+i for i in (6,7,8)])   # closes the joint of the three sweeps
    a,b=m.pieces['H4']; c=sum((m.v[k] for k in range(a,b)),V())/(b-a)   # the filling under the sweeps keeps below them
    for k in range(a,b):
        if m.v[k].z>1.6+DZ: m.v[k]=m.v[k].lerp(c,.45)
    # skin ends under the hairband and behind the ear
    a,n=m.skull; mid=[(lerp(p[0],q[0],.3),lerp(p[1],q[1],.3)) for p,q in zip(PS.BF,PS.BB)]; hid=[]
    for i in range(a,a+n):
        c=sum((m.v[k] for k in m.f[i]),V())/3; x,y=PS.cur(c,DZ); m.mat[i]='face'; m.uv[i]=m.skin_uv[i-a]; m.col[i]=(1,1,1); m.sm[i]=.72
        lim=[(lambda u,v:u>=np.interp(v,[q[1] for q in PS.BF],[q[0] for q in PS.BF])+4 or v<140)(*PS.cur(m.v[k],DZ)) for k in m.f[i]]; hidden=y>=246 or all(lim)
        if hidden and ((c.x<-.045 and c.z>1.60) or y<150 or x>(np.interp(y,[q[1] for q in mid],[q[0] for q in mid]) if y<246 else 287)): hid.append(i)
    hairy(m,hid); return m.v
def drop(a):
    m,name=a; lo,hi=m.pieces[name]; keep=[i for i,f in enumerate(m.f) if not lo<=f[0]<hi]; m.gone=getattr(m,'gone',{}); m.gone[name]=list(range(lo,hi))
    for q in ('f','uv','mat','col','sm','noao','reg','part'): L=getattr(m,q); setattr(m,q,[L[i] for i in keep])
def solid(m,names,extra,off,thick=0,src=()):
    """closed body behind the facets of a lock: its corners a little further from the viewer of the front drawing, and the corners behind them"""
    import bmesh
    src=[k for n in names for k in range(*m.pieces[n])]+list(src); pts=[(m.v[k]+(m.v[k]-EYE).normalized()*off,k) for k in src]+[(V(m.v[k]),k) for k in extra]
    if thick: pts+=[(m.v[k]+(V((0,.03,m.v[k].z-.004))-m.v[k]).normalized()*thick,k) for k in src]
    bm=bmesh.new(); [bm.verts.new(p) for p,k in pts]; bmesh.ops.convex_hull(bm,input=list(bm.verts)); bm.verts.index_update(); base=len(m.v); c=sum((p for p,k in pts),V())/len(pts)
    for p,k in pts: m.v.append(V(p)); m.w.append(dict(m.w[k]))
    for f in bm.faces:
        q=[base+v.index for v in f.verts]; P=[m.v[k] for k in q]
        if fnormal(P).dot(sum(P,V())/len(P)-c)<0: q=q[::-1]
        m.f.append(q); m.uv.append([(0,0)]*len(q)); m.mat.append('hair'); m.col.append((1,1,1)); m.sm.append(0); m.noao.append(False); m.reg.append('hair'); m.part.append(None)
    n=len(bm.faces); bm.free(); return list(range(len(m.f)-n,len(m.f)))
def tuck(m,inner,outer,gap,rounds=60):
    """press the hidden layer back until it lies under the visible one"""
    if not inner or not outer: print('tuck: nothing',len(inner),len(outer)); return
    pts=[]
    for i in outer:
        f=m.f[i]
        for t in range(1,len(f)-1):
            a,b,c=(m.v[k] for k in (f[0],f[t],f[t+1])); n=max(1,min(8,int(max((a-b).length,(b-c).length,(c-a).length)/.006)))
            pts+=[a+(b-a)*(u/n)+(c-a)*(w/n) for u in range(n+1) for w in range(n+1-u)]
    tri=[(f[0],f[t],f[t+1]) for f in (m.f[i] for i in inner) for t in range(1,len(f)-1)]; tot=0
    for r in range(rounds):
        bv=BVHTree.FromPolygons(m.v,tri); push={}
        for p in pts:
            q,n,i,d=bv.find_nearest(p,.05)
            if q is None: continue
            h=(p-q).dot(n)
            if h>=gap or abs(h)<d*.8: continue
            T=tri[i]; w=[1/((m.v[k]-q).length+.003) for k in T]; W=sum(w)
            for k,x in zip(T,w): v=-n*min(.004,(gap-h))*min(1,x/W*1.6); push[k]=v if k not in push or v.length>push[k].length else push[k]
        if not push: break
        for k,v in push.items(): m.v[k]=m.v[k]+v
    print('tuck',len(inner),len(outer),'rounds',r+1,'left',len(push))
def straps(m,d,names,dz):
    """the straps run over the shoulder in one piece: painted by place on the finished body, not by chart"""
    import project,front; from PIL import Image
    n='body'; T=np.asarray(Image.open(f'{d}/{n}.png').convert('RGB'),np.float32)[:800,:1520].copy(); full=np.asarray(Image.open(f'{d}/{n}.png').convert('RGB')).copy(); X=np.zeros((*T.shape[:2],3),np.float32); H,W=full.shape[:2]
    for i,f in enumerate(m.f):
        if m.mat[i]==n and m.reg[i] in ('torsoF','torsoB') and max(m.v[k].z for k in f)-dz>1.30: front.raster(X,[(a*W,(1-b)*H) for a,b in m.uv[i]],[np.array(tuple(m.v[k])) for k in f])
    g=X[...,2]>0; x,y,z=X[...,0],X[...,1],X[...,2]-dz; blue=T[...,2]>T[...,0]*1.05; Z0,Z1=1.335,1.347; ends={}
    for sd in (1,-1):
        for fr in (1,0):
            w=g&(np.abs(z-1.332)<.004)&(x*sd>.03)&(x*sd<.125)&((y<.02) if fr else (y>.03)); b=w&blue; u=np.abs(x[b]); ys=float(np.median(y[b])); w&=~blue; w=project.box(w.astype(np.float32),2)>.3
            ends[sd,fr]=(ys,float(np.percentile(u,1)),float(np.percentile(u,99)),np.median(T[b],0),np.median(T[g&(np.abs(z-1.332)<.006)&~blue&(x*sd>.0)&(x*sd<.05)&((y<.02) if fr else (y>.03))],0)); print('strap',sd,fr,[round(q,3) for q in ends[sd,fr][:3]])
    out=T.copy()
    for sd in (1,-1):
        (ya,ia,oa,ca,ka),(yb,ib,ob,cb,kb)=ends[sd,1],ends[sd,0]; t=np.clip((y-ya)/(yb-ya),0,1); s=(t*t*(3-2*t))[...,None]; e=np.minimum(np.abs(x)-(ia+(ib-ia)*t),(oa+(ob-oa)*t)-np.abs(x)); c=np.clip(e/.0012+.5,0,1)[...,None]
        P=(ka*(1-s)+kb*s)*(1-c)+(ca*(1-s)+cb*s)*c; a=(np.clip((z-Z0)/(Z1-Z0),0,1)*g*(x*sd>=0))[...,None]; out=out*(1-a)+P*a
    near=project.fill(out*g[...,None],g.astype(np.float32),(1,2,4)); edge=~g&(project.box(g.astype(np.float32),3)>0); out=np.where(edge[...,None],near,out); full[:800,:1520]=out.clip(0,255).astype(np.uint8); Image.fromarray(full).save(f'{d}/{n}.png')
