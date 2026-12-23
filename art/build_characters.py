"""Builds the player and villagers: mesh, skeleton, weights, painted textures. Neutral A-pose, metres, facing -Y (glTF +Z).
usage: python art/build_characters.py [name ...]"""
import sys, os, math, json, random
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/art/lib')
from geo import *; from paint import *
import heroine, project
import bpy
_shade=shade; WARM=set()
def shade(h,k):
    """skin darkens towards warm umber, everything else towards cool plum"""
    return mix(h,'#2a1208',-k) if k<0 and h in WARM else _shade(h,k)
TMP=os.environ.get('ART_TMP','/tmp/art_tex')
pi=math.pi

# ------------------------------------------------------------------ skeleton (left side = +X; mirrored for right)
BONES={ # name:(parent, head, tail)
 'hips':(None,(0,.004,.94),(0,.002,1.04)),'spine':('hips',(0,.002,1.04),(0,0,1.16)),'chest':('spine',(0,0,1.16),(0,.008,1.36)),
 'neck':('chest',(0,.010,1.37),(0,.006,1.455)),'head':('neck',(0,.006,1.455),(0,0,1.70)),
 'hair1':('head',(-.05,-.05,1.70),(-.12,-.10,1.56)),'hair2':('head',(-.07,.03,1.66),(-.10,.02,1.47)),
 'clav.L':('chest',(.03,.0,1.35),(.142,.002,1.325)),'arm.L':('clav.L',(.150,.002,1.305),(.216,.012,1.078)),'fore.L':('arm.L',(.216,.012,1.078),(.290,-.010,.890)),
 'hand.L':('fore.L',(.290,-.010,.890),(.306,-.014,.795)),'fing.L':('hand.L',(.306,-.014,.795),(.300,-.018,.72)),'thumb.L':('hand.L',(.292,-.034,.860),(.284,-.066,.79)),
 'thigh.L':('hips',(.088,0,.88),(.127,-.008,.535)),'shin.L':('thigh.L',(.127,-.008,.535),(.172,.010,.12)),'foot.L':('shin.L',(.172,.010,.10),(.188,-.10,.035)),'toe.L':('foot.L',(.188,-.10,.035),(.202,-.19,.03)),
}
for k in [k for k in BONES if k.endswith('.L')]:
    p,a,b=BONES[k]; BONES[k[:-1]+'R']=(p[:-1]+'R' if p.endswith('.L') else p,(-a[0],a[1],a[2]),(-b[0],b[1],b[2]))

# ------------------------------------------------------------------ atlas layout (2048 body, 2048 face)
A=2048
RG=dict(torsoF=(0,0,760,800),torsoB=(760,0,760,800),shortsF=(0,800,760,480),shortsB=(760,800,760,480),arm=(1520,0,264,1000),leg=(1784,0,264,1280),
 hand=(1520,1000,264,280),hair=(0,1280,512,512),band=(512,1280,256,128),sole=(512,1408,256,256),ear=(512,1664,256,256),shoeF=(768,1280,400,768),shoeS=(1168,1280,880,640),extra=(0,1792,512,256),extra2=(1168,1920,880,128))
S=1700
def uvr(r,x,y):
    X,Y,W,H=RG[r]; x=min(max(x,2),W-2); y=min(max(y,2),H-2); return ((X+x)/A,1-(Y+y)/A)
def planar(front,back,ztop,yf,ob=.6):
    def f(p,n,i,ny=[None]):
        r=front if n.y<=0.02 else back; s=max(-1,min(1,p.x/.035))
        d=max(0,(p.y-yf) if r==front else (.09-p.y))
        x=p.x+s*ob*d
        if r==back: x=-x
        return uvr(r,RG[r][2]/2+x*S,(ztop-p.z)*S)
    return f

def ring(z,w,f,b,cy=0,e=.92,n=16,cx=0,rot=0):
    o=[]
    for i in range(n):
        a=2*pi*(i+rot)/n; sn,cs=math.sin(a),math.cos(a); sp=lambda v:math.copysign(abs(v)**e,v)
        o.append(V((cx+w*sp(sn),cy-(f if cs>0 else b)*sp(cs),z)))
    return o
def quads(m,n,close=True): return [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n if close else n-1)]

HDZ=.016; HERO=[0]  # set while the player is being built: her proportions are measured from the concept drawing
def wtilt(y,z): return (.20 if HERO[0] else .12)*y*sstep(.93,1.0,z)
HT=[(1.005,.1230,.090,.075,0),(1.070,.0965,.086,.066,-.001),(1.112,.0905,.086,.066,-.002),(1.113,.0950,.095,.076,-.002),(1.150,.0965,.098,.080,-.001),(1.191,.1140,.115,.086,0),
    (1.232,.1440,.125,.092,0),(1.296,.1440,.080,.092,.006),(1.371,.1300,.046,.052,.028),(1.386,.082,.048,.048,.028),(1.403,.0455,.042,.050,.022),(1.44,.0430,.038,.048,.018),(1.50,.0425,.036,.045,.010)]
HP=[(1.037,.1100,.090,.072,0),(1.041,.1200,.0945,.077,0),(1.010,.1310,.0985,.083,.001),(.968,.1500,.102,.094,.002),(.920,.1710,.105,.106,.002),(.880,.1825,.103,.107,.002)]
def soften(vs,ws,fs,armf,st):
    new={}
    def mid(a,b,t,k):
        a,b,t=(a,b,t) if a<b else (b,a,1-t); q=(a,b,round(t,3))
        if q not in new:
            p=V(vs[a]).lerp(V(vs[b]),t); fr=max(0,1-(abs(p.x)/.105)**2)*(p.y<0); new[q]=len(vs); vs.append(p+V((0,-k*fr,0))); ws.append({n:lerp(ws[a].get(n,0),ws[b].get(n,0),t) for n in {**ws[a],**ws[b]}})
        return new[q]
    def cut(f,R):   # f = lower edge a,b / upper edge c,d
        a,b,c,d=f; row=[(a,b)]+[(mid(a,d,t,k),mid(b,c,t,k)) for t,k in R]+[(d,c)]; return [(p[0],p[1],q[1],q[0]) for p,q in zip(row,row[1:])]
    out=[]
    for f in fs: i=min(f)//16; out+=cut(f,((.40,.0035),(.72,.0045))) if i==5 else cut(f,((.30,.0055),(.65,.0060))) if i==6 else [f]
    MIDS[:]=[(k,a,b,t) for (a,b,t),k in new.items()]; return out,armf
