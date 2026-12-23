"""Body and clothes of the player: her left half in the units of the side/back drawing (x, sx, sy), the right half is its mirror."""
import math
import numpy as np
from girl_head import Part,nrm,strip
pi=math.pi
def at(sy,L): return [(x,s,sy) for x,s in L]
H=[(95,272,380),(84,243,391),(81,229,420),(82,231,455),(83.5,262,481),(82,298,468),(82,314,430),(86,301,392)]   # armhole
FRONT=[
 [(0,239.5,345),(14,242,345),(25,251,345),(31,270,345)],
 [(0,239,366),(16,240,365),(30,250,364),(42,272,366)],
 [(0,234,381),(20,232,379),(44,239,376),(68,256,374.5),H[0]],
 [(0,221,396),(22,218,394),(48,222,392),(69,232,389),H[1]],
 [(0,203,415),(20,199,415),(44,204,415),(66,216,416),H[2]],
 [(0,190,432),(16,183,434),(38,178,436),(62,195,438),H[2]],
 [(0,185,453),(14,174,454),(38,165.5,455),(64,181,456),H[3]],
 [(0,183,474),(13,171,475),(37,158.7,475),(63,170,474),(79,202,474),H[4]],
 [(0,183,492),(13,175,494),(37,164,496),(62,176,494),(77,212,493),(80,262,495)],
 [(0,184,513),(14,181,513),(36,177,514),(58,186,512),(70,216,512),(74,257,513)],
 at(548,[(0,182),(16,182),(36,184),(54,196),(62,222),(64,257)]),
 at(570.4,[(0,182.3),(16,182.5),(36,185),(54,197),(62,222),(64,257)]),
 at(571.2,[(0,188.5),(16,189),(34,191),(50,203),(58,226),(60,257)]),
 at(593,[(0,190),(16,190),(34,193),(50,205),(58.5,228),(61,257)]),
 at(607,[(0,186.5),(16,187),(36,190),(54,204),(65,228),(69,257)]),
 at(650,[(0,189),(18,190),(40,194),(58,207),(72,230),(80,258)])]
BACK=[
 [(31,270,345),(25,289,345),(14,298,345),(0,300.5,345)],
 [(42,272,366),(31,294,365),(16,304,364),(0,306,364)],
 [H[0],(66,292,375),(42,306,376),(18,311,378),(0,312,379)],
 [H[7],(64,313,390),(40,318,393),(18,319,395),(0,318,395)],
 [H[6],(64,322,413),(40,325,413),(18,323,413),(0,320.5,413)],
 [H[6],(64,323.5,438),(40,326,438),(18,322,438),(0,318.5,438)],
 [H[5],(65,319,456),(40,321,456),(18,317.5,456),(0,313,456)],
 [H[4],(79,298,476),(62,311,475),(38,314.5,475),(17,311,475),(0,307,475)],
 [(80,262,495),(74,291,494),(56,305,494),(35,309,494),(16,306,494),(0,302,494)],
 [(74,257,513),(69,284,513),(53,300,513),(34,305,513),(16,303,513),(0,299,513)],
 at(548,[(64,257),(60,280),(48,295),(32,301),(16,300),(0,297)]),
 at(570.4,[(64,257),(60,280),(48,294),(32,299),(16,298),(0,295)]),
 at(571.2,[(60,257),(56,277),(45,289),(30,293),(15,292),(0,289)]),
 at(593,[(61,257),(57,277),(45,289),(30,293),(15,291),(0,288)]),
 at(607,[(69,257),(64,280),(50,293),(32,297),(16,295),(0,291)]),
 at(650,[(80,258),(72,284),(56,300),(36,304),(18,302),(0,296)])]
SHORT=[
 [(0,181,634),(20,181.5,633.5),(42,186,632),(62,200,629),(76,226,625),(80.5,256,622),(75,284,621),(58,300,621),(37,305,621),(18,304,621),(0,300,621)],
 [(0,180,652),(20,180,652),(44,184,651),(68,200,650),(87,228,649),(93.5,258,648),(86,288,647),(66,306,646),(42,311,645),(19,309,645),(0,303,645)],
 at(690,[(0,180),(22,179),(50,181),(78,196),(102,226),(111,260),(102,294),(80,317),(50,326),(22,322),(0,312)]),
 at(722,[(0,182),(22,179),(52,179.5),(87,193),(115,223),(121.5,260),(112,298),(88,325),(54,336),(22,331),(0,315)])]
