"""Merges the planes painted in the concept drawing (carried to texture space by tools/reference.cjs) into the painted sheets.
Texels the drawing does not show keep the paint made by the scripts; the change-over is feathered."""
import os, sys
import numpy as np
from PIL import Image
def box(a,r):
    if r<1: return a
    for ax in (0,1):
        p=[(0,0)]*a.ndim; p[ax]=(r+1,r); c=np.cumsum(np.pad(a,p,mode='edge'),axis=ax,dtype=np.float64); n=a.shape[ax]; a=((np.take(c,range(2*r+1,2*r+1+n),axis=ax)-np.take(c,range(0,n),axis=ax))/(2*r+1)).astype(np.float32)
    return a
def blur(a,r): return box(box(a,r),r)
def fill(rgb,w,steps=(1,2,4,8,16,32,64,128)):
    """close holes by widening averages of what is known"""
    out=rgb.copy(); known=w>0
    for r in steps:
        if known.all(): break
        ww=blur(known.astype(np.float32),r); cc=blur(out*known[...,None],r); ok=(~known)&(ww>.02); out[ok]=cc[ok]/ww[ok][:,None]; known=known|ok
    return out
def raw(src,n): return np.array(Image.open(f'{src}/{n}_rgb.png').convert('RGB'),np.float32),np.array(Image.open(f'{src}/{n}_w.png').convert('L'),np.float32)
def views(src,n):
    """front, side and back drawing in one sheet: the front one leads, then whichever sees a texel most squarely"""
    F=raw(src,n); L=[(*F,3.)]
    if not os.path.exists(src+'_side'): return F
    if n=='bodyR':   # both shoes share one side panel
        a,b=raw(src,'body'); q=np.s_[1280:1920,400:]; F[1][q]=b[:,768:][q]; F[0][q]=a[:,768:][q]
        # the side drawing shows her left; her right limbs share the layout
        a,b=raw(src+'_side','body'); L.append((a[:,768:],b[:,768:]*(np.arange(768,2048)[None]>=np.where(np.arange(2048)<1280,1520,768)[:,None]),1.))
    else:
        a,b=raw(src+'_side',n); b=b*((a.max(-1)<70)&(np.arange(2048)[None]>1330)) if n=='face' else b*0   # only the sideburn; planes facing the side get the side drawing itself (views.bake)
        L.append((a,b,1.6))
        if n!='face':
            m=np.zeros_like(b); c=a.copy()
            for x,y,w_,h in ((0,0,760,800),(760,0,760,800),(0,800,760,480),(760,800,760,480)): s=np.s_[y:y+h,x:x+w_]; m[s]=b[s][:,::-1]; c[s]=a[s][:,::-1]
            L.append((c,m,.5))
    L.append((*raw(src+'_back',n),1.1))
    warm=lambda q:q[...,0]>q[...,2]*1.25
    zones=[np.s_[:,:]] if n=='face' else [np.s_[0:800,0:1520],np.s_[800:1280,0:1520],np.s_[0:1280,1520:],np.s_[1280:,768:]] if n=='body' else [np.s_[0:1280,752:],np.s_[1280:,:]]
    out=[]; W=[]
    for i,(c,w,g) in enumerate(L):
        c=c.copy()
        if i:
            for z in zones:
                for t in (True,False) if z[0].start!=1280 else ():
                    p=F[0][z][(F[1][z]>8)&(warm(F[0][z])==t)]; m=(w[z]>8)&(warm(c[z])==t); q=c[z][m]
                    if len(p)>3000 and len(q)>1500: k=np.clip(np.median(p,0)/np.median(q,0),.75,1.35); c[z]=np.where((warm(c[z])==t)[...,None],c[z]*k,c[z])
        w=w.copy()
        if n=='body' and 0<i<3: w[110:170,:1520]=0; w[800:1280,:1520]*=.6   # tops of the shoulders belong to front and back view
        if n=='body' and i: w[800:808,:1520]=0
        if n=='body': w[1664:1920,512:768]=0   # the ear is painted from the side
        W.append(w); out.append((c,(blur(w,2)*(w>0)*g)**4))
    t=sum(w for _,w in out); rgb=sum(c*w[...,None] for c,w in out)/np.maximum(t,1e-6)[...,None]; return rgb*(t>0)[...,None],np.max(W,0)
