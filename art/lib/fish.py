"""Fish workshop: every catch is built from the same hand tools (faceted body with a real gill cover, jaws that open, eyeballs with
lids, fins with folded rays) and then painted texel by texel in its own colours. Everything is modelled at length 1, nose at y = 0,
tail towards +y, z up; the game scales it to the size of the catch. No Blender needed here, see build_fish.py for the export."""
import math
import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator as Pchip, CubicSpline
from scipy.ndimage import distance_transform_edt
ANG=np.radians([0,26,50,71,90,118,148,180]); MID=4          # the eight strakes of one side: back ridge .. mouth and lateral line .. keel
CELL=(1024,512); SS=2
# ---------------------------------------------------------------- small maths
def rgb(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],float) if isinstance(h,str) else np.asarray(h,float)
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a+1e-12),0,1); return t*t*(3-2*t)
def mix(a,b,t): t=np.asarray(t,float)[...,None]; return rgb(a)*(1-t)+rgb(b)*t
def unit(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-12)
def hsh(i,j,k=0): q=np.sin(np.asarray(i)*127.1+np.asarray(j)*311.7+k*74.7)*43758.5453; return q-np.floor(q)
def vn(x,y,k=0):
    x=np.asarray(x,float); y=np.asarray(y,float); i,j=np.floor(x),np.floor(y); a,b=x-i,y-j; a=a*a*(3-2*a); b=b*b*(3-2*b)
    return (hsh(i,j,k)*(1-a)+hsh(i+1,j,k)*a)*(1-b)+(hsh(i,j+1,k)*(1-a)+hsh(i+1,j+1,k)*a)*b
