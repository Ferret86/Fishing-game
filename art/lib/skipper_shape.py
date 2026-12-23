"""Shape of the skipper, traced from art/reference/skipper_sheet.png. Every number is a pixel of that sheet:
x = distance from his middle line (+ = his left), y = column in the side drawing (small = front), z = row (small = up).
The front drawing gives x and z, the side drawing y, the back drawing the rear. Only his left half is written down, the right half is its mirror."""
import math
import numpy as np
from scipy.spatial import ConvexHull
AXIS,FLOOR,PX=765.,976.,530.   # column of the body axis in the side drawing, ground row, pixels per metre
def world(p): return (p[0]/PX,(p[1]-AXIS)/PX,(FLOOR-p[2])/PX)
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def lerp(a,b,t): return tuple(p+(q-p)*t for p,q in zip(a,b))
def axis(C):
    """nearest place on the middle line of a limb: always lies behind its skin"""
    Q=[np.add(a,np.subtract(b,a)*t) for a,b in zip(C,C[1:]) for t in np.linspace(0,1,9)]; return lambda m:min(Q,key=lambda p:np.linalg.norm(p-m))
sp=lambda c,e:math.copysign(abs(c)**e,c)
class Shape:
    def __init__(s): s.v=[]; s.f=[]; s.tag=[]; s.w=[]; s.part=[]
    def add(s,vs,fs,tag,ref,w,mirror=True):
        """ref: a point (or a function of the middle of a triangle) that lies behind the surface"""
        vs=[tuple(map(float,p)) for p in vs]; T=[]
        for f in fs:
            if len(set(f))<3: continue
            a,b,c=(np.array(vs[k])*[1,1,-1] for k in f); n=np.cross(b-a,c-a)
            if np.linalg.norm(n)<1e-6: continue
            m=np.mean([vs[k] for k in f],0); r=np.array(ref(m) if callable(ref) else ref,float); T.append(f if n@((m-r)*[1,1,-1])>0 else f[::-1])
        for sg in ((1,-1) if mirror else (1,)):
            k0=len(s.v); q=[(p[0]*sg,p[1],p[2]) for p in vs]; s.v+=q; s.f+=[tuple(k0+k for k in (f if sg>0 else f[::-1])) for f in T]; s.tag+=[tag]*len(T); s.part+=[f'{tag} {w.__name__}']*len(T); s.w+=[arm(h[0]*(1 if p[0]>0 else -1),*h[1:]) if (h:=SEAM.get((round(abs(p[0]),2),round(p[1],2),round(p[2],2)))) else w(*p) for p in q]
    def rows(s,R,tag,ref,w,closed=False,mirror=True,cap0=None,cap1=None):
        """skin over rows of corners, quads cut along the shorter diagonal. cap0/cap1: middle point that closes the first/last row"""
        vs=[p for r in R for p in r]; o=[0]; [o.append(o[-1]+len(r)) for r in R]; F=[]; d=lambda a,b:np.linalg.norm(np.subtract(vs[a],vs[b]))
        for i in range(len(R)-1):
            A=[o[i]+k for k in range(len(R[i]))]; B=[o[i+1]+k for k in range(len(R[i+1]))]
            if closed: A.append(A[0]); B.append(B[0])
            a=b=0
            while a<len(A)-1 or b<len(B)-1:
                if len(A)==len(B) and a==b:
                    q=(A[a],A[a+1],B[a+1],B[a]); F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])] if d(q[0],q[2])<=d(q[1],q[3]) else [(q[0],q[1],q[3]),(q[1],q[2],q[3])]; a+=1; b+=1; continue
                if b==len(B)-1 or (a<len(A)-1 and d(A[a+1],B[b])<=d(A[a],B[b+1])): F.append((A[a],B[b],A[a+1])); a+=1
                else: F.append((A[a],B[b],B[b+1])); b+=1
        for c,i in ((cap0,0),(cap1,len(R)-1)):
            if c is not None: vs.append(c); n=len(R[i]); F+=[(o[i]+k,o[i]+(k+1)%n,len(vs)-1) for k in range(n if closed else n-1)]
        s.add(vs,F,tag,ref,w,mirror)
    def back(s,R,ref,w):
        """the reverse of a loose flap, so that nobody looks through it from behind"""
        s.rows(R,'lining',lambda m:2*np.array(m)-np.array(ref(m),float),w)
    def hull(s,pts,tag,w,mirror=True):
        p=np.array(pts,float); q=p*[1,1,-1]; h=ConvexHull(q); u=sorted({k for t in h.simplices for k in t}); m={k:i for i,k in enumerate(u)}; s.add(p[u],[tuple(m[k] for k in t) for t in h.simplices],tag,p[u].mean(0),w,mirror)
    def disc(s,c,n,r,h,tag,w,k=8,mirror=False,tag2=None):
        """a stud: middle c, direction n (x,y,z of the sheet), radius r, height h"""
        n=np.array(n,float); n/=np.linalg.norm(n); a=np.cross(n,[0,0,1.]); a/=np.linalg.norm(a); b=np.cross(n,a); c=np.array(c,float); R=lambda r,h:[c+n*h+(a*math.cos(2*math.pi*(i+.5)/k)+b*math.sin(2*math.pi*(i+.5)/k))*r for i in range(k)]
        s.rows([R(r,-2),R(r,h*.6),R(r*.72,h)],tag,c-n*1,w,True,mirror,cap0=c-n*2.2,cap1=c+n*h*.8)
