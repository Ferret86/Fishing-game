"""Paint of the skipper. Clean shapes (eyes, stripes, ribs, seams) are drawn here; wear, dirt and the brushed planes follow the tone of the three drawings with their light taken out."""
import math
import numpy as np
from PIL import Image,ImageFilter
import girl_paint as GP
from blonde_mesh import raster,lin,srgb,light
C=dict(skin=(203,128,78),coat=(204,143,34),navy=(41,46,70),cream=(200,172,134),hair=(198,189,180),cap=(54,60,90),rope=(140,110,70),brass=(150,122,74),stud=(112,112,116),trousers=(66,61,62),boot=(62,76,54),sole=(182,150,108),dark=(40,34,34))
BASE=dict(skin='skin',neck='skin',ear='skin',cup='skin',hand='skin',thumb='skin',beard='hair',under='hair',brow='hair',hair='hair',cap='cap',capband='cap',capin='cap',brim='cap',brimrim='cap',coat='coat',cuff='coat',pocket='coat',lapel='coat',collarin='coat',capeedge='coat',lining='coat',rope='rope',brass='brass',stud='stud',trousers='trousers',boot='boot',sole='sole',bootin='dark')
FRONT=light(np.array([0,-1.,0]))
ss=GP.ss
VIEW=dict(front=(0,295.),side=(90,0.),back=(180,1236.))
class Sheet:
    """answers for a place on the body how much lighter or darker than flat paint the drawing is there"""
    def __init__(s,path,A,F,part,K=2):
        im=Image.open(path).convert('RGB'); a=np.asarray(im,float); s.K=K; bg=(a[...,2]>a[...,0]+38)&(a[...,2]>118); s.bad=np.asarray(Image.fromarray((bg*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))>0; s.im=lin(a); s.z={}; s.ok={}; s.off={}; ids=np.array([sorted(set(part)).index(p) for p in part]+[-1])
        for v in VIEW: q=s.proj(A,v); I,B,Z=raster(q*[K,K,1],F,1536*K,1024*K); s.z[v]=Z; g=Image.fromarray((ids[I]+1).astype('uint8')).resize((1536,1024),0); f=lambda m:np.asarray(g.filter(m(11))); s.ok[v]=np.asarray(Image.fromarray(((f(ImageFilter.MaxFilter)==f(ImageFilter.MinFilter))*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2.6)),float)/255   # not where two parts meet: the drawing is a pixel or two off there
    def proj(s,P,v):
        x,y,z=P[:,0],P[:,1],P[:,2]; return np.stack([(295+x,z,y) if v=='front' else (y,z,-x) if v=='side' else (1236-x,z,-y)][0],1).astype(float)
    def tone(s,P,n,flat):
        num=np.zeros((len(P),3)); den=np.zeros(len(P)); al=np.zeros(len(P)); m=np.array([-1,1,1.])
        for v,k in (('front',-n[1]),('side',abs(n[0])),('back',n[1])):
            if k<.25: continue
            L=light(np.array([n[0],n[1],n[2]]) if v=='front' else np.array([-n[0],-n[1],n[2]]) if v=='back' else np.array([n[1],-abs(n[0]),n[2]]))   # the light stands still in front of each drawing
            q=s.proj(P*m if v=='side' and n[0]<0 else P,v); i=np.clip((q[:,0]*s.K).astype(int),0,1536*s.K-1); j=np.clip((q[:,1]*s.K).astype(int),0,1024*s.K-1); Z=s.z[v]; ok=q[:,2]<Z[j,i]+4
            u=np.clip(q[:,0]-.5,0,1534); w=np.clip(q[:,1]-.5,0,1022); a,b=u.astype(int),w.astype(int); fu,fw=(u-a)[:,None],(w-b)[:,None]; I=s.im; c=(I[b,a]*(1-fu)+I[b,a+1]*fu)*(1-fw)+(I[b+1,a]*(1-fu)+I[b+1,a+1]*fu)*fw; ok&=~s.bad[b,a]
            l=np.log(np.maximum(c,1e-3)/np.maximum(flat*L,1e-4)); M=s.ok[v]; M=((M[b,a]*(1-fu[:,0])+M[b,a+1]*fu[:,0])*(1-fw[:,0])+(M[b+1,a]*(1-fu[:,0])+M[b+1,a+1]*fu[:,0])*fw[:,0]); M=np.clip(M*2-1,0,1); g=ok*(M+1e-3)*(np.abs(l.mean(1))<1.7)*max(0,k-.2)**6*20*(1 if v!='side' or n[1]>-.3 else 1-ss(400,418,P[:,2])*ss(552,540,P[:,2])*ss(764,752,P[:,1])*(np.abs(P[:,0])<156));  num+=l*g[:,None]; den+=g; al=np.maximum(al,M*np.minimum(1,g/(M+1e-3)*14))
        return num/np.maximum(den,1e-9)[:,None],al
AMOUNT=dict(coat=.80,capeedge=.5,cuff=.8,pocket=.8,lapel=.8,collarin=.75,trousers=.75,boot=.8,cap=.85,capband=.7,brim=.8,beard=.8,hair=.45,brow=.6,hand=.45,thumb=.45,ear=.6,cup=.5,neck=.7,sole=.5,face=.55,under=.3)
def settle(draw,T,A,F,N):
    """the flat colours are the middle of what the drawings show for each kind of surface"""
    seen={}
    for t,f,n in zip(T,F,N):
        k=BASE.get(t)
        if k and k not in ('dark','hair'):
            p=A[list(f)]; q=np.array([p.mean(0)]+[p.mean(0)*.5+c*.5 for c in p]); l,a=draw.tone(q,n,np.tile(lin(C[k])/FRONT,(4,1)))
            seen.setdefault(k,[]).extend((x,w*np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0]))) for x,w in zip(l,a) if w>.2)
    for k,o in ((k,o) for k,o in seen.items() if len(o)>8):
        x=np.array([p for p,_ in o]); w=np.array([v for _,v in o]); m=[]
        for i in range(3): j=np.argsort(x[:,i]); c=np.cumsum(w[j]); m.append(x[j,i][np.searchsorted(c,c[-1]/2)])
        C[k]=tuple(srgb(np.clip(lin(C[k])*np.exp(m),0,1)))
    print({k:tuple(int(c) for c in v) for k,v in C.items()})
