"""Paint for the player. Nothing is projected from a drawing: every texel knows its place on the body and gets the colour that belongs there.
Light and planes come from the model and the game; only colour, features and seams are painted."""
import math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
SKIN=np.array((168,99,60.)); DARK=(37,33,38); HAIR=np.array((41,40,45.)); BAND=np.array((233,104,36.)); TOP=np.array((74,70,114.)); DENIM=np.array((150,166,182.)); LINE=np.array((98,110,126.)); HEM=np.array((226,221,212.))
SHOE=np.array((196,86,42.)); CREAM=np.array((228,209,186.)); LINING=np.array((112,122,134.))
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def over(c,col,a): a=np.clip(a,0,1)[:,None]; return c*(1-a)+np.asarray(col,float)*a
# ------------------------------------------------ the features, drawn as clean shapes on the left half of the front drawing
K=14; U0,V0,U1,V1=376,10,566,262
def smooth(p,n=8,closed=False):
    p=[np.array(q,float) for q in p]; o=[]; m=len(p); g=(lambda i:p[i%m]) if closed else (lambda i:p[min(max(i,0),m-1)])
    for i in range(m if closed else m-1):
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for k in range(n): t=k/n; o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o+([] if closed else [tuple(p[-1])])
class Layer:
    def __init__(s): s.im=Image.new('RGB',((U1-U0)*K,(V1-V0)*K)); s.a=Image.new('L',s.im.size)
    def px(s,p): return [((u-U0)*K,(v-V0)*K) for u,v in p]
    def mask(s,p,blur=0): 
        m=Image.new('L',s.im.size); ImageDraw.Draw(m).polygon(s.px(p),fill=255); return m.filter(ImageFilter.GaussianBlur(blur*K)) if blur else m
    def put(s,m,col,k=1):
        """normal 'over' compositing with straight alpha"""
        m=np.asarray(m,np.float32)/255*k; a=np.asarray(s.a,np.float32)/255; c=np.asarray(s.im,np.float32); o=m+a*(1-m); r=np.where(o[...,None]>0,(np.array(col,np.float32)*m[...,None]+c*(a*(1-m))[...,None])/np.maximum(o,1e-6)[...,None],0)
        s.im=Image.fromarray(r.clip(0,255).astype(np.uint8)); s.a=Image.fromarray((o*255).clip(0,255).astype(np.uint8))
    def poly(s,p,col,blur=0,k=1,clip=None):
        m=s.mask(p,blur)
        if clip is not None: m=Image.fromarray((np.asarray(m,np.float32)*np.asarray(clip,np.float32)/255).astype(np.uint8))
        s.put(m,col,k)
    def disc(s,c,r,col,blur=0,k=1,clip=None,ry=None): ry=ry or r; s.poly([(c[0]+r*math.cos(t*math.pi/32),c[1]+ry*math.sin(t*math.pi/32)) for t in range(64)],col,blur,k,clip)
    def line(s,p,w,col,blur=0,k=1):
        m=Image.new('L',s.im.size); d=ImageDraw.Draw(m); q=s.px(p); n=len(q)
        ww=w if callable(w) else (lambda t:w)
        for i in range(n*1-1):
            for j in range(6): t=(i+j/6)/(n-1); x=q[i][0]+(q[i+1][0]-q[i][0])*j/6; y=q[i][1]+(q[i+1][1]-q[i][1])*j/6; r=ww(t)*K/2; d.ellipse((x-r,y-r,x+r,y+r),fill=255)
        s.put(m.filter(ImageFilter.GaussianBlur(blur*K)) if blur else m,col,k)
# the front drawing shows the head turned, bowed and tilted; measured from eyes, brows, nose, mouth and chin
POSE=dict(yaw=math.radians(11.06),pitch=math.radians(-0.42),roll=math.radians(2.11),s=1.1534,u0=479.49,v0=180.32)
def T5(p): return [(320+a/5,30+b/5) for a,b in p]          # features are traced on a five times enlarged cut-out
def drawn(P):
    x,y,z=P[:,0],P[:,1]-252,262-P[:,2]; q=POSE; c,n=math.cos(q['yaw']),math.sin(q['yaw']); h=x*c+y*n; d=-y*c+x*n; v=z*math.cos(q['pitch'])+d*math.sin(q['pitch']); a,b=math.cos(q['roll']),math.sin(q['roll'])
    return q['u0']+q['s']*(h*a-v*b),q['v0']-q['s']*(v*a+h*b)
