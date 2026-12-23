"""Second shape of the head for the view from the side.
The front and the side drawing do not agree in every point, so the head carries two shapes: the one traced from the front
drawing and this one, traced from the side drawing. The game slides from one to the other while the camera walks around her.
Everything is given in pixels of the side drawing (player_side_back.png). Layers keep skin, ear, band and hair paint apart."""
import math, numpy as np
from geo import *
MPP=.001367; K=4; SW,SH=2304,4032; STEP=588
# every layer: x0 y0 w h on the drawing, place on the sheet, texels per pixel
RECT=dict(side=dict(hair=(122,98,272,238,0,0,4),skin=(163,178,146,216,0,1010,4),band=(202,136,100,116,1776,1010,4),ear=(254,230,54,62,1776,1480,4),trunk=(143,276,197,1098,0,1884,1.95),arm=(220,372,102,502,392,1884,3)),
          back=dict(hair=(615,102,262,248,1100,0,4),all=(474,276,506,1098,712,1884,1.95)))
def tag(w,x,q):
    """remember where a vertex lies in the side drawing, together with its weights"""
    d=dict(w); d['_s']=(x,*q); return d
def cur(p,dz): return (252+p.y/MPP,1368-(p.z-dz)/MPP)
def warp(src,dst,soft=1e-3):
    """thin plate spline through the given points"""
    s=np.array(src,float); d=np.array(dst,float); n=len(s); f=lambda r:np.where(r>1e-9,r*r*np.log(r+1e-12),0)
    A=np.zeros((n+3,n+3)); A[:n,:n]=f(np.linalg.norm(s[:,None]-s[None],axis=-1))+np.eye(n)*soft; A[:n,n]=1; A[:n,n+1:]=s; A[n,:n]=1; A[n+1:,:n]=s.T
    k=np.linalg.solve(A,np.vstack([d,np.zeros((3,2))])); return lambda q:tuple(f(np.linalg.norm(s-np.array(q),axis=1))@k[:n]+k[n]+np.array(q)@k[n+1:])
