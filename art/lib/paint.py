"""Hand-painted texture helpers on top of Skia: brush strokes, wobbly lines, soft gradients. Y is down, pixels."""
import math, random
import numpy as np, skia
from PIL import Image

def C(h, a=1.0):
    if isinstance(h,str): r,g,b=[int(h[i:i+2],16) for i in (1,3,5)]
    else: r,g,b=[int(max(0,min(255,x))) for x in h]
    return skia.Color(r,g,b,int(a*255))
def hexrgb(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
def mix(a,b,t):
    a=hexrgb(a) if isinstance(a,str) else np.array(a,float); b=hexrgb(b) if isinstance(b,str) else np.array(b,float)
    c=a+(b-a)*t; return '#%02x%02x%02x'%tuple(int(max(0,min(255,round(x)))) for x in c)
def shade(h,k): return mix(h,'#fff2dc',k) if k>0 else mix(h,'#1c1838',-k)

class Canvas:
    def __init__(s,w,h,bg='#ffffff',seed=1):
        s.w,s.h=w,h; s.sf=skia.Surface(w,h); s.c=s.sf.getCanvas(); s.c.clear(C(bg)); s.r=random.Random(seed)
    def P(s,col,a=1,sw=None,blur=0,cap=True):
        p=skia.Paint(AntiAlias=True,Color=C(col,a))
        if sw: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(sw); p.setStrokeJoin(skia.Paint.kRound_Join); p.setStrokeCap(skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
        return p
    def rect(s,x,y,w,h,col,a=1,blur=0,r=0): s.c.drawRoundRect(skia.Rect.MakeXYWH(x,y,w,h),r,r,s.P(col,a,blur=blur))
    def path(s,pts,close=True,curve=False):
        p=skia.Path()
        if curve:
            n=len(pts); q=lambda i:pts[i%n] if close else pts[max(0,min(n-1,i))]
            p.moveTo(*pts[0])
            for i in range(n if close else n-1):
                a,b,c,d=q(i-1),q(i),q(i+1),q(i+2)
                p.cubicTo(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6,c[0],c[1])
        else:
            p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
        if close: p.close()
        return p
    def poly(s,pts,col,a=1,blur=0,curve=False): s.c.drawPath(s.path(pts,True,curve),s.P(col,a,blur=blur))
    def line(s,pts,col,sw,a=1,blur=0,curve=True,close=False,cap=True): s.c.drawPath(s.path(pts,close,curve and len(pts)>2),s.P(col,a,sw,blur,cap))
    def wob(s,a,b,col,sw,al=1,amp=2,n=6,blur=0):
        """hand-drawn line"""
        s.line([(a[0]+(b[0]-a[0])*i/n+s.r.uniform(-amp,amp)*(0<i<n),a[1]+(b[1]-a[1])*i/n+s.r.uniform(-amp,amp)*(0<i<n)) for i in range(n+1)],col,sw,al,blur)
    def brush(s,pts,col,w,a=1):
        """tapered stroke"""
        n=len(pts); L=[];R=[]
        for i,(x,y) in enumerate(pts):
            x0,y0=pts[max(0,i-1)]; x1,y1=pts[min(n-1,i+1)]; d=math.hypot(x1-x0,y1-y0) or 1; k=w/2*math.sin(math.pi*(i+.35)/(n-.3))
            nx,ny=-(y1-y0)/d*k,(x1-x0)/d*k; L.append((x+nx,y+ny)); R.append((x-nx,y-ny))
        s.poly(L+R[::-1],col,a,curve=True)
    def dabs(s,n,cols,size,a=(.05,.16),ang=(0,.5),asp=3,box=None,blur=0,wrap=True):
        """scatter soft brush dabs; wraps for tiling"""
        x0,y0,w,h=box or (0,0,s.w,s.h)
        s.c.save()
        if box: s.c.clipRect(skia.Rect.MakeXYWH(x0,y0,w,h))
        for _ in range(n):
            x,y=x0+s.r.random()*w,y0+s.r.random()*h; q=s.r.uniform(*size); t=s.r.uniform(*ang); p=s.P(s.r.choice(cols),s.r.uniform(*a),blur=blur)
            for dx in ((-w,0,w) if wrap else (0,)):
                for dy in ((-h,0,h) if wrap else (0,)):
                    if -q*2<x+dx-x0<w+q*2 and -q*2<y+dy-y0<h+q*2:
                        s.c.save(); s.c.translate(x+dx,y+dy); s.c.rotate(math.degrees(t)); s.c.drawRoundRect(skia.Rect.MakeXYWH(-q,-q/asp,2*q,2*q/asp),q/asp*.8,q/asp*.8,p); s.c.restore()
        s.c.restore()
    def grad(s,box,c0,c1,a0=1,a1=1,vert=True):
        x,y,w,h=box; p=skia.Paint(AntiAlias=True); p.setShader(skia.GradientShader.MakeLinear([(x,y),(x,y+h) if vert else (x+w,y)],[C(c0,a0),C(c1,a1)]))
        s.c.drawRect(skia.Rect.MakeXYWH(x,y,w,h),p)
    def clip(s,box): s.c.save(); s.c.clipRect(skia.Rect.MakeXYWH(*box)); return s
    def __enter__(s): return s
    def __exit__(s,*a): s.c.restore()
    def text(s,t,x,y,size,col,font=None,a=1,align=.5,rot=0):
        f=skia.Font(skia.Typeface.MakeFromFile(font) if font else skia.Typeface('DejaVu Sans',skia.FontStyle.Bold()),size); w=f.measureText(t)
        s.c.save(); s.c.translate(x,y); s.c.rotate(rot); s.c.drawString(t,-w*align,size*.35,f,s.P(col,a)); s.c.restore()
    def arr(s): return s.sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
    def save(s,path): Image.fromarray(s.arr()[...,:3]).save(path)