MIDS=[]
def body(cfg):
    m=Mesh(random.Random(4)); B=cfg.get('bulk',1); BL=cfg.get('belly',0); LW=cfg.get('leg',1); AW=cfg.get('arm',1); SM=cfg.get('smooth',.10)
    tr=[]; r=random.Random(9)
    def tint(base='#ffffff',a=.05):
        c=srgb(base); return lambda i:tuple(q*(1+r.uniform(-a,a)) for q in c)
    # ---- torso --------------------------------------------------------------
    T=[(.98,.112,.078,.085,.002),(1.035,.107,.078,.081,0),(1.070,.0935,.072,.073,-.002),(1.102,.0925,.073,.073,-.002),
       (1.103,.1005,.082,.081,-.002),(1.165,.109,.091,.086,-.001),(1.226,.131,.114,.092,0),(1.292,.144,.101,.095,.002),(1.358,.130,.064,.078,.006),
       (1.382,.082,.050,.068,.012),(1.402,.050,.043,.051,.014),(1.44,.0435,.040,.046,.011),(1.50,.0435,.038,.045,.006)]
    if not cfg.get('crop',1): T[3]=(1.098,.103,.082,.077,-.002); T[4]=(1.10,.104,.083,.078,-.002); T[0]=(.96,.150,.098,.108,.003) if not cfg.get('tuck') else (.96,.115,.075,.085,0); T[1]=(1.0,.130,.094,.098,.002)
    if cfg.get('heroine'): T=HT
    if cfg.get('flat'): T[6]=(1.226,.132,.098,.091,0); T[7]=(1.292,.146,.095,.095,.002)
    vs=[]; ws=[]
    for k,(z,w,f,b,cy) in enumerate(T):
        g=B if k<10 else 1+(B-1)*.4; bl=BL*math.exp(-((z-1.06)/.10)**2)
        for i,p in enumerate(ring(z,w*g+bl*.5,f*g+bl,b*g+bl*.15,cy)):
            vs.append(p); h=sstep(1.00,1.07,z); c=sstep(1.10,1.19,z); n=sstep(1.37,1.405,z); hd=sstep(1.42,1.475,z)
            W={'hips':1-h,'spine':h*(1-c),'chest':h*c*(1-n),'neck':n*(1-hd),'head':hd}
            s=sstep(.075*g,.13*g,abs(p.x))*sstep(1.22,1.29,z)*(1-n)*.6
            if s>0: W['chest']-=s*W['chest']; W['clav.'+('L' if p.x>0 else 'R')]=s
            ws.append(W)
    hole=lambda i,j:6<=i<8 and j in (3,4,11,12)
    fs=[(i*16+j,i*16+(j+1)%16,(i+1)*16+(j+1)%16,(i+1)*16+j) for i in range(len(T)-1) for j in range(16) if not hole(i,j)]
    # armholes: boundary order starting at top centre, going to the back
    armf=[]
    for sd in (1,-1):
        jj=[4,5,5,5,4,3,3,3]; ii=[8,8,7,6,6,6,7,8]
        if sd<0: jj=[16-j for j in jj]
        hb=[i*16+j for i,j in zip(ii,jj)]
        sx=(B-1)*.13
        AR=[((.146+sx,.002,1.304),(.76,0,-.65),.046,.054,(.55,0)),((.152+sx,.003,1.262),(.45,0,-.90),.049,.056,(.92,0)),((.160+sx,.005,1.210),(.25,0,-.97),.0385,.046,(1,0)),
            ((.199+sx,.010,1.110),(.38,.03,-.92),.0305,.0345,(.88,.12)),((.221+sx,.012,1.062),(.30,-.02,-.95),.0430,.0420,(.45,.55)),((.230+sx,.009,1.020),(.28,-.06,-.95),.0405,.0405,(.08,.92)),
            ((.258+sx,.0,.955),(.30,-.10,-.95),.0290,.0305,(0,1)),((.284+sx,-.010,.893),(.25,-.10,-.95),.0205,.0215,(0,.75))]
        if cfg.get('heroine'):
            AR=[((.146,.024,1.313),(.944,0,-.33),.052,.054,(.55,0)),((.163,.021,1.273),(.57,0,-.82),.049,.055,(.92,0)),((.163,.018,1.228),(.22,0,-.97),.0425,.047,(1,0)),
                ((.2045,.014,1.114),(.39,.03,-.92),.0350,.0360,(.88,.12)),((.2300,.012,1.062),(.20,-.02,-.98),.0510,.0440,(.45,.55)),((.2367,.009,1.034),(.25,-.06,-.97),.0505,.0430,(.08,.92)),
                ((.2750,.0,.955),(.36,-.10,-.93),.0330,.0325,(0,1)),((.3020,-.010,.897),(.30,-.10,-.95),.0195,.0220,(0,.75))]
        st=len(vs)
        for k,(c,d,ro,ry,wt) in enumerate(AR):
            c=V((c[0]*sd,c[1],c[2])); d=V((d[0]*sd,d[1],d[2])).normalized(); bk=(V((0,1,0))-d*d.y).normalized(); o=bk.cross(d)*(1 if sd<0 else -1); o=o if o.x*sd>0 else -o
            if k>=6: ro,ry=ro*(1+(AW-1)*.5),ry*(1+(AW-1)*.5)
            else: ro,ry=ro*AW,ry*AW
            for q in range(8):
                a=2*pi*q/8; vs.append(c+o*ro*math.cos(a)+bk*ry*math.sin(a)); X='.'+('L' if sd>0 else 'R')
                u,f=wt; W={'arm'+X:u,'fore'+X:f}
                if k<2: W['clav'+X]=1-u
                if k==7: W['hand'+X]=.25
                ws.append(W)
        loops=[hb]+[[st+k*8+q for q in range(8)] for k in range(len(AR))]
        for k in range(len(loops)-1):
            for q in range(8):
                f=(loops[k][q],loops[k][(q+1)%8],loops[k+1][(q+1)%8],loops[k+1][q]); armf.append((f if sd<0 else f[::-1],k,q,sd))
    if HERO[0]:   # rounder bust and shoulder: extra rows between two rings
        fs,armf=soften(vs,ws,fs,armf,st)
    vs=[V(v) for v in vs]
    # orientation check
    f=armf[8][0]; 
    P=[vs[k] for k in f]; c=sum(P,V())/4
    if fnormal(P).dot(c-V((.150+(B-1)*.13,.003,1.24)))<0: armf=[(f[::-1],k,q,s) for f,k,q,s in armf]
    P=[vs[k] for k in fs[0]]
    if fnormal(P).y>0: fs=[f[::-1] for f in fs]
    pl=planar('torsoF','torsoB',1.47,-.10)
    al=[0,.05,.10,.155,.26,.31,.35,.42,.46]
    uvs=[]; 
    for f in fs:
        P=[vs[k] for k in f]; n=fnormal(P); uvs.append([pl(p,n,0) for p in P])
    for f,k,q,sd in armf:
        lab={}
        F=[(q,k),(q+1,k),(q+1,k+1),(q,k+1)]
        L=[]
        for t in f:
            # recover (q,k) of corner
            for (qq,kk) in F:
                src=(armf_loops(vs,kk,qq%8,sd,len(T)))
                if src==t: L.append((qq,kk)); break
        uvs.append([uvr('arm',(((x/8+.0625+.5)%1.0001 if False else x/8)*264),min(998,al[y]*2150)) for x,y in L])
    nk=[sum(V(vs[k]).z for k in f)/4>1.365 for f in fs]+[False]*len(armf)
    # shoulder and arm flow into the chest without a crease: faces around the armhole share blended normals
    blend=[.85 if max(abs(V(vs[k]).x) for k in f)>.10 and 1.23<sum(V(vs[k]).z for k in f)/4<1.40 else SM for f in fs]+[(.85,.55,.30)[k] if k<3 else SM for _,k,_,_ in armf]
    m.add(vs,fs+[a[0] for a in armf],'body',uvs,tint(),lambda i:.6 if nk[i] else blend[i] if HERO[0] else SM,ws)
    # ---- hands ---------------------------------------------------------------
    for sd in (1,-1):
        X='.'+('L' if sd>0 else 'R'); sx=(B-1)*.13; ca,sa=math.cos(-.80),math.sin(-.80); hc=(.286,-.010,.890); hs=1.14
        def H(p): x,y,z=[(p[i]-hc[i])*hs for i in range(3)]; return V(((hc[0]+x*ca-y*sa+sx)*sd,hc[1]+x*sa+y*ca,hc[2]+z))
        def put(rings,w,sm=.3,cap=(0,1)):
            rr=[[H(p) for p in q] for q in rings]; ww=[w(k) if callable(w) else w for k in range(len(rings)) for _ in rings[0]]
            m.loft(rr,'body',tint(),sm,cap,lambda p,n,i:uvr('hand',132+(p.y+.02)*1500+p.x*sd*200-60,(.93-p.z)*1150),ww)
        def bx(c,t,y,n=8): # rounded box ring in x(thickness),y(width)
            q=[(-.55,-1),(.55,-1),(1,-.6),(1,.6),(.55,1),(-.55,1),(-1,.6),(-1,-.6)]; return [(c[0]+a*t,c[1]+b*y,c[2]+(b*c[3] if len(c)>3 else 0)) for a,b in q]
        if cfg.get('heroine'):
            # hands measured from the drawing: slim wrist, flat palm, one broad finger wedge folding inwards, separate thumb
            def put2(rings,w,sm=.12,cap=(0,1)):
                rr=[[V((p[0]*sd,p[1],.90+(p[2]-.90)*.90)) for p in q] for q in rings]; ww=[w(k) for k in range(len(rings)) for _ in rings[0]]
                m.loft(rr,'body',tint(),sm,cap,lambda p,n,i:uvr('hand',132+(p.y+.02)*1500+p.x*sd*200-60,(.93-p.z)*1150),ww)
            e=V((.50,.866,0)); nn=V((.866,-.50,0))   # e: index -> little finger, nn: back of the hand
            def sec(c,a,b): return [V(c)+e*u*a+nn*v*b for u,v in ((-1,-.45),(-.7,1),(.7,1),(1,.45),(.75,-1),(-.75,-1))]
            put2([sec((.3000,-.0095,.910),.0175,.0165),sec((.3035,-.0105,.888),.0205,.0150),sec((.3150,-.0125,.846),.0335,.0165),sec((.3290,-.0145,.806),.0340,.0165),sec((.3290,-.0145,.796),.0305,.0140)],lambda k:{'hand'+X:.75 if k==0 else 1,'fore'+X:.25 if k==0 else 0})
            for j in range(4):
                o=j-1.5; L=(.96,1.05,1.0,.86)[j]; rr=[]
                for cx,cz,sp,wd,th in ((.3300,.806,.0162,.0082,.0130),(.3265,.752,.0158,.0080,.0120),(.3080,.716,.0138,.0072,.0095),(.2935,.692,.0112,.0056,.0060)):
                    c=V((cx,-.0145,.806-(.806-cz)*L))+e*o*sp; rr.append([c+e*u*wd+nn*v*th for u,v in ((-1,-.8),(-1,.8),(1,.8),(1,-.8))])
                put2(rr,lambda k:{'hand'+X:.6 if k==0 else 0,'fing'+X:.4 if k==0 else 1})
            th=[((.2960,-.0260,.868),.0150,.0120),((.2850,-.0420,.838),.0150,.0120),((.2830,-.0500,.806),.0128,.0110),((.2820,-.0520,.772),.0112,.0095),((.2765,-.0520,.752),.0055,.0060)]
            put2([[V((c[0]+u*a,c[1]+v*b,c[2])) for u,v in ((-1,-.5),(-.4,-1),(.8,-.8),(1,.5),(.2,1),(-.8,.7))] for c,a,b in th],lambda k:{'hand'+X:1 if k==0 else .3 if k==1 else 0,'thumb'+X:0 if k==0 else .7 if k==1 else 1})
            continue
        put([bx((.2785,-.009,.912),.0130,.0130),bx((.2875,-.011,.880),.0165,.0180),bx((.298,-.013,.842),.0160,.0335),bx((.3040,-.014,.802),.0145,.0355),bx((.3055,-.014,.790),.010,.033)],lambda k:{'hand'+X:.75 if k==0 else 1,'fore'+X:.25 if k==0 else 0})
        for j,(y,L) in enumerate(((-.0390,.066),(-.0218,.075),(-.0045,.071),(.0125,.058))):
            w=.0090; t=.0098
            pts=[(.3045,y,.799),(.3045,y*1.05-.002,.799-L*.42),(.2960,y*1.05-.003,.799-L*.76),(.2820,y*1.05-.004,.799-L*1.00)]
            put([[(p[0]+a*t*s,p[1]+b*w*s,p[2]) for a,b in ((-1,-.8),(1,-1),(1,1),(-1,.8))] for p,s in zip(pts,(1,1.02,.95,.68))],lambda k:{'hand'+X:.6 if k==0 else 0,'fing'+X:.4 if k==0 else 1})
        th=[((.290,-.026,.872),.0125),((.288,-.046,.842),.0135),((.284,-.056,.812),.0115),((.278,-.059,.784),.0075)]
        put([[(c[0]+a*w,c[1]+b*w*.9,c[2]+b*w*.5) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for c,w in th],lambda k:{'hand'+X:1 if k==0 else .3 if k==1 else 0,'thumb'+X:0 if k==0 else .7 if k==1 else 1})
    # ---- legs ------------------------------------------------------------------
    LG=[(.87,.087,.004,.070,.076),(.795,.0905,.003,.0815,.084),(.68,.1040,-.001,.0635,.070),(.590,.1225,-.006,.0435,.0500),(.552,.1275,-.010,.0475,.0550),(.522,.1290,-.009,.0445,.0510),(.470,.1385,-.001,.0530,.0510),
        (.402,.1490,.007,.0670,.0610),(.335,.1560,.010,.0560,.0540),(.25,.1660,.011,.0390,.0415),(.17,.1715,.010,.0310,.0360),(.12,.172,.010,.030,.034)]
    if cfg.get('heroine'):
        LG=[(.87,.0975,.004,.078,.080),(.800,.1035,.001,.0870,.0880),(.690,.1160,-.002,.0720,.0765),(.595,.1290,-.005,.0530,.0580),(.553,.1365,-.008,.0500,.0560),(.520,.1420,-.007,.0495,.0515),(.470,.1480,.005,.0585,.0560),
            (.412,.1560,.015,.0690,.0640),(.335,.1655,.015,.0565,.0550),(.262,.1755,.011,.0425,.0435),(.19,.1840,.010,.0325,.0365),(.13,.1850,.010,.030,.034)]
    LWt=[(0,.35),(0,.95),(0,1),(.05,.95),(.4,.6),(.65,.35),(.95,.05),(1,0),(1,0),(1,0),(1,0),(1,0)]
    for sd in (1,-1):
        X='.'+('L' if sd>0 else 'R'); vs=[]; ws=[]; al=[]
        for k,(z,cx,cy,rx,ry) in enumerate(LG):
            q=LW if z>.2 else 1+(LW-1)*.5
            if cfg.get('trouser') and .3<z<.5: rx,ry=max(rx,.052),max(ry,.056)
            for p in ring(z,rx*q,ry*q,ry*q,cy,1,8,cx,.5): vs.append((p.x*sd,p.y,p.z)); s,t=LWt[k]; ws.append({'shin'+X:s,'thigh'+X:t,'hips':1-s-t})
        n=8; fs=quads(len(LG),n); uv=[]
        for f in fs:
            i,j=f[0]//n,f[0]%n; a,b=[(.87-LG[q][0])*1690 for q in (i,i+1)]; uv.append([uvr('leg',j*33,a),uvr('leg',(j+1)*33,a),uvr('leg',(j+1)*33,b),uvr('leg',j*33,b)])
        P=[V(vs[k]) for k in fs[0]]
        if fnormal(P).dot(sum(P,V())/4-V((LG[0][1]*sd,0,.83)))<0: fs=[f[::-1] for f in fs]; uv=[u[::-1] for u in uv]
        m.add(vs,fs,'body',uv,tint(),SM,ws)
    # ---- shorts / hips ------------------------------------------------------------
    hw=cfg.get('hip',1)
    P=[(1.031,.1005,.076,.078,0),(1.035,.1110,.085,.086,0),(.997,.1190,.090,.095,.001),(.945,.1430,.098,.112,.003),(.890,.1660,.099,.122,.004),(.848,.1775,.095,.114,.004)]
    if cfg.get('crop',1)==0: P=[(1.03,.110,.085,.09,0),(1.034,.122,.093,.096,0)]+P[2:]
    if cfg.get('heroine'): P=HP
    vs=[];ws=[];pu=planar('shortsF','shortsB',1.055,-.085)
    for z,w,f,b,cy in P:
        for p in ring(z,w*hw+BL*.4*(z>.95),f*hw+BL*.8*(z>.95),b*hw,cy):
            p.z+=wtilt(p.y,z); vs.append(p); s=sstep(.90,.85,z)*sstep(0,.05,abs(p.x))*.6; sp=sstep(.96,1.03,z)*.45; W={'hips':1-s-sp,'spine':sp}
            if s: W['thigh.'+('L' if p.x>0 else 'R')]=s
            ws.append(W)
    fs=quads(len(P),16); mid=len(vs); vs.append(V((0,.012,.842 if cfg.get('heroine') else .817))); ws.append({'hips':1})
    long=cfg.get('trouser'); hem=[(.822,.0915,.011,.0880,.0985),(.803,.0915,.010,.0875,.0955)]
    if cfg.get('skirt'): hem=[(.80,.095,.004,.10,.112),(.70,.104,0,.104,.112),(.60,.112,-.002,.106,.11)]
    hs_=.011
    if cfg.get('heroine'): hem=[(.850,.0975,.010,.0885,.1000),(.834,.0985,.008,.0890,.0975)]; hs_=.021
    LL=[]
    for sd in (1,-1):
        X='.'+('L' if sd>0 else 'R'); top=[5*16+(j if sd>0 else (16-j)%16) for j in range(9)]+[mid]; loops=[top]
        for hi,(z,cx,cy,rx,ry) in enumerate(hem):
            st=len(vs)
            for j in range(10):
                a=math.radians(-45+j*270/8 if j<9 else 270); x=cx*hw+rx*hw*math.copysign(abs(math.sin(a))**.9,math.sin(a)); vs.append(V((max(x,.0045)*sd,cy-ry*hw*math.copysign(abs(math.cos(a))**.9,math.cos(a)),z+(hs_*math.sin(a) if not cfg.get('skirt') else 0))))
                ws.append({'thigh'+X:.8 if hi==0 else 1,'hips':.2 if hi==0 else 0})
            loops.append([st+j for j in range(10)])
        for k in range(len(loops)-1):
            for j in range(10):
                f=(loops[k][j],loops[k][(j+1)%10],loops[k+1][(j+1)%10],loops[k+1][j]); fs.append(f if sd>0 else f[::-1])
        LL.append((loops[-1],sd,X))
    Q=[vs[k] for k in fs[16]]
    if fnormal(Q).y>0: fs=[f[::-1] for f in fs]
    def hipuv(ff):
        o=[]
        for f in ff:
            Q=[vs[k] for k in f]; o.append([pu(p,fnormal(Q),0) for p in Q])
        return o
    vs=[V(p) for p in vs]; m.add(vs,fs,'body',hipuv(fs),tint(a=.0),.7,ws)
    if not long:
        rr=random.Random(12)
        for loop,sd,X in LL: # frayed hem: zig-zag strip + inner lip
            c=sum((vs[k] for k in loop),V())/10; N=len(loop); a=[];b=[];cc=[]
            for j in range(N):
                for t in (0,1/3,2/3):
                    p=vs[loop[j]].lerp(vs[loop[(j+1)%N]],t); o=(p-c); o.z=0; o.normalize(); zz=len(a)
                    a.append(p+o*.0015+V((0,0,.006 if zz%2 else .001))); b.append(p+o*(.002+.002*(zz%2))+V((0,0,-.020-(.009*rr.random() if zz%2 else -.004)))); cc.append(p-o*.010+V((0,0,-.006)))
            n=len(a); fr=cfg.get('fray','#c9c6bd')
            m.loft([a,b,cc],'body',tint(fr,.05),.2,(0,0),lambda p,n,i:uvr('extra' if cfg.get('crop',1) else 'sole',240+p.x*600,120+p.z*60),[{'thigh'+X:1}]*(3*n))
    # ---- shoes -------------------------------------------------------------------------
    for sd in (1,-1):
        X='.'+('L' if sd>0 else 'R'); boot=cfg.get('boot'); sw=.9 if not boot else 1.05
        M_=Mesh(random.Random(5))
        def sw_(p): t=sstep(-.075,-.125,p.y); return t
        def shoeuv(p,n,i):
            if HERO[0] and n.y>.3: return uvr('shoeS',830+max(-.05,min(.05,p.x))*900,(.205-p.z)*3000)   # heel: plain canvas
            if abs(n.x)>.72: return uvr('shoeS',(p.y+.20)*3000,(.205-p.z)*3000)
            return uvr('shoeF',200+p.x*3000,(.112-(p.z*.8+p.y))*2700)
        out=[(0,-.200),(.031,-.193),(.051,-.163),(.057,-.115),(.052,-.06),(.045,-.01),(.045,.035),(.030,.066),(0,.074)]
        if cfg.get('heroine'): out=[(x*.97,y*(.93 if y<0 else .86)) for x,y in out]
        outl=[V((x,y,0)) for x,y in out]+[V((-x*.92,y,0)) for x,y in out[-2:0:-1]]
        N=len(outl); zt=(lambda y:.031+.004*sstep(-.06,-.15,y)) if cfg.get('heroine') else (lambda y:.040+.010*sstep(-.08,-.17,y))
        sr=[[p*.95+V((0,-.003,0)) for p in outl],[V((p.x*1.02,p.y,.008)) for p in outl],[V((p.x*1.02,p.y,zt(p.y))) for p in outl],[V((p.x*.90,p.y*.955-.002,zt(p.y)+.001)) for p in outl]]
        so=cfg.get('solec','#ffffff')
        M_.loft(sr,'body',tint(so,.03),0,(1,0),lambda p,n,i:uvr('sole',128+p.x*1500+p.y*200,128+p.y*500+p.z*900))
        SL=[(.040,-.192,.069,.0540),(.066,-.178,.067,.0510),(.084,-.122,.065,.0470),(.106,-.076,.061,.0415),(.130,-.052,.057,.0385),(.155,-.0430,.054,.0380),(.178,-.044,.057,.0410),(.180,-.037,.049,.0345)]
        if cfg.get('heroine'): SL=[(.033,-.179,.060,.0525),(.056,-.163,.059,.0480),(.078,-.112,.057,.0440),(.104,-.066,.054,.0395),(.130,-.050,.051,.0375),(.158,-.0425,.049,.0370),(.184,-.043,.051,.0395),(.187,-.036,.044,.0335)]
        if boot: SL=SL[:4]+[(.135,-.052,.060,.045),(.20,-.05,.062,.047),(.30,-.054,.066,.052),(.302,-.046,.058,.045)]
        rs=[]
        for k_,(z,yf,yb,w) in enumerate(SL):
            q=[]
            for i in range(16):
                a=2*pi*i/16; sn,cs=math.sin(a),math.cos(a); e=.82; el=V((w*math.copysign(abs(sn)**e,sn),(yf if cs>0 else yb)*abs(cs)**.9,z)); o=outl[i]
                t=(1,.9,.35)[k_] if k_<3 else 0; oo=V((o.x*(.975,.90,.86)[min(k_,2)],max(o.y,((-.182,-.166,-.114) if cfg.get('heroine') else (-.196,-.182,-.126))[min(k_,2)])*(.985 if k_==0 else .96),z)); p=el.lerp(oo,t)
                if k_==0: p.z=zt(p.y)+.0005
                elif k_==1: p.z=z+.004*sstep(-.08,-.17,p.y)
                q.append(p)
            rs.append(q)
        M_.loft(rs,'body',tint(cfg.get('shoec','#ffffff'),.04),lambda i:.35,(0,0),shoeuv) if False else M_.loft(rs,'body',tint(cfg.get('shoec','#ffffff'),.04),.35,(0,0),shoeuv)
        if cfg.get('heroine'): M_.v=[V((p.x,p.y,.016+p.z*(.171/.187))) for p in M_.v]
        rot=(.42 if cfg.get('heroine') else .16)*sd
        M_.w=[({'toe'+X:sw_(p),'foot'+X:1-sw_(p)} if p.z<.09 else {'foot'+X:1-.55*sstep(.10,.18,p.z),'shin'+X:.55*sstep(.10,.18,p.z)}) for p in M_.v]
        m.push(((.1845 if cfg.get('heroine') else .172)*sd,.004,0),(0,0,rot),(sd,1,1)); m.merge(M_); m.pop()
    return m

def armf_loops(vs,k,q,sd,nT):
    if k==0:
        jj=[4,5,5,5,4,3,3,3]; ii=[8,8,7,6,6,6,7,8]; j=jj[q] if sd>0 else 16-jj[q]; return ii[q]*16+j
    return nT*16+(0 if sd>0 else 64)+(k-1)*8+q

# ------------------------------------------------------------------ head
HR=[(1.4315,.012,-.052,.02,.034),(1.428,.0275,-.0800,.05,.044),(1.438,.0435,-.0885,.068,.039),(1.455,.0590,-.0865,.080,.030),(1.471,.0692,-.0870,.088,.021),(1.486,.0745,-.0875,.092,.011),(1.500,.0780,-.0875,.095,.005),
    (1.515,.0785,-.0870,.097,.003),(1.530,.0790,-.0860,.099,0),(1.545,.0800,-.0835,.100,0),(1.560,.0805,-.0845,.101,0),(1.575,.0810,-.0880,.101,0),(1.600,.0815,-.0880,.100,0),(1.630,.0800,-.0800,.096,0),(1.660,.0720,-.0630,.085,0),(1.685,.0550,-.0400,.065,0),(1.700,.030,-.015,.035,0)]
def hprof(z):
    for a,b in zip(HR,HR[1:]):
        if a[0]<=z<=b[0] or (b is HR[-1]) or z<HR[1][0]:
            if a[0]<=z<=b[0]: t=(z-a[0])/(b[0]-a[0]); return [lerp(p,q,t) for p,q in zip(a[1:],b[1:])]
    return list(HR[-1][1:])
FS=5000 # px per metre on the face sheet
def fuv(p,n=None,i=0):
    s=1 if p.x>0 else -1; s=0 if abs(p.x)<1e-4 else s; x=p.x+s*.75*max(0,p.y+.055); return (min(.998,max(.002,.5+x*FS/2048)),min(.998,max(.002,1-(1.715-p.z)*FS/2048)))
def fpx(x,z): return (1024+x*FS,(1.715-z)*FS)
def head(cfg):
    if cfg.get('heroine'): return heroine.head(fuv)
    m=Mesh(random.Random(6)); g=lambda x,s:math.exp(-(x/s)**2); nk=cfg.get('nose',1); jw=cfg.get('jaw',1)
    zs=[1.4315,1.428,1.438,1.448,1.458,1.466,1.472,1.478,1.486,1.4925,1.498,1.504,1.512,1.522,1.532,1.542,1.552,1.562,1.574,1.588,1.605,1.630,1.660,1.685,1.700]
    sx=[0,.075,.15,.25,.36,.48,.60,.73,.85,.94,.985,1]; bk=[(.99,.25),(.93,.5),(.78,.75),(.52,.92),(.25,.99),(0,1)]
    rows=[]
    for ri,z in enumerate(zs):
        w,yf,yb,rise=hprof(z) if ri>1 else list(HR[ri][1:])
        if z<1.5: w=w*(1+(jw-1)*sstep(1.52,1.45,z))
        ym=.012; half=[]
        for q in sx:
            x=w*q; y=ym-(ym-yf)*(1-q**2.35)**(1/2.35) if q<1 else ym
            zz=z+rise*(1-(ym-y)/(ym-yf))
            d=0; ax=abs(x)
            A_=max(0,min(1,(1.556-z)/.045))**1.25*.0190 if z>=1.4985 else (.0125 if z>1.492 else 0)
            d-=A_*nk*g(x,lerp(.0155,.0085,sstep(1.500,1.54,z)))
            d+=.0065*g(ax-.034,.017)*g(z-1.541,.0125); d-=.0035*g(ax-.032,.022)*g(z-1.576,.008); d-=.0035*g(ax-.047,.018)*g(z-1.512,.014)
            d-=.0042*g(x,.032)*(g(z-1.4755,.0045)+.95*g(z-1.466,.0050)); d+=.003*g(x,.02)*g(z-1.456,.005); d-=.003*g(x,.016)*g(z-1.438,.010); d+=.002*g(ax-.041,.007)*g(z-1.480,.006)
            half.append((x,y+d,zz))
        for a,b in bk: half.append((w*a,ym+(yb-ym)*b,z+rise*(1+.25*b)))
        rows.append([V(p) for p in half]+[V((-p[0],p[1],p[2])) for p in half[-2:0:-1]])
    n=len(rows[0]); vs=[p for r in rows for p in r]; fs=quads(len(rows),n)
    if fnormal([vs[k] for k in fs[12*n]]).y>0: fs=[f[::-1] for f in fs]
    fs.append([(len(rows)-1)*n+j for j in range(n)]); fs.append([j for j in range(n)][::-1])
    if fnormal([vs[k] for k in fs[-2]]).z<0: fs[-2]=fs[-2][::-1]
    if fnormal([vs[k] for k in fs[-1]]).z>0: fs[-1]=fs[-1][::-1]
    m.add(vs,fs,'face',fuv,'#ffffff',.78,[{'head':1}]*len(vs))
    # ears
    er=[(-.014,-.030),(-.021,-.004),(-.020,.016),(-.008,.032),(.010,.034),(.022,.022),(.024,.004),(.016,-.014),(.000,-.034)]
    for sd in (1,-1):
        c=V((.0785*sd,.012,1.535)); Q=lambda y,z,o:V((c.x+sd*(o+.45*(y+.012)),c.y+y,c.z+z)); k=len(er)
        rs=[[Q(y*.85,z*.88,-.006) for y,z in er],[Q(y,z,.008) for y,z in er],[Q(y*.92,z*.94,.0165) for y,z in er],[Q(y*.62,z*.68,.0125) for y,z in er]]
        eu=lambda p,n_,i:uvr('ear',128+(p.y-.012)*3600,128-(p.z-1.535)*3000)
        b=len(m.f); m.loft(rs,'body','#ffffff',.3,(0,1),eu,[{'head':1}]*(4*k))
    return m

def lock(m,pts,ws,ts,cfgcol='#ffffff',bone='head',b2=None,flat=0,sec=0,center=(0,.008,1.57)):
    """one angular hair lock: hexagonal section swept along pts; ws width, ts thickness; last ring tapers to a point"""
    pts=[V(p) for p in pts]; rs=[]; c0=V(center); r=m.rng
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); o=(p-c0).normalized(); o=(o-d*o.dot(d)).normalized(); s=d.cross(o); w,t=ws[i],ts[i]
        rs.append([p+s*a*w+o*b*t for a,b in ((-1,-.1),(-.42,.85),(.38,1),(1,0),(.45,-.7),(-.5,-.7))])
    n=len(pts); wt=[({'head':1-min(1,i/(n-1)*1.1),b2:min(1,i/(n-1)*1.1)} if b2 else {'head':1}) for i in range(n) for _ in range(6)]
    def huv(p,nn,i): j=i%6; q=i//6; return uvr('hair',40+((j*97+q*31+len(m.f)*13)%7)*62+(p.x+p.y)*160,60+(1.76-p.z)*1150)
    rr=random.Random(len(m.f)); cs=srgb(cfgcol)
    m.loft(rs,'body',lambda i:tuple(x*(1+rr.uniform(-.12,.14)) for x in cs),0,(1,1),huv,wt)