# centre line, row by row from under the chin to the crown
MID=[(214,333.5),(197,335.7),(191.3,331),(190,321),(184.3,310.5),(185.8,304.6),(179.8,297.5),(183,290.3),(176,286),(171.8,279.5),(179,271.3),(189,261.3),(191.6,250),(187.3,233),(189.5,214),(198,197),(213,187.6),(262,177)]
UNDER=[(214,333.5),(214,333.5),(217,333),(225,331.5),(235,329.5),(248,325),(262,318),(280,312),(290,312),(290,312)]
JAW=[(194.5,334.5),(196.5,334.6),(200,333),(212,328),(227,321.3),(244,313.4),(259.5,306),(266,292),(285,292),(295,292)]
FEAT=[((1170,778),(223.5,244)),((960,790),(199,241)),((945,884),(201,260)),((1075,880),(212,257)),((1055,751),(207,239)),((1168,706),(224.5,230.8)),((1078,630),(208,218)),((912,675),(191.5,224)),((905,735),(191.5,233.5)),((1030,1072),(205,295)),((917,1004),(191,283)),((900,1190),(191,310))]
def head(full,cast,dz,N):
    """target of every vertex of the head rings; cast(U,V) finds a point of the front drawing on the face"""
    src,dst=[],[]; fix={}
    for i,q in enumerate(MID): fix[i,0]=q
    for j,q in enumerate(UNDER): fix[0,j]=q
    for j,q in enumerate(JAW): fix[1,j]=q
    for i,r in enumerate(full):
        for j in range(N//2+1):
            c=cur(r[j],dz)
            if i==len(full)-1: fix[i,j]=(262+j*3,177)
            elif i>1 and j>=7: fix[i,j]=(max(c[0],275),max(c[1],195))
    for (i,j),q in fix.items():
        if i==len(full)-1 or i==0: continue
        c=cur(full[i][j],dz)
        if all(math.dist(c,s)>2.5 for s in src): src.append(c); dst.append(q)
    for a,q in FEAT: src.append(cur(cast(*a),dz)); dst.append(q)
    f=warp(src,dst); out=[]
    for i,r in enumerate(full):
        for j in range(N): k=min(j,N-j); out.append(fix.get((i,k)) or f(cur(r[j],dz)))
    return out
EAR=[(267.5,244),(277,238.3),(287,236.8),(296.5,241),(302,254),(299.5,268.5),(292,280),(281,287),(265,286.5),(261,274),(260.5,261)]
BF=[(211,162.3),(220.5,171.3),(233,184.8),(246.5,199),(257.5,211.5),(268,226),(275.5,236.5),(280,246)]
BB=[(248,143),(257,148.5),(267,158),(278,174),(286.5,189),(292,203.5),(295.5,223),(296,246)]
def band():
    # ten rings (two behind her head's far side, the middle, seven on her left), six points each: front edge .. back edge
    out=[]
    for i in (2,1,0,1,2,3,4,5,6,7):
        f,b=BF[i],BB[i]; c=lambda t:(lerp(f[0],b[0],t),lerp(f[1],b[1],t)); out+=[c(.02),c(0),c(.12),c(.88),c(1),c(.98)]
    out[12:18]=[(211.5,162),(211,162.3),(222,154.5),(240,145),(248,143),(247.5,143.3)]; out[:12]=out[12:18]*2   # the far end stays under the bang
    return out
HAIR=dict(
 L7={0:(147,187.5),1:(168,145),2:(214,113.8),3:(260,112),4:(256,142),5:(240,143),6:(225,151),7:(211,160.5),8:(181,162),9:(157,187),10:(160,166),11:(208,131),13:(277,110.2),14:(286,122),15:(297,134.5)},
 H5={0:(153,184),1:(172,147),2:(217,116),3:(255,114),4:(254,139),5:(214,156),7:(275,112),8:(285,123),9:(296,137)},
 H4={10:(222,140)},
 H6={0:(173.8,248),1:(165,195),2:(179.6,271.3),3:(174,247)},
 L9={0:(136.8,215),1:(157,187),2:(172,172),3:(176,226),4:(173.8,248),5:(136.3,280.5),6:(152,227),7:(200,195),8:(190,225)},
 L8={0:(201,160),1:(229,180.8),2:(230,184),3:(211,194),4:(199,205),5:(189,224),6:(177,240),7:(173.8,248),8:(157,187),9:(180,162),10:(206,181),11:(211,163)},
 H3={5:(283,284),4:(288,304),2:(290,298),3:(298,320),0:(289,272),1:(303,262)},H1={0:(300,134.6),6:(306,135),5:(263,143),4:(272,159),3:(293,195)},H0={9:(300,321),12:(299,320),8:(304,323)})
# ------------------------------------------------------------------ body: outlines of the drawn parts, and heights of the mesh -> heights of the drawing
SIDE=dict(
 torso=([(236,270),(236,300),(238,341),(240,352),(241,370),(238,378),(228,387),(213,405),(200,420),(191,431),(187,432.5),(171,452),(161,468),(158.7,475),(161,487),(165,498),(177,513),(180,533),(182,548),(182.3,570.4),(188.5,570.6),(190,593),(187,605),(185,622),(185.5,634),(185,680),(312,680),(310,640),(305,622),(300,610),(297,595),(298,575),(302,570),(303,545),(305,520),(309,486),(313,476),(320,460),(325.5,438),(325,425),(323,405),(319,395),(314,380),(308,370),(303,360),(300,345),(298,321),(296,300),(296,270)],
  [(282,283),(326,322),(353,352),(366,364),(377,380),(432,437),(478,475),(508,513),(538,545),(565.5,569.5),(566.25,571.5),(597,592),(645,642)]),
 arm=([(278,378),(297,381),(306,386),(312,395),(317,408),(319,425),(318,440),(315,455),(311,470),(309.3,478),(308,510),(306,545),(305,563),(310,580),(314,598),(310,620),(306,645),(302,665),(299,690),(294,710),(291,727),(291,735),(256,735),(256,727),(258,700),(257,670),(255,645),(253,620),(252.5,605),(256,592),(261,576),(262,570),(257,555),(252,537),(248,517),(246.5,500),(245.5,478),(238,470),(224,453),(224,440),(226,424),(233,410),(244,393),(258,384)],
  [(377,378),(432,430),(478,463),(564,562),(602,598),(683,683),(722,722),(730,727)]),
 shorts=([(181,634),(200,633),(225,628),(253,622.5),(290,612),(300,609),(304,640),(306,655),(315,665),(320,678),(328,700),(334,715),(336,725),(334,742),(328,757),(323,771),(323,789),(323,800),(176,800),(176,788),(178,772),(180,745),(179.5,720),(179,690),(180,665),(181,650)],
  [(607,610),(634,636),(680,676),(707,702),(736,725),(785,780),(802,790)]),
 leg=([(183,700),(182,787),(184,820),(187,845),(191,865),(196,885),(201,905),(206,925),(211,945),(213.5,960),(215,980),(216,996),(231,1030),(231,1087),(236,1115),(240,1150),(245,1190),(248,1220),(250,1250),(250,1300),(298,1300),(298.5,1245),(300,1220),(304,1185),(311,1155),(317,1120),(322,1095),(325,1075),(321,1058),(313,1035),(304,1010),(296,995),(293,988),(290,970),(289,955),(291,940),(295,915),(300,882),(305,845),(310,815),(314.5,787),(318,740),(319,700)],
  [(743,743),(875,875),(944,950),(975,975),(999,996),(1036,1030),(1078,1077),(1285,1285)]),
 shoe=([(241,1240),(241,1250),(252,1247),(304,1249),(305,1275),(306,1292),(311,1310),(315,1328),(316,1343.4),(317.5,1343.6),(318,1367),(306,1369),(160,1369),(148,1366),(149,1343.6),(158,1333),(182,1325),(193,1319),(215,1306),(227,1295),(233,1285),(237,1272),(239,1255)],[(1240,1244),(1300,1300),(1368,1368.5)]))
BACK=dict(
 torso=([(697,270),(697,330),(696,355),(690,362),(682,368),(662,375),(640,379),(630,384),(628,400),(634,440),(642,465),(644,482),(655,520),(663,546),(663,570.4),(667.5,570.6),(667,588),(660,600),(648,622),(640,650),(636,690),(727,690),(727,270)],
  [(282,283),(326,322),(353,352),(366,363),(377,379),(432,435),(478,482),(508,512),(538,546),(565.5,569.5),(566.25,571.5),(597,592),(645,642)]),
 shorts=([(647,618),(647,622),(640,640),(633,650),(620,680),(611,700),(604,730),(600,752),(594.5,767),(600,771),(640,783),(665,790),(690,794),(706,796),(721.5,796),(722,775),(727,763),(727,618)],[(607,622),(641,641),(671,668),(707,700),(736,735),(754,752),(769,768),(802,795)]),
 leg=([(600,700),(600,740),(599,800),(599,840),(604,880),(611,920),(614.5,955),(613,975),(611,1002),(600,1030),(588,1076),(592,1110),(596,1150),(600,1200),(603,1245),(603,1300),(645,1300),(645.5,1245),(650,1205),(655,1180),(662,1155),(671,1120),(681,1090),(679,1060),(677,1030),(675,1010),(680,993),(683,960),(691,920),(699,885),(708,845),(713,820),(718,795),(722,770),(722,700)],
  [(743,743),(875,875),(944,955),(975,978),(999,1000),(1036,1030),(1078,1078),(1285,1285)]),
 shoe=([(597,1240),(650,1240),(650,1290),(654,1320),(655,1343.4),(656.5,1343.6),(656.5,1368),(579.5,1368),(579,1343.6),(583,1335),(592,1310),(595,1290),(597,1260)],[(1240,1244),(1300,1300),(1368,1368.5)]))
BARM=[((608,383),(620,386)),((578,428),(592,427)),((577,475),(590,472)),((554,555),(563,560)),((522,595),(535,599)),((518,614),(531,615)),((503,672),(514,682)),((492,719),(503,722)),((638,488),(643,484)),((601,575),(601,586)),((595,610),(598,610)),((590,633),(594,627)),((548,690),(556,697)),((520,728),(533,729)),((632,377),(645,379)),((629,478),(645,475)),((629,432),(650,432)),
 ((467,783),(483,788)),((470,820),(489,830)),((519,862),(522,866)),((505,858),(511,858)),((529,783),(540,775)),((529,819),(540,820)),((513,829),(530,821)),((502,800),(511,800)),((512,848),(521,842))]
def span(poly,y):
    X=[a+(y-b)/(d-b)*(c-a) for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]) if (b<=y<d or d<=y<b)]; return (min(X),max(X)) if X else None
