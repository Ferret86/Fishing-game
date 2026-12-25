"""Where everything of lib/nature.py stands: by hand in town and on the beach, by rule in the woods and meadows.
Coordinates as in build_world: x right, y inland. The result goes into world.json; the game sets the models out from there."""
import math, random
from geo import V, Mesh, lerp, sstep, fnormal
pi=math.pi
MILL=(-37.5,30.5); MILLWAY=[(-17,18.6),(-21.4,19.4),(-24.0,23.0),(-27.6,25.6),(-32.5,26.2),(-37.2,27.6)]; GROVEWAY=[(17,18.4),(20.5,20.2),(24.5,22.6),(29,22.4),(33,20.2)]
PATHS=[MILLWAY,GROVEWAY]; SHOREWAY=[(14,5.5),(20,5),(25,1),(29,-4.5)]
def segd(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy))); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
def pathd(x,y,ways=PATHS+[SHOREWAY]): return min(segd((x,y),a,b) for w in ways for a,b in zip(w,w[1:]))
def ns(x,y): return .5*math.sin(x*.23+1.1)*math.cos(y*.19+.4)+.3*math.sin(x*.11-y*.27+2)+.2*math.sin(x*.53+y*.41)
def plant(H,ground,isles,COL,boxc,circ,wk,m):
    """ground, isles: ray-casting trees of the land and of the islands. Returns {kind: [x, height, -y, turn, size, ...]}"""
    g=random.Random(4711); S={}; taken={}; base=list(COL)
    def z(x,y,bv=ground): h=bv.ray_cast((x,y,90),(0,0,-1)); return h[0].z if h[0] else None
    def flat(x,y): h=ground.ray_cast((x,y,90),(0,0,-1)); return h[1].z if h[0] else 0
    def put(k,x,y,yaw=None,s=1,h=None,q=None,dz=0):
        h=z(x,y) if h is None else h; yaw=g.random()*2*pi if yaw is None else yaw; S.setdefault(k,[]).extend([round(x,2),round(h+dz,3),round(-y,2),round(yaw,3),round(s,3)])
        if q: circ(x,y,q,h+2.2)
        return h
    def near(x,y,r):
        i,j=int(x//4),int(y//4); return any(math.hypot(x-a,y-b)<r+c for u in range(-2,3) for v in range(-2,3) for a,b,c in taken.get((i+u,j+v),()))
    def take(x,y,r): taken.setdefault((int(x//4),int(y//4)),[]).append((x,y,r))
    def clear(x,y,r):
        """nothing built within r, no cobbles, no path"""
        if abs(x)<17.8+r*.6 and y<22+r*.6: return False
        if pathd(x,y)<1.15+r: return False
        for c in base:
            dx,dy=x-c[0],y-c[1]
            if c[3]==0:
                if math.hypot(dx,dy)<c[2]+r: return False
                continue
            k,s=math.cos(c[4]),math.sin(c[4]); u,v=abs(dx*k+dy*s)-c[2],abs(-dx*s+dy*k)-c[3]
            if math.hypot(max(u,0),max(v,0))<r+(.55 if c[2]>1.5 else 0): return False
        return True
    def ok(x,y,r,lo=1.5,steep=.80): h=z(x,y); return h is not None and h>lo and flat(x,y)>steep and clear(x,y,r) and not near(x,y,r)
    def sow(kinds,n,where,r,size=(.85,1.15),q=None,lo=1.5,tries=60,steep=.80,**k):
        """kinds: name or [(name, share)]; where() proposes a spot"""
        c=0
        for _ in range(n*tries):
            if c>=n: break
            x,y=where()
            if not ok(x,y,r,lo,steep): continue
            kk=kinds if isinstance(kinds,str) else g.choices([a for a,_ in kinds],[b for _,b in kinds])[0]; put(kk,x,y,None,g.uniform(*size),q=q if y<40 else None,**k); take(x,y,r); c+=1
        return c
    box=lambda a,b,c,d:(lambda:(g.uniform(a,b),g.uniform(c,d)))
    def around(x,y,R): 
        def f(): a=g.random()*2*pi; d=R*math.sqrt(g.random()); return x+d*math.cos(a),y+d*math.sin(a)
        return f
    Q=1.25; T=3.76
    # ------------------------------------------------ the market square
    put('stall',-12.75,5.75,0,1,Q); boxc(-12.75,5.75,1.45,.85,0,Q+2); put('orange_crate',-10.75,5.35,.2,1,Q,.42); put('lemon_crate',-10.70,5.42,.65,1,Q+.27); put('orange_crate',-14.62,4.55,-.2,1,Q,.42)
    put('flowercart',12.75,6.75,.55,1,Q,.75); put('bicycle',4.55,7.62,pi/2+.03,1,Q); boxc(4.55,7.62,.95,.25,0,Q+1); put('bicycle',8.4,16.35,pi/2-.02,1,T); boxc(8.4,16.35,.95,.25,0,T+1)
    for x,y,s in ((-3.05,1.35,1),(2.8,1.2,1),(5.35,6.35,.95),(10.95,5.9,1.05),(-1.2,21.2,1),(-3.9,21.2,1)): put('citruspot',x,y,None,s,T if y>14 else Q,.34)
    for x,y in ((6.9,5.2),(9.3,4.8)): put('parasol',x,y,.3+x,1,Q)
    put('fountain',-1.0,18.9,.39,1,T,1.05); put('signpost',15.25,3.35,0,1,Q,.2); put('signpost',-15.5,4.0,pi*.9,1,z(-15.5,4.0),.2); put('mailbox',-9.55,6.35,0,1,Q,.25); put('mailbox',4.9,15.2,pi,1,T,.25)
    for x,y in ((10.55,7.25),(-2.7,15.2),(2.7,15.2),(14.9,7.0),(-15.0,8.9)): put('barrelbloom',x,y,None,1,T if y>14 else Q,.32)
    for x,y,h,a in ((-9.4,-.13,.95,0),(9.0,-.13,.95,0),(-2.12,9.6,3.0,pi/2),(-13.2,-.13,.95,0)): put('netfloats',x,y,a,1,h)
    put('oarrack',-14.72,10.6,-pi/2,1,Q); boxc(-14.8,10.6,.2,.8,0,Q+1.5); put('fishbox',-4.1,1.25,.15,1,Q,.40); put('fishbox',-4.75,1.45,-.35,1,Q,.40); put('fishbox',-4.4,1.35,.5,1,Q+.22)
    for x,y,dz,k in ((7.35,1.35,0,'orange_crate'),(7.98,1.42,0,'lemon_crate'),(7.62,1.38,.27,'orange_crate')): put(k,x,y,g.uniform(-.2,.2),1,Q,.40 if not dz else None,dz)
    put('barrow',13.3,16.1,2.2,1,T,.55)
    # lanterns over the café, and from the shop to the arch
    for a,b,sag,n in (((5.75,7.75,4.05),(14.0,1.52,4.35),.75,8),((11.1,8.0,4.1),(14.0,1.52,4.35),.45,5),((-10.2,3.9,4.35),(-8.05,7.35,4.2),.25,3),((-10.2,3.9,4.35),(-14.2,1.5,4.35),.35,4)):
        k=16; P=[tuple(lerp(a[q],b[q],t/k)-(sag*math.sin(pi*t/k) if q==2 else 0) for q in range(3)) for t in range(k+1)]; m.tube(P,.012,4,'rope','#e8d2a8',caps=(0,0))
        for i in range(n): t=(i+.7)/(n+.4); put('lantern',lerp(a[0],b[0],t),lerp(a[1],b[1],t),None,g.uniform(.9,1.1),lerp(a[2],b[2],t)-sag*math.sin(pi*t))
    # ------------------------------------------------ the beach
    shore=lambda x:2.5-((x+27)/11)**2*3.4
    for i,(k,x) in enumerate((('hut',-32.6),('hut_yellow',-35.9),('hut_teal',-39.0),('hut_pink',-41.9),('hut',-44.5))): y=shore(x)+8.3; t=math.atan2(-2*(x+27)/121*3.4,1); put(k,x,y,t,1,q=None,dz=.05); boxc(x,y,1.0,1.15,t,z(x,y)+3); take(x,y,2.1)
    put('watchtower',-32.4,5.0,-.25,1,q=.8); take(-32.4,5,1.2)
    for x,y,a,k in ((-27.7,4.7,-.3,'deckchair'),(-30.6,5.4,.25,'deckchair_red'),(-37.6,2.6,-.5,'deckchair'),(-36.2,3.3,-.15,'deckchair_red'),(-41.0,.2,-.8,'deckchair_red')): put(k,x,y,a,1,q=.45); take(x,y,.7)
    for x,y in ((-36.9,3.7),(-40.2,.9)): put('parasol',x,y,None,.92,q=.15,dz=-.12); take(x,y,.8)
    for x,y,a in ((-34.4,7.0,1.9),(-34.0,6.4,2.2),(-23.6,8.2,.6)): put('surfboard',x,y,a,1,dz=.03); take(x,y,.6)
    put('beachball',-24.1,3.3); put('campfire',-38.8,3.9,0,1,q=.55); take(-38.8,3.9,1.4)
    for a in (.3,2.2,4.1): put('log',-38.8+1.35*math.cos(a),3.9+1.35*math.sin(a),a+pi/2,.8,q=.4)
    put('wreck',-48.6,-6.3,.9,1.05,dz=-.18); boxc(-48.6,-6.3,.5,3.2,.9,2.2); take(-48.6,-6.3,3)
    for x in range(-49,-17,2):
        x+=g.uniform(-.8,.8); y=shore(x)+g.uniform(1.0,2.6)
        if z(x,y) and .10<z(x,y)<.6 and not near(x,y,.3): put('shells',x,y,None,g.uniform(.9,1.4),dz=.015)
    for x,y in ((-22.6,1.4),(-43.0,-2.2),(-34.8,.3)): put('driftwood',x,y,None,g.uniform(.9,1.2),dz=.0)
    for i in range(7): x=-19.0-i*2.2; y=shore(x)+7.4+.5*math.sin(i*1.3); put('dunefence',x,y,math.atan2(-2*(x+27)/121*3.4,1)+g.uniform(-.08,.08),1,dz=-.04) if i not in (2,5) else 0; take(x,y,.4)
    def dune(): x=g.uniform(-50,-17); return x,shore(x)+g.uniform(5.2,10.5)
    sow('dunegrass',95,dune,.42,(.8,1.5),lo=.8); sow([('boulder_b',1)],6,dune,.8,(.7,1.2),.5,lo=.8)
    put('raft',-33.5,-15.5,.35,1.15,0); wk.add([(-35.2,-14.6,.32),(-34.0,-17.1,.32),(-31.8,-16.3,.32),(-33.0,-13.8,.32)],[(0,1,2,3)],'x')
    # reeds where the brook would run out, and along the quiet water
    for x,y in ((-16.9,3.6),(-17.6,4.4),(-16.6,4.9),(-18.3,3.7),(-17.2,5.6)): put('reeds',x,y,None,g.uniform(.8,1.1),dz=-.05); take(x,y,.5)
    # ------------------------------------------------ around the lighthouse
    for x,y,s in ((36.2,-4.6,1.0),(25.2,-10.2,.85),(38.2,1.2,1.05),(36.0,4.2,.9)): put('stonepine',x,y,None,s,q=.35); take(x,y,1.8)
    for x,y,s in ((17.4,8.6,.62),(21.6,7.6,.68),(24.7,5.4,.7),(28.6,3.0,.72)): put('cypress',x,y,None,s,q=.4); take(x,y,.9)
    head=lambda:(g.uniform(20,40),g.uniform(-13,6))
    sow([('bush_a',1),('bush_b',1)],10,head,.8,(.7,1.1),.5,lo=2.2); sow([('lupin',3),('lupin_blue',3),('poppies',3),('dunegrass',4)],70,head,.38,(.85,1.25),lo=2.0,steep=.74); sow([('boulder',1),('boulder_b',2)],7,head,.9,(.5,1.0),.5,lo=2.0,steep=.6)
    # ------------------------------------------------ mill, lavender, pasture
    x,y=MILL; h=put('millbody',x,y,0,1.0,h=z(x,y)-.1,q=2.25); COL[-1][5]=round(h+8,2); put('millsails',x,y-2.10,0,1.0,h+6.14); take(x,y,3.4)
    for a,b,s in ((-32.4,31.2,1),(-30.8,33.0,.85),(-34.2,33.6,.9)): put('haystack',a,b,None,s,q=1.05*s); take(a,b,1.5)
    for r in range(9):
        for i in range(15):
            a,b=-53.5+i*.86+g.uniform(-.08,.08),23.0+r*1.28+g.uniform(-.06,.06)
            if ok(a,b,.1): put('lavender',a,b,None,g.uniform(1.15,1.5)); take(a,b,.36)
    for a,b in ((-40.6,24.0),(-40.4,25.4),(-40.9,26.8),(-40.5,28.1)): put('beehive',a,b,-pi/2+g.uniform(-.15,.15),1,q=.35); take(a,b,.7)
    def fences(P):
        for (a,b),(c,d) in zip(P,P[1:]):
            L=math.hypot(c-a,d-b); n=max(1,round(L/2.2))
            for i in range(n):
                u,v=lerp(a,c,(i+.5)/n),lerp(b,d,(i+.5)/n)
                if z(u,v) is None or not clear(u,v,.25): continue
                put('fence',u,v,math.atan2(d-b,c-a),L/n/2.2,q=None); boxc(u,v,L/n/2,.1,math.atan2(d-b,c-a),z(u,v)+.9); take(u,v,.5)
    fences([(-46.5,13.0),(-36.5,14.2),(-34.0,17.2),(-34.6,22.0),(-42,22.6),(-48.5,20.6),(-49.0,15.0)])
    # ------------------------------------------------ tangerine grove
    for r in range(5):
        for i in range(7):
            a,b=31.4+i*2.75+(r%2)*.5+g.uniform(-.2,.2),12.6+r*3.0+g.uniform(-.2,.2)
            if ok(a,b,.7,steep=.7): put('citrus',a,b,None,g.uniform(.95,1.2),q=.25); take(a,b,1.0)
    for k,a,b,yw in (('barrow',31.6,19.3,.8),('orange_crate',32.8,18.7,.3),('orange_crate',33.3,19.2,1.2),('orange_crate',35.9,20.7,.5),('scarecrow',29.9,16.6,-.4)): put(k,a,b,yw,1,q=.4); take(a,b,.6)
    fences([(29.2,11.0),(29.0,18.6)]); fences([(29.6,24.6),(37,27.2),(45,27.6)])
    # ------------------------------------------------ gardens between the houses
    for x,y,s in ((-23.0,16.2,.95),(23.6,11.4,1.0),(-14.0,26.0,1.0),(15.4,24.4,.95),(-3.4,27.6,1.05),(4.2,26.4,.9),(-30.6,16.6,.9)):
        if ok(x,y,.6): put('blossom',x,y,None,s,q=.32); take(x,y,1.7)
    for x,y,k,s in ((-18.6,12.4,'oak_b',.95),(18.6,12.6,'oak_a',.85),(-19.2,23.2,'birch',1.0),(1.4,31.6,'oak_a',1.0),(-13.4,31.8,'maple',1.0),(13.6,31.6,'oak_b',1.1),(21.4,31.6,'maple',.95),(-24.8,32.4,'oak_a',1.05),(26.6,16.6,'birch',1.0),(27.6,26.4,'oak_a',1.0),(-27.0,13.4,'oak_b',.9)):
        if ok(x,y,.5): put(k,x,y,None,s,q=.32); take(x,y,1.8)
    put('picnic',24.2,13.6,.5,1,dz=.02); take(24.2,13.6,1.2); put('beehive',22.6,28.2,.4,1,q=.35)
    def bywall():
        c=g.choice([c for c in base if c[3]>1.5 and c[2]>1.5]); k,s=math.cos(c[4]),math.sin(c[4]); u,v=(g.uniform(-c[2],c[2]),g.choice((-1,1))*(c[3]+1.0)) if g.random()<.5 else (g.choice((-1,1))*(c[2]+1.0),g.uniform(-c[3],c[3])); return c[0]+u*k-v*s,c[1]+u*s+v*k
    sow([('hydrangea',3),('hydrangea_pink',3),('bush_b',2),('sunflower',3),('bush_a',1)],52,bywall,.42,(.8,1.1),.35)
    # ------------------------------------------------ woods: groves with meadows between them
    def wood():
        while True:
            x,y=g.uniform(-60,60),g.uniform(30,61)
            dens=ns(x*1.3,y*1.3)+.55*sstep(33,44,y)+.25*sstep(20,50,abs(x))-.30
            if x<-26 and y<37 or x>27 and y<30: continue
            if g.random()<dens*1.5: return x,y
    def kindof(x,y):
        t=ns(x*.7+30,y*.7); L=[('pine_a',5),('pine_b',5),('birch',1.2),('oak_a',.8)] if t<.05 else [('oak_a',4),('oak_b',4),('birch',1.4),('maple',1.6),('blossom',.7),('pine_b',.8)]
        if x>24: L=L+[('stonepine',1.6),('cypress',2.2)]
        return g.choices([a for a,_ in L],[b for _,b in L])[0]
    n=0
    for _ in range(24000):
        if n>=330: break
        x,y=wood()
        if not ok(x,y,.95,steep=.6): continue
        put(kindof(x,y),x,y,None,g.uniform(.82,1.28)*(1 if y<40 else 1.08),q=.32 if y<40 and abs(x)<45.5 else None,dz=-.1); take(x,y,1.05); n+=1
    # undergrowth at the edge of the woods, flowers in drifts, stones on the slopes
    hill=lambda:(g.uniform(-58,58),g.uniform(9,48))
    def drift(k,a,b,R,n): return sow(k,n,around(a,b,R),.32,(.85,1.35),steep=.72)
    for i in range(26):
        for _ in range(40):
            a,b=hill()
            if ok(a,b,1.0): break
        drift(g.choice([[('lupin',3),('lupin_blue',2)],[('poppies',4),('lupin',1)],[('poppies',5)],[('lupin_blue',4),('lavender',1)],[('sunflower',1),('poppies',2)]]),a,b,g.uniform(2.2,4.4),g.randint(9,16))
    sow([('bush_a',4),('bush_b',3),('fern',5)],150,lambda:(lambda t:(t[0]+g.uniform(-2.5,2.5),t[1]+g.uniform(-3.5,1.0)))(wood()),.55,(.75,1.3),steep=.62); sow([('bush_a',3),('bush_b',3)],34,hill,.8,(.7,1.15),.5)
    sow([('boulder',3),('boulder_b',4)],38,hill,1.0,(.6,1.7),.6,steep=.55); sow([('log',1),('stump',1.5),('mushrooms',2.5)],40,lambda:(lambda t:(t[0],t[1]-g.uniform(0,2)))(wood()),.5,(.9,1.25))
    # ------------------------------------------------ islands
    houses={0:[(-.18,-.42)],1:[(.10,-.40)],2:[(-.30,-.46),(-.05,-.50)],3:[(.2,-.4)],4:[(-.45,-.25)],5:[(.45,-.2),(.30,-.34)],7:[(.40,.10)],8:[(-.42,.05),(-.30,.25)]}
    for i,(cx,cy,w,hh) in enumerate(isles['list']):
        bv=isles['bvh']; d=w*.5; spots=[]
        def far(k,x,y,s,lo,dz=0,yaw=None,r=2.2):
            h=z(x,y,bv)
            if h is None or h<lo or any(math.hypot(x-a,y-b)<r+c for a,b,c in spots): return False
            put(k,x,y,yaw,s,h,dz=dz); spots.append((x,y,r*.8)); return True
        for u,v in houses.get(i,()): sg=1 if cy<0 else -1; far('farmhouse' if (i+int(u*10))%2 else 'farmhouse_b',cx+u*w,cy-v*d*sg,1.0,1.3,-.2,(0 if sg<0 else pi)+g.uniform(-.4,.4),5)
        if i==7: far('millbody',cx+.12*w,cy-.12*d,1.15,3,-.3,1.4,5)
        for _ in range(4+int(w/9)):
            a=g.random()*2*pi; q=.12+g.random()*.62; gx,gy=cx+math.cos(a)*w*q*.9,cy+math.sin(a)*d*q*1.0; L=g.choice([[('pine_a',3),('pine_b',4)],[('pine_b',2),('birch',1),('pine_a',2)],[('oak_a',3),('oak_b',3),('maple',1)],[('stonepine',3),('cypress',3),('oak_b',1)],[('oak_a',2),('blossom',2),('oak_b',2)]])
            for _ in range(g.randint(12,20)): r=math.sqrt(g.random())*(5+w*.10); t=g.random()*2*pi; far(g.choices([a for a,_ in L],[b for _,b in L])[0],gx+math.cos(t)*r,gy+math.sin(t)*r*.8,g.uniform(.95,1.45),1.9,-.25)
        for j in range(int(9+w/5)): t=g.random()*2*pi; e=g.uniform(.90,1.06); far(g.choice(('boulder','boulder_b')),cx+math.cos(t)*w*e,cy+math.sin(t)*d*e,g.uniform(.9,2.9),-2,-.45,None,1.5)
        for j in range(int(w/3)): t=g.random()*2*pi; e=math.sqrt(g.random())*.9; far(g.choice(('bush_a','bush_b','bush_a','boulder')),cx+math.cos(t)*w*e,cy+math.sin(t)*d*e,g.uniform(1.2,2.4),1.6,-.15,None,1.4)
    print('set out',{k:len(v)//5 for k,v in sorted(S.items(),key=lambda t:-len(t[1]))},sum(len(v) for v in S.values())//5); return S
