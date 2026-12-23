"""Head, ears, hairband and hair of the player.
Every corner is (x, sx, sy): x = her left in units of the side/back drawing, sx/sy = its place on the side drawing.
The front drawing shows the same head turned by 13 degrees (see CAM), so one corner has to fit all three pictures."""
import math
import numpy as np
from scipy.spatial import ConvexHull
CAM=dict(yaw=math.radians(13),pitch=math.radians(2),s=1.1534,u0=481.2,v0=1146.5)
def front(p):
    x,y,z=p[0],p[1]-252,1100-p[2]; c,s=math.cos(CAM['yaw']),math.sin(CAM['yaw']); d=-y*c+x*s
    return CAM['u0']+CAM['s']*(x*c+y*s),CAM['v0']-CAM['s']*(z*math.cos(CAM['pitch'])+d*math.sin(CAM['pitch']))
class Part:
    def __init__(s): s.v=[]; s.f=[]; s.tag=[]
    def add(s,vs,fs,tag):
        b=len(s.v); s.v+=[tuple(map(float,p)) for p in vs]; s.f+=[tuple(b+k for k in f) for f in fs]; s.tag+=[tag]*len(fs)
def nrm(a,b,c):
    A,B,C=(np.array([p[0],p[1],-p[2]]) for p in (a,b,c)); return np.cross(B-A,C-A)
def strip(A,B,pos):
    """triangles between two rows of corners (indices), always along the shorter diagonal"""
    i=j=0; o=[]; d=lambda a,b:np.linalg.norm(np.subtract(pos[a],pos[b]))
    while i<len(A)-1 or j<len(B)-1:
        if j==len(B)-1 or (i<len(A)-1 and d(A[i+1],B[j])<=d(A[i],B[j+1])): o.append((A[i],B[j],A[i+1])); i+=1
        else: o.append((A[i],B[j],B[j+1])); j+=1
    return o
# ---- half of the face, row by row from the middle line to the ear
ROWS=[
 [(0,222,174),(14,226,177),(30,234,185),(46,247,200),(54,258,214),(58.5,268,229),(60,284,246)],
 [(0,203,185),(18,208,187),(35,224,191),(49,238,205),(56,250,219),(59.5,264,236),(61,286,258)],
 [(0,190,208),(17,192.5,209),(37,204,212),(51,223,218),(58,243,227),(60.5,262,245),(62,287,268)],
 [(0,187.5,228),(15,189,230),(37,200,228),(55,220,231),(59,246,237),(60.5,264,249),(62,287,278)],
 [(0,190.5,250),(9,193,250),(19,200,250),(37,203,248),(55.3,221,250),(59,254,249),(60.5,268,268),(62,287,287)],
 [(0,187,262.5),(7.5,191,263),(18,199,264),(37,205,264),(54.6,222,267),(57,250,271),(60,272,283)],
 [(0,174.5,273.5),(6.5,179,274),(13,188.5,275),(22,197,276),(40,206,278),(56,228,282),(57.5,260,285)],
 [(0,172,280.5),(6,175.5,282),(15.5,187,282),(22,195,284),(41,207,289),(53,231,293),(55,261,291)],
 [(0,179.5,287.5),(6,181,287.5),(13.5,189.5,287.5),(24,197,290),(36,205,290.5),(48,222,293.5),(49.5,238,294),(52.5,262,297)],
]
LOW=[  # below the nose: mouth and chin
 [(0,181.8,291.5),(5,182.4,291.3),(13,189.5,289.5),(24,197,290),(36,205,290.5),(48,222,293.5),(49.5,238,294),(52.5,262,297)],
 [(0,179.5,297),(5,180,295.8),(16,186.5,296),(30,204.5,294),(40.5,214,297.5),(49.5,233,302),(48,244,301),(51,262,302)],
 [(0,184.5,302.8),(6,185,302.6),(17,191.5,301.2),(30.5,205.5,295),(38.8,214.5,304),(46,230,308.5),(49.8,258,307)],
 [(0,183,307),(6,184,307),(16,190,305.5),(30,206,298),(36,214,310),(41.5,225,313.5),(44.2,251.5,313.4)],
 [(0,189.5,314),(6,190,314),(16,195,313),(23,201.5,312.5),(33.5,216,317),(35,236,319.5)],
 [(0,189.2,329),(8.5,191.5,328.8),(15,198,327),(25.5,209,321.5),(27,223,324.5)],
 [(0,190.5,335.5),(7,195.5,335.2),(12.8,203.6,334.1),(20,212,329)],
]
EDGE=[3,3,3,3,4,4,5,5,5, 5,4,4,4,4,3,2]   # in each row the corner on the edge between the front and the side of the face
UNDER=[(0,262,322),(18,262,320),(27,262,314),(27,264,303)]
KEEP={(30,204.5,294),(30.5,205.5,295),(30,206,298),(22.3,211,328.5),(31,219,323.7)}
def fair(vs,tris,free,steps=8):
    """evens out small bumps between the traced lines without letting the cheeks shrink (Taubin smoothing)"""
    nb={k:set() for k in free}
    for t in tris:
        for a in t:
            if a in nb: nb[a]|={b for b in t if b!=a}
    X=np.array(vs,float)
    for i in range(steps*2):
        d={k:np.mean(X[list(n)],0)-X[k] for k,n in nb.items()}
        for k,v in d.items(): X[k]+=v*(.45 if i%2==0 else -.47)
    for k in free: vs[k]=tuple(X[k])