def slab(pts,tris,spec):
    """row by row: the width of the mesh at this height becomes the width of the drawing"""
    poly,rows=spec; ya,yb=zip(*rows); out={}
    for k,(x,y) in pts.items():
        X=[]
        for f in tris:
            for a,b in zip(f,f[1:]+f[:1]):
                (x0,y0),(x1,y1)=pts[a],pts[b]
                if min(y0,y1)-.6<=y<=max(y0,y1)+.6: X.append(x0 if abs(y1-y0)<.01 else x0+(x1-x0)*min(1,max(0,(y-y0)/(y1-y0))))
        lo,hi=min(X+[x]),max(X+[x]); t=(x-lo)/max(hi-lo,1e-6); Y=float(np.interp(y,ya,yb)); S=span(poly,min(max(Y,min(q[1] for q in poly)+.05),max(q[1] for q in poly)-.05)); out[k]=(S[0]+t*(S[1]-S[0]),Y)
    return out
def shape(m,dz,RG,A=2048,mids=()):
    """for every corner of the mesh: place and light direction in the side and in the back view, and the place on the sheet"""
    part={'torsoF':'torso','torsoB':'torso','arm':'arm','hand':'hand','shortsF':'shorts','shortsB':'shorts','extra':'shorts','leg':'leg'}
    def region(i):
        if m.mat[i]!='body': return m.mat[i]
        u=m.uv[i]; x=sum(a for a,b in u)/len(u)*A; y=(1-sum(b for a,b in u)/len(u))*A
        k=next((k for k,(X,Y,W,H) in RG.items() if X<=x<X+W and Y<=y<Y+H),'shoe'); return 'scalp' if k=='hair' else k
    reg=[region(i) for i in range(len(m.f))]; own=[(w or {}).get('_s') for w in m.w]; pt=[None if any(own[k] for k in f) else part.get(r,'shoe') for f,r in zip(m.f,reg)]
    side={k:(q[0],(q[1],q[2])) for k,q in enumerate(own) if q}; back={}; cs=lambda k:cur(m.v[k],dz); cb=lambda k:(727-m.v[k].x/MPP,1368-(m.v[k].z-dz)/MPP); pn={}
    for k in side: back[k]=m.w[k].get('_b') or (cb(k)[0],side[k][1][1]); pn[k]='head'
    fa=warp(*zip(*BARM)); xs=lambda k:m.v[k].x
    for name in ('torso','shorts','leg','shoe','arm','hand'):   # the arm comes later, so the edge of the armhole follows the arm
        for sd in (1,-1):
            F=[f for f,p in zip(m.f,pt) if p==name and (name in('torso','shorts') or sum(xs(k) for k in f)*sd>0)]; V_={k for f in F for k in f}
            if name in ('torso','shorts') and sd<0: continue
            a={k:cs(k) for k in V_}; r=slab(a,F,SIDE[name]) if name!='hand' else {k:(229+(q[0]-207)*68/59,718+(q[1]-715)*151/147) for k,q in a.items()}
            for k,q in r.items(): side[k]=(xs(k),q); pn[k]=name
            if name in BACK:
                for s2 in ((1,-1) if name in ('torso','shorts') else (sd,)):
                    W={k for k in V_ if xs(k)*s2>-1e-5}; b={k:cb(k) if s2>0 else (1454-cb(k)[0],cb(k)[1]) for k in V_}; b={k:(min(q[0],727),q[1]) for k,q in b.items()}
                    r=slab(b,F,BACK[name])
                    for k in W: back[k]=r[k] if s2>0 else (1454-r[k][0],r[k][1])
            else:
                for k in V_: q=cb(k); back[k]=fa(q) if sd>0 else (lambda t:(1454-t[0],t[1]))(fa((1454-q[0],q[1])))
    for k,a,b,t in mids:   # the extra rows of the torso follow the drawn outline in front and stay straight at the armhole
        L=lambda P,Q:(P[0]+(Q[0]-P[0])*t,P[1]+(Q[1]-P[1])*t); s=side[k][1]; l=L(side[a][1],side[b][1]); u=min(1,max(0,(212-l[0])/40)); side[k]=(side[k][0],(l[0]+(s[0]-l[0])*u,l[1]+(s[1]-l[1])*u)); back[k]=L(back[a],back[b])
    m.reg,m.part=reg,pt
    out=dict(side=[],sidea=[],siden=[],back=[],backa=[],backn=[])
    for f,r,p in zip(m.f,reg,pt):
        L,kd={'face':('skin',1),'hair':('hair',3)}.get(r) or (({'ear':('ear',3),'band':('band',3)}.get(r) or ('skin',1)) if p is None else ('arm' if p in ('arm','hand') else 'trunk',2)); LB='hair' if p is None else 'all'
        for k in f:
            x,q=side[k]; b=back[k]; y=(q[0]-252)*MPP-(.035 if r=='band' else 0)   # depth is taken from the side drawing
            out['side']+=[x,(1368-q[1])*MPP,-(q[0]-252)*MPP]; out['back']+=[(727-b[0])*MPP*(.93 if r=='band' else 1),(1368-b[1])*MPP,-y]
            out['sidea']+=[*place('side',L,q),kd]; out['backa']+=[*place('back',LB,b),1 if p else 2 if r=='hair' else 3]   # 3: only the shape changes, the back never shows this paint
            n=normal('side',pn[k],*q); out['siden']+=[n[2],n[1],-n[0]]; n=normal('back',pn[k],*b); out['backn']+=[-n[0],n[1],-n[2]]
    return out