def finish(c,P,n,draw,amount,hue=.6):
    """c: colour as it should look from the front -> texture"""
    flat=lin(c)/FRONT; g=1+.05*np.sin(P@[.21,.13,.17])*np.sin(P@[-.11,.19,.23]); flat=flat*g[:,None]
    if np.any(amount):
        l,a=draw.tone(P,n,flat); u=l.mean(1)[:,None]; l=np.clip(u+(l-u)*hue,-.85,.7 if hue<.8 else 1.3)
        flat=flat*np.exp(l*(a*amount)[:,None])
    return srgb(np.clip(flat/np.maximum(1,flat.max(1)/.9)[:,None],0,1))   # too bright: scale all three, cutting red alone would turn the yellow coat green
def ribs(P,c,pitch,ax,k=.62): t=ax/pitch; e=np.abs(t-np.round(t)); return c*(1-(1-k)*np.clip(1-e/.13,0,1))[:,None]
def body(t,P,n,draw):
    x,y,z=P.T; c=np.tile(np.array(C[BASE.get(t,'navy')],float),(len(P),1)); am=AMOUNT.get(t,0)
    if t in ('rib','hem'):
        a=np.degrees(np.arctan2(x-(205*np.sign(x) if abs(x).min()>150 else 0),-(y-(773 if abs(x).min()>150 else 760)))); c=ribs(P,c*.95,20 if abs(x).min()>150 else 9.5 if t=='hem' else 15,a)
    elif t=='cup': c*=np.array([.62,.56,.52])
    elif t=='rope': k=np.abs(x)*.55+z*.35+(y-680)*.28; c=c*(1.12-.62*np.clip(1-np.abs(np.mod(k/3.4,1)-.5)/.16,0,1))[:,None]
    elif t=='brimrim': c=np.tile(np.array([124,102,80.]),(len(P),1))
    elif t=='neck': c*=(1-.34*ss(232,206,z))[:,None]
    elif t=='beard':
        k=np.degrees(np.arctan2(np.abs(x),745-y))/8.5+(z-200)*.028; f=np.floor(k); c*=(1+.075*np.sin(f*2.4+.6)-.10*np.clip(1-np.abs(k-np.round(k))/.07,0,1)-.22*np.clip(1-np.abs(x)/1.3,0,1)*(z>192))[:,None]
    elif t=='skin': c*=(1-.34*ss(182,206,z))[:,None]
    elif t=='sole': c*=(1-.12*ss(962,966,z))[:,None]
    return finish(c,P,n,draw,am,.25 if BASE.get(t)=='hair' else .45 if BASE.get(t)=='coat' else .8)
# surfaces without shading of their own get plain fields along the bottom of the picture: crisp stripes, and no room wasted on what is hardly ever seen
PLAIN=('jumper','lining','bootin','capin','ribin','under'); STRIP=48; EDGES=(0,271.5,290,311,331,356,380,409,435,463,487,999)
def plain_uv(t,p,size):
    zs=p[:,2]; k=sum(int(zs.mean()>q) for q in EDGES)-1; i=(6 if k%2 else 0) if t=='jumper' else PLAIN.index(t); h=size/8; lo,hi=EDGES[k],EDGES[k+1]
    if t!='jumper' or lo==0 or hi==999: return [((i+.5)*h/size,STRIP/2/size)]*3
    return [((i+.5+x/240)*h/size,(6+(STRIP-12)*(1-(z-lo)/(hi-lo)))/size) for x,z in p[:,[0,2]]]