# ------------------------------------------------ which bone moves a corner
def head(x,y,z): return {'head':1}
def neck(x,y,z): h=ss(238,196,z); return {'head':h,'neck':(1-h)*(1-ss(236,262,z)),'chest':(1-h)*ss(236,262,z)}
def torso(x,y,z):
    hp=ss(455,545,z); s_=ss(385,460,z)*(1-hp); c=1-hp-s_; sd='L' if x>0 else 'R'; a=abs(x); cl=ss(50,112,a)*ss(400,330,z)*.55; ar=ss(92,120,a)*ss(385,330,z)*.40; return {'hips':hp,'spine':s_,'chest':c*(1-cl)*(1-ar),'clav.'+sd:c*cl*(1-ar),'arm.'+sd:c*ar}
def skirt(x,y,z): w=torso(x,y,z); k=ss(530,585,z)*.22*ss(4,40,abs(x)); return {**{b:v*(1-k) for b,v in w.items()},'thigh.'+('L' if x>0 else 'R'):k}
def arm(x,y,z):
    sd='L' if x>0 else 'R'; a=abs(x); d=((a-122)*.42+(z-275)*.91)/136; o={}   # 0 at the shoulder, 1 at the elbow, 2 near the wrist
    r=ss(-.18,.34,d); f=ss(.80,1.22,d); t=torso(x,y,z); o={b:v*(1-r) for b,v in t.items()}; o['arm.'+sd]=o.get('arm.'+sd,0)+r*(1-f); o['fore.'+sd]=r*f; return o
def hand(x,y,z): sd='L' if x>0 else 'R'; h=ss(505,532,z); f=ss(566,592,z); return {'fore.'+sd:1-h,'hand.'+sd:h*(1-f),'fing.'+sd:h*f}
def thumb(x,y,z): sd='L' if x>0 else 'R'; h=ss(532,556,z); return {'hand.'+sd:1-h,'thumb.'+sd:h}
def leg(x,y,z):
    l=ss(-14,14,x); hp=1-ss(560,640,z); sh=ss(700,756,z); ft=ss(884,922,z); toe=ss(716,692,y)*ft; o={'hips':hp}
    for q,sd in ((l,'L'),(1-l,'R')): r=(1-hp)*q; o.update({'thigh.'+sd:r*(1-sh),'shin.'+sd:r*sh*(1-ft),'foot.'+sd:r*sh*ft*(1-toe),'toe.'+sd:r*sh*ft*toe})
    return o
BONES={'hips':(None,(0,775,555),(0,775,500)),'spine':('hips',(0,775,500),(0,775,430)),'chest':('spine',(0,775,430),(0,770,262)),'neck':('chest',(0,765,252),(0,755,205)),'head':('neck',(0,755,205),(0,745,60)),
 'hair1':('head',(0,770,90),(0,800,110)),'hair2':('head',(0,790,130),(0,805,170)),'clav.L':('chest',(18,775,262),(112,785,266)),'arm.L':('clav.L',(122,785,275),(178,790,398)),'fore.L':('arm.L',(178,790,398),(212,773,515)),
 'hand.L':('fore.L',(212,773,515),(226,768,575)),'fing.L':('hand.L',(226,768,575),(205,766,630)),'thumb.L':('hand.L',(206,752,535),(182,728,592)),'thigh.L':('hips',(74,765,590),(82,768,728)),'shin.L':('thigh.L',(82,768,728),(84,770,905)),'foot.L':('shin.L',(84,770,912),(95,705,950)),'toe.L':('foot.L',(95,705,950),(98,660,962))}