def face(P):
    vs=[]; idx={}
    def vid(p):
        k=tuple(round(c,2) for c in p)
        if k not in idx: idx[k]=len(vs); vs.append(p)
        return idx[k]
    tris=[]; allrows=ROWS+LOW; R=[[vid(p) for p in r] for r in allrows]
    pl=[]; add=lambda t,n:(tris.extend(t),pl.extend([n]*len(t)))
    for r,(a,b) in enumerate(zip(R,R[1:])): 
        i,j=EDGE[r],EDGE[r+1]; add(strip(a[:i+1],b[:j+1],vs),'~front'); q=strip(a[i:],b[j:],vs); c=len(q) if r<5 else 1 if r==5 else 0; add(q[:c],'temple'); add(q[c:],'jaw')
    # jaw line: ends of the shrinking rows, then the floor of the jaw
    ends=[r[-1] for r in R[len(ROWS)+1:]]
    U=[vid(p) for p in UNDER]; rim=R[-1]+ends[::-1][1:]; dup=[]
    for k in rim: vs.append(tuple(vs[k])); dup.append(len(vs)-1)   # a crisp edge along the jaw
    add(strip(dup,U,vs),'under')
    # back wall behind the ear down to the neck
    wall=[r[-1] for r in R[:len(ROWS)+2]]; back=[vid((q[0]*.8,max(q[1],292)+4,q[2]-2) if q[2]<289 else (q[0]*.55,276,q[2]-14)) for q in (vs[k] for k in wall)]; add(strip(wall,back,vs),'~wall')
    # one straight edge from the cheek bone to the chin
    edge=[R[r][EDGE[r]] for r in range(6,16)]
    for k,sy in zip(edge,(276.8,284,292,292,298,304,310,317,325,334.1)): vs[k]=(*(float(np.interp(sy,(276.8,299.8,334.1),q)) for q in ((52.6,41.4,12.8),(221,216.8,203.6))),sy)   # both corners measured on the front drawing
    fair(vs,tris,[k for k,p in enumerate(vs) if k not in edge and p[0]>=30 and p[1]>203 and p[2]>262 and k not in set(ends+dup+U+back+[r[-1] for r in R]) and p not in KEEP])
    N=len(vs); mir=[]
    for k,p in enumerate(vs): mir.append(k if p[0]==0 else N+sum(1 for q in vs[:k] if q[0]!=0))
    full=vs+[(-p[0],p[1],p[2]) for p in vs if p[0]!=0]; T=[]
    P.pl=[]
    for t,q in zip(tris,pl):
        n=nrm(*(full[k] for k in t)); c=np.mean([full[k] for k in t],0)
        out=np.array([c[0],(c[1]-250),-(c[2]-262)])
        if t[0] in U or t[1] in U or t[2] in U: out=np.array([c[0]*.2,-.3,-1])
        t=t if n@out>0 else t[::-1]; 
        if len(set(t))==3: T+=[t,tuple(mir[k] for k in t[::-1])]; P.pl+=[q,q if q[0]=='~' else 'R '+q]
    P.add(full,T,'skin')
# ---- closed facet bodies
def hull(P,pts,tag):
    p=np.array(pts,float); q=p*[1,1,-1]; h=ConvexHull(q); used=sorted({k for s in h.simplices for k in s}); m={k:i for i,k in enumerate(used)}; c=q[used].mean(0); T=[]
    for s in h.simplices:
        a,b,d=q[s]; T.append(tuple(m[k] for k in (s if np.cross(b-a,d-a)@(a-c)>0 else s[::-1])))
    P.add(p[used],T,tag)
