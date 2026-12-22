"""Hand-modelled harbour props. Local convention: Z up, front faces -Y, metres."""
from geo import *
pi=math.pi
def cell(i,j,w=1,h=1,pad=.004): a,b,c,d=i/4+pad,(i+w)/4-pad,1-(j+h)/4+pad,1-j/4-pad; return ((a,c),(b,c),(b,d),(a,d))
WOOD='#a9825c'; DARK='#6d5140'; PALE='#d2b48c'
def fq(m,x,y,z,w,h,uv,mat='props',col='#ffffff',**k): m.quad([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],mat,uv,col,**k)
def crate(m,s=.6,col=WOOD,lid=False,h=None):
    h=h or s*.8; r=m.rng; n=3
    for k in range(4):
        with m.push(rot=(0,0,k*pi/2)):
            for i in range(n): m.plank((-s/2,-s/2,h*(i+.5)/n),(s/2,-s/2,h*(i+.5)/n),h/n*.88,.03,col=shadec(col,r.uniform(-.1,.1)),up=(0,-1,0),jit=.03)
            m.box((.06,.05,h*1.03),(-s/2+.02,-s/2-.02,h/2),mat='wood',col=shadec(col,-.18))
    m.box((s*.94,s*.94,.03),(0,0,.03 if not lid else h),mat='wood',col=shadec(col,-.3 if not lid else .05))
def shadec(h,k):
    c=[int(h[i:i+2],16) for i in (1,3,5)]; t=(255,240,215) if k>0 else (40,30,60); k=abs(k); return '#%02x%02x%02x'%tuple(int(a+(b-a)*k) for a,b in zip(c,t))
def barrel(m,r=.3,h=.8,col=WOOD,top=True):
    n=10; prof=[(0,r*.82),(h*.25,r*.97),(h*.5,r*1.03),(h*.75,r*.97),(h,r*.84)]
    m.cyl(0,0,0,n=n,vs=prof,col=lambda i:[shadec(col,((i%n)*37%11-5)*.028)][0],caps=(0,0),uv=lambda p,nn,i:((p.z/2.2)+.1*(i%n),((i%n)%8+.5+.44*math.sin(math.atan2(p.y,p.x)*5))/8))
    for z,q in ((h*.18,.955),(h*.80,.965)): m.cyl(r*q+.012,r*q+.012,.05,(0,0,z),n=n,mat='metal',col='#6b6f7c',caps=(0,0))
    m.cyl(r*.80,r*.80,.02,(0,0,h-.05),n=n,col=shadec(col,-.2))
def pot(m,s=1): # lobster pot
    for x in (-.3,0,.3): m.tube([(x*s,-.24*s,0),(x*s,-.24*s,.2*s),(x*s,-.12*s,.36*s),(x*s,.12*s,.36*s),(x*s,.24*s,.2*s),(x*s,.24*s,0)],.016*s,5,'wood',PALE)
    for y,z in ((-.24,.02),(-.24,.2),(-.12,.36),(.12,.36),(.24,.2),(.24,.02),(0,.37)): m.plank((-.34*s,y*s,z*s),(.34*s,y*s,z*s),.045*s,.02*s,col=WOOD)
    m.box((.6*s,.46*s,.02),(0,0,.02),mat='wood',col=DARK); m.icosphere(.09*s,(.1*s,0,.1*s),0,'cloth','#e06a35')
def buoy(m,c1='#e4552f',c2='#f6ead2',r=.16):
    m.cyl(0,0,0,n=8,vs=[(0,r*.35),(.10,r*.85),(.22,r)],mat='cloth',col=c1,sm=.3,caps=(1,0)); m.cyl(0,0,0,n=8,vs=[(.22,r),(.32,r*.92)],mat='cloth',col=c2,sm=.3,caps=(0,0)); m.cyl(0,0,0,n=8,vs=[(.32,r*.92),(.44,r*.5),(.47,r*.2)],mat='cloth',col=c1,sm=.3,caps=(0,1)); m.cyl(.022,.022,.18,(0,0,.46),n=5,col=PALE)
def coil(m,r=.26,turns=3,col='#ffffff'):
    pts=[]; N=turns*10
    for i in range(N+1): a=i/10*2*pi; pts.append((math.cos(a)*r*(1+.04*math.sin(i*2.3)),math.sin(a)*r,.03+i/N*.13))
    pts+=[(r*1.6,.1,.03),(r*2.3,-.05,.025)]; m.tube(pts,.026,5,'rope',col)