def resample(P,n):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,d[-1],n); return np.stack([np.interp(t,d,P[:,i]) for i in range(P.shape[1])],1)
# ---------------------------------------------------------------- the model
class Fish:
    def __init__(s,name): s.name=name; s.V=[]; s.rig=[]; s.ix={}; s.F=[]; s.paint={}; s.dens={}
    def vert(s,p,g,rig):
        k=(g,)+tuple(round(float(c),5) for c in p)
        if k not in s.ix: s.ix[k]=len(s.V); s.V.append(tuple(float(c) for c in p)); s.rig.append(tuple(rig))
        return s.ix[k]
    def patch(s,P,F,Q,A,part,out,chart=None,g=None,sm=.3,rig=None,mirror=True,dup=False,mat='fish'):
        """P corners, F faces, Q flat lay-out for the painter, A three painter's coordinates per corner; out(c) says which way a face looks"""
        P=np.asarray(P,float); Q=np.asarray(Q,float); A=np.asarray(A,float); g=g or part; chart=chart or part; rig=np.zeros((len(P),3)) if rig is None else np.asarray(rig,float)
        for f in F:
            f=[i for j,i in enumerate(f) if np.linalg.norm(P[i]-P[f[j-1]])>1e-6]
            if len(f)<3: continue
            p=P[f]; n=np.zeros(3)
            for i in range(len(f)): n+=np.cross(p[i],p[(i+1)%len(f)])
            if np.linalg.norm(n)<1e-11: continue
            if np.dot(n,out(p.mean(0)))<0: f=f[::-1]; n=-n
            n=unit(n); s.F.append(dict(v=[s.vert(P[i],g,rig[i]) for i in f],q=Q[f],a=A[f],n=n,part=part,chart=chart,sm=sm,mat=mat,dup=dup))
            if mirror:
                h=f[::-1]; M=np.array([-1,1,1]); s.F.append(dict(v=[s.vert(P[i]*M,g,rig[i]*M) for i in h],q=Q[h],a=A[h],n=n*M,part=part,chart=chart,sm=sm,mat=mat,dup=True))
    # ---- body
    def body(s,keys,rings,mouth,gill,e=(.92,.92),sm=.32,lip=.007,over=.030):
        """keys (y, back, keel, mouth/lateral line, half width); mouth (corner y, opening, lower jaw length); gill (edge y, bulge, plate height)"""
        K=np.asarray(keys,float); s.top,s.bot,s.mid,s.wid=[Pchip(K[:,0],K[:,i]) for i in (1,2,3,4)]; s.e=e; s.y0=K[0,0]; s.ym,s.gap,s.kl=mouth; s.yg,s.gb,s.gk=gill; s.yend=K[-1,0]; s.over=over
        def ring(y,rows,plate=True,shift=0.):
            t,b,m,w=float(s.top(y)),float(s.bot(y)),float(s.mid(y)),float(s.wid(y)); fr=max(0,(s.ym-y)/max(1e-6,s.ym-s.y0)); ml=m-s.gap*fr; b=min(b,ml-.10*w-.004) if fr>0 else b; full=[]
            for k in range(8):
                a=ANG[k]; sn=math.sin(a); up=k<=MID and rows[0]==0; x=w*max(0,sn)**(e[0] if k<=MID else e[1]); base=m if up else ml; z=base+((t-base) if k<=MID else (b-base)*-1)*math.cos(a)
                q=s.gb*max(0,sn)**1.3*math.exp(-((y-s.yg)/.055)**2)+s.over*max(0,sn)**1.6*ss(s.yend-.05,s.yend,y); r=s.gk*ss(s.yg-.13,s.yg,y)*max(0,sn)**.7 if plate and y<=s.yg+1e-6 else 0
                full.append((x+r,(y if up or fr==0 else s.ym-(s.ym-y)*s.kl)+q-(0 if plate or not (s.gb or s.gk) else .010*max(0,sn)),z+(r*.35*(1 if k<=MID else -1))))
            full=np.array(full); arc=np.zeros(8)
            for k in range(MID-1,-1,-1): arc[k]=arc[k+1]+np.linalg.norm((full[k]-full[k+1])[[0,2]])
            for k in range(MID+1,8): arc[k]=arc[k-1]-np.linalg.norm((full[k]-full[k-1])[[0,2]])
            S=np.where(np.arange(8)<=MID,arc/max(arc[0],1e-6),arc/max(-arc[7],1e-6)); sel=list(rows); lo=np.array([0,0 if rows[0]==0 else fr,0])
            return full[sel],np.stack([full[sel][:,1]+shift,arc[sel]],1),np.stack([S[sel],arc[sel],full[sel][:,1]*0+y],1),np.repeat([lo if fr>0 and rows[0]!=0 else np.zeros(3)],len(sel),0)
        def skin(R):
            for a,b in zip(R,R[1:]):
                n=len(a[0]); P=np.r_[a[0],b[0]]; s.patch(P,[(i,i+1,n+i+1,n+i) for i in range(n-1)],np.r_[a[1],b[1]],np.r_[a[2],b[2]],'body',lambda c:np.array([c[0]+1e-4,0,c[2]-float(s.mid(np.clip(c[1],s.y0,s.yend)))-(.3*s.gap if c[1]<s.ym and c[2]<float(s.mid(max(s.y0,c[1]))) else 0)]),sm=sm,rig=np.r_[a[3],b[3]])
        up,lo,full=range(0,MID+1),range(MID,8),range(8); ys=sorted(rings); fr=[y for y in ys if y<s.ym-1e-6]; bk=[y for y in ys if y>=s.ym-1e-6]
        if fr and s.ym>s.y0:
            U=[ring(y,up) for y in fr+[s.ym]]; D=[ring(y,lo) for y in fr+[s.ym]]; skin(U); skin(D)
            for R,part,sg in ((U,0,1),(D,1,-1)):   # blunt front, palate and floor of the mouth, lips
                P,Q,A,G=R[0]; A=A*1.; A[:,0]=A[:,0]*.15+.85 if sg>0 else A[:,0]; c=P.mean(0)*[0,1,1]+[0,-.35*P[:,0].max(),0]; n=len(P); g_=-1 if sg>0 else 0; c2=np.array([0,c[1],P[g_][2]]); h=(P[:,2]-c[2])*sg; j=int(np.flatnonzero(h>=0)[g_]); near=lambda i:i>=j if sg>0 else i<j; s.patch(np.r_[P,[c,c2]],[(i,i+1,n+1 if near(i) else n) for i in range(n-1)]+[(j,n,n+1)],np.r_[Q,[Q.mean(0)-[.012,0],Q[g_]-[.014,0]]],np.r_[A,[A.mean(0),A[g_]]],'body',lambda q:np.array([0,-1,0]),sm=sm,rig=np.r_[G,[G[0],G[0]]])
                E=np.array([r[0][-1 if part==0 else 0] for r in R]); g=np.array([r[3][0] for r in R]); m=E*[0,1,1]; N=len(E); s.patch(np.r_[E,m],[(i,i+1,N+i+1,N+i) for i in range(N-1)]+([(0,N,N)] if 0 else []),np.r_[E[:,:2],m[:,:2]]*.25,np.zeros((2*N,3)),'gums',lambda q,sg=sg:np.array([0,0,-sg]),sm=0,rig=np.r_[g,g])
                f=np.array([[0,E[0][1]-.35*E[0][0],E[0][2]]]); path=np.r_[f,E]; path[:,2]+=sg*lip*.55; path[-1,2]-=sg*lip*.5; rr=lip*np.r_[1.1,np.linspace(1.08,.55,len(E))]; s.tube(path,rr,5,'lips',mirror=True,rig=np.r_[[g[0]],g],half=True)
        R=[ring(y,full) for y in bk if y<s.yg-1e-6]+[ring(s.yg,full)]; skin(R); B=[ring(s.yg,full,False,.014)]+[ring(y,full,True,.014) for y in bk if y>s.yg+1e-6]
        a,b=R[-1],B[0]; s.patch(np.r_[a[0],b[0]],[(i,i+1,8+i+1,8+i) for i in range(7)],np.r_[a[1],b[1]],np.r_[a[2],b[2]],'body',lambda c:np.array([.3*c[0],1,0]),g='slit',sm=0); skin(B)
        P,Q,A,G=B[-1]; c=P.mean(0)*[0,1,1]; s.patch(np.r_[P,[c]],[(i,i+1,8) for i in range(7)],np.r_[Q,[Q.mean(0)+[.01,0]]],np.r_[A,[A.mean(0)]],'body',lambda q:np.array([0,1,0]),sm=0)
    def side(s,y,z):
        """half width of the body at a point of the side view"""
        t,b,m,w=float(s.top(y)),float(s.bot(y)),float(s.mid(y)),float(s.wid(y)); c=(z-m)/(t-m) if z>m else (z-m)/(b-m); c=min(.999,abs(c)); return w*math.sqrt(1-c*c)**(s.e[0] if z>m else s.e[1])
    def unroll(s,y,z):
        y=min(max(y,s.y0),s.yend); m=float(s.mid(y)); e=float(s.top(y)) if z>m else float(s.bot(y)); c=min(1,abs((z-m)/(e-m+1e-9))); k=math.asin(c)/(math.pi/2); return (k if z>m else -k),(k if z>m else -k)*abs(e-m)*1.25,y
    def normal(s,y,z): d=.004; dy=(s.side(y+d,z)-s.side(y-d,z))/(2*d); dz=(s.side(y,z+d)-s.side(y,z-d))/(2*d); return unit([1,-dy,-dz])
    # ---- eyes: a flattened ball in a raised socket; lids give every species its character
    def eye(s,y,z,r,lid=.25,tilt=0.,low=0.,bulge=.62,out=.45,at=None,n=12,socket=1.,sink=.16):
        if at is None: N=s.normal(y,z); o=unit(N+np.array([out,0,0])); c=np.array([s.side(y,z),y,z])-o*r*sink; mir=True
        else: c,o=np.asarray(at[0],float),unit(at[1]); mir=at[2]
        ref=np.array([0,-1,0.]) if at is None or len(at)<4 else np.asarray(at[3],float); f=unit(ref-o*np.dot(ref,o)); u=np.cross(f,o); u=u if (u[2]>0 or (at is not None and len(at)>3)) else -u; ct,st=math.cos(tilt),math.sin(tilt); lf,lu=f*ct+u*st,u*ct-f*st
        def at_(a,b,h): return c+r*(f*a+u*b+o*h*bulge)
        P=[at_(0,0,1)]; Q=[(0,0)]
        for p in (24,50,76,100):
            for i in range(n): q=2*math.pi*(i+.5)/n; sp=math.sin(math.radians(p)); P.append(at_(sp*math.cos(q),sp*math.sin(q),math.cos(math.radians(p)))); Q.append((math.radians(p)/1.45*math.cos(q),math.radians(p)/1.45*math.sin(q)))
        F=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+k*n+i,1+k*n+(i+1)%n,1+(k+1)*n+(i+1)%n,1+(k+1)*n+i) for k in range(3) for i in range(n)]; Q=np.array(Q); s.patch(P,F,Q*r,np.c_[Q,np.zeros(len(Q))],'eye',lambda q:q-(c-o*r*.4),sm=1,mirror=mir,mat='eye'); s.dens['eye']=2.6
        sk=lambda P:(np.array([(p[1],p[2]) for p in P])*.9,np.array([s.unroll(p[1],p[2]) for p in P]) if at is None else np.array([(.55,0,p[1]) for p in P]))
        if socket:
            C=[]
            for rad,h in ((1.50*socket,-.60),(1.20,.12),(.97,.10)):
                for i in range(n): q=2*math.pi*(i+.5)/n; C.append(at_(rad*math.cos(q),rad*math.sin(q),h))
            q,a=sk(C); s.patch(C,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(2) for i in range(n)],q,a,'lid',lambda q:(q-c)*.4+o*r,g='sock',sm=.25,mirror=mir)
        for amt,sg,nm in ((lid,1,'lidU'),(low,-1,'lidD')):
            if amt<=0: continue
            m=7; e_=22+amt*78; ph=np.radians([-30,e_*.45,e_,e_+3]); rad=[1.20,1.24,1.22,1.0]; C=[]
            for j,(p,rr) in enumerate(zip(ph,rad)):
                for i in range(m+1): a=math.pi*(-.02+1.04*i/m); C.append(c+r*rr*(lf*math.cos(a)+math.sin(a)*(lu*sg*math.cos(p)+o*bulge*1.10*math.sin(p))))
            q,a=sk(C); s.patch(C,[(k*(m+1)+i,k*(m+1)+i+1,(k+1)*(m+1)+i+1,(k+1)*(m+1)+i) for k in range(3) for i in range(m)],q,a,'lid',lambda q:(q-c)+lu*sg*r*.2,g=nm,sm=.3,mirror=mir)
    # ---- fins: rays stand out as ridges, the skin between them folds in and is cut out a little at the edge
    def fin(s,root,tip,part='fin',chart=None,thick=.008,seg=3,dip=.10,bow=(0,0),place=None,mirror=False,rig=None,sm=.05,fold=.25):
        root,tip=np.asarray(root,float),np.asarray(tip,float); n=len(root); cols=[]
        for i in range(n):
            cols.append((root[i],tip[i],1. if 0<i<n-1 else .12,float(i)))
            if i<n-1: a,b=(root[i]+root[i+1])/2,(tip[i]+tip[i+1])/2; cols.append((a,b+(a-b)*dip,fold,i+.5))
        place=place or (lambda q,h:np.array([h,q[0],q[1]])); bow=np.asarray(bow,float); m=len(cols); us=np.linspace(0,1,seg+1); q2=[]; A=[]; H=[]
        for u in us:
            for a,b,t,r in cols: q2.append(a+(b-a)*u+bow*4*u*(1-u)); A.append((u,r/(n-1),r)); H.append(thick*(1-.96*u)*t)
        F=[(k*m+i,k*m+i+1,(k+1)*m+i+1,(k+1)*m+i) for k in range(seg) for i in range(m-1)]; chart=chart or part; cen=[place(q,0) for q in q2]
        for sg in (1,-1):
            P=np.array([place(q,h*sg) for q,h in zip(q2,H)]); d=np.array([place(q,.01*sg) for q in q2])-np.array(cen); nn=d.mean(0); s.patch(P,F,q2,A,part,lambda c,nn=nn:nn,chart=chart,g=chart+str(sg)+str(len(s.F)),sm=sm,mirror=mirror,dup=sg<0,rig=None if rig is None else np.array([rig(a) for a in A]))
    def crest(s,y0,y1,shape,n,part='fin',chart='dorsal',low=False,sink=.012,**k):
        """fin on the back (or keel): shape = (place along the base 0..1, height, sweep back)"""
        S=np.asarray(shape,float); yy=np.linspace(y0,y1,n); t=np.linspace(0,1,n); h=np.interp(t,S[:,0],S[:,1]); w=np.interp(t,S[:,0],S[:,2]); e=s.bot if low else s.top; sg=-1 if low else 1
        s.fin([(y,float(e(y))-sg*sink) for y in yy],[(y+b,float(e(min(y,s.yend)))+sg*a) for y,a,b in zip(yy,h,w)],part,chart,**k)
    def tail(s,outline,n,y=None,h=None,part='tail',**k):
        y=y or s.yend; h=h or .8*(float(s.top(y))-float(s.bot(y)))/2; m=(float(s.top(y))+float(s.bot(y)))/2; z=np.linspace(1,-1,n); s.fin([(y-.012+.02*(1-abs(q))*0,m+h*q) for q in z],resample(outline,n),part,part,**k)
    def pair(s,y,z,shape,n,base=.05,out=.7,down=.3,cup=.4,part='pec',chart=None,inset=.006,tilt=0.,flap=1.,**k):
        """paired fin: drawn flat as (reach backwards, height), then turned out from the flank"""
        x=s.side(y,z)-inset; d=unit([out,1,-down]); b=unit(np.array([.10,tilt,1.])-d*np.dot([.10,tilt,1.],d)); nn=unit(np.cross(d,b)); nn=nn if nn[0]>0 else -nn; root=[(0,q) for q in np.linspace(base/2,-base/2,n)]; tip=resample(shape,n); R=max(np.linalg.norm(tip,axis=1))
        s.fin(root,tip,part,chart or part,place=lambda q,h:np.array([x,y,z])+d*q[0]+b*q[1]+nn*(h-cup*q[0]**2/R*.5),mirror=True,rig=lambda a:(flap*a[0]*R,0,0),**k)
    # ---- bits and pieces
    def tube(s,pts,r,n=6,part='tube',mirror=False,rig=None,half=False,chart=None,sm=.4,mat='fish',flat=1.,ref=(0,0,1)):
        pts=np.asarray(pts,float); r=np.broadcast_to(r,(len(pts),)); P=[]; Q=[]; A=[]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; W=max(r)*4; prev=None
        for i,p in enumerate(pts):
            d=unit(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]); d=unit([1,0,0]) if half and i==0 else d; a=(np.cross(d,[0,0,1]) if ref==(0,0,1) else np.asarray(ref,float)-d*np.dot(ref,d)) if prev is None else prev-d*np.dot(prev,d); a=unit(a) if np.linalg.norm(a)>.05 else unit(np.cross(d,[0,1,0])); prev=a; b=np.cross(d,a)
            for k in range(n+1): t=2*math.pi*k/n; P.append(p+(a*math.cos(t)*flat+b*math.sin(t))*r[i]); Q.append((L[i],W*k/n)); A.append((L[i]/L[-1],k/n,p[1]))
        m=n+1; F=[(i*m+k,i*m+k+1,(i+1)*m+k+1,(i+1)*m+k) for i in range(len(pts)-1) for k in range(n)]; cen=lambda c:c-pts[np.argmin(np.linalg.norm(pts-c,axis=1))]
        def out(c):
            i=int(np.clip(np.argmin(np.linalg.norm((pts[1:]+pts[:-1])/2-c,axis=1)),0,len(pts)-2)); a,b=pts[i],pts[i+1]; t=np.clip(np.dot(c-a,b-a)/(np.dot(b-a,b-a)+1e-12),0,1); return c-(a+(b-a)*t)
        g=None if rig is None else np.repeat(np.asarray(rig,float),m,0); s.patch(P,F,Q,A,part,out,chart=chart,g=part+str(len(s.F)),sm=sm,mirror=mirror,rig=g,mat=mat)
        for i,sg in ((0,-1),(len(pts)-1,1)):
            if half and i==0: continue
            q=pts[i]+unit(pts[i]-pts[i-sg])*r[i]*.6; s.patch(np.r_[P[i*m:i*m+m],[q]],[(k,k+1,m) for k in range(n)],np.r_[Q[i*m:i*m+m],[np.array(Q[i*m:i*m+m]).mean(0)+[sg*r[i],0]]],np.r_[A[i*m:i*m+m],[A[i*m]]],part,lambda c,i=i:c-pts[i]+unit(pts[i]-pts[i-sg])*r[i]*.2,chart=chart,g=part+'c'+str(len(s.F)),sm=sm*.5,mirror=mirror,rig=None if g is None else np.r_[g[i*m:i*m+m],[g[i*m]]],mat=mat)
    def cone(s,p,d,r,h,n=4,part='spike',mirror=True,sm=.1,rig=None,mat='fish',turn=0.):
        p=np.asarray(p,float); d=unit(d); a=unit(np.cross(d,[0,0,1]) if abs(d[2])<.9 else np.cross(d,[0,1,0])); b=np.cross(d,a); P=[p+(a*math.cos(t)+b*math.sin(t))*r for t in np.arange(n)*2*math.pi/n+turn]+[p+d*h]; Q=[(.5*r*math.cos(t),.5*r*math.sin(t)) for t in np.arange(n)*2*math.pi/n]+[(0,0)]
        s.patch(P,[(i,(i+1)%n,n) for i in range(n)],np.array(Q),[(0,0,p[1])]*n+[(1,0,p[1])],part,lambda c:c-p,g=part+str(len(s.F)),sm=sm,mirror=mirror,rig=None if rig is None else [rig]*(n+1),mat=mat)
    def ball(s,c,r,n=8,part='ball',mirror=False,mat='fish',sq=(1,1,1),sm=.5,rows=4,chart=None):
        c=np.asarray(c,float); P=[]; Q=[]
        for i in range(rows+1):
            for k in range(n+1): a=math.pi*i/rows; t=2*math.pi*k/n; P.append(c+np.array([math.sin(a)*math.cos(t),math.sin(a)*math.sin(t),math.cos(a)])*r*sq); Q.append((r*3*k/n,r*2*i/rows))
        m=n+1; s.patch(P,[(i*m+k,i*m+k+1,(i+1)*m+k+1,(i+1)*m+k) for i in range(rows) for k in range(n)],Q,[(q[0],q[1],c[1]) for q in Q],part,lambda q:q-c,chart=chart,g=part+str(len(s.F)),sm=sm,mirror=mirror,mat=mat)
    def grip(s,mouth=None,keel=None,root=None):
        """what the game has to know to hook and hold it: mouth (y, z), height of the keel along the body, root of the tail (y, z, r)"""
        q=[min(max(y,s.y0),s.yend) for y in np.linspace(0,1,21)] if hasattr(s,'yend') else []; e=getattr(s,'yend',0)-.03
        return dict(mouth=mouth or [s.ym*.35,float(s.mid(s.y0))],keel=keel or [float(s.bot(y)) for y in q],root=root or [e,(float(s.top(e))+float(s.bot(e)))/2,(float(s.top(e))-float(s.bot(e)))/2])
    # ---------------------------------------------------------------- painting
    def lay(s,dens=None):
        """find room for every flat piece on the fish's own palette; dens: no more texels per body length than this"""
        B={}
        for f in s.F:
            q=f['q']; b=B.setdefault(f['chart'],[1e9,1e9,-1e9,-1e9]); b[0]=min(b[0],q[:,0].min()); b[1]=min(b[1],q[:,1].min()); b[2]=max(b[2],q[:,0].max()); b[3]=max(b[3],q[:,1].max())
        pad=5; W,H=CELL
        def fit(k):
            I=sorted(((max(2,(b[3]-b[1])*k*s.dens.get(c,1)),max(2,(b[2]-b[0])*k*s.dens.get(c,1)),c) for c,b in B.items()),reverse=True); free=[(0,0,W,H)]; pos={}
            for h,w,c in I:
                best=None
                for x,y,fw,fh in free:
                    for rot in (0,1):
                        a,b=(w,h) if not rot else (h,w)
                        if a+2*pad<=fw and b+2*pad<=fh:
                            sc=min(fw-a,fh-b)
                            if best is None or sc<best[0]: best=(sc,x,y,a+2*pad,b+2*pad,rot)
                if best is None: return None
                _,x,y,a,b,rot=best; pos[c]=(x+pad,y+pad,rot); nf=[]
                for fx,fy,fw,fh in free:
                    if x>=fx+fw or x+a<=fx or y>=fy+fh or y+b<=fy: nf.append((fx,fy,fw,fh)); continue
                    if x>fx: nf.append((fx,fy,x-fx,fh))
                    if x+a<fx+fw: nf.append((x+a,fy,fx+fw-x-a,fh))
                    if y>fy: nf.append((fx,fy,fw,y-fy))
                    if y+b<fy+fh: nf.append((fx,y+b,fw,fy+fh-y-b))
                free=[r for i,r in enumerate(nf) if not any(i!=j and r[0]>=o[0] and r[1]>=o[1] and r[0]+r[2]<=o[0]+o[2] and r[1]+r[3]<=o[1]+o[3] and (r!=o or i>j) for j,o in enumerate(nf))]
            return pos
        lo,hi=50.,4000.
        for _ in range(18):
            m=(lo+hi)/2; lo,hi=(m,hi) if fit(m) else (lo,m)
        s.k=lo=min(lo,dens or lo); s.pos=fit(lo); s.box=B; s.rect={c:(int(x-pad),int(y-pad),*[math.ceil(q)+2*pad+1 for q in ((h,w) if rot else (w,h))]) for c,(x,y,rot) in s.pos.items() for w,h in [[max(2,(B[c][2+i]-B[c][i])*lo*s.dens.get(c,1)) for i in (0,1)]]}
        for f in s.F:
            b=B[f['chart']]; k=lo*s.dens.get(f['chart'],1); x,y,rot=s.pos[f['chart']]; q=(f['q']-[b[0],b[1]])*k; q[:,1]=(b[3]-b[1])*k-q[:,1]; f['p']=np.c_[x+(q[:,1] if rot else q[:,0]),y+(q[:,0] if rot else q[:,1])]
    def bake(s,dens=None):
        s.lay(dens); W,H=CELL[0]*SS,CELL[1]*SS; X=np.zeros((H,W,10),np.float32); ID=np.full((H,W),-1,np.int32); V=np.asarray(s.V)
        for n,f in enumerate(s.F):
            if f['dup']: continue
            p=f['p']*SS; P=V[f['v']]; at=np.c_[P,f['a'],np.repeat([f['n']],len(p),0),np.full(len(p),hsh(n,3.7))]
            for i in range(1,len(p)-1):
                t=p[[0,i,i+1]]; a=at[[0,i,i+1]]; x0,y0=np.floor(t.min(0)-1).astype(int); x1,y1=np.ceil(t.max(0)+1).astype(int); x0,y0=max(0,x0),max(0,y0); x1,y1=min(W,x1),min(H,y1); d=(t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(t[1,1]-t[0,1])
                if abs(d)<1e-9 or x1<=x0 or y1<=y0: continue
                yy,xx=np.mgrid[y0:y1,x0:x1]; xx=xx+.5; yy=yy+.5; w1=((xx-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(yy-t[0,1]))/d; w2=((t[1,0]-t[0,0])*(yy-t[0,1])-(xx-t[0,0])*(t[1,1]-t[0,1]))/d; w0=1-w1-w2; e=1e-4; m=(w0>=-e)&(w1>=-e)&(w2>=-e)
                if m.any(): X[y0:y1,x0:x1][m]=(w0[...,None]*a[0]+w1[...,None]*a[1]+w2[...,None]*a[2])[m]; ID[y0:y1,x0:x1][m]=n
        im=np.zeros((H,W,3),np.float32); parts=sorted({f['part'] for f in s.F}); pid=np.array([parts.index(f['part']) for f in s.F]); hit=ID>=0
        for i,pt in enumerate(parts):
            m=hit&(pid[np.clip(ID,0,None)]==i)
            if m.any(): im[m]=np.clip(s.paint[pt](View(X[m])),0,255)
        idx=distance_transform_edt(~hit,return_distances=False,return_indices=True); im=im[idx[0],idx[1]]
        return im.reshape(H//SS,SS,W//SS,SS,3).mean((1,3))
def mosaic(R,W):
    """lay the pieces of all fish out on one sheet of width W, biggest first, along the lowest edge that is left; R (w, h) → places, height"""
    sky=[(0,0,W)]; pos=[None]*len(R)
    for i in sorted(range(len(R)),key=lambda i:(-max(R[i]),-min(R[i]))):
        best=None
        for rot in (0,1):
            w,h=R[i][::-1] if rot else R[i]
            for a,(x,_,_) in enumerate(sky):
                if x+w>W: break
                y=0; waste=0; b=a
                while b<len(sky) and sky[b][0]<x+w: y=max(y,sky[b][1]); b+=1
                for q in sky[a:b]: waste+=(y-q[1])*(min(x+w,q[0]+q[2])-q[0])
                k=(y+h+waste/w*1.5,y)
                if best is None or k<best[0]: best=(k,x,y,w,h,rot)
        _,x,y,w,h,rot=best; pos[i]=(x,y,rot); new=[]
        for a,b,c in sky:
            if a<x: new.append((a,b,min(c,x-a)))
            if a+c>x+w: new.append((max(a,x+w),b,a+c-max(a,x+w)))
        new=sorted(new+[(x,y+h,w)]); sky=[]
        for q in new:
            if sky and sky[-1][1]==q[1]: sky[-1]=(sky[-1][0],q[1],sky[-1][2]+q[2])
            else: sky.append(q)
    return pos,max(b for _,b,_ in sky)
class View:
    """what the brush sees: place in space, painter's coordinates, the way the plane faces"""
    def __init__(s,X): s.x,s.y,s.z,s.a,s.b,s.c,s.nx,s.ny,s.nz,s.h=[X[:,i].astype(float) for i in range(10)]
# ---------------------------------------------------------------- brushes
def planes(c,D,amt=1.): return c*(1+amt*(.085*np.maximum(D.nz,-.25)+.05*(D.h-.5)-.03*D.ny))[:,None]           # every facet gets its own tone
def strokes(c,D,amt=1.,k=1): return c*(1+amt*(.07*(vn(D.y*26,D.b*110,k)-.5)+.06*(vn(D.y*9,D.b*34,k+5)-.5)))[:,None]
def layers(D,bands,wob=.05,k=2):
    """colours from the keel (-1) to the back (1): [colour, (edge, softness, colour) ...] with a hand-drawn edge"""
    s=D.a+wob*2*(vn(D.y*11,D.b*13,k)-.5)+wob*(vn(D.y*37,D.b*30,k+1)-.5); c=np.repeat(rgb(bands[0])[None],len(D.y),0)
    for e,w,col in bands[1:]: c=mix(c,col,ss(e-w,e+w,s))
    return c
def scales(c,D,size,mask,rim=.30,var=.10,light=.16):
    """rows of overlapping scales, the round edge towards the tail"""
    X,Y=D.y/size,D.b/size; j0=np.floor(X/.52); done=np.zeros(len(X),bool); e=np.zeros(len(X)); h=np.zeros(len(X)); u=np.zeros(len(X)); R=.60
    for dj in (-2,-1,0,1):
        j=j0+dj; o=.5*(np.abs(j)%2); i=np.round(Y-o); d=np.hypot((X-j*.52)*.92,Y-(i+o)); m=(d<R)&~done; e[m]=(R-d)[m]; h[m]=hsh(i,j,4)[m]; u[m]=(X-j*.52)[m]; done|=m
    k=mask*done; c=c*(1+k*var*(h-.5)*2)[:,None]; c=mix(c,c*0+255*np.array([1,.97,.88]),k*light*ss(.26,.10,e)*ss(.05,.10,e)*ss(-.1,.35,u)); return c*(1-k*rim*ss(.075,.02,e)*ss(-.35,.25,u))[:,None]
def line(d,w,soft=.0012): return 1-ss(w/2-soft,w/2+soft,np.abs(d))
def dot(D,y,z,r,soft=.0015,sq=1.): return 1-ss(r-soft,r+soft,np.hypot((D.y-y),(D.z-z)*sq))
def blobs(D,cell,r,k=0,use='b',jit=.7,p=1.):
    """scattered round spots; returns the distance inside each spot (positive = in it)"""
    X,Y=D.y/cell,(D.b if use=='b' else D.z)/cell; best=np.full(len(X),-9.); i0,j0=np.floor(X),np.floor(Y)
    for a in (-1,0,1):
        for b in (-1,0,1):
            i,j=i0+a,j0+b; cx=i+.5+jit*(hsh(i,j,k)-.5); cy=j+.5+jit*(hsh(i,j,k+1)-.5); rr=(r[0]+(r[1]-r[0])*hsh(i,j,k+2))*(hsh(i,j,k+3)<p); d=(rr-np.hypot(X-cx,(Y-cy)*1.12)-.05*(vn(X*3.1,Y*3.1,k)-.5))*cell; best=np.maximum(best,np.where(rr>0,d,-9))
    return best
def iris(col,rim='#2a2430',pupil=.56,white=None,glint=1.,shape=1.):
    """gold or coloured ring round a deep pupil, with a window of sky in it"""
    def f(D):
        q=np.hypot(D.a,D.b); t=np.arctan2(D.b,D.a); c=mix(shade(col,-.34),shade(col,.22),ss(.55,-.75,D.b)); c=mix(c,shade(col,.42),.55*ss(.10,.0,np.abs(q-(pupil+.10)))); c=c*(1+.10*(vn(t*5,q*3)-.5))[:,None]
        if white: c=mix(c,white,ss(.80,.84,q))
        c=mix(c,rim,ss(.93,.97,q)); c=mix(c,'#15131c',1-ss(pupil-.02,pupil+.02,np.hypot(D.a*shape,D.b))); c=mix(c,'#31425a',.7*ss(.02,-.45,D.b)*(1-ss(pupil-.16,pupil-.06,q))); c=mix(c,shade(col,-.55),.55*ss(.45,.95,D.b))
        c=mix(c,'#fffdf4',glint*(1-ss(.185,.215,np.hypot(D.a-.20,D.b-.27)))); return mix(c,'#fffdf4',.85*glint*(1-ss(.075,.10,np.hypot(D.a+.24,D.b+.20))))
    return f
def bend(P,n):
    """n points along a soft curve through P"""
    P=np.asarray(P,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.5)]; c=CubicSpline(t,P,bc_type='natural'); return resample(c(np.linspace(0,t[-1],90)),n)
def shade(h,k): return mix(h,'#fff1d6' if k>0 else '#1b1a3a',np.array(abs(k)))
def finpaint(root,tip,ray=None,rim=None,rimw=.06,mark=None,rayw=.13,mid=None):
    def f(D):
        u=D.a+.05*(vn(D.c*2.3,D.a*4,7)-.5); c=mix(root,tip,ss(.05,.95,u)) if mid is None else mix(mix(root,mid,ss(.0,.55,u)),tip,ss(.45,1,u)); r=np.abs(D.c-np.round(D.c)); c=mix(c,ray or shade(root,-.35),.75*(1-ss(rayw*(1-.65*D.a)-.03,rayw*(1-.65*D.a)+.03,r))*(1-.5*D.a)); c=c*(1+.07*(vn(D.c*6,D.a*3,3)-.5))[:,None]
        if mark: c=mark(c,D)
        if rim: c=mix(c,rim,ss(1-rimw-.012,1-rimw+.012,D.a+.02*(vn(D.c*3,1,9)-.5)))
        return planes(c,D,.7)
    return f
def flat(col,amt=1.): return lambda D:planes(np.repeat(rgb(col)[None],len(D.y),0),D,amt)