# ------------------------------------------------ head
FACE=[
 [(0,676,104),(20,678,104),(36,686,104),(46,702,104),(50,724,104)],
 [(0,672.5,122),(9,673.5,122),(22,677,122),(36,684,122),(46,700,122),(50.5,724,122)],
 [(0,671,132),(8,673.5,133),(15,680,134),(33,686,133),(46,700,132),(51,725,132)],
 [(0,667,140),(7.5,673,141),(14,683,142),(33,688,142),(46.5,702,142),(51.5,727,142)],
 [(0,659,148.5),(9.5,669,150),(16,682,151),(34,687,151),(47,703,151),(52,729,151)],
 [(0,653.5,157),(9,656.5,157),(15,665,158),(20,679,159),(38,688,159),(48,704,160),(52.5,730,160)],
 [(0,653.5,165),(9,656.5,165),(18,667,166),(21,679,167),(37,687,167),(47.5,704,168),(52.5,731,168)],
 [(0,659,171),(8,661.5,171),(16,670,170.5),(21,680,171),(35,686,172),(46,702,174),(52,731,174)],
 [(0,669.5,172.5),(8,671,172.5),(15,676,172.5),(21,680.5,173),(34,686,175),(45,702,178),(51,731,178)],
 [(0,669.5,179),(12,671,179),(23,677,178),(34,686,181),(44,702,184),(50,732,184)],
 [(0,668.5,184),(12,670.5,184),(23,677,184),(34,687,187),(44,704,190),(50,733,188)],
 [(0,671,190),(12,672.5,191),(22,679,193),(34,691,195),(44,708,197),(50,735,192)],
 [(0,672,204),(12,674,204),(22,681,204),(33,694,205),(43,712,204),(49,738,196)]]
def heads(s):
    s.rows(FACE,'face',(0,742,150),head)
    # skull and back of the neck below the cap
    bk=[[(50,724,104),(52,765,108),(34,798,112),(0,806,112)],[(51.5,727,142),(54,766,142),(38,799,142),(0,809,142)],[(52.5,731,168),(52,766,172),(38,795,176),(0,803,176)],[(49,738,196),(48,766,204),(36,790,206),(0,798,206)]]; s.rows(bk,'skin',(0,742,150),head)
    s.rows([[(0,704,196),(26,706,196),(44,722,196),(49,748,194),(44,776,192),(26,794,190),(0,799,190)],[(0,704,226),(27,707,226),(46,725,226),(51,752,226),(46,784,222),(27,804,220),(0,809,220)],[(0,707,262),(30,711,262),(50,730,262),(56,762,262),(50,796,256),(28,812,252),(0,816,252)]],'neck',(0,755,230),neck)
    # ear: rim, hollow and back
    E=[]; c,n=np.array([64,753.5,153.]),12
    for i in range(n):
        a=2*math.pi*i/n; u,v=math.sin(a),math.cos(a); y=753.5+u*(16.5 if v>0 else 14)-v*-3.2; z=153-v*24.; out=57+max(0,(y-738))*.50; E.append((out,y,z))
    f=lambda r,dx:[(p[0]+dx,753.5+(p[1]-753.5)*r,153+(p[2]-153)*r) for p in E]
    s.rows([[(49,753.5+(p[1]-753.5)*.72,153+(p[2]-153)*.80) for p in E],f(1,-3.5),f(.96,1.2),f(.70,.2)],'ear',lambda m:(45,753,153),head,True); s.rows([f(.70,.2),f(.52,-6)],'cup',(10,753,153),head,True,cap1=(58,755,153))
    # beard: from its ragged edge on the cheek over the full front to the crisp lower rim
    U=[(0,667.5,187),(8,667.5,189.5),(17,672,194.5),(22,674,190),(28,679.5,183.5),(30,682.5,176),(35,686,179.5),(41,692,182.5),(47,701,173),(51.5,712,163),(53.5,721,150),(54.5,728,140)]
    A=[(0,664.5,194),(9,663,196),(17,667.5,199),(24,672,196),(30,677.5,190),(33.5,682,184),(39,687,186.5),(45,694,187),(51,703,179),(55.5,714,169),(57,725,155),(57.5,734,144)]
    B=[(0,657,207),(10,658,205.5),(18,663.5,206),(25,669,202),(32,676.5,201),(39,683.5,197.5),(45,692,196.5),(51,701,192),(56.5,713,185),(58.5,725,174),(58.5,735,162),(57.5,741,150)]
    L=[(0,663.5,229),(8,665,225.5),(16,669,221.5),(24,675,217.5),(32,683,213.5),(39.5,692,209.5),(46,701,206),(52,712,202),(57,725,196),(58.5,735,191),(59,742.5,187.5),(58,743.5,170)]
    s.rows([U,A,B,L],'beard',(0,725,180),head); s.rows([[(p[0]*.84,742+(p[1]-742)*.88,p[2]+2) for p in U],U],'beard',lambda m:min(A,key=lambda p:np.linalg.norm(np.subtract(p,m))),head); e=[U[11],A[11],B[11],L[11],L[10]]; s.rows([e,[(p[0]-11,p[1]-3,p[2]) for p in e]],'beard',lambda m:(m[0],m[1]-9,m[2]-2),head); s.rows([L[:11],[(0,704,217),(12,704,216),(30,712,212),(44,728,204),(48,742,194)]],'under',(0,715,150),head)
    # brows, side hair, hair at the back
    s.hull([(6.5,666.5,119),(6.5,666,126.5),(7,680,118),(22,670.5,116),(24,670,127),(36,679,117),(37,679,129),(45,695,135),(44,690,125.5),(24,690,115),(44,703,124),(44,703,133)],'brow',head)
    s.hull([(47,716,110),(51,718,120),(52,722,134),(64,742,142),(58,726,137),(77,754,132),(68,764,121),(68,742,112),(50,766,110),(50,745,143),(62,722,118)],'hair',head)
    s.hull([(50,722,130),(60,736,139),(62,743,146),(59.5,737,160),(52,725,150),(50,742,158),(50,744,132)],'hair',head)
    s.hull([(50,764,118),(62,770,122),(67,778,130),(69,786,148),(60,778,167),(43,793,180),(41,806,172),(48,811,160),(44,805,136),(34,796,176),(36,790,130),(52,770,160)],'hair',head)
    s.hull([(46,796,135),(44,809,146),(38,817,158),(28,812,180),(18,811,176),(8,818,160),(10,812,140),(20,790,178),(20,780,136)],'hair',head)
    s.hull([(12,811,138),(-12,811,138),(16,817,157),(-14,818,160),(3,814,181),(-6,812,177),(0,790,178),(0,784,134)],'hair',head,False)