def lamp(m,h=3.1,col='#3f5a5f'):
    m.cyl(0,0,0,n=8,vs=[(0,.13),(.10,.13),(.14,.09),(.5,.065),(h-.5,.045)],mat='metal',col=col,sm=.2); m.box((.5,.035,.035),(.2,0,h-.48),mat='metal',col=col); m.tube([(.0,0,h-.85),(.22,0,h-.72),(.38,0,h-.52)],.018,5,'metal',col)
    with m.push((.42,0,h-.95)):
        m.cyl(.085,.125,.28,(0,0,0),n=6,mat='lampglass',col='#ffe2a0'); m.cyl(.10,.10,.03,(0,0,-.03),n=6,mat='metal',col=col); m.cyl(.17,.03,.14,(0,0,.28),n=6,mat='metal',col=col); m.cyl(.015,.015,.08,(0,0,.40),n=5,mat='metal',col=col)
    return (.42,0,h-.8)
def bench(m,col='#c9643c'):
    for y in (-.2,-.03,.14): m.plank((-.8,y,.46),(.8,y,.46),.15,.045,col=shadec(col,m.rng.uniform(-.1,.12)),jit=.02)
    for z in (.68,.86): m.plank((-.8,.27+(z-.6)*.2,z),(.8,.27+(z-.6)*.2,z),.14,.04,col=shadec(col,m.rng.uniform(-.1,.1)),up=(0,-1,.2),jit=.02)
    for x in (-.62,.62): m.box((.07,.07,.46),(x,-.2,.23),mat='metal',col='#4a5560'); m.box((.07,.06,.95),(x,.25,.47),(-.12,0,0),mat='metal',col='#4a5560'); m.box((.07,.5,.05),(x,0,.42),mat='metal',col='#4a5560')
def bucket(m,col='#6f9aa5',r=.17):
    m.cyl(r*.75,r,.30,n=9,mat='metal',col=col,caps=(1,0)); m.cyl(r*.86,r*.78,.27,n=9,mat='metal',col=shadec(col,-.35),caps=(0,0)); m.cyl(r*.88,r*.88,.01,(0,0,.22),n=9,mat='cloth',col='#4f97a5'); m.cyl(r*1.05,r*1.05,.03,(0,0,.285),n=9,mat='metal',col=shadec(col,.2),caps=(0,0))
    m.tube([(-r*1.02,0,.28),(-r*.9,.0,.40),(0,0,.48),(r*.9,0,.40),(r*1.02,0,.28)],.010,4,'metal','#8d8f98')
def flowerpot(m,c='#e36a4e',s=1,pc='#c8744d'):
    m.cyl(.13*s,.18*s,.26*s,n=8,mat='plaster',col=pc); m.cyl(.20*s,.20*s,.05*s,(0,0,.24*s),n=8,mat='plaster',col=shadec(pc,.12)); r=m.rng
    for i in range(4): a=i*1.7; m.icosphere(.13*s,(.09*s*math.cos(a),.09*s*math.sin(a),.36*s+.04*(i%2)),0,'leaf','#7fa35a',jit=.2)
    for i in range(7): a=i*2.4; q=r.uniform(.05,.19)*s; m.icosphere(.042*s,(q*math.cos(a),q*math.sin(a),(.47+r.uniform(-.06,.05))*s),0,'cloth',c,jit=.2)
def flowerbox(m,w,c):
    m.box((w,.2,.16),(0,-.1,0),mat='wood',col='#8a5e44',jit=.006); r=m.rng; n=int(w/.14)
    for i in range(n): m.icosphere(r.uniform(.09,.13),(-w/2+.07+i*.14,-.1+r.uniform(-.04,.03),.12),0,'leaf','#86a85c',jit=.22)
    for i in range(int(n*2)): m.icosphere(r.uniform(.03,.05),(r.uniform(-w/2,w/2),-.13+r.uniform(-.08,.05),.19+r.uniform(-.05,.05)),0,'cloth',c if r.random()>.25 else '#fff0d0',jit=.2)
