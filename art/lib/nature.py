"""Everything that is set out in the landscape: trees, bushes, flowers, beach huts, market stall, windmill, animals.
Each function models one thing at the origin. Z up, front faces -Y, metres. Broad planes, clear silhouettes, few polygons."""
from props import *
import props
def V3(*a): return V(a)
def _hex(c): return c
def tone(m,i0,z0,z1,lo,hi,mats=('leaf','petal')):
    """painted light: cool and deep underneath, warm and light on top"""
    A,B=srgb(lo),srgb(hi)
    for i in range(i0,len(m.f)):
        if m.mat[i] not in mats: continue
        P=[m.v[k] for k in m.f[i]]; c=sum(P,V())/len(P); n=fnormal(P); t=sstep(0,1,(c.z-z0)/(z1-z0)*.62+(n.z*.5+.5)*.38); q=[lerp(a,b,t) for a,b in zip(A,B)]; m.col[i]=tuple(x*y for x,y in zip(m.col[i],q))
def drop_inside(m,i0,S):
    """faces nobody can see because another part of the crown covers them"""
    keep=[]
    for i in range(len(m.f)):
        P=[m.v[k] for k in m.f[i]]
        hid=i>=i0 and any(all(((p.x-c[0])**2+(p.y-c[1])**2+((p.z-c[2])/sq)**2)<(R*.86)**2 for p in P) for R,c,sq in S)
        if not hid: keep.append(i)
    for a in ('f','uv','mat','col','sm','noao'): L=getattr(m,a); setattr(m,a,[L[i] for i in keep])
def crown(m,S,col,mat='leaf',sq=.84,sub=1,lo='#8fa7a6',hi='#ffffff',sm=.26,var=.10,jit=.13):
    r=m.rng; i0=len(m.f); L=[]
    for R,c in S: m.icosphere(R,c,sub,mat,shadec(col,r.uniform(-var,var)),sm,(1,1,sq),jit,rot=(r.random()*3,r.random()*3,r.random()*3) if sq>.8 else (0,0,r.random()*3)); L.append((R,c,sq))
    drop_inside(m,i0,L); z0=min(c[2]-R*sq for R,c in S); z1=max(c[2]+R*sq for R,c in S); tone(m,i0,z0,z1,lo,hi)
def twins(m):
    """thin things are modelled with a face on either side; each side needs corners of its own"""
    seen=set()
    for i,f in enumerate(m.f):
        k=tuple(sorted(f))
        if k in seen: b=len(m.v); m.v+=[m.v[j] for j in f]; m.w+=[None]*len(f); m.f[i]=list(range(b,b+len(f)))
        seen.add(k)
def trunk(m,P,R,col='#8d6a4e',n=6): m.tube(P,R,n,'wood',col,.1,caps=(0,1))
# ------------------------------------------------------------------ trees
def oak_a(m):
    trunk(m,[(0,0,-.3),(.05,0,.8),(.16,.05,1.8),(.10,.1,3.0)],[.26,.17,.14,.08]); trunk(m,[(.13,.05,1.5),(.9,.3,2.5)],[.09,.05],n=5); trunk(m,[(.13,.05,1.7),(-.75,-.4,2.6)],[.08,.05],n=5)
    crown(m,[(1.35,(.05,.05,3.75)),(1.05,(1.25,.35,3.0)),(1.0,(-1.05,-.45,3.05)),(.85,(.15,-1.15,2.95)),(.85,(-.2,1.15,3.1)),(.7,(.75,-.6,4.35))],'#b4cf78')
def oak_b(m):
    trunk(m,[(0,0,-.3),(-.08,.05,.7),(-.02,0,1.5),(.2,-.05,2.4)],[.24,.15,.13,.08]); trunk(m,[(0,0,1.2),(-.7,.35,2.1)],[.08,.05],n=5)
    crown(m,[(1.15,(.35,-.05,3.0)),(.95,(-.75,.4,2.55)),(.8,(1.15,.35,2.45)),(.75,(.1,-.95,2.5)),(.62,(-.35,-.25,3.6))],'#c3d67a')
def maple(m):
    trunk(m,[(0,0,-.3),(.04,.02,.8),(-.08,0,1.7),(.02,.04,2.8)],[.22,.14,.12,.07],'#7d5a46'); trunk(m,[(-.05,0,1.5),(.7,-.3,2.4)],[.08,.045],'#7d5a46',5)
    crown(m,[(1.15,(0,0,3.45)),(.95,(.85,-.35,2.75)),(.9,(-.85,.25,2.8)),(.72,(-.05,.9,2.75)),(.55,(.35,.2,4.35))],'#f6b04c','petal',lo='#b98a86',hi='#fff6d0')
def birch(m):
    r=m.rng; trunk(m,[(0,0,-.3),(.05,0,1.2),(.02,.05,2.6),(.12,0,4.6)],[.14,.11,.09,.04],'#fff8ee')
    for z in (.35,.8,1.15,1.6,1.95,2.4): a=r.random()*6.3; m.box((.13,.05,.05),(.04+.10*math.cos(a),.10*math.sin(a),z),(0,0,a+pi/2),mat='wood',col='#4a4650')
    trunk(m,[(.03,.03,2.2),(.6,.2,3.1)],[.05,.025],'#fff8ee',4); trunk(m,[(.03,.03,2.6),(-.5,-.3,3.4)],[.045,.025],'#fff8ee',4)
    crown(m,[(.72,(.10,0,4.9)),(.78,(-.22,-.18,4.0)),(.74,(.48,.18,3.7)),(.56,(-.55,-.35,3.15)),(.52,(.35,-.42,3.05)),(.50,(-.1,.6,3.3))],'#d9dc7c',sq=1.0,lo='#a5b59a')
def blossom(m):
    trunk(m,[(0,0,-.3),(.10,.04,.6),(-.02,0,1.2),(.22,.05,2.0)],[.23,.15,.13,.08],'#6f4f4a'); trunk(m,[(.03,.02,1.0),(-.85,.25,1.95)],[.10,.05],'#6f4f4a',5); trunk(m,[(.05,.02,1.2),(.9,-.45,2.0)],[.08,.04],'#6f4f4a',5)
    crown(m,[(1.05,(.1,.05,2.75)),(.85,(-1.0,.35,2.3)),(.85,(1.05,-.4,2.3)),(.72,(.25,1.0,2.25)),(.70,(-.25,-.95,2.3)),(.5,(.6,.3,3.35))],'#ffb9c4','petal',sq=.74,lo='#c993b4',hi='#fff4f2')
    for i in range(14): a=m.rng.random()*6.3; q=m.rng.uniform(.3,1.9); m.box((.09,.06,.008),(q*math.cos(a),q*math.sin(a),.012),(0,0,a),mat='petal',col='#ffc4ce',skip=(0,2,3,4,5))
def fruit(m,p,r=.085,col='#ff9a2e'): m.icosphere(r,p,0,'cloth',col,.75,(1,1,.95),.0)
def citrus(m):
    r=m.rng; trunk(m,[(0,0,-.3),(.03,.02,.5),(-.02,0,1.1)],[.13,.09,.07],'#8a664c'); S=[(.80,(0,0,1.75)),(.58,(.52,.15,1.42)),(.56,(-.46,-.25,1.45)),(.50,(.02,-.52,1.40)),(.48,(-.12,.55,1.5))]; crown(m,S,'#8cb866',lo='#87a59a')
    for i in range(15):
        R,c=S[i%5]; a=r.random()*6.3; e=r.uniform(-.35,.75); fruit(m,(c[0]+R*.97*math.cos(a)*math.cos(e),c[1]+R*.97*math.sin(a)*math.cos(e),c[2]+R*.82*math.sin(e)))
    for a,q in ((.5,.8),(2.1,.55),(4.0,.9)): fruit(m,(q*math.cos(a),q*math.sin(a),.07))
def tiers(m,h,n,k,W,col,droop=.10,lo='#7f9ca3',hi='#fbffe6'):
    r=m.rng; m.cyl(.034*h,.015*h,h*.42,(0,0,-.2),n=6,mat='wood',col='#8a644a',caps=(0,0)); i0=len(m.f)
    for i in range(n):
        t=i/n; z=h*(.17+t*.68); R=h*W*(1-t*.74); H=h*(1.42/n)*(1-t*.22); tw=r.random()*6; sq=r.uniform(.93,1.07)
        ring=[(math.cos(a)*R*q*sq,math.sin(a)*R*q/sq,z-(droop*R if j%2 else -.06*R)*(1+.2*r.random())) for j in range(k) for a,q in [(tw+j*2*pi/k,r.uniform(1.0,1.14) if j%2 else r.uniform(.72,.82))]]; ap=(r.uniform(-.01,.01)*h,r.uniform(-.01,.01)*h)
        m.loft([[(x*.2,y*.2,z+.05*R) for x,y,_ in ring],ring,[(ap[0]+x*.40,ap[1]+y*.40,z+H*.50) for x,y,_ in ring],[(ap[0]+x*.02,ap[1]+y*.02,z+H) for x,y,_ in ring]],'leaf',shadec(col,(t-.5)*.24),.10,(0,0))
    tone(m,i0,h*.1,h,lo,hi)