def ball():
    """the mass of hair behind the hairband: the corners of the few large planes on the back drawing, set on a full round body so that it is thick from every side"""
    o=[]
    for x,sy in ((24,145),(-13,159),(-50,166),(-61,189),(28,217),(-42,256),(-84,238),(68,238),(26,279),(2,309),(56,306),(40,323),(-21,328),(-54,317),(-80,284),(52,172)):
        bk=np.interp(sy,[140,170,217,256,281,309,331],[336,362,386,374,356,340,312]); w=np.interp(sy,[140,172,206,243,284,331],[50,72,84,88,78,44] if x<0 else [42,58,70,72,66,46]); o.append((x,304+(bk-304)*(1-min(abs(x)/(w*1.06),1)**2.5)**.4,sy))
    return o+[(-88,304,256),(-86,304,206),(-60,304,160),(-66,304,306),(58,316,200),(62,316,262),(44,310,296),(30,280,170),(-55,262,170)]
def wrap(pts,rx,rf,mid=252,n=2.5,up=None):
    """lays the fringe around the head: a corner may reach far to the side or far to the front, not both, or it sticks out like the peak of a cap when seen
    from between. A corner outside the curve moves onto it and keeps the outline from the front; with `up` a second one, that much higher, keeps the outline from the side"""
    o=[]
    for x,sx,sy in pts:
        f=mid-sx; a=min(abs(x)/rx,.985)
        if x>=0 or f<=0 or a**n+(f/rf)**n<=1: o.append((x,sx,sy)); continue
        o.append((x,mid-rf*(1-a**n)**(1/n),sy)); g=min(f,rf*.9)
        if up is not None: o.append((-rx*(1-(g/rf)**n)**(1/n),mid-g,sy-up))
    return o
HAIR=dict(
 back=ball(),
 upper=[(30,263,148),(40,300,137),(58,303,142),(84,316,177),(83,320,207),(62,283,184),(68,292,200),(46,326,158),(59,331,180),(64,336,202),(22,317,144),(10,308,145),(25,300,205),(72,326,214)],
 middle=[(67,292,196),(80,302,196),(84,322,207),(105,331,245),(85,328,276),(68,321,289),(69,299,238),(40,300,250),(60,298,284),(74,340,244),(62,336,284)],
 lower=[(50,283,289),(60,300,262),(69,317,288),(80,322,275),(66,316,309),(46,304,322),(28,299,319),(62,322,291),(30,320,280)],
 crown=[(19,297,135),(2,276,111),(-37,214,114),(-92,168,145),(-124,148,187.5),(-112,160,188.5),(-60,306,187),(-11,314,157),(24,250,144),(-30,212,160),(-70,250,122),(-52,264,112),(-88,262,130),(-112,214,160),(-104,268,160),(-86,304,172),(-40,308,140)],
 bang=[(-89,170,249),(-78,176,206),(-32,206,159),(3,224,173),(-7,199,187),(-27,177,228),(-80,158,259),(-65,163,190),(-45,180,163),(-47,170,238),(-28,226,186),(-62,200,235),(-60,215,180)],
 sweep=[(-126,137,281),(-119,137,216),(-104,156,188),(-65,164,190),(-52,182,168),(-94,175,250),(-79,160,256),(-98,220,244),(-112,205,205),(-104,232,184),(-60,240,180),(-62,215,240)],
 side=[(-90,232,306),(-108,226,262),(-111,240,214),(-100,262,184),(-70,232,190),(-96,275,212),(-103,262,262),(-66,230,290),(-64,262,280),(-92,218,292),(-60,280,220)],
 rear=[(-94,258,268),(-86,256,300),(-62,250,262),(-62,250,294),(-84,284,318),(-105,276,282),(-104,290,238),(-94,302,204),(-64,280,210),(-84,318,230),(-92,308,280),(-60,280,300),(-58,312,300),(-80,268,302)],
 fill=[(-66,242,176),(-80,262,196),(-84,300,206),(-80,262,236),(-70,238,214),(-80,300,284),(-76,268,292),(-40,250,160),(-40,320,220),(-50,290,300),(-72,244,250),(-8,288,144),(14,286,146),(-68,228,206)],
 lock=[(-86,194,256),(-60,196,232),(-99,178,247),(-76,251,341),(-100,232,278),(-62,181,269),(-60,176,248),(-60,250,300),(-90,204,244),(-60,240,240),(-56,268,300),(-88,262,300)],
)
for k,up in (('crown',24),('bang',None),('sweep',None),('lock',None)): HAIR[k]=wrap(HAIR[k],130,113,up=up)
HAIR['bang']+=[(-70,147,274),(-66,150,212),(-56,160,180)]   # the front lock ends in its own tip, beside the one of the outer lock
# ---- hairband: front and back edge on the side drawing, x from the front drawing
BF=[(211,161),(221,170),(231,181),(244,197),(255,211),(265,225),(277,240)]; BB=[(248,141.5),(259,149),(270,161),(282,179),(291,198),(295.5,220),(297,241)]
BFx=[-22,6,31,49,58,63,66]; BBx=[8,28,43,57,65,69.5,71]
def band(P):
    T=9
    F=[(x,a,b) for x,(a,b) in zip(BFx,BF)]; B=[(x,a,b) for x,(a,b) in zip(BBx,BB)]
    F=[(-50,212,178)]+F; B=[(-14,246,146)]+B; vs=[]; fs=[]; n=len(F); C=np.array([0,262,235.])
    for f,b in zip(F,B):
        f,b=np.array(f,float),np.array(b,float); m=(f+b)/2; o=m-C; o/=np.linalg.norm(o); inn=lambda p:p-(p-C)/np.linalg.norm(p-C)*T
        vs+=[tuple(f),tuple(m+o*3.4),tuple(b),tuple(inn(b)),tuple(inn(f))]
    for i in range(n-1):
        for j in range(5): a,b_=i*5+j,i*5+(j+1)%5; q=(a,b_,b_+5,a+5); nn=nrm(vs[q[0]],vs[q[1]],vs[q[2]]); c=np.mean([vs[k] for k in q],0); ref=np.mean([vs[i*5+k] for k in range(10)],0); d=(c-ref)*[1,1,-1]; fs.append(q if nn@d>0 else q[::-1])
    P.add(vs,[t for q in fs for t in ((q[0],q[1],q[2]),(q[0],q[2],q[3]))],'band')