def hair_player(m):
    heroine.ears(m,uvr); heroine.band(m,uvr); heroine.hair(m,uvr,lambda *a,**k:lock(m,*a,**k))

# ------------------------------------------------------------------ painting
TT=[(1.035,.107,.078,.081,0),(1.070,.0935,.072,.073,-.002),(1.103,.1005,.082,.081,-.002),(1.165,.109,.091,.086,-.001),(1.226,.131,.114,.092,0),(1.292,.144,.101,.095,.002),(1.358,.130,.064,.078,.006),(1.382,.082,.050,.068,.012),(1.402,.050,.043,.051,.014)]
PT=[(1.035,.111,.085,.086,0),(.997,.119,.090,.095,.001),(.945,.143,.098,.112,.003),(.890,.166,.099,.122,.004),(.848,.1775,.095,.114,.004),(.79,.18,.098,.103,.003)]
def surf(tab,x,z,back):
    if HERO[0]: tab=[HT[i] for i in (0,1,3,4,5,6,7,8,9,10)] if tab is TT else HP[1:]+[(.80,.186,.096,.112,.003)]
    t=sorted(tab); z=min(max(z,t[0][0]),t[-1][0])
    for a,b in zip(t,t[1:]):
        if a[0]<=z<=b[0]: k=(z-a[0])/(b[0]-a[0]); w,f,bk,cy=[lerp(p,q,k) for p,q in zip(a[1:],b[1:])]; break
    q=min(1,abs(x)/w); e=.92; h=(1-q**(2/e))**(e/2); return cy+(bk if back else -f)*h