def pine_a(m): tiers(m,6.0,4,12,.27,'#8fbd80')
def pine_b(m): tiers(m,7.2,5,10,.19,'#80b07a',.16)
def cypress(m):
    r=m.rng; m.cyl(.12,.09,.7,(0,0,-.2),n=6,mat='wood',col='#7d5f4a',caps=(0,0)); i0=len(m.f); n=7; P=[(.35,.22),(.9,.52),(1.9,.66),(3.1,.60),(4.3,.42),(5.3,.20),(5.9,.02)]
    m.loft([[(q*math.cos(2*pi*(i+(j%2)*.5)/n)*r.uniform(.86,1.12),q*math.sin(2*pi*(i+(j%2)*.5)/n)*r.uniform(.86,1.12),z+r.uniform(-.1,.1)) for i in range(n)] for j,(z,q) in enumerate(P)],'leaf',lambda i:shadec('#7da870',((i*31)%7-3)*.035),.12,(1,0)); tone(m,i0,.2,5.6,'#7d98a0','#f6ffe0')
def stonepine(m):
    trunk(m,[(0,0,-.3),(.12,0,1.2),(.42,.05,2.7),(.40,.0,4.1)],[.24,.17,.14,.11],'#a8704e'); trunk(m,[(.42,.04,2.9),(1.25,.35,4.2)],[.10,.06],'#a8704e',5); trunk(m,[(.42,.04,3.2),(-.55,-.3,4.35)],[.10,.06],'#a8704e',5); trunk(m,[(.41,.02,3.4),(.55,-.75,4.4)],[.08,.05],'#a8704e',5)
    crown(m,[(1.35,(.35,.1,4.85)),(1.0,(1.55,.45,4.65)),(1.0,(-.85,-.35,4.7)),(.85,(.6,-1.05,4.65)),(.8,(-.05,1.15,4.75))],'#92ba6c',sq=.46,lo='#6f8c92',hi='#fdffdf')
# ------------------------------------------------------------------ bushes, flowers, reeds
def bush_a(m): crown(m,[(.62,(0,0,.34)),(.46,(.48,.16,.24)),(.42,(-.40,-.24,.24))],'#a9c96c',sq=.86)
def bush_b(m):
    crown(m,[(.52,(0,0,.42)),(.40,(-.42,.12,.26)),(.40,(.36,-.26,.24)),(.30,(.20,.34,.24))],'#c6d47a',sq=.92); r=m.rng
    for i in range(12): a=r.random()*6.3; e=r.uniform(.15,1.2); q=.56; m.icosphere(.05,(q*math.cos(a)*math.cos(e),q*math.sin(a)*math.cos(e),.38+q*.86*math.sin(e)),0,'petal','#fff3e6' if i%3 else '#ffcf5a',.3,jit=.15)
def hydrangea(m,c='#8fa9ee'):
    crown(m,[(.56,(0,0,.34)),(.42,(.42,.10,.24)),(.40,(-.36,-.20,.24))],'#88b06a',sq=.84); r=m.rng
    for i in range(11): a=i*2.4; e=.25+.95*((i*.618)%1); q=.60; m.icosphere(.15,((q+.08)*math.cos(a)*math.cos(e),q*math.sin(a)*math.cos(e),.36+q*.92*math.sin(e)),0,'petal',shadec(c,r.uniform(-.10,.22)),.5,(1,1,.8),.08)
def hydrangea_pink(m): hydrangea(m,'#f49ac0')
def blades(m,n,h,w,spread,col,lean=.45,mat='leaf',tip=.25,seg=1):
    """bent, tapering blades, visible from both sides"""
    r=m.rng
    for i in range(n):
        a=i*2.399+r.random()*.5; q=spread*math.sqrt((i+.5)/n); H=h*r.uniform(.62,1.08); d=(math.cos(a),math.sin(a)); p=(-d[1]*w,d[0]*w); b=(d[0]*q,d[1]*q); l=H*lean*r.uniform(.5,1.2)*(.4+q/spread)
        mid=(b[0]+d[0]*l*.35,b[1]+d[1]*l*.35,H*.58); top=(b[0]+d[0]*l,b[1]+d[1]*l,H); c=shadec(col,r.uniform(-.12,.12)); vs=[(b[0]+p[0],b[1]+p[1],-.05),(b[0]-p[0],b[1]-p[1],-.05),(mid[0]-p[0]*.8,mid[1]-p[1]*.8,mid[2]),(mid[0]+p[0]*.8,mid[1]+p[1]*.8,mid[2]),top]; F=[(0,1,2,3),(3,2,4)]
        m.add(vs,F+[f[::-1] for f in F],mat,lambda p_,n_,i_:(p_.x*.5+.5,p_.z*.5),lambda j,c=c:shadec(c,-.16 if j%2==0 else tip*.6),0,noao=True)
def dunegrass(m): blades(m,17,.78,.020,.20,'#dbe0a0',.62)
def fern(m):
    r=m.rng
    for i in range(8):
        a=i*pi/4+r.uniform(-.2,.2); L=r.uniform(.5,.72); d=V((math.cos(a),math.sin(a),0)); s=V((-d.y,d.x,0)); P=[d*L*t+V((0,0,.05+.62*L*math.sin(t*2.35))) for t in (.05,.35,.7,1.0)]; W=(.03,.13,.10,.0); c=shadec('#9cc868',r.uniform(-.14,.08))
        vs=[p+s*w*k for p,w in zip(P,W) for k in (-1,1)]; F=[(0,1,3,2),(2,3,5,4),(4,5,7,6)]; vs=[v+V((0,0,-.03 if j not in (0,1,6,7) else 0)) for j,v in enumerate(vs)]; m.add(vs,F+[f[::-1] for f in F],'leaf',lambda p,n,i_:(p.x*.6,p.y*.6),lambda j,c=c:shadec(c,(j%3)*.07-.06),.1,noao=True)
def reeds(m):
    blades(m,14,1.35,.022,.26,'#c4d080',.22); r=m.rng
    for i in range(5): a=i*2.4; q=.05+.04*i; x,y=q*math.cos(a),q*math.sin(a); H=r.uniform(1.15,1.6); m.cyl(.010,.008,H,(x,y,-.05),(r.uniform(-.06,.06),r.uniform(-.06,.06),0),n=3,mat='leaf',col='#b8c070',caps=(0,0)); m.cyl(0,0,0,(x,y,H-.10),n=5,vs=[(0,.018),(.03,.036),(.20,.036),(.23,.012)],mat='wood',col='#8a5636',sm=.4,caps=(0,0))
def lavender(m):
    r=m.rng; blades(m,9,.34,.014,.22,'#b9c79a',.35)
    for i in range(15): a=i*2.399; q=.27*math.sqrt((i+.5)/15); x,y=q*math.cos(a),q*math.sin(a); H=r.uniform(.34,.50); L=(x*.5,y*.5); m.loft([[(x+L[0]*t+w*math.cos(k*2.094),y+L[1]*t+w*math.sin(k*2.094),H*t) for k in range(3)] for t,w in ((.55,.012),(.72,.030),(1,.008))],'petal',shadec('#a98be0',r.uniform(-.12,.16)),.2,(0,0),noao=True)
def lupin(m,c='#c86fb8'):
    r=m.rng; blades(m,8,.36,.026,.16,'#a6c670',.5)
    for i in range(5): a=i*2.399; q=.05+.035*i; x,y=q*math.cos(a),q*math.sin(a); H=r.uniform(.62,.98); m.cyl(.008,.006,H,(x,y,-.03),n=3,mat='leaf',col='#8fb060',caps=(0,0),); m.cyl(0,0,0,(x,y,H*.45),n=5,vs=[(0,.03),(H*.10,.058),(H*.42,.034),(H*.58,.004)],mat='petal',col=shadec(c,r.uniform(-.1,.2)),sm=.15,caps=(0,0))
def lupin_blue(m): lupin(m,'#7f8fe6')
def sunflower(m):
    r=m.rng
    for i,(x,y,H) in enumerate(((0,0,1.75),(.28,.12,1.45),(-.22,.16,1.55))):
        m.cyl(.020,.014,H,(x,y,-.05),(.05,0,0),n=4,mat='leaf',col='#94b85c',caps=(0,0))
        for k in range(3): z=H*(.3+.2*k); a=k*2.4+i; m.push((x,y,z),(0,0,a)); m.add([(0,-.02,0),(.16,-.10,.05),(.34,0,-.03),(.16,.10,.05)],[(0,1,2,3),(3,2,1,0)],'leaf',lambda p,n,i_:(p.x,p.y),'#a9cb66',0,noao=True); m.pop()
        with m.push((x,y-H*.05-.05,H-.04),(1.25,0,r.uniform(-.4,.4))):
            n=9; m.add([(0,0,.01)]+[(math.cos(a)*q,math.sin(a)*q,.0) for j in range(2*n) for a,q in [(j*pi/n,.21 if j%2 else .10)]],[(0,1+j,1+(j+1)%(2*n)) for j in range(2*n)]+[(1+(j+1)%(2*n),1+j,0) for j in range(2*n)],'petal',lambda p,n_,i_:(p.x,p.y),'#ffc83a',.1,noao=True); m.cyl(.095,.07,.035,(0,0,.0),n=8,mat='petal',col='#8a5232',caps=(0,1))