def plain(im):
    a=np.asarray(im).copy(); N=a.shape[0]; w=N//8; r=np.random.RandomState(4); f=[1,.62,1,.42,.6,.72]; c=[C['navy'],C['coat'],C['dark'],C['cap'],C['navy'],C['hair'],C['cream']]
    for i,q in enumerate(c): g=np.asarray(Image.fromarray((r.rand(STRIP//4,w//4)*255).astype('uint8')).resize((w,STRIP),Image.BICUBIC),float)/255-.5; a[N-STRIP:,i*w:i*w+w]=np.minimum(255,srgb(np.clip(lin(q)/FRONT,0,1))*(f[i] if i<6 else 1)*(1+.05*g[...,None]*(i in (0,6))))
    return Image.fromarray(a)
# ------------------------------------------------ face, drawn flat: u runs from the middle of the face round to the ear
def fu(x,y): return x+np.sign(x)*np.maximum(0,y-688)*.55
def features(mode):
    GP.U0,GP.V0,GP.U1,GP.V1,GP.K=-84,102,84,208,14; L=GP.Layer(); line=(118,62,34); sm=GP.smooth
    for s in (1,-1):
        P=lambda p,s=s:[(s*a,b) for a,b in p]
        L.poly(P(sm([(10,134),(24,130),(38,133),(42,140),(34,136),(23,135),(13,140)],6,True)),(150,82,46),1.6,.55)      # shade under the brow
        if mode=='open':
            E=P(sm([(13.2,144.6),(17,138.8),(23.5,136.9),(30,138.6),(34.2,143.6),(29.5,147),(23,148.2),(17,147.4)],8,True)); clip=L.mask(E); L.poly(E,(238,228,212)); c=(s*23.3,142.4)
            L.disc(c,6.1,(58,37,24),0,1,clip); L.disc(c,5.0,(92,62,36),.3,1,clip); L.disc((c[0],c[1]+1.8),3.4,(126,86,48),.8,.6,clip); L.disc(c,3.1,(26,17,14),0,1,clip); L.poly(P([(12,136),(36,136),(35,141.5),(24,139),(13,143)]),(60,34,24),1,.35,clip); L.disc((c[0]-1.9,c[1]-2.3),1.35,(255,250,240),.1,1,clip)
            L.line(P(sm([(12.6,145),(16.8,139),(23.5,136.9),(30.2,138.5),(35.4,144)],8)),1.35,(56,30,20)); L.line(P(sm([(16.5,147.8),(23,148.8),(30,147.4)],8)),.55,(110,58,36),0,.8)
        elif mode=='blink': L.line(P(sm([(12.8,144),(18,146.8),(24,147.6),(30,146.4),(35,143.6)],8)),1.5,(56,30,20)); L.line(P(sm([(14,139),(23,136.6),(33,139)],8)),.6,line,0,.6)
        else: L.line(P(sm([(12.8,146.4),(17.5,142.2),(24,140.4),(30,142),(35,146)],8)),1.7,(56,30,20)); L.line(P(sm([(15,149.5),(24,151),(33,148.6)],8)),.7,line,0,.7)
        L.line(P(sm([(14,151),(21,153.6),(29,153),(36,148.6)],8)),.75,line,0,.85)                                     # bag under the eye
        for p in ([(37,143.5),(45,140),(56,136)],[(37.5,146),(47,146.5),(60,145)],[(36,150),(45,153),(54,159)],[(33,154),(40,160),(43,168)],[(27,157),(34,163),(38,172),(37,178)]): L.line(P(sm(p,8)),.7,line,0,.75)
        L.line(P(sm([(20.5,163),(25,170),(29,177)],8)),.95,line,.15,.85); L.line(P(sm([(6.5,121),(7.4,128),(6.2,134)],6)),.7,line,.2,.6)
        L.disc((s*43,164),12,(206,104,64),5,.42)
    L.disc((0,161.5),12.5,(196,88,58),3,.85,None,12.5); L.disc((0,163.5),18.5,(192,86,56),3,.6,None,7); L.disc((-3,157),3.6,(216,122,86),1.6,.6)
    for s in (1,-1): L.disc((s*7.5,172),3.6,(104,44,28),.8,.7,None,1.4)
    L.poly([(-24,174),(24,174),(30,186),(18,197),(-18,197),(-30,186)],(222,162,108),2.5,.6)                              # pale skin round the mouth
    M=[(-26,177.4),(-17,179.6),(0,180.8),(17,179.6),(26,177)] if mode!='happy' else [(-28,174.6),(-18,180.4),(0,183),(18,180.4),(28,174.2)]
    L.line(sm(M,8),1.15,(92,42,28)); L.line(sm([(-10,186.5),(0,187.4),(10,186.5)],6),1.3,(170,100,62),.7,.7)
    return np.asarray(L.im,np.float32),np.asarray(L.a,np.float32)/255
def face(P,n,L,draw):
    x,y,z=P.T; c=np.tile(np.array(C['skin'],float)*1.08,(len(P),1)); c*=(1-.30*ss(118,108,z))[:,None]; u=np.clip((fu(x,y)-GP.U0)*GP.K-.5,0,L[1].shape[1]-2); v=np.clip((z-GP.V0)*GP.K-.5,0,L[1].shape[0]-2); a,b=u.astype(int),v.astype(int); al=L[1][b,a][:,None]; return finish(c*(1-al)+L[0][b,a]*al,P,n,draw,.45*(1-np.clip(al[:,0]*4,0,1)))
