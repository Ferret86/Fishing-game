"""Boat, rod, bobber, gull (the catches are built by build_fish.py)."""
import sys, os, math, json, random
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/art/lib')
from props import *; from paint import *
import props
D=os.environ.get('ART_TMP','/tmp/art_tex'); ENV=D+'/env'
sd_=props.shadec
def finish(m,name,strength=.55,dist=.6,uvfix=None):
    a=ao(m,dist,18,strength); mats=images(sorted(set(m.mat)),ENV,dict(lure='cloth',lampglass='cloth',window='props')); return to_object(m,name,mats,a)
# ------------------------------------------------------------------ the boat
def boat():
    """'Clementine': angular harbour workboat, 5.8 m. forward = -Y, origin at the waterline"""
    m=Mesh(random.Random(6)); L,W=5.8,2.25
    st=[(0,.78,-.28,.62),(.10,.88,-.32,.60),(.35,1.0,-.36,.60),(.60,.96,-.36,.66),(.78,.72,-.32,.78),(.91,.38,-.18,.94),(1,.03,.05,1.06)]
    def ring(t,q,k,s,inn=0): y=L/2-t*L; w=W/2*q-inn; b=k+inn*2.2; return [(-w,y,s),(-w*.98,y,s-.17),(-w*.90,y,s-.20),(-w*.74,y,b+.20),(-w*.18,y,b),(w*.18,y,b),(w*.74,y,b+.20),(w*.90,y,s-.20),(w*.98,y,s-.17),(w,y,s)]
    O=[ring(*s) for s in st]; seg=lambda a,b:[q[a:b+1] for q in O]
    n0=len(m.f)
    for a,b,c in ((0,1,'#f6ead2'),(1,2,'#e4603a'),(2,3,'#f0883c'),(3,6,'#2f6f7c'),(6,7,'#f0883c'),(7,8,'#e4603a'),(8,9,'#f6ead2')): m.loft(seg(a,b),'wood',c,.06,(0,0),close=False)
    for i in range(n0,len(m.f)):
        P=[m.v[k] for k in m.f[i]]; c=sum(P,V())/len(P)
        if fnormal(P).dot(c-V((0,c.y*.9,.35)))<0: m.f[i].reverse(); m.uv[i].reverse()
    m.add(O[0],[tuple(range(10))],'wood',m.boxuv('wood'),'#f0883c'); P=[m.v[k] for k in m.f[-1]]
    if fnormal(P).y<0: m.f[-1].reverse(); m.uv[-1].reverse()
    I=[ring(t,q,k,s-.01,.06) for t,q,k,s in st]; n0=len(m.f)
    for a,b in ((0,3),(6,9)): m.loft([q[a:b+1] for q in I],'wood','#d9b98c',.06,(0,0),close=False)
    for i in range(n0,len(m.f)):
        P=[m.v[k] for k in m.f[i]]; c=sum(P,V())/len(P)
        if fnormal(P).dot(c-V((0,c.y*.9,c.z)))>0: m.f[i].reverse(); m.uv[i].reverse()
    m.box((W*.80,.05,.75),(0,L/2-.05,.25),mat='wood',col='#d9b98c')
    for i in range(18): # deck boards
        y=L/2-.1-i*.285; t=(L/2-y)/L; w=W/2*min(1,.80+.75*t)*(1 if t<.6 else max(.06,1-(t-.6)*2.25)); m.plank((-w*.93,y,.10),(w*.93,y,.10),.265,.05,col=sd_('#c9a071',m.rng.uniform(-.12,.12)),jit=.02) if w>.1 else 0
    for k in (0,9): m.tube([(q[k][0]*1.01,q[k][1],q[k][2]+.02) for q in O],.055,6,'wood','#8a5b3f',.1)
    m.tube([(O[0][0][0],L/2,.64),(O[0][9][0],L/2,.64)],.055,6,'wood','#8a5b3f',.1); m.box((.09,.16,1.25),(0,-L/2-.02,.62),(-.12,0,0),mat='wood',col='#8a5b3f')
    # wheelhouse
    with m.push((0,-.62,.12)):
        w,d,h=1.15,1.15,1.92
        for s in (-1,1): m.box((.07,d,.95),(s*w/2,0,.47),mat='wood',col='#f6ead2'); m.box((.09,.09,h),(s*w/2,-d/2+.03,h/2),mat='wood',col='#e4603a'); m.box((.09,.09,h),(s*w/2,d/2-.03,h/2),mat='wood',col='#e4603a'); m.box((.09,d,.10),(s*w/2,0,.95),mat='wood',col='#e4603a')
        m.box((w,.07,.95),(0,-d/2,.47),mat='wood',col='#f6ead2'); m.box((w,.09,.10),(0,-d/2,.95),mat='wood',col='#e4603a'); m.box((.07,.07,.75),(0,-d/2,1.35),mat='wood',col='#e4603a')
        for x in (-.28,.28): fq(m,x,-d/2-.012,.99,.52,.66,((.031,.783),(.118,.783),(.118,.868),(.031,.868)),'window')
        m.box((w+.42,d+.45,.09),(0,-.05,h+.06),(.05,0,0),mat='wood',col='#2f6f7c',jit=.012); m.box((w+.2,d+.2,.06),(0,-.05,h+.0),(.05,0,0),mat='wood',col='#f6ead2')
        m.box((.8,.3,.08),(0,-d/2+.24,.86),(-.3,0,0),mat='wood',col='#8a5b3f')
        m.cyl(.030,.024,.16,(0,-d/2+.30,.965),(-pi/2+.45+pi,0,0),n=7,mat='metal',col='#5a6478')   # column that carries the wheel
        m.cyl(.04,.03,1.35,(0,.2,h+.1),n=6,col='#8a5b3f'); m.cyl(.06,.06,.13,(0,.2,h+1.40),n=6,mat='lampglass',col='#ffe2a0'); m.add([(0.02,.2,h+1.32),(.02,.72,h+1.18),(.02,.2,h+1.0)],[(0,1,2),(2,1,0)],'cloth',lambda p,n,i:(p.y,p.z),'#f0883c'); m.tube([(0,.2,h+1.3),(0,-1.9,1.05)],.010,4,'rope',caps=(0,0)); m.tube([(0,.2,h+1.3),(0,3.3,.7)],.010,4,'rope',caps=(0,0))
        for s in (-1,1): m.push((s*(w/2+.07),.05,.55),(0,0,s*pi/2)); lifebuoy(m); m.pop()
    # deck dressing
    m.box((1.5,.5,.42),(0,L/2-.42,.33),mat='wood',col='#f0b84a',jit=.01); m.box((1.56,.56,.06),(0,L/2-.42,.56),mat='wood',col='#e4603a',jit=.01)
    with m.push((-.62,1.35,.12),(0,0,.2)): props.crate(m,.55,'#7f9fa3')
    with m.push((.68,1.25,.12)): props.bucket(m,'#e4603a')
    with m.push((.62,-1.75,.13)): props.coil(m,.2)
    for x,y in ((-1.18,-.4),(1.18,-.4),(-1.15,1.4),(1.15,1.4)):
        with m.push((x,y,.05),(0,.12*(1 if x>0 else -1),0)): m.cyl(0,0,0,n=7,vs=[(0,.05),(.06,.10),(.34,.10),(.40,.05)],mat='cloth',col='#f6ead2',sm=.3); m.tube([(0,0,.4),(-.05*(1 if x>0 else -1),0,.62)],.012,4,'rope')
    m.cyl(.03,.03,.42,(-.85,L/2-.7,.62),(-.5,0,0),n=6,mat='metal',col='#4a5463'); m.box((.26,.30,.46),(.55,L/2+.12,.52),(.10,0,0),mat='metal',col='#e4603a',taper=(.85,.8)); m.box((.12,.14,.8),(.55,L/2+.16,-.02),mat='metal',col='#4a5463')
    for i in range(3): m.box((.05,.02,.26),(.55,L/2+.24,-.42),(0,i*2*pi/3,0),mat='metal',col='#6b7280')
    return m
