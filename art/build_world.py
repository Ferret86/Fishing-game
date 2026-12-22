"""Tangerine Bay: terrain, quay, pier, houses, lighthouse and all dressing, placed by hand.
Blender: X right, Y inland, Z up. Pier runs from the quay (y=0) out to sea (y<0). glTF: x=x, y=z, z=-y"""
import sys, os, math, json, random, time
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/art/lib')
from props import *
import numpy as np
T0=time.time(); m=Mesh(random.Random(21)); wk=Mesh(); COL=[]; LAMPS=[]; r=m.rng
def boxc(x,y,hx,hy,rot=0,top=9): COL.append([round(v,2) for v in ('b',x,y,hx,hy,rot,top)[1:]])
def circ(x,y,q,top=9): COL.append([round(v,2) for v in (x,y,q,0,0,top)])
def noise(x,y): return .5*math.sin(x*.31+1.3)*math.cos(y*.27)+.3*math.sin(x*.13-y*.21+2)+.2*math.sin(x*.7+y*.53)
# ------------------------------------------------------------------ ground
def H(x,y):
    n=noise(x,y)
    sea=-2.0-1.9*sstep(-2,-26,y)-2.5*sstep(-24,-60,y)+n*.35
    shore=2.5-((x+27)/11)**2*3.4 if x<-15 else 1.5
    d=y-shore
    beach=d*.17+.05*n if x<-14 else -9
    beach=min(beach,1.35+.25*n) if x<-14 else beach
    hd=math.exp(-((((x-30)/10.5)**2+((y+1)/13)**2)**1.6)); head=-3.2+7.4*min(1,hd*1.35)+n*.4*hd
    land=1.22 if y>1.2 and abs(x)<16.5 else -9
    if y>0 and x>=16.5: land=lerp(1.22,3.1,sstep(16.5,24,x))+n*.2
    hill=1.22+12.5*sstep(10,46,y)**1.15+2.6*sstep(14,40,abs(x))*sstep(6,24,y)+n*.7*sstep(12,26,y) if y>4 else -9
    if x<-14: hill=min(hill,max(beach,1.2+(d-8)*.33)) if d>5 else -9
    h=max(sea,beach,head,land,hill)
    # town terraces
    if abs(x)<19 and 0<y<14.2: h=lerp(1.22,h,sstep(15.5,19,abs(x)))
    if abs(x)<21 and 14.2<=y<23.5: h=lerp(3.72,h,max(sstep(17,21,abs(x)),sstep(21.8,23.5,y)))
    # footpath to the lighthouse
    if 14<x<32 and -9<y<9:
        px=[(15,5.5),(20,5),(25,1),(29,-4.5)]
        q=min(segd((x,y),a,b) for a,b in zip(px,px[1:])); h=lerp(h,lerp(1.24,4.15,sstep(15,27,x)),1-sstep(1.1,2.6,q))
    if (x-30)**2+(y+6)**2<5.2**2: h=lerp(4.15,h,sstep(3.6,5.2,math.hypot(x-30,y+6)))
    return h
def segd(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy))); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
def ground():
    xs=np.arange(-62,62.1,1.35); ys=np.arange(-46,64.1,1.35); g=random.Random(5); vs=[]; idx={}
    for j,y in enumerate(ys):
        for i,x in enumerate(xs):
            jx,jy=(g.uniform(-.32,.32),g.uniform(-.32,.32)) if abs(x)>19 or y>24 or y<-3 else (0,0); X,Y=x+jx,y+jy; idx[i,j]=len(vs); vs.append((X,Y,H(X,Y)))
    fs=[];col=[];mat={k:([],[]) for k in ('grass','sand','rock','cobble')}
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            a,b,c,d=idx[i,j],idx[i+1,j],idx[i+1,j+1],idx[i,j+1]
            for t in (((a,b,c),(a,c,d)) if (i+j)%2 else ((a,b,d),(b,c,d))):
                P=[V(vs[k]) for k in t]; n=fnormal(P); c_=sum(P,V())/3
                if -15<c_.x<15 and .6<c_.y<13.6: continue
                if n.z<.72 and c_.z>-1.5: M,cc='rock',shadec('#d6cabd',g.uniform(-.10,.10))
                elif c_.z<1.05 and c_.x<14 or c_.z<-.4: M,cc='sand',shadec('#ffffff',g.uniform(-.06,0)) if c_.z>-.2 else '#b8c4b0'
                elif 14<c_.x<33 and c_.z<4.6 and min(segd(c_,p,q) for p,q in zip([(14,5.5),(20,5),(25,1),(29,-4.5)],[(20,5),(25,1),(29,-4.5),(30,-6)]))<1.35: M,cc='sand','#e8d6b8'
                else: M,cc='grass',shadec('#ffffff',g.uniform(-.09,.02)) if c_.z<9 else shadec('#e6f0c8',g.uniform(-.12,.0))
                mat[M][0].append(t); mat[M][1].append(cc)
    for M,(F,C) in mat.items():
        if F: m.add(vs,F,M,lambda p,n,i,s=TEXSCALE[M]:(p.x*s,p.y*s+p.z*s*.5),lambda i,C=C:C[i],.45 if M!='rock' else .1)
    wk.add(vs,[f for M,(F,_) in mat.items() for f in F],'x')
# ------------------------------------------------------------------ quay
def slab(x0,x1,y0,y1,z,mat='cobble',col='#ffffff',step=1.6,jit=.012):
    nx,ny=max(1,round((x1-x0)/step)),max(1,round((y1-y0)/step)); vs=[(lerp(x0,x1,i/nx),lerp(y0,y1,j/ny),z+(r.uniform(-jit,jit) if 0<i<nx and 0<j<ny else 0)) for j in range(ny+1) for i in range(nx+1)]
    fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; s=TEXSCALE[mat]
    m.add(vs,fs,mat,lambda p,n,i:(p.x*s,p.y*s),lambda i:shadec('#ffffff',r.uniform(-.05,0)) if col=='#ffffff' else col,.5)
def wall(a,b,z0,z1,t=.4,col='#ffffff',mat='stone',cap=True,step=1.6):
    a,b=V((*a,0)),V((*b,0)); d=b-a; L=d.length; n=max(1,round(L/step)); d/=L; sd=V((-d.y,d.x,0)); k=max(1,round((z1-z0)/1.2)); s=TEXSCALE[mat]
    for side in (-1,1):
        vs=[a+d*L*i/n+sd*side*t/2*(1.0 if j else 1.12)+V((0,0,lerp(z0,z1,j/k)))+sd*r.uniform(-.015,.015) for j in range(k+1) for i in range(n+1)]
        fs=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(k) for i in range(n)]
        if side>0: fs=[f[::-1] for f in fs]
        m.add(vs,fs,mat,lambda p,nn,i:((p-a).dot(d)*s,p.z*s),col,.2)
    for e,q in ((a,-1),(b,1)):
        v=[e+sd*-t/2+V((0,0,z0)),e+sd*t/2+V((0,0,z0)),e+sd*t/2+V((0,0,z1)),e-sd*t/2+V((0,0,z1))]; m.add(v,[(0,1,2,3) if q>0 else (3,2,1,0)],mat,lambda p,nn,i:((p-e).dot(sd)*s,p.z*s),col)
    if cap:
        x=0
        while x<L-.05:
            w=min(r.uniform(.55,.95),L-x); 
            if L-x-w<.3: w=L-x
            c=a+d*(x+w/2); m.box((w*.97,t*1.25,.14),(c.x,c.y,z1+.06),(0,r.uniform(-.012,.012),math.atan2(d.y,d.x)),mat='stone',col=shadec('#f3e6d2',r.uniform(-.12,.05)),jit=.012,uv=lambda p,nn,i,o=r.random():(p.x*.1+o,p.y*.12+p.z*.1+.06)); x+=w