CROTCH=[(0,301,746),(0,250,762),(0,204,746)]
S4=[(5,187,748),(20,180,750),(52,180.5,750),(94,192,751),(121,221,752),(127,260,752),(121,300,752),(96,323,753),(55,332,752),(20,324,752),(5,310,750),(3.5,292,762),(3,250,772),(3.5,212,762)]
S5=[(9,186,790),(22,178.5,789),(54,177,786),(97,189,778),(126,219,771),(132.5,260,767),(126,301,771),(100,322,779),(57,325,788),(22,317,793),(9,306,794),(5,290,795),(4.5,250,796),(5,210,794)]
LEG=[(745,122,6,184,322),(795,127,8,183.5,314),(845,128,16,187.5,308),(885,122,25,196,301),(925,116,37,206,294),(953,112.5,45,214.5,289),(975,114,47,213,291),(996,116,48,212.5,297),(1012,120.5,51.5,223,304),(1030,127,51,231,312),(1077,139,46,231,325),(1088,138.5,46.5,231.5,324),(1120,134,56,236,318),(1155,130,65,241,310),(1185,127,72,245,304),(1215,125,77,248,301),(1262,123.5,82,250,298)]
#      outer(x,sy)  inner(x,sy)  front back
ARM=[((108,385.5),(83,477),229,317),((135,426),(84,483),233,319),((137,472),(86.5,489),246,311.5),((151,517),(106,533),248,307),((165,562),(125,578),257,305),((192,599),(131.5,624),253,314),((206,652),(163,672),255.5,303),((222,718),(194.5,731),257,291)]
def octa(k,e=2.3):
    """eight corners with broad faces to the front, the back and the sides, as on the drawn legs"""
    a=math.radians((30,60,120,150,210,240,300,330)[k]); c,s=math.cos(a),math.sin(a); m=math.cos(math.radians(30)); return c/m*(1 if abs(c)>.6 else 1.0),s/m
def oval(n,k,e=2.35):
    a=2*pi*(k+.5)/n; c,s=math.cos(a),math.sin(a); r=(abs(c)**e+abs(s)**e)**(-1/e); return c*r*1.02,s*r*1.02
class Half:
    """collects half a body and mirrors it"""
    def __init__(s): s.v=[]; s.f=[]; s.tag=[]; s.ix={}; s.pl=[]; s.n=0   # pl: the drawn plane each triangle belongs to
    def pt(s,p):
        k=tuple(round(float(c),2) for c in p)
        if k not in s.ix: s.ix[k]=len(s.v); s.v.append(tuple(map(float,p)))
        return s.ix[k]
    def new(s,p): s.v.append(tuple(map(float,p))); return len(s.v)-1
    def tris(s,T,tag,ref,pl=None):
        """pl: name of the plane, one for all or one per triangle; names that start with 'mid' run on across the middle"""
        s.n+=1; T=list(zip(T,pl if isinstance(pl,list) else [pl or f'#{s.n}.{i}' for i in range(len(T))] if not pl else [pl]*len(T)))
        for t,q in T:
            if len(set(t))<3: continue
            n=nrm(*(s.v[k] for k in t)); 
            if np.linalg.norm(n)<1e-6: continue
            c=np.mean([s.v[k] for k in t],0); r=ref(c) if callable(ref) else np.array(ref); s.f.append(t if n@((c-r)*[1,1,-1])>0 else t[::-1]); s.tag.append(tag); s.pl.append(q)
    def rings(s,R,tag,ref=None,closed=True,pl=None):
        """pl(band,column) names the plane of a quad, otherwise every quad is its own plane"""
        s.n+=1
        for r,(a,b) in enumerate(zip(R,R[1:])):
            c=np.mean([s.v[k] for k in list(a)+list(b)],0); T=[]; N=[]; n=len(a)
            if len(a)==len(b):
                for i in range(n if closed else n-1):
                    j=(i+1)%n; q=(a[i],a[j],b[j],b[i]); d=lambda x,y:np.linalg.norm(np.subtract(s.v[q[x]],s.v[q[y]])); T+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])] if d(0,2)<=d(1,3) else [(q[0],q[1],q[3]),(q[1],q[2],q[3])]; N+=[pl(r,i) if pl else f'#{s.n}.{r}.{i}']*2
            else: T=strip(list(a)+([a[0]] if closed else []),list(b)+([b[0]] if closed else []),s.v)
            if not N and pl: N=[pl(r,t) for t in T]
            s.tris(T,tag,ref or c,N or None)
    def cap(s,ring,tag,d):
        p=np.mean([s.v[k] for k in ring],0); c=s.new(p); s.tris([(ring[i],ring[(i+1)%len(ring)],c) for i in range(len(ring))],tag,p-np.array(d))