def tpt(x,z,back=False):
    r=RG['torsoB' if back else 'torsoF']; y=surf(TT,x,z,back); s=max(-1,min(1,x/.035)); d=max(0,.09-y) if back else max(0,y+.10)
    return (r[0]+380+(-1 if back else 1)*(x+s*.6*d)*S, r[1]+(1.47-z)*S)
def hpt(x,z,back=False):
    r=RG['shortsB' if back else 'shortsF']; y=surf(PT,x,z,back); z=z+wtilt(y,z); s=max(-1,min(1,x/.035)); d=max(0,.09-y) if back else max(0,y+.085)
    return (r[0]+380+(-1 if back else 1)*(x+s*.6*d)*S, r[1]+(1.055-z)*S)

def body_tex(cfg,path):
    WARM.add(cfg['skin']); c=Canvas(A,A,cfg['skin'],seed=7); sk=cfg['skin']; r=c.r
    def skinpaint(box,ang):
        c.dabs(int(box[2]*box[3]/900),[shade(sk,.10),shade(sk,-.12),mix(sk,'#b0582c',.4)],(26,80),(.02,.055),ang,3,box,blur=6)
    for k in ('torsoF','torsoB','arm','leg','hand','ear'): skinpaint(RG[k],(1.2,1.9))
    # collar bones, navel, spine
    ds=shade(sk,-.30); lt=shade(sk,.16)
    for s in (1,-1):
        if HERO[0]: c.poly([tpt(s*x,z) for x,z in ((0,1.347),(.013,1.357),(.050,1.361),(.095,1.366),(.095,1.361),(.050,1.354),(.016,1.350),(0,1.341))],ds,.42,blur=1.5); c.poly([tpt(s*x,z) for x,z in ((0,1.334),(.016,1.349),(.06,1.354),(.05,1.335),(0,1.300))],lt,.16,blur=5)
        else: c.brush([tpt(s*x,z) for x,z in ((.012,1.352),(.045,1.345),(.085,1.352))],ds,9,.35); c.brush([tpt(s*x,z) for x,z in ((.016,1.346),(.05,1.338),(.085,1.344))],lt,7,.35)
        c.poly([tpt(s*x,z) for x,z in ((.03,1.10),(.036,1.06),(.05,1.03),(.09,1.03),(.09,1.10))],shade(sk,-.18),.28,blur=6)
    c.brush([tpt(0,1.092),tpt(.001,1.07),tpt(0,1.052)],ds,8,.25); c.poly([tpt(x,z) for x,z in ((-.0022,1.070),(0,1.074),(.0022,1.070),(.0014,1.056),(-.0014,1.056))],shade(sk,-.5),.8)
    c.brush([tpt(0,1.35,True),tpt(0,1.2,True),tpt(0,1.04,True)],ds,14,.4,)
    if HERO[0]: # shadow of the chin on the throat, shaded fold in front of the armpit
        c.poly([tpt(x,z) for x,z in ((-.06,1.48),(.06,1.48),(.030,1.450),(.000,1.418),(-.026,1.402),(-.05,1.402))],shade(sk,-.50),.62,blur=3)
        for s in (1,-1): c.poly([tpt(s*x,z) for x,z in ((.098,1.296),(.128,1.312),(.160,1.312),(.160,1.21),(.10,1.21))],shade(sk,-.42),.85,blur=2)
    # limbs: broad painted planes (u=0 outer side)
    X,Y,W,H=RG['arm']
    if HERO[0]: # planes of the arm: shaded inner side, lit shoulder cap, calmer upper arm
        c.poly([(X+W*.52,Y+60),(X+W*.68,Y+110),(X+W*.70,Y+330),(X+W*.67,Y+640),(X+W*.70,Y+980),(X+W*.46,Y+980),(X+W*.45,Y+60)],shade(sk,-.34),.55,blur=1.5)
        c.poly([(X-9,Y+212),(X+W+9,Y+212),(X+W+9,Y+560),(X-9,Y+560)],shade(sk,-.22),.50,blur=1.5)
        c.poly([(X-9,Y+560),(X+W+9,Y+560),(X+W+9,Y+700),(X+W*.86,Y+745),(X+W*.72,Y+700),(X-9,Y+650)],shade(sk,-.20),.30,blur=1.5)
    X,Y,W,H=RG['leg']
    y=Y+(.87-.523)*1690
    for x0 in (0,W): c.poly([(X+x0-40,y-116),(X+x0+40,y-116),(X+x0+36,y-54),(X+x0-36,y-54)],shade(sk,.12),.28,blur=1); c.poly([(X+x0-37,y-52),(X+x0+37,y-52),(X+x0+40,y+4),(X+x0+18,y+84),(X+x0-6,y+84),(X+x0-40,y+4)],shade(sk,-.26),.60,blur=1)
    # hand: knuckles
    X,Y,W,H=RG['hand']; c.rect(X,Y+int(.12*1150),W,8,ds,.35,blur=4); c.rect(X,Y+int(.165*1150),W,6,ds,.25,blur=3); c.grad((X,Y+150,W,130),sk,shade(sk,-.2),0,.5)
    # ear bowl
    X,Y,W,H=RG['ear']
    if not cfg.get('heroine'): c.rect(X,Y,W,H,mix(sk,'#7a3a22',.18),.7); c.poly([(X+92,Y+60),(X+150,Y+52),(X+172,Y+100),(X+150,Y+150),(X+112,Y+170),(X+100,Y+120)],shade(sk,-.38),.75,blur=3,curve=True); c.line([(X+108,Y+84),(X+140,Y+90),(X+136,Y+130)],lt,8,.4,blur=2)
    # --- upper garment
    t=cfg['top']; col=t['c']
    def cloth(polys,col):
        for bk,pts in polys: c.poly([tpt(x,z,bk) for x,z in pts],col)
    if t['k']=='tank':
        F=[(0,1.296),(.049,1.303),(.064,1.334),(.0655,1.366),(.064,1.40),(.100,1.40),(.101,1.340),(.107,1.290),(.122,1.243),(.16,1.232),(.17,1.1035)]
        Bk=[(0,1.312),(.046,1.318),(.063,1.345),(.066,1.366),(.064,1.40),(.100,1.40),(.101,1.340),(.104,1.290),(.120,1.243),(.16,1.232),(.17,1.1035)]
        if HERO[0]: F=[(0,1.291),(.045,1.299),(.0605,1.311),(.0660,1.352),(.067,1.42),(.107,1.42),(.101,1.345),(.105,1.286),(.124,1.230),(.16,1.224),(.17,1.1128)]; Bk[-1]=(.17,1.1128); Bk[4]=(.066,1.42); Bk[5]=(.101,1.42)
        FL=list(F)   # her left strap as drawn, seen from the side it sits a little closer to the neck
        if HERO[0]: FL[3]=(.057,1.378); FL[4]=(.066,1.42); FL[5]=(.101,1.42); FL[6]=(.090,1.374)
        def full(h): return (FL if h is F else h)+[(-x,z) for x,z in h[::-1]]
        cloth([(False,full(F)),(True,full(Bk))],col)
        c.c.save(); c.c.clipPath(c.path([tpt(x,z) for x,z in full(F)]))
        if HERO[0]: c.poly([tpt(x,z) for x,z in ((-.2,1.236),(.2,1.236),(.2,1.188),(.075,1.186),(.03,1.198),(-.03,1.198),(-.075,1.186),(-.2,1.188))],'#262438',.24,blur=1.5); c.poly([tpt(x,z) for x,z in ((.075,1.30),(.2,1.30),(.2,1.10),(.082,1.10),(.075,1.186),(.092,1.236))],'#262438',.30,blur=1.5); c.poly([tpt(-x,z) for x,z in ((.075,1.30),(.2,1.30),(.2,1.10),(.082,1.10),(.075,1.186),(.092,1.236))],'#262438',.30,blur=1.5)
        else: c.poly([tpt(x,z) for x,z in ((-.2,1.226),(.2,1.226),(.2,1.18),(.10,1.182),(.04,1.172),(-.04,1.172),(-.10,1.182),(-.2,1.18))],shade(col,-.34),.62,blur=1.5)
        c.poly([tpt(x,z) for x,z in ((-.088,1.228),(.088,1.228),(.07,1.29),(-.07,1.29))],shade(col,.10),.40,blur=1.5)
        c.brush([tpt(x,z) for x,z in ((-.06,1.17),(0,1.163),(.06,1.17))],shade(col,.12),16,.35)
        c.dabs(260,[shade(col,.12),shade(col,-.2)],(20,70),(.05,.13),(-.3,.3),4,(0,300,760,360),blur=3,wrap=False)
        c.c.restore()
        c.c.save(); c.c.clipPath(c.path([tpt(x,z,True) for x,z in full(Bk)])); c.dabs(260,[shade(col,.12),shade(col,-.2)],(20,70),(.05,.13),(-.3,.3),4,(760,150,760,500),blur=3,wrap=False); c.c.restore()
        for bk,h in ((False,F),(True,Bk)):
            for sg in (1,-1):
                h=FL if h is F and sg>0 else (F if h is FL else h)
                c.line([tpt(sg*x,z,bk) for x,z in h[:4]],shade(col,-.40),4,.7,curve=False); c.line([tpt(sg*x,z,bk) for x,z in h[5:10]],shade(col,-.40),4,.7,curve=False)
    else:
        for k in ('torsoF','torsoB'):
            X,Y,W,H=RG[k]; neck=(1.47-t.get('neck',1.392))*S
            c.rect(X,Y+neck,W,H-neck,col)
            if t.get('stripe'):
                y=neck+20
                while y<H: c.wob((X+14,Y+y),(X+W-14,Y+y),t['stripe'],t.get('sw',22),1,3,9); y+=t.get('gap',56)
            c.dabs(420,[shade(col,.15),shade(col,-.22)],(20,80),(.05,.14),(1.1,2),4,(X,Y+int(neck)+4,W,H-int(neck)-4),blur=4,wrap=False)
            c.rect(X,Y+neck,W,16,t.get('collar',shade(col,-.25)))
        X,Y,W,H=RG['arm']; L=int(t.get('sleeve',.92)*H)
        c.rect(X,Y,W,L,col)
        if t.get('stripe'):
            y=24
            while y<L-10: c.wob((X+12,Y+y),(X+W-12,Y+y),t['stripe'],t.get('sw',22),1,3,5); y+=t.get('gap',56)
        c.dabs(200,[shade(col,.15),shade(col,-.22)],(16,60),(.06,.15),(1.1,2),4,(X,Y,W,L),blur=4,wrap=False); c.rect(X,Y+L-24,W,24,t.get('collar',shade(col,-.25)))
        c.poly([(X+20,Y+540),(X+110,Y+530),(X+90,Y+590),(X+30,Y+600)],shade(col,-.3),.4,blur=4)
        if t.get('buttons'):
            c.line([tpt(0,1.37),tpt(0,.99)],shade(col,-.35),4,.8)
            for z in (1.33,1.26,1.19,1.12,1.05): x,y=tpt(.012,z); c.c.drawCircle(x,y,9,c.P(shade(col,-.45))); c.c.drawCircle(x-1,y-2,7.5,c.P(t['buttons']))
        if t.get('apron'):
            ac=t['apron']; c.poly([tpt(x,z) for x,z in ((-.075,1.30),(.075,1.30),(.085,1.2),(.16,1.13),(.17,.98),(-.17,.98),(-.16,1.13),(-.085,1.2))],ac)
            c.line([tpt(-.07,1.295),tpt(-.085,1.37)],ac,16); c.line([tpt(.07,1.295),tpt(.085,1.37)],ac,16); c.line([tpt(x,1.288) for x in (-.07,0,.07)],shade(ac,.3),3)
            c.line([tpt(-.06,1.37,True),tpt(.12,1.10,True)],ac,16); c.line([tpt(.06,1.37,True),tpt(-.12,1.10,True)],ac,16); c.rect(760,RG['torsoB'][1]+(1.47-1.10)*S,760,24,ac)
    # --- lower garment
    b=cfg['bottom']; dn=b['c']
    for bk,k in ((False,'shortsF'),(True,'shortsB')):
        X,Y,W,H=RG[k]; box=(X,Y,W,H); c.rect(X,Y,W,H,dn)
        with c.clip(box):
            ln=mix(shade(dn,-.45),'#4e5f7c',.5); hi=shade(dn,.30)
            for sg in (1,-1):
                q=[hpt(sg*x,z,bk) for x,z in ((.045,.955),(.12,.945),(.135,.86),(.12,.80),(.05,.80),(.035,.87))]; c.poly(q,shade(dn,.30),.55,blur=22)
                c.poly([hpt(sg*x,z,bk) for x,z in ((.0,.90),(.03,.86),(.035,.79),(0,.79))],shade(dn,-.4),.30,blur=14)
            c.dabs(600,[shade(dn,.30),shade(dn,-.22),mix(dn,'#5d76a0',.5)],(10,40),(.03,.09),(-.15,.15),7,box,blur=2,wrap=False)
            if b.get('denim'):
                for sg in (1,-1):
                    for i in range(4): c.brush([hpt(sg*x,z,bk) for x,z in ((.02,.905-i*.014),(.07,.90-i*.02),(.12,.905-i*.022))],shade(dn,-.25) if i%2 else shade(dn,.4),8,.30)
                    if not bk:
                        pk=[(.084,1.000),(.088,.978),(.100,.962),(.120,.955),(.152,.960)] if HERO[0] else [(.044,.998),(.047,.974),(.060,.957),(.090,.948),(.160,.948)]
                        c.poly([hpt(sg*x,z) for x,z in pk+[(.15,1.0)]],shade(dn,-.10),.5); HERO[0] and c.line([hpt(sg*x,z) for x,z in ((.096,.990),(.116,.978),(.142,.977))],shade(dn,-.22),5,.55); c.line([hpt(sg*x,z) for x,z in pk],ln,9,.95); c.line([hpt(sg*(x-.004),z-.0085) for x,z in pk],ln,3.6,.85)
                        c.line([hpt(sg*(x-.001),z+.0035) for x,z in pk],hi,2.5,.7)
                    else:
                        pk=[(.040,.965),(.105,.972),(.108,.910),(.074,.893),(.042,.905)]; c.poly([hpt(sg*x,z,1) for x,z in pk],shade(dn,.08),.8); c.line([hpt(sg*x,z,1) for x,z in pk],ln,5,.85,curve=False,close=True); c.line([hpt(sg*(x*.93+.005),z*.93+.0655,1) for x,z in pk],hi,2,.7,curve=False,close=True)
                        c.line([hpt(sg*x,z,1) for x,z in ((0,.975),(.07,.988),(.13,.995))],ln,4,.8)
                    c.line([hpt(sg*.2,z,bk) for z in (1.0,.93,.86,.79)],ln,7,.6)
                # waistband
                c.poly([hpt(x,z,bk) for x,z in ((-.2,1.035),(.2,1.035),(.2,1.004),(0,1.002),(-.2,1.004))],shade(dn,-.06),.9); c.line([hpt(x/50,1.003,bk) for x in range(-7,8)],ln,9,.95); c.line([hpt(x/50,1.0245,bk) for x in range(-7,8)],hi,3,.65); c.line([hpt(x/50,1.007,bk) for x in range(-7,8)],hi,2,.6)
                for x in (((-.073,.073) if HERO[0] else (-.062,.062)) if not bk else (-.07,0,.07)):
                    a,d=hpt(x,1.031,bk),hpt(x,.996,bk); c.rect(a[0]-9,a[1],20,d[1]-a[1],ln,.9,r=3); c.rect(a[0]-7,a[1],15,d[1]-a[1]-3,shade(dn,.12),1,r=3)
                if HERO[0] and not bk:
                    dd=mix(dn,'#2f3850',.62)
                    for sg in (1,-1): c.poly([hpt(sg*x,z) for x,z in ((0,.882),(.085,.905),(.045,.868),(.030,.838),(0,.83))],dd,.62,blur=2); c.poly([hpt(sg*x,z) for x,z in ((.030,.850),(.10,.862),(.035,.838))],dd,.35,blur=2); c.poly([hpt(sg*x,z) for x,z in ((.148,1.0),(.20,1.0),(.20,.83),(.166,.83),(.160,.93))],dd,.30,blur=1.5)
                if not bk:
                    c.line([hpt(x,z) for x,z in ((.0,1.002),(.001,.92),(0,.83))],ln,7,.95); c.line([hpt(x,z) for x,z in ((.022,1.001),(.022,.945),(.017,.922),(.003,.908))],ln,6,.9); c.line([hpt(x,z) for x,z in ((.016,1.001),(.016,.946),(.011,.928),(.003,.918))],hi,2,.6)
                    x,y=hpt(.006,1.0165); c.c.drawCircle(x+1,y+2,13,c.P(ln)); c.c.drawCircle(x,y,11,c.P('#8b8076')); c.c.drawCircle(x-3,y-3,4,c.P('#d8cdbd',.8)); c.line([(x+14,y),(x+32,y+1)],ln,4)
                else: c.line([hpt(0,z,1) for z in (1.0,.9,.80)],ln,5,.8)
                if not cfg.get('trouser'):
                    yy=hpt(0,.850 if HERO[0] else .826)[1]; c.grad((X,yy,W,60),'#d3d0c6','#dedad0',0,.85)
            if b.get('apron'):
                if not bk: c.poly([hpt(x,z) for x,z in ((-.15,1.04),(.15,1.04),(.16,.74),(-.16,.74))],b['apron'])
    if cfg.get('trouser'):
        X,Y,W,H=RG['leg']; dn=cfg.get('legc',dn); c.rect(X,Y,W,H,dn); c.dabs(400,[shade(dn,.25),shade(dn,-.25)],(14,60),(.06,.16),(1.2,1.9),5,RG['leg'],blur=3,wrap=False)
        y=Y+(.87-.523)*1690; c.rect(X,y-40,W,90,shade(dn,.2),.35,blur=16); [c.wob((X,y+60+i*26),(X+W,y+66+i*26),shade(dn,-.35),6,.35,5) for i in range(3)]
    if b.get('socks'):
        X,Y,W,H=RG['leg']; y=Y+(.87-.30)*1690; c.rect(X,y,W,H,b['socks']); [c.rect(X,y+16+i*24,W,8,b.get('sock2','#c8452e')) for i in range(2)]
    # --- hair, band, sole
    X,Y,W,H=RG['hair']; hc=cfg['hair']; c.rect(X,Y,W,H,hc); c.dabs(420,[shade(hc,.16),shade(hc,-.35),mix(hc,'#3c4058',.35)],(30,120),(.08,.22),(1.25,1.85),9,RG['hair'],blur=3); c.grad((X,Y+230,W,H-230),hc,shade(hc,-.45),0,.55)
    X,Y,W,H=RG['band']; bc=cfg.get('band','#f36c1c'); c.rect(X,Y,W,H,bc); c.dabs(70,[shade(bc,.22),shade(bc,-.14)],(20,60),(.08,.2),(-.2,.2),5,RG['band'],blur=3)
    X,Y,W,H=RG['sole']; c.rect(X,Y,W,H,'#f0e0c2'); c.dabs(90,['#f4e8d0','#cdb593'],(14,50),(.1,.25),(-.2,.2),4,RG['sole'],blur=3)
    # --- shoes. shoeF: x across, y = .112-(z*.8+y) down the instep
    sc=cfg.get('shoe','#d9591d'); cr=cfg.get('toe','#f0e0c2')
    fx=lambda x,p:(RG['shoeF'][0]+200+x*3000,RG['shoeF'][1]+(.112-p)*2700); sx=lambda y,z:(RG['shoeS'][0]+(y+.20)*3000,RG['shoeS'][1]+(.205-z)*3000)
    for k in ('shoeF','shoeS'): c.rect(*RG[k],sc); c.dabs(260,[shade(sc,.2),shade(sc,-.22),mix(sc,'#b03a12',.5)],(16,70),(.06,.16),(-.6,.3),4,RG[k],blur=4,wrap=False)
    if not cfg.get('boot'):
        with c.clip(RG['shoeF']):
            c.poly([fx(x,p) for x,p in ((-.022,.115),(.022,.115),(.024,.02),(.028,-.055),(-.028,-.055),(-.024,.02))],shade(sc,.07),1); 
            for sg in (1,-1): c.line([fx(sg*x,p) for x,p in ((.022,.115),(.024,.02),(.029,-.055))],shade(sc,-.42),5,.8,curve=False)
            c.poly([fx(x,p) for x,p in ((-.07,-.050),(-.03,-.056),(0,-.050),(.03,-.056),(.07,-.050),(.07,-.18),(-.07,-.18))],cr); c.dabs(40,['#fbf0da','#d3bd9a'],(14,50),(.1,.2),(-.2,.2),4,(768,1280+450,400,318),blur=3,wrap=False)
            c.line([fx(x,p) for x,p in ((-.05,-.050),(-.03,-.056),(0,-.050),(.03,-.056),(.05,-.050))],shade(sc,-.45),5,.7)
            P=[.072,.036,.000,-.036]
            def lace(a,b):
                a,b=fx(*a),fx(*b); c.line([(a[0]+2,a[1]+6),(b[0]+2,b[1]+6)],shade(sc,-.5),21,.5,cap=False); c.line([a,b],'#e9d8bb',19,1); c.line([(a[0],a[1]-5),(b[0],b[1]-5)],'#f8ecd4',6,.6)
            for p,q in zip(P,P[1:]): lace((.026,p),(-.026,q)); lace((-.026,p),(.026,q))
            lace((-.030,P[0]+.012),(.030,P[0]+.012)); lace((-.027,P[-1]-.006),(.027,P[-1]-.006))
            c.rect(768,1280,400,20,shade(sc,.22),.7)
        with c.clip(RG['shoeS']):
            c.poly([sx(y,z) for y,z in ((-.205,.10),(-.120,.082),(-.124,.02),(-.205,.02))],cr); c.line([sx(-.120,.086),sx(-.124,.02)],shade(sc,-.45),5,.7)
            c.line([sx(y,z) for y,z in ((-.03,.19),(-.036,.13),(-.07,.09),(-.115,.07))],shade(sc,-.38),4,.7); c.line([sx(y,z) for y,z in ((.040,.19),(.038,.12),(.05,.035))],shade(sc,-.35),4,.6)
            rd=66 if HERO[0] else 60; x,y=sx(-.001 if HERO[0] else .012,.122 if HERO[0] else .128); c.c.drawCircle(x+2,y+3,rd+2,c.P(shade(sc,-.4),)) ; c.c.drawCircle(x,y,rd,c.P('#eadbc0')); c.dabs(12,['#fff5e2','#d8c4a0'],(20,40),(.15,.3),(0,1),3,(x-40,y-40,80,80),blur=6,wrap=False)
            c.rect(1168,1280,880,42,shade(sc,.2),.6)
    X,Y,W,H=RG['extra']; c.rect(X,Y,W,H,cfg.get('extra','#ffffff')); c.dabs(120,[shade(cfg.get('extra','#ffffff'),.2),shade(cfg.get('extra','#ffffff'),-.2)],(16,60),(.08,.2),(-.3,.3),4,RG['extra'],blur=3)
    c.save(path)