def ring(F,B,w,n=12,sag=0,e=.92,front=1.):
    """a ring round the head, tilted like the cap: front point, back point, half width"""
    o=[]
    for i in range(n+1): a=math.pi*i/n; c,k=sp(math.cos(a),e),sp(math.sin(a),e); t=(1-c)/2; o.append((w*k*(front+(1-front)*ss(.2,.62,t)) if 0<i<n else 0,F[0]+(B[0]-F[0])*t,F[1]+(B[1]-F[1])*t+sag*math.sin(a)))
    return o
def cap(s):
    c=(0,748,100); A,B,C,D,E=ring((679,101),(808,147),64,8),ring((684,77),(814,138),66,8),ring((681,75),(828,131),81,6,-5,.92,.80),ring((680.5,55),(828.5,113),74,6,-7,.92,.86),ring((692,38.5),(799,83),48,5,-5)
    s.rows([A,B],'capband',c,head); s.rows([B,C],'cap',lambda m:(m[0]*.6,748+(m[1]-748)*.6,m[2]-7),head); s.rows([C,D,E],'cap',c,head,cap1=(0,737,46)); s.rows([A,[(p[0]*.9,745+(p[1]-745)*.9,p[2]-7) for p in A]],'capin',lambda m:(m[0],m[1],m[2]-9),head)
    I=[(0,677.5,88),(24,680,89),(43,692,94),(56,711,102),(63,736,110)]; O=[(0,641,101),(24,645,103.5),(41,661,108.5),(53,688,114),(62,731,116.5)]; low=lambda p,k=3.2:(p[0]*.985,p[1]+1,p[2]+k)
    s.rows([[(p[0]*.93,p[1]+9,p[2]-1) for p in I],I,O],'brim',lambda m:(m[0],m[1],m[2]+9),head); s.rows([O,[low(p) for p in O]],'brimrim',(0,745,104),head); s.rows([[low(p) for p in O],[(0,682,104),(22,684,105),(40,694,108),(50,712,111),(60,736,113)]],'capin',lambda m:(m[0],m[1],m[2]-9),head)
    P=[(0,676.5,82.5),(13,677.5,83),(25,680,84.5),(37,686.5,87.5),(48,697,91.5),(57,711,95.5),(64,730,98)]; R=[]
    for i,p in enumerate(P):
        d=np.subtract(P[min(i+1,6)],P[max(i-1,0)]).astype(float); d[0]+=(i==0)*1e-6; d/=np.linalg.norm(d); o=np.array([p[0],p[1]-748,0.]); o/=np.linalg.norm(o); u=np.cross(d,o); u/=np.linalg.norm(u); R.append([np.add(p,(o*math.cos(a)+u*math.sin(a))*4) for a in (math.pi*(k+.5)/3 for k in range(6))])
    for r in R[0]: r[0]=0
    s.rows(R,'rope',axis(P),head,True); s.disc((68,738,99.5),(1,-.18,0),9,5,'brass',head,10,True)
# ------------------------------------------------ jumper
def tube(z,w,f,b,n=8,e=.86,tilt=0):
    o=[]
    for i in range(n+1): a=math.pi*i/n; c,k=sp(math.cos(a),e),sp(math.sin(a),e); o.append((w*k if 0<i<n else 0,(f+b)/2-(b-f)/2*c,z-tilt*(1-c)/2))
    return o