def sheets(src,dst,names=('body','bodyR')):
    """raw samples -> RGBA sheets stored next to the drawing"""
    for n in names:
        rgb,w=views(src,n)
        if n=='body': t=rgb[:240,:760]; w=w.copy(); w[:240,:760][~((t[...,0]>t[...,2]*1.9)|(t[...,2]>t[...,0]*1.3))]=0; rgb=rgb*(w>0)[...,None]   # outline pixels already mixed with the backdrop
        if n!='face':   # on arms, legs, hands and ear only clean skin colour counts
            w=w.copy(); dx=768 if n=='bodyR' else 0
            for x,y,w_,h in ((1520,0,528,1280),)+(((512,1664,256,256),) if n=='body' else ()):
                s=np.s_[y:y+h,x-dx:x-dx+w_]; w[s]*=(rgb[s][...,0]>rgb[s][...,2]*2.0)
            s=np.s_[1280:2048,768-dx:2048-dx]; w[s]*=(rgb[s][...,0]>rgb[s][...,2]*1.22)
            rgb=rgb*(w>0)[...,None]
        hit=(w>0).astype(np.float32); cov=blur(hit,3)>.045; cov=blur(cov.astype(np.float32),2)>.55; full=fill(rgb,w,(1,2,4,8,16))
        # the paint runs on a little past the drawn edge, so no line of the older paint shows along the outline
        a=np.clip((blur(cov.astype(np.float32),13)-.06)*2.6,0,1); a=a*a*(3-2*a)
        if n=='body': a[1664:1920,512:768]=np.maximum(a[1664:1920,512:768],blur((cov[1664:1920,512:768]).astype(np.float32),30)>.02); full=fill(rgb,w,(1,2,4,8,16,32)); a0,full0=a.copy(),full.copy()
        if n=='body':   # the side of the torso and shorts turned away from the viewer repeats the visible one
            for x,y,w_,h in ((0,190,760,610),(0,800,760,480)):
                s=np.s_[y:y+h,x:x+w_]; own=np.clip((blur(cov.astype(np.float32),5)[s]-.5)*2,0,1); q=np.s_[y:y+h,760-x-w_:760-x]; fa,fr=a0[q][:,::-1],full0[q][:,::-1]*(1.22 if y==190 else 1); own=np.maximum(own,(fa<=0)*a[s]); t=own+(1-own)*fa
                full[s]=(full[s]*own[...,None]+fr*((1-own)*fa)[...,None])/np.maximum(t,1e-4)[...,None]; a[s]=t
        if n=='body':   # the straps run on over the shoulder
            skin=np.median(full[130:170,1110:1170].reshape(-1,3),0)
            for x in (800,1240): s=np.s_[96:200,x:x+240]; full[s]=full[200:201,x:x+240]; full[96:127,x:x+240]=skin; a[s]=np.maximum(a[s],np.minimum(1,np.minimum(np.arange(240),np.arange(240)[::-1])/20.)[None])
        if n=='body': full[104:194,566:706]=full[195:196,566:706]; full[384:428,636:724]=full[432:433,636:724]
        lum=full.max(-1)
        if n!='face':   # grazing planes must not come out brighter than the lit ones
            for y in range(0,2048,64):
                for x in range(0,full.shape[1],64):
                    s=np.s_[y:y+64,x:x+64]; big=np.s_[max(0,y-128):y+192,max(0,x-64):x+128]; ok=(w[big]>13)
                    if ok.sum()>200: cap=np.percentile(lum[big][ok],97)*1.03; full[s]*=np.minimum(1,cap/np.maximum(lum[s],1))[...,None]
        if n!='face':   # the light of the drawing must not glow when she turns: tame the brightest limb paint
            for x,y,w_,h in ((1520,0,264,1000),(1784,0,264,1280),(1520,1000,264,280))+(((512,1664,256,256),) if n=='body' else ()):
                s=np.s_[y:y+h,x-dx:x-dx+w_]; l=full[s].max(-1); m=np.median(l[a[s]>.9])*1.08; full[s]*=np.where(l>m,(m+(l-m)*.45)/np.maximum(l,1),1)[...,None]
        Image.fromarray(np.dstack([full,a*255]).clip(0,255).astype(np.uint8)).save(f'{dst}/{n}_paint.png',optimize=True)