MARK=[((0,190,222),(722,538)),((0,179.5,297),(724,957)),((0,196,334),(768,1176)),((0,180,291),(717,908)),((0,172,278.5),(712,851)),
 ((56,225.5,244.2),(1068,630)),((-56,225.5,244.2),(460,665)),((16.8,205.3,257.4),(833,729)),((-16.8,205.3,257.4),(652,742)),((30,205.5,294.8),(925,928)),((-30,205.5,294.8),(598,962)),
 ((14,191.2,225.9),(803,554)),((-14,191.2,225.9),(640,565)),((16.5,187,281.5),(818,858)),((-16.5,187,281.5),(640,855))]
HOLD=np.array([.5,.3,.5,1,1,.25,.25,.25,.25,.2,.2,1,1,1,1])   # how far each mark follows the mesh; eyes and smile keep the slant they have on the drawing
_K=[None]
def onto(P):
    """place on the front drawing for points of the head: the measured pose plus a small, smooth correction that keeps the nose on its corners"""
    if _K[0] is None:
        from scipy.interpolate import RBFInterpolator
        A=np.array([m[0] for m in MARK]+[(x,230,y) for x in (-62,0,62) for y in (165,350)]+[(-64,270,260),(64,270,260)],float); u,v=drawn(A); t=np.array(T5([m[1] for m in MARK])); D=np.zeros((len(A),2)); D[:len(t)]=(t-np.c_[u,v][:len(t)])*HOLD[:,None]; _K[0]=RBFInterpolator(A[:,[0,2]],D,kernel='thin_plate_spline')
    u,v=drawn(P); d=_K[0](P[:,[0,2]]); return u+d[:,0],v+d[:,1]
EYE={1:dict(lid=[(831,730),(842,694),(862,655),(893,623),(940,606),(990,606),(1030,624)],wing=[(1068,629),(1046,662),(1024,694)],white=[(836,729),(850,694),(872,664),(905,642),(955,634),(1000,642),(1026,666),(1014,697),(984,722),(944,733),(886,735)],iris=(918,684),hi=(948,657),crease=[(858,626),(890,596),(945,581),(1000,588),(1044,612)],brow=[(808,525),(974,480),(1008,498),(1068,556),(985,530),(798,583)],
  shut=[(836,715),(868,735),(915,745),(965,738),(1010,714),(1064,668)],fold=[(858,662),(905,642),(960,641),(1010,662)],smile=[(838,728),(862,690),(900,664),(945,658),(990,674),(1022,700),(1058,712)],bag=[(870,766),(925,774),(985,760)],blush=(1005,820)),
 -1:dict(lid=[(655,745),(646,708),(628,668),(598,640),(560,626),(520,630),(488,646)],wing=[(460,665),(478,690),(498,716)],white=[(649,742),(637,704),(616,674),(585,657),(545,655),(510,664),(490,690),(502,716),(526,738),(560,750),(605,751)],iris=(580,701),hi=(607,682),crease=[(640,644),(614,615),(565,602),(515,610),(478,634)],brow=[(632,538),(505,502),(474,520),(425,578),(490,553),(648,592)],
  shut=[(650,730),(622,752),(580,762),(538,756),(500,734),(462,692)],fold=[(632,680),(590,660),(545,660),(505,682)],smile=[(652,742),(630,706),(596,682),(556,676),(518,692),(492,718),(464,730)],bag=[(624,782),(575,790),(522,778)],blush=(510,840))}