def jumper(s):
    N=[tube(242,50,707,806,8,.92,32),tube(243,55,702,811,8,.92,32),tube(256,62,694,816,8,.92,30),tube(268,63,689,818,8,.92,30)]; s.rows([[(p[0]*k,755+(p[1]-755)*k,p[2]+d) for p in N[0]] for k,d in ((.74,9),(.93,8),(1,0))],'ribin',lambda m:(m[0]*3,755+(m[1]-755)*3,m[2]+25),torso); s.rows(N,'rib',(0,757,262),torso)
    s.rows([tube(265,61,691,815,8,.9,28),*[tube(z,*[float(np.interp(z,(270,290,333,373,407,437,480,506),q)) for q in ((66,75,80,89,96,98,99,100),(686.5,672.5,649.5,632.5,621,617,620.5,626),(818,826,842,860,868,870,872,872))]) for z in (271.5,290,311,331,356,380,409,435,463,487,506)]],'jumper',(0,765,400),torso)
    s.rows([tube(506,100,626,872),tube(531,102,630,872),tube(533,96,637,866),tube(530,82,672,840)],'hem',(0,760,490),torso)
# ------------------------------------------------ coat
HOLE=[(118,780,243),(115,745,262),(112,728,298),(114,730,332),(118,776,354),(117,826,338),(115,838,300),(118,818,262)]   # top, front-top, front, front-low, bottom, back-low, back, back-top
FR=[[(66,722,252),(80,728,240),(100,752,234),HOLE[0]],[(52,703,268),(68,706,264),(92,718,262),HOLE[1]],[(46,679,298),(66,682,298),(92,699,298),HOLE[2]],
 [(45,657,343),(67,661,343),(96,682,343),HOLE[3],HOLE[4]],[(50.5,644,393),(73,648,395),(104,671,398),(124,716,395),(129,775,398)],[(55.5,640,443),(79,643,445),(113,667,450),(136,717,452),(142,778,455)],
 [(60,638,508),(85,641,510),(120,667,512),(145,719,512),(150,782,512)],[(64.5,637,578),(90,640,577),(127,668,574),(152,721,568),(157,785,565)]]
BR=[[HOLE[0],(100,812,232),(56,842,222),(0,850,220)],[HOLE[7],(94,848,264),(50,867,262),(0,870,262)],[HOLE[6],(95,860,300),(52,879,300),(0,882,300)],
 [HOLE[4],HOLE[5],(95,864,346),(50,884,346),(0,888,346)],[(129,775,398),(125,830,396),(100,870,396),(52,891,396),(0,894,396)],[(142,778,455),(137,836,453),(105,878,453),(54,898,453),(0,902,453)],
 [(150,782,512),(144,844,512),(111,888,512),(57,906,511),(0,909,511)],[(157,785,565),(150,852,565),(115,898,565),(60,914,564),(0,916,564)]]
LN=.955   # the lining is this much smaller than the coat
SEAM={(round(p[0]*k,2),round(765+(p[1]-765)*k,2),round(float(p[2]),2)):p for p in HOLE for k in (1,LN)}   # coat, lining and sleeve meet here and have to move together
def on_coat(x,z):
    """depth and outward direction of the coat's front at a place of the front drawing"""
    i=max(k for k in range(len(FR)-1) if FR[k][0][2]<=z or k==2); f=lambda r:np.interp(x,[p[0] for p in FR[r]],[p[1] for p in FR[r]]); t=min(1,max(0,(z-FR[i][0][2])/(FR[i+1][0][2]-FR[i][0][2]))); g=lambda x:0
    dep=lambda X:float((1-t)*np.interp(X,[p[0] for p in FR[i]],[p[1] for p in FR[i]])+t*np.interp(X,[p[0] for p in FR[i+1]],[p[1] for p in FR[i+1]])); d=dep(x+3)-dep(x-3); n=np.array([d/6,-1,.04]); return dep(x),n/np.linalg.norm(n)
def off(x,z,h): y,n=on_coat(x,z); return tuple(np.array([x,y,z])+n*h)
def slab(s,O,h,tag,w,mirror=True,rim=None):
    """a flap: rows of (x,z) corners laid h above the coat with a closed rim"""
    T=[[off(x,z,h) for x,z in r] for r in O]; s.rows(T,tag,lambda m:(m[0]*.5,770,m[2]),w,mirror=mirror); e=T[0]+[r[-1] for r in T[1:-1]]+T[-1][::-1]+[r[0] for r in T[1:-1]][::-1]; g=[p for r in O[:1] for p in r]+[r[-1] for r in O[1:-1]]+list(O[-1])[::-1]+[r[0] for r in O[1:-1]][::-1]
    low=[off(x,z,-1.5) for x,z in g]; c=np.mean(e,0); s.rows([e,low],rim or tag,lambda m:c+(np.array([0,m[1]-c[1],0])),w,True,mirror)