def quay():
    slab(-15.2,15.2,.35,13.8,1.25); wk.add([(-15.6,-.1,1.25),(15.6,-.1,1.25),(15.6,14,1.25),(-15.6,14,1.25)],[(0,1,2,3)],'x')
    wall((-15.4,.15),(15.4,.15),-2.4,1.22,.5,cap=False); wall((-15.3,0),(-15.3,6),-1,1.22,.5,cap=False)
    x=-15.4
    while x<15.4: # big kerb stones
        w=r.uniform(.8,1.3); w=min(w,15.4-x); m.box((w*.97,.62,.24),(x+w/2,.12,1.18),(0,r.uniform(-.01,.01),r.uniform(-.01,.01)),mat='stone',col=shadec('#f6ead8',r.uniform(-.14,.04)),jit=.015,uv=lambda p,nn,i,o=r.random():(p.x*.09+o,p.y*.12+p.z*.12+.06)); x+=w
    for x in (-11,-6,6.5,11.5): # bollards
        m.cyl(0,0,0,(x,.45,1.25),n=8,vs=[(0,.17),(.08,.17),(.12,.12),(.34,.11),(.40,.19),(.50,.17),(.53,.10)],mat='metal',col='#474e5c',sm=.3); circ(x,.45,.2)
    # retaining wall + stairs to the upper terrace
    wall((-19,14.1),(-1.5,14.1),.9,3.95,.5); wall((1.5,14.1),(19,14.1),.9,3.95,.5); boxc(-10.2,14.1,8.8,.35,0,4.2); boxc(10.2,14.1,8.8,.35,0,4.2)
    slab(-17,17,14.3,21.5,3.76); wk.add([(-18,13.95,3.76),(18,13.95,3.76),(18,22,3.76),(-18,22,3.76)],[(0,1,2,3)],'x')
    n=13
    for i in range(n):
        z=1.25+(i+1)*(3.76-1.25)/n; y=14.1-(n-1-i)*.27; m.box((3.0,.30,z-1.15),(0,y,1.15+(z-1.15)/2),mat='stone',col=shadec('#efe2cf',r.uniform(-.1,.05)),jit=.008,uv=lambda p,nn,i,o=r.random():(p.x*.2+o,p.y*.2+p.z*.2+.05))
    wk.add([(-1.5,10.7,1.2),(1.5,10.7,1.2),(1.5,14.2,3.76),(-1.5,14.2,3.76)],[(0,1,2,3)],'x')
    for s in (-1,1):
        wall((s*1.62,10.7),(s*1.62,14.0),1.2,1.55,.24,cap=False)
        for i in range(4): t=i/3; m.cyl(.03,.03,.95,(s*1.62,10.75+t*3.2,1.5+t*2.2 if t<1 else 3.7),n=6,mat='metal',col='#3f5a5f')
        m.tube([(s*1.62,10.75,2.45),(s*1.62,13.95,4.65)],.03,6,'metal','#3f5a5f'); boxc(s*1.62,12.4,.12,1.7,0,4)
    for x,c in ((-1.95,'#e36a4e'),(1.95,'#f0b84a')):
        with m.push((x,10.6,1.25)): flowerpot(m,c,1.4)
        circ(x,10.6,.3)
# ------------------------------------------------------------------ pier
PL=25.0
def pier():
    y=.2; hw=1.35
    def deck(x0,x1,y0,y1):
        y=y0
        while y>y1:
            w=r.uniform(.21,.29); o=r.uniform(-.07,.07); m.plank((x0+o,y-w/2,1.17+r.uniform(-.012,.012)),(x1+o+r.uniform(-.05,.05),y-w/2,1.17+r.uniform(-.012,.012)),w-.022,.07,col=shadec('#c39a70',r.uniform(-.18,.16)),jit=.05)
            if r.random()<.5:
                for x in (x0+.25,x1-.25): m.cyl(.014,.014,.006,(x,y-w/2,1.205),n=5,mat='metal',col='#5a5560',caps=(0,1))
            y-=w
    deck(-hw,hw,-.15,-PL+4); deck(-3.4,3.4,-PL+4,-PL)
    wk.add([(-hw-.05,.3,1.21),(-hw-.05,-PL+4,1.21),(hw+.05,-PL+4,1.21),(hw+.05,.3,1.21)],[(0,1,2,3)],'x'); wk.add([(-3.45,-PL+4,1.21),(-3.45,-PL,1.21),(3.45,-PL,1.21),(3.45,-PL+4,1.21)],[(0,1,2,3)],'x')
    for x in (-hw+.15,0,hw-.15): m.plank((x,.1,1.04),(x,-PL+.1,1.04),.16,.18,col=DARK)
    for x in (-3.1,3.1): m.plank((x,-PL+4,1.04),(x,-PL+.1,1.04),.16,.18,col=DARK)
    def post(x,y,top,rr=.15,rope=False):
        n=7; ph=r.random(); lean=(r.uniform(-.05,.05),r.uniform(-.05,.05)); prof=[(-4.4,rr*1.08),(-.05,rr*1.05),(.32,rr*1.04),(top-.08,rr*.95),(top,rr*.80)]
        rings=[[(x+lean[0]*(z-top)*.3+q*math.cos(2*pi*(i+ph)/n),y+lean[1]*(z-top)*.3+q*math.sin(2*pi*(i+ph)/n),z+(.05*math.cos(2*pi*i/n) if z==top else 0)) for i in range(n)] for z,q in prof]
        c=shadec('#9c7855',r.uniform(-.12,.1)); m.loft(rings[1:],'wood',lambda i:shadec(c,-.38) if i<n else shadec(c,((i*37)%7-3)*.03),0,(0,1),uv=None); m.loft(rings[:2],'wood','#5d6a5c',0,(0,0))
        if rope:
            for k in range(3): m.tube([(x+(rr+.02)*math.cos(a),y+(rr+.02)*math.sin(a),top-.42+k*.05) for a in [i*pi/4 for i in range(9)]],.026,5,'rope')
        circ(x,y,rr+.03,top)
    ys=[-1.2-i*3.3 for i in range(7)]
    for i,y in enumerate(ys):
        for s in (-1,1): post(s*(hw+.12),y,(2.05 if i%2==0 else 1.5)+r.uniform(-.08,.08),rope=(i+s)%3==0)
        m.plank((-hw-.1,y+.05,.25),(hw+.1,y+.05,.88),.15,.07,col=DARK,up=(0,1,0)); m.plank((-hw-.2,y,.92),(hw+.2,y,.92),.17,.15,col=DARK)
    for x in (-3.5,3.5):
        for y in (-PL+3.8,-PL+.1): post(x,y,2.15,.17,True)
    for x in (-1.2,1.2): post(x,-PL-.05,1.45,.15)
    m.plank((-3.5,-PL+.1,.92),(3.5,-PL+.1,.92),.17,.15,col=DARK); m.plank((-3.5,-PL+3.8,.92),(3.5,-PL+3.8,.92),.17,.15,col=DARK)
    # rope rail on the left side, drooping between posts
    tall=[y for i,y in enumerate(ys) if i%2==0]
    for a,b in zip(tall,tall[1:]):
        for s in (-1,1): m.tube([(s*(hw+.12)*1.0,lerp(a,b,t),1.86-.30*math.sin(pi*t)) for t in [i/8 for i in range(9)]],.024,5,'rope')
    boxc(-hw-.12,-11,.05,9.9,0,1.9); boxc(hw+.12,-3.5,.05,3.2,0,1.9); boxc(hw+.12,-17.4,.05,3.4,0,1.9)
    # ladder down to the boat
    for s in (-.22,.22): m.plank((hw+.2,-10.6+s,-.9),(hw+.16,-10.6+s,1.9),.07,.05,col=PALE,up=(1,0,0))
    for i in range(7): m.plank((hw+.2,-10.85,-.5+i*.33),(hw+.2,-10.35,-.5+i*.33),.05,.04,col=PALE)
    # dressing
    for x,y,rot in ((-1.75,-1.9,0),(3.25,-PL+3.2,pi),(-3.25,-PL+.7,0)):
        with m.push((x,y,1.2),(0,0,rot)): p=lamp(m,3.0)
        LAMPS.append((x+p[0]*math.cos(rot),y+p[0]*math.sin(rot),1.2+p[2])); circ(x,y,.14)
    def at(x,y,f,rot=0,z=1.21,s=1,q=None): 
        with m.push((x,y,z),(0,0,rot),s): f(m)
        if q: circ(x,y,q)
    at(-2.75,-PL+3.1,lambda m:crate(m,.7,'#b98a5e'),.2,q=.5); at(-2.7,-PL+3.05,lambda m:crate(m,.5,'#7f9fa3'),.55,1.21+.56); at(-2.65,-PL+2.2,lambda m:barrel(m,.28,.74,'#b0764c'),q=.32); at(-1.95,-PL+3.35,lambda m:pot(m,1.1),.3,q=.4); at(-2.0,-PL+3.3,lambda m:pot(m,1),-.2,1.62)
    at(2.7,-PL+1.3,bucket,q=.2); at(2.35,-PL+1.0,lambda m:coil(m,.24)); at(2.95,-PL+2.2,lambda m:bench(m,'#3f8791'),-pi/2,q=.5); boxc(2.95,-PL+2.2,.3,.8)
    at(1.02,-6.6,lambda m:barrel(m,.27,.72,'#a8744c'),q=.3); at(1.0,-7.25,lambda m:crate(m,.5,'#c98f58'),.15,q=.34); at(.98,-13.6,lambda m:pot(m,1),pi/2,q=.36); at(-1.0,-16,lambda m:crate(m,.55,'#cf7a4a'),-.1,q=.38); at(-1.02,-16.05,lambda m:coil(m,.2,2),0,1.21+.46); at(-1.05,-8.9,bucket,q=.2)
    for i,(x,y) in enumerate(((-1.62,-4.6),(-1.62,-7.7),(1.63,-20.4),(-3.72,-PL+3.75))):
        with m.push((x,y,.95+.25*(i%2)),(.1,0,0)): buoy(m,*[('#e4552f','#f6ead2'),('#f0b43c','#3f7f8d'),('#3f8791','#f6ead2'),('#e4552f','#f0c04a')][i])
    # tangerine bay arch sign at the quay end
    for s in (-1,1): m.cyl(.09,.075,3.1,(s*1.75,.95,1.25),n=7,col='#8d6a4c'); circ(s*1.75,.95,.13)
    m.box((3.9,.10,.74),(0,.95,3.95),(0,.012,0),col='#b98a5e',jit=.02); fq(m,0,.885,3.64,3.6,.62,cell(0,3,2,.5)); m.push((0,.95,0),(0,0,pi)); fq(m,0,-.065,3.64,3.6,.62,cell(0,3,2,.5)); m.pop()
    m.icosphere(.17,(0,.95,4.43),1,'cloth','#f08a2c',.6,(1,1,.9),.03); m.icosphere(.07,(.08,.95,4.60),0,'leaf','#7fa04e',.2,(1.5,.6,.4))