def features(mode):
    L=Layer(); sk=lambda f:tuple(SKIN*f); w=lambda f:f/5   # w: widths measured in the enlarged cut-out
    # nose: under side with two soft nostrils, bridge of the nose
    L.poly(T5([(640,856),(672,850),(735,850),(780,853),(819,859),(792,884),(757,894),(718,911),(690,895),(655,873)]),sk(.70),.35)
    L.poly(T5([(752,874),(812,865),(782,887),(748,893)]),sk(.50),.55,.85); L.poly(T5([(650,864),(676,874),(694,893),(668,884)]),sk(.52),.55,.8)
    # mouth
    L.poly(smooth(T5([(640,1030),(700,1050),(760,1052),(840,1030),(800,1066),(735,1076),(680,1064)]),6,True),sk(.74),1.3,.75)
    up=[(598,962),(645,966),(698,955),(724,960),(752,949),(805,946),(862,940),(905,930),(925,928)]; mid=smooth([(598,962),(640,984),(690,996),(745,998),(800,990),(858,970),(900,944),(925,928)],6)
    low=smooth([(612,970),(632,1000),(662,1026),(700,1042),(742,1047),(795,1036),(842,1012),(880,976),(912,938)],6)
    L.poly(T5(mid+low[::-1]),(182,82,53),.12); L.poly(smooth(T5([(660,1008),(740,1014),(830,996),(795,1024),(740,1034),(690,1026)]),6,True),(204,100,68),1.1,.7); L.poly(T5(up+mid[::-1]),(120,52,35),.12)
    L.line(T5(mid),lambda t:.5+.7*math.sin(math.pi*t),(66,28,20),.3,.85); L.line(T5([(903,914),(922,926),(938,940)]),.9,(88,44,28),.4,.8); L.line(T5([(594,956),(604,966)]),.9,(88,44,28),.4,.7)
    for sd,e in EYE.items():
        L.poly(T5(e['brow']),DARK,.12); W5=lambda k:smooth(T5(e[k]),8); lid=W5('lid'); n=e['iris']
        if mode=='open':
            L.poly(smooth(T5(e['crease']),8)+lid[::-1],sk(.80),.9,.55); L.line(W5('crease'),lambda t:1.2*math.sin(math.pi*min(max(t,.05),.95))+.2,sk(.62),.45,.8)
            L.poly(lid+T5(e['wing'])+T5(e['white'][5:7] if sd>0 else e['white'][4:6]),(31,25,27),.12); n_=6 if sd>0 else 6; q=T5(e['white']); W=L.mask(smooth(q[:n_+1],8)+smooth(q[n_:]+q[:1],8)[1:],.14); L.put(W,(255,243,222))
            q=T5(e['white']); L.line(smooth(q[1:7],8),2.6,(150,128,112),.7,.0); c=T5([n])[0]
            L.poly(lid+[(x,y+4.2) for x,y in lid[::-1]],(120,98,86),.6,.55,W)
            L.disc(c,10.6,(40,22,18),.15,1,W); L.disc(c,9.4,(92,50,29),.4,1,W); L.disc((c[0],c[1]+5.5),6,(120,70,40),1.8,.6,W,ry=3.6)
            L.disc((c[0]+.4*sd,c[1]-2.4),7.2,(24,18,19),.35,1,W,ry=7.4); I=L.mask([(c[0]+10.6*math.cos(t/10),c[1]+10.6*math.sin(t/10)) for t in range(63)],.12); I=Image.fromarray(np.minimum(np.asarray(W),np.asarray(I))); L.poly([(c[0]-12,c[1]-14),(c[0]+12,c[1]-14),(c[0]+12,c[1]-5.4),(c[0]+7,c[1]-3.4),(c[0]-7,c[1]-3.4),(c[0]-12,c[1]-5.4)],(26,20,22),.5,1,I)
            L.line(lid,lambda t:1.5+1.2*math.sin(math.pi*t),(31,25,27),.12); L.disc(T5([e['hi']])[0],2.5,(246,244,240),.18)
        elif mode=='blink': L.line(W5('shut'),lambda t:1.6+1.3*math.sin(math.pi*t),(33,28,30),.15); L.line(W5('fold'),1.1,sk(.68),.5,.8)
        else: L.line(W5('smile'),lambda t:2.0+1.8*math.sin(math.pi*t),(33,28,30),.15); L.line(W5('bag'),1.2,sk(.74),.6,.8); L.disc(T5([e['blush']])[0],9,(196,92,66),3.5,.45,ry=5)
        L.disc(T5([e['blush']])[0],13,(190,98,66),6,.16,ry=8)
    # hairline under the hairband
    L.poly(T5([(300,-100),(1200,-100),(1200,330),(1085,385),(975,297),(790,322),(695,326),(560,350),(300,420)]),tuple(HAIR),.12)
    return np.dstack([np.asarray(L.im),np.asarray(L.a)]).astype(np.float32)