def coat(s):
    ref=lambda m:(0 if abs(m[0])<112 else m[0]*.6,772,m[2]); s.rows(FR,'coat',ref,skirt); s.rows(BR,'coat',ref,skirt); s.back(FR[:4],ref,skirt); s.back(BR[:4],ref,skirt)   # the cloth folds over at the shoulder when an arm is lifted
    # turned edge down the front, hem and lining
    ed=[r[0] for r in FR[1:]]; i1=[(p[0]-1.5,p[1]+5,p[2]) for p in ed]; s.rows([ed,i1],'coat',lambda m:(m[0]+9,m[1],m[2]),skirt)
    lin=[[(p[0]*(LN if k else 1)-(1.5 if not k else 0),765+(p[1]-765)*LN,p[2]) for k,p in enumerate(r)] for r in FR[3:]]; s.rows(lin,'lining',lambda m:(m[0]*2,765+(m[1]-765)*2,m[2]),skirt)
    lb=[[(p[0]*LN,765+(p[1]-765)*LN,p[2]) for p in r] for r in BR[3:]]; s.rows(lb,'lining',lambda m:(m[0]*2,765+(m[1]-765)*2,m[2]),skirt)
    for a,b in ((FR[-1],lin[-1]),(BR[-1],lb[-1])): s.rows([a,b],'coat',lambda m:(m[0],m[1],m[2]-9),skirt)
    q=lin[0]+lb[0][1:]; s.rows([q,[(p[0]*.6,765+(p[1]-765)*.6,p[2]-4) for p in q]],'lining',lambda m:(m[0],m[1],m[2]-40),torso)   # closed towards the jumper, seen from below
    # cape over the shoulder blades
    Y=[[(102,820,243),(60,857,242),(0,865,241)],[(113,843,288),(100,862,278),(52,881.5,274),(0,884,274)],[(110,850,312),(100,863.5,306),(72,877,298.5),(50,885.5,297.5),(0,889,296)]]; s.rows(Y,'coat',ref,torso); s.back(Y,ref,torso); s.rows([Y[0],[(p[0]*.96,p[1]-9,p[2]+4) for p in Y[0]]],'capeedge',lambda m:(m[0],m[1],m[2]+9),torso); s.rows([Y[-1],[(p[0],p[1]-7,p[2]+.5) for p in Y[-1]]],'capeedge',lambda m:(m[0],m[1],m[2]-9),torso); s.rows([[Y[0][0],Y[1][0],Y[2][0]],[(98,811,247),(109,834,288),(106,841,312)]],'capeedge',(60,860,290),torso)
    # collar: standing at the back, falling open at the front
    T=[(0,833,177),(34,830,177),(60,806,178.5),(88,780,193),(112,757,212),(92,739,234),(71,722.5,256)]; G=[(0,834,217),(44,831,217),(80,806,222),(97,777,232),(90,748,243),(80,730,250),(69,719.5,257)]; N=[(0,812,224),(36,810,224),(54,794,226),(63,768,234),(63,742,246),(59,722,258),(58,712,266)]
    q=[G,[r for r in BR[0][::-1]]+FR[0][:3][::-1]]; f=lambda m:(m[0]*.5,772,m[2]+16); s.rows(q,'coat',f,torso); s.back(q,f,torso)
    t2=[(p[0]*.95,p[1]-3.2,p[2]+.6) for p in T]; s.rows([G,T],'coat',lambda m:(m[0]*.55,755,m[2]-14),torso); s.rows([T,t2],'coat',lambda m:(m[0],m[1],m[2]+9),torso); s.rows([t2,N],'collarin',lambda m:(m[0]*1.9+4,770+(m[1]-770)*1.9,m[2]+22),torso)
    q=N+[(50,690,285),(47,668,318),(46,652,350)]; q=[q,[(p[0]*.72,755+(p[1]-755)*.72,p[2]+5) for p in q]]; f=lambda m:(m[0],m[1]+6,m[2]+14); s.rows(q,'lining',f,torso); s.back(q,f,torso)   # nothing to see between jumper and coat
    # lapel, folded back over the chest
    La=[[(52,700,264),(71,716,255.5)],[(48,685,287),(70,687.5,279),(93.5,698,277)],[(45.5,664,322),(64,667,318),(73,671,308)],[(44.5,649,354),(46,650,355),(48,652,353)]]; f=lambda m:(m[0]+6,790,m[2]); s.rows(La,'lapel',f,torso); s.back(La,f,torso)
    e=[La[0][1],La[1][2],La[2][2],La[3][2]]; s.rows([e,[(p[0]-3,p[1]+15,p[2]+1) for p in e]],'lapel',(50,690,300),torso); e=[r[0] for r in La]; s.rows([e,[(p[0]+2,p[1]+8,p[2]) for p in e]],'lapel',(90,690,300),torso)
    # pockets with flaps and studs
    slab(s,[[(91,437),(118,440),(141,446)],[(98,532),(124,531),(150,526)]],5,'pocket',skirt); slab(s,[[(88,421),(116,423),(137,426)],[(91,436),(118,447),(142,447)],[(101,455),(117,460),(128,464.5),(147,461.5)]],9,'pocket',skirt)
    st=lambda x,z,h,r,m=False:s.disc(off(abs(x),z,h) if x>0 else tuple(np.array(off(abs(x),z,h))*[-1,1,1]),on_coat(abs(x),z)[1]*[1 if x>0 else -1,1,1],r,3.4,'stud',skirt,8,m)
    st(126,449,9,5.6,True); [st(x,z,0,6) for x,z in ((58,354),(67,437),(75,517))]; st(-58,354,0,5); s.disc((71,685.5,276),(.42,-1,0),6,3.4,'stud',torso)
    s.hull([(-x,y+k,z) for x,y,z in ((62,684.5,278),(74,687.5,273),(63,684,282),(75,687,277)) for k in (0,-2.2)],'stud',torso,False)