def face_tex(cfg,path,mode='open'):
    sk=cfg['skin']; WARM.add(sk); c=Canvas(2048,2048,sk,seed=5); F=lambda p:fpx(*p); r=c.r
    if cfg.get('heroine'): heroine.face(c,cfg,mode,fuv,shade,mix); c.save(path); return
    lt=shade(sk,.16); dk=shade(sk,-.22); red=mix(sk,'#b5402a',.35)
    def P(pts,col,a,bl=6,mir=True,curve=False):
        for s in ((1,-1) if mir else (1,)): c.poly([F((s*x,z)) for x,z in pts],col,a,bl,curve)
    # crisp painted planes, like cut facets
    P([(0,1.575),(.036,1.592),(.044,1.64),(0,1.645)],lt,.30,2); P([(.044,1.592),(.066,1.578),(.075,1.60),(.066,1.64),(.050,1.64)],dk,.22,2)
    P([(.066,1.575),(.21,1.60),(.21,1.43),(.090,1.44),(.072,1.505)],dk,.60,1.5); P([(.066,1.575),(.072,1.505),(.060,1.527)],dk,.16,2)
    P([(.0215,1.516),(.050,1.522),(.071,1.507),(.054,1.484),(.031,1.492)],lt,.42,1.5); P([(.054,1.484),(.071,1.507),(.086,1.470),(.060,1.440),(.044,1.452)],dk,.42,1.5)
    P([(.031,1.492),(.054,1.484),(.044,1.466)],dk,.13,2); P([(-.048,1.452),(.048,1.452),(.034,1.426),(.05,1.38),(-.05,1.38),(-.034,1.426)],dk,.18,2,False); P([(-.017,1.452),(.017,1.452),(.021,1.430),(-.021,1.430)],lt,.24,2,False)
    c.dabs(700,[lt,dk,red],(26,90),(.015,.045),(0,3.1),3,(0,200,2048,1400),blur=8,wrap=False)
    # nose: bridge plane, side planes, underside
    P([(-.0070,1.556),(.0070,1.556),(.0115,1.505),(-.0115,1.505)],lt,.34,2,False)
    c.poly([F(p) for p in ((-.0070,1.556),(-.0115,1.560),(-.0205,1.507),(-.0185,1.500),(-.0115,1.505))],dk,.62,2); c.poly([F(p) for p in ((.0070,1.556),(.0115,1.560),(.0205,1.507),(.0185,1.500),(.0115,1.505))],dk,.30,2)
    P([(-.0195,1.5020),(-.0115,1.5050),(.0115,1.5050),(.0195,1.5020),(.0075,1.4915),(-.0075,1.4915)],shade(sk,-.46),1,1,False); P([(.0060,1.4990),(.0140,1.5005),(.0100,1.4950)],shade(sk,-.75),.9,1); P([(-.0085,1.5040),(.0085,1.5040),(.0045,1.4975),(-.0045,1.4975)],shade(sk,-.24),.8,2,False)
    # brows
    bc=cfg.get('brow','#1f1d22'); bt=cfg.get('browT',1); up=.004 if mode=='happy' else 0
    P([(.0140,1.5645+up),(.0155,1.5760+up),(.0440,1.5860+up),(.0690,1.5700+up),(.0450,1.5750+up)],bc,1,1.2)
    for s in (1,-1): c.line([F((s*x,z+up)) for x,z in ((.019,1.5745),(.043,1.5845))],shade(bc,.14),9,.4,3)
    # eyes
    ink='#15121a'; ir=cfg.get('iris','#4e2a17')
    for s in (1,-1):
        E=lambda x,z:F((s*(.0365+x*1.34),1.5385+z*1.46)); X=lambda pts:[E(*p) for p in pts]
        upl=[(-.0170,-.0045),(-.0115,.0050),(-.001,.0098),(.0095,.0080),(.0180,.0020)]; lo=[(.0180,.0020),(.0125,-.0068),(.001,-.0098),(-.010,-.0088),(-.0170,-.0045)]
        c.poly(X([(-.019,.002),(-.010,.0135),(.004,.0170),(.019,.0110),(.023,.004),(.010,.007),(-.008,.006)]),shade(sk,-.40),.55,5,curve=True)
        if mode=='open':
            shp=c.path(X(upl+lo[1:-1]),True,True); c.c.drawPath(shp,c.P('#eadbc2'))
            c.c.save(); c.c.clipPath(shp,doAntiAlias=True); cx,cy=E(-.0012*(1 if s>0 else 1),.0004); 
            c.c.drawCircle(cx,cy,67,c.P(shade(ir,-.75))); c.c.drawCircle(cx,cy,60,c.P(ir)); c.c.drawCircle(cx,cy+24,30,c.P(mix(ir,'#b0673a',.55),.7,blur=8)); c.c.drawCircle(cx,cy,30,c.P('#120d10'))
            c.poly(X([(-.02,.012),(.02,.012),(.02,.0045),(.0,.0060),(-.02,.001)]),'#2a1c2a',.55,5)
            c.c.restore()
            hx,hy=cx+17,cy-24; c.c.drawCircle(hx,hy,14,c.P('#fffaf0')); c.c.drawCircle(cx-15,cy+16,5,c.P('#e9cdb0',.55))
            c.line(X(lo[1:]),shade(sk,-.6),4,.75)
            c.poly(X([(-.0185,-.0060),(-.0125,.0058),(-.001,.0117),(.0105,.0100),(.0245,.0085),(.0190,.0010),(.0100,.0062),(-.001,.0085),(-.0110,.0036),(-.0165,-.0040)]),ink,1,.8,curve=False)
        else:
            a=[(-.0165,.0),(-.009,-.0045),(.0,-.006),(.010,-.0045),(.0185,.001)] if mode=='blink' else [(-.0165,-.004),(-.009,.0035),(.0,.0060),(.010,.0040),(.0185,-.003)]
            c.poly(X([(-.017,.004),(-.008,.0095),(.006,.0095),(.018,.004),(.012,-.006),(-.010,-.007)]),shade(sk,-.12),.7,4,curve=True); c.line(X(a),ink,16,1); c.line(X([a[-1],(.0245,.006 if mode=='blink' else -.0005)]),ink,9,1)
        c.brush(X([(-.012,.0150),(.002,.0185),(.017,.0140)]),shade(sk,-.42),6,.6)
    # mouth
    F0=F; F=lambda p:F0((p[0]*1.40,1.4740+(p[1]-1.4725)*1.28+7.5*p[0]*p[0]))
    lu,ll=cfg.get('lipU','#702f22'),cfg.get('lipL','#9b4a33'); sm=cfg.get('smile',1)
    if mode=='happy':
        c.poly([F(p) for p in ((-.026,1.4815),(-.012,1.4790),(0,1.4775),(.012,1.4790),(.026,1.4815),(.019,1.4660),(.008,1.4590),(-.008,1.4590),(-.019,1.4660))],'#4a1418',1,1,curve=True)
        c.poly([F(p) for p in ((-.0225,1.4790),(0,1.4760),(.0225,1.4790),(.0185,1.4715),(0,1.4695),(-.0185,1.4715))],'#f6ecdc',1,1); c.poly([F(p) for p in ((-.011,1.4635),(0,1.4660),(.011,1.4635),(.006,1.4602),(-.006,1.4602))],'#c25a4e',1,2)
        c.line([F(p) for p in ((-.0275,1.4835),(-.012,1.4810),(0,1.4795),(.012,1.4810),(.0275,1.4835))],lu,13); c.line([F(p) for p in ((-.022,1.4660),(-.009,1.4578),(.009,1.4578),(.022,1.4660))],ll,13)
    else:
        q=.003*sm
        c.poly([F(p) for p in ((-.0255,1.4740+q),(-.015,1.4775),(-.0055,1.4800),(0,1.4785),(.0055,1.4800),(.015,1.4775),(.0255,1.4740+q),(.012,1.4695),(-.012,1.4695))],lu,1,1.4)
        c.poly([F(p) for p in ((-.0230,1.4735+q*.6),(-.011,1.4708),(0,1.4702),(.011,1.4708),(.0230,1.4735+q*.6),(.014,1.4650),(.006,1.4615),(-.006,1.4615),(-.014,1.4650))],ll,1,1.6)
        c.line([F(p) for p in ((-.0270,1.4752+q),(-.0220,1.4735+q*.6),(-.011,1.4710),(0,1.4716),(.011,1.4710),(.0220,1.4735+q*.6),(.0270,1.4752+q))],shade(lu,-.7),5.5,.95)
        P([(.0265,1.4775+q),(.0290,1.4745+q),(.0265,1.4725+q)],shade(sk,-.45),.55,3); c.brush([F(p) for p in ((-.008,1.4668),(0,1.4658),(.008,1.4668))],shade(ll,.35),9,.40)
        c.brush([F(p) for p in ((-.011,1.4580),(0,1.4568),(.011,1.4580))],shade(sk,-.4),12,.5)
    F=F0
    if cfg.get('freckles'):
        for _ in range(46):
            s=r.choice((1,-1)); x,y=F((s*r.uniform(.012,.056),r.uniform(1.500,1.524))); c.c.drawCircle(x,y,r.uniform(3,6),c.P(shade(sk,-.35),.55))
    if cfg.get('wrinkle'):
        for s in (1,-1):
            for pts in (((.017,1.499),(.027,1.488),(.031,1.474)),((.022,1.524),(.034,1.519),(.046,1.523)),((.058,1.545),(.066,1.549)),((.058,1.539),(.067,1.538))): c.brush([F((s*x,z)) for x,z in pts],shade(sk,-.5),11,.9)
        for z in (1.602,1.614): c.brush([F((x,z+.002*math.sin(x*90))) for x in (-.04,-.02,0,.02,.04)],shade(sk,-.35),7,.45)
    # painted hairline (scalp under the locks), angular sideburn
    hc=cfg['hair']; hl=cfg.get('hairline',[(0,1.642),(.030,1.637),(.0545,1.620),(.0625,1.600),(.0720,1.590),(.0760,1.555),(.0800,1.540),(.092,1.552),(.108,1.560),(.150,1.515),(.21,1.49),(.21,1.72)])
    for s in (1,-1): c.poly([F((s*x,z)) for x,z in hl]+[F((0,1.72))],hc,1,1.5)
    with c.clip((0,0,2048,1200)): pass
    c.save(path)