def place(v,L,q):
    a,b,w,h,X,Y,k=RECT[v][L]; return ((X+k*min(max(q[0]-a,.6),w-.6))/SW,(Y+k*min(max(q[1]-b,.6),h-.6))/SH)
def normal(v,part,x,y):
    """soft light direction (right, up, towards the viewer): the head is a ball, limbs are upright cylinders"""
    if part=='head': n=((x-(252 if v=='side' else 727))*MPP*3.2,((1368-y)*MPP-1.54)*3.2,1)
    else:
        if v=='back' and x>727: n=normal(v,part,1454-x,y); return (-n[0],n[1],n[2])
        if v=='back' and part in ('arm','hand'): c=np.interp(y,[380,480,600,727,870],[630,618,566,518,510]); w=np.interp(y,[380,480,600,727,870],[34,28,33,16,30]); t=(x-c)/w
        elif part=='hand': t=(x-268)/32
        else:
            P=(SIDE if v=='side' else BACK)[part][0]; ys=[b for a,b in P]; S=span(P,min(max(y,min(ys)+.5),max(ys)-.5)); t=2*(x-S[0])/(S[1]-S[0])-1 if v=='side' or part in ('leg','shoe') else (x-S[1])/(S[1]-S[0])
        t=min(1,max(-1,t)); n=(t*.8,.12,.35+math.sqrt(max(0,1-t*t)))
    l=math.sqrt(sum(a*a for a in n)); return tuple(a/l for a in n)
