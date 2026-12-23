"""Paint for the player. Nothing is projected from a drawing: every texel knows its place on the body and gets the colour that belongs there.
Light and planes come from the model and the game; only colour, features and seams are painted."""
import math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from girl_head import CAM
SKIN=np.array((168,99,60.)); DARK=(37,33,38); HAIR=np.array((41,40,45.)); BAND=np.array((233,104,36.)); TOP=np.array((74,70,114.)); DENIM=np.array((150,166,182.)); LINE=np.array((98,110,126.)); HEM=np.array((226,221,212.))
SHOE=np.array((196,86,42.)); CREAM=np.array((228,209,186.)); LINING=np.array((112,122,134.))
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def over(c,col,a): a=np.clip(a,0,1)[:,None]; return c*(1-a)+np.asarray(col,float)*a
# ------------------------------------------------ the features, drawn as clean shapes on the left half of the front drawing
K=14; U0,V0,U1,V1=436,30,606,272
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
def features(mode,side):
    L=Layer(); sk=lambda f:tuple(SKIN*f)
    # nose: under side and nostril; mouth; shade below the lip
    L.poly([(440,200.3),(463,200),(471,200.3),(483.5,201.6),(481.5,205.5),(474,209.5),(466,212),(440,212.5)],sk(.70),.5)
    L.poly(smooth([(469.5,207.5),(474,204.6),(481,204.6),(478,207.3),(471.5,209.3)],6,True),sk(.40),.35)
    L.line(smooth([(480.5,193),(483.2,197),(483.8,201)]),.9,sk(.72),.5,.7)
    L.poly(smooth([(440,236.4),(465,236.8),(476,235.8),(486,232),(481,239),(472,242.6),(440,243.6)],6),sk(.76),1.1,.8)
    up=[(440,224),(460,221.6),(464,222.4),(467.5,220.8),(471.5,219.2),(480,219),(492,219.4),(499,217.6),(505.5,215.4),(500,220.4),(490,224.6),(480,227.6),(470,229.4),(440,230.2)]
    lo=[(440,229.8),(470,229.2),(480,227.3),(490,224.3),(500.5,219.8),(497,225.5),(491,231),(483,235.4),(474,238.3),(440,239.6)]
    mv=lambda p:[(463+(u-463)*.95,v-3.5+.072*max(u-463,0)) for u,v in p]; up,lo=mv(up),mv(lo)
    L.poly(lo,(158,72,50),.12); L.poly(smooth(mv([(440,231.8),(470,231.2),(481,229),(489,226.8),(483,231.4),(472,234.6),(440,235.6)]),6),(182,92,68),.9,.8); L.poly(up,(136,63,47),.12)
    L.line(smooth(mv([(440,230.2),(462,230),(472,229.2),(482,227),(491,223.8),(499,220),(505.5,216)])),lambda t:1.5+.5*min(1,3*(1-t)),(66,30,26),.2); L.line(mv([(502,213.8),(505,215.6),(507,217.6)]),1.3,(84,42,30),.35,.85)
    # brow
    L.poly([(481.2,135),(514.7,125.8),(521,130),(533.4,141.2),(517,136.4),(479.8,146.6)],DARK,.12)
    # eye
    L.disc((502,150),15,sk(.80),4.2,.55,ry=6)
    if mode=='open':
        L.line(smooth([(495,149.2),(502,146.6),(510,146.6),(517,148.8),(523,152.4)]),lambda t:1.5*math.sin(math.pi*min(max(t,.05),.95))+.3,sk(.66),.4,.9)
        L.poly(smooth([(485.8,175.6),(487,168),(490.5,160.5),(495.5,154.6),(502,151.4),(509.5,150.4),(517,151.3),(523,153.8),(528,155.6)],8)+[(533.6,155.6),(530,160.2),(525,166.3),(521.5,170.2),(516,173.2),(498,176.9)],(33,28,30),.12)
        W=L.mask(smooth([(487.3,175.4),(490,168.5),(493.4,162.6),(498,158.6),(504,156.2),(511,155.6),(517.5,157.8),(524.4,161.8)],8)+smooth([(524.4,161.8),(523.8,166),(521,170.4),(516,173.8),(509,175.9),(498,176.9),(487.3,175.4)],8),.12)
        L.put(W,(244,227,206)); L.poly([(480,150),(530,150),(530,164.6),(518,160.4),(511,158.4),(500,159),(488,167)],(166,146,132),.5,.75,W)
        ic=(503.8,165.4); L.disc(ic,11.3,(44,25,21),.15,1,W); L.disc(ic,9.9,(98,60,36),.35,1,W); L.disc((503.8,171.5),6.5,(126,80,48),2,.55,W,ry=4); L.poly([(488,150),(519,150),(519,161.5),(504,164),(488,161.5)],(33,27,28),1.4,.95,Image.fromarray(np.minimum(np.asarray(W),np.asarray(L.mask([(ic[0]+10.6*math.cos(t/10),ic[1]+10.6*math.sin(t/10)) for t in range(63)])))))
        L.disc((503.4,163.6),6.9,(29,25,26),.25,1,W,ry=7.4); L.disc((503.8+(5.4 if side>0 else -4.4),161),2.8,(250,246,240),.18)
    elif mode=='blink':
        c=smooth([(486,171.5),(493,175.8),(502,178),(512,177),(521,172.6),(532,164.5)]); L.line(c,lambda t:2.0+1.4*math.sin(math.pi*t),(33,28,30),.15); L.line(smooth([(490,161),(500,157),(511,157),(521,161.5)]),1.2,sk(.68),.5,.8)
    else:
        c=smooth([(486.5,174),(491.5,166.4),(499,161.4),(508,160),(517,162.6),(524,168),(530.5,170.5)]); L.line(c,lambda t:2.4+2.0*math.sin(math.pi*t),(33,28,30),.15); L.line(smooth([(492,182.5),(503,184.4),(516,181.5)]),1.3,sk(.74),.6,.8); L.disc((520,193),9,(196,92,66),3.5,.45,ry=5)
    L.disc((522,196),13,(190,98,66),6,.22,ry=8)
    # hairline and sideburn under the hairband
    L.poly([(436,30),(606,30),(606,84),(540,84),(515,88.6),(456,95),(436,97)],tuple(HAIR),.12)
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
# the drawn planes of the face, traced on a five times enlarged cut-out of the front drawing: corners, brightness
PLANES=[
 ([(1005,672),(790,700),(872,775),(905,860),(935,858)],.955),                                    # lower cheek
 ([(712,560),(716,702),(768,706),(742,610)],.90),                                                # side of the nose
 ([(660,555),(712,560),(716,702),(560,702),(620,560)],1.07),                                     # ridge of the nose
 ([(700,440),(750,432),(925,380),(1015,405),(1015,480),(900,452),(800,480),(778,575),(742,610),(712,560)],.90),   # eye socket
]
def face(P,F):
    x=np.abs(P[:,0]); y,z=P[:,1]-252,1100-P[:,2]; c,s=math.cos(CAM['yaw']),math.sin(CAM['yaw']); d=-y*c+x*s; u=CAM['u0']+CAM['s']*(x*c+y*s); v=CAM['v0']-CAM['s']*(z*math.cos(CAM['pitch'])+d*math.sin(CAM['pitch']))+.043*x
    col=np.repeat(SKIN[None],len(P),0)
    for q,f in PLANES: col*=1+(f-1)*inside(u,v,[(330+a/5,60+b/5) for a,b in q])[:,None]*(P[:,1]<276)[:,None]
    for sd in (1,-1):
        m=(P[:,0]>=0) if sd>0 else (P[:,0]<0); q=look(F[sd],u[m],v[m]); a=q[:,3:]/255*(P[m,1]<276)[:,None]; col[m]=col[m]*(1-a)+q[:,:3]*a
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
    ax,sx,sy=np.abs(P[:,0]),P[:,1],P[:,2]; c=np.repeat(SKIN[None],len(P),0); c=over(c,SKIN*.62,.75*(1-ss(571,580,sy))*(sy>560)); f=sx<240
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
def neck(P): c=flat(SKIN)(P); return over(c,SKIN*.70,.75*(1-ss(322,352,P[:,2]))*(1-ss(262,290,P[:,1])))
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