# ------------------------------------------------------------------ houses
def win(x,y,z,w=.8,h=.95,shut=None,box=None,curt=0,sill=True):
    m.box((w+.10,.08,h+.10),(x,y-.02,z+h/2),mat='wood',col='#f3e8d4',jit=.006); 
    fq(m,x,y-.066,z,w,h,cell(1 if curt else 0,0),'window')
    if sill: m.box((w+.26,.18,.07),(x,y-.09,z-.07),mat='wood',col='#f3e8d4',jit=.006)
    if shut:
        for s in (-1,1):
            X=x+s*(w/2+.05+w*.24); a=r.uniform(-.05,.05)
            for k in (-1,0,1): m.box((w*.15,.045,h*1.02),(X+k*w*.155,y-.05,z+h/2),(0,a*.3,0),mat='wood',col=shadec(shut,r.uniform(-.10,.08)),uv=lambda p,n,i,o=r.randrange(8):(p.z*.45+o*.13,(o+.5+p.x*2)/8))
            for q in (.18,.82): m.box((w*.46,.02,.07),(X,y-.082,z+h*q),mat='wood',col=shadec(shut,-.2))
    if box:
        with m.push((x,y-.04,z-.16)): flowerbox(m,w+.2,box)
def door(x,y,z,col,w=.95,h=2.05,glass=1,steps=1):
    m.box((w+.22,.12,h+.12),(x,y-.02,z+h/2+.05),mat='wood',col='#f3e8d4',jit=.006); fq(m,x,y-.09,z+.02,w,h,cell(2 if glass else 3,0,1,2),col=col)
    for i in range(steps): m.box((w+.5-i*.2,.45,.14),(x,y-.32+i*.1,z-.07-(steps-1-i)*.13),mat='stone',col='#efe2cf',jit=.01)
def gable(w,d,z,rise,col,over=.35,axis='x',sag=.07,tz=None):
    """tiled roof with a hand-made wobble: sagging ridge, uneven eaves"""
    nx,ny=max(3,round(w/1.0)),4; L=w+2*over; s=TEXSCALE['roof']; hw=d/2+over*.9; rz=lambda t:rise*(1-sag*math.sin(pi*t))
    G={}
    for side in (-1,1):
        P=[]
        for j in range(ny+1):
            for i in range(nx+1):
                t=i/nx; q=j/ny; k=r.uniform(-.035,.035); x=-L/2+L*t+(r.uniform(-.05,.05) if i in (0,nx) else 0); P.append((x,side*hw*q,z+rz(t)-(rise+over*.55)*q*(1+.0)+(.05*math.sin(q*pi))*-1+k*(1 if j<ny else 1.4)+.10))
        sl=math.hypot(hw,rise+over*.55); uv=lambda p,n,i,sl=sl:(p.x*s,-(abs(p.y)/hw)*sl*s)
        F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; F=[f[::-1] for f in F] if side<0 else F
        if fnormal([V(P[k]) for k in F[0]]).z<0: F=[f[::-1] for f in F]
        m.add(P,F,'roof',uv,lambda i:shadec(col,((i*53)%9-4)*.022),.12)
        Q=[(x,y,zz-.13) for x,y,zz in P]; m.add(Q,[f[::-1] for f in F],'wood',m.boxuv('wood'),'#9a7a5e')
        e=[(ny)*(nx+1)+i for i in range(nx+1)]; E=[P[k] for k in e]+[Q[k] for k in e]; fe=[(i,i+1,nx+2+i,nx+1+i) for i in range(nx)]
        if fnormal([V(E[k]) for k in fe[0]]).y*side<0: fe=[f[::-1] for f in fe]
        m.add(E,fe,'wood',m.boxuv('wood'),shadec(col,-.35))
        for i in (0,nx): # barge boards
            for j in range(ny): a,b=P[j*(nx+1)+i],P[(j+1)*(nx+1)+i]; o=.03 if i else -.03; m.plank((a[0]+o,a[1],a[2]-.09),(b[0]+o,b[1],b[2]-.09),.24,.06,col='#f3e6cf',up=(1,0,0))
        for k in range(int(L/.7)): # a few proud tiles break the eave line
            if r.random()<.45: x=-L/2+.35+k*.7; q=r.choice((.3,.55,.8)); m.box((.30,.36,.045),(x,side*hw*q,z+rise-(rise+over*.55)*q+.125),(-side*math.atan2(rise+over*.55,hw)+side*.05,0,r.uniform(-.05,.05)),mat='roof',col=shadec(col,r.choice((.12,-.14,.05))),uv=lambda p,n,i:(p.x*.3+.55,p.y*.3+.31))
    k=int(L/.38)
    for i in range(k): t=(i+.5)/k; m.box((.40,.26,.12),(-L/2+L*t,0,z+rz(t)+.13+r.uniform(-.012,.012)),(0,r.uniform(-.03,.03),0),mat='roof',col=shadec(col,r.uniform(-.16,.12)),taper=(1,.45),uv=lambda p,n,i:(p.x*.3+.45,p.y*.3+.43))