BHAIR=dict(
 L7={2:(725,111),13:(776,109.3),1:(832,134),0:(868.5,187.7),3:(730,114),4:(712,139),14:(723,113),15:(706,137),9:(846,187.7),10:(836,166),12:(787,188),8:(801,188)},
 H5={2:(777,110),7:(775,110),1:(831,135),0:(866,187),8:(725,112),3:(731,117),9:(703,143),4:(715,140),6:(787,187)},
 H1={0:(695,133.6),1:(643,179),2:(642.8,206),5:(700,144),6:(708,133),7:(669.5,141),3:(664,204),8:(686,206),9:(714,200),4:(675,163)},
 H2={1:(643,206),2:(622,244.6),3:(643,280),4:(659,288)},H3={2:(661,309),1:(658.5,287),3:(684,323),7:(690,323.5),8:(718,328),0:(690,272)},
 H0={14:(651,246),12:(685,322.5),8:(750,330.5),9:(782,320),10:(819,260)},H4={5:(789,317),2:(776,310)},
 L10={5:(801.8,344.5),6:(844,278.5),0:(843.5,270),4:(783,320),7:(806,285)},
 L9={5:(869,282.3),0:(862.7,210),1:(846,187.7),4:(844,272.2),6:(850,236)},H6={2:(866,281),0:(862,211),1:(846,188)},L8={7:(843,271)})
def curb(p,dz): return (727-p.x/MPP,1368-(p.z-dz)/MPP)
def loose(pairs):
    """warp through the pairs, leaving out points that lie almost on each other"""
    a,b=[],[]
    for p,q in pairs:
        if all(math.dist(p,r)>7 for r in a): a.append(p); b.append(q)
    return warp(a,b,2)
