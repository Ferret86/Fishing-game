"""The fleet: rowboat, sailing dinghy, fishing cutter, motor yacht; harpoon and sea marks → public/assets/fleet.glb
forward = -Y, origin on the waterline amidships, metres. Moving parts are objects of their own whose origin is the pivot.
Clementine herself is built by build_items.py."""
import sys, os, math, json, random
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/art/lib')
from props import *; import props, paint
D=os.environ.get('ART_TMP','/tmp/art_tex'); ENV=D+'/env'; FONT=R+'/art/fonts/Fredoka-600.ttf'
CREAM='#f6ead2'; CORAL='#e4603a'; ORANGE='#f0883c'; TEAL='#2f6f7c'; NIGHT='#23505e'; BROWN='#8a5b3f'; MAHO='#b5643f'; HONEY='#eebf7e'; DECK='#dcb586'; IRON='#5a6478'; STEEL='#4a5463'; BRASS='#d9b45a'; RUST='#b2492f'; GLASS='#ffe2a0'
PAINT={CREAM,CORAL,ORANGE,TEAL,NIGHT,RUST,'#f0dfc0'}                                 # painted wood takes the light 'paint' planks, bare wood the brown ones
def sh(c,k):
    r=shadec(c,k)
    if c in PAINT: PAINT.add(r)
    return r
class Mesh(Mesh):
    def add(s,verts,faces,mat,uv=None,col=(1,1,1),*a,**k): return super().add(verts,faces,'paint' if mat=='wood' and isinstance(col,str) and col in PAINT else mat,uv,col,*a,**k)
    def box(s,size,c=(0,0,0),rot=(0,0,0),mat='wood',col='#ffffff',**k):
        n0=len(s.f); b=super().box(size,c,rot,mat,col,**k)
        if mat=='wood' and size[2]>1.5*max(size[0],size[1])*(1 if min(size[:2])*3>max(size[:2]) else .6): grain(s,n0)
        return b
    def cyl(s,r0,r1,h,c=(0,0,0),rot=(0,0,0),n=8,mat='wood',col='#ffffff',vs=None,**k):
        n0=len(s.f); b=super().cyl(r0,r1,h,c,rot,n,mat,col,vs=vs,**k)
        if mat=='wood' and (vs[-1][0]-vs[0][0] if vs else h)>.5: grain(s,n0)
        return b
# ------------------------------------------------------------------ painted sheet: names, glass, awning, dials, sails
def sheet():
    c=paint.Canvas(2048,1024,'#efe2c6',5); X=256
    def dab(x,y,w,h,cols,n=26): c.dabs(n,cols,(18,60),(.08,.18),(-.2,.3),4,(x,y,w,h),blur=3,wrap=False)
    for i,cur in ((0,0),(1,1)):                                              # glass, once bare and once with a curtain
        x=i*X; c.grad((x,0,X,X),'#7fb4c4','#2f6a80'); dab(x,0,X,X,['#a9d3d8','#24566c'])
        with c.clip((x,0,X,X)):
            for a,w,o in ((30,46,.42),(96,16,.34),(168,60,.22)): c.poly([(x+a+70,-4),(x+a+70+w,-4),(x+a-40+w,260),(x+a-40,260)],'#e6f4f0',o)
            if cur: c.poly([(x-2,-2),(x+104,-2),(x+66,120),(x+30,258),(x-2,258)],'#f2dcb4',1,curve=False); c.poly([(x+258,-2),(x+152,-2),(x+190,120),(x+226,258),(x+258,258)],'#f2dcb4'); [c.line([(x+q,0),(x+q*.62,130),(x+q*.3,256)],'#c99a6a',4,.55) for q in (26,54,80)]; [c.line([(x+256-q,0),(x+256-q*.62,130),(x+256-q*.3,256)],'#c99a6a',4,.55) for q in (26,54,80)]
    for k in range(8): c.rect(512+k*64,0,64,256,('#e4603a','#f8ecd4')[k%2]); dab(512+k*64,0,64,256,('#f08a5c','#b8452c') if k%2==0 else ('#fff8e6','#d9c3a0'),8)
    for (x,y),t,bg,fg in (((0,256),'NUSSSCHALE','#3f7f88','#fbeed2'),((512,256),'MÖWE','#f6ead2','#c8492c'),((0,384),'KORMORAN','#f6ead2','#1f4a57'),((512,384),'AURORA','#8c4a30','#f6d48a'),((0,512),'TANGERINE BAY','#efe2c6','#28506a')):
        c.rect(x,y,512,128,bg); dab(x,y,512,128,[paint.shade(bg,.25),paint.shade(bg,-.18)],22); c.text(t,x+256,y+66,74 if len(t)<11 else 60,fg,FONT); c.line([(x+18,y+14),(x+494,y+12)],fg,4,.55); c.line([(x+18,y+115),(x+494,y+117)],fg,4,.55)
    x,y=512,512; c.rect(x,y,X,X,'#d9793c'); dab(x,y,X,X,['#f0a25c','#a8502c'],30)                                   # rolled net
    for a in range(-256,512,26): c.line([(x+max(0,a),y+max(0,-a)),(x+min(256,a+256),y+min(256,256-a))],'#7c3a26',3,.75,curve=False); c.line([(x+min(256,max(0,256-a)),y+max(0,a-0) if a>=0 else y),(x+max(0,-a),y+min(256,a+256))],'#7c3a26',3,.6,curve=False)
    x,y=768,512; c.rect(x,y,X,X,'#6e4630'); dab(x,y,X,X,['#8e5f42','#4c2e22'],24)                                    # dials
    for u,v,r,q in ((66,70,48,.8),(188,70,48,2.4),(66,186,40,4.0),(150,190,30,1.2),(218,190,30,5.2)):
        c.c.drawCircle(x+u,y+v,r+7,c.P('#d9b45a')); c.c.drawCircle(x+u,y+v,r,c.P('#fbf3df')); [c.line([(x+u+math.cos(a)*r*.72,y+v+math.sin(a)*r*.72),(x+u+math.cos(a)*r*.9,y+v+math.sin(a)*r*.9)],'#3a4658',4) for a in [2.4+k*.55 for k in range(9)]]; c.line([(x+u,y+v),(x+u+math.cos(q)*r*.66,y+v+math.sin(q)*r*.66)],'#d8452a',6); c.c.drawCircle(x+u,y+v,6,c.P('#3a4658'))
    x,y=0,768; c.rect(x,y,X,X,'#bcd9d2'); dab(x,y,X,X,['#d6ebe0','#93bcb8'],24); c.poly([(x,y),(x+120,y),(x+96,y+60),(x+130,y+110),(x+60,y+150),(x+36,y+220),(x,y+240)],'#efd9a4',curve=True); c.line([(x+118,y+40),(x+160,y+120),(x+96,y+170),(x+80,y+256)],'#6d9a9a',3,.8); c.line([(x+130,y+90),(x+190,y+130),(x+230,y+210)],'#d8452a',5); c.line([(x+222,y+198),(x+240,y+222)],'#d8452a',6); c.line([(x+240,y+198),(x+222,y+222)],'#d8452a',6) # chart
    x,y=256,768; c.rect(x,y,X,X,'#eef6f4'); dab(x,y,X,X,['#ffffff','#a9cdd6'],50)                                     # ice with fish
    for k,(u,v,q,col) in enumerate(((60,60,.3,'#7f9fb8'),(170,84,-.2,'#e8793c'),(84,150,-.4,'#8fae9a'),(190,190,.35,'#7f9fb8'),(70,222,.1,'#d8604c'))):
        P=[(-46,0),(-20,-15),(16,-13),(36,-3),(54,-16),(50,0),(54,16),(36,3),(16,13),(-20,15)]; R_=lambda p:(x+u+p[0]*math.cos(q)-p[1]*math.sin(q),y+v+p[0]*math.sin(q)+p[1]*math.cos(q)); c.poly([R_(p) for p in P],col); c.poly([R_(p) for p in ((-40,3),(-18,14),(16,12),(34,2))],'#fbf3e2',.75); c.c.drawCircle(*R_((-33,-3)),4,c.P('#22303c'))
    # mainsail, (luff,foot) = left bottom, 640 x 1024; the jib beside it, 384 x 1024
    def cloth(x0,w,cols,seams):
        for (a,b),col in zip(zip([0]+seams,seams+[1024]),cols):
            c.rect(x0,a,w,b-a,col); dab(x0,a,w,b-a,[paint.shade(col,.35),paint.shade(col,-.12)],int((b-a)/9))
        for s in seams: c.line([(x0,s+3),(x0+w,s+3)],'#a8794e',3,.5); [c.line([(x0+k,s-5),(x0+k+8,s+10)],'#a8794e',2.5,.55) for k in range(8,w,22)]
    cloth(1024,640,[CORAL,'#fff6e2','#fbeed4','#fff6e2','#faecd0','#fff3dc',CORAL],[128,276,424,572,720,868]); cx,cy=1024+310,496
    c.c.drawOval(paint.skia.Rect.MakeLTRB(cx-142,cy-146,cx+142,cy+146),c.P('#f08a2c')); c.poly([(cx-120,cy-60),(cx-40,cy-128),(cx+30,cy-120),(cx-50,cy-40),(cx-96,cy+40)],'#fbb050',.85,curve=True); c.poly([(cx+128,cy+20),(cx+70,cy+116),(cx-30,cy+134),(cx+50,cy+70)],'#cf5f1e',.7,curve=True); c.line([(cx+4,cy-140),(cx+10,cy-190)],'#7a5030',13); c.poly([(cx+10,cy-172),(cx+70,cy-222),(cx+150,cy-206),(cx+92,cy-160)],'#5f8f4c',curve=True); c.line([(cx+22,cy-176),(cx+128,cy-200)],'#8fb866',5,.8); c.poly([(cx+2,cy-168),(cx-48,cy-206),(cx-104,cy-186),(cx-52,cy-156)],'#7aa858',curve=True)
    cloth(1664,384,['#fff6e2','#fbeed4','#fff6e2','#faecd0',CORAL],[250,470,680,880]); os.makedirs(ENV,exist_ok=True); c.save(ENV+'/signs.png')
    import numpy as np; from PIL import Image                                # painted planks: the wood grain shows through only faintly
    a=np.asarray(Image.open(ENV+'/wood.png').convert('L')).astype(float)/255/.765; a=np.clip(1-(1-a)*.52,0,1.02)[...,None]*np.array([1.0,.962,.885])+(1-np.clip(a,0,1))[...,None]*np.array([-.02,-.03,.0]); Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(ENV+'/paint.png')
def sg(i,j,w=1,h=1,p=.0015): a,b=i/8+p,(i+w)/8-p; c,d=1-(j+h)/4+p*2,1-j/4-p*2; return ((a,c),(b,c),(b,d),(a,d))
PANE=sg(0,0); CURT=sg(1,0); STRIPES=sg(2,0,2,1); DIALS=sg(3,2); CHART=sg(0,3); ICE=sg(1,3); NAMES=dict(row=sg(0,1,2,.5),skiff=sg(2,1,2,.5),cutter=sg(0,1.5,2,.5),aurora=sg(2,1.5,2,.5),port=sg(0,2,2,.5))
# ------------------------------------------------------------------ helpers
def crv(K,t):
    """smooth curve through keys (t, value)"""
    n=len(K); i=0
    while i<n-2 and t>K[i+1][0]: i+=1
    sl=lambda j:(K[min(n-1,j+1)][1]-K[max(0,j-1)][1])/(K[min(n-1,j+1)][0]-K[max(0,j-1)][0]); a,b=K[i],K[i+1]; h=b[0]-a[0]; u=max(0,min(1,(t-a[0])/h))
    return (2*u**3-3*u*u+1)*a[1]+(u**3-2*u*u+u)*h*sl(i)+(3*u*u-2*u**3)*b[1]+(u**3-u*u)*h*sl(i+1)
def face(m,P,out,mat='wood',col='#ffffff',uv=None,sm=0):
    """one polygon, turned so that it looks towards out"""
    P=[V(p) for p in P]; uv=list(uv) if uv else None
    if fnormal(P).dot(V(out))<0: P=P[::-1]; uv=uv[::-1] if uv else None
    m.add(P,[tuple(range(len(P)))],mat,[uv] if uv else m.boxuv(mat),col,sm)
def grain(m,n0):
    """let the wood grain run along what has been lofted since face n0"""
    for k in range(n0,len(m.f)): m.uv[k]=[(b,a) for a,b in m.uv[k]]
def both(m): return (m.push(scale=(s,1,1)) for s in (1,-1))
def bar(m,P,w,h,col,mat='wood',caps=(1,1),up=None):
    """rectangular bar through the points P, w sideways and h upwards"""
    P=[V(p) for p in P]; rs=[]; n0=len(m.f)
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); a=d.cross(V(up or (0,0,1))); a=a.normalized() if a.length>.05 else V((1,0,0)); b=a.cross(d)
        rs.append([p+a*x*w/2+b*y*h/2 for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))])
    m.loft(rs,mat,col,0,caps); grain(m,n0)
def ring(m,r,q,mat='cloth',col='#ffffff',n=12,k=6,sm=.5,phase=0):
    """torus in the local XZ plane"""
    m.loft([[(math.cos(a)*(r+q*math.cos(b)),q*math.sin(b),math.sin(a)*(r+q*math.cos(b))) for b in [j*2*pi/k for j in range(k)]] for a in [2*pi*i/n for i in range(n+1)]],mat,col,sm,(0,0))