def torso(h):
    F=[[h.pt(p) for p in r] for r in FRONT]; B=[[h.pt(p) for p in r] for r in BACK]; ax=lambda c:np.array([0,262,c[2]])
    # armhole corners belong to front rows 2..7 / back rows 2..7
    for i in range(len(F)-1):
        t='skin' if i<1 or i>=11 else 'top'
        for R in (F,B):
            fr=R is F; band=(1,1,1,1,1,2,2,3,3,4,4,5,6,6,6)[i] if fr else (1,1,2,2,2,2,2,3,3,4,4,5,6,6,6)[i]; mx=48.5 if fr else 42.5
            name=lambda r,q,fr=fr,band=band,mx=mx:(lambda x:('mid' if max(x)<=mx else 'side')+f' torso {fr} {band}')([h.v[k][0] for k in q] if isinstance(q,tuple) else [h.v[k][0] for k in (R[i][q],R[i][q+1])])
            if i==0: name=lambda r,q,fr=fr:'neck L' if isinstance(q,tuple) and min(h.v[k][0] for k in q)>24 or not isinstance(q,tuple) and min(h.v[k][0] for k in (R[0][q],R[0][q+1],R[1][q],R[1][q+1]))>24 else f'mid neck {fr}'
            h.rings([R[i],R[i+1]],t,(lambda c:np.array([0,262,c[2]-(40 if 10<i<12 else 0)])) if i!=11 else (lambda c:np.array([c[0],c[1],c[2]-5])),closed=False,pl=name)
def arm(h):
    n=8; hole=[h.pt(p) for p in H]; R=[]
    for (ox,oz),(ix,iz),f,b in ARM:
        O,I=np.array([ox,oz]),np.array([ix,iz]); c=(O+I)/2; a=(O-I)/2; r=[]
        for k in range(n):   # starts outside/front, runs over the front to the inside
            u,w=oval(n,k); p=c+a*u; r.append(h.pt((p[0],(f+b)/2-(b-f)/2*w,p[1])))
        R.append(r)
    # hole order: top, front-top, front, front-low, bottom, back-low, back, back-top -> rotate to match
    h.rings([hole[:1]+hole[1:],[R[0][k] for k in (0,1,2,3,4,5,6,7)]],'arm',lambda c:np.array([70,272,min(c[2]+30,440)]),pl=lambda r,k:'shoulder '+'tffubbbt'[k])
    h.rings(R,'arm',pl=lambda r,k:f'arm {(0,1,2,2,3,4,4)[r]} {k}')
    # a wall inside the armhole, so a raised arm never opens a view through the body
    w=[h.new((x-1.2,y,z)) for x,y,z in H]; h.cap(w,'cap',(5,0,0)); return R
def hand(h,wrist):
    n=8; O,I=np.array([245,789.]),np.array([220,797.]); ring=[]
    M=((234,752),(202,765),249,291)
    rr=[wrist]
    for (o,i,f,b) in (M,((245,789),(221,797),243,296)):
        o,i=np.array(o,float),np.array(i,float); c=(o+i)/2; a=(o-i)/2; r=[]
        for k in range(n): u,w=oval(n,k,3.2); p=c+a*u; r.append(h.pt((p[0],(f+b)/2-(b-f)/2*w,p[1])))
        rr.append(r)
    h.rings(rr,'hand'); h.cap(rr[-1],'hand',(0,0,5))
    def digit(secs,tag='hand'):
        R=[]
        for (ox,oz),(ix,iz),f,b in secs:
            q=[]
            for (x,z),y in (((ox,oz),f),((ix,iz),f),((ix,iz),b),((ox,oz),b)): q.append(h.new((x,y,z)))
            R.append(q)
        h.n+=1; h.rings(R,tag,pl=lambda r,k,n=h.n:f'digit {n} {k}'); h.cap(R[-1],tag,(0,0,5)); h.cap(R[0],tag,(0,0,-5))
    for f,b,l,o in ((245.5,257.5,1,0),(258.5,270.5,1.04,1),(271.5,283,1,.5),(284,294.5,.80,-1)):
        m=(f+b)/2; z=lambda v:797+(v-797)*l; digit([((245.3+o*.3,785),(222,788),max(f-.9,247),min(b+.9,293)),((239+o*1.5,z(832)),(217,z(826)),f+.4,b-.4),((207,z(866)),(202,z(850)),f+1.6,b-1.6)])
    digit([((212,748),(196,752),248,266),((207,781),(187,778),240,257),((201,806),(186.5,806),234,248),((197,821),(187,822),231,242)])