FOLD=[((346,148),(387,215),(364.5,190)),((369,267),(339,306),(351.5,278.5))]
# ------------------------------------------------------------------ the same paint for the shape seen at an angle
def bake(m,V_,d,names,sheet_img):
    """lay the side and back paint onto the planes of the front shape that face that way, corner by corner, so nothing jumps or doubles as she turns"""
    from PIL import Image; from project import blur
    SHT=np.asarray(Image.open(sheet_img).convert('RGB'),np.float32); vn=[np.zeros(3) for _ in m.v]; FN=[]
    for f in m.f:
        a,b,c=(m.v[k] for k in f[:3]); n=np.array((b-a).cross(c-a)); 
        if len(f)>3: n=n+np.array((c-a).cross(m.v[f[3]]-a))
        FN.append(n)
        for k in f: vn[k]+=n
    flat=lambda k:min(1,max(0,(.86-abs(vn[k][2])/max(np.linalg.norm(vn[k]),1e-9))/.2)); ang=lambda k:math.degrees(math.atan2(abs(vn[k][0]),-vn[k][1]))*flat(k); st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    arm=np.array(SIDE['arm'][0]); X0,Y0,K0=RECT['side']['trunk'][4],RECT['side']['trunk'][5],RECT['side']['trunk'][6]; tx,ty=RECT['side']['trunk'][:2]
    im=Image.new('L',(SW,SH)); from PIL import ImageDraw; dr=ImageDraw.Draw(im); q=lambda P:[(X0+(x-tx)*K0,Y0+(y-ty)*K0) for x,y in P]
    dr.polygon(q([(x+(4 if i<len(arm)/2 else 0),y) for i,(x,y) in enumerate(arm)]),fill=255); dr.polygon(q([(226,715),(300,715),(300,875),(226,875)]),fill=255); hid=np.asarray(im)
    for n in names:
        T=np.asarray(Image.open(f'{d}/{n}.png').convert('RGB'),np.float32); H,W=T.shape[:2]; lay={}
        for v in ('side','back'):
            C=np.zeros((H,W,3),np.float32); G=np.zeros((H,W),np.float32); TH=np.zeros((H,W),np.float32); j=0
            for i,f in enumerate(m.f):
                e=len(f); s=j; j+=e; A_=[V_[v+'a'][3*(s+t):3*(s+t)+3] for t in range(e)]
                if m.mat[i]!=n or A_[0][2]<.5 or (v=='back' and A_[0][2]>1.5): continue
                x_=sum(m.v[k].x for k in f)
                if v=='side' and A_[0][2]>2.5 and x_<0: continue
                if m.mat[i]=='band': continue
                U=[(a*W,(1-b)*H) for a,b in m.uv[i]]; cu=(sum(a for a,b in U)/e,sum(b for a,b in U)/e)
                if n=='body' and cu[1]>=1280 and (cu[0]>=768 or cu[0]<512) or n=='bodyR' and cu[1]>=1280: continue   # shoes share one side panel
                ear=n=='body' and cu[1]>=1664
                if A_[0][2]>2.5 and not ear: continue
                off=75 if ear else 0 if n=='body' and cu[1]<800 and cu[0]<1520 else -14 if n=='body' and cu[0]<1520 else 0
                for t in range(1,e-1):
                    c=(0,t,t+1); P=np.array([U[z] for z in c]); Q=np.array([(A_[z][0]*SW,A_[z][1]*SH) for z in c]); R_=np.array([ang(f[z])+off for z in c])
                    x0,y0=np.maximum(np.floor(P.min(0)).astype(int)-2,0); x1,y1=np.minimum(np.ceil(P.max(0)).astype(int)+3,(W,H))
                    if x1<=x0 or y1<=y0: continue
                    D=(P[1,0]-P[0,0])*(P[2,1]-P[0,1])-(P[2,0]-P[0,0])*(P[1,1]-P[0,1])
                    if abs(D)<1e-6: continue
                    yy,xx=np.mgrid[y0:y1,x0:x1]; xx=xx+.5; yy=yy+.5
                    b1=((xx-P[0,0])*(P[2,1]-P[0,1])-(P[2,0]-P[0,0])*(yy-P[0,1]))/D; b2=((P[1,0]-P[0,0])*(yy-P[0,1])-(xx-P[0,0])*(P[1,1]-P[0,1]))/D; b0=1-b1-b2
                    tol=1.6/max(1,math.sqrt(abs(D))); ok=(np.minimum(np.minimum(b0,b1),b2)>=-tol); inn=np.minimum(np.minimum(b0,b1),b2)>=-1e-4; w=np.stack([b0,b1,b2],-1); uv=w@Q; th=w@R_
                    ux=np.clip(uv[...,0]-.5,0,SW-1.01); uy=np.clip(uv[...,1]-.5,0,SH-1.01); ix=ux.astype(int); iy=uy.astype(int); fx=(ux-ix)[...,None]; fy=(uy-iy)[...,None]
                    col=(SHT[iy,ix]*(1-fx)+SHT[iy,ix+1]*fx)*(1-fy)+(SHT[iy+1,ix]*(1-fx)+SHT[iy+1,ix+1]*fx)*fy
                    if v=='side': ok=ok&(hid[iy,ix]<128)
                    s_=np.s_[y0:y1,x0:x1]; put=ok&(inn|(G[s_]==0)); C[s_][put]=col[put]; TH[s_][put]=th[put]; G[s_][put]=np.where(inn[put],1,np.maximum(G[s_][put],.5))
            lay[v]=(C,G,TH)
        def tone(C,T,sel):   # same brightness as the front paint where both know a plane
            for warm in (True,False):
                a=(C[...,0]>C[...,2]*1.25)==warm; b=(T[...,0]>T[...,2]*1.25)==warm; z=sel&a&b
                if z.sum()>800: C=np.where((a&(sel|True))[...,None],C*np.clip(np.median(T[z].max(-1))/max(np.median(C[z].max(-1)),1),.7,1.2),C)
            return C
        if n=='body':
            s=np.s_[1664:1920,512:768]
            for v in lay:
                g=lay[v][1][s]>0
                if g.sum()>99: lay[v][0][s]*=np.clip(np.median(T[s][g].max(-1))/max(np.median(lay[v][0][s][g].max(-1)),1),.4,1.1)*.92
        C,G,TH=lay['side']; al=st(TH,46,68)*(G>0); al=np.minimum(al,np.clip(blur((G>0).astype(np.float32),4)*2-1,0,1)); T=T*(1-al[...,None])+tone(C,T,(G>0)&(TH>35)&(TH<62))*al[...,None]
        C,G,TH=lay['back']; al=st(TH,112,134)*(G>0); T=T*(1-al[...,None])+C*al[...,None]
        Image.fromarray(T.clip(0,255).astype(np.uint8)).save(f'{d}/{n}.png')
# ------------------------------------------------------------------ paint
NOSE=[(228,186.5),(215.5,190.5),(205,194),(198,204),(193,215),(190,226),(189,236),(189.5,243),(191.6,252),(189,261),(180,270.5),(174,274.5),(172,280),(176,286),(182.5,289.5),(182.5,292),(179.5,297),(180.5,300),(185,305),(183.8,308),(184.5,312),(190,318),(190,328),(194,334.5),(200,336),(232,330),(238,341),(241,394)]
POLY=dict(skin=NOSE+[(300,394),(300,345),(298,321.5),(290,309),(281,288),(266,287),(262,274),(262,260),(268,244),(277,238),(268,225),(250,202)],
 ear=[(268,244),(273,240),(280,237.3),(287,236.8),(294,239),(299,244.5),(301.8,254),(301.5,262),(299,270),(294,278),(287,284),(281,287),(273,287.5),(266,287),(262.5,274),(263,260)],
 band=BF[:7]+[(276.5,238),(280,237.3),(287,236.8),(295,240)]+BB[:7][::-1]+[(230,150)])