def rowboat(m,L=3.2,W=1.25,c1='#4a8f9c',c2='#f2e6cc',inner='#c79a6a'):
    """angular clinker hull: stations from stern to bow"""
    st=[(0,.72,.0,.46),(.25,.95,-.02,.44),(.55,1,-.02,.46),(.8,.72,.03,.54),(.94,.32,.12,.64),(1,.03,.22,.70)]
    def ring(t,q,k,s,inn=0):
        y=-L/2+t*L; w=W/2*q-inn; b=k+inn*.8; pts=[(-w,s),(-w*.94,s-.13),(-w*.80,b+.12),(-w*.42,b),(w*.42,b),(w*.80,b+.12),(w*.94,s-.13),(w,s)]; return [(x,-y,z) for x,z in pts]
    O=[ring(*s) for s in st]; I=[ring(t,q,k,s-.005,.045) for t,q,k,s in st]
    seg=lambda rs,a,b:[r[a:b+1] for r in rs]
    m.loft(seg(O,0,1),'wood',c2,.1,(0,0),close=False); m.loft(seg(O,6,7),'wood',c2,.1,(0,0),close=False); m.loft(seg(O,1,6),'wood',c1,.1,(0,0),close=False)
    n=len(m.f); m.loft(I,'wood',inner,.1,(0,0),close=False)
    for i in range(n,len(m.f)): m.f[i].reverse(); m.uv[i].reverse()
    fixout(m,0)
    m.add([O[0][k] for k in range(8)],[(0,1,2,3,4,5,6,7)],'wood',None,c2); m.add([(x,y-.06,z) for x,y,z in I[0]],[(7,6,5,4,3,2,1,0)],'wood',None,inner)
    for sd in (0,7): m.tube([(p[sd][0]*1.02,p[sd][1],p[sd][2]+.01) for p in O],.032,5,'wood',shadec(c1,-.2))
    m.tube([(O[0][0][0],O[0][0][1],O[0][0][2]+.01),(O[0][7][0],O[0][7][1],O[0][7][2]+.01)],.032,5,'wood',shadec(c1,-.2))
    for t,w in ((.2,.9),(.52,.98),(.78,.70)): m.plank((-W/2*w,-(-L/2+t*L),.32),(W/2*w,-(-L/2+t*L),.32),.22,.035,col=PALE)
    m.box((.05,.10,.55),(0,-L/2-.02,.46),(-.25,0,0),mat='wood',col=c2)
def fixout(m,_): pass
def oar(m,L=2):
    m.tube([(0,-L/2,0),(0,L/2-.45,0)],.022,6,'wood',PALE); m.box((.13,.48,.02),(0,L/2-.25,0),mat='wood',col='#e4552f',taper=(.9,.9))
def pine(m,h=5,col='#5f8f5c'):
    r=m.rng; m.cyl(.16*h/5,.08,h*.4,n=6,mat='wood',col='#8a644a'); n=4 if h>4 else 3
    for i in range(n):
        t=i/n; z=h*(.2+t*.66); R=h*.27*(1-t*.72); H=h*.36*(1-t*.25); k=7; tw=r.random()*6
        ring=[(math.cos(a)*R*q,math.sin(a)*R*q,z-(.10*R if j%2 else -.05)) for j in range(k) for a,q in [(tw+j*2*pi/k,r.uniform(.84,1.12))]]; ap=(r.uniform(-.06,.06),r.uniform(-.06,.06),z+H); c=shadec(col,(t-.4)*.35)
        m.loft([[(x*.25,y*.25,z+.05) for x,y,_ in ring],ring,[(ap[0]+x*.42,ap[1]+y*.42,z+H*.45) for x,y,_ in ring],[(ap[0]+x*.02,ap[1]+y*.02,z+H) for x,y,_ in ring]],'leaf',c,.12,(0,0))
def tree(m,h=4,col='#8fae5e',trunk='#8d6a4e'):
    r=m.rng; b=(r.uniform(-.2,.2),r.uniform(-.2,.2)); m.tube([(0,0,-.2),(b[0]*.3,b[1]*.3,h*.25),(b[0],b[1],h*.5),(b[0]*1.4,b[1]*1.4,h*.7)],[.16*h/4,.12*h/4,.10*h/4,.05],6,'wood',trunk,.1)
    for sx,sy in ((1,.2),(-.8,-.5)): m.tube([(b[0]*.7,b[1]*.7,h*.38),(b[0]+sx*.5*h/4,b[1]+sy*.5*h/4,h*.58)],[.06*h/4,.03],5,'wood',trunk,.1)
    for i in range(5):
        a=i*2.1+r.random(); q=h*(.0 if i==0 else r.uniform(.15,.23)); R=h*(.25 if i==0 else r.uniform(.15,.21)); m.icosphere(R,(b[0]*1.3+q*math.cos(a),b[1]*1.3+q*math.sin(a),h*(.80 if i==0 else r.uniform(.58,.78))),1,'leaf',shadec(col,r.uniform(-.10,.16)),.3,(1,1,.82),.13,rot=(r.random(),r.random(),r.random()))