def poppies(m):
    r=m.rng; blades(m,7,.30,.016,.20,'#a6c26a',.45)
    for i in range(6): a=i*2.399; q=.24*math.sqrt((i+.5)/6); x,y=q*math.cos(a),q*math.sin(a); H=r.uniform(.32,.50); m.cyl(.006,.005,H,(x,y,0),n=3,mat='leaf',col='#8fb060',caps=(0,0)); m.cyl(0,0,0,(x,y,H-.01),(r.uniform(-.3,.3),r.uniform(-.3,.3),0),n=6,vs=[(0,.012),(.035,.058),(.055,.066)],mat='petal',col=shadec('#ff5a3c',r.uniform(-.1,.1)),sm=.2,caps=(1,0)); m.cyl(.055,.02,.01,(x,y,H+.015),n=5,mat='petal',col='#5a2a30',caps=(0,1))
def mushrooms(m):
    for x,y,s in ((0,0,1),(.13,.05,.7),(-.09,.10,.55)): m.cyl(.022*s,.018*s,.10*s,(x,y,-.01),n=5,mat='cloth',col='#fff3e0',caps=(0,0)); m.cyl(0,0,0,(x,y,.08*s),n=8,vs=[(0,.074*s),(.03*s,.066*s),(.065*s,.034*s),(.075*s,.004)],mat='cloth',col='#e4553a',sm=.4,caps=(1,0)); [m.box((.016*s,.016*s,.008),(x+.042*s*math.cos(a),y+.042*s*math.sin(a),.08*s+.050*s),(0,.6,a),mat='cloth',col='#fff6ea') for a in (.4,2.3,4.4)]
def boulder(m):
    rock(m,.62,'#d3c7bb',(0,0,.12),(1.15,1,.72)); rock(m,.34,'#c8bcb2',(.66,-.26,.05),(1,1.1,.75)); m.icosphere(.46,(-.04,.04,max(v.z for v in m.v)-.16),1,'grass','#e4ecb4',.2,(.90,.82,.40),.14)
def boulder_b(m): rock(m,.50,'#d8cbbe',(0,0,.10),(1,1.25,.70)); rock(m,.26,'#cbbfb4',(-.50,.24,.04),(1,1,.8)); rock(m,.17,'#d6cabd',(.42,.42,.02),(1,1,.8))
def log(m):
    m.cyl(.20,.17,1.7,(-.85,0,.17),(0,pi/2,0),n=8,mat='wood',col='#94725a',sm=.2,caps=(1,1),jit=.05); m.cyl(.06,.05,.26,(.2,0,.30),(.5,.3,0),n=5,mat='wood',col='#94725a'); m.icosphere(.22,(-.35,.02,.30),1,'leaf','#a9c26a',.4,(1.7,.8,.35),.12); [m.cyl(.045,.06,.02,(.5+.14*i,-.17,.20+.05*i),(pi/2-.3,0,0),n=6,mat='cloth',col='#f0b070') for i in range(3)]