# ---- ear
OUT=[(265,250),(269,242.5),(277,237.5),(287,236.8),(295,240),(300.5,247),(302.5,257),(300,269),(294,278),(287,284.5),(280,287.5),(270,287),(264,283)]
BOWL=[(273.5,252),(279,246.5),(287,245),(292.5,249),(294,257),(290,266),(283,272),(274.5,275),(273,272),(277,266),(273,259)]
def ear(P,sd):
    lx=lambda a:61+np.interp(a,[264,270,302],[-1.2,4,17]); n=len(OUT); c=np.array([282,262.])
    m=len(BOWL); cb=np.array([284,259.]); rim=[(lx(a),a,b) for a,b in OUT]; inn=[(lx(a)+.6,a,b) for a,b in BOWL]; back=[(lx(a)-6 if a>272 else 56,*(c+(np.array([a,b])-c)*.88)) for a,b in OUT]; root=[(54,*(c+(np.array([a,b])-c)*.6-[4,0])) for a,b in OUT]
    cup=[(lx(a)-2.6,*(cb+(np.array([a,b])-cb)*.80)) for a,b in BOWL]
    vs=rim+back+root+inn+cup; fs=[]
    for i in range(n):
        k=(i+1)%n
        for A,B in ((n,0),(2*n,n)): fs+=[(A+i,A+k,B+k),(A+i,B+k,B+i)]
    ang=lambda k:math.atan2(vs[k][2]-260,vs[k][1]-284); a=sorted(range(n),key=ang); b=sorted(range(3*n,3*n+m),key=ang); fs+=strip(a+[a[0]],b+[b[0]],vs)
    st=[]
    for i in range(m): k=(i+1)%m; st+=[(3*n+i,3*n+k,3*n+m+k),(3*n+i,3*n+m+k,3*n+m+i)]
    vs.append((lx(284)-4.5,284,259)); z=len(vs)-1; fl=[(3*n+m+i,3*n+m+(i+1)%m,z) for i in range(m)]
    def fix(t,ref): 
        n_=nrm(*(vs[k] for k in t)); c_=np.mean([vs[k] for k in t],0); d=(c_-ref)*[1,1,-1]; return t if n_@d>0 else t[::-1]
    skin=[fix(t,np.array([50,282,262])) for t in fs]; shade=[t if nrm(*(vs[k] for k in t))[0]>0 else t[::-1] for t in fl]
    for t in st: n_=nrm(*(vs[k] for k in t)); c_=np.mean([vs[k] for k in t],0)-[0,284,259]; shade.append(t if n_@(c_*[0,-1,1])>0 else t[::-1])
    if sd<0: vs=[(-p[0],p[1],p[2]) for p in vs]; skin=[t[::-1] for t in skin]; shade=[t[::-1] for t in shade]
    P.add(vs,skin,'ear'); b0=len(P.v)-len(vs); P.f+=[tuple(b0+k for k in t) for t in shade]; P.tag+=['cup']*len(shade)