def shorts(h):
    ax=lambda c:np.array([0,255,c[2]]); R=[[h.pt((p[0],p[1],p[2]+.001)) for p in r] for r in SHORT]; col=lambda k:'aabbccddee'[k] if k<10 else f'x{k}'; h.rings(R,'denim',ax,closed=False,pl=lambda r,k:('mid' if col(k) in 'ae' else 'side')+f' short {min(r,1)} {col(k)}')
    cr=[h.pt(p) for p in CROTCH]; r3=R[-1]+cr; r4=[h.pt(p) for p in S4]; r5=[h.pt((x,y,z-13)) for x,y,z in S5]; leg=lambda c:np.array([64,255,c[2]])
    h.rings([r3,r4],'denim',lambda c:np.array([62,255,725]),pl=lambda r,k:('mid' if col(k) in 'ae' else 'side')+f' short 1 {col(k)}' if k<10 else f'crotch {k}'); h.rings([r4,r5],'denim',leg,pl=lambda r,k:('mid' if col(k) in 'ae' else 'side')+f' short 1 {col(k)}' if k<10 else f'crotch {k}')
    # frayed hem
    P=np.array([h.v[k] for k in r5]); top=[]; low=[]; ax_=np.array([66,252.]); rng=np.random.RandomState(5); c=0
    for a,b in zip(P,np.roll(P,-1,0)):
        n=max(1,round(np.linalg.norm(b-a)/10.5))
        for i in range(n):
            p=a+(b-a)*(i+(rng.uniform(-.25,.25) if i else 0))/n; o=p[:2]-ax_; o/=np.linalg.norm(o); top.append(h.new(p)); low.append(h.new((p[0]+o[0]*1.2,p[1]+o[1]*1.2,p[2]+(9 if c%2 else 14)+rng.uniform(-1.5,1.5)))); c+=1
    h.rings([top,low],'hem',leg); inn=[h.new((66+(P[k][0]-66)*.86,252+(P[k][1]-252)*.88,P[k][2]-14)) for k in range(len(P))]
    lo2=[h.new(h.v[k]) for k in low]; h.rings([lo2,inn],'lining',lambda c:np.array([66+(c[0]-66)*3,252+(c[1]-252)*3,c[2]]))
    # inside of the waistband
    w=[h.new((h.v[k][0],h.v[k][1],h.v[k][2])) for k in R[0]]; w2=[h.new((p[0]*.9,255+(p[1]-255)*.9,p[2]+10)) for p in SHORT[0]]; h.rings([w,w2],'lining',lambda c:np.array([c[0]*2,255+(c[1]-255)*2,c[2]+20]),closed=False)
def leg(h):
    n=8; R=[]; cut=(953,996,1030,1088)
    for sy,o,i,f,b in LEG:
        r=[]
        for k in range(n): u,w=octa(k); up=sy<800; u,w=(u*(.90 if abs(u)>.7 else .74),w*(.89 if abs(w)>.7 else .74)) if up else (u*({1012:.86,1030:.60}.get(sy,1) if w>.7 else 1),w); r.append(h.pt(((o+i)/2+(o-i)/2*u,(f+b)/2-(b-f)/2*w,sy)))
        R.append(r)
    h.rings(R,'leg',pl=lambda r,k:f'leg {sum(LEG[r][0]>=c for c in cut)} {k}')
def shoe(h):
    n=14
    def ring(sy,o,i,f,b,e=2.6,toe=0):
        r=[]
        for k in range(n):
            a=2*pi*(k+.5)/n; c,s=math.cos(a),math.sin(a); q=(abs(c)**e+abs(s)**e)**(-1/e); u,w=c*q*1.01,s*q*1.01; r.append(h.new(((o+i)/2+(o-i)/2*u,(f+b)/2-(b-f)/2*w,sy+(toe*max(w,0) if toe else 0))))
        return r
    lip=ring(1251,126,80,246,300); U=[ring(1247.5,130,77,241,304),ring(1276,131,77,236.5,305),ring(1292,133,76,227,306.5),ring(1308,136,75,207,311),ring(1322,139.5,74,186,314),ring(1333,142.5,73,159,316),ring(1344,144.5,72.5,150,317)]
    h.rings([lip,U[0]],'shoe',lambda c:np.array([c[0],c[1],c[2]+9])); h.rings(U,'shoe')
    s=[ring(1343.4,147.5,70.5,148,318.3),ring(1366,147.5,70.5,148.5,318),ring(1368.5,145.5,72.5,151,316)]; h.rings([U[-1],s[0]],'sole',lambda c:np.array([c[0],c[1],c[2]+9])); h.rings(s,'sole'); h.cap(s[-1],'sole',(0,0,5))
def build(P):
    h=Half(); torso(h); R=arm(h); hand(h,R[-1]); shorts(h); leg(h); shoe(h)
    b=len(P.v); mid=[abs(p[0])<1e-9 for p in h.v]; ix={}; v=list(h.v)
    for k,p in enumerate(h.v): ix[k]=k if mid[k] else len(v); v+=[] if mid[k] else [(-p[0],p[1],p[2])]
    P.v+=v; P.f+=[tuple(b+k for k in t) for t in h.f]+[tuple(b+ix[k] for k in t[::-1]) for t in h.f]; P.tag+=h.tag*2; P.pl+=[None]*(len(P.f)-2*len(h.f)-len(P.pl))+h.pl+[q if q.startswith('mid') else 'R '+q for q in h.pl]; return P