def stump(m): m.cyl(0,0,0,n=8,vs=[(-.1,.34),(.08,.27),(.34,.24)],mat='wood',col='#8d6c54',sm=.15,jit=.06); m.cyl(.225,.225,.012,(0,0,.34),n=8,mat='wood',col='#e2c49a')
# ------------------------------------------------------------------ in town
def orange_crate(m,c='#ff9a2e'):
    crate(m,.58,'#d0a070',h=.26); r=m.rng
    for i in range(15): x,y=((i%4)-1.5)*.125+r.uniform(-.01,.01),((i//4)-1.5)*.125+r.uniform(-.01,.01); fruit(m,(x,y,.24+r.uniform(0,.03)),.072,shadec(c,r.uniform(-.08,.08)))
    for x,y in ((-.07,-.05),(.08,.06)): fruit(m,(x,y,.345),.072,c)
    m.add([(.02,.02,.40),(.14,-.02,.42),(.20,.08,.40),(.08,.10,.41)],[(0,1,2,3),(3,2,1,0)],'leaf',lambda p,n,i:(p.x,p.y),'#8fbf5c',0,noao=True)
def lemon_crate(m): orange_crate(m,'#ffd84a')
def stall(m):
    """market stall: striped canvas roof, two steps of fruit"""
    W=2.7; D=1.5
    for x in (-W/2,W/2):
        for y,h in ((-D/2,2.12),(D/2,2.55)): m.box((.08,.08,h),(x,y,h/2),mat='wood',col='#a87850',jit=.008)
    n=8
    for i in range(n):
        a,b=-W/2-.14+(W+.28)*i/n,-W/2-.14+(W+.28)*(i+1)/n; c='#f08a34' if i%2 else '#fff4de'; y0,z0,y1,z1=-D/2-.42,1.98,D/2+.14,2.66; sag=lambda t:-.05*math.sin(pi*t)
        P=[(a,y0,z0+sag(i/n)),(b,y0,z0+sag((i+1)/n)),(b,y1,z1+sag((i+1)/n)),(a,y1,z1+sag(i/n))]; m.quad(P,'cloth',((0,0),(.2,0),(.2,1),(0,1)),c); m.quad([(p[0],p[1],p[2]-.03) for p in P][::-1],'cloth',((0,0),(.2,0),(.2,1),(0,1)),shadec(c,-.22)); q=[P[0],P[1],((a+b)/2,y0-.01,z0-.24)]; m.add(q,[(0,2,1),(0,1,2)],'cloth',lambda p,n_,i_:(p.x,p.z),c)
    m.box((W+.06,.06,.09),(0,-D/2,2.02),mat='wood',col='#8a5f42'); m.box((W+.06,.06,.09),(0,D/2,2.50),mat='wood',col='#8a5f42')
    m.box((W,.62,.07),(0,-.42,.62),(-.18,0,0),mat='wood',col='#c99a68',jit=.01); m.box((W,.52,.07),(0,.12,.92),(-.18,0,0),mat='wood',col='#c99a68',jit=.01); m.box((W-.05,1.05,.52),(0,-.12,.27),mat='wood',col='#4b93a0'); [m.box((.045,.02,.50),(-W/2+.2+i*.33,-.655,.28),mat='wood',col='#f3e8d4') for i in range(8)]
    r=m.rng; cols=['#ff9a2e','#ffd84a','#e4553a','#ff9a2e','#a9c860','#8a5fa8']
    for i,c in enumerate(cols):
        x=-1.12+i*.448
        for row,(y,z) in enumerate(((-.42,.66),(.12,.96))):
            m.box((.41,.46,.09),(x,y,z+.02),(-.18,0,0),mat='wood',col=shadec('#dfb888',r.uniform(-.1,.1)),jit=.005); cc=cols[(i+row*2)%6]
            for k in range(6): fruit(m,(x-.12+(k%3)*.12,y-.10+(k//3)*.17,z+.11+(-.02 if k<3 else .015)),.068,shadec(cc,r.uniform(-.1,.1)))
    m.box((.46,.03,.26),(.72,-.68,1.24),(-.1,0,0),mat='wood',col='#3c5a5c'); m.box((.30,.01,.03),(.72,-.70,1.29),(-.1,0,0),mat='cloth',col='#fff4de'); m.box((.22,.01,.03),(.70,-.70,1.21),(-.1,0,0),mat='cloth',col='#ffcf5a')
def flowercart(m):
    for x in (-.42,.42):
        with m.push((x,.12,.38),(0,pi/2,0)):
            m.tube([(math.cos(a)*.36,math.sin(a)*.36,0) for a in [i*pi/6 for i in range(13)]],.028,5,'wood','#8a5f42',.2,(0,0)); [m.box((.70,.035,.03),(0,0,0),(0,0,i*pi/3),mat='wood',col='#a87850') for i in range(3)]; m.cyl(.055,.055,.08,(0,0,-.04),n=7,mat='metal',col='#5a5f6c')
    m.box((.74,1.25,.06),(0,0,.56),mat='wood',col='#4b93a0',jit=.008); [m.box((.74,.04,.17),(0,s*.61,.66),mat='wood',col='#5aa3ae') for s in (-1,1)]; [m.box((.04,1.25,.17),(s*.35,0,.66),mat='wood',col='#5aa3ae') for s in (-1,1)]
    for s in (-.28,.28): m.plank((s,-.6,.60),(s,-1.35,.78),.05,.045,col='#a87850'); 
    m.box((.05,.05,.52),(0,-.52,.27),mat='wood',col='#8a5f42'); r=m.rng
    for i in range(11): x,y=-.22+(i%3)*.22,-.46+(i//3)*.30; m.icosphere(.15,(x,y,.78),0,'leaf','#a4c86a',.3,(1,1,.9),.15); [m.icosphere(.062,(x+.11*math.cos(a),y+.11*math.sin(a),.90+r.uniform(-.02,.05)),0,'petal',('#ff8fa8','#fff3e6','#ffcf4a','#b79af0')[(i*3+int(a))%4],.4,jit=.1) for a in (i,i+2.1,i+4.2)]
def bicycle(m,c='#d8553a'):
    for y in (-.52,.52):
        with m.push((0,y,.34),(0,pi/2,0)): m.tube([(math.cos(a)*.33,math.sin(a)*.33,0) for a in [i*pi/7 for i in range(15)]],.022,5,'metal','#4a4650',.3,(0,0)); [m.box((.62,.010,.010),(0,0,0),(0,0,i*pi/4),mat='metal',col='#d8d8dc') for i in range(4)]; m.cyl(.03,.03,.09,(0,0,-.045),n=6,mat='metal',col='#8a8d98')
    T=lambda a,b,r=.018,col=c:m.tube([a,b],r,5,'metal',col,.3)
    T((0,.52,.34),(0,.10,.34)); T((0,.52,.34),(0,.22,.74)); T((0,.10,.34),(0,.24,.84)); T((0,.10,.34),(0,-.36,.74)); T((0,.22,.74),(0,-.38,.80)); T((0,-.52,.34),(0,-.34,.96),.018); T((0,-.34,.96),(0,-.33,1.0)); m.tube([(-.26,-.20,1.0),(-.15,-.32,1.03),(.15,-.32,1.03),(.26,-.20,1.0)],.014,5,'metal','#c8c8cc'); [m.cyl(.02,.02,.10,(s*.24,-.24,1.0),(pi/2-.4,0,0),n=5,mat='wood',col='#6d4a3a') for s in (-1,1)]
    m.box((.15,.27,.06),(0,.25,.88),(.08,0,0),mat='wood',col='#6d4a3a',taper=(.7,.9),jit=.01); m.cyl(.07,.07,.02,(-.01,.10,.34),(0,pi/2,0),n=8,mat='metal',col='#c8c8cc'); m.box((.03,.06,.03),(.10,.02,.24),mat='metal',col='#4a4650'); m.box((.03,.06,.03),(-.10,.18,.45),mat='metal',col='#4a4650')
    with m.push((0,-.50,.80)): m.box((.32,.24,.20),(0,0,.02),mat='rope',col='#e8c890',taper=(1.15,1.15)); r=m.rng; [m.icosphere(.075,(r.uniform(-.12,.12),r.uniform(-.08,.08),.15),0,'petal' if i%2 else 'leaf',('#ff8fa8','#a4c86a','#ffcf4a')[i%3],.3) for i in range(6)]
def citruspot(m):
    m.cyl(0,0,0,n=9,vs=[(0,.21),(.10,.25),(.40,.32),(.42,.36),(.50,.36)],mat='plaster',col='#d07c50',sm=.15,caps=(0,0)); m.cyl(.31,.31,.02,(0,0,.44),n=9,mat='wood',col='#6a4c3c',caps=(0,1)); trunk(m,[(0,0,.42),(.02,.01,1.0),(0,0,1.35)],[.05,.04,.035],'#8a664c',5)
    S=[(.46,(0,0,1.62)),(.28,(.30,.06,1.46)),(.27,(-.26,-.14,1.48))]; crown(m,S,'#8cb866',lo='#87a59a'); r=m.rng
    for i in range(9): R,c=S[i%3]; a=i*2.4; e=-.3+.12*i; fruit(m,(c[0]+R*.97*math.cos(a)*math.cos(e),c[1]+R*.97*math.sin(a)*math.cos(e),c[2]+R*.82*math.sin(e)),.06)
def parasol(m,c1='#f08a34',c2='#fff4de'):
    m.cyl(.026,.026,2.45,n=6,mat='wood',col='#d8b48a',caps=(0,0)); m.cyl(.24,.20,.09,n=8,mat='stone',col='#e8dccb'); k=10; top=(0,0,2.62); P=[(1.38*math.cos(2*pi*i/k),1.38*math.sin(2*pi*i/k),2.12) for i in range(k)]; Q=[(1.36*math.cos(2*pi*i/k),1.36*math.sin(2*pi*i/k),1.96) for i in range(k)]; fl=lambda p,n,i_:(p.x,p.y)
    for i in range(k): a,b=P[i],P[(i+1)%k]; c=c1 if i%2 else c2; m.add([a,b,top],[(0,1,2)],'cloth',fl,c); m.add([a,b,(0,0,2.57)],[(2,1,0)],'cloth',fl,shadec(c,-.24)); d,e=Q[i],Q[(i+1)%k]; m.add([a,b,e,d],[(3,2,1,0),(0,1,2,3)],'cloth',lambda p,n,i_:(p.x+p.y,p.z),shadec(c,-.05))
    m.icosphere(.05,(0,0,2.65),0,'wood','#d8b48a')
def fountain(m):
    """village pump with a stone trough"""
    n=8; m.cyl(0,0,0,n=n,vs=[(0,.98),(.12,.98),(.14,.90),(.46,.88),(.48,.98),(.58,.98)],mat='stone',col='#f0e4d2',sm=.05,caps=(0,0)); m.cyl(0,0,0,n=n,vs=[(.58,.98),(.58,.80),(.30,.78)],mat='stone',col='#e4d6c4',caps=(0,0)); m.cyl(.79,.79,.01,(0,0,.46),n=n,mat='cloth',col='#6fc0c4',caps=(0,1))
    m.cyl(0,0,0,n=6,vs=[(.3,.24),(.62,.20),(1.25,.17),(1.32,.26),(1.42,.26),(1.62,.05)],mat='stone',col='#f0e4d2',sm=.05,caps=(0,1)); fruit(m,(0,0,1.72),.15); m.add([(.0,.02,1.86),(.12,-.02,1.93),(.20,.05,1.88),(.08,.08,1.87)],[(0,1,2,3),(3,2,1,0)],'leaf',lambda p,n_,i:(p.x,p.y),'#8fbf5c',0)
    for a in (0,pi/2,pi,3*pi/2): m.push(rot=(0,0,a)); m.tube([(.16,0,1.08),(.34,0,1.12),(.38,0,1.02)],.026,5,'metal','#7a8a90',.3); m.tube([(.38,0,1.0),(.44,0,.80),(.47,0,.47)],[.016,.022,.034],4,'cloth','#d8f4f2',.5,(0,0)); m.pop()
def signpost(m):
    m.cyl(.06,.05,2.35,(0,0,-.1),n=6,mat='wood',col='#94725a'); r=m.rng
    for z,a,w,c in ((2.0,.25,.86,'#e4603a'),(1.72,-2.5,.78,'#4b93a0'),(1.44,.9,.72,'#f0b84a')):
        with m.push((0,0,z),(0,0,a)): m.add([(-.06,-.05,-.10),(w-.14,-.05,-.10),(w,-.05,0),(w-.14,-.05,.10),(-.06,-.05,.10),(-.06,.0,-.10),(w-.14,.0,-.10),(w,.0,0),(w-.14,.0,.10),(-.06,.0,.10)],[(0,1,2,3,4),(9,8,7,6,5),(1,0,5,6),(2,1,6,7),(3,2,7,8),(4,3,8,9),(0,4,9,5)],'wood',lambda p,n,i:(p.x*.45,p.z*.45+.3),c); m.box((w*.55,.006,.035),(w*.40,-.055,0),mat='cloth',col='#fff4de')
    m.icosphere(.08,(0,0,2.30),0,'cloth','#ff9a2e',.6,jit=0); m.icosphere(.20,(.03,-.05,-.02),0,'rock','#cfc4ba',.1,(1.3,1,.7),.15)
def mailbox(m): m.cyl(.045,.04,1.0,n=6,mat='metal',col='#3f5a5f'); m.box((.34,.24,.42),(0,0,1.18),mat='metal',col='#e4553a',jit=.004); m.cyl(.17,.17,.24,(0,.12,1.39),(pi/2,0,0),n=8,mat='metal',col='#e4553a'); m.box((.22,.012,.03),(0,-.125,1.30),mat='metal',col='#5a2a30'); m.box((.18,.012,.10),(0,-.125,1.10),mat='cloth',col='#fff4de')
def barrelbloom(m):
    barrel(m,.30,.46,'#b0764c'); r=m.rng; m.cyl(.25,.25,.02,(0,0,.44),n=9,mat='wood',col='#6a4c3c'); [m.icosphere(.17,(.14*math.cos(i*1.6),.14*math.sin(i*1.6),.54),0,'leaf','#9cc468',.3,jit=.15) for i in range(4)]
    for i in range(13): a=i*2.4; q=.27*math.sqrt((i+.5)/13); m.icosphere(.062,(q*math.cos(a),q*math.sin(a),.72-q*.5),0,'petal',('#ff7f8f','#fff3e6','#ffcf4a')[i%3],.4,jit=.1)
def netfloats(m):
    """rope with glass and cork floats, hung on a wall (wall at y=0)"""
    P=[(-1.1+2.2*t,-.06,-.34*math.sin(pi*t)) for t in [i/8 for i in range(9)]]; m.tube(P,.014,4,'rope','#e8d2a8',.3)
    for i,p in enumerate(P[1:-1]): m.icosphere((.11,.085,.10)[i%3],(p[0],-.10,p[2]-.12),1 if i%3==0 else 0,'cloth',('#e4553a','#6fc0b4','#ffcf4a','#fff4de')[i%4],.6,jit=0)
def oarrack(m):
    m.box((1.5,.06,.08),(0,.03,1.25),mat='wood',col='#8a5f42'); 
    for i,x in enumerate((-.55,-.25,.1,.42)): m.push((x,-.06,0),(.08,.03*(i-1.5),0)); m.cyl(.022,.022,1.45,(0,0,.45),n=5,mat='wood',col='#e0c096'); m.box((.15,.025,.50),(0,0,.25),mat='wood',col=('#e4603a','#4b93a0','#fff0d0','#f0b84a')[i],taper=(.75,1)); m.pop()
def barrow(m):
    m.box((.55,.75,.28),(0,.05,.45),mat='wood',col='#5f9a72',taper=(1.2,1.12),jit=.01); m.push((0,-.62,.19),(0,pi/2,0)); m.cyl(.19,.19,.07,(0,0,-.035),n=9,mat='wood',col='#6d5140'); m.pop(); [m.plank((s*.10,-.62,.22),(s*.30,.95,.52),.05,.045,col='#a87850') for s in (-1,1)]; [m.box((.05,.05,.36),(s*.24,.34,.18),mat='wood',col='#8a5f42') for s in (-1,1)]; [m.icosphere(.19,(-.12+.24*(i%2),-.10+.16*i,.62),0,'leaf','#a4c86a',.3,jit=.15) for i in range(3)]; r=m.rng; [fruit(m,(r.uniform(-.2,.2),r.uniform(-.2,.3),.70+r.uniform(0,.06)),.07) for i in range(8)]
def lantern(m):
    """paper lantern on its hook, for strings across the square"""
    m.cyl(0,0,0,(0,0,-.34),n=7,vs=[(0,.05),(.05,.12),(.13,.15),(.21,.12),(.26,.05)],mat='lampglass',col='#ffcf86',sm=.4,caps=(1,1)); m.cyl(.055,.055,.03,(0,0,-.09),n=6,mat='wood',col='#7a4a3a'); m.cyl(.006,.006,.08,(0,0,-.07),n=3,mat='rope',col='#e8d2a8',caps=(0,0))
def fishbox(m):
    crate(m,.60,'#7f9fa3',h=.20); m.box((.54,.54,.03),(0,0,.14),mat='cloth',col='#e4f2f4'); r=m.rng
    for i in range(5): m.push((-.18+.09*i,r.uniform(-.03,.03),.18),(0,0,r.uniform(-.15,.15))); m.loft([[(w*math.cos(a),y,w*1.1*math.sin(a)*.8) for a in [k*pi/3 for k in range(6)]] for y,w in ((-.22,.006),(-.15,.034),(-.02,.044),(.13,.018),(.15,.012))],'cloth',lambda i:'#8fb0c0' if i%6 in (0,1,2) else '#e8eef0',.4); m.add([(0,.15,0),(0,.22,.05),(0,.22,-.05)],[(0,1,2),(2,1,0)],'cloth',lambda p,n,i:(p.y,p.z),'#7a9aac'); m.pop()
# ------------------------------------------------------------------ on the hills
def fence(m,L=2.2):
    for x in (-L/2,L/2): m.cyl(.055,.045,1.0,(x,0,-.12),n=5,mat='wood',col='#a08468',jit=.08)
    for z in (.36,.70): m.plank((-L/2-.06,-.05,z+m.rng.uniform(-.03,.03)),(L/2+.06,-.05,z+m.rng.uniform(-.03,.03)),.11,.035,col=shadec('#b89a7a',m.rng.uniform(-.1,.1)),up=(0,-1,0),jit=.08)
def millbody(m):
    """white tower mill with a wooden cap; the sails are a part of their own"""
    n=8; m.cyl(0,0,0,n=n,vs=[(-.8,2.15),(.5,2.05),(.54,1.90)],mat='stone',col='#efe2cf',caps=(0,0),phase=.5); m.cyl(0,0,0,n=n,phase=.5,vs=[(.5,1.95),(3.0,1.68),(5.6,1.40)],mat='plaster',col='#fff6e6',sm=.05,caps=(0,0)); m.cyl(1.52,1.56,.18,(0,0,5.55),n=n,phase=.5,mat='wood',col='#8a5f42')
    m.cyl(0,0,0,(0,0,5.73),n=n,phase=.5,vs=[(0,1.62),(.55,1.38),(1.15,.85),(1.55,.06)],mat='roof',col='#e07a4c',sm=.08,caps=(0,0)); m.box((.66,1.3,.62),(0,-1.18,6.14),mat='wood',col='#8a5f42',jit=.02); m.icosphere(.10,(0,0,7.36),0,'metal','#d9a94a')
    m.box((1.0,.22,1.95),(0,-1.85,.98),(-.04,0,0),mat='wood',col='#f3e8d4'); m.box((.80,.26,1.80),(0,-1.86,.92),(-.04,0,0),mat='wood',col='#4b93a0'); m.box((.05,.06,.05),(.28,-2.0,.95),mat='metal',col='#d9a94a')
    for a,z,q in ((0,3.5,1.62),(pi/2,2.6,1.72),(-pi/2,3.9,1.58),(pi,2.6,1.72)): m.push(rot=(0,0,a)); q=.924*lerp(1.68,1.40,(z-3)/2.6)+(.05 if z<3 else 0); m.box((.62,.12,.80),(0,-q,z),(-.10,0,0),mat='wood',col='#f3e8d4'); m.box((.46,.15,.64),(0,-q,z),(-.10,0,0),mat='cloth',col='#4a6a78'); m.box((.05,.18,.64),(0,-q,z),(-.10,0,0),mat='wood',col='#f3e8d4'); m.pop()
def millsails(m):
    """turns around its Y axis"""
    m.cyl(.15,.12,1.1,(0,.80,0),(pi/2,0,0),n=8,mat='wood',col='#6d5140')
    for k in range(4):
        with m.push(rot=(0,k*pi/2,0)):
            m.box((.12,.10,4.1),(0,-.10,2.05),mat='wood',col='#8a5f42'); [m.box((.82,.04,.05),(.36,-.13,.75+.42*i),mat='wood',col='#b08a64') for i in range(9)]; m.box((.045,.04,3.45),(.75,-.13,2.42),mat='wood',col='#b08a64'); P=[(.07,-.165,.78),(.74,-.165,.78),(.74,-.165,4.05),(.07,-.165,4.05)]; m.quad(P,'cloth',((0,0),(.5,0),(.5,2),(0,2)),'#fff4de' if k%2 else '#f4a65a',two=True)
def haystack(m): m.cyl(0,0,0,n=9,vs=[(-.1,1.0),(.5,1.12),(1.1,.86),(1.6,.40),(1.85,.06)],mat='rope',col='#ffe09a',sm=.12,caps=(0,0),jit=.05); m.cyl(.03,.02,2.2,n=5,mat='wood',col='#8a5f42')
def beehive(m):
    for z,s in ((.18,.44),(.43,.42),(.66,.40)): m.box((s,s,.23),(0,0,z+.10),mat='wood',col=('#fff0d0','#ffd070','#fff0d0')[int(z*4)%3],jit=.006)
    m.box((.54,.54,.07),(0,0,.92),mat='metal',col='#8fb0b4'); [m.box((.05,.05,.24),(x,y,.08),mat='wood',col='#8a5f42') for x in (-.17,.17) for y in (-.17,.17)]; m.box((.18,.05,.03),(0,-.23,.22),mat='wood',col='#5a4038')
def scarecrow(m):
    m.cyl(.045,.04,1.9,(0,0,-.1),n=5,mat='wood',col='#94725a'); m.box((1.55,.06,.06),(0,0,1.32),(0,.04,0),mat='wood',col='#94725a'); m.box((.52,.24,.62),(0,0,1.10),mat='cloth',col='#d8674a',taper=(.85,.9),jit=.03); [m.box((.50,.17,.20),(s*.48,0,1.31),(0,s*.05,0),mat='cloth',col='#d8674a',jit=.02) for s in (-1,1)]; [m.box((.22,.10,.05),(s*.80,0,1.30),(0,0,.2*s),mat='rope',col='#ffe09a',jit=.02) for s in (-1,1)]
    m.icosphere(.17,(0,0,1.62),1,'cloth','#f2dcb0',.5,(1,.95,1.05),.03); m.cyl(.34,.31,.03,(0,0,1.70),(.06,0,0),n=9,mat='rope',col='#e8bc68'); m.cyl(.19,.13,.18,(0,0,1.72),(.06,0,0),n=8,mat='rope',col='#e8bc68'); [m.box((.03,.02,.03),(s*.06,-.165,1.64),mat='cloth',col='#4a3a3a') for s in (-1,1)]; m.box((.62,.10,.10),(0,0,.78),mat='rope',col='#ffe09a',jit=.03)
def picnic(m):
    k=6
    for i in range(k):
        for j in range(k): x,y=-.9+i*.3,-.75+j*.25; m.quad([(x,y,.03+.012*((i*3+j)%2)),(x+.3,y,.03),(x+.3,y+.25,.03+.010*((i+j)%3)),(x,y+.25,.03)],'cloth',((0,0),(.2,0),(.2,.2),(0,.2)),'#e4603a' if (i+j)%2 else '#fff4de',noao=True)
    m.box((.46,.32,.24),(.35,.25,.16),mat='rope',col='#d8a868',taper=(1.1,1.1)); m.tube([(.15,.25,.28),(.22,.25,.48),(.48,.25,.48),(.55,.25,.28)],.018,5,'rope','#c08a50'); fruit(m,(-.2,.1,.10),.07); fruit(m,(-.05,.18,.10),.07); m.cyl(.045,.045,.22,(-.45,.3,.04),n=7,mat='cloth',col='#6fa07a'); m.cyl(.018,.018,.09,(-.45,.3,.26),n=5,mat='cloth',col='#6fa07a'); m.cyl(.13,.10,.02,(-.35,-.25,.04),n=9,mat='plaster',col='#8fb8d8')
def sheepbody(m):
    r=m.rng; S=[(.30,(0,.02,.52)),(.25,(0,-.22,.54)),(.25,(0,.26,.52)),(.20,(.14,.05,.60)),(.20,(-.14,-.05,.60))]; i0=len(m.f); [m.icosphere(R,c,1,'petal','#fff6e6',.35,(.95,1.05,.92),.09) for R,c in S]; drop_inside(m,i0,[(R,c,.92) for R,c in S]); tone(m,i0,.25,.85,'#c8bccb','#ffffff'); [m.cyl(.040,.032,.34,(x,y,0),n=5,mat='cloth',col='#4a4048',caps=(1,0)) for x in (-.13,.13) for y in (-.24,.22)]; m.icosphere(.07,(0,.50,.56),0,'petal','#fff6e6',.4)
def sheephead(m):
    """hangs at the neck; looks along -Y"""
    m.loft([[(w*math.cos(a),y,z+h*math.sin(a)) for a in [k*pi/3+pi/6 for k in range(6)]] for y,w,h,z in ((.04,.085,.10,.02),(-.10,.092,.10,.02),(-.22,.066,.066,-.03),(-.27,.045,.045,-.05))],'cloth','#57494f',.35); m.icosphere(.11,(0,.0,.09),0,'petal','#fff6e6',.4,(1,1,.8)); [m.add([(s*.07,-.02,.05),(s*.20,-.03,.03),(s*.09,-.10,.02)],[(0,1,2),(2,1,0)],'cloth',lambda p,n,i:(p.x,p.y),'#6a5a60') for s in (-1,1)]; [m.icosphere(.016,(s*.075,-.15,.045),0,'cloth','#fff6ea',jit=0) for s in (-1,1)]
def farmhouse(m,w='#fff2dc',rf='#d8623e'):
    """a cottage for the far slopes and islands: silhouette, roof, a few windows"""
    m.box((5.4,3.9,3.2),(0,0,1.2),mat='plaster',col=w); m.box((5.6,4.1,.9),(0,0,-.2),mat='stone',col='#efe2cf'); R=[(-3.1,-2.35,2.55),(3.1,-2.35,2.55),(3.1,2.35,2.55),(-3.1,2.35,2.55),(-3.05,0,4.75),(3.05,0,4.75)]; m.add(R,[(0,1,5,4),(2,3,4,5)],'roof',lambda p,n,i:(p.x*.42,p.z*.6),rf); m.add(R,[(4,5,1,0),(5,4,3,2)],'wood',m.boxuv('wood'),'#8a6a52'); m.add([(-2.7,-1.95,2.79),(-2.7,1.95,2.79),(-2.7,0,4.6),(2.7,-1.95,2.79),(2.7,1.95,2.79),(2.7,0,4.6)],[(1,0,2),(3,4,5)],'plaster',m.boxuv('plaster'),w); m.box((.6,.6,1.6),(1.5,.5,4.5),mat='stone',col='#e9cdb8'); m.box((.9,.10,1.9),(-.6,-1.97,.95),mat='wood',col='#4b93a0')
    for x,z in ((-1.9,1.5),(.9,1.5),(2.0,1.5)): m.box((.80,.08,.95),(x,-1.97,z),mat='wood',col='#fff6e6'); m.box((.62,.10,.76),(x,-1.98,z),mat='cloth',col='#4a6a78')
def farmhouse_b(m): farmhouse(m,'#e8a07c','#8a94b4')
# ------------------------------------------------------------------ on the beach
def hut(m,c='#e4603a'):
    """striped bathing hut on short stilts"""
    W,D,H=1.9,2.0,2.05
    for x in (-.8,.8):
        for y in (-.85,.85): m.box((.12,.12,.75),(x,y,.02),mat='wood',col='#a08468')
    m.box((W+.16,D+.5,.09),(0,-.16,.42),mat='wood',col='#d2b48c',jit=.006); n=8
    for k in range(4):
        w,d=(W,D) if k%2==0 else (D,W); nn=n
        with m.push((0,0,.46),(0,0,k*pi/2)):
            for i in range(nn):
                a,b=-w/2+w*i/nn,-w/2+w*(i+1)/nn; zt=lambda x:H+(.72*(1-abs(x)/(w/2)) if k%2==0 else 0); cc=c if i%2 else '#fff4de'; m.add([(a,-d/2,0),(b,-d/2,0),(b,-d/2,zt(b)),(a,-d/2,zt(a))],[(0,1,2,3)],'wood',lambda p,n_,i_,o=i:(p.z*.45,(o%8+.1+.8*((p.x-a)/(b-a)))/8),cc)
    L=D/2+.24; e=W/2+.22
    for s in (-1,1): P=[(0,-L-.1,H+1.24),(s*e,-L-.1,H+.36),(s*e,L,H+.36),(0,L,H+1.24)]; P=P if s>0 else P[::-1]; m.add(P,[(0,1,2,3)],'roof',lambda p,n_,i:(p.y*.42,p.x*.5),shadec(c,-.10) if fnormal([V(q) for q in P]).z>0 else c); Q=[(x,y,z-.08) for x,y,z in P][::-1]; m.add(Q,[(0,1,2,3)],'wood',lambda p,n_,i:(p.y*.45,p.x*.45),'#c8a88a'); m.plank((0,-L-.12,H+1.22),(s*(e+.02),-L-.12,H+.33),.17,.05,col='#fff6e6',up=(0,-1,0)); m.plank((0,L+.02,H+1.22),(s*(e+.02),L+.02,H+.33),.17,.05,col='#fff6e6',up=(0,1,0))
    m.box((.92,.08,1.72),(0,-D/2-.03,1.34),mat='wood',col='#fff6e6'); m.box((.76,.10,1.62),(0,-D/2-.04,1.30),mat='wood',col=shadec(c,-.18)); m.cyl(.13,.13,.03,(0,-D/2-.08,1.78),(pi/2,0,0),n=9,mat='cloth',col='#fff6e6'); m.icosphere(.03,(.28,-D/2-.11,1.25),0,'metal','#d9a94a'); [m.box((.9,.26,.06),(0,-D/2-.60-.24*i,.26-.15*i),mat='wood',col='#d2b48c') for i in range(2)]; m.icosphere(.10,(0,-L-.10,H+1.36),0,'cloth','#ffcf4a',.5,jit=0)
def hut_teal(m): hut(m,'#4b93a0')
def hut_yellow(m): hut(m,'#f0b03c')
def hut_pink(m): hut(m,'#ee8a86')
def deckchair(m,c='#4b93a0'):
    for s in (-.30,.30): m.plank((s,-.50,.05),(s,.55,.92),.05,.04,col='#c79a6a',up=(1,0,0)); m.plank((s,.48,.05),(s,-.42,.52),.05,.04,col='#c79a6a',up=(1,0,0))
    P=[(-.42,.42),(-.18,.27),(.10,.33),(.35,.62),(.53,.92)]; n=5
    for i in range(n):
        a,b=-.27+.54*i/n,-.27+.54*(i+1)/n; col=c if i%2 else '#fff4de'; vs=[(x,y,z) for y,z in P for x in (a,b)]; F=[(2*j,2*j+1,2*j+3,2*j+2) for j in range(4)]; m.add(vs,F+[f[::-1] for f in F],'cloth',lambda p,n_,i_:(p.x,p.y),col,.3)
    [m.box((.64,.04,.04),(0,y,z),mat='wood',col='#c79a6a') for y,z in ((-.42,.44),(.53,.93))]
def deckchair_red(m): deckchair(m,'#e4603a')
def surfboard(m,c='#f0b03c'):
    P=[(-1.0,.02,.10),(-.8,.15,.03),(-.3,.25,0),(.4,.24,.01),(.85,.13,.06),(1.05,.015,.13)]; m.loft([[(w,y,z+.02),(w*.6,y,z+.045),(-w*.6,y,z+.045),(-w,y,z+.02),(-w*.6,y,z-.01),(w*.6,y,z-.01)] for y,w,z in P],'cloth',lambda i:c if i%6 in (0,2) else '#fff4de',.3); m.box((.035,1.9,.012),(0,0,.052),mat='cloth',col=shadec(c,-.25)); m.add([(0,-.85,0),(0,-.62,0),(0,-.86,-.17)],[(0,1,2),(2,1,0)],'cloth',lambda p,n,i:(p.y,p.z),shadec(c,-.25))
def beachball(m):
    n=6; R=.20
    for i in range(n):
        a,b=2*pi*i/n,2*pi*(i+1)/n; L=[-pi/2,-.7,0,.7,pi/2]; vs=[(R*math.cos(e)*math.cos(t),R*math.cos(e)*math.sin(t),R+R*math.sin(e)) for e in L for t in (a,b)]; m.add(vs,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(4)],'cloth',lambda p,n_,i_:(p.x,p.y),('#e4603a','#fff4de','#4b93a0','#fff4de','#ffcf4a','#fff4de')[i],.9)
def watchtower(m):
    """lifeguard's high chair"""
    for sx in (-1,1):
        for sy in (-1,1): m.plank((sx*.72,sy*.65,-.15),(sx*.46,sy*.42,1.95),.09,.09,col='#fff0d8')
    for z,q in ((.55,.66),(1.15,.58)): [m.plank((-q,s*q*.91,z),(q,s*q*.91,z),.07,.04,col='#fff0d8',up=(0,1,0)) for s in (-1,1)]
    m.box((1.2,1.1,.08),(0,0,1.98),mat='wood',col='#e4603a',jit=.006); m.box((.72,.06,.75),(0,.42,2.42),(.12,0,0),mat='wood',col='#e4603a'); m.box((.72,.46,.07),(0,.18,2.32),mat='wood',col='#fff0d8'); [m.cyl(.025,.025,1.75,(s*.54,.48,2.0),n=5,mat='wood',col='#fff0d8') for s in (-1,1)]; m.add([(-.75,.60,3.62),(.75,.60,3.62),(.75,-.55,3.42),(-.75,-.55,3.42)],[(0,1,2,3),(3,2,1,0)],'cloth',lambda p,n,i:(p.x,p.y),'#ffcf4a'); [m.plank((s*.20,-.80,-.1),(s*.18,-.50,1.95),.06,.04,col='#fff0d8',up=(1,0,0)) for s in (-1,1)]; [m.box((.40,.05,.05),(0,-.78+.055*i,.12+.38*i),mat='wood',col='#fff0d8') for i in range(5)]
def shells(m):
    r=m.rng
    for x,y,a,c in ((0,0,.3,'#ffe0cc'),(.22,.10,1.9,'#f6c0a8'),(-.18,.16,4,'#fff0dc')):
        with m.push((x,y,.012),(.25,0,a)): n=5; m.add([(0,0,.0)]+[(.07*math.cos(t)*1.0,.075*math.sin(t),.012*(i%2)) for i,t in enumerate([.25+i*(pi-.5)/n for i in range(n+1)])]+[(0,.03,.035)],[(0,i+1,n+2) for i in range(0)]+[(0,1+i,2+i) for i in range(n)],'cloth',lambda p,n_,i:(p.x,p.y),c,.0,noao=True)
    with m.push((.05,-.24,.01),(0,0,.4)): m.add([(0,0,.035)]+[(q*math.cos(i*pi/5),q*math.sin(i*pi/5),0) for i in range(10) for q in [.13 if i%2==0 else .045]],[(0,1+i,1+(i+1)%10) for i in range(10)],'cloth',lambda p,n,i:(p.x,p.y),'#f08a5c',.1,noao=True)
def campfire(m):
    r=m.rng; [m.icosphere(.13,(.46*math.cos(a),.46*math.sin(a),.04),0,'rock',shadec('#cfc4ba',r.uniform(-.1,.1)),.1,jit=.15) for a in [i*2*pi/9 for i in range(9)]]; [m.cyl(.05,.045,.62,(.26*math.cos(a),.26*math.sin(a),.02),(0,-.95,a),n=5,mat='wood',col='#6a4a3c') for a in (0,2.1,4.2)]; m.cyl(.30,.30,.012,(0,0,.005),n=8,mat='cloth',col='#4a4048',caps=(0,1)); m.cyl(0,0,0,(0,0,.06),n=5,vs=[(0,.10),(.12,.13),(.30,.06),(.42,.004)],mat='lampglass',col='#ff9c3a',caps=(0,0),jit=.15)
def dunefence(m):
    r=m.rng; P=[(-1.1+.2*i,.05*math.sin(i*.8)) for i in range(12)]
    for x,y in P: m.box((.06,.022,r.uniform(.72,.92)),(x,y,.34),(r.uniform(-.06,.06),r.uniform(-.07,.07),0),mat='wood',col=shadec('#c8b096',r.uniform(-.14,.08)))
    for z in (.26,.56): m.tube([(x,y-.02,z) for x,y in P[::2]+[P[-1]]],.010,3,'rope','#e8d2a8',.2,(0,0))
def driftwood(m): m.tube([(-.9,0,.06),(-.3,.12,.12),(.35,.02,.10),(.95,.18,.22)],[.05,.10,.08,.03],6,'wood','#d2c2b0',.2); m.tube([(.2,.05,.10),(.42,-.28,.30),(.40,-.46,.46)],[.05,.035,.015],5,'wood','#d2c2b0',.2); m.tube([(-.35,.1,.12),(-.5,.36,.24)],[.045,.015],5,'wood','#d2c2b0',.2)
def wreck(m):
    """ribs of an old boat in the sand"""
    m.plank((0,-3.0,.05),(0,2.8,.02),.26,.24,col='#8a7462',jit=.03)
    for i in range(7):
        y=-2.5+i*.82; w=1.35*math.sin(pi*(i+1.1)/8.4); h=(1.55,1.35,.8,1.25,1.1,.7,1.2)[i]
        for s in (-1,1): hh=h*(1 if (i+s)%3 else .55); m.tube([(0,y,.08),(s*w*.62,y,.16),(s*w,y,.55+hh*.3),(s*w*1.02,y,.35+hh)],[.085,.085,.075,.055],5,'wood',shadec('#94806c',m.rng.uniform(-.15,.1)),.05)
    for s,z,a,b in ((1,.62,-2.3,.4),(-1,.60,-.9,2.4),(1,1.02,-2.3,-.7)): m.plank((s*1.12,a,z),(s*1.30,b,z),.22,.05,col='#a08a74',up=(s,0,0),jit=.05)
    m.tube([(0,-2.9,.1),(0,-3.4,.8),(0,-3.6,1.9)],[.12,.10,.07],6,'wood','#8a7462',.05)
def crab(m):
    m.icosphere(.10,(0,0,.08),1,'cloth','#f0683c',.4,(1.35,.95,.62),.03); [m.icosphere(.018,(s*.035,-.085,.145),0,'cloth','#2c2430',jit=0) for s in (-1,1)]
    for s in (-1,1):
        for i in range(3): a=-.5+i*.45; m.tube([(s*.09,.02+a*.08,.08),(s*.19,.03+a*.14,.12),(s*.25,.03+a*.20,.0)],[.013,.012,.005],4,'cloth','#d8562e',.3)
        m.tube([(s*.10,-.05,.08),(s*.18,-.13,.10)],.016,4,'cloth','#d8562e'); m.icosphere(.05,(s*.17,-.18,.11),0,'cloth','#f0683c',.3,(.8,1.2,.7),.0); m.add([(s*.15,-.21,.12),(s*.135,-.29,.12),(s*.19,-.23,.12)],[(0,1,2),(2,1,0)],'cloth',lambda p,n,i:(p.x,p.y),'#fff0dc')
def kite(m): P=[(0,0,.62),(.42,0,.12),(0,0,-.75),(-.42,0,.12),(0,-.09,.10)]; C=['#e4603a','#ffcf4a','#4b93a0','#fff4de']; [m.add([P[i],P[(i+1)%4],P[4]],[(0,1,2),(2,1,0)],'cloth',lambda p,n,i_:(p.x,p.z),C[i],0,noao=True) for i in range(4)]; [m.add([(0,.02,-.80-.28*i),(.10,.02,-.90-.28*i),(0,.02,-.92-.28*i),(-.10,.02,-.90-.28*i)],[(0,1,2,3),(3,2,1,0)],'cloth',lambda p,n,i_:(p.x,p.z),C[i%4],0,noao=True) for i in range(5)]
# ------------------------------------------------------------------ on and in the water, in the air
def raft(m):
    [m.plank((-1.3,-1.05+.30*i,.22),(1.3,-1.05+.30*i,.22),.27,.07,col=shadec('#d2b48c',m.rng.uniform(-.12,.1)),jit=.02) for i in range(8)]; [m.cyl(.24,.24,2.3,(x,1.15,-.02),(pi/2,0,0),n=8,mat='wood',col='#4b93a0') for x in (-.95,.95)]; [m.tube([(s*.22+.0,-1.12,-.5),(s*.22,-1.16,.62),(s*.22,-.92,.80),(s*.22,-.70,.26)],.024,5,'metal','#e8e8ea',.4) for s in (-1,1)]; [m.box((.44,.05,.04),(0,-1.14,z),mat='metal',col='#e8e8ea') for z in (-.2,.10)]; m.tube([(.4+.24*math.cos(a),.3+.24*math.sin(a),.31) for a in [i*pi/6 for i in range(13)]],.07,6,'cloth','#ff8f5c',.6,(0,0))
def lobsterbuoy(m): buoy(m,'#e4603a','#fff4de',.17)
def sailboat(m,c='#e4603a',s1='#fff6e6',s2='#f4a65a'):
    st=[(-2.6,.62,.25,.80),(-1.4,.95,-.05,.72),(.4,1.0,-.10,.74),(1.9,.60,.10,.92),(2.9,.03,.62,1.15)]; m.loft([[(-w,-y,s),(-w*.72,-y,b+.12),(0,-y,b-.12),(w*.72,-y,b+.12),(w,-y,s)] for y,w,b,s in st],'wood',lambda i:c,.15,(1,0),close=False); m.loft([[(-w*.97,-y,s-.02),(w*.97,-y,s-.02)] for y,w,b,s in st],'wood','#d2b48c',0,(0,0),close=False); m.box((1.0,1.5,.42),(0,-.3,.98),mat='wood',col='#fff6e6',taper=(.85,.85)); m.cyl(.055,.035,6.4,(0,-.55,.7),n=5,mat='wood',col='#c79a6a'); m.tube([(0,-.5,1.55),(0,2.2,1.45)],.035,5,'wood','#c79a6a')
    f=lambda p,n,i:(p.y*.3,p.z*.3); m.add([(.0,-.45,1.7),(.22,1.0,1.62),(.05,2.15,1.60),(.16,.95,3.7),(.0,-.45,6.9)],[(0,1,3),(1,2,3),(0,3,4),(3,2,4)]+[(3,1,0),(3,2,1),(4,3,0),(4,2,3)],'cloth',f,s1,.4,noao=True); m.add([(0,-.75,6.2),(0,-2.75,1.25),(.24,-1.5,1.4),(.10,-.75,1.45)],[(0,1,2),(0,2,3),(2,1,0),(3,2,0)],'cloth',f,s2,.4,noao=True); m.add([(0,-.55,7.1),(0,-.10,7.25),(0,-.55,7.4)],[(0,1,2),(2,1,0)],'cloth',f,c,0,noao=True)
def sailboat_b(m): sailboat(m,'#4b93a0','#fff6e6','#fff6e6')
def balloon(m):
    n=12; P=[(-3.6,.55),(-2.9,1.15),(-1.4,2.35),(.3,3.05),(1.9,2.95),(3.1,2.05),(3.75,.75),(3.85,.05)]; C=['#ff8f34','#fff4de','#ff8f34','#ffcf4a']; m.loft([[(q*math.cos(2*pi*i/n),q*math.sin(2*pi*i/n),z+6.2) for i in range(n)] for z,q in P],'cloth',lambda i:C[(i%n)%4],.35,(0,0)); m.cyl(3.08,3.06,.35,(0,0,6.3),n=n,mat='cloth',col='#4b93a0',caps=(0,0)); [m.tube([(.38*sx,.38*sy,.95),(.45*sx,.45*sy,2.65)],.018,3,'rope','#e8d2a8') for sx in (-1,1) for sy in (-1,1)]; m.box((.95,.95,.80),(0,0,.55),mat='rope',col='#c8935a',taper=(1.08,1.08)); m.box((1.10,1.10,.09),(0,0,.97),mat='wood',col='#8a5f42'); m.cyl(.10,.03,.5,(0,0,1.85),n=5,mat='lampglass',col='#ffb04a')
def duck(m,c='#fff6e6',hd='#fff6e6',s=1):
    with m.push(scale=s): m.loft([[(w*math.cos(a),-y,z+h*math.sin(a)) for a in [k*pi/3+pi/6 for k in range(6)]] for y,w,h,z in ((-.27,.012,.012,.15),(-.19,.075,.055,.09),(-.02,.125,.085,.06),(.13,.10,.075,.06),(.20,.03,.03,.09))],'cloth',c,.4); m.tube([(0,-.13,.09),(0,-.18,.20),(0,-.19,.25)],[.05,.038,.04],6,'cloth',hd,.4); m.icosphere(.058,(0,-.205,.275),1,'cloth',hd,.5,jit=0); m.box((.05,.075,.02),(0,-.275,.262),mat='cloth',col='#f59a30',taper=(.8,.8)); [m.icosphere(.009,(s_*.040,-.236,.288),0,'cloth','#1c1c24',jit=0) for s_ in (-1,1)]
def drake(m): duck(m,'#cfc4b8','#3f7a5c'); m.cyl(.046,.046,.018,(0,-.178,.185),n=6,mat='cloth',col='#fff6e6',caps=(0,0))
def duckling(m): duck(m,'#ffd75a','#ffd75a',.55)
def dolphin(m):
    """swims along -Y"""
    st=[(-1.15,.02,.02,.10),(-.98,.13,.12,.06),(-.6,.25,.26,.02),(-.05,.29,.31,0),(.5,.19,.22,.0),(.95,.07,.09,.0),(1.15,.03,.035,.0)]; m.loft([[(w*math.cos(a),y,z+h*math.sin(a)) for a in [k*pi/4+pi/8 for k in range(8)]] for y,w,h,z in st],'cloth',lambda i:'#5f8fae' if i%8 in (0,1,2,7) else ('#8fb4c8' if i%8 in (3,6) else '#f2f6f4'),.55); m.loft([[(w*math.cos(a),y,-.05+h*math.sin(a)) for a in [k*pi/2+pi/4 for k in range(4)]] for y,w,h in ((-1.02,.075,.06),(-1.30,.045,.035),(-1.38,.012,.012))],'cloth','#6f9cb8',.5); f=lambda p,n,i:(p.x,p.y); fin=lambda P:m.add(P,[(0,1,2),(2,1,0)],'cloth',f,'#4f7f9e',0); fin([(0,-.05,.28),(0,.42,.24),(0,.34,.62)]); [fin([(s*.22,-.45,-.08),(s*.22,-.18,-.10),(s*.55,-.08,-.24)]) for s in (-1,1)]; [m.add([(0,1.02,.0),(s*.46,1.42,.0),(0,1.24,0)],[(0,1,2),(2,1,0)],'cloth',f,'#4f7f9e',0) for s in (-1,1)]; [m.icosphere(.02,(s*.165,-.86,.08),0,'cloth','#1c1c24',jit=0) for s in (-1,1)]
def seal(m):
    m.loft([[(w*math.cos(a),y,z+h*math.sin(a)) for a in [k*pi/4+pi/8 for k in range(8)]] for y,w,h,z in ((-.72,.09,.09,.58),(-.60,.17,.17,.55),(-.40,.19,.20,.40),(-.10,.27,.24,.22),(.35,.25,.19,.17),(.75,.12,.09,.10),(.92,.05,.03,.06))],'cloth',lambda i:'#8a8690' if i%8 in (0,1,2,3) else '#b8b0b0',.55); m.icosphere(.07,(0,-.79,.55),0,'cloth','#c8bfbc',.5,jit=0); m.icosphere(.022,(0,-.85,.58),0,'cloth','#2c2430',jit=0); [m.icosphere(.020,(s*.060,-.735,.625),0,'cloth','#1c1c24',jit=0) for s in (-1,1)]; f=lambda p,n,i:(p.x,p.y); [m.add([(s*.2,-.30,.14),(s*.22,-.08,.10),(s*.48,-.20,.02)],[(0,1,2),(2,1,0)],'cloth',f,'#74707a') for s in (-1,1)]; [m.add([(0,.88,.06),(s*.26,1.15,.05),(s*.02,1.10,.05)],[(0,1,2),(2,1,0)],'cloth',f,'#74707a') for s in (-1,1)]
def searock(m):
    """a natural arch, moss and two bushes on its back"""
    r=m.rng; c=lambda:shadec('#cdbfb3',r.uniform(-.10,.10)); P=[(-4.6,0,-1.6),(-4.4,.2,1.2),(-3.9,.1,3.8),(-2.4,0,5.7),(0,-.1,6.5),(2.3,0,5.9),(3.9,.2,4.1),(4.6,.1,1.4),(5.0,0,-1.6)]; W=[2.3,1.9,1.65,1.35,1.15,1.3,1.55,1.75,2.1]; rings=[]
    for i,p in enumerate(P):
        d=(V(P[min(i+1,8)])-V(P[max(i-1,0)])).normalized(); up=V((0,1,0)); a=d.cross(up).normalized(); rings.append([V(p)+(a*math.cos(2*pi*k/7)+up*1.15*math.sin(2*pi*k/7))*W[i]*r.uniform(.84,1.14) for k in range(7)])
    m.loft(rings,'rock',lambda i:c(),.05,(0,0)); [rock(m,s,c(),(x,y,z),(1,1.1,.8)) for x,y,z,s in ((-6.2,1.2,-.3,1.3),(6.4,-1.0,-.3,1.5),(-5.6,-1.9,-.5,1.0),(5.4,1.9,-.5,1.1))]; m.icosphere(1.5,(-.1,0,7.15),1,'grass','#eef2c8',.2,(1.9,.9,.34),.14); m.icosphere(1.0,(3.2,.1,5.95),1,'grass','#e4eabc',.2,(1.1,1,.36),.14); crown(m,[(.62,(-1.0,.1,7.7)),(.48,(-.35,-.2,7.55))],'#a9c96c')
def petal(m): m.add([(-.05,0,0),(0,-.022,.008),(.05,0,0),(0,.022,.008)],[(0,1,2,3),(3,2,1,0)],'petal',lambda p,n,i:(p.x,p.y),'#ffffff',0,noao=True)
def butterfly(m): [m.add([(0,-.03,0),(s*.075,-.075,0),(s*.085,-.01,0),(s*.05,.055,0),(0,.03,0)],[(0,1,2,3,4),(4,3,2,1,0)],'petal',lambda p,n,i:(p.x,p.y),'#ffffff',0,noao=True) for s in (-1,1)]; m.box((.010,.075,.010),(0,0,0),mat='cloth',col='#4a3a3a')
TREES=['oak_a','oak_b','maple','birch','blossom','citrus','pine_a','pine_b','cypress','stonepine']
SMALL=['bush_a','bush_b','hydrangea','hydrangea_pink','dunegrass','fern','reeds','lavender','lupin','lupin_blue','sunflower','poppies','mushrooms','boulder','boulder_b','log','stump']
TOWN=['orange_crate','lemon_crate','stall','flowercart','bicycle','citruspot','parasol','fountain','signpost','mailbox','barrelbloom','netfloats','oarrack','barrow','lantern','fishbox']
HILL=['fence','millbody','millsails','haystack','beehive','scarecrow','picnic','sheepbody','sheephead','farmhouse','farmhouse_b']
BEACH=['hut','hut_teal','hut_yellow','hut_pink','deckchair','deckchair_red','surfboard','beachball','watchtower','shells','campfire','dunefence','driftwood','wreck','crab','kite']
SEA=['raft','lobsterbuoy','sailboat','sailboat_b','balloon','duck','drake','duckling','dolphin','seal','searock']
ALL=TREES+SMALL+TOWN+HILL+BEACH+SEA