# ------------------------------------------------------------------ villagers' extras
def hat_ring(z,rx,ry,cy=.010,n=12): return [V((rx*math.sin(2*pi*i/n),cy-ry*math.cos(2*pi*i/n),z)) for i in range(n)]
XU=lambda p,n,i:uvr('extra',256+p.x*900+p.y*200,128+(p.z-1.62)*700+p.y*300)
HW=lambda n:[{'head':1}]*n
def hair_bruno(m):
    L=lambda *a,**k:lock(m,*a,**k); r=random.Random(3)
    for s in (1,-1): # beard + sideburns
        L([(.078*s,-.012,1.545),(.076*s,-.036,1.500),(.066*s,-.062,1.455),(.040*s,-.080,1.405)],[.020,.030,.036,.004],[.010,.016,.020,.004],center=(0,.02,1.52))
        L([(.060*s,-.066,1.490),(.050*s,-.082,1.450),(.030*s,-.092,1.400),(.014*s,-.090,1.360)],[.024,.032,.030,.004],[.010,.018,.020,.004],center=(0,.02,1.50))
        L([(.002*s,-.106,1.492),(.024*s,-.103,1.488),(.046*s,-.088,1.470),(.058*s,-.080,1.474)],[.010,.014,.011,.002],[.007,.011,.009,.002],center=(0,.0,1.49))
        L([(.075*s,.05,1.60),(.088*s,.06,1.55),(.080*s,.06,1.50)],[.04,.045,.01],[.012,.016,.005])
    L([(0,-.084,1.455),(0,-.098,1.425),(0,-.100,1.385),(0,-.092,1.340)],[.026,.036,.030,.004],[.010,.020,.018,.004],center=(0,.02,1.5))
    L([(0,.10,1.60),(0,.112,1.55),(0,.10,1.49)],[.08,.075,.03],[.01,.014,.006])
    m.loft([hat_ring(1.598,.0915,.108,.006),hat_ring(1.600,.099,.116,.006),hat_ring(1.634,.100,.117,.006),hat_ring(1.638,.094,.110,.006),hat_ring(1.690,.082,.094,.012),hat_ring(1.725,.052,.058,.016),hat_ring(1.738,.020,.022,.018)],'body','#ffffff',.25,(0,1),XU,HW(84)); m.icosphere(.021,(0,.018,1.752),0,'body','#f3ead8',.2,jit=.05); 
    for k in range(-12,0): m.w[k]={'head':1}
    m.uv[-20:]=[[uvr('sole',128,128)]*3]*20