def bush(m,s=.6,col='#8aab5a',fl=None):
    r=m.rng
    for i in range(3): a=i*2.2+r.random(); m.icosphere(s*r.uniform(.5,.72),(s*.45*math.cos(a)*(i>0),s*.45*math.sin(a)*(i>0),s*.32),1,'leaf',shadec(col,r.uniform(-.1,.16)),.3,(1,1,.8),.13,flatbase=-s*.3)
    if fl:
        for i in range(12): a=r.random()*6.3; e=r.uniform(.2,1.2); q=s*.8; m.icosphere(.05,(q*math.cos(a)*math.cos(e),q*math.sin(a)*math.cos(e),s*.3+q*.75*math.sin(e)),0,'cloth',fl,jit=.2)
def tuft(m,s=.3,col='#a7bf62'):
    r=m.rng
    for i in range(5): a=i*1.26+r.random(); w=.035*s/.3; h=s*r.uniform(.7,1.2); d=(math.cos(a),math.sin(a)); p=(-d[1],d[0]); o=.05*s/.3; m.add([(d[0]*o+p[0]*w,d[1]*o+p[1]*w,-.03),(d[0]*o-p[0]*w,d[1]*o-p[1]*w,-.03),(d[0]*(o+h*.45),d[1]*(o+h*.45),h)],[(0,1,2),(2,1,0)],'leaf',lambda p_,n,i:(p_.x*.3+.5,p_.z*.3),shadec(col,r.uniform(-.1,.2)),0,noao=True)
def flower(m,c,s=.28):
    m.cyl(.008,.006,s,n=3,mat='leaf',col='#7f9f50',caps=(0,0)); m.cyl(.045,.055,.02,(0,0,s),n=5,mat='cloth',col=c); m.cyl(.02,.015,.03,(0,0,s+.01),n=5,mat='cloth',col='#ffd860'); tuft(m,s*.6)
def rock(m,s=1,col='#cfc4ba',c=(0,0,0),sc=(1,1,.75)):
    r=m.rng; m.icosphere(s,c,1,'rock',col,.06,sc,.16,rot=(r.random()*3,r.random()*3,r.random()*3))
def gull(m,part='all'):
    B=[(-.24,.018,.015,.0),(-.16,.05,.045,.0),(-.05,.075,.07,-.005),(.06,.07,.07,.005),(.13,.045,.05,.035),(.17,.046,.046,.06),(.215,.038,.036,.062),(.24,.012,.012,.055)]
    m.loft([[(w*math.cos(a),-y,z+h*math.sin(a)) for a in [i*pi/4 for i in range(8)]] for y,w,h,z in B],'cloth',lambda i:'#ffffff' if i>7 else '#e4e6ea',.4,(1,1)); m.loft([[(q*math.cos(a),-y,.055+z+q*math.sin(a)) for a in [i*pi/2 for i in range(4)]] for y,q,z in ((.235,.014,0),(.28,.010,-.004),(.30,.003,-.014))],'cloth','#f0a030',.1)
    for s in (1,-1): m.icosphere(.008,(s*.034,-.205,.078),0,'cloth','#1c1c24',jit=0)
def gullwing(m,s):
    P=[(.05,-.07,.09),(.34,-.10,.05),(.62,.02,.12)] 
    top=[(s*.05,-.08,.03),(s*.30,-.13,.055),(s*.60,.0,.03)]; bot=[(s*.05,.09,.03),(s*.30,.07,.05),(s*.62,.05,.03)]
    for off,fl in ((.006,0),(-.006,1)):
        q=[(x,y,z+off) for x,y,z in top+bot]; f=[(0,1,4,3),(1,2,5,4)]
        if (s>0)!=bool(fl): f=[t[::-1] for t in f]
        m.add(q,f,'cloth',lambda p,n,i:(p.x,p.y),lambda i:'#b9c0ca' if i==0 else '#4c4f5a',.1)
def cat(m,col='#e08a3e'):
    """curled-up sleeping harbour cat"""
    m.icosphere(.2,(0,0,.11),1,'cloth',col,.5,(1.15,.9,.62),.04,flatbase=-.55); m.icosphere(.095,(.17,-.11,.12),1,'cloth',col,.4,(1,1,.85),.03); m.icosphere(.045,(.21,-.18,.10),0,'cloth','#fff0da',.4,(1,1,.7),.02)
    for s in (0,1): m.cyl(.034,.004,.065,(.135+s*.085,-.09-.03*s,.185),(0,.1,0),n=4,mat='cloth',col=shadec(col,-.12))
    m.tube([(-.20,.02,.07),(-.22,-.12,.05),(-.10,-.21,.045),(.06,-.215,.045),(.12,-.20,.05)],[.04,.042,.040,.036,.018],6,'cloth',shadec(col,-.1),.4)
    for x in (-.08,.0,.08): m.box((.035,.24,.012),(x,.0,.232-abs(x)*.25),(0,x*2,0),mat='cloth',col=shadec(col,-.28))
