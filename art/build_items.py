"""Boat, rod, bobber, gull and the 16 catches (each fish is a lofted, hand-profiled mesh with its own painted side view)."""
import sys, os, math, json, random
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/art/lib')
from props import *; from paint import *
import props
D=os.environ.get('ART_TMP','/tmp/art_tex'); ENV=D+'/env'
sd_=props.shadec
# (id, length m, max height ratio, thickness ratio, back, side, belly, accent, pattern, tail, dorsal, nose)
F=[('sardine',.30,.20,.55,'#3f6d8c','#b9d3d8','#f4f2e6','#6f97ab','dots','fork','small',.25),('mackerel',.42,.20,.6,'#2f6f78','#9fcfc4','#f4f1e2','#1f4552','bars','fork','small',.2),
 ('bass',.58,.28,.5,'#5b6f5a','#a9b88e','#f0ead2','#3f5244','line','fan','spiny',.3),('snapper',.52,.38,.45,'#c23f36','#ee7a5a','#ffe0c8','#8f2a30','scales','fork','spiny',.42),
 ('wrasse',.36,.36,.5,'#f07a22','#ffa53f','#ffe9bd','#fff6e4','bands','fan','long',.4),('flounder',.46,.62,.14,'#9a7f58','#c4a877','#e8d8b2','#6e5a40','spots','round','frill',.3),
 ('puffer',.32,.66,1.0,'#c79a3f','#f0cf78','#fff6e0','#7a5a2c','spots','round','tiny',.7),('eel',.95,.09,.9,'#4a5a4a','#7f8f66','#e6dcb2','#2f3b34','mottle','eel','long',.3),
 ('cod',.70,.26,.6,'#7f7a55','#b8ac7c','#f3ecd4','#5c5638','mottle','square','three',.35),('tuna',1.15,.29,.75,'#24406e','#7f9fbf','#eef0ea','#f2c13f','line','moon','sickle',.22),
 ('swordfish',1.75,.17,.7,'#2f3f66','#7587ab','#e9ebe8','#1f2a48','plain','moon','sail',.18),('moonfish',.85,.78,.24,'#b8433a','#ee8f7a','#ffd6c4','#ffffff','spots','fork','tall',.6),
 ('lantern',.40,.44,.7,'#2b2a4c','#4a4a7c','#7672a4','#7ff0dc','glow','fan','lure',.6),('squid',.62,.22,.9,'#c9576a','#f09a98','#ffe2d8','#8f3148','spots','squid','none',.2),
 ('marmalade',1.05,.40,.6,'#e06a14','#ffb02e','#ffeebc','#ffffff','royal','veil','sail2',.45),('boot',.30,1,1,'#5a4638','#7a604a','#93785c','#3f3028','boot','none','none',0)]
def prof(t,h,nose,kind):
    """half-height above / below the spine at t (0 nose .. 1 tail root)"""
    if kind=='eel': k=min(1,(t/.08)**.6)*(1-.55*max(0,(t-.5)/.5)); return h*.5*k,h*.5*k
    if kind=='squid': k=min(1,(t/.22)**.8)*(1-.25*t) if t<.7 else .84-(t-.7)*.6; return h*.5*k,h*.5*k
    k=max(.02,(math.sin(math.pi*min(1,t**(.55+.25*(1-nose))*.985)))**(.85)); tail=.16+.10*(kind=='square'); k=max(k,tail*(.6+.4*min(1,t*3)) if t>.5 else 0) if t>.02 else .10
    return h*.52*k,h*.48*k