def wheel():
    """ship's wheel around local Z; the game turns it with the helm and puts the hands on the rim"""
    m=Mesh(random.Random(4)); m.tube([(math.cos(a)*.21,math.sin(a)*.21,0) for a in [i*pi/8 for i in range(17)]],.017,6,'wood','#8a5b3f',.3,(0,0))
    for a in (0,pi/3,2*pi/3): m.tube([(math.cos(a)*-.27,math.sin(a)*-.27,0),(math.cos(a)*-.21,math.sin(a)*-.21,0),(math.cos(a)*.21,math.sin(a)*.21,0),(math.cos(a)*.27,math.sin(a)*.27,0)],(.014,.011,.011,.014),5,'wood','#8a5b3f')
    m.cyl(.036,.030,.05,(0,0,-.025),n=8,mat='metal',col='#d9b45a'); return m
def lifebuoy(m):
    k=16; rs=[]
    for i in range(k+1): a=2*pi*i/k; rs.append([(math.cos(a)*(.25+.075*math.cos(b)),.075*math.sin(b),math.sin(a)*(.25+.075*math.cos(b))) for b in [j*pi/3 for j in range(6)]])
    m.loft(rs,'cloth',lambda i:'#e4552f' if (i//6)%4==0 else '#fbf1de',.5,(0,0))
def rod():
    """built straight along +Z (bends in the vertex shader), grip at the origin"""
    m=Mesh(random.Random(2)); m.cyl(0,0,0,(0,0,-.34),n=8,vs=[(0,.017),(.02,.021),(.05,.019),(.20,.015),(.23,.013)],mat='cloth',col='#d8a878',sm=.3); m.cyl(0,0,0,(0,0,-.11),n=8,vs=[(0,.013),(.06,.013)],mat='metal',col='#5a6478',caps=(0,0)); m.cyl(0,0,0,(0,0,-.05),n=8,vs=[(0,.014),(.03,.019),(.16,.017),(.22,.010)],mat='cloth',col='#d8a878',sm=.3)
    zs=[.16+i*(2.35-.16)/14 for i in range(15)]; m.loft([[((.0085-.0065*i/14)*math.cos(a),(.0085-.0065*i/14)*math.sin(a),z) for a in [k*pi/3 for k in range(6)]] for i,z in enumerate(zs)],'wood',lambda i:'#e4603a' if (i//6) in (0,4,9) else '#7c4a34',.2)
    for z,q in ((.55,.020),(.95,.017),(1.32,.014),(1.66,.012),(1.98,.010),(2.34,.008)): m.tube([(q*math.cos(a),-.012-q+q*math.sin(a),z) for a in [k*pi/3 for k in range(7)]],.0022,4,'metal','#f0e2c0')
    # spinning reel: foot on the grip, slim stem between the fingers, gear housing hanging below
    m.box((.013,.010,.075),(0,-.018,-.02),mat='metal',col='#5a6478'); m.box((.011,.050,.016),(0,-.042,-.022),mat='metal',col='#5a6478')
    m.loft([[(x*k,-.083+y*k,z) for x,y in ((-.013,-.024),(.013,-.024),(.019,-.004),(.013,.020),(-.013,.020),(-.019,-.004))] for z,k in ((-.062,.55),(-.050,.95),(-.022,1.05),(.004,.80))],'metal','#e4603a',.1); m.cyl(.0065,.0065,.05,(-.025,-.083,-.028),(0,pi/2,0),n=6,mat='metal',col='#d9b45a'); return m
def reel_handle():
    """crank, turns around X through the origin"""
    m=Mesh(random.Random(2)); m.cyl(.0075,.0075,.022,(.020,0,0),(0,pi/2,0),n=6,mat='metal',col='#d9b45a'); m.box((.007,.012,.062),(.043,0,.024),mat='metal',col='#5a6478'); m.cyl(0,0,0,(.045,0,.050),(0,pi/2,0),n=7,vs=[(0,.006),(.008,.0115),(.026,.0125),(.034,.008)],mat='wood',col='#fff0d0',sm=.2); return m
def reel_rotor():
    """cup with bail arms and wire, runs around the rod axis and lays the line onto the spool"""
    m=Mesh(random.Random(2)); m.cyl(0,0,0,n=10,vs=[(0,.016),(.010,.027),(.020,.028)],mat='metal',col='#5a6478',sm=.1)
    for s in (-1,1): m.box((.006,.014,.044),(s*.031,0,.034),mat='metal',col='#5a6478')
    m.tube([(.033*math.cos(a),.036*math.sin(a),.054+.010*math.sin(a)) for a in [i*pi/6 for i in range(7)]],.0020,4,'metal','#f0e2c0'); m.cyl(.0055,.0055,.012,(.027,0,.054),(0,pi/2,0),n=6,mat='metal',col='#d9b45a'); return m
def reel_spool():
    m=Mesh(random.Random(2)); m.cyl(0,0,0,n=10,vs=[(0,.0245),(.004,.0245)],mat='metal',col='#d9b45a'); m.cyl(0,0,0,(0,0,.004),n=10,vs=[(0,.0205),(.022,.0195)],mat='cloth',col='#fff3dc',caps=(0,0),sm=.5); m.cyl(0,0,0,(0,0,.026),n=10,vs=[(0,.0240),(.005,.0240),(.009,.012),(.015,.011)],mat='metal',col='#d9b45a'); m.box((.004,.018,.006),(0,0,.043),mat='metal',col='#e4603a'); return m
def bobber():
    m=Mesh(random.Random(2)); m.icosphere(.055,(0,0,0),2,'cloth','#ffffff',.7,jit=0); n=len(m.f)
    for i in range(n):
        z=sum(m.v[k].z for k in m.f[i]); m.col[i]=srgb('#e4452a' if z>.012 else '#fff4e0')
    m.cyl(.007,.005,.10,(0,0,.045),n=5,mat='wood',col='#f0b84a'); m.cyl(.006,.009,.05,(0,0,-.09),n=5,mat='wood',col='#f0b84a'); return m
if __name__=='__main__':
    T={}
    reset(); B=boat(); T['boat']=B.tris(); finish(B,'boat',.65,1.4); K=wheel(); T['wheel']=K.tris(); finish(K,'wheel',.3,.2); export(R+'/public/assets/boat.glb',R+'/art/blend/boat.blend')
    reset()
    for nm,mm in (('rod',rod()),('reel',reel_handle()),('rotor',reel_rotor()),('spool',reel_spool()),('bobber',bobber())): T[nm]=mm.tris(); finish(mm,nm,.3,.1)
    g=Mesh(random.Random(1)); props.gull(g); T['gull']=g.tris(); finish(g,'gull',.4,.3)
    for s,nm in ((1,'wingL'),(-1,'wingR')): w=Mesh(random.Random(1)); props.gullwing(w,s); finish(w,nm,.2,.3)
    export(R+'/public/assets/items.glb',R+'/art/blend/items.blend')
    p=R+'/docs/triangle-counts.json'; o=json.load(open(p)); o.update(T); json.dump(o,open(p,'w'),indent=1); print('TRIS',T)