def neck(P):
    """runs from inside the head to the top row of the torso (girl_body.FRONT/BACK)"""
    base=[(0,239.5),(14,242),(25,251),(31,270),(25,289),(14,298),(0,300.5)]; ring=base+[(-x,y) for x,y in base[-2:0:-1]]; n=len(ring); vs=[(x*k,270+(y-270)*k,sy) for sy,k in ((275,.93),(312,.97),(345,1)) for x,y in ring]; fs=[]
    for i in range(2):
        for k in range(n):
            q=(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k); nn=nrm(vs[q[0]],vs[q[1]],vs[q[2]]); c=np.mean([vs[j] for j in q],0)-[0,270,300]; q=q if nn@(c*[1,1,0])>0 else q[::-1]; fs+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    P.add(vs,fs,'neck')
def ribbon(P):
    """the end of the hairband between the locks, seen from behind"""
    A=[(27,143),(39,147.5),(50.5,157),(60,170),(66,184),(69.5,200),(71,214)]; W=[.4,3.5,6.2,7.2,7.2,5.2,.4]
    T=np.array([P.v[k] for f,t in zip(P.f,P.tag) if t=='hair' for k in f]).reshape(-1,3,3)
    def depth(x,z):
        best=0
        for (x0,y0,z0),(x1,y1,z1),(x2,y2,z2) in T:
            D=(x1-x0)*(z2-z0)-(x2-x0)*(z1-z0)
            if abs(D)<1e-6: continue
            b=((x-x0)*(z2-z0)-(x2-x0)*(z-z0))/D; c=((x1-x0)*(z-z0)-(x-x0)*(z1-z0))/D
            if min(b,c,1-b-c)>=-1e-6: best=max(best,y0+b*(y1-y0)+c*(y2-y0))
        return best
    Q=[]
    for i,((x,z),w) in enumerate(zip(A,W)):
        a,b=A[max(i-1,0)],A[min(i+1,len(A)-1)]; t=np.array([b[0]-a[0],b[1]-a[1]],float); t/=np.linalg.norm(t); Q+=[(x,z),(x-t[1]*w,z+t[0]*w)]
    # faces straight back and keeps one depth across its width; a hair-coloured edge closes it towards the ear
    D=np.array([max(depth(*Q[2*i]),depth(*Q[2*i+1]),depth(*np.mean(Q[2*i:2*i+2],0))) for i in range(len(A))]); z=np.array([a[1] for a in A]); f=np.polyval(np.polyfit(z,D,2),z); f+=max(0,(D-f).max())+.8
    n=len(A); vs=[]
    for i in range(n): (x0,z0),(x1,z1)=Q[2*i:2*i+2]; vs+=[(x0,f[i],z0),(x1,f[i],z1),(x1,f[i],z1),(x1+.5,f[i]-12,z1),(x0,f[i],z0),(x0-1,f[i]-12,z0)]
    fix=lambda t,ax,sg:t if nrm(*(vs[k] for k in t))[ax]*sg>0 else t[::-1]; g=[]; h=[]
    for i in range(n-1):
        q=lambda a,b,ax,sg:[fix(t,ax,sg) for t in ((6*i+a,6*i+b,6*i+6+b),(6*i+a,6*i+6+b,6*i+6+a)) if np.linalg.norm(nrm(*(vs[k] for k in t)))>1e-6]
        g+=q(0,1,1,1); h+=q(2,3,0,1)+q(4,5,0,-1)
    P.add(vs,g,'band'); P.add(vs,h,'hair')
def plug(P):
    """closes the back of the jaw towards the neck, so there is no gap from behind or below"""
    q=[(52,262,258),(50,290,258),(49,264,296),(47.5,262,303),(45,271,300.5),(46,288,283),(28,266,314),(20,240,322)]; hull(P,q+[(-x,y,z) for x,y,z in q],'neck')
def build():
    P=Part(); face(P); ear(P,1); ear(P,-1); band(P); neck(P); plug(P)
    hull(P,[(0,226,176),(40,258,190),(-46,254,190),(54,292,215),(-57,290,215),(0,300,170),(45,325,240),(-45,325,240),(30,300,300),(-30,300,300),(0,335,215),(58,290,262),(-58,290,262)],'hair')
    for k,h in HAIR.items(): hull(P,h,'hair')
    ribbon(P); return P