def look(F,u,v):
    x=np.clip((u-U0)*K-.5,0,F.shape[1]-1.01); y=np.clip((v-V0)*K-.5,0,F.shape[0]-1.01); i,j=x.astype(int),y.astype(int); a,b=(x-i)[:,None],(y-j)[:,None]
    return (F[j,i]*(1-a)+F[j,i+1]*a)*(1-b)+(F[j+1,i]*(1-a)+F[j+1,i+1]*a)*b
E_=.35
def inside(px,py,poly):
    """soft-edged polygon test"""
    d=seg(px,py,poly+poly[:1]); w=np.zeros(len(px),bool)
    for (a,b),(c,e) in zip(poly,poly[1:]+poly[:1]):
        if e!=b: w^=((b>py)!=(e>py))&(px<(c-a)*(py-b)/(e-b)+a)
    return ss(-E_,E_,np.where(w,d,-d))
# the drawn planes of the face, traced on the enlarged cut-out: corners, brightness
PLANES=[
 ([(785,725),(790,780),(819,857),(748,851),(765,790)],.88),([(695,715),(672,850),(640,856),(668,800),(690,745)],.84),([(695,715),(785,725),(765,790),(748,851),(672,850)],1.0),   # nose
 ([(798,585),(985,530),(1068,556),(1088,650),(1050,745),(830,750),(785,725),(785,620)],.93),([(648,592),(520,565),(430,600),(440,750),(655,760),(695,715),(690,640)],.90),   # eye sockets
 ([(1060,830),(880,838),(945,925),(1000,985)],.955),([(450,850),(600,874),(590,950),(500,985)],.94),   # lower cheeks
 ([(690,1078),(835,1078),(860,1200),(690,1200)],1.03),   # chin
]
def face(P,F):
    x=np.abs(P[:,0]); u,v=onto(P); col=np.repeat(SKIN[None],len(P),0); fr=P[:,1]<276
    for q,f in PLANES: col*=1+(f-1)*inside(u,v,T5(q))[:,None]*fr[:,None]
    q=look(F,u,v); a=q[:,3:]/255*(fr&((x<37)|(P[:,2]<276)))[:,None]; col=col*(1-a)+q[:,:3]*a
    # sideburn, traced on the side drawing
    a=inside(P[:,1],P[:,2],[(236,176),(243,196.5),(238.5,215.5),(250,229.6),(252.3,260.6),(261,260.6),(267,246),(300,246),(300,176)])*(x>40); return over(col,HAIR,a)
# ------------------------------------------------ body and clothes
def seg(px,py,pts):
    d=np.full(len(px),1e9)
    for (a,b),(c,e) in zip(pts,pts[1:]):
        vx,vy=c-a,e-b; t=np.clip(((px-a)*vx+(py-b)*vy)/max(vx*vx+vy*vy,1e-9),0,1); d=np.minimum(d,np.hypot(px-a-t*vx,py-b-t*vy))
    return d
def stroke(c,col,d,w,k=1): return over(c,col,k*(1-ss(w/2-E_,w/2+E_,d)))
def cloth_top(P):
    ax,sx,sy=np.abs(P[:,0]),P[:,1],P[:,2]; fr=sx<272
    xi=np.where(fr,np.interp(sy,[366,374,391,410,424,431,434.6],[49,48,47.5,46,43.5,36,0]),np.interp(sy,[366,390,410,421,429,433.5],[48,43,38,34,24,0]))
    xo=np.where(fr,np.interp(sy,[366,374,396,418,440,462,480],[65,67,71,76,82,90,99]),np.interp(sy,[366,375,400,420,440,455,482],[65,66,62,61,63,67,99]))
    a=ss(-E_,E_,np.minimum(ax-xi,xo-ax)); c=np.repeat(SKIN[None],len(P),0)
    c=stroke(c,SKIN*.80,np.where(fr,seg(ax,sy,[(9,397),(24,392),(46,384)]),99),2.2,.55)      # collarbone
    c=over(c,TOP,a); e=np.minimum(np.where(fr,seg(ax,sy,[(49,366),(48,374),(47.5,391),(46,410),(43.5,424),(36,431),(0,434.6)]),seg(ax,sy,[(48,366),(43,390),(38,410),(34,421),(24,429),(0,433.5)])),np.abs(xo-ax)); c=over(c,TOP*.78,a*(1-ss(.8,1.5,e))*(sy<480)); return stroke(c,TOP*.74,np.abs(sy-566.2),1.0,.8)