def house(x,y,z,w,d,h,rise,wall_,roof,rot=0,axis='x',front=None,base='#ffffff',planks=False,chim=1,trim='#f3e8d4',coll=True):
    """axis x: ridge parallel to the front. axis y: gable faces the front"""
    m.push((x,y,z),(0,0,rot)); hw,hd=w/2,d/2; M='wood' if planks else 'plaster'
    tz=.012; rings=[[(-hw*(1-tz*q),-hd*(1-tz*q),zz),(hw*(1-tz*q),-hd*(1-tz*q),zz),(hw*(1-tz*q),hd*(1-tz*q),zz),(-hw*(1-tz*q),hd*(1-tz*q),zz)] for q,zz in [(k/3,h*k/3) for k in range(4)]]
    if planks:
        n=int(h/.27)
        for k in range(4):
            W=(w,d)[k%2]; D=(d,w)[k%2]
            with m.push(rot=(0,0,k*pi/2)):
                for i in range(n): m.plank((-W/2-.02,-D/2,h*(i+.5)/n),(W/2+.02,-D/2,h*(i+.5)/n),h/n*1.08,.05,col=shadec(wall_,r.uniform(-.09,.08)),up=(0,-1,.16),ends=0,jit=.0)
    else:
        s=TEXSCALE['plaster']; o=r.random()
        for A,B in zip(rings,rings[1:]):
            for i in range(4): a,b,c,e=A[i],A[(i+1)%4],B[(i+1)%4],B[i]; m.add([a,b,c,e],[(0,1,2,3)],M,lambda p,n,i_:((p.x if abs(n.y)>.5 else p.y)*s+o,p.z*s+o),shadec(wall_,r.uniform(-.03,.03)))
    gw,gd=(w,d) if axis=='x' else (d,w); 
    with m.push(rot=(0,0,0 if axis=='x' else pi/2)):
        for s in (-1,1): # gable triangles
            tri=[(s*gw/2*.985,-gd/2*.985,h-.02),(s*gw/2*.985,gd/2*.985,h-.02),(s*gw/2*.985,0,h+rise-.02)]; m.add(tri,[(0,1,2) if s>0 else (2,1,0)],M,(lambda p,n,i:(p.y*.33+.2,p.z*.33)) if not planks else (lambda p,n,i:(p.y/2.2,p.z*.46)),wall_)
        gable(gw,gd,h,rise,roof)
    m.box((w+.10,d+.10,.42),(0,0,.20),mat='stone',col=base,jit=.012)
    for sx in (-1,1):
        for sy in (-1,1): m.box((.15,.15,h),(sx*(hw-.01),sy*(hd-.01),h/2),mat='wood',col=trim,jit=.006)
    if chim:
        cx,cy=(w*.28,d*.12) if axis=='x' else (w*.16,d*.26); m.box((.55,.55,1.5),(cx,cy,h+rise*.75),mat='stone',col='#e9cdb8',jit=.015); m.box((.68,.68,.12),(cx,cy,h+rise*.75+.78),mat='stone',col='#f3e6d2',jit=.01)
        for q in (-.13,.13): m.cyl(.09,.075,.30,(cx+q,cy,h+rise*.75+.83),n=7,mat='plaster',col='#c8744d')
        c,s=math.cos(rot),math.sin(rot); SMOKE.append((x+cx*c-cy*s,y+cx*s+cy*c,z+h+rise*.75+1.2))
    if front: front(-hd)
    m.pop()
    if coll: boxc(x,y,hw+.05,hd+.05,rot)
SMOKE=[]
def awning(x,y,z,w,dp=1.1,col='#ffffff'):
    n=8; 
    for i in range(n):
        a,b=x-w/2+w*i/n,x-w/2+w*(i+1)/n; u0=.5+(i%4)/16; c=[(a,y-dp,z-.42),(b,y-dp,z-.42),(b,y,z),(a,y,z)]; U=(.502,.7490-.0) if False else None
        cc='#e4552f' if i%2==0 else '#fff2da'; m.quad(c,'cloth',((0,0),(.15,0),(.15,.8),(0,.8)),cc,two=True); m.add([(a,y-dp,z-.42),(b,y-dp,z-.42),((a+b)/2,y-dp-.01,z-.66)],[(0,2,1),(0,1,2)],'cloth',lambda p,n,i:(p.x,p.z),cc)
    for s in (-1,1): m.tube([(x+s*(w/2-.04),y-dp+.04,z-.44),(x+s*(w/2-.04),y,z-.62)],.018,5,'metal','#5a5560')
def shop():
    def f(y):
        m.box((4.9,.12,1.0),(0,y-.06,3.35),(0,.008,0),col='#8a6446',jit=.02); fq(m,0,y-.13,2.93,4.6,.86,((.002,.502),(.498,.502),(.498,.748),(.002,.748)))
        awning(-.75,y-.02,2.82,3.3,1.25); fq(m,-.75,y-.07,1.02,2.5,1.05,cell(0,0),'window'); fq(m,-.75,y-.075,1.02,1.25,1.05,cell(1,0),'window')
        m.box((2.7,.1,1.25),(-.75,y-.015,1.54),mat='wood',col='#f3e8d4'); door(1.55,y,.2,'#4b93a0',1.0,2.05)
        # fish counter with ice
        m.box((2.9,.8,.72),(-.75,y-.62,.42),mat='wood',col='#4b93a0',jit=.01); 
        for i in range(9): m.box((.03,.02,.62),(-2.0+i*.31,y-1.03,.42),mat='wood',col='#f3e8d4')
        m.add([(-2.2,y-1.02,.80),(.7,y-1.02,.80),(.7,y-.2,1.02),(-2.2,y-.2,1.02)],[(0,1,2,3)],'props',[[(.004,.004),(.496,.004),(.496,.12),(.004,.12)]]); m.box((3.0,.05,.14),(-.75,y-1.04,.80),mat='wood',col='#f3e8d4')
        m.box((.05,.05,.7),(-1.5,y-.62,1.3),mat='wood',col='#7a5a44'); 
        with m.push((2.45,y-.35,.0),(0,0,-.1)): m.box((.9,.06,1.0),(0,-.1,.62),(-.16,0,0),mat='wood',col='#8a6446'); m.push((0,-.1,.62),(-.16,0,0)); fq(m,0,-.036,-.40,.8,.8,cell(2.0,3.5,1,.5)); m.pop()
        with m.push((2.62,y-.3,2.4)): m.icosphere(.27,(0,0,0),1,'props','#ffffff',.6,jit=0) if False else ring(.30,.09)
        win(-1.7,y,4.15,.8,.85,'#e4552f',None,1); win(1.5,y,4.15,.8,.85,'#e4552f',None,1)
    house(-5.2,9.6,1.25,6.0,4.6,5.2,2.2,'#7fb3b8','#e07a4c',0,'x',f,planks=True); boxc(-5.95,6.65,1.5,.5,0,2.2)
    with m.push((-8.55,7.2,1.25)): barrel(m,.3,.8,'#b0764c')
    with m.push((-8.5,7.2,2.02)): coil(m,.18,2)
    circ(-8.55,7.2,.34)
    for i,(x,y,s,c,ro) in enumerate(((-9.2,7.9,.65,'#cf7a4a',.1),(-9.25,7.95,.5,'#7f9fa3',.4),(-2.0,6.3,.6,'#d9a05c',.2))):
        with m.push((x,y,1.25+(.52 if i==1 else 0)),(0,0,ro)): crate(m,s,c,lid=i==2)
        circ(x,y,s*.62)
    with m.push((-2.0,6.3,1.25+.50)): cat(m)