def hair_maren(m):
    L=lambda *a,**k:lock(m,*a,**k)
    for s in (1,-1):
        L([(.045*s,-.070,1.630),(.076*s,-.052,1.590),(.090*s,-.026,1.535),(.084*s,-.012,1.480)],[.022,.030,.026,.004],[.010,.016,.016,.004])
        L([(.070*s,.05,1.60),(.090*s,.055,1.54),(.080*s,.06,1.47)],[.045,.05,.012],[.012,.018,.006])
    L([(0,.10,1.60),(0,.118,1.53),(0,.10,1.46)],[.085,.085,.03],[.01,.018,.006]); m.icosphere(.044,(0,.125,1.50),1,'body','#ffffff',.2,jit=.06)
    n=42
    for k in range(-n,0): m.w[k]={'head':1}
    m.uv[-80:]=[[uvr('hair',200,120)]*3]*80
    # sou'wester
    br=lambda z,rx,ry,cy,dr:[V((rx*math.sin(2*pi*i/12),cy-ry*math.cos(2*pi*i/12)*(1 if math.cos(2*pi*i/12)>0 else 1.35),z-dr*(math.cos(2*pi*i/12)<0)*abs(math.cos(2*pi*i/12))+.012*max(0,math.cos(2*pi*i/12)))) for i in range(12)]
    m.loft([br(1.588,.150,.168,.0,.050),br(1.594,.150,.168,.0,.050),br(1.622,.098,.112,.006,.012),br(1.660,.090,.102,.008,0),br(1.705,.066,.074,.012,0),br(1.725,.024,.028,.014,0)],'body','#ffffff',.15,(1,1),XU,HW(72))