def belly(P):
    ax,sx,sy=np.abs(P[:,0]),P[:,1],P[:,2]; c=np.repeat(SKIN[None],len(P),0); c=over(c,SKIN*.62,.75*(1-ss(571,580,sy))*(sy>560)); f=sx<240; c=over(c,SKIN*.6,.9*(1-ss(338,368,sy+(sx-250)*.35))*(1-ss(272,300,sx)))   # shade of the chin on the neck
    return over(c,SKIN*.55,f*(1-ss(.8,1.25,np.hypot(P[:,0]/2.3,(sy-605)/6.2))))
def CV(o):
    """pocket curve on the side drawing, moved outward by o"""
    return [(198-o,655),(198-o,668)]+[(198-o+(24+o)*(1-math.cos(t*math.pi/16)),668+(21.5+o)*math.sin(t*math.pi/16)) for t in range(1,9)]+[(249,689.5+o)]
def denim(P):
    x,ax,sx,sy=P[:,0],np.abs(P[:,0]),P[:,1],P[:,2]; top=np.interp(sx,[181,256,304],[633.5,622,621]); t=sy-top; fr=sx<256; c=np.repeat(DENIM[None],len(P),0)
    c=over(c,(190,196,200),.55*ss(700,770,sy)*np.where(fr,1-ss(60,110,np.abs(ax-62)),.45)); c=over(c,DENIM*.86,.5*(1-ss(16,30,t)))
    c=over(c,DENIM*.89,.8*np.where(fr,inside(ax,sy,[(-3,738),(12,736),(46,717),(27,744),(9,760),(5,775),(-3,775)]),inside(ax,sy,[(-3,752),(10,752),(52,744),(26,764),(5,790),(-3,790)])*.6))   # folds at the crotch
    c=over(c,(178,189,200),.35*np.where(fr,np.exp(-((ax-55)/22)**2-((sy-715)/16)**2),np.exp(-((ax-58)/26)**2-((sy-700)/24)**2)))
    c=stroke(c,LINE*.98,np.where(fr,seg(x,sy,[(0,630),(0,748)]),seg(x,sy,[(0,645),(0,765)])),2.3)
    c=stroke(c,LINE,np.where(fr,seg(x,sy,[(21,652),(21,700),(18,715),(11,725),(1,729)]),99),2)
    # front pockets, traced on the side drawing
    fp=fr&(ax>50); far=np.where(fp,0,99)
    c=over(c,(172,184,195),fp*(seg(sx,sy,CV(-1))<4.5)*.9)
    c=stroke(c,LINE,far+seg(sx,sy,CV(5)),2.6); c=stroke(c,LINE,far+seg(sx,sy,CV(-6.5)),2.6); c=stroke(c,LINE,far+seg(sx,sy,[(249,655),(249,700)]),1.8,.4)
    # back pockets
    bk=np.where(fr,99,0); pk=[(81,672),(20,676),(29,719),(63,731),(91,714),(81,672)]; c=stroke(c,LINE,bk+seg(ax,sy,pk),2.6); c=stroke(c,LINE,bk+seg(ax,sy,[(82,680),(21,684)]),2.2)
    c=stroke(c,LINE,np.abs(t-19.5),3)
    for hit,a0,a1 in ((fr,45,53),(~fr,69,77),(~fr,-6,6)):
        q=np.where(hit,ax if a0>0 else x,999); q=q+(0 if a0<0 or a0==45 else (t-14)*-.28); ins=ss(-E_,E_,np.minimum(np.minimum(q-a0,a1-q),np.minimum(t-2,28-t)))
        c=over(c,(176,187,197),ins); d=np.abs(np.maximum(np.abs(q-(a0+a1)/2)-(a1-a0)/2,np.abs(t-15)-13)); c=stroke(c,LINE,np.where(t>3.5,d,99),2)
    c=over(c,(206,210,211),1-ss(2.3,3.1,t)); f=np.where(fr,np.hypot(x-10.5,t-10.5),99); c=stroke(c,LINE,np.where(fr,seg(x,t,[(10,10.5),(18,10)]),99),2.4); c=over(c,(118,100,92),1-ss(5,5.7,f)); return over(c,(172,146,126),1-ss(4.1,4.8,f))