def load(p): 
    a=np.asarray(Image.open(p),np.float32); return a[...,:3],a[...,3]/255
def merge(base,paint,groups):
    """groups: lists of (x,y,w,h) that share one paint; there the older paint takes over the average tone of the drawing"""
    rgb,a=load(paint); b=np.asarray(Image.open(base).convert('RGB'),np.float32).copy()
    warm=lambda q:q[...,0]>q[...,2]*1.25
    for g in groups:
        for want in (True,False):
            P,Q=[],[]
            for x,y,w,h in g:
                s=np.s_[y:y+h,x:x+w]; m=(a[s]>.95)&(warm(rgb[s])==want)&(warm(b[s])==want)&(rgb[s].max(-1)>70); P.append(rgb[s][m]); Q.append(b[s][m])
            P=np.concatenate(P); Q=np.concatenate(Q)
            if len(P)<3000: continue
            k=np.clip(np.median(P,0)/np.median(Q,0),.6,1.5)
            if g[0][1]>=1280 and len(g)>1: k=np.clip(k,.85,1.02)   # shoes
            for x,y,w,h in g: s=np.s_[y:y+h,x:x+w]; b[s]=np.where((warm(b[s])==want)[...,None],b[s]*k*(.85 if h in (1000,280) else 1),b[s])
    if len(groups)>4 and b.shape[1]==2048:
        for s in (np.s_[190:440,0:130],np.s_[190:440,630:760]): b[s]=np.where(warm(b[s])[...,None],b[s]*.74,b[s])   # armpits stay in shade
    b=b.clip(0,255)
    Image.fromarray((b*(1-a[...,None])+rgb*a[...,None]).clip(0,255).astype(np.uint8)).save(base)
def expression(opened,paint_open,paint_mode,out):
    """closed eyes or a laughing mouth on top of the merged face: only what differs between the two script paintings is replaced"""
    L=lambda p:np.asarray(Image.open(p).convert('RGB'),np.float32); f,o,m=L(opened),L(paint_open),L(paint_mode)
    d=(np.abs(o-m).sum(-1)>24).astype(np.float32); ink=(f.max(-1)<75).astype(np.float32); ink[:785]=0; ink[960:]=0; ink[:,1570:]=0; ink[:,:560]=0; d=np.maximum(d,ink)   # the drawn corner of the eyeliner goes with the lid
    inner=blur(d,9)>.02; a=np.clip(blur(inner.astype(np.float32),7)*1.6-.3,0,1)
    ring=((blur(inner.astype(np.float32),22)>.02)&~inner&(f.max(-1)>95)&(o.max(-1)>95)&(f[...,0]>f[...,2]*1.35)&(o[...,0]>o[...,2]*1.35)).astype(np.float32); w=blur(ring,60)+1e-4
    k=np.dstack([(blur(f[...,i]*ring,60)+1e-4*120)/(blur(o[...,i]*ring,60)+1e-4*120) for i in range(3)]).clip(.6,1.5)
    Image.fromarray((f*(1-a[...,None])+m*k*a[...,None]).clip(0,255).astype(np.uint8)).save(out)
if __name__=='__main__': sheets(*sys.argv[1:3])