def hair_pip(m):
    L=lambda *a,**k:lock(m,*a,**k)
    for s in (1,-1):
        L([(.050*s,-.068,1.625),(.078*s,-.045,1.585),(.090*s,-.018,1.548)],[.024,.026,.003],[.010,.014,.003]); L([(.070*s,.04,1.61),(.094*s,.05,1.56),(.092*s,.05,1.515)],[.045,.045,.004],[.012,.018,.004])
        L([(.030*s,.10,1.60),(.036*s,.124,1.54),(.030*s,.112,1.485)],[.05,.052,.004],[.014,.02,.004])
    L([(.02,-.082,1.632),(-.012,-.102,1.612),(-.040,-.098,1.585)],[.026,.026,.003],[.010,.014,.003])
    m.loft([hat_ring(1.606,.092,.108,.006),hat_ring(1.608,.096,.112,.006),hat_ring(1.660,.090,.104,.008),hat_ring(1.700,.064,.074,.012),hat_ring(1.718,.018,.020,.014)],'body','#ffffff',.2,(0,1),XU,HW(60))
    bill=[[V((x*.075,-.092-.075*(1-x*x)**.5*q,1.618-.016*q+h-.012*x*x)) for x in (-1,-.7,-.35,0,.35,.7,1)] for q,h in ((0,0),(1,0),(1,.006),(0,.007))]
    m.loft(bill,'body','#ffffff',.1,(0,0),XU,HW(28),close=False)

ORG=dict
CFG={
 'player':ORG(heroine=1,skin='#9d6242',hair='#262429',top=ORG(k='tank',c='#454274'),bottom=ORG(c='#8193a1',denim=1),hairfn=hair_player,shoe='#d25a22',modes=1),
 'bruno':ORG(skin='#cf9470',hair='#e9e2d6',brow='#d6cdbf',iris='#3f5f73',lipU='#96503f',lipL='#b8695a',wrinkle=1,bulk=1.2,belly=.055,leg=1.12,arm=1.22,hip=1.1,crop=0,flat=1,nose=1.35,jaw=1.12,trouser=1,boot=1,
   top=ORG(k='shirt',c='#efe4d0',stripe='#38598a',sleeve=.60,apron='#d8582a',collar='#38598a'),bottom=ORG(c='#3b4258',apron='#d8582a'),shoe='#4a3a33',toe='#4a3a33',extra='#2f6f7c',hairfn=hair_bruno,hairline=[(0,1.70),(.21,1.70),(.21,1.72)]),
 'maren':ORG(skin='#b87a58',hair='#dcd8d8',brow='#b9b2b4',iris='#4a5a48',wrinkle=1,bulk=1.08,belly=.018,crop=0,flat=1,arm=1.2,skirt=1,trouser=1,boot=1,leg=.95,
   top=ORG(k='coat',c='#f0b22c',sleeve=.93,buttons='#fff1d0',collar='#a86f16'),bottom=ORG(c='#f0b22c'),legc='#4a5570',shoe='#2f6a68',toe='#2f6a68',extra='#f0b22c',hairfn=hair_maren,hairline=[(0,1.645),(.05,1.63),(.07,1.59),(.08,1.55),(.21,1.50),(.21,1.72)]),
 'pip':ORG(skin='#e0a883',hair='#b5552a',brow='#8d3f1f',iris='#3b7a5a',lipU='#b0604e',lipL='#c9786a',freckles=1,bulk=.94,crop=0,flat=1,leg=.92,arm=.9,nose=.75,
   top=ORG(k='shirt',c='#f4ead6',stripe='#d2432f',sleeve=.36,collar='#d2432f'),bottom=ORG(c='#4c7f86',socks='#f1e8d6'),fray='#6fa9ad',tuck=1,shoe='#3e65a0',extra='#3e65a0',hairfn=hair_pip),
}
HB={'clav.L':((.03,.018,1.366),(.142,.026,1.341)),'arm.L':((.152,.027,1.300),(.222,.042,1.080)),'fore.L':((.222,.042,1.080),(.302,.025,.893)),'hand.L':((.302,.025,.893),(.326,.022,.803)),'fing.L':((.326,.022,.803),(.300,.020,.700)),'thumb.L':((.292,.002,.855),(.281,-.016,.765)),
 'thigh.L':((.093,.003,.88),(.138,.004,.537)),'shin.L':((.138,.004,.537),(.184,.008,.12)),'foot.L':((.184,.008,.10),(.226,-.085,.030)),'toe.L':((.226,-.085,.030),(.262,-.155,.025))}
def rig(name,ob):
    ad=bpy.data.armatures.new(name+'_rig'); ao_=bpy.data.objects.new(name+'_rig',ad); bpy.context.scene.collection.objects.link(ao_)
    bpy.context.view_layer.objects.active=ao_; bpy.ops.object.mode_set(mode='EDIT')
    for k,(p,h,t) in BONES.items(): 
        if HERO[0]:
            q=HB.get(k[:-1]+'L') if k[-2:] in ('.L','.R') else None
            if q: sg=1 if k[-1]=='L' else -1; h,t=[(a[0]*sg,a[1],a[2]) for a in q]
            h,t=[(a[0],a[1],a[2]-HDZ) for a in (h,t)]
        b=ad.edit_bones.new(k); b.head=h; b.tail=t; b.roll=0
    for k,(p,h,t) in BONES.items():
        if p: ad.edit_bones[k].parent=ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); ob.parent=ao_; mod=ob.modifiers.new('rig','ARMATURE'); mod.object=ao_; return ao_
_g=lambda *k,dx=0:[(max(0,RG[q][0]-dx),RG[q][1],RG[q][2],RG[q][3]) for q in k]
GROUPS=dict(body=[_g('torsoF','torsoB'),_g('shortsF','shortsB'),_g('arm'),_g('leg'),_g('hand'),_g('ear'),_g('shoeF','shoeS')],bodyR=[_g('arm',dx=768),_g('leg',dx=768),_g('hand',dx=768),_g('shoeF','shoeS',dx=768)],face=[[(0,0,2048,2048)]])
def split_right(m,d):
    """her right arm, hand, leg and shoe get their own sheet, because the drawing lights both sides differently"""
    Image.open(d+'/body.png').crop((768,0,2048,2048)).save(d+'/bodyR.png')
    for i,f in enumerate(m.f):
        u=[(a*A,(1-b)*A) for a,b in m.uv[i]]
        if m.mat[i]=='body' and sum(m.v[k].x for k in f)<0 and all(x>=1518 or (y>=1280 and x>=768) for x,y in u): m.mat[i]='bodyR'; m.uv[i]=[((x-768)/1280,1-y/A) for x,y in u]
def build(name):
    cfg=CFG[name]; HERO[0]=cfg.get('heroine',0); reset(); d=f'{TMP}/{name}'; os.makedirs(d,exist_ok=True)
    body_tex(cfg,d+'/body.png'); face_tex(cfg,d+'/face.png')
    m=body(cfg); h=head(cfg); n0=len(m.f); m.merge(h); m.skull=(n0+h.skull[0],h.skull[1]) if HERO[0] else None; m.skin_uv,m.ring=getattr(h,'skin_uv',None),getattr(h,'ring',0); cfg['hairfn'](m); dz=HDZ if HERO[0] else 0
    names=['body','face']; ref=f'{R}/art/reference/%s_paint.png'
    if HERO[0]:
        views=heroine.PS.shape(m,HDZ,RG,mids=MIDS); m.v=heroine.fuse(m,views); heroine.facets(m,0,[i for i,q in enumerate(m.mat) if q=='hair']); split_right(m,d); Image.open(d+'/face.png').save(d+'/face0.png'); names.append('bodyR')
        heroine.hair_sheet(f'{R}/art/reference/player.png',f'{R}/art/reference/player_side_back.png',d+'/hair.png')
        for n in names:
            if os.path.exists(ref%n) and not os.environ.get('NO_REF'): project.merge(f'{d}/{n}.png',ref%n,GROUPS[n])
    if HERO[0]:
        sh=d+'/side_back.jpg'; heroine.PS.sheet(f'{R}/art/reference/player_side_back.png',sh,heroine.PS.expression)
        if not os.environ.get('NO_REF'): heroine.PS.bake(m,views,d,['body','bodyR'],sh); heroine.straps(m,d,['body','bodyR'],HDZ); import front; front.paint(m,heroine.uvp,d,f'{R}/art/reference/player.png',m.front); names.append('front')
    if dz: m.v=[V((p.x,p.y,p.z-dz)) for p in m.v]
    for w in m.w: (w or {}).pop('_s',None); (w or {}).pop('_b',None)
    for w in m.w:
        if w is None: raise Exception('missing weight')
        t=sum(w.values())
        for k in w: w[k]/=t
    a=ao(m,.22,26,.62,floor=0,tint=(.50,.44,.62) ); tri=m.tris()
    ob=to_object(m,name,images(names+(['hair'] if HERO[0] else []),d),a);  rig(name,ob)
    # measure after real triangulation
    me=ob.data; me.calc_loop_triangles(); n=len(me.loop_triangles)
    export(f'{R}/public/assets/{name}.glb',f'{R}/art/blend/{name}.blend')
    if cfg.get('modes'):
        for md in ('blink','happy'): face_tex(cfg,f'{d}/{md}.png',md); project.expression(d+'/face.png',d+'/face0.png',f'{d}/{md}.png',f'{d}/{md}.png'); Image.open(f'{d}/{md}.png').save(f'{R}/public/assets/{name}_{md}.jpg',quality=90)
    print(f'TRIS {name}: {n} triangles, {len(BONES)} bones, {os.path.getsize(f"{R}/public/assets/{name}.glb")//1024} KB'); return n
if __name__=='__main__':
    names=sys.argv[1:] or list(CFG); res={n:build(n) for n in names}
    p=f'{R}/docs/triangle-counts.json'; old=json.load(open(p)) if os.path.exists(p) else {}; old.update(res); json.dump(old,open(p,'w'),indent=1)