def fishtex():
    W,H_=1024,512; c=Canvas(4096,2048*1,'#888888',3)
    for n,(id_,L,hr,th,bk,sd,bl,ac,pat,tail,dor,nose) in enumerate(F):
        X,Y=(n%4)*W,(n//4)*H_; box=(X,Y,W,H_); r=random.Random(n); c.r=r
        with c.clip(box):
            c.rect(*box,sd); cy=Y+256; px=lambda t,v:(X+130+t*690,cy-v*230) # v=-1..1 of the half height
            c.poly([px(-.3,1.3),px(1.4,1.3),px(1.4,.42),px(.8,.34),px(.45,.42),px(.15,.30),px(-.3,.2)],bk,1,16); c.poly([px(-.3,-1.3),px(1.4,-1.3),px(1.4,-.40),px(.7,-.34),px(.35,-.42),px(-.3,-.30)],bl,1,16)
            c.dabs(160,[shade(bk,.3),shade(sd,.35),shade(sd,-.2)],(16,60),(.06,.16),(-.12,.12),5,box,blur=4,wrap=False)
            if pat=='bars':
                for i in range(13): t=.20+i*.062; c.brush([px(t,1.0),px(t+.02,.6),px(t-.01,.32),px(t+.015,.08)],ac,17,.85)
            if pat=='dots':
                for i in range(9): c.c.drawCircle(*px(.26+i*.07,.30+.02*(i%2)),9,c.P(ac,.8))
            if pat in('scales','royal','line'):
                for i in range(15):
                    for j in range(-3,4):
                        a,b=px(.24+i*.048+(j%2)*.024,j*.19); c.line([(a-12,b-13),(a+5,b),(a-12,b+13)],shade(sd,-.28),4,.45)
            if pat=='line': c.line([px(.2,.24),px(.45,.30),px(.75,.10),px(1.0,.02)],ac,9,.75)
            if pat=='bands':
                for t,w in ((.24,.05),(.50,.055),(.80,.035)): c.poly([px(t-w,1.2),px(t+w,1.2),px(t+w*1.3,0),px(t+w,-1.2),px(t-w,-1.2),px(t-w*.8,0)],'#2c2433'); c.poly([px(t-w*.7,1.2),px(t+w*.7,1.2),px(t+w,0),px(t+w*.7,-1.2),px(t-w*.7,-1.2),px(t-w*.5,0)],ac)
            if pat=='spots':
                for i in range(46): c.c.drawCircle(*px(r.uniform(.22,.95),r.uniform(-.25,.95) if id_!='moonfish' else r.uniform(-.8,.95)),r.uniform(6,20),c.P(ac,.7))
            if pat=='mottle':
                for i in range(34): a,b=px(r.uniform(.05,1),r.uniform(-.1,1)); c.poly([(a+r.uniform(16,46)*math.cos(q),b+r.uniform(8,22)*math.sin(q)) for q in [k*1.05 for k in range(6)]],ac,.45,3,True)
            if pat=='glow':
                for i in range(12): q=px(.22+i*.06,-.25+.06*math.sin(i)); c.c.drawCircle(*q,20,c.P(ac,.35,blur=8)); c.c.drawCircle(*q,8,c.P('#eafff8'))
            if pat=='royal': 
                c.poly([px(-.2,1.2),px(.32,1.2),px(.22,.3),px(.10,.1),px(-.2,.2)],'#fff4e0',.95,3); c.poly([px(.55,1.2),px(.78,1.2),px(.72,.2),px(.62,.1)],'#fff4e0',.95,3); [c.c.drawCircle(*px(r.uniform(.2,.95),r.uniform(-.6,.8)),r.uniform(3,7),c.P('#fff6cf',.9)) for _ in range(40)]
            if pat=='boot':
                c.rect(*box,sd); c.dabs(120,[ac,bl],(20,80),(.1,.25),(-.3,.3),4,box,blur=4,wrap=False); [c.line([(X+300,Y+90+i*70),(X+420,Y+120+i*70)],'#e6d5b0',16,1) for i in range(5)]; [c.line([(X+420,Y+90+i*70),(X+300,Y+120+i*70)],'#e6d5b0',16,1) for i in range(5)]
            elif pat!='x':
                ex=.085 if id_ not in('squid','eel') else (.80 if id_=='squid' else .045); ey=.22 if id_!='squid' else 0; e=px(ex+.02,ey); R_=36 if id_ not in('eel','swordfish','tuna') else 28; R_=56 if id_ in('puffer','lantern','wrasse') else R_
                if id_!='squid': c.line([px(.205,.85),px(.235,.3),px(.225,-.2),px(.19,-.7)],shade(sd,-.42),10,.7); c.poly([px(.0,-.02),px(.12,-.04),px(.0,-.10)],shade(sd,-.4),.8,2) if id_!='eel' else 0
                c.c.drawCircle(e[0]+2,e[1]+3,R_+6,c.P(shade(bk,-.5),.8)); c.c.drawCircle(*e,R_,c.P('#fdf3d6' if id_!='lantern' else ac)); c.c.drawCircle(e[0]-2,e[1],R_*.62,c.P('#1a1720')); c.c.drawCircle(e[0]-R_*.25,e[1]-R_*.28,R_*.20,c.P('#ffffff'))
                c.line([px(-.01,-.18),px(.05,-.22),px(.095,-.14)],shade(bk,-.6),8,.85)
            # fin patch, right edge of the cell
            fc=mix(bk,sd,.35) if pat not in('royal','bands') else mix(ac,sd,.7); c.rect(X+880,Y,144,H_,fc); [c.line([(X+886,Y+20+i*32),(X+1020,Y+20+i*32)],shade(fc,-.35),6,.6) for i in range(16)]; c.rect(X+1000,Y,24,H_,shade(fc,.3),.6)
    c.save(ENV+'/fish.png'); im=Image.open(ENV+'/fish.png').resize((2048,1024),Image.LANCZOS); im.save(ENV+'/fish.png')
def fishmesh(n):
    id_,L,hr,th,bk,sd,bl,ac,pat,tail,dor,nose=F[n]; m=Mesh(random.Random(n)); cu,cv=n%4,n//4; h=L*hr; B=L*.80
    U=lambda px,py:((cu*1024+px)/4096,1-(cv*512+py)/2048)
    kind='eel' if tail=='eel' else 'squid' if tail=='squid' else tail
    if id_=='boot':
        rs=[]
        for z,yf,yb,w in ((0,-.20,.07,.045),(.03,-.205,.075,.05),(.07,-.18,.07,.048),(.11,-.09,.065,.043),(.18,-.055,.062,.042),(.27,-.06,.07,.050),(.28,-.05,.06,.042)): rs.append([(w*math.sin(a)*(1 if abs(math.cos(a))<.9 else .9),(yb if math.cos(a)<0 else -yf)*-math.cos(a),z-.14) for a in [2*pi*i/10 for i in range(10)]])
        m.loft(rs,'fish','#ffffff',.2,(1,0),lambda p,nn,i:U(120+(p.y+.2)*1400,440-(p.z+.14)*1400)); m.cyl(.055,.05,.02,(0,.0,.10),n=8,mat='fish',col='#5a4a44',uv=lambda p,n_,i:U(200,200)); return m
    ts=[0,.03,.08,.15,.24,.35,.47,.6,.73,.85,.95,1.0] if tail!='eel' else [i/14 for i in range(15)]; N=10; rs=[]
    wave=lambda t:(.05*math.sin(t*9)*L if tail=='eel' else 0)
    for t in ts:
        a,b=prof(t,h,nose,kind); w=max(a,b)*th*(1 if t<.6 else 1-.45*(t-.6)/.4)*(1.0 if tail!='flat' else 1); y=t*B; rs.append([(w*math.sin(q)*(1 if abs(math.cos(q))<.8 else .8)+wave(t)*.4,y,(a if math.cos(q)>0 else b)*math.cos(q)) for q in [2*pi*i/N for i in range(N)]])
    mh=max(max(prof(t,h,nose,kind)) for t in ts)
    m.loft(rs,'fish','#ffffff',.45,(1,1),lambda p,nn,i:U(130+p.y/B*690,256-p.z/mh*225))
    def fin(pts,col='#ffffff',t=.0035): # flat two-sided fin, slightly wedge shaped
        k=len(pts); c=sum((V(p) for p in pts),V())/k; ys=[p[1] for p in pts]; zs=[p[2] for p in pts]
        uv=lambda p,nn,i:U(890+(abs(p.z-pts[0][2])/(max(zs)-min(zs)+1e-5))*125,20+(p.y-min(ys))/(max(ys)-min(ys)+1e-5)*440); f=[(0,j,j+1) for j in range(1,k-1)]; m.add([(p[0]+.0008,p[1],p[2]) for p in pts],f,'fish',uv,col,0); m.add([(p[0]-.0008,p[1],p[2]) for p in pts],[q[::-1] for q in f],'fish',uv,col,0)
    s=h; yb=B
    T=dict(fork=[(0,yb-.01*L,.0),(0,yb+.20*L,.75*s),(0,yb+.11*L,.0),(0,yb+.20*L,-.72*s)],fan=[(0,yb-.02*L,0),(0,yb+.13*L,.55*s),(0,yb+.19*L,.25*s),(0,yb+.20*L,-.15*s),(0,yb+.13*L,-.5*s)],round=[(0,yb-.02*L,0),(0,yb+.10*L,.28*s),(0,yb+.18*L,.18*s),(0,yb+.19*L,-.12*s),(0,yb+.10*L,-.28*s)],
      square=[(0,yb-.02*L,0),(0,yb+.15*L,.55*s),(0,yb+.16*L,0),(0,yb+.15*L,-.55*s)],moon=[(0,yb-.02*L,.0),(0,yb+.15*L,1.05*s),(0,yb+.06*L,.0),(0,yb+.15*L,-1.0*s)],veil=[(0,yb-.03*L,0),(0,yb+.22*L,.85*s),(0,yb+.34*L,.45*s),(0,yb+.18*L,.05*s),(0,yb+.36*L,-.30*s),(0,yb+.22*L,-.75*s)],eel=[(0,yb*.97,.02),(0,yb+.05*L,.0),(0,yb*.97,-.02)])
    if tail in T: fin(T[tail])
    top=lambda t:prof(t,h,nose,kind)[0]*.94; low=lambda t:-prof(t,h,nose,kind)[1]*.94; P=lambda t,z:(0,t*B,z)
    if dor in('spiny','small','sickle','three','tall','sail','sail2','frill','long','tiny'):
        spec=dict(spiny=[(.28,.72,.36,1)],small=[(.38,.52,.42,0),(.72,.80,.25,0)],sickle=[(.36,.50,.55,0),(.62,.68,.40,0)],three=[(.26,.42,.42,0),(.46,.62,.34,0),(.68,.82,.28,0)],tall=[(.25,.5,.40,0)],sail=[(.16,.34,1.35,0)],sail2=[(.24,.80,.62,1)],frill=[(.10,.92,.10,1)],long=[(.22,.92,.24 if tail!='eel' else .35,1)],tiny=[(.66,.80,.22,0)])[dor]
        for a,b,hh,sp in spec:
            k=6 if sp else 3; pts=[P(a,top(a)*.9)]
            pts=[P((a+b)/2,top((a+b)/2)*.5),P(a,top(a))]+[P(lerp(a,b,(i+.35)/k)+.03,top(lerp(a,b,(i+.35)/k))+h*hh*(1-.45*i/k)*(1 if i%2==0 or not sp else .74)) for i in range(k)]+[P(b,top(b))]; fin(pts)
            if dor in('frill','tall','long','sickle','small','spiny','sail2') and (a>.3 or dor in('frill','tall','long')): a2=max(a,.5) if dor not in('frill','tall') else a; pts=[P((a2+b)/2,low((a2+b)/2)*.5),P(a2,low(a2)),P(lerp(a2,b,.4),low(lerp(a2,b,.4))-h*hh*.7),P(b,low(b))]; fin(pts)
    if tail not in('eel','squid'):
        w=prof(.3,h,nose,kind)[0]*th
        for s_ in (1,-1): fin([(s_*w*.85,.26*B,-h*.10),(s_*(w+.16*h+.02),.40*B,-h*.02),(s_*(w+.20*h+.02),.46*B,-h*.20),(s_*w*.8,.32*B,-h*.22)])
        fin([P(.34,low(.34)*.8),P(.38,low(.38)-h*.24),P(.46,low(.46)*.9)])
    if id_=='swordfish': m.loft([[(q*math.cos(a),y,.006+q*.5*math.sin(a)) for a in (0,pi/2,pi,1.5*pi)] for y,q in ((.04,.022),(-.25,.012),(-.62,.003))],'fish','#dfe6f0',.1,(1,1),lambda p,nn,i:U(300,120))
    if id_=='puffer':
        for i in range(40):
            t=.2+.6*((i*.618)%1); a=i*2.4; ra,rb=prof(t,h,nose,kind); q=V((ra*th*math.sin(a),t*B,(ra if math.cos(a)>0 else rb)*math.cos(a))); o=V((math.sin(a),(t-.5)*.8,math.cos(a))).normalized(); u=o.orthogonal().normalized()*.006; v=o.cross(u); m.add([q+u,q-u*.5+v,q-u*.5-v,q+o*.028],[(0,1,3),(1,2,3),(2,0,3)],'fish',lambda p,nn,i_:U(400,440),'#fff2d0')
    if id_=='lantern': m.tube([(0,.05*B,h*.35),(0,-.0*B,h*.78),(0,-.16*B,h*.80),(0,-.22*B,h*.62)],.005,5,'fish','#6a66a0'); m.icosphere(.022,(0,-.23*B,h*.56),1,'lure','#baffee',.6,jit=0)
    if id_=='squid':
        fin([(0,.02*B,0),(.17,.12*B,.0),(.10,.30*B,0),(0,.32*B,0)]); fin([(0,.02*B,0),(-.17,.12*B,.0),(-.10,.30*B,0),(0,.32*B,0)])
        for i in range(8): a=i*pi/4; q=.028; m.tube([(q*math.cos(a),yb*.98,q*math.sin(a)),(q*1.6*math.cos(a),yb+.10*L,q*1.6*math.sin(a)),(q*2.2*math.cos(a+.3),yb+(.20+.05*(i%3))*L,q*2.0*math.sin(a+.3)-.01)],[.012,.009,.002],5,'fish','#f3a9a4')
    return m
def finish(m,name,strength=.55,dist=.6,uvfix=None):
    for i,mt in enumerate(m.mat):
        if mt=='fish' and all(u==(0,0) for u in m.uv[i]): m.uv[i]=[(.05,.9)]*len(m.uv[i])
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
    fishtex(); T={}
    reset(); obs=[]
    for i,f in enumerate(F): m=fishmesh(i); T[f[0]]=m.tris(); o=finish(m,f[0],.35,.12); o.location=(i*1.2,0,0)
    for o in bpy.data.objects: o.location=(0,0,0)
    export(R+'/public/assets/fish.glb',R+'/art/blend/fish.blend')
    reset(); B=boat(); T['boat']=B.tris(); finish(B,'boat',.65,1.4); K=wheel(); T['wheel']=K.tris(); finish(K,'wheel',.3,.2); export(R+'/public/assets/boat.glb',R+'/art/blend/boat.blend')
    reset()
    for nm,mm in (('rod',rod()),('reel',reel_handle()),('rotor',reel_rotor()),('spool',reel_spool()),('bobber',bobber())): T[nm]=mm.tris(); finish(mm,nm,.3,.1)
    g=Mesh(random.Random(1)); props.gull(g); T['gull']=g.tris(); finish(g,'gull',.4,.3)
    for s,nm in ((1,'wingL'),(-1,'wingR')): w=Mesh(random.Random(1)); props.gullwing(w,s); finish(w,nm,.2,.3)
    export(R+'/public/assets/items.glb',R+'/art/blend/items.blend')
    p=R+'/docs/triangle-counts.json'; o=json.load(open(p)); o.update(T); json.dump(o,open(p,'w'),indent=1); print('TRIS',T)