SUN=((-2.2,5.5,4.2),(255,240,220),1.75); SKY=((223,228,242),(141,128,120),1.85)
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb_=lambda l:np.where(l<=.0031308,l*12.92,1.055*np.maximum(l,1e-9)**(1/2.4)-.055)
def light(n,wrap=.22):
    """light on these normals (same formula as in PaintedMaterial) in the reference view"""
    s=np.array(SUN[0]); s=s/np.linalg.norm(s); d=np.clip((n@s+wrap)/(1+wrap),0,1); d=d*(d+(1-d)*.55)
    a=lin(np.array(SUN[1])/255)*SUN[2]; g=lin(np.array(SKY[0])/255); b=lin(np.array(SKY[1])/255); h=(n[...,1]*.5+.5)[...,None]; return (d[...,None]*a+(b+(g-b)*h)*SKY[2])/math.pi
def sheet(path,out,expr):
    from PIL import Image,ImageDraw; import project
    A=Image.open(path).convert('RGB'); o=np.zeros((SH,SW,3),np.float32); BG=np.array([85,101,124])
    def mask(P,box):
        a,b,w,h,_,_,k=box; W,H=round(w*k),round(h*k); q=2; im=Image.new('L',(W*q,H*q)); d=ImageDraw.Draw(im)
        for p in P: d.polygon([((x-a)*k*q,(y-b)*k*q) for x,y in p],fill=255)
        return np.asarray(im.resize((W,H),Image.BOX),np.float32)/255
    def wide(q,b,k): y=np.mgrid[0:q.shape[0],0:q.shape[1]][0]/k+b; return np.where(y<482,project.box(q,5)>.02,q)   # the drawn edge of the arm must not stay behind on the shirt
    for v,layers in RECT.items():
        for n,box in layers.items():
            a,b,w,h,X,Y,k=box; W,H=round(w*k),round(h*k); c=np.asarray(A.crop((a,b,a+w,b+h)).resize((W,H),Image.BICUBIC),np.float32)/255; fg=(np.abs(c*255-BG).sum(-1)>62)|(mask([SIDE['shorts'][0][:-20]+[(323,775),(300,768),(240,756),(178,772)]+SIDE['shorts'][0][-3:]] if v=='side' else [BACK['shorts'][0][:7]+[(660,768),(700,776),(720,778),(727,763),(727,622)],[(1454-x,y) for x,y in BACK['shorts'][0][:7]+[(660,768),(700,776),(720,778),(727,763),(727,622)]]],box)>.5); dark=(c.max(-1)<.30)&(c[...,0]<c[...,2]*1.35+.02)
            hand=[(256,722),(291,722),(293,740),(297,775),(296,798),(293,832),(280,834),(272,868),(260,871),(247,868),(247,840),(232,830),(228,826),(233,795),(240,765)]
            if n=='skin': m=mask([POLY['skin']],box)*(1-mask([POLY['ear'],POLY['band']],box))
            elif n=='hair': m=fg*(dark|((v=='back')&(c[...,0]>.55)&(c[...,2]<.25)))*((1-mask([POLY[q] for q in ('skin','ear','band')],box)) if v=='side' else 1)
            elif n=='arm': m=fg*mask([SIDE['arm'][0],hand],box)
            elif n=='trunk': m=fg*(1-wide(mask([[q for q in SIDE['arm'][0]],hand],box),b,k)*(np.mgrid[0:H,0:W][0]/k+b>456))*(1-mask([[(228,276),(228,322),(240,322),(262,306),(266,290),(281,290),(290,309),(298,323),(340,323),(340,276)]],box))
            elif n=='all': m=fg*(1-mask([[(600,270),(600,322),(684,324),(700,325),(720,330),(752,332),(782,322),(801,346),(860,290),(860,270)]],box))
            else: m=mask([POLY[n]],box)
            e=max(1,round(k*(1.7 if n=='hair' else .8 if n!='ear' else .6))); m=(project.box((m>.5).astype(np.float32),e)>.995).astype(np.float32)
            if n in ('trunk','arm','all'):
                N=np.zeros((H,W,3),np.float32); parts=['arm'] if n=='arm' else ['shoe','leg','shorts','torso']; big=np.zeros((H,W),bool)
                def paint(part,sel):
                    for yy in range(H):
                        xs=np.nonzero(sel[yy])[0]
                        if len(xs): xs2=xs[::3]; q=np.array([normal(v,part,a+(x+.5)/k,b+(yy+.5)/k) for x in xs2]); N[yy,xs]=np.stack([np.interp(xs,xs2,q[:,i]) for i in range(3)],-1)
                if n=='arm': paint('arm',np.mgrid[0:H,0:W][0]/k+b<724); paint('hand',np.mgrid[0:H,0:W][0]/k+b>=724)
                elif n=='trunk':
                    yy=np.mgrid[0:H,0:W][0]/k+b
                    for p,(y0,y1) in dict(torso=(0,630),shorts=(630,783),leg=(783,1248),shoe=(1248,9999)).items(): paint(p,(yy>=y0)&(yy<y1))
                else:
                    yy,xx=np.mgrid[0:H,0:W]; yy=yy/k+b; xx=xx/k+a; armm=(np.abs(xx-727)>np.interp(yy,[380,440,484,600,627,697,729,800],[83,75,84,127,131,170,187,186]))&(yy>376)&(yy<880)
                    for p,(y0,y1) in dict(torso=(0,622),shorts=(622,788),leg=(788,1248),shoe=(1248,9999)).items(): paint(p,(yy>=y0)&(yy<y1)&~armm)
                    paint('arm',armm)
            else:
                yy,xx=np.mgrid[0:H,0:W]; N=np.stack([(a+(xx+.5)/k-(252 if v=='side' else 727))*MPP*3.2,((1368-b-(yy+.5)/k)*MPP-1.54)*3.2,np.ones_like(xx,float)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
            L=light(N)
            def put(c,X):
                t=lin(c)/np.maximum(L,.05); t=srgb_(np.clip(t,0,1))*255; f=project.fill(t*m[...,None],m,(1,2,4,8,16,32,64,128)); o[Y:Y+H,X:X+W]=np.where(m[...,None]>.5,t,f)
            put(c,X)
            if n=='skin':
                for i,md in enumerate(('blink','happy')): put(expr(c,a,b,k,md),X+STEP*(i+1))
    # beside the body: what the arm hides in the drawing; there the shader falls back to the front and back paint when the arm swings away
    a,b,w,h,X,Y,k=box=RECT['side']['trunk']; m=mask([SIDE['arm'][0],hand],box); H,W=m.shape; m[:round((482-b)*k)]=0; o[Y:Y+H,X+1860:X+1860+W]=(project.box((m>.5).astype(np.float32),2)>.99)[...,None]*255.
    Image.fromarray(o.clip(0,255).astype(np.uint8)).save(out,quality=92)
def expression(c,a,b,K,md):
    """closed lids and the laugh, painted over the drawn profile"""
    from PIL import Image,ImageDraw,ImageFilter
    im=Image.fromarray((c*255).clip(0,255).astype(np.uint8)); q=2; big=im.resize((im.width*q,im.height*q),3); T=lambda P:[((x-a)*K*q,(y-b)*K*q) for x,y in P]
    def poly(P,col,bl=0):
        nonlocal big; m=Image.new('L',big.size); ImageDraw.Draw(m).polygon(T(P),fill=255); big=Image.composite(Image.new('RGB',big.size,col),big,m.filter(ImageFilter.GaussianBlur(bl*q)) if bl else m)
    def curve(P,n=20):
        P=[np.array(p,float) for p in P]; return [tuple(sum(math.comb(len(P)-1,i)*t**i*(1-t)**(len(P)-1-i)*p for i,p in enumerate(P))) for t in np.linspace(0,1,n)]
    def stroke(P,w0,w1,col):
        C=curve(P); up,dn=[],[]
        for i,p in enumerate(C):
            d=np.array(C[min(i+1,len(C)-1)])-np.array(C[max(i-1,0)]); d=d/np.linalg.norm(d); n=np.array([-d[1],d[0]]); w=(w0+(w1-w0)*i/(len(C)-1))/2; up.append(tuple(np.array(p)+n*w)); dn.append(tuple(np.array(p)-n*w))
        poly(up+dn[::-1],col)
    lid='#8b4c2a'; poly([(196.5,243),(200,238.5),(207,238),(215,240.5),(225,243),(219,250),(213,258),(204,264),(199,262),(197,252)],lid,3)
    if md=='blink': stroke([(200,254),(208,263),(217,253)],2.2,1.6,'#17121a'); stroke([(214,255),(219,252),(223,247)],1.8,.5,'#17121a')
    else:
        stroke([(199.5,256),(207,242),(218,254)],2.2,1.8,'#17121a')
        poly([(178,295),(210,289),(209,303),(200,314),(188,318),(178,316)],'#8f4e2b',2)
        poly([(176,296.5),(195,295.5),(207,291),(205,302),(197,311),(187,315),(176,315)],'#46141a'); poly([(176,297.5),(195,296.5),(204,293.5),(201,300.5),(190,304.5),(176,305)],'#f4eadb'); stroke([(176,296),(196,296),(209,289.5)],3,1.2,'#6a2c20'); stroke([(205,302),(198,315),(182,315)],2,3.4,'#a34b33')
    return np.asarray(big.resize(im.size,Image.LANCZOS),np.float32)/255