def lifebuoy(m,r=.25,q=.07): ring(m,r,q,'cloth',lambda i:CORAL if (i//5)%3==0 else '#fbf1de',12,5,.4)
def tyre(m): ring(m,.21,.085,'cloth','#3c424e',10,5,.3); m.cyl(.13,.13,.05,(0,.025,0),(pi/2,0,0),n=10,mat='cloth',col='#2a2f3a')
def flag(m,P,col,t=.004):
    """pennant with two sides"""
    P=[V(p) for p in P]; n=fnormal(P)
    for s in (1,-1): face(m,[p+n*t*s for p in P],n*s,'cloth',col)
def bucket(m,col,r=.17):
    """open pail, a little water in it"""
    m.cyl(0,0,0,n=9,vs=[(0,r*.75),(.27,r*.97),(.27,r*1.05),(.31,r*1.06),(.31,r*.93),(.20,r*.86)],mat='metal',col=lambda i:col if i<9 else shadec(col,.2) if i<36 else shadec(col,-.35) if i<45 else '#4f97a5'); m.tube([(-r*1.02,0,.28),(-r*.9,.0,.40),(0,0,.48),(r*.9,0,.40),(r*1.02,0,.28)],.010,4,'metal','#8d8f98')
def anchor(m,s=1):
    """stowed flat against the bow"""
    with m.push(scale=s): m.box((.055,.05,.62),mat='metal',col=STEEL); m.box((.34,.055,.05),(0,0,.20),mat='metal',col=STEEL); ring_=[(math.cos(a)*.05,0,.36+math.sin(a)*.05) for a in [i*pi/3 for i in range(7)]]; m.tube(ring_,.012,4,'metal',STEEL,caps=(0,0)); [m.box((.06,.05,.27),(s*.115,0,-.255),(0,s*.95,0),mat='metal',col=STEEL,taper=(.5,1)) for s in (-1,1)]
def lantern(m,s=1,col=STEEL):
    """hangs from its origin"""
    with m.push(scale=s): m.cyl(.012,.012,.07,(0,0,-.07),n=4,mat='metal',col=col); m.cyl(.085,.02,.06,(0,0,-.13),n=6,mat='metal',col=col); m.cyl(.050,.062,.13,(0,0,-.26),n=6,mat='lampglass',col=GLASS); m.cyl(.07,.07,.025,(0,0,-.285),n=6,mat='metal',col=col)
def holder(m,p):
    """tube for a rod at the rail; the rod leans aft like on Clementine"""
    m.cyl(.034,.034,.42,p,(-.5,0,0),n=7,mat='metal',col=STEEL); m.cyl(.042,.042,.05,(p[0],p[1]+.19,p[2]+.345),(-.5,0,0),n=7,mat='metal',col=BRASS)
def cleat(m,c,rot=0):
    with m.push(c,(0,0,rot)): m.box((.05,.10,.05),(0,0,.025),mat='metal',col=STEEL); m.box((.045,.24,.035),(0,0,.065),mat='metal',col=STEEL,taper=(.7,.85))
def sign(m,uv,c,w,h,rot=(0,0,0),mat='signs',rim=None):
    """board with lettering, readable from local -Y"""
    with m.push(c,rot): fq(m,0,0,-h/2,w,h,uv,mat); m.box((w*1.04,.02,h*1.14),(0,.0115,0),mat='wood',col=rim or BROWN)
def glass(m,c,w,h,rot=(0,0,0),uv=PANE,rim=CREAM,b=.035):
    """framed pane, looks towards local -Y"""
    with m.push(c,rot):
        fq(m,0,-.012,-h/2,w,h,uv,'window')
        for x in (-1,1): m.box((b,.035,h+b*2),(x*(w/2+b/2),0,0),mat='wood',col=rim)
        for z in (-1,1): m.box((w,.035,b),(0,0,z*(h/2+b/2)),mat='wood',col=rim)
def porthole(m,c,r,rot=(0,0,0)):
    with m.push(c,rot): m.cyl(r*1.32,r*1.2,.035,(0,0,0),(pi/2,0,0),n=9,mat='metal',col=BRASS); m.add([(math.cos(a)*r,-.038,math.sin(a)*r) for a in [i*2*pi/9 for i in range(9)]],[tuple(range(9))],'window',lambda p,n,i:(.0625+p.x/r*.05,.875+p.z/r*.10))
def cl(p): return V((0,p.y,p.z))
def stanchions(m,P,h,col=CREAM,r=.016,mat='metal'):
    for p in P: m.cyl(r*1.3,r,h,p,n=5,mat=mat,col=col)
class Hull:
    """Hull lines. t runs 0 (stern) … 1 (bow). b/h/k: half-breadth, sheer, keel over t. A section is a list of (x share, level): level 1 the sheer, 0 the
    waterline (at wl), -1 the keel; it blends from the stern through the middle to the bow shape."""
    def __init__(s,L,b,h,k,T,mid,bow,stern,wl=0,rake=(.3,.1),fore=.45,aft=.35): s.L,s.b,s.h,s.k,s.mid,s.bow,s.stern,s.wl,s.rake,s.fore,s.aft=L,b,h,k,mid,bow,stern,wl,rake,fore,aft; s.T=T; s.k0=min(q for _,q in k); s.st=[s.lines(t) for t in T]
    def sec(s,t):
        """section of the planking as built: straight between the stations"""
        i=0
        while i<len(s.T)-2 and t>s.T[i+1]: i+=1
        u=(t-s.T[i])/(s.T[i+1]-s.T[i]); return [a.lerp(b,u) for a,b in zip(s.st[i],s.st[i+1])]
    def lines(s,t):
        b,h,k=crv(s.b,t),crv(s.h,t),crv(s.k,t); w=sstep(s.fore,1,t); q=1-sstep(0,s.aft,t); P=[]
        for (xm,zm),(xb,zb),(xs,zs) in zip(s.mid,s.bow,s.stern):
            x=lerp(lerp(xm,xs,q),xb,w); z=lerp(lerp(zm,zs,q),zb,w); z=s.wl+z*((h-s.wl) if z>0 else (s.wl-k)); d=(h-z)/(h-k)
            P.append(V((b*x,s.L/2-t*s.L+s.rake[0]*d*sstep(.62,1,t)-s.rake[1]*d*(1-sstep(0,.22,t)),z)))
        return P
    def at(s,t,z,inn=0):
        """where the skin is at height z"""
        P=s.sec(t)
        for a,b in zip(P,P[1:]):
            if b.z<=z<=a.z or (a is P[0] and z>a.z): u=(a.z-z)/(a.z-b.z) if a.z>b.z else 0; p=a.lerp(b,max(0,u)); return V((max(0,p.x-inn),p.y,z))
        return V((0,P[-1].y,z))
    def ty(s,y): return (s.L/2-y)/s.L
    def aty(s,y,z,inn=0):
        """the skin at the height z exactly at y"""
        a,b=0.,1.
        for _ in range(26):
            c=(a+b)/2
            if s.at(c,z).y>y: a=c
            else: b=c
        return s.at((a+b)/2,z,inn)
    def inz(s,t,z,d):
        """point at height z, measured d square to the skin inwards"""
        P=s.off(t,-d)
        for a,b in zip(P,P[1:]):
            if b.z<=z<=a.z or (a is P[0] and z>a.z): p=a.lerp(b,max(0,(a.z-z)/(a.z-b.z))); return V((p.x,p.y,z))
        return V((0,P[-1].y,z))
    def thwart(s,m,y,z,w,t,col,inn=.034):
        """board across the boat whose ends follow the planking, resting on cleats"""
        a,b=y-w/2,y+w/2; X=[min(s.aty(q,z-t,inn).x,s.aty(q,z,inn).x) for q in (a,b)]; n0=len(m.f); m.add([(-X[0],a,z-t),(X[0],a,z-t),(X[1],b,z-t),(-X[1],b,z-t),(-X[0],a,z),(X[0],a,z),(X[1],b,z),(-X[1],b,z)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'wood',m.boxuv('wood'),col)
        a,b=y-w*.32,y+w*.32; h=.04
        for S in (-1,1): X=[s.aty(q,z-t-h,inn+.004).x for q in (a,b)]; k=.07; P=[(S*(X[0]-k),a),(S*X[0],a),(S*X[1],b),(S*(X[1]-k),b)]; P=P if S>0 else P[::-1]; m.add([(x,q,z-t-h) for x,q in P]+[(x,q,z-t+.002) for x,q in P],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'wood',m.boxuv('wood'),sh(col,-.3))
    def on(s,m,t,z,side,w=.4,d=0):
        """local frame lying on the skin: X as read from outside, -Y outwards, Z up; w is the width of what goes there"""
        e=w/2/s.L; p=s.at(t,z); X=s.at(t-e,z)-s.at(t+e,z); Z=s.at(t,z+.1)-s.at(t,z-.1)
        if side<0: X=V((X.x,-X.y,-X.z)); Z=V((-Z.x,Z.y,Z.z)); p=V((-p.x,p.y,p.z))
        X.normalize(); n=X.cross(Z).normalized(); Z=n.cross(X); M=Matrix((X,-n,Z)).transposed(); return m.push(tuple(p+n*d),tuple(M.to_euler()))
    def check(s,m,n0,label):
        """report whatever is meant to be inside but pokes through the planking"""
        bad=[]
        for v in m.v[n0:]:
            t=min(1,max(0,s.ty(v.y)))
            if s.k0<v.z<crv(s.h,t)-.03 and abs(v.x)>s.aty(v.y,v.z).x-.004 and abs(v.y)<s.L/2-.05: bad.append(v)
        if bad: b=max(bad,key=lambda v:abs(v.x)-s.aty(v.y,v.z).x); print('POKE',label,len(bad),'worst',[round(q,2) for q in b],'skin',round(s.aty(b.y,b.z).x,2))
    def off(s,t,d):
        """section moved outwards by d (inwards: negative)"""
        P=s.sec(t); N=[]
        for i in range(len(P)):
            a,b=P[max(0,i-1)],P[min(len(P)-1,i+1)]; n=V((-(b.z-a.z),0,b.x-a.x)); N.append(n.normalized() if n.length>1e-6 else V((1,0,0)))
        return [V((max(0,p.x+n.x*d),p.y,p.z+n.z*d)) for p,n in zip(P,N)]
    def skin(s,m,cols,mat='wood',lap=0):
        """outside, both halves; each entry of cols is one strake. lap: clinker overlap"""
        for M in both(m):
            with M:
                for j,c in enumerate(cols):
                    k=m.rng.randrange(8); uo=m.rng.random(); wd=max((q[j]-q[j+1]).length for q in s.st); v0,v1=k/8+.006,(k+max(1,round(wd/.24)))/8-.006
                    for A,B in zip(s.st,s.st[1:]):
                        a,b,c_,d=A[j],A[j+1],B[j+1],B[j]; o=lambda p,q:V((-(q.z-p.z),0,q.x-p.x)).normalized()*lap if lap else V(); b2,c2=b+o(a,b),c_+o(d,c_); mid=(a+b+c_+d)/4; out=mid-V((0,mid.y,(a.z+d.z)/2+.05)); u=[-p.y/2.2+uo for p in (a,b,c_,d)]
                        face(m,[a,b2,c2,d],out,mat,c,[(u[0],v1),(u[1],v0),(u[2],v0),(u[3],v1)])
                        if lap and j<len(cols)-1: face(m,[b2,b,c_,c2],(b-a)+(c_-d),mat,sh(c,-.45),[(u[1],v0),(u[1],v0+.01),(u[2],v0+.01),(u[2],v0)])
        if s.st[0][0].x>.06:                                                 # transom, same strakes
            for j,c in enumerate(cols):
                a,b=s.st[0][j],s.st[0][j+1]
                if b.x<1e-4: face(m,[(-a.x,a.y,a.z),a,b],(0,1,-.1),mat,sh(c,-.05))
                else: face(m,[(-a.x,a.y,a.z),a,b,(-b.x,b.y,b.z)],(0,1,-.1),mat,sh(c,-.05),[(0,.99),(a.x*2/2.2,.99),(a.x/2.2+b.x/2.2,.88),(a.x/2.2-b.x/2.2,.88)])
    def lining(s,m,js,th,col,floor=None,t1=1.,transom=True,mat='wood'):
        """inside of the planking for strakes js, down to the floor"""
        T=[t for t in s.T if t<=t1]; I=[s.off(t,-th) for t in T]
        for i in (0,):
            for p in I[i]: p.y-=th
        if t1>=1:
            for p in I[-1]: p.y+=th*1.5
        for M in both(m):
            with M:
                for j in js:
                    k=m.rng.randrange(8); uo=m.rng.random(); c=sh(col,m.rng.uniform(-.08,.08))
                    for A,B in zip(I,I[1:]):
                        a,b,c_,d=A[j].copy(),A[j+1].copy(),B[j+1].copy(),B[j].copy()
                        if floor is not None:
                            f=floor if not callable(floor) else floor(a.y)
                            if a.z<=f and d.z<=f: continue
                            for hi,lo in ((a,b),(d,c_)):
                                if lo.z<f<hi.z: u=(hi.z-f)/(hi.z-lo.z); lo.x=lerp(hi.x,lo.x,u); lo.y=lerp(hi.y,lo.y,u); lo.z=f
                        mid=(a+b+c_+d)/4; u=[-p.y/2.2+uo for p in (a,b,c_,d)]; face(m,[a,b,c_,d],V((0,mid.y,(a.z+d.z)/2+.3))-mid,mat,c,[(u[0],(k+1)/8-.006),(u[1],k/8+.006),(u[2],k/8+.006),(u[3],(k+1)/8-.006)])
        if transom:
            for j in js:
                a,b=I[0][j],I[0][j+1].copy(); f=None if floor is None else floor if not callable(floor) else floor(a.y)
                if f is not None:
                    if a.z<=f: continue
                    if b.z<f: u=(a.z-f)/(a.z-b.z); b=a.lerp(b,u)
                if b.x<1e-4: face(m,[(-a.x,a.y,a.z),a,b],(0,-1,.1),mat,col)
                else: face(m,[(-a.x,a.y,a.z),a,b,(-b.x,b.y,b.z)],(0,-1,.1),mat,sh(col,-.04),[(0,.24),(a.x*2/2.2,.24),(a.x/2.2+b.x/2.2,.13),(a.x/2.2-b.x/2.2,.13)])
    def deck(s,m,z,t0,t1,col=DECK,inn=.03,w=.5,mat='wood',yin=0):
        """planked deck between t0 and t1, z a number or a function of t; planks run fore and aft"""
        Z=z if callable(z) else (lambda t:z); ts=sorted([t0,t1]+[t for t in s.T if t0+.004<t<t1-.004]+([q for a,b in zip(s.T,s.T[1:]) for q in [(a+b)/2] if t0<q<t1] if callable(z) else [])); E=[s.at(t,Z(t),inn) for t in ts]
        if yin: E[0].y-=yin
        for a,b in zip(E,E[1:]):
            U=lambda p,x:(-p.y/2.2,x*w); face(m,[(-a.x,a.y,a.z),a,b,(-b.x,b.y,b.z)] if b.x>1e-3 else [(-a.x,a.y,a.z),a,b],(0,0,1),mat,col,[U(a,-a.x),U(a,a.x),U(b,b.x),U(b,-b.x)][:4 if b.x>1e-3 else 3])
    def line(s,z=None,d=0,ts=None,dz=0):
        """points along the hull at sheer or height z, d outside the skin"""
        out=[]
        for t in ts or s.T:
            p=s.off(t,d)[0] if z is None else s.at(t,z(t) if callable(z) else z,-d); out.append(p+V((0,0,dz)))
        return out
    def plan(s,n=6,grow=.04):
        """outline for the collision test in three's [x, forward]"""
        T=[0,.12,.3,.5,.7,.86,1][:n+1]; r=[]
        for t in T: p=s.sec(t)[0]; r.append((p.x+grow,-p.y))
        r[0]=(r[0][0],r[0][1]-grow); r[-1]=(0,s.L/2+grow+.05); return [[round(x,2),round(f,2)] for x,f in r]+[[-round(x,2),round(f,2)] for x,f in r[-2::-1]]
# ------------------------------------------------------------------ 1. rowboat
def row():
    """'Nussschale', 3.6 x 1.35 m, clinker"""
    m=Mesh(random.Random(11)); mid=[(1,1),(.99,.62),(.95,.25),(.85,-.12),(.60,-.70),(0,-1)]; bow=[(1,1),(.82,.68),(.64,.36),(.46,.04),(.24,-.45),(0,-1)]; stn=[(1,1),(.96,.66),(.87,.32),(.70,-.02),(.38,-.55),(0,-1)]
    H=Hull(3.6,[(0,.46),(.20,.60),(.45,.675),(.68,.60),(.86,.36),(1,.035)],[(0,.53),(.25,.445),(.5,.42),(.75,.49),(1,.68)],[(0,-.02),(.15,-.09),(.5,-.14),(.8,-.11),(1,-.02)],[0,.13,.29,.45,.61,.76,.89,1],mid,bow,stn,rake=(.26,.10))
    W=['#3f828b','#bfa283','#b1937a','#bb9c7c','#a58a70']; H.skin(m,W,lap=.013); H.lining(m,range(5),.028,HONEY)
    for M in both(m):
        with M:
            for t in (.13,.29,.45,.61,.76,.88):                              # frames
                I=H.off(t,-.024); J=H.off(t,-.062); w=.022; e=V((0,w,0)); face(m,[I[0]-e,I[0]+e,J[0]+e,J[0]-e],(0,0,1),'wood',sh(HONEY,-.12))
                for a,b,c,d in zip(I,I[1:],J,J[1:]):
                    w=.022
                    if b.x<.02: b=b.copy(); d=d.copy(); b.x=d.x=0
                    e=V((0,w,0)); mc=(c+d)/2; face(m,[c-e,c+e,d+e,d-e],V((0,mc.y,.6))-mc,'wood',sh(HONEY,-.12)); face(m,[a-e,c-e,d-e,b-e],(0,-1,0),'wood',sh(HONEY,-.2)); face(m,[a+e,c+e,d+e,b+e],(0,1,0),'wood',sh(HONEY,-.2))
            bar(m,[p+V((-.005,0,.012)) for p in H.line()],.062,.045,BROWN); m.tube([p+V((0,0,-.045)) for p in H.line(d=.024)],.021,5,'rope','#f3e2bd',.5)
            p=H.aty(.20,.42); m.box((.075,.24,.040),(p.x-.004,.20,.452),mat='wood',col=sh(BROWN,-.15)); m.tube([(p.x-.012,.20-.050,.545),(p.x-.012,.20-.036,.492),(p.x-.012,.20,.476),(p.x-.012,.20+.036,.492),(p.x-.012,.20+.050,.545)],.0085,4,'metal',STEEL,.3)
    p=H.st[0][0]; bar(m,[(-p.x-.02,p.y,p.z+.013),(p.x+.02,p.y,p.z+.013)],.062,.045,BROWN)
    for M in both(m):
        with M: bar(m,[p+V((-.004,.006,0)) for p in H.st[0][:-1]]+[H.st[0][-1]+V((-.02,.006,-.01))],.045,.036,sh(BROWN,-.1),up=(0,1,0))              # corner posts cover the plank ends
    n1=len(m.v); top=H.st[-1]; top=[cl(p) for p in top]; bar(m,[top[0]+V((0,-.030,.05)),top[1]+V((0,-.030,0)),top[3]+V((0,-.028,0)),top[5]+V((0,-.02,-.02)),(0,-1.18,-.128),(0,.9,-.165),(0,1.62,-.13),(0,1.70,-.04)],.085,.085,sh(BROWN,-.1)) # stem and keel
    m.box((.045,.40,.10),(0,1.42,-.10),mat='wood',col=BROWN,taper=(1,.8))
    for x,y0,y1 in ((-.32,1.32,-.74),(-.16,1.46,-.94),(0,1.50,-1.06),(.16,1.45,-.92),(.32,1.30,-.72)): m.plank((x,y0,.03),(x,y1,.03),.148,.022,col=sh(DECK,m.rng.uniform(-.16,.12)),jit=.02)
    n1=len(m.v)
    for y,z,w,c in ((-.10,.285,.24,0),(1.36,.305,.30,.05),(-1.08,.315,.24,-.05)): H.thwart(m,y,z+.016,w,.034,sh('#d29a5c',c))
    m.box((.05,.05,.22),(0,-.10,.16),mat='wood',col=BROWN)
    m.plank((-.40,.60,.075),(.40,.60,.075),.07,.05,col=BROWN)                # foot brace for the rower
    a,b=H.aty(-1.34,.55,.01),H.aty(-1.72,.60,.01); m.add([(-a.x,-1.34,.555),(a.x,-1.34,.555),(b.x,-1.70,.60),(-b.x,-1.70,.60)],[(0,3,2,1)],'wood',m.boxuv('wood'),sh('#c98f52',.05)); fixup(m,-1); m.box((a.x*2-.03,.03,.05),(0,-1.335,.535),mat='wood',col=BROWN); face(m,[(-a.x,-1.34,.54),(a.x,-1.34,.54),(b.x,-1.70,.585),(-b.x,-1.70,.585)],(0,0,-1),'wood',HONEY)
    with m.push((.0,-1.26,.10),(0,0,.4)): bucket(m,CORAL,.082)
    with m.push((.02,-.99,.045),scale=.46): coil(m,.24,2)
    holder(m,(-.30,1.60,.26)); m.box((.11,.10,.03),(-.30,1.70,.40),mat='wood',col=BROWN); cleat(m,(0,-1.52,.572)); H.check(m,n1,'row')
    sign(m,NAMES['row'],(0,H.st[0][0].y+.018,.375),.60,.15,(-.10,0,pi),rim='#2f6670'); m.tube([(0,-1.80,.60),(.05,-1.86,.40),(0,-1.84,.30)],.012,4,'rope')
    lid=[H.at(t,.37,.035) for t in H.T]; lid[0].y-=.03; lid[-1].y+=.05; L=Mesh(); L.add([(p.x,p.y,.37) for p in lid]+[(-p.x,p.y,.37) for p in lid[::-1]],[tuple(range(len(lid)*2))],'lid'); fixup(L)
    spec=dict(L=3.6,W=1.35,hull=H.plan(),seat=[0,.04,.10],yaw=3.14159,sit=.26,stand=[0,.04,-.42],guests=[[0,.04,-1.33,0,.28],[0,.04,1.06,3.14159,.29]],gstand=[[0,.04,-.92],[0,.04,.62]],wheel=None,holder=[-.30,.26,-1.60])
    return m,L,H,spec
def fixup(L,a=0):
    for i in range(len(L.f))[a:]:
        f=L.f[i]
        if fnormal([L.v[k] for k in f]).z<0: f.reverse(); L.uv[i].reverse()
def oar(s):
    """straight along X, blade outboard; s=1 left (x>0)"""
    m=Mesh(random.Random(3))
    with m.push(scale=(s,1,1)):
        n0=len(m.f); m.loft([[(x,r*math.cos(a),r*math.sin(a)) for a in [k*pi/3 for k in range(6)]] for x,r in ((-.60,.015),(-.585,.017),(-.47,.017),(-.455,.022),(-.10,.024),(.12,.023),(.95,.018),(1.02,.017))],'wood',lambda i:'#8a5b3f' if i<18 else '#d9b27c',.4); grain(m,n0)
        n0=len(m.f); m.loft([[(x,-t,-h),(x,t,-h),(x,t*1.6,0),(x,t,h),(x,-t,h),(x,-t*1.6,0)] for x,h,t in ((.94,.020,.012),(1.04,.050,.010),(1.16,.072,.008),(1.40,.080,.006),(1.45,.062,.005))],'paint',lambda i:'#f6ead2' if i//6<2 else CORAL,0); grain(m,n0)
        m.cyl(.029,.029,.12,(-.06,0,0),(0,pi/2,0),n=7,mat='cloth',col='#7c4a34'); m.cyl(.040,.040,.018,(-.078,0,0),(0,pi/2,0),n=7,mat='cloth',col='#5a3a2c')
    return m
# ------------------------------------------------------------------ 2. sailing dinghy
MAST=(0,-1.02); BOOM=1.95
def skiff():
    """'Möwe', 4.9 x 1.75 m, gaff-rigged"""
    m=Mesh(random.Random(21)); mid=[(1,1),(1,.80),(.99,.66),(.96,.16),(.93,.02),(.70,-.62),(0,-1)]; bow=[(1,1),(.90,.82),(.83,.70),(.52,.20),(.42,.04),(.18,-.5),(0,-1)]; stn=[(1,1),(.99,.82),(.97,.68),(.88,.20),(.82,.05),(.50,-.5),(0,-1)]
    H=Hull(4.9,[(0,.60),(.2,.77),(.45,.875),(.68,.76),(.86,.44),(1,.035)],[(0,.60),(.25,.54),(.5,.53),(.75,.60),(1,.80)],[(0,-.06),(.15,-.15),(.5,-.24),(.8,-.20),(1,-.08)],[0,.12,.27,.43,.58,.72,.84,.93,1],mid,bow,stn,wl=.03,rake=(.34,.12))
    H.skin(m,[CREAM,CORAL,CREAM,'#f0dfc0',TEAL,sh(TEAL,-.12)]); H.lining(m,range(6),.03,'#d9b98c',floor=.045)
    DZ=lambda t:crv(H.h,t)-.035
    H.deck(m,.05,.03,.93,sh(DECK,-.02),.010,.9)
    VAR='#b9743f'
    ts=[.70+.0301*i for i in range(10)]; E=[H.at(t,DZ(t),.02) for t in ts]                                          # foredeck
    for a,b in zip(E,E[1:]): 
        U=lambda p,x:(-p.y/2.2,x*.9); face(m,[(-a.x,a.y,a.z),a,b,(-b.x,b.y,b.z)],(0,0,1),'wood',VAR,[U(a,-a.x),U(a,a.x),U(b,b.x),U(b,-b.x)]); face(m,[(-a.x,a.y,a.z-.03),a-V((0,0,.03)),b-V((0,0,.03)),(-b.x,b.y,b.z-.03)],(0,0,-1),'wood','#d9b98c')
    a=E[0]; bar(m,[(-a.x,a.y+.015,a.z+.025),(a.x,a.y+.015,a.z+.025)],.03,.13,sh(VAR,-.2))
    for M in both(m):
        with M:
            sd=[t for t in H.T if t<.72]+[.715]; A=[H.at(t,DZ(t),.02) for t in sd]; B=[p-V((.15,0,0)) for p in A]                 # side decks
            for a,b,c,d in zip(A,A[1:],B,B[1:]): face(m,[a,b,d,c],(0,0,1),'wood',VAR,[(-a.y/2.2,.02),(-b.y/2.2,.02),(-d.y/2.2,.115),(-c.y/2.2,.115)]); e=V((0,0,.045)); face(m,[c,d,d-e,c-e],(-1,0,0),'wood',sh(VAR,-.2)); face(m,[a-e,b-e,d-e,c-e],(0,0,-1),'wood','#d9b98c')
            bar(m,[p+V((0,0,.0)) for p in H.line()],.055,.05,BROWN); bar(m,H.line(z=lambda t:crv(H.h,t)*.80+.006,d=.014),.030,.028,VAR)
            for t in (.27,.43,.58): 
                I=H.off(t,-.03); q=[p for p in I if p.z>.05]; pts=[(p.x-.012,p.y,p.z) for p in q[1:]]+[(H.at(t,.055,.05).x,I[4].y,.055)]; bar(m,pts,.05,.03,sh('#d9b98c',-.2),up=(0,1,0))
    for q in (1,-1):
        with H.on(m,.80,.36,q,.44,.02): sign(m,NAMES['skiff'],(0,0,0),.46,.115,rim=VAR)
    for M in both(m):
        with M: bar(m,[p+V((-.004,.004,0)) for p in H.st[0][:-1]]+[H.st[0][-1]+V((-.02,.006,-.01))],.05,.036,BROWN,up=(0,1,0))
    p=H.st[0][0]; bar(m,[(-p.x-.02,p.y,p.z),(p.x+.02,p.y,p.z)],.07,.05,BROWN); face(m,[(-p.x,p.y-.02,p.z-.03),(p.x,p.y-.02,p.z-.03),(p.x+.03,p.y-.16,p.z-.035),(-p.x-.03,p.y-.16,p.z-.035)],(0,0,1),'wood',VAR); face(m,[(-p.x-.03,p.y-.16,p.z-.035),(p.x+.03,p.y-.16,p.z-.035),(p.x+.03,p.y-.16,p.z-.08),(-p.x-.03,p.y-.16,p.z-.08)],(0,-1,0),'wood',sh(VAR,-.2)); face(m,[(-p.x,p.y-.03,p.z-.08),(p.x,p.y-.03,p.z-.08),(p.x+.03,p.y-.16,p.z-.08),(-p.x-.03,p.y-.16,p.z-.08)],(0,0,-1),'wood',sh(VAR,-.2))
    s=[cl(p) for p in H.st[-1]]; bar(m,[s[0]+V((0,-.03,.06)),s[2]+V((0,-.03,0)),s[4]+V((0,-.028,0)),s[6]+V((0,-.02,-.03)),(0,-1.5,-.235),(0,.6,-.275),(0,2.05,-.20),(0,2.30,-.08)],.09,.09,sh(BROWN,-.1))
    m.box((.045,.75,.24),(0,1.72,-.20),mat='wood',col=BROWN,taper=(1,.75))
    n1=len(m.v)                                                              # thwarts, centreboard case, stern bench
    for y,z,w in ((.25,.36,.27),(1.62,.38,.34)): q=H.aty(y,z,.03); H.thwart(m,y,z+.018,w,.036,sh(VAR,m.rng.uniform(-.05,.1))); m.box((q.x*1.5,.03,.10),(0,y,z-.06),mat='wood',col=BROWN)
    m.box((.075,.86,.33),(0,-.30,.21),mat='wood',col='#d9b98c'); m.box((.11,.90,.03),(0,-.30,.385),mat='wood',col=VAR); m.box((.035,.10,.10),(0,-.55,.44),mat='wood',col=CORAL)
    # mast with its partner on the foredeck edge, stays, hoops belong to the sail
    x,y=MAST; m.cyl(0,0,0,(x,y,.05),n=8,vs=[(0,.055),(1.4,.056),(3.8,.046),(4.62,.032),(4.69,.02)],mat='wood',col=HONEY,sm=.35); m.cyl(.105,.105,.05,(x,y,.545),n=8,mat='wood',col=BROWN); m.cyl(.05,.05,.035,(x,y,4.74),n=8,mat='wood',col=CORAL); m.box((q.x*0+1.30,.12,.045),(0,y+.02,.50),mat='wood',col=BROWN)
    flag(m,[(.0,y+.012,5.13),(.0,y+.36,5.03),(.0,y+.012,4.89)],ORANGE); m.cyl(.008,.006,.40,(0,y,4.77),n=4,mat='metal',col=STEEL)
    for M in both(m):
        with M: q=H.aty(-.72,.55); m.tube([(0,y,4.42),(q.x,-.72,.60)],.008,4,'rope',caps=(0,0)); m.box((.03,.03,.12),(q.x-.005,-.72,.60),mat='metal',col=STEEL)
    m.tube([(0,y,4.45),(0,-2.44,.86)],.008,4,'rope',caps=(0,0)); cleat(m,(0,-2.0,.70))
    with m.push((-.36,-.62,.06),scale=.6): coil(m,.24,2)
    with m.push((.34,-.90,.05)): bucket(m,'#6f9aa5',.12)
    m.box((.34,.20,.10),(.0,-1.40,.11),(0,0,.1),mat='cloth',col=ORANGE,jit=.012,taper=(.9,.85)); holder(m,(-.46,2.12,.34)); H.check(m,n1,'skiff')
    q=H.aty(9,.40); sign(m,NAMES['skiff'],(.31,H.at(0,.40).y+.026,.40),.42,.105,(-.17,0,pi),rim=VAR)
    lid=[H.at(t,.46,.04) for t in H.T if t<=.72]; lid[0].y-=.03; e=H.at(.725,.46,.04); lid.append(e); L=Mesh(); L.add([(p.x,p.y,.46) for p in lid]+[(-p.x,p.y,.46) for p in lid[::-1]],[tuple(range(len(lid)*2))],'lid'); fixup(L)
    spec=dict(L=4.9,W=1.75,hull=H.plan(),seat=[.40,.05,-1.60],yaw=0,sit=.35,stand=[-.26,.05,-.95],guests=[[.42,.05,-.25,0,.33],[-.42,.05,-.25,0,.33]],gstand=[[.40,.05,.25],[-.40,.05,.25]],wheel=None,tiller=[0,.66,-1.56],boom=[0,BOOM,-MAST[1]],holder=[-.46,.34,-2.12])
    return m,L,H,spec
def cloth2(m,G,uv,mat='sail',col='#ffffff',t=.006):
    """thin sheet from a grid of points, both sides"""
    n,k=len(G),len(G[0]); N=[[None]*k for _ in range(n)]
    for i in range(n):
        for j in range(k): a=G[min(n-1,i+1)][j]-G[max(0,i-1)][j]; b=G[i][min(k-1,j+1)]-G[i][max(0,j-1)]; N[i][j]=a.cross(b).normalized()
    for s in (1,-1):
        P=[G[i][j]+N[i][j]*t*s for i in range(n) for j in range(k)]; Q=[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(n-1) for j in range(k-1)]; F=[t for a,b,c,d in Q for t in ((a,b,c),(a,c,d))]; U=[[uv(q//k/(n-1),q%k/(k-1)) for q in f] for f in F]
        if s<0: F=[f[::-1] for f in F]; U=[u[::-1] for u in U]
        m.add(P,F,mat,U,col,.25)
def sail():
    """boom, gaff and mainsail; origin on the mast axis at the height of the boom; it swings around Z"""
    m=Mesh(random.Random(5)); T,TH,PK,CL=V((0,.10,.07)),V((0,.10,2.20)),V((0,1.36,3.02)),V((0,2.62,.12)); G=[]; nu,nv=5,7
    for i in range(nu+1):
        G.append([])
        for j in range(nv+1):
            u,v=i/nu,j/nv; p=(T.lerp(CL,u)).lerp(TH.lerp(PK,u),v); p.x=.27*math.sin(pi*u**.85)*(math.sin(pi*(.07+.86*v))**.8); G[-1].append(p)
    cloth2(m,G,lambda u,v:((1024+6+628*u)/2048,1-(1018-1012*v)/1024))
    n0=len(m.f); m.tube([(0,.06,0),(0,1.2,0),(0,2.78,.035)],(.030,.036,.026),7,'wood',HONEY,.35); m.tube([(0,.07,2.28),(0,.7,2.71),(0,1.48,3.21)],(.026,.030,.020),7,'wood',HONEY,.35); grain(m,n0)
    for z in (0,2.28): m.box((.10,.10,.07),(0,.03,z),mat='wood',col=BROWN,jit=.004)
    for z in (.40,.85,1.30,1.75): m.cyl(.072,.072,.018,(0,0,z),(.10,0,0),n=8,mat='wood',col=BROWN)
    m.tube([(0,1.40,3.14),(0,.03,2.62)],.007,4,'rope',caps=(0,0)); m.box((.05,.08,.07),(0,2.30,-.055),mat='wood',col=BROWN); return m
def jib():
    """origin at the foot of the forestay"""
    m=Mesh(random.Random(6)); A,B,C_=V((0,.04,.06)),V((0,1.24,3.06)),V((0,1.40,.52)); G=[]; nu,nv=3,6
    for i in range(nu+1):
        G.append([])
        for j in range(nv+1): u,v=i/nu,j/nv; p=A.lerp(B,v).lerp(C_.lerp(B,v),u); p.x=.13*math.sin(pi*u*.9+.1)*math.sin(pi*min(1,v*1.02))*(1-v*.4) if 0<v<1 else (.05*math.sin(pi*u) if v==0 else 0); G[-1].append(p)
    for i in range(1,nu+1): G[i][nv]=B+V((0,.004*i,0))
    cloth2(m,G,lambda u,v:((1664+6+372*u)/2048,1-(1018-1012*v)/1024)); m.tube([A,B],.010,4,'rope'); return m
def rudder():
    """blade and tiller, turns around Z through the pintles on the transom; the tiller points forward"""
    m=Mesh(random.Random(7)); Pf=[(-.035,.46),(.10,.44),(.20,.06),(.34,-.30),(.26,-.52),(.06,-.50),(-.02,-.10)]
    m.add([(-.018,y,z) for y,z in Pf]+[(.018,y,z) for y,z in Pf],[tuple(range(7))[::-1],tuple(range(7,14))]+[(i,(i+1)%7,(i+1)%7+7,i+7) for i in range(7)],'paint',m.boxuv('wood'),lambda i:CREAM)
    for i,f in enumerate(m.f):
        P=[m.v[k] for k in f]; c=sum(P,V())/len(P)
        if fnormal(P).dot(c-V((0,.12,-.05)))<0: f.reverse(); m.uv[i].reverse()
    for z in (.02,.36): m.box((.06,.12,.035),(0,.0,z),mat='metal',col=STEEL)
    m.box((.05,.16,.10),(0,.02,.50),mat='wood',col=BROWN); n0=len(m.f); m.tube([(0,.05,.545),(0,-.30,.575),(0,-.68,.585),(0,-.86,.572)],(.022,.020,.017,.019),7,'wood','#b9743f',.35); grain(m,n0); m.cyl(.021,.021,.14,(0,-.72,.584),(pi/2,0,0),n=7,mat='cloth',col=CORAL); return m
# ------------------------------------------------------------------ parts of the bigger boats
def wheel(big=1.):
    """like Clementine's: around local Z, the game turns it with the helm"""
    m=Mesh(random.Random(4)); m.tube([(math.cos(a)*.21,math.sin(a)*.21,0) for a in [i*pi/8 for i in range(17)]],.017,6,'wood',BROWN,.3,(0,0))
    for a in (0,pi/3,2*pi/3): m.tube([(math.cos(a)*-.27,math.sin(a)*-.27,0),(math.cos(a)*-.21,math.sin(a)*-.21,0),(math.cos(a)*.21,math.sin(a)*.21,0),(math.cos(a)*.27,math.sin(a)*.27,0)],(.014,.011,.011,.014),5,'wood',BROWN)
    m.cyl(.036,.030,.05,(0,0,-.025),n=8,mat='metal',col=BRASS); return m
def helmpost(m,fl,y,front):
    """what carries the wheel (hub at fl+1.02, y): slanted panel with dials, column, throttle, compass"""
    m.box((.92,front,.90),(0,y-.16-front/2,fl+.45),mat='wood',col=MAHO); m.box((1.0,front+.06,.04),(0,y-.16-front/2,fl+.92),mat='wood',col=sh(MAHO,-.25))
    with m.push((0,y-.165-front*.55,fl+1.00),(-.95,0,0)): m.box((.62,.05,.30),(0,.035,0),mat='wood',col=sh(MAHO,-.1)); m.add([(-.29,.062,-.135),(.29,.062,-.135),(.29,.062,.135),(-.29,.062,.135)],[(3,2,1,0)],'signs',[[DIALS[2],DIALS[3],DIALS[0],DIALS[1]]])
    m.cyl(.030,.024,.24,(0,y-.215,fl+.905),(-pi/2+.45+pi,0,0),n=7,mat='metal',col=IRON)
    with m.push((.36,y-.24,fl+.94)): m.box((.09,.13,.05),(0,0,.02),mat='metal',col=BRASS); m.cyl(.010,.010,.14,(0,0,.03),(.35,0,0),n=5,mat='metal',col=STEEL); m.icosphere(.024,(0,-.055,.17),0,'cloth',CORAL,.6,jit=0)
    with m.push((-.36,y-.26,fl+.94)): m.cyl(.06,.055,.05,n=8,mat='metal',col=BRASS); m.icosphere(.05,(0,0,.06),1,'window',jit=0,sm=.6,flatbase=0)
def rungs(m,P0,P1,w,n,col=BROWN,st=.03):
    """ladder between two points"""
    P0,P1=V(P0),V(P1)
    for s in (-1,1): bar(m,[P0+V((s*w/2,0,0)),P1+V((s*w/2,0,0))],.035,.075,col,up=(0,1,0))
    for i in range(n): p=P0.lerp(P1,(i+.7)/n); m.box((w,.11,.028),tuple(p),mat='wood',col=sh(col,.12))
# ------------------------------------------------------------------ 3. fishing cutter
def cutter():
    """'Kormoran', 9 x 3.1 m"""
    m=Mesh(random.Random(31)); mid=[(1,1),(1,.88),(.998,.80),(.985,.42),(.955,.07),(.945,-.02),(.82,-.50),(.36,-.90),(0,-1)]; bow=[(1,1),(.93,.90),(.89,.83),(.62,.45),(.40,.055),(.36,-.02),(.18,-.5),(.06,-.88),(0,-1)]; stn=[(1,1),(.995,.88),(.985,.80),(.95,.42),(.90,.07),(.87,-.02),(.60,-.50),(.20,-.90),(0,-1)]
    H=Hull(9,[(0,1.22),(.18,1.47),(.45,1.55),(.68,1.42),(.86,.88),(1,.05)],[(0,1.02),(.25,.93),(.5,.95),(.72,1.15),(.88,1.48),(1,1.80)],[(0,-.42),(.15,-.72),(.5,-.85),(.8,-.75),(1,-.40)],[0,.10,.22,.36,.50,.62,.73,.83,.92,1],mid,bow,stn,wl=.02,rake=(.95,.30))
    DK='#2c6272'; PAINT.add(DK); H.skin(m,[DK,CREAM,sh(DK,.04),sh(DK,-.10),CREAM,RUST,sh(RUST,-.12),sh(RUST,-.2)]); ZD=.44; DZ=lambda t:ZD+.42*sstep(.76,1,t); fy=lambda y:DZ(H.ty(y))
    H.lining(m,range(6),.06,'#cfae82',floor=fy); H.deck(m,DZ,.004,.985,DECK,.025,.82,yin=.03)
    for M in both(m):
        with M:
            bar(m,[p+V((-.03,0,.02)) for p in H.line()],.15,.055,sh(BROWN,-.05)); bar(m,H.line(z=lambda t:crv(H.h,t)*.56,d=.03),.055,.09,sh(BROWN,-.25))
            for t in (.08,.2,.32,.44,.56,.68,.78,.86): a=H.inz(t,crv(H.h,t)-.03,.085); b=H.inz(t,DZ(t)+.01,.085); bar(m,[a,b],.055,.045,sh('#cfae82',-.18),caps=(1,0),up=(0,1,0))        # bulwark stanchions
            for t in (.26,.46,.64):                                                               # tyres as fenders
                p=H.at(t,.36); q=H.at(t,crv(H.h,t)); n=H.sec(t+.02)[0]-H.sec(t-.02)[0]; a=math.atan2(-n.x,-n.y) if n.y<0 else 0
                with m.push((p.x+.10,p.y,.34),(0,0,pi/2+a)): tyre(m)
                m.tube([(q.x+.05,q.y,q.z+.05),(q.x+.09,q.y,q.z-.08),(p.x+.10,p.y,.52)],.014,4,'rope')
            for t0,z in ((.70,.50),): 
                ts=[.72,.80,.88,.95,.985]; top=[H.at(t,crv(H.h,t),.05)+V((0,0,z)) for t in ts]; m.tube([H.at(.70,crv(H.h,.70),.05)+V((0,0,.05))]+top+[(0,top[-1].y-.05,top[-1].z+.01)],.020,5,'metal',CREAM,.4)
                for t in ts[1:4]: p=H.at(t,crv(H.h,t),.05); m.cyl(.016,.016,z,tuple(p),n=5,mat='metal',col=CREAM,caps=(0,0))
            cleat(m,tuple(H.at(.05,crv(H.h,.05),.03)+V((0,0,.05)))); cleat(m,tuple(H.at(.60,crv(H.h,.60),.03)+V((0,0,.05))))
            bar(m,[p+V((-.004,.006,0)) for p in H.st[0][:-1]],.06,.05,sh(BROWN,-.2),up=(0,1,0))
    for q in (1,-1):
        with H.on(m,.83,1.10,q,1.0,.035): sign(m,NAMES['cutter'],(0,0,0),1.05,.24,rim=BROWN)
    p=H.st[0][0]; bar(m,[(-p.x-.02,p.y-.03,p.z+.02),(p.x+.02,p.y-.03,p.z+.02)],.15,.055,sh(BROWN,-.05)); s=[cl(p) for p in H.st[-1]]
    bar(m,[s[0]+V((0,-.05,.12)),s[2]+V((0,-.05,0)),s[4]+V((0,-.045,0)),s[6]+V((0,-.03,0)),s[8]+V((0,0,-.04)),(0,-2.6,-.86),(0,.5,-.93),(0,3.0,-.80),(0,3.9,-.52)],.13,.17,sh(BROWN,-.25))
    m.box((.05,.55,.66),(0,4.02,-.36),mat='metal',col=IRON,taper=(1,.8)); m.cyl(.045,.045,.35,(0,3.98,-.58),(pi/2,0,0),n=6,mat='metal',col=BRASS)
    for k in range(3): m.box((.10,.03,.24),(0,4.0-.33+.0,-.58),(0,k*2*pi/3,0),mat='metal',col=BRASS)
    sign(m,NAMES['port'],(0,H.at(.0,.66).y+.03,.62),1.25,.27,(-.17,0,pi),rim=BROWN)
    n1=len(m.v)                                                              # wheelhouse
    y0,y1,w,fl,zs,zh,zt=-2.22,-.62,.78,ZD+.03,1.50,2.42,2.62; WALL=CREAM; TR=ORANGE
    m.box((w*2-.02,y1-y0-.02,.05),(0,(y0+y1)/2,fl-.025),mat='wood',col='#b98d62')
    def wall(a,b,z0,z1,col=WALL,t=.055): a,b=V((*a,0)),V((*b,0)); d=b-a; m.box((d.length,t,z1-z0),((a.x+b.x)/2,(a.y+b.y)/2,(z0+z1)/2),(0,0,math.atan2(d.y,d.x)),mat='wood',col=col)
    wall((-w,y0),(w,y0),ZD,zs); wall((-w,y0),(w,y0),zh,zt)
    for s in (-1,1): wall((s*w,y0),(s*w,y1),ZD,zs); wall((s*w,y0),(s*w,y1),zh,zt); wall((s*w,-1.12),(s*w,y1),zs,zh); wall((s*.44,y1),(s*w,y1),ZD,zh+.0); wall((s*(w-.40),y0+.01),(s*(w-.52),y0+.01),zs,zh,TR,.05)
    wall((-w,y1),(w,y1),zh+.06,zt); m.box((.88,.09,.07),(0,y1,zh+.03),mat='wood',col=TR); m.box((.88,.10,.08),(0,y1,ZD+.05),mat='wood',col=TR)
    for s in (-1,1):
        m.box((.07,.09,zh-ZD),(s*.44,y1,(zh+ZD)/2),mat='wood',col=TR)
        for y in (y0,y1): m.box((.10,.10,zt-ZD),(s*w,y,(zt+ZD)/2),mat='wood',col=TR)
        m.box((.08,.08,zh-zs),(s*w,-1.14,(zh+zs)/2),mat='wood',col=TR); m.box((.09,y1-y0,.07),(s*w,(y0+y1)/2,zs),mat='wood',col=TR); m.box((.09,y1-y0,.06),(s*w,(y0+y1)/2,zh),mat='wood',col=TR)
        porthole(m,(s*(w+.028),-.88,1.98),.12,(0,0,s*pi/2))
    m.box((w*2,.11,.07),(0,y0,zs),mat='wood',col=TR); m.box((w*2,.09,.06),(0,y0,zh),mat='wood',col=TR)
    with m.push((w+.06,-.92,1.16),(0,0,pi/2)): lifebuoy(m,.23,.062)
    m.box((w*2+.40,y1-y0+.50,.08),(0,(y0+y1)/2-.03,zt+.04),mat='wood',col=RUST,jit=.012); m.box((w*2+.24,y1-y0+.34,.05),(0,(y0+y1)/2-.03,zt+.10),mat='wood',col=sh(RUST,.1),jit=.01)
    helmpost(m,fl,-1.80,.24)
    with m.push((-.62,y1-.032,1.70),(0,0,0)): fq(m,0,0,0,.30,.34,CHART,'signs')
    # on the roof: lamp, horn, exhaust, mast with derrick
    zr=zt+.125
    with m.push((0,-2.12,zr)): m.cyl(.035,.035,.14,n=6,mat='metal',col=STEEL); m.cyl(.085,.13,.16,(0,.05,.22),(pi/2,0,0),n=8,mat='metal',col=STEEL); m.cyl(.115,.115,.02,(0,-.115,.22),(pi/2,0,0),n=8,mat='lampglass',col=GLASS)
    m.cyl(.055,.055,.62,(.52,-.86,zr-.02),n=7,mat='metal',col=STEEL); m.cyl(.065,.05,.14,(.52,-.86,zr+.57),(-.5,0,0),n=7,mat='metal',col=sh(STEEL,-.2)); m.cyl(.02,.06,.24,(-.50,-1.9,zr+.07),(pi/2,0,0),n=7,mat='metal',col=BRASS); m.cyl(.03,.03,.08,(-.50,-2.0,zr),n=5,mat='metal',col=BRASS)
    yM=-.86; m.box((.30,.30,.10),(0,yM,zr+.03),mat='wood',col=BROWN); m.cyl(0,0,0,(0,yM,zr),n=8,vs=[(0,.075),(1.5,.062),(2.35,.045),(2.42,.03)],mat='wood',col=HONEY,sm=.35)
    bar(m,[(-.55,yM,zr+1.86),(.55,yM,zr+1.86)],.05,.05,BROWN); zT=zr+2.42; m.cyl(.055,.055,.14,(0,yM,zT),n=6,mat='lampglass',col=GLASS); m.cyl(.075,.02,.06,(0,yM,zT+.14),n=6,mat='metal',col=STEEL)
    for s in (-1,1):
        with m.push((s*.5,yM,zr+1.84)): lantern(m,.9)
    tip=V((0,2.55,4.42)); foot=V((0,yM+.10,zr+.26)); n0=len(m.f); m.tube([foot,foot.lerp(tip,.5),tip],(.040,.052,.034),7,'wood',HONEY,.35); grain(m,n0); m.tube([(0,yM,zr+2.2),tip],.010,4,'rope',caps=(0,0)); m.box((.09,.09,.13),(0,tip.y-.06,tip.z-.12),mat='wood',col=BROWN)
    m.tube([(0,tip.y-.06,tip.z-.18),(0,tip.y-.06,3.22)],.010,4,'rope',caps=(0,0)); m.tube([(0,tip.y-.06,3.22),(.05,tip.y-.06,3.14),(.04,tip.y-.06,3.05),(-.03,tip.y-.06,3.03),(-.05,tip.y-.06,3.09)],.014,5,'metal',STEEL,.3)
    m.tube([(0,yM,zr+2.3),(0,H.st[-1][0].y+.10,2.35)],.010,4,'rope',caps=(0,0))
    for s in (-1,1): p=H.at(.47,crv(H.h,.47),.04); m.tube([(0,yM,zr+2.25),(s*p.x,p.y,p.z+.05)],.010,4,'rope',caps=(0,0))
    flag(m,[(0,yM+.05,zr+2.18),(0,yM+.62,zr+2.0),(0,yM+.05,zr+1.92)],ORANGE)
    # foredeck: hatch, winch, anchor
    zf=fy(-3.05); m.box((.80,.62,.16),(0,-2.80,zf+.06),mat='wood',col='#cfae82'); m.box((.88,.70,.05),(0,-2.80,zf+.165),mat='wood',col=ORANGE)
    yw=-3.66; zf=fy(yw); [m.box((.05,.18,.52),(s*.142,yw+.01,zf+.26),mat='metal',col=STEEL,taper=(1,.6)) for s in (-1,1)]; m.cyl(.085,.085,.24,(-.12,yw,zf+.44),(0,pi/2,0),n=8,mat='rope',col='#f3e2bd'); [m.cyl(.13,.13,.025,(x-.0125,yw,zf+.44),(0,pi/2,0),n=8,mat='metal',col=CORAL) for x in (-.115,.115)]; m.tube([(.18,yw,zf+.44),(.23,yw,zf+.44),(.23,yw+.10,zf+.36),(.27,yw+.10,zf+.36)],.012,5,'metal',STEEL)
    with H.on(m,.945,1.18,-1,.3,.035): H.check(m,n1,'wheelhouse'); anchor(m,.9)
    n1=len(m.v)
    # working deck: crates of ice, net drum at the stern, buoys, bucket
    for x,y,z,a in ((-.98,.02,0,.06),(-.96,.0,.42,-.05),(.98,.0,0,.03)):
        with m.push((x,y,ZD+z+.01),(0,0,a)): m.box((.62,.48,.02),(0,0,.03),mat='wood',col=DARK); [m.box((.62,.03,.12),(0,s*.235,.09+k*.145),mat='wood',col=sh('#6f9aa5' if z else '#e9b85a',m.rng.uniform(-.08,.08)),jit=.004) for s in (-1,1) for k in (0,1)]; [m.box((.03,.44,.28),(s*.30,0,.16),mat='wood',col=sh('#6f9aa5' if z else '#e9b85a',-.12)) for s in (-1,1)]; m.add([(-.285,-.22,.24),(.285,-.22,.24),(.285,.22,.25),(-.285,.22,.25)],[(0,1,2,3)],'signs',[list(ICE)])
    yN,zN=3.62,ZD+.62
    for s in (-1,1): m.box((.10,.16,.74),(s*.86,yN,ZD+.36),mat='metal',col=TEAL,taper=(1,.6)); m.cyl(.44,.44,.035,(s*.74-.017,yN,zN),(0,pi/2,0),n=10,mat='metal',col=CORAL); m.cyl(.07,.07,.18,(s*.86-.09,yN,zN),(0,pi/2,0),n=6,mat='metal',col=STEEL)
    nb=len(m.f); m.cyl(0,0,0,(-.72,yN,zN),(0,pi/2,0),n=10,vs=[(0,.30),(.16,.36),(.42,.33),(.72,.37),(1.02,.33),(1.28,.36),(1.44,.30)],mat='signs',col='#ffffff',sm=.35,caps=(0,0),uv=lambda p,n,i:(.25+.002+.121*((math.atan2(p.y,p.x)/pi*2)%1.0),.25+.004+.24*(p.z/1.44)))
    for k in range(6): a=.5+k*.42; m.icosphere(.055,(-.55+k*.22,yN+.35*math.cos(a+.6),zN+.35*math.sin(a+.6)),0,'cloth',(ORANGE,CREAM)[k%2],.6,jit=0)
    with m.push((1.12,3.0,ZD),(0,0,.3)): bucket(m,CORAL,.15)
    with m.push((-1.16,2.95,ZD),scale=.8): coil(m,.24,2)
    holder(m,(-1.02,4.10,.80)); m.box((.12,.14,.04),(-1.02,4.27,.98),mat='wood',col=BROWN); H.check(m,n1,'cutter'); m.cyl(.022,.018,1.3,(1.02,4.26,1.0),n=6,mat='metal',col=STEEL)
    with m.push((1.02,4.26,2.52)): lantern(m,.95)
    f=round(ZD+.005,3); spec=dict(L=9,W=3.1,hull=H.plan(),seat=[0,round(fl,3),1.355],yaw=0,sit=0,stand=[0,f,-1.9],guests=[[.95,f,-.95,0,0],[-.95,f,-1.05,0,0],[1.0,f,-2.35,0,0],[-1.0,f,-2.30,0,0],[0,round(fy(-3.28),3),3.28,0,0]],wheel=[0,round(fl+1.02,3),1.80,.45],holder=[-1.02,.80,-4.10])
    return m,None,H,spec
# ------------------------------------------------------------------ 4. motor yacht
def aurora():
    """'Aurora', 13.5 x 4.0 m, long-range motor yacht of the thirties"""
    m=Mesh(random.Random(41)); mid=[(1,1),(1,.86),(.998,.80),(.985,.40),(.955,.10),(.945,.01),(.84,-.45),(.36,-.88),(0,-1)]; bow=[(1,1),(.94,.89),(.91,.84),(.62,.45),(.42,.085),(.36,.01),(.18,-.45),(.05,-.86),(0,-1)]; stn=[(1,1),(.985,.86),(.97,.80),(.88,.42),(.74,.10),(.66,.01),(.36,-.45),(.12,-.88),(0,-1)]
    H=Hull(13.5,[(0,1.30),(.12,1.66),(.30,1.94),(.50,2.0),(.70,1.76),(.87,1.05),(1,.05)],[(0,1.38),(.25,1.24),(.45,1.24),(.68,1.48),(.86,1.84),(1,2.20)],[(0,-.30),(.15,-.85),(.5,-1.1),(.8,-1.0),(1,-.6)],[0,.07,.16,.27,.40,.53,.65,.76,.86,.94,1],mid,bow,stn,wl=.02,rake=(1.35,.75))
    H.skin(m,[MAHO,CORAL,CREAM,sh(CREAM,-.03),CORAL,TEAL,sh(TEAL,-.12),sh(TEAL,-.2)]); ZD=.82; DZ=lambda t:ZD+.62*sstep(.66,1,t); fy=lambda y:DZ(H.ty(y))
    H.lining(m,range(4),.06,'#e6cfa6',floor=fy); H.deck(m,DZ,.004,.99,'#d8ae78',.025,.95,yin=.03); VAR='#b9693d'
    for M in both(m):
        with M:
            bar(m,[p+V((-.03,0,.022)) for p in H.line()],.16,.055,sh(VAR,-.12)); bar(m,H.line(z=lambda t:crv(H.h,t)*.845,d=.022),.045,.05,VAR)
            for t in (.03,.10,.17,.24,.31,.38,.46,.54,.62,.70,.78,.86): a=H.inz(t,crv(H.h,t)-.03,.085); b=H.inz(t,DZ(t)+.01,.085); bar(m,[a,b],.05,.045,'#cda877',caps=(1,0),up=(0,1,0))
            # rail around the ship on turned posts
            hr=.50; ts=[.005,.07,.14,.21,.28,.35,.42,.49,.56,.63,.70,.77,.84,.90,.95]; Q=[H.at(t,crv(H.h,t),.05) for t in ts]; bar(m,[p+V((0,0,hr)) for p in Q]+[(0,H.st[-1][0].y-.02,crv(H.h,1)+hr-.02)],.075,.035,VAR); m.tube([p+V((0,0,hr*.52)) for p in Q]+[(.02,H.st[-1][0].y,crv(H.h,1)+hr*.5)],.010,4,'metal',BRASS,.3)
            for p in Q: m.cyl(0,0,0,tuple(p),n=6,vs=[(0,.024),(.06,.014),(hr-.10,.014),(hr-.012,.022)],mat='metal',col=CREAM,caps=(0,0))
            cleat(m,tuple(H.at(.04,crv(H.h,.04),.03)+V((0,0,.05)))); cleat(m,tuple(H.at(.80,crv(H.h,.80),.03)+V((0,0,.05))))
            bar(m,[p+V((-.004,.006,0)) for p in H.st[0][:-1]],.055,.05,sh(VAR,-.15),up=(0,1,0))
    for q in (1,-1):
        with H.on(m,.835,1.30,q,1.25,.04): sign(m,NAMES['aurora'],(0,0,0),1.30,.30,rim=BRASS)
        with H.on(m,.945,1.42,q,.3,.03): anchor(m,1)
        for t in (.57,.635,.70):
            with H.on(m,t,.86,q,.2,.012): porthole(m,(0,0,0),.10)
    p=H.st[0][0]; bar(m,[(-p.x-.02,p.y-.03,p.z+.022),(p.x+.02,p.y-.03,p.z+.022)],.16,.055,sh(VAR,-.12)); bar(m,[(-p.x+.05,p.y-.05,p.z+.52),(p.x-.05,p.y-.05,p.z+.52)],.075,.035,VAR); m.tube([(-p.x+.05,p.y-.05,p.z+.28),(p.x-.05,p.y-.05,p.z+.28)],.010,4,'metal',BRASS)
    for S in (-1,1): m.box((.10,.10,.044),(S*(p.x-.05),p.y-.045,p.z+.515),mat='wood',col=sh(VAR,-.12))
    for x in (-.66,0,.66): m.cyl(0,0,0,(x,p.y-.05,p.z),n=6,vs=[(0,.024),(.06,.014),(.40,.014),(.508,.022)],mat='metal',col=CREAM,caps=(0,0))
    s=[cl(p) for p in H.st[-1]]; bar(m,[s[0]+V((0,-.05,.10)),s[2]+V((0,-.05,0)),s[4]+V((0,-.045,0)),s[6]+V((0,-.03,0)),s[8]+V((0,0,-.05)),(0,-4.0,-1.10),(0,.5,-1.18),(0,4.4,-.98),(0,5.6,-.55)],.13,.17,sh(TEAL,-.3)); m.box((.05,.60,.80),(0,5.70,-.42),mat='metal',col=IRON,taper=(1,.8))
    for k in range(3): m.box((.12,.03,.30),(0,5.30,-.62),(0,k*2*pi/3+.3,0),mat='metal',col=BRASS)
    m.cyl(.06,.03,.16,(0,5.38,-.62),(pi/2,0,0),n=6,mat='metal',col=BRASS)
    q=H.at(0,.98); sign(m,NAMES['aurora'],(0,q.y+.03,.96),1.30,.30,(-.42,0,pi),rim=BRASS)
    n1=len(m.v)                                                              # low forward cabin
    def house(P,z0,z1,cols,lean=0,cap=None):
        """walls over the plan P (x>0 half from front to back), leaning inwards"""
        full=[V((x,y,0)) for x,y in P]+[V((-x,y,0)) for x,y in P[::-1] if x>1e-3]; n=len(full); c=sum(full,V())/n; zz=lambda v,z:z(v.y) if callable(z) else z
        for i in range(n):
            a,b=full[i],full[(i+1)%n]; o=V((b.y-a.y,-(b.x-a.x),0)); o=o if o.dot((a+b)/2-c)>0 else -o; l=(b-a).length
            q=lambda v,z,k:V((v.x+(c.x-v.x)*lean*k,v.y+(c.y-v.y)*lean*k,zz(v,z))); u0=m.rng.random(); face(m,[q(a,z0,0),q(b,z0,0),q(b,z1,1),q(a,z1,1)],o,'wood',cols,[(u0,.0),(u0+l/2.2,.0),(u0+l/2.2,(z1-(z0(a.y) if callable(z0) else z0))/1.4),(u0,(z1-(z0(a.y) if callable(z0) else z0))/1.4)])
        return full
    zc=1.72; house([(.42,-5.05),(.86,-4.55),(1.08,-3.35)],lambda y:fy(y)-.02,zc,MAHO,.03)
    def slab(P,z,h,col,edge=None,mat='wood'):
        full=[(x,y) for x,y in P]+[(-x,y) for x,y in P[::-1] if x>1e-3]; m.loft([[(x,y,z) for x,y in full],[(x,y,z+h) for x,y in full]],mat,edge or col,0,(0,0)); face(m,[(x,y,z+h) for x,y in full],(0,0,1),mat,col); face(m,[(x,y,z) for x,y in full],(0,0,-1),mat,edge or col)
    slab([(.46,-5.12),(.92,-4.58),(1.14,-3.30)],zc,.06,'#efe2c6',VAR,'cloth' if 0 else 'wood')
    m.box((.70,.62,.12),(0,-4.15,zc+.10),mat='wood',col=VAR); [glass(m,(sx*.17,-4.15,zc+.185),.24,.42,(-pi/2,0,0),PANE,MAHO,.03) for sx in (-1,1)]
    for s in (-1,1):
        for y,x in ((-4.25,.92),(-3.75,1.00)): porthole(m,(s*(x+.01),y,1.46),.105,(0,0,s*(pi/2-.18)))
    # saloon
    zr=2.24; A,B_=-3.40,1.20; house([(.72,A),(1.22,A+.55),(1.28,B_)],ZD-.02,zr,MAHO,.02); OV=[(.80,A-.16),(1.34,A+.46),(1.40,B_+.10)]; slab(OV,zr,.07,'#efe2c6',VAR)
    house([(.74,A-.015),(1.235,A+.54),(1.295,B_+.015)],ZD-.02,ZD+.12,sh(MAHO,-.3)); house([(.735,A-.012),(1.225,A+.545),(1.29,B_+.012)],zr-.13,zr,CREAM)
    for s in (-1,1):
        for k,y in enumerate((-2.35,-1.62,-.89,-.16)): glass(m,(s*(1.262+.004*k),y,1.66),.50,.50,(0,-s*.0,s*pi/2),CURT,CREAM,.045)
        with m.push((s*1.292,.70,0),(0,0,s*pi/2)): m.box((.66,.03,1.24),(0,0,ZD+.66),mat='wood',col=sh(MAHO,.18)); glass(m,(0,-.02,1.74),.34,.34,(0,0,0),PANE,BRASS,.03); m.icosphere(.03,(.25,-.04,1.36),0,'metal',BRASS,jit=0); m.box((.74,.02,1.30),(0,.01,ZD+.67),mat='wood',col=CREAM)
        glass(m,(s*.985,A+.262,1.66),.42,.46,(0,0,s*.835),CURT,CREAM,.04)
    glass(m,(-.34,A-.005,1.66),.50,.46,(0,0,0),CURT,CREAM,.04); glass(m,(.34,A-.005,1.66),.50,.46,(0,0,0),CURT,CREAM,.04)
    # aft wall: door in the middle right, windows over the bench
    glass(m,(-.75,B_+.012,1.72),.62,.42,(0,0,pi),CURT,CREAM,.04); glass(m,(.05,B_+.012,1.72),.62,.42,(0,0,pi),CURT,CREAM,.04)
    H.check(m,n1,'aurora')                                                   # bridge on the saloon roof
    fl=zr+.075; BR=[(.52,-3.02),(1.02,-2.62),(1.08,-1.00)]
    def rampart(P,z0,z1,col,t=.05):
        full=[(-x,y) for x,y in P[::-1]]+[(x,y) for x,y in P]
        for (a,b),(c,d) in zip(full,full[1:]): l=math.hypot(c-a,d-b); m.box((l+.03,t,z1-z0),((a+c)/2,(b+d)/2,(z0+z1)/2),(0,0,math.atan2(d-b,c-a)),mat='wood',col=col)
        for x,y in full: m.box((t*1.5,t*1.5,z1-z0+.02),(x,y,(z0+z1)/2),mat='wood',col=sh(col,-.2))
        bar(m,[(x,y,z1+.02) for x,y in full],.10,.045,VAR)
    m.box((2.10,1.98,.03),(0,-1.98,fl-.010),mat='wood',col='#d8ae78'); rampart(BR,zr+.05,fl+.92,MAHO); rampart([(x*1.012,y*1.004) for x,y in BR[:2]]+[(1.095,-1.0)],fl+.66,fl+.80,CREAM,.052)
    for (a,b),(c,d),r in (((-.52,-3.02),(.52,-3.02),0),((-1.02,-2.62),(-.52,-3.02),-1),((.52,-3.02),(1.02,-2.62),1)):                                                    # low wind screen
        l=math.hypot(c-a,d-b); w=math.atan2(d-b,c-a)
        with m.push(((a+c)/2,(b+d)/2,fl+.96),(0,0,w)):
            with m.push(rot=(-.42,0,0)): m.add([(-l/2+.02,0,0),(l/2-.02,0,0),(l/2-.05,0,.26),(-l/2+.05,0,.26)],[(0,1,2,3)],'window',[list(PANE)]); bar(m,[(-l/2,0,.27),(l/2,0,.27)],.03,.03,BRASS,'metal'); [bar(m,[(s*(l/2-.01),0,0),(s*(l/2-.04),0,.28)],.03,.03,BRASS,'metal',up=(0,1,0)) for s in (-1,1)]
    helmpost(m,fl,-2.24,.28)
    for s,c in ((-1,'#7fcf8a'),(1,'#ff8a6a')): m.box((.16,.24,.20),(s*1.18,-1.75,fl+.72),mat='metal',col=STEEL); m.box((.05,.15,.12),(s*1.27,-1.75,fl+.72),mat='lampglass',col=c)
    # rail round the after part of the roof
    RR=[(1.22,-.92),(1.24,.10),(1.26,1.12)]
    for s in (-1,1):
        bar(m,[(s*x,y,zr+.07+.62) for x,y in RR],.06,.032,VAR); m.tube([(s*x,y,zr+.07+.34) for x,y in RR],.009,4,'metal',BRASS); stanchions(m,[(s*x,y,zr+.07) for x,y in RR+[(1.23,-.4),(1.25,.62)]],.62)
        with m.push((s*1.31,.20,zr+.42),(0,0,s*pi/2)): lifebuoy(m,.22,.055)
    bar(m,[(-1.26,1.12,zr+.69),(.62,1.12,zr+.69)],.06,.032,VAR); stanchions(m,[(-.55,1.12,zr+.07),(.05,1.12,zr+.07),(.62,1.12,zr+.07)],.62); m.tube([(-1.26,1.12,zr+.41),(.62,1.12,zr+.41)],.009,4,'metal',BRASS)
    # funnel and ventilators
    F=lambda a,z,r,q:[(r*math.cos(t),.18+a+q*math.sin(t),z) for t in [pi/8+i*pi/4 for i in range(8)]]; z0=zr+.06
    for za,zb,c in ((0,.50,CREAM),(.50,.86,CORAL),(.86,1.0,CREAM),(1.0,1.18,'#3f5a66')):
        k=lambda z:F(z*.16,z0+z,.36-.02*z,.56-.03*z); m.loft([k(za),k(zb)],'plaster',c,.55,(0,0))
    m.loft([F(.189,z0+1.18,.36,.55),F(.194,z0+1.21,.36,.55),F(.194,z0+1.21,.30,.48),F(.189,z0+.98,.30,.48)],'plaster','#33404c',.2,(0,1)); m.loft([F(-.01,z0-.01,.42,.62),F(0,z0+.05,.42,.62)],'wood',VAR,0,(0,1))
    for s in (-1,1):
        c=V((s*.78,.62,z0)); 
        for col,q in ((CREAM,0),(CORAL,.012)):
            PR=[(0,0,.085,0),(0,.42,.085,0),(-.03,.54,.095,.45),(-.12,.62,.13,1.05),(-.20,.635,.165,1.35)]; rs=[[(c.x+(r-q)*math.cos(t),c.y+dy+(r-q)*math.sin(t)*math.cos(a),c.z+z+(r-q)*math.sin(t)*math.sin(a)) for t in [i*pi/4 for i in range(8)]] for dy,z,r,a in PR]; n0=len(m.f); m.loft(rs if not q else rs[2:],'plaster',col,.5,(0,0))
            if q:
                for i in range(n0,len(m.f)): m.f[i].reverse(); m.uv[i].reverse()
    # mast on the front of the bridge
    yM=-3.12; m.cyl(0,0,0,(0,yM,zr+.05),(-.06,0,0),n=8,vs=[(0,.06),(1.6,.05),(3.05,.032),(3.12,.02)],mat='wood',col=HONEY,sm=.35); top=V((0,yM+.187,zr+3.17)); m.cyl(.05,.05,.13,tuple(top),n=6,mat='lampglass',col=GLASS); m.cyl(.07,.02,.06,(top.x,top.y,top.z+.13),n=6,mat='metal',col=STEEL); ym=yM+.125; bar(m,[(-.62,ym,zr+2.15),(.62,ym,zr+2.15)],.045,.045,BROWN)
    m.tube([(0,top.y,top.z-.05),(0,H.st[-1][0].y+.02,crv(H.h,1)+.55)],.009,4,'rope',caps=(0,0)); [m.tube([(0,top.y,top.z-.05),(s*1.30,-2.62,zr+.08)],.009,4,'rope',caps=(0,0)) for s in (-1,1)]
    for k,c in enumerate((CORAL,CREAM,ORANGE,TEAL,CREAM,CORAL,ORANGE)):                                                                                           # bunting to the bow
        a=V((0,top.y,top.z-.05)); b=V((0,H.st[-1][0].y+.02,crv(H.h,1)+.55)); u=.16+k*.11; p=a.lerp(b,u); q=a.lerp(b,u+.065); e=(p+q)/2+V((.03,0,-.26)); flag(m,[p,q,e],c)
    # sheltered seat under the awning
    zb=ZD+.02
    for y in (1.40,1.58,1.76): m.plank((-1.18,y,zb+.45),(.50,y,zb+.45),.165,.045,col=sh(VAR,m.rng.uniform(-.06,.12)),jit=.015)
    for x in (-1.10,-.34,.42): m.box((.07,.46,.40),(x,1.58,zb+.21),mat='wood',col=sh(VAR,-.25)); 
    for z in (.68,.86): m.plank((-1.18,1.285,zb+z),(.50,1.285,zb+z),.14,.035,col=sh(VAR,.05),up=(0,-1,.1),jit=.015)
    for x,c in ((-.75,CORAL),(.05,TEAL)): m.box((.60,.46,.07),(x,1.58,zb+.505),mat='cloth',col=c,taper=(.95,.92),jit=.006)
    m.cyl(.035,.045,.62,(-.34,2.50,zb),n=7,mat='metal',col=STEEL); m.cyl(.19,.16,.03,(-.34,2.50,zb),n=8,mat='metal',col=STEEL); m.cyl(.34,.34,.04,(-.34,2.50,zb+.62),n=9,mat='wood',col=VAR); m.cyl(.045,.055,.10,(-.24,2.42,zb+.66),n=7,mat='plaster',col=CREAM); m.cyl(.045,.055,.10,(-.48,2.56,zb+.66),n=7,mat='plaster',col=CORAL)
    zA,zB=3.10,2.92; yA,yB=1.18,2.92
    for s in (-1,1): m.cyl(.026,.024,zB-ZD,(s*1.42,yB-.06,ZD),n=6,mat='wood',col=VAR); m.cyl(.026,.024,zA-ZD-.02,(s*1.36,yA+.12,ZD),n=6,mat='wood',col=VAR)
    n=6; U=lambda u,v:(lerp(STRIPES[0][0],STRIPES[1][0],u),lerp(STRIPES[0][1],STRIPES[2][1],v)); X=lambda k:-1.52+3.04*k/n; Z=lambda k:.10*(1-(2*k/n-1)**2)
    for d,out in ((0,1),(-.012,-1)):
        for k in range(n): face(m,[(X(k),yA,zA+Z(k)+d),(X(k+1),yA,zA+Z(k+1)+d),(X(k+1),yB,zB+Z(k+1)+d),(X(k),yB,zB+Z(k)+d)],(0,0,out),'signs','#ffffff' if out>0 else '#e9dcc8',[U(k/n,1),U((k+1)/n,1),U((k+1)/n,0),U(k/n,0)])
    for k in range(8):
        a,b=k/8,(k+1)/8; f=lambda u:zB+.10*(1-(2*u-1)**2); x=lambda u:-1.52+3.04*u; P=[(x(a),yB,f(a)),(x(b),yB,f(b)),(x(b)-.03,yB+.012,f(b)-.15),((x(a)+x(b))/2,yB+.016,f((a+b)/2)-.20),(x(a)+.03,yB+.012,f(a)-.15)]; e=V((0,.004,0)); u=[U(a,1),U(b,1),U(b,.5),U((a+b)/2,.4),U(a,.5)]
        face(m,[V(q)+e for q in P],(0,1,0),'signs','#ffffff',u); face(m,[V(q)-e for q in P],(0,-1,0),'signs','#e9dcc8',u)
    bar(m,[(-1.48,yB-.03,zB+.0),(1.48,yB-.03,zB+.0)],.035,.035,VAR); 
    for s in (-1,1):
        with m.push((s*1.30,yB-.06,zB-.02)): lantern(m,1.05,BRASS)
    rungs(m,(.95,1.86,ZD),(.95,1.24,zr+.08),.50,6,VAR)
    for s in (-1,1): m.tube([(.95+s*.27,1.80,ZD+.62),(.95+s*.27,1.26,zr+.72),(.95+s*.27,1.12,zr+.69)],.016,5,'metal',BRASS)
    # stern: flag, lanterns, rod holder; foredeck: windlass, anchor
    y=H.st[0][0].y-.05; xF=1.02; m.cyl(.018,.012,1.55,(xF,y+.02,H.st[0][0].z+.40),(-.30,0,0),n=6,mat='wood',col=VAR); g=lambda u,v:V((xF+.05*math.sin(u*5),y+.32+u*.80+(1-v)*-.14,H.st[0][0].z+1.30+v*.52-u*.10)); cloth2(m,[[g(i/4,j/2) for j in range(3)] for i in range(5)],lambda u,v:(u*.5,v*.3),'cloth',CORAL,.004); c=g(.42,.5); 
    for s in (-1,1): m.cyl(.13,.13,.012,(c.x+s*.012-.006,c.y,c.z),(0,pi/2,0),n=9,mat='cloth',col='#ffb03c')
    for s in (-1,1): 
        px=H.at(.012,crv(H.h,.012),.08); m.cyl(.020,.016,1.05,(s*px.x,px.y,px.z+.5),n=6,mat='wood',col=VAR); m.tube([(s*px.x,px.y,px.z+1.54),(s*(px.x-.10),px.y,px.z+1.60),(s*(px.x-.18),px.y,px.z+1.54)],.010,4,'metal',BRASS)
        with m.push((s*(px.x-.18),px.y,px.z+1.55)): lantern(m,1.0,BRASS)
    holder(m,(-.92,y-.17,1.02)); m.box((.12,.16,.04),(-.92,y-.0,1.20),mat='wood',col=VAR)
    zf=fy(-5.55); m.box((.42,.30,.10),(0,-5.62,zf+.05),mat='wood',col=VAR); m.cyl(.09,.07,.24,(0,-5.62,zf+.09),n=8,mat='metal',col=BRASS); m.cyl(.11,.11,.04,(0,-5.62,zf+.33),n=8,mat='metal',col=STEEL); 
    f=ZD+.005; fl=round(fl+.005,3); spec=dict(L=13.5,W=4.0,hull=H.plan(),seat=[0,fl,1.795],yaw=0,sit=0,stand=[0,f,-5.55],guests=[[-1.10,f,-4.15,0,0],[1.10,f,-4.15,0,0],[1.05,f,-5.45,0,0],[.05,f,-1.58,3.14159,.55],[-.75,f,-1.58,3.14159,.55],[.72,fl,1.42,0,0],[0,round(fy(-5.28)+.005,3),5.25,0,0]],gstand=[None,None,None,[.35,f,-3.30],[-1.10,f,-3.30],[.72,fl,1.30],None],wheel=[0,round(fl+1.02,3),2.24,.45],holder=[-.92,1.02,round(-(y-.17),3)])
    return m,None,H,spec
# ------------------------------------------------------------------ harpoon and sea marks
def harpoon():
    """straight along +Z, origin where the hand holds it"""
    m=Mesh(random.Random(8)); m.cyl(0,0,0,n=7,vs=[(-.80,.011),(-.78,.015),(-.30,.0160),(.18,.0155),(.62,.0140)],mat='wood',col='#b98352',sm=.35)
    m.cyl(0,0,0,n=7,vs=[(-.13,.0165),(-.12,.0182),(.12,.0182),(.13,.0165)],mat='cloth',col='#8a4a30',sm=.3,caps=(1,1)); [m.cyl(.0195,.0195,.012,(0,0,z),n=7,mat='cloth',col='#e9d2a4',caps=(1,1)) for z in (-.135,.123)]
    m.cyl(0,0,0,(0,0,-.80),n=7,vs=[(-.012,.010),(0,.018),(.05,.017)],mat='metal',col=BRASS,sm=.2)
    m.cyl(0,0,0,n=7,vs=[(.56,.0175),(.575,.021),(.66,.018),(.67,.012)],mat='metal',col=BRASS,sm=.2); m.cyl(.0085,.0070,.22,(0,0,.665),n=6,mat='metal',col='#6b7482',caps=(0,0))
    # two-flued head: a flat rhombic blade with swept-back barbs
    Pf=[(0,1.05),(.030,.955),(.062,.840),(.050,.838),(.016,.892),(.0085,.862)]; full=Pf+[(-x,z) for x,z in Pf[:0:-1]]; k=len(full)
    for s in (1,-1):
        V_=[(x,0,z) for x,z in full]+[(0,s*.013,.955),(0,s*.013,.885)]; F=[(0,1,k),(1,2,4,k),(2,3,4),(4,5,k+1,k),(0,k,k-1),(k-1,k,k-4,k-2),(k-2,k-4,k-3),(k-4,k,k+1,k-5),(5,k-5,k+1)]
        F=[f for f in F]; b=len(m.f); m.add(V_,F,'metal',m.boxuv('metal'),lambda i:'#8b95a3' if i%2 else '#7a8494')
        for i in range(b,len(m.f)):
            if fnormal([m.v[q] for q in m.f[i]]).y*s<0: m.f[i].reverse(); m.uv[i].reverse()
    with m.push((0,-.030,.60),(0,0,0)): m.tube([(0,.016,.022),(0,-.004,.026),(0,-.016,.0),(0,-.004,-.026),(0,.016,-.022)],.0042,4,'metal','#6b7482',.3)
    m.tube([(0,-.036,.606),(.012,-.052,.590),(.004,-.062,.560),(-.004,-.050,.520),(0,-.030,.470),(0,-.021,.40),(0,-.0195,.335)],(.0075,.0075,.0085,.0090,.0085,.0065,.0055),5,'rope','#f6e6c2',.5)
    for z in (.34,.42,.50): m.cyl(.0205 if z<.45 else .021,.0205,.016,(0,0,z),n=7,mat='rope',col='#f6e6c2',caps=(1,1))
    return m
def channel(c1,cone):
    """harbour buoy, about 1.6 m above the water"""
    m=Mesh(random.Random(9 if cone else 10)); m.cyl(0,0,0,n=9,vs=[(-.55,.20),(-.42,.42),(-.02,.56),(.16,.58),(.30,.46)],mat='metal',col=lambda i:sh(c1,-.35) if i<9 else c1,sm=.15,caps=(1,1)); m.cyl(.60,.60,.07,(0,0,.06),n=9,mat='cloth',col='#3c424e',caps=(1,1))
    m.cyl(0,0,0,n=6,vs=[(.30,.30),(.80,.17)],mat='metal',col=CREAM,sm=0,caps=(0,0)); m.cyl(0,0,0,n=6,vs=[(.80,.17),(1.14,.09)],mat='metal',col=c1,sm=0,caps=(0,1)); m.cyl(.03,.03,.14,(0,0,1.12),n=5,mat='metal',col=STEEL)
    if cone: m.cyl(.17,.015,.34,(0,0,1.26),n=7,mat='metal',col=c1)
    else: m.cyl(.13,.13,.28,(0,0,1.26),n=8,mat='metal',col=c1); m.cyl(.14,.14,.03,(0,0,1.38),n=8,mat='metal',col=CREAM)
    ring_=lambda s:m.tube([(s*.42,.10,.24),(s*.44,.10,.36),(s*.44,-.10,.36),(s*.42,-.10,.24)],.014,4,'metal',STEEL); ring_(1); ring_(-1)
    for i in range(3): a=i*2.1+.4; m.icosphere(.07,(.50*math.cos(a),.50*math.sin(a),-.12),0,'cloth','#8fae7a',jit=.25)
    return m
def bellbuoy():
    m=Mesh(random.Random(12)); m.cyl(0,0,0,n=10,vs=[(-.9,.5),(-.55,1.05),(-.05,1.22),(.34,1.24),(.48,1.10)],mat='metal',col=lambda i:sh(ORANGE,-.4) if i<10 else ORANGE,sm=.12); m.cyl(1.27,1.27,.10,(0,0,.10),n=10,mat='cloth',col='#3c424e')
    for i in range(4):
        a=pi/4+i*pi/2; b=a+pi/2; P=lambda a,z,r:(r*math.cos(a),r*math.sin(a),z); r=lambda z:lerp(.92,.34,(z-.46)/2.0); bar(m,[P(a,.46,r(.46)),P(a,2.46,r(2.46))],.07,.07,CREAM,'metal'); 
        for z in (1.05,1.75): bar(m,[P(a,z,r(z)),P(b,z,r(z))],.045,.045,CREAM,'metal')
        bar(m,[P(a,.52,r(.52)),P(b,1.05,r(1.05))],.030,.030,STEEL,'metal')
        pass
    m.cyl(.44,.44,.06,(0,0,2.44),n=8,mat='metal',col=CORAL); m.cyl(0,0,0,(0,0,1.72),n=8,vs=[(-.46,.27),(-.40,.235),(-.16,.17),(-.04,.12),(0,.04)],mat='metal',col=BRASS,sm=.45); m.cyl(.024,.024,.10,(0,0,1.70),n=5,mat='metal',col=STEEL); m.box((1.0,.05,.05),(0,0,1.79),(0,0,pi/4),mat='metal',col=CREAM); m.icosphere(.06,(0,0,1.24),0,'metal',STEEL,jit=0); m.cyl(.012,.012,.36,(0,0,1.26),n=4,mat='metal',col=STEEL)
    for i in range(3): a=.2+i*2*pi/3; m.cyl(.012,.012,.42,(.26*math.cos(a),.26*math.sin(a),1.30),n=4,mat='metal',col=STEEL); m.icosphere(.05,(.27*math.cos(a+.0)*1.25,.27*math.sin(a)*1.25,1.36),0,'metal',CORAL,jit=0)
    m.cyl(.16,.20,.34,(0,0,2.50),n=8,mat='lampglass',col=GLASS); m.cyl(.24,.24,.05,(0,0,2.47),n=8,mat='metal',col=STEEL); m.cyl(.27,.03,.22,(0,0,2.84),n=8,mat='metal',col=CORAL); m.cyl(.015,.012,.40,(0,0,3.04),n=5,mat='metal',col=STEEL)
    return m
def skerry():
    """a few angular rocks with a tuft of grass and a small beacon"""
    m=Mesh(random.Random(14)); g=m.rng; RC='#cdbfb3'
    def block(x,y,z,r,h,n=7,tw=0,c=RC,lean=(0,0),top=.45):
        """broad facetted boulder standing on the sea bed"""
        rs=[]; ph=g.random()*6
        for zz,q in ((-1.6,1.10),(-.35,1.06),(h*.42,.86),(h*.82,.60),(h,top)):
            rs.append([(x+lean[0]*max(0,zz)+r*q*g.uniform(.86,1.12)*math.cos(ph+tw*zz+i*2*pi/n),y+lean[1]*max(0,zz)+r*q*g.uniform(.86,1.12)*math.sin(ph+tw*zz+i*2*pi/n),z+zz+(g.uniform(-.10,.10)*r if zz>-1 else 0)) for i in range(n)])
        b=len(m.f); m.loft(rs,'rock',c,.06,(0,1))
        for i in range(b,len(m.f)): m.col[i]=srgb(sh(c,g.uniform(-.10,.10)-(.22 if sum(m.v[k].z for k in m.f[i])/len(m.f[i])<.05 else 0)))
    block(0,.4,0,3.0,3.0,8,.05,lean=(.10,-.08)); block(-2.9,-.6,0,2.1,2.0,7,.1,'#c5b8b0',(-.12,0)); block(2.9,1.2,0,1.9,1.5,7,0,'#d3c6b8',(.1,.1)); block(.9,-2.6,0,1.7,1.1,7,.1,'#c8bcb4'); block(-4.9,1.4,0,1.35,.75,6,0,'#d0c3b6'); block(5.3,-.6,0,1.2,.65,6,0,'#c5b8b0'); block(-1.8,3.0,0,1.3,.95,6,0,'#d3c6b8'); block(-5.9,-1.9,0,.8,.35,6); block(3.6,3.4,0,.9,.4,6)
    m.icosphere(1.32,(-.02,.42,2.92),1,'grass','#cfe0a4',.2,(1.0,.92,.26),.10,flatbase=-.10)
    for i in range(7): a=i*.9; q=g.uniform(.5,1.05); m.push((q*math.cos(a),.42+q*math.sin(a),3.14)); tuft(m,g.uniform(.28,.42)); m.pop()
    for x,y,z,s in ((-2.9,-.7,2.02,.30),(3.0,1.35,1.5,.26)): m.push((x,y,z-.04)); tuft(m,s,'#9db860'); m.pop()
    with m.push((.55,.05,3.02)):                                             # beacon
        m.cyl(0,0,0,n=8,vs=[(-.3,.42),(.16,.40),(.20,.34)],mat='stone',col='#d8d0cc'); m.cyl(0,0,0,n=8,vs=[(.18,.27),(.52,.245)],mat='plaster',col=CREAM,caps=(0,0)); m.cyl(0,0,0,n=8,vs=[(.52,.245),(.80,.222)],mat='plaster',col=CORAL,caps=(0,0)); m.cyl(0,0,0,n=8,vs=[(.80,.222),(1.02,.205)],mat='plaster',col=CREAM,caps=(0,1)); m.cyl(.30,.30,.05,(0,0,1.02),n=8,mat='metal',col=STEEL); m.cyl(.13,.15,.26,(0,0,1.07),n=8,mat='lampglass',col=GLASS); m.cyl(.23,.03,.18,(0,0,1.33),n=8,mat='metal',col=CORAL); m.cyl(.012,.012,.2,(0,0,1.49),n=4,mat='metal',col=STEEL)
    return m
# ------------------------------------------------------------------ export
def put(m,name,loc=(0,0,0),strength=.55,dist=.6,**extra):
    a=ao(m,dist,18,strength) if strength else None
    if m.mat[0]=='lid': mats={'lid':bpy.data.materials.new('lid') if 'lid' not in bpy.data.materials else bpy.data.materials['lid']}; mats['lid'].use_nodes=True
    else: mats=images(sorted(set(m.mat)),ENV,dict(lampglass='cloth',window='signs',sail='signs'))
    o=to_object(m,name,mats,a); o.location=loc
    for k,v in extra.items(): o[k]=v
    return o
if __name__=='__main__':
    sheet(); reset(); T={}; S={}
    def P(m,name,*a,**k): T[name]=m.tris(); put(m,name,*a,**k)
    B,L,H,s=row(); S['row']=s; P(B,'row',(0,0,0),.6,.8,spec=json.dumps(s)); P(L,'row_lid',strength=0); rl=H.aty(.20,.42).x-.012
    P(oar(1),'row_oarL',(rl,.20,.50),.2,.2); P(oar(-1),'row_oarR',(-rl,.20,.50),.2,.2)
    B,L,H,s=skiff(); S['skiff']=s; P(B,'skiff',(0,0,0),.6,.9,spec=json.dumps(s)); P(L,'skiff_lid',strength=0); P(sail(),'skiff_sail',(MAST[0],MAST[1],BOOM),.18,.5); P(jib(),'skiff_jib',(0,-2.42,.86),.15,.4); P(rudder(),'skiff_rudder',(0,H.st[0][0].y+.075,.08),.3,.4)
    B,L,H,s=cutter(); S['cutter']=s; P(B,'cutter',(0,0,0),.65,1.4,spec=json.dumps(s)); w=s['wheel']; P(wheel(),'cutter_wheel',(w[0],-w[2],w[1]),.3,.2)
    B,L,H,s=aurora(); S['aurora']=s; P(B,'aurora',(0,0,0),.65,1.4,spec=json.dumps(s)); w=s['wheel']; P(wheel(),'aurora_wheel',(w[0],-w[2],w[1]),.3,.2)
    P(harpoon(),'harpoon',strength=.25,dist=.08); P(channel('#d8432a',True),'buoy_red',strength=.5,dist=.5); P(channel('#3f8f62',False),'buoy_green',strength=.5,dist=.5); P(bellbuoy(),'bellbuoy',strength=.55,dist=.8); P(skerry(),'skerry',strength=.6,dist=2.2)
    export(R+'/public/assets/fleet.glb',R+'/art/blend/fleet.blend')
    p=R+'/docs/triangle-counts.json'; o=json.load(open(p)); o.update(T); json.dump(o,open(p,'w'),indent=1); print('TRIS',T); print('SPEC',json.dumps(S)); print('MB',os.path.getsize(R+'/public/assets/fleet.glb')/1e6)