def shoe(P):
    ax,sx,sy=np.abs(P[:,0]),P[:,1],P[:,2]; c=np.repeat(SHOE[None],len(P),0); w=ax-108.5; c=over(c,SHOE*1.13,1-ss(1254.5,1255.6,sy))
    front=np.interp(sy,[1247,1276,1292,1308,1322,1333,1344],[241,236.5,227,207,186,159,150]); dep=sx-front   # distance behind the front edge
    tongue=(sy>1256)&(np.abs(w)<24)&(dep<22)&(sy<1330)
    c=over(c,SHOE*.86,tongue*(1-ss(6.4,7.2,np.abs(w)))); c=over(c,SHOE*1.10,((np.abs(w)>=7)&tongue)*(1-ss(18.5,19.3,np.abs(w))))
    s=(sy-1262)/11.6; k=np.floor(s); f=s-k; q=np.clip(np.abs(w)/15,0,1.05); lace=np.minimum(np.abs(f-(.5+w/34)),np.abs(f-(.5-w/34)))*11.6; on=(sy>1262)&(sy<1262+5*11.6)&(np.abs(w)<16)&(dep<24)
    c=over(c,CREAM*.72,on*(1-ss(2.5,3.0,lace))); c=over(c,CREAM*1.05,on*(1-ss(1.8,2.3,lace)))
    cap=ss(-E_,E_,np.interp(sy,[1318,1325,1345],[180,186,194.5])-sx)*(sy>1318); c=over(c,CREAM,cap)
    r=np.hypot((sx-284)/13.6,(sy-1294)/15.8); sidew=np.abs(w)>12; c=over(c,SHOE*.78,sidew*(1-ss(1.06,1.10,r))); return over(c,CREAM,sidew*(1-ss(.98,1.02,r)))
def flat(col): return lambda P:np.repeat(np.asarray(col,float)[None],len(P),0)
def sole(P): c=flat(CREAM)(P); return stroke(c,CREAM*.80,np.abs(P[:,2]-1346.5),1.4)
def neck(P): c=flat(SKIN)(P); return over(c,SKIN*.60,.9*(1-ss(338,368,P[:,2]+(P[:,1]-250)*.35))*(1-ss(272,300,P[:,1])))
def hem(P): return flat(HEM)(P)
def band(P): return flat(BAND)(P)
FN=dict(cap=flat(SKIN*.80),top=cloth_top,skin2=belly,denim=denim,shoe=shoe,sole=sole,neck=neck,hem=hem,band=band,hair=flat(HAIR),lining=flat(LINING),arm=flat(SKIN),hand=flat(SKIN),leg=flat(SKIN),ear=flat(SKIN),cup=flat(SKIN*.72))
def raster(size,tris,uv,pos,shade,bg,ssaa=2):
    """fill a texture: tris -> list of corner indices into uv (px, y down) and pos; shade(tri list index array, P) -> colour"""
    N=size*ssaa; im=np.zeros((N,N,3),np.float32); im[:]=bg; hit=np.zeros((N,N),bool); jobs={}
    for i in range(len(tris)):
        q=uv[i]*ssaa; D=(q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])
        if abs(D)<1e-6: continue
        pad=1.6*ssaa; x0,y0=np.maximum(np.floor(q.min(0)-pad).astype(int),0); x1,y1=np.minimum(np.ceil(q.max(0)+pad).astype(int)+1,N)
        yy,xx=np.mgrid[y0:y1,x0:x1]; xx=xx+.5; yy=yy+.5; b=((xx-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(yy-q[0,1]))/D; c=((q[1,0]-q[0,0])*(yy-q[0,1])-(xx-q[0,0])*(q[1,1]-q[0,1]))/D; a=1-b-c
        L=[np.linalg.norm(q[(k+1)%3]-q[(k+2)%3]) for k in range(3)]; h=[abs(D)/max(l,1e-6) for l in L]; md=np.minimum(np.minimum(a*h[0],b*h[1]),c*h[2]); ins=md>=-1e-3; m=ins|((md>-pad)&~hit[y0:y1,x0:x1]); m&=ins|~hit[y0:y1,x0:x1]
        if not m.any(): continue
        P=a[m][:,None]*pos[i][0]+b[m][:,None]*pos[i][1]+c[m][:,None]*pos[i][2]; im[y0:y1,x0:x1][m]=shade(i,P); hit[y0:y1,x0:x1]|=ins
    return Image.fromarray(im.clip(0,255).astype(np.uint8)).resize((size,size),Image.BOX if ssaa>1 else Image.NEAREST)