def ring(R_,q,c1='#ffffff'):
    k=16; rs=[]
    for i in range(k+1):
        a=2*pi*i/k; rs.append([(math.cos(a)*(R_+q*math.cos(b)),q*math.sin(b),math.sin(a)*(R_+q*math.cos(b))) for b in [j*pi/3 for j in range(6)]])
    m.loft(rs,'cloth',lambda i:'#e4552f' if (i//6)%4==0 else '#fbf1de',.5,(0,0))
def houses():
    def f1(y): # tall yellow
        door(-.75,y,.2,'#3f7f8d'); win(.85,y,.95,.85,1.0,'#3f8791','#e36a4e',1); [win(s*.95,y,3.2,.75,1.0,'#3f8791','#f4d26a' if s<0 else None,s>0) for s in (-1,1)]; [win(s*.8,y,5.35,.65,.8,'#3f8791') for s in (-1,1)]; win(0,y,7.0,.5,.55)
    house(3.6,10.4,1.25,3.9,4.2,6.6,2.3,'#f3c766','#c9573c',0,'y',f1)
    def f2(y): # coral café
        door(1.3,y,.2,'#fff0d0'); win(-.7,y,.95,1.6,1.15,None,'#fff0d0',1); awning(-.7,y-.02,2.75,2.3,1.0); m.box((1.0,.06,.95),(1.35,y-.35,3.0),mat='wood',col='#8a6446'); fq(m,1.35,y-.39,2.6,.86,.82,cell(2,2)); [win(s*1.15,y,3.55,.8,1.0,'#7a9c8c','#f0b84a',s<0) for s in (-1,1)]
    house(8.35,9.8,1.25,4.6,4.3,4.7,2.0,'#ec8a6c','#7f8fae',0,'x',f2)
    def f3(y):
        door(-.8,y,.2,'#e4552f'); win(.8,y,.95,.8,1.0,'#f3e8d4','#ec8a6c',0); [win(s*.8,y,3.15,.75,.95,'#f3e8d4',None,1) for s in (-1,1)]
    house(13.0,10.6,1.25,3.8,4.0,4.4,2.1,'#5f9fa6','#d8794e',-.06,'y',f3)
    def f4(y):
        door(.9,y,.2,'#f0b84a'); win(-.85,y,.95,.9,1.0,'#fff0d0','#e36a4e',1); [win(s*.9,y,3.3,.75,1.0,'#fff0d0',None,s>0) for s in (-1,1)]
    house(-12.3,10.3,1.25,4.2,4.2,4.8,2.2,'#6f8fc0','#e39a58',.05,'y',f4)
    # upper terrace
    def g(sh,fb,dc,tw=1): return lambda y:(door(-.9*tw,y,.2,dc),win(.8*tw,y,.95,.8,1.0,sh,fb,1),win(-.95*tw,y,3.2,.75,.95,sh,None,0),win(.95*tw,y,3.2,.75,.95,sh,fb,1))
    house(-12.8,18.8,3.76,4.4,4.0,4.6,2.0,'#f0dcc0','#c9573c',.04,'x',g('#4b93a0','#e36a4e','#4b93a0')); house(-7.2,19.2,3.76,4.0,4.2,5.6,2.4,'#e79a86','#8b93b5',-.03,'y',g('#fff0d0','#fff0d0','#6d7fb0'))
    house(5.8,19.2,3.76,4.4,4.2,5.0,2.2,'#9fbf8f','#e07a4c',.03,'y',g('#fff0d0','#e36a4e','#e4552f')); house(11.4,18.9,3.76,4.6,4.0,4.4,2.1,'#f5e3b6','#6f9a9a',-.04,'x',g('#d8584a','#f0b84a','#d8584a'))
    # clock tower at the top of the stairs
    def tower(y):
        door(0,y,.2,'#8a5b45',1.0,2.1,0); win(0,y,3.6,.6,1.0,None); fc=(0,y-.05,6.4)
        m.cyl(.72,.72,.09,(0,y-.0,6.4),(pi/2,0,0),n=12,mat='wood',col='#c98f58'); m.cyl(.62,.62,.03,(0,y-.09,6.4),(pi/2,0,0),n=12,mat='plaster',col='#fff6e4')
        for i in range(12): a=i*pi/6; m.box((.05,.02,.13 if i%3 else .19),(math.sin(a)*.5,y-.13,6.4+math.cos(a)*.5),(0,a,0),mat='wood',col='#3b4258')
        m.box((.06,.025,.42),(.10,y-.145,6.55),(0,.55,0),mat='wood',col='#3b4258'); m.box((.08,.025,.30),(-.11,y-.15,6.47),(0,-1.0,0),mat='wood',col='#e4552f')
    house(-.6,23.2,3.9,2.9,2.9,8.0,3.2,'#efe2cf','#d8623e',0,'y',tower,chim=0)
    # hillside cottages (backdrop)
    for x,y,w,c,rf,ro in ((-19.5,27,4.2,'#f3c766','#c9573c',.3),(17.5,27.5,4.4,'#e79a86','#7f8fae',-.3),(-8,31,4.4,'#cfe0d6','#e07a4c',.1),(9.5,32,4.2,'#f0dcc0','#c9573c',-.12),(24,17,4.0,'#8fb7c4','#e39a58',-.35),(-27,20,4.0,'#f0dcc0','#d8623e',.35)):
        z=min(H(x+a,y+b) for a in (-2,2) for b in (-2,2)); house(x,y,z,w,3.8,3.6+(x%2)*.5,2.0,c,rf,ro,'x' if int(x)%2 else 'y',lambda yy,c=c:(door(-.8,yy,.6,'#4b93a0'),win(.8,yy,1.4,.8,.9,'#fff0d0','#e36a4e',1)))
        m.box((w+.3,4.1,1.6),(x,y,z-.45),(0,0,ro),mat='stone')
def lighthouse():
    x,y=30.4,-6.4; z=4.05; n=12; prof=[(0,2.0),(.5,1.95),(.55,1.75),(2.6,1.58),(4.8,1.40),(7.0,1.24),(9.0,1.12)]
    m.cyl(0,0,0,(x,y,z),n=n,vs=prof[:3],mat='stone',caps=(0,1)); 
    for i,(a,b) in enumerate(zip(prof[2:],prof[3:])): m.cyl(0,0,0,(x,y,z),n=n,vs=[a,b],mat='plaster',col='#e4603a' if i%2==0 else '#fbf1de',caps=(0,0),sm=.15)
    m.cyl(1.55,1.62,.18,(x,y,z+9.0),n=n,mat='stone',col='#f3e6d2'); 
    for i in range(n): a=2*pi*(i+.5)/n; m.cyl(.03,.03,.8,(x+1.5*math.cos(a),y+1.5*math.sin(a),z+9.18),n=5,mat='metal',col='#3f5a5f')
    for q in (.42,.8): m.tube([(x+1.5*math.cos(2*pi*i/n+pi/n),y+1.5*math.sin(2*pi*i/n+pi/n),z+9.18+q) for i in range(n+1)],.028,5,'metal','#3f5a5f')
    m.cyl(.85,.85,.4,(x,y,z+9.18),n=8,mat='plaster',col='#fbf1de'); m.cyl(.72,.72,1.2,(x,y,z+9.55),n=8,mat='lampglass',col='#ffeebc'); 
    for i in range(8): a=2*pi*i/8; m.cyl(.04,.04,1.25,(x+.76*math.cos(a),y+.76*math.sin(a),z+9.55),n=5,mat='metal',col='#3f5a5f')
    m.cyl(1.05,.12,1.0,(x,y,z+10.75),n=8,mat='roof',col='#e4603a'); m.icosphere(.14,(x,y,z+11.85),1,'metal','#d9a94a'); m.cyl(.015,.015,.7,(x,y,z+11.9),n=4,mat='metal',col='#4a5560')
    with m.push((x,y,z),(0,0,-.75)):
        door(0,-1.82,.35,'#3f7f8d',.9,1.9,1,2)
        for q,h in ((1.62,3.3),(1.43,5.6)): win(0,-q,h,.5,.7)
    circ(x,y,2.05); LAMPS.append((x,y,z+10.1))
    with m.push((26.8,-9.0,H(26.8,-9.0)),(0,0,.5)): bench(m,'#e4603a')
    circ(26.8,-9.0,.5)
    house(33.5,-1.2,H(33.5,-1.2)-.2,3.2,2.8,2.5,1.5,'#fbf1de','#e07a4c',-.9,'x',lambda y:(door(-.6,y,.2,'#3f7f8d',.85,1.8),win(.7,y,.95,.7,.8,'#4b93a0','#e36a4e',1)))
    # drystone walls + fence down the path
    P=[(16.4,6.9),(20.4,6.5),(25.6,2.7)]
    for a,b in zip(P,P[1:]):
        k=6
        for i in range(k): 
            t0,t1=i/k,(i+1)/k; A=[lerp(a[q],b[q],t0) for q in (0,1)]; B=[lerp(a[q],b[q],t1) for q in (0,1)]; z=min(H(*A),H(*B)); wall(A,B,z-.4,z+.55,.36,step=.8); boxc((A[0]+B[0])/2,(A[1]+B[1])/2,math.dist(A,B)/2,.25,math.atan2(B[1]-A[1],B[0]-A[0]))
# ------------------------------------------------------------------ dressing
def put(x,y,f,rot=0,s=1,z=None,q=None):
    with m.push((x,y,H(x,y) if z is None else z),(0,0,rot),s): f(m)
    if q: circ(x,y,q)
def dressing():
    Q=1.26
    for x,y,rot in ((-14.2,1.5,0),(14.0,1.5,pi),(6.2,7.0,0),(-10.2,3.9,-pi/2)):
        with m.push((x,y,Q),(0,0,rot)): p=lamp(m,3.3)
        LAMPS.append((x+p[0]*math.cos(rot),y+p[0]*math.sin(rot),Q+p[2])); circ(x,y,.15)
    for x,y,rot in ((-4.0,14.9,pi/2),(8.6,14.9,pi/2)):
        with m.push((x,y,3.76),(0,0,rot)): p=lamp(m,3.0)
        LAMPS.append((x,y+p[0],3.76+p[2])); circ(x,y,.15)
    put(-12.6,1.7,lambda m:bench(m,'#3f8791'),pi,z=Q,q=.6); put(9.2,1.7,lambda m:bench(m,'#d9643c'),pi,z=Q,q=.6)
    # café tables
    for x,y in ((6.9,5.2),(9.3,4.8)):
        with m.push((x,y,Q)):
            m.cyl(.45,.45,.05,(0,0,.72),n=9,mat='wood',col='#f3e8d4'); m.cyl(.04,.04,.72,n=6,mat='metal',col='#4a5560'); m.cyl(.24,.20,.04,n=8,mat='metal',col='#4a5560')
            m.cyl(.035,.045,.09,(.15,.1,.77),n=7,mat='plaster',col='#e4552f'); m.cyl(.08,.06,.12,(-.1,-.05,.77),n=7,mat='plaster',col='#6f9aa5'); m.icosphere(.08,(-.1,-.05,.93),0,'cloth','#f0b84a',jit=.3)
            for a in (.6,2.6,4.6):
                with m.push((.78*math.cos(a),.78*math.sin(a),0),(0,0,a+pi/2)):
                    m.box((.38,.38,.05),(0,0,.45),mat='wood',col='#e58a4c',jit=.008); m.box((.38,.04,.34),(0,-.18,.75),(.1,0,0),mat='wood',col='#e58a4c',jit=.008)
                    for u in (-.15,.15):
                        for v in (-.15,.15): m.box((.035,.035,.45),(u,v,.22),mat='wood',col='#8a6446')
        circ(x,y,.95)
    # notice board
    with m.push((-1.9,4.6,Q),(0,0,.35)):
        for s in (-.62,.62): m.box((.09,.09,1.9),(s,0,.95),mat='wood',col='#8a6446',jit=.01)
        m.box((1.35,.07,1.05),(0,0,1.35),mat='wood',col='#7a5a44',jit=.01); fq(m,0,-.045,.88,1.2,.95,cell(3,2)); m.box((1.6,.4,.07),(0,-.04,1.97),(.0,0,0),mat='wood',col='#e07a4c',jit=.02)
    boxc(-1.9,4.6,.7,.15,.35)
    # nets drying, fish cart, crates by the water
    with m.push((11.6,2.6,Q)):
        for s in (-1.1,1.1): m.box((.08,.08,1.7),(s,0,.85),mat='wood',col='#9c7855',jit=.01); m.plank((s,-.4,.05),(s,.4,.05),.09,.08,col=DARK)
        m.tube([(-1.25,0,1.68),(1.25,0,1.68)],.035,6,'wood',PALE)
        top=[(-1+i*.25,0,1.66) for i in range(9)]; bot=[(-1.05+i*.262+r.uniform(-.05,.05),-.12-.1*(i%2),.32+.22*abs(math.sin(i*.9))) for i in range(9)]
        for a,b in zip(top,bot): m.tube([a,((a[0]+b[0])/2,-.03,(a[2]+b[2])/2),b],.012,4,'rope','#c9dbd0',caps=(0,0))
        for t in (.2,.4,.6,.8,1): m.tube([tuple(lerp(a[q],b[q],t) for q in range(3)) for a,b in zip(top,bot)],.012,4,'rope','#c9dbd0',caps=(0,0))
        for i in range(0,9,2): m.icosphere(.06,bot[i],0,'cloth','#e4552f',jit=.05)
    boxc(11.6,2.6,1.2,.25)
    put(13.6,3.2,lambda m:pot(m,1.2),.2,z=Q,q=.45); put(13.55,3.25,lambda m:pot(m,1.1),-.15,z=Q+.47); put(14.2,4.0,lambda m:pot(m,1.2),1.3,z=Q,q=.45); put(4.1,2.0,lambda m:crate(m,.62,'#b98a5e'),.2,z=Q,q=.42); put(4.85,1.9,lambda m:crate(m,.62,'#cf7a4a'),-.1,z=Q,q=.42); put(4.45,1.95,lambda m:crate(m,.55,'#7f9fa3'),.3,z=Q+.5); put(5.5,2.5,lambda m:barrel(m,.3,.8),0,z=Q,q=.34)
    put(-7.6,2.2,lambda m:rowboat(m,3.0,1.2,'#e4603a','#f2e6cc'),1.3,z=Q+.12,q=1.0); boxc(-7.6,2.2,1.5,.6,-.27); m.box((.3,1.0,.18),(-8.4,2.0,Q+.06),mat='wood',col=DARK); m.box((.3,1.0,.18),(-6.8,2.4,Q+.06),mat='wood',col=DARK)
    # anchor by the arch
    with m.push((3.0,3.4,Q)): m.cyl(.7,.62,.28,n=9,mat='stone',col='#efe2cf'); m.push((0,0,1.0),(0,.18,.4)); m.box((.09,.09,1.25),mat='metal',col='#4a5463'); m.tube([(-.48,0,-.28),(-.40,0,-.52),(0,0,-.68),(.40,0,-.52),(.48,0,-.28)],[.03,.055,.07,.055,.03],6,'metal','#4a5463'); m.box((.62,.07,.07),(0,0,.45),mat='metal',col='#4a5463'); m.tube([(math.cos(a)*.12,0,.72+math.sin(a)*.12) for a in [i*pi/4 for i in range(9)]],.025,5,'metal','#4a5463'); m.pop()
    circ(3.0,3.4,.75)
    # bunting from arch to shop and across the square
    cs=['#e4552f','#f0b84a','#4b93a0','#fff0d0','#ec8a6c','#8fae5e']
    for a,b,sag in (((-1.75,.95,4.3),(-3.2,7.2,5.6),.5),((1.75,.95,4.3),(2.6,8.2,6.2),.6),((-2.2,7.25,5.8),(2.0,8.25,6.6),.7),((-8.2,7.3,5.9),(-10.5,8.2,5.7),.35),((5.5,8.3,5.6),(6.2,7.7,5.6),.1),((-10.2,17.2,8.0),(-9.2,17.2,8.2),.1),((-5.2,17.2,8.6),(3.6,17.1,8.4),1.2)):
        k=int(math.dist(a,b)/.42)+1; P=[tuple(lerp(a[q],b[q],t/k)-(sag*math.sin(pi*t/k) if q==2 else 0) for q in range(3)) for t in range(k+1)]; m.tube(P,.012,4,'rope','#ffffff',caps=(0,0))
        for i,(p,q) in enumerate(zip(P,P[1:])): A,B=V(p).lerp(V(q),.12),V(p).lerp(V(q),.88); c=(A+B)/2+V((r.uniform(-.05,.05),r.uniform(-.05,.05),-.30)); m.add([A,B,c],[(0,1,2),(2,1,0)],'flag',lambda p_,n,i_:(p_.x,p_.z),cs[i%6],0,noao=True)
    # washing line on the terrace
    for x in (-3.6,2.6): m.cyl(.04,.035,2.0,(x+(1 if x>0 else 0),16.4,3.76),n=6,col='#9c7855')
    for i in range(8): x=-3.2+i*.82; c=['#fff6e4','#e58a4c','#6f8fc0','#fff6e4','#e36a4e','#f0c96a','#fff6e4','#8fb7a4'][i]; w=.5; z=5.62-.12*math.sin(pi*(i+.5)/8); m.quad([(x-w/2,16.4,z-.62-.1*(i%3)),(x+w/2,16.42,z-.62-.1*(i%3)),(x+w/2,16.4,z),(x-w/2,16.4,z)],'flag',((0,0),(.4,0),(.4,.5),(0,.5)),c,two=True,noao=True)
    m.tube([(-3.6,16.4,5.72),(-1,16.4,5.63),(1,16.4,5.62),(3.6,16.4,5.72)],.012,4,'rope')
    # beach
    put(-21,4.2,lambda m:rowboat(m,3.4,1.3,'#4b93a0','#f7ead0'),.5,q=1.1); put(-25.5,6.0,lambda m:(m.push((0,0,.62),(pi*.97,0,0)),rowboat(m,3.0,1.2,'#f0b84a','#e4603a'),m.pop()),-.7,q=1.1)
    with m.push((-29,3.8,H(-29,3.8)),(.12,.08,0)):
        m.cyl(.03,.03,2.3,n=6,col='#f3e8d4'); k=10; top=(0,0,2.42); P=[(1.35*math.cos(2*pi*i/k),1.35*math.sin(2*pi*i/k),1.98) for i in range(k)]
        for i in range(k): a,b=P[i],P[(i+1)%k]; m.add([a,b,top],[(0,1,2)],'cloth',lambda p,n,i_:(p.x,p.y),'#e4603a' if i%2 else '#fff2da'); m.add([a,b,(0,0,2.38)],[(2,1,0)],'cloth',lambda p,n,i_:(p.x,p.y),'#c9a08a')
    circ(-29,3.8,.12); m.quad([(-31.2,2.6,H(-31.2,2.6)+.09),(-30.3,2.5,H(-30.3,2.5)+.09),(-30.1,4.4,H(-30.1,4.4)+.09),(-31.0,4.5,H(-31,4.5)+.09)],'cloth',((0,0),(.6,0),(.6,1),(0,1)),'#6f8fc0')
    # sand castle, shells, driftwood
    with m.push((-26.6,1.9,H(-26.6,1.9))): m.cyl(.42,.36,.16,n=8,mat='sand',col='#f0dcb0'); [m.cyl(.13,.10,.30,(.24*math.cos(a),.24*math.sin(a),.12),n=7,mat='sand',col='#f0dcb0') for a in (0,2.1,4.2)]; m.cyl(.006,.006,.25,(.24,0,.42),n=4,col='#8a6446'); m.add([(.24,0,.66),(.40,0,.61),(.24,0,.56)],[(0,1,2),(2,1,0)],'cloth',lambda p,n,i:(0,0),'#e4552f')
    m.tube([(-34,3.6,H(-34,3.6)+.1),(-33.2,3.9,H(-33.2,3.9)+.15),(-32.2,3.7,H(-32.2,3.7)+.1)],[.10,.13,.06],6,'wood','#cbb8a0',.1)
    # rocks: shoreline, headland, sea stacks
    g=random.Random(77)
    for x,y,s in ((-16.5,.6,.8),(-17.6,1.4,.5),(-16.2,2.2,.45),(17,-1.2,1.1),(18.6,-3,1.5),(20.4,-5.8,1.7),(20.6,-9.5,1.4),(23.5,-13.5,1.8),(28,-16,2.0),(33,-16,1.8),(37.5,-13,1.7),(16.8,1.2,.7),(16.0,-.6,.6),(-37.5,-1,1.6),(-40,-4,2.2),(-43,-8,1.7),(-36,.8,.9),(23,-11,.9),(41,-8,2.0),(39,-3,1.6)): m.push((x,y,max(H(x,y),-.5)),(0,0,g.random()*6)); rock(m,s,shadec('#d3c7bb',g.uniform(-.12,.1))); m.pop(); circ(x,y,s*.85) if H(x,y)>.2 else 0
    for x,y,s,h in ((-13,-36,2.2,3.4),(-15.4,-37.5,1.4,1.8),(19,-34,1.6,2.0),(46,-26,3,4.6),(-46,-24,2.6,3.6)): m.push((x,y,-.6),(0,0,g.random()*6)); rock(m,s,'#cdbfb3',(0,0,.2),(1,1,h/s*.7)); m.icosphere(s*.62,(0,0,h*.72),1,'grass','#eef2c8',.2,(1,1,.4),.16); m.pop(); circ(x,y,s*1.05)
    # vegetation, hand-distributed clusters
    def T(x,y,f,q=.35,z=None): put(x,y,f,g.random()*6,g.uniform(.9,1.12),(H(x,y) if z is None else z)-.1,q)
    greens=['#b4cf78','#c3d67a','#9cc074','#d3d678','#f0bd62','#b0cd8c']
    for x,y,h in ((-17.6,12.2,3.8),(17.8,11.6,3.9),(-17.5,22.5,4.6),(-3.5,24.8,4.4),(3.4,24.4,4.8),(15.6,22.8,4.4),(21,22,4.8),(-23.5,14.5,4.2),(-13.5,26.5,5),(13,28,5),(1.5,31,5.2),(-31,17,4.6),(26.5,9.5,3.6),(-3,36,5),(-20,34,5.4),(20,35,5.2)): T(x,y,lambda m:tree(m,h,g.choice(greens)))
    for i in range(70):
        x,y=g.uniform(-52,52),g.uniform(24,58); 
        if y<36 and abs(x)<14 or H(x,y)<2.5: continue
        T(x,y,(lambda m:pine(m,g.uniform(4.2,7.2),g.choice(['#8fbd80','#80b07a','#a3c784','#74a582']))) if g.random()<.72 else (lambda m:tree(m,g.uniform(3.8,5.4),g.choice(greens))),None)
    for x,y in ((35.5,-6),(36,-2),(34.5,3.5),(37,2),(31,5.5),(25,7.5),(28,9.5),(39.5,5),(-34,10),(-38,8),(-41,12),(-30,12.5)): T(x,y,lambda m:pine(m,g.uniform(3.2,5.2),g.choice(['#8fbd80','#80b07a','#a3c784'])))
    fl=['#fff0d0','#e36a4e','#f0b84a','#c98fc0',None,None]
    for x,y in ((-16.6,9.8),(16.6,9.4),(-15.6,15.6),(16.4,16),(-15.9,20.6),(2.4,22.5),(-3.4,22.6),(8.6,22.8),(-10.2,22.8),(19.5,8.4),(23,5.6),(27.5,3.2),(33.5,-4.2),(27.2,-6.9),(33.2,-9),(-19.5,9.5),(-24,9.8),(-28,9.6),(-33,8),(20.6,2.6),(24.6,-2.2)): z=3.76 if 14.5<y<21.6 and abs(x)<17 else None; T(x,y,lambda m:bush(m,g.uniform(.5,.85),g.choice(greens),g.choice(fl)),.55,z)
    for i in range(420):
        x,y=g.uniform(-46,42),g.uniform(-13,30); h=H(x,y)
        if h<1.45 or (abs(x)<17.5 and y<24) or segd((x,y),(15,5.5),(25,1))<1.6 or segd((x,y),(25,1),(29,-4.5))<1.6: continue
        T(x,y,(lambda m:tuft(m,g.uniform(.25,.5),g.choice(['#a7bf62','#c3cb74','#8fae55']))) if g.random()<.66 else (lambda m:flower(m,g.choice(fl[:4]),g.uniform(.25,.42))),None)
    for x,c in ((-10.6,'#e36a4e'),(-14.6,'#fff0d0'),(5.95,'#c98fc0'),(11.0,'#f0b84a'),(14.7,'#e36a4e'),(-2.1,'#f0b84a'),(2.05,'#e36a4e')): put(x,7.6 if x not in (-2.1,2.05) else 7.4,lambda m:flowerpot(m,c,g.uniform(1.1,1.4)),0,z=Q,q=.3)
    for x,c in ((-11,'#f0b84a'),(-5.6,'#e36a4e'),(4.2,'#fff0d0'),(13.2,'#c98fc0')): put(x,16.4,lambda m:flowerpot(m,c,1.3),0,z=3.76,q=.3)
    # ivy on two walls
    for x0,y0,z0 in ((-9.5,13.82,1.3),(6.5,13.82,1.3),(12.2,13.82,1.3),(-15,13.82,1.3)):
        for i in range(12): m.icosphere(g.uniform(.16,.34),(x0+g.uniform(-1.1,1.1)*(1-i/18),y0,z0+i*.2+g.uniform(0,.2)),0,'leaf',shadec('#86a85c',g.uniform(-.15,.12)),.15,(1,.45,1),.2)
def far():
    """distant islands on the horizon"""
    g=random.Random(8)
    for x,y,w,h in ((-120,-170,46,16),(-70,-210,30,10),(60,-220,52,20),(140,-160,38,13),(175,-60,44,18),(-170,-70,50,20),(0,-260,26,7),(-150,60,60,26),(150,70,60,24)):
        n=11; rs=[]
        for q,z in ((1.05,-1),(1,1.2),(.74,h*.42),(.40,h*.80),(.10,h)): rs.append([(x+w*q*g.uniform(.86,1.12)*math.cos(2*pi*i/n),y+w*.5*q*g.uniform(.86,1.12)*math.sin(2*pi*i/n),z*g.uniform(.85,1.12)) for i in range(n)])
        m.loft(rs[:2],'rock','#d8cbc0',0,(0,0),noao=True); m.loft(rs[1:],'grass',lambda i:shadec('#dfeccb',((i*7)%5-3)*.05),.1,(0,1),noao=True)
        for i in range(9): a=g.random()*6.3; q=g.uniform(.2,.75); 
ground(); quay(); pier(); shop(); houses(); lighthouse(); dressing(); far()
print('modelled',m.tris(),'tris',round(time.time()-T0,1),'s')
# ------------------------------------------------------------------ height / depth grid for gameplay
bv=wk.bvh(); X0,X1,Y0,Y1,ST=-46,46,-46,40,.25; nx,ny=int((X1-X0)/ST)+1,int((Y1-Y0)/ST)+1; hm=np.zeros((ny,nx),np.int16)
for j in range(ny):
    for i in range(nx):
        h=bv.ray_cast((X0+i*ST+1e-4,Y0+j*ST+1e-4,60),(0,0,-1)); hm[j,i]=int((h[0].z if h[0] else -9)*100)
import base64; HB=base64.b64encode(hm.tobytes()).decode()
W=wall_h=None
gd=np.array([[H(X0+i*1.0,Y0+j*1.0) for i in range(int(X1-X0)+1)] for j in range(int(Y1-Y0)+1)]); 
from PIL import Image
xs,ys=np.linspace(-62,62,256),np.linspace(-46,16,128); dep=np.array([[H(x,y) for x in xs] for y in ys]); Image.fromarray(np.clip((dep+8)*20,0,255).astype(np.uint8)).save(R+'/public/assets/depth.png')
json.dump(dict(height=HB,grid=[X0,Y0,ST,nx,ny],colliders=COL,lamps=[[round(q,2) for q in p] for p in LAMPS],smoke=[[round(q,2) for q in p] for p in SMOKE]),open(R+'/public/assets/world.json','w'))
a=ao(m,2.2,14,.70); print('ao',round(time.time()-T0,1))
reset(); D=os.environ.get('ART_TMP','/tmp/art_tex')+'/env'; mats=images(sorted(set(m.mat)),D,dict(window='props',lampglass='cloth',flag='cloth')); ob=to_object(m,'harbor',mats,a)
export(R+'/public/assets/harbor.glb',R+'/art/blend/harbor.blend')
p=R+'/docs/triangle-counts.json'; o=json.load(open(p)); o['harbor']=m.tris(); json.dump(o,open(p,'w'),indent=1); print('TRIS harbor',m.tris(),os.path.getsize(R+'/public/assets/harbor.glb')//1024,'KB',round(time.time()-T0,1),'s')