# ------------------------------------------------ sleeves and hands
def oval(n,k,e=.80): a=2*math.pi*(k+.5)/n; m=1/max(sp(math.cos(math.pi/n),e),.9); return sp(math.cos(a),e)*m,sp(math.sin(a),e)*m
def band(o,i,f,b,n=8,e=.8):
    """ring of a limb: outer and inner point on the front drawing, front and back on the side drawing"""
    o,i=np.array(o,float),np.array(i,float); c=(o+i)/2; a=(o-i)/2; r=[]
    for k in range(n): u,w=oval(n,k,e); p=c+a*u; r.append((p[0],(f+b)/2-(b-f)/2*w,p[1]))
    return r
def sleeve(s):
    mid=lambda m:(m[0]-0,0,0); Rr=[band((152,263),(114,346),729,839),band((168,298),(116,358),728,842),band((185,338),(122,386),731,843),band((198,360),(132,404),739,848),band((211,381),(133,424),741,843),band((222,420),(146,448),744,832),band((230,455),(157,478),745,822)]
    Rr[2][1]=tuple(np.add(Rr[2][1],(2,-5,8))); Rr[3][0]=tuple(np.add(Rr[3][0],(2,-3,-6))); Rr[3][2]=tuple(np.add(Rr[3][2],(-6,6,4))); Rr[4][2]=tuple(np.add(Rr[4][2],(4,-6,3))); Rr[3][6]=tuple(np.add(Rr[3][6],(0,5,-5))); Rr[1][1]=tuple(np.add(Rr[1][1],(0,3,-4)))
    C=[np.mean(r,0) for r in Rr]; near=lambda m,C=C:min(C,key=lambda c:np.linalg.norm(c-m)); H=[HOLE[k] for k in (0,1,2,3,4,5,6,7)]; s.rows([H,[Rr[0][k] for k in (0,1,2,3,4,5,6,7)]],'coat',lambda m:(110,782,300),arm,True); s.rows(Rr,'coat',near,arm,True)
    K=[band((230,452),(156,476),744,823),band((235,451),(153,477),740,827),band((242.5,484),(174,514),732,819),band((238,485),(179,513),737,814),band((232,470),(172,498),741,812)]; c=np.array([197,779,482]); s.rows(K[:4],'cuff',lambda m:c,arm,True); s.rows(K[3:],'lining',lambda m:np.array(m)*[2,2,1]-c*[1,1,0],arm,True); s.rows([K[4],[tuple(c+(np.array(p)-c)*[.62,.62,.62]+[0,0,-8]) for p in K[4]]],'lining',(186,779,400),arm,True)   # closed: no look up the sleeve
    s.rows([band((231,474),(177,496),744,806),band((236.5,511),(182,523),740,805),band((231,511),(188,522),745,800)],'rib',(205,773,495),arm,True,cap1=(209,772,515))
    W=[band((233,505),(184,517),744,801),band((237,522),(186,530),740,803),band((244,546),(192,554),735,804),band((245.5,570),(206,580),729,804)]; s.rows(W,'hand',(215,770,545),hand,True,cap0=(208,772,509),cap1=(224,767,580))
    for y0,y1,k,dx in ((728,746.5,.90,-2),(747.5,767,1.04,1),(768,786,1.0,0),(787,803,.84,-3)):   # four fingers, bent inwards
        z=lambda v:566+(v-566)*k; R=[]
        for (o,i,d) in (((239+dx,564),(219,575),1),((243+dx,z(592)),(215,z(590)),.2),((231+dx,z(617)),(205,z(607)),.8),((212+dx,z(637)),(194,z(622)),2.6)):
            a,b=y0+d,y1-d; q=1.8+d*.6; R.append([(o[0],a+q*1.6,o[1]),(o[0]-q,a,o[1]),(i[0]+q,a,i[1]),(i[0],a+q,i[1]),(i[0],b-q,i[1]),(i[0]+q,b,i[1]),(o[0]-q,b,o[1]),(o[0],b-q*1.6,o[1])])
        c=[np.mean(r,0) for r in R]; s.rows(R,'hand',axis(c),hand,True,cap0=c[0]+[0,0,-3],cap1=c[-1]+[-3,0,3])
    R=[band((212,524),(190,533),736,770,6),band((207,547),(183,549),722,752,6),band((200,571),(176.5,569),714,739,6),band((195,590),(173,587),713,734,6),band((188,599),(176,597),716,730,6)]; c=[np.mean(r,0) for r in R]; s.rows(R,'thumb',axis(c),thumb,True,cap0=c[0]+[0,2,-3],cap1=(181,723,601))
# ------------------------------------------------ trousers and boots
def legs(s):
    W=[tube(524,100,646,862,6),tube(556,122,652,867,6)]; s.rows(W,'trousers',(0,765,540),leg)
    top=[(0,654,574),(48,656,574),(108,676,573),(138,765,572),(112,848,572),(56,868,572),(0,866,574)]; s.rows([W[1],top],'trousers',(0,765,560),leg)
    cr=[(0,846,604),(0,765,612),(0,676,602)]; A=top+cr   # the ring that becomes one leg
    B=[(5,676,622),(46,666,624),(108,684,626),(138.5,764,624),(112,836,626),(52,856,622),(8,842,624),(7,800,630),(7,765,632),(7,720,630)]
    LEG=[[(16,686,662),(52,674,654),(110,690,664),(137,766,662),(110,828,662),(56,846,658),(20,830,660),(13,800,664),(13,765,664),(13,722,660)],
     [(24,692,694),(60,680,690),(108,694,702),(134,766,696),(108,824,700),(58,837,694),(26,822,692),(20,798,690),(20,765,692),(20,724,694)],
     [(24,706,720),(56,690,714),(112,700,712),(133,770,714),(112,830,716),(60,840,724),(30,826,720),(23,800,718),(23,768,716),(23,730,718)],
     [(28,712,742),(62,697,746),(118,704,748),(147,772,743),(121,828,746),(64,828,750),(32,816,744),(22,796,742),(21,768,736),(22,736,742)],
     [(36,718,764),(66,704,766),(108,712,768),(136,770,765),(114,824,764),(70,832,766),(38,822,766),(27,800,764),(27,770,760),(29,740,764)],
     [(42,728,782),(66,718,784),(102,722,784),(126,768,782),(104,814,784),(72,822,784),(46,812,784),(36,794,784),(35,770,784),(37,746,784)],
     [(50,734,806),(68,726,806),(98,730,806),(116,768,806),(98,806,806),(72,814,806),(54,804,806),(46,792,806),(45,770,806),(46,750,806)]]
    ax=lambda m:(76,765,m[2]); s.rows([A,B],'trousers',lambda m:(62,765,590),leg,True); s.rows([B]+LEG,'trousers',ax,leg,True)
    n=12
    def r(z,o,i,f,b,e=.72,toe=0,dx=0): return [((o+i)/2+(o-i)/2*sp(math.cos(a),e)+dx*max(0,math.sin(a)),(f+b)/2-(b-f)/2*sp(math.sin(a),e),z+toe*max(0,math.sin(a))) for a in (2*math.pi*(k+.5)/n for k in range(n))]
    R=[r(779.2,133,37,714,825,.8),r(780,137,33.5,710.5,828.5,.8),r(803,136,34,711.5,827,.8),r(806,131.5,38,717,822.5,.8),r(870,123.5,45,727,811,.8),r(893,126,44,725,811,.8,4),r(908,133,44,702,812,.75,5),r(922,143,45,664,813,.72,3),r(936,149,46,650,814),r(951,150,46.5,649,815)]
    s.rows([[(85+(p[0]-85)*.8,770+(p[1]-770)*.8,p[2]+8) for p in R[0]],R[0]],'bootin',lambda m:(85+(m[0]-85)*3,770+(m[1]-770)*3,m[2]+20),leg,True,cap0=(85,770,790)); s.rows(R,'boot',lambda m:(88,770 if m[2]<900 else 745,m[2]+(4 if m[2]<900 else 14)),leg,True)
    S=[r(950,148,49,652,813),r(950.5,154,44.5,644.5,818.5),r(965,154,44.5,645.5,818.5),r(965.2,150,48,650,815)]; s.rows(S,'sole',(98,732,958),leg,True,cap1=(98,732,964.5))
    P=S[2]; o=np.array([99,732]); per=[]
    for a,b in zip(P,P[1:]+P[:1]):
        L=math.dist(a,b); per+=[lerp(a,b,(k+.5)/max(1,round(L/19))) for k in range(max(1,round(L/19)))]
    for a,b in zip(per,per[1:]+per[:1]):   # lugs of the tread
        d=np.subtract(b,a)[:2].astype(float); l=np.linalg.norm(d); d/=l; c=np.add(a,b)[:2]/2; q=np.array([d[1],-d[0]]); q=q if q@(o-c)>0 else -q; h=l*.34; s.hull([(*(c+d*u*h+q*v),z) for u in (-1,1) for v in (0,13) for z in (963,976)],'sole',leg)
def build():
    s=Shape(); heads(s); cap(s); jumper(s); coat(s); sleeve(s); legs(s); return s
