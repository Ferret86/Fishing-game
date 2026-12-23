"""Paint of the blonde character. Colours, seams, stitches and the face are drawn as shapes in the pixel grid of the reference sheet and looked
up through the position of every texel; what the three drawings add in tone (folds, painted planes) is taken from them after dividing out the light."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import blonde_shape as S, blonde_mesh as M

hexc = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)
# colours as they look on the sheet on a plane that faces the viewer
C = {k: hexc(v) for k, v in dict(skin='#cb7a45', skin_d='#a2572d', teal='#2e4a50', teal_d='#1c2e33', cream='#dcb68c', denim='#403e50', denim_d='#2b2a38', stitch='#5f5b70', waist='#474559', fringe='#9c8b80', belt='#49301f', belt_d='#2f1e15', metal='#c4a780', plate='#46291f',
 cuff='#4a3126', sole='#caa27c', shoe='#ab701f', shoe_d='#7a4c12', lace='#c39c78', cap='#d3ac86', hair='#d38f3c', hair_d='#7d4f1c', tie='#47302a', brow='#48301f', line='#24130e', white='#e9d3bf', iris='#5d3520', iris_l='#8a5531', pupil='#1d110d', lip='#97502f', lip_l='#c06a43', mouth='#6d2f1d').items()}

class Sheet:
    """a drawing in sheet pixels, painted K times larger, read with soft edges"""
    def __init__(s, box, K, base, soft=.26): s.soft = soft; s.box, s.K = box, K; s.im = Image.new('RGB', (int((box[2]-box[0])*K), int((box[3]-box[1])*K)), tuple(int(v) for v in base))
    def pts(s, P): return [((x-s.box[0])*s.K, (y-s.box[1])*s.K) for x, y in P]
    def mask(s, draw, blur=0):
        m = Image.new('L', s.im.size, 0); draw(ImageDraw.Draw(m)); return m.filter(ImageFilter.GaussianBlur(max(blur, s.soft)*s.K))
    def fill(s, P, col, a=1., blur=0): m = s.mask(lambda d: d.polygon(s.pts(P), fill=int(255*a)), blur); s.im.paste(tuple(int(v) for v in col), (0, 0), m)
    def line(s, P, w, col, a=1., blur=0):
        def f(d):
            q = s.pts(P); d.line(q, fill=int(255*a), width=max(1, round(w*s.K)), joint='curve')
            for x, y in (q[0], q[-1]): r = w*s.K/2; d.ellipse((x-r, y-r, x+r, y+r), fill=int(255*a))
        s.im.paste(tuple(int(v) for v in col), (0, 0), s.mask(f, blur))
    def oval(s, c, r, col, a=1., blur=0): x, y = c; s.fill([(x+r[0]*math.cos(t), y+r[1]*math.sin(t)) for t in np.linspace(0, 2*math.pi, 60)], col, a, blur)
    def read(s, x, y): return sample(np.asarray(s.im, float), (x-s.box[0])*s.K-.5, (y-s.box[1])*s.K-.5)
def sample(a, x, y):
    h, w = a.shape[:2]; x = np.clip(x, 0, w-1.001); y = np.clip(y, 0, h-1.001); i, j = x.astype(int), y.astype(int); u, v = (x-i)[:, None], (y-j)[:, None]
    if a.ndim == 2: a = a[..., None]
    return (a[j, i]*(1-u)+a[j, i+1]*u)*(1-v)+(a[j+1, i]*(1-u)+a[j+1, i+1]*u)*v
def curve(P, n=14):
    """smooth curve through points (Catmull-Rom)"""
    P = [np.array(p, float) for p in P]; P = [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for t in np.linspace(0, 1, n, endpoint=False): o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o+[tuple(P[-2])]
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def mix(a, b, t): t = np.asarray(t)[..., None]; return a*(1-t)+b*t

# ------------------------------------------------------------------ top and midriff, x = distance from the middle line
ARMF = [(41, 212), (41.4, 219), (45, 235), (52, 250), (58.4, 262), (64, 272), (74, 290)]
NECKF = [(0, 265), (6, 264.8), (12.5, 263.4), (18, 261), (23, 257.4), (27.6, 252), (30.4, 244), (31, 235), (30, 212)]
ARMB = [(41, 212), (41.6, 219), (32.6, 226.6), (28.4, 232), (24.4, 242), (22, 257), (23.4, 270), (28, 282), (35, 292.6), (43, 300), (52, 306.8), (58.6, 309.6), (66, 304), (76, 296)]
NECKB = [(0, 224.4), (9.5, 222.6), (19, 219), (31, 211.6)]
def torso_paint(ARMF):
    F = Sheet((-80, 205, 80, 385), 10, C['skin'])
    side = curve(ARMF); body = [(-4, 377)]+[(-4, 265)]+curve(NECKF)[1:]+side+[(80, 290), (80, 377)]
    for s in (1, -1): F.fill([(s*x, z) for x, z in body], C['teal'])
    for s in (1, -1): F.line([(s*x, z) for x, z in curve(NECKF)], .9, C['teal_d'], .7); F.line([(s*x, z) for x, z in side], .9, C['teal_d'], .7)
    for z, a in ((229.4, .20),): F.fill([(-31, 205), (31, 205), (31, z-2), (8, z-.6), (0, z+5.4), (-8, z-.6), (-31, z-2)], C['skin_d'], .16, .7)
    F.line([(0, 252), (0, 264.4)], 1.6, C['skin_d'], .55, 1.4)
    B = Sheet((-80, 205, 80, 385), 10, C['skin']); side = curve(ARMB); body = [(-4, 377), (-4, 224.6)]+curve(NECKB)[1:]+side+[(80, 296), (80, 377)]
    for s in (1, -1): B.fill([(s*x, z) for x, z in body], C['teal'])
    for s in (1, -1): B.line([(s*x, z) for x, z in curve(NECKB)], .9, C['teal_d'], .7); B.line([(s*x, z) for x, z in side], .9, C['teal_d'], .7)
    P = Sheet((-80, 370, 80, 440), 8, C['skin']); P.fill([(1.6, 392.5), (3.2, 396.5), (4.2, 400.5), (3, 404.5), (1.6, 409), (.1, 404.5), (-1, 400.5), (0, 396.5)], C['skin_d'], .85, .5); P.line([(1.6, 378), (1.6, 392)], 1.6, C['skin_d'], .22, 1)
    return F, B, P
# cream bands: at each height the part of the outline they cover, as an angle seen from the middle of the ribcage (0 = her side, 90 = front)
def angle(x, y, z):
    T = np.array([(r[0], r[1], (r[2][0]), (r[3][0]), r[4]) for r in S.TORSO]); h, f, b, c = [np.interp(z, T[:, 0], T[:, i]) for i in (1, 2, 3, 4)]
    v = np.where(y < c, (c-y)/(c-f), -(y-c)/(b-c)); return np.degrees(np.arctan2(v, np.abs(x)/h))
BAND_F = [(0, 0, 0)]   # the front band is given by its columns in the side drawing, see torso()
BAND_B = [(300, -44, -53), (310, -42, -52), (328, -42, -53), (345, -43, -56), (376, -43, -56)]
def torso(p, n, part):
    x, y, z = p.T; a = angle(x, y, z); ok = (y < 770) & (x > 30) & (z > 225) & (z < 300); at = lambda v, u, h: np.average(v[ok], weights=np.exp(-((y[ok]-u)**2+(z[ok]-h)**2)/.5)+1e-30); HOLE = curve([(724, 264), (728, 274), (733.4, 285.6), (742, 292), (752, 295.4)], 5)
    e_ = [(at(x, u, h), h) for u, h in HOLE if h < 284]; F, B, P = torso_paint(curve([(41, 212), (41.4, 219), (43.8, 229), (49.2, 239), (55, 248), (59.4, 256), e_[0]], 8)[:-1]+e_+[(80, 284)]); fr = F.read(x, z); bk = B.read(x, z); f = ss(-9, 9, a+np.clip((262-z)*.5, -12, 0))   # front sheet and back sheet meet under the arm
    c = mix(bk, fr, np.where(z < 262, a > 0, f > .5)); e = .9
    # edge of the arm hole: from the front drawing down to the strap, then the line of the side drawing; as height and angle, read off the surface itself
    ra = np.array([at(a, u, h) for u, h in HOLE]); rz = np.array([h for _, h in HOLE]); o = np.argsort(ra)
    top = curve([(723.5, 239), (720.9, 245), (720, 250), (720.6, 257), (724, 264.6)], 8); ye = np.interp(z, [h for _, h in top], [u for u, _ in top]); u = (a > 0) & (np.abs(x) > 47) & (z > 244.6) & (z <= 264.6); w = (y-ye)[:, None]; q = mix(np.broadcast_to(C['skin'], c.shape), C['teal'], ss(.4, -.4, w[:, 0])); q = mix(q, C['teal_d'], (np.abs(w[:, 0]) < 1)*.6); c = np.where(u[:, None], q, c)
    # under the arm: one continuous edge of the arm hole from the front to the back
    za = np.interp(a, np.r_[-44, -30, ra[o]], np.r_[307, 304.5, rz[o]]); u = (a > -44) & (a < ra.max()-.2) & (z > 264.6) & (z < 320); q = mix(np.broadcast_to(C['skin'], c.shape), C['teal'], ss(-.4, .4, z-za)); q = mix(q, C['teal_d'], (np.abs(z-za) < 1)*.6); c = np.where(u[:, None], q, c); cloth = np.where(u, ss(.3, 1.3, z-za), 1)
    for T, sgn in ((BAND_F, 1), (BAND_B, -1)):
        T = np.array(T, float); hi, lo = np.interp(z, T[:, 0], T[:, 1]), np.interp(z, T[:, 0], T[:, 2]); hi, lo, a_ = (hi, lo, a) if sgn < 0 else (-np.interp(z, [266, 285.6, 327, 376], [742, 733.2, 715, 713]), -np.interp(z, [266, 292, 328, 376], [752, 742.2, 728.8, 726.2]), -y); k = ss(-e, e, hi-a_)*ss(-e, e, a_-lo)*(z > (266 if sgn > 0 else 292))*(z < 377); d = ss(-3.4, 0, hi-a_)*ss(-3.4, 0, a_-lo)*(z > (266 if sgn > 0 else 292)); teal = cloth*ss(C['skin'][1]*1.-C['skin'][0], C['teal'][1]*1.-C['teal'][0], c[:, 1]-c[:, 0])
        c = mix(c, C['teal_d'], d*.55*teal); c = mix(c, C['cream'], k*np.where((sgn > 0) & (z > 282), cloth, teal))
    c = mix(c, C['skin'], ss(70.4, 71, np.abs(x))*(z < 303)*(z > 240))
    low = z > 377-(738-y)*-.0; edge = 375.7+(745-y)*.045; c = mix(c, P.read(np.where(y < 740, x, 70), z), z > edge+.2); c = mix(c, C['teal_d'], (ss(edge-3, edge-.6, z)*(z <= edge+.2))*.5); c = mix(c, C['skin_d'], (z > edge+.2)*(1-ss(edge+.5, edge+7, z))*.45)
    return mix(c, C['skin_d'], ss(780, 752, y)*(1-ss(188, 214, z))*.6)

# ------------------------------------------------------------------ shorts
def shorts(p, n, part):
    x, y, z = p.T; F = Sheet((-120, 400, 120, 530), 8, C['denim']); f = F
    for s in (1, -1):
        q = curve([(41.6, 443), (45, 450), (51, 456.4), (59, 459.6), (68, 459.8), (77, 458.8), (92, 458.6)])
        F.line([(s*a, b+.9) for a, b in q], 4.4, C['denim_d'], .55, .5); F.line([(s*a, b) for a, b in q], 2.7, C['stitch'])
        F.fill([(s*2, 514), (s*2, 496), (s*22, 489), (s*48, 479), (s*36, 492), (s*22, 505), (s*8, 516)], C['denim_d'], .42, 2.4)
    F.line([(1.3, 443), (1.3, 506)], 3.2, C['stitch'], .55); F.line([(-.9, 443), (-.9, 508)], 1, C['denim_d'], .8, .3); F.line(curve([(13.6, 443), (13.6, 478), (13, 486), (8, 491), (2, 495)]), 2.6, C['stitch'], .8)
    B = Sheet((-120, 400, 120, 530), 8, C['denim'])
    for s in (1, -1):
        q = [(66, 438), (17, 440), (23, 477), (51, 486.4), (73, 471.4), (66, 438)]
        B.line([(s*a, b+1) for a, b in q], 4.6, C['denim_d'], .6, .6); B.fill([(s*62, 440.4), (s*20, 442), (s*21, 446.4), (s*63, 445.4)], C['denim_d'], .8); B.line([(s*a, b) for a, b in q], 2.9, C['stitch']); B.line([(s*64, 447), (s*21.4, 447.6)], 2.2, C['stitch'], .9)
        B.fill([(0, 478), (s*30, 490), (s*42, 508), (s*20, 524), (0, 530)], C['denim_d'], .4, 5)
    B.line([(0, 428), (0, 502)], 3, C['stitch'], .7); B.line([(1.9, 428), (1.9, 505)], .9, C['denim_d'], .7, .3)
    L = Sheet((675, 400, 825, 530), 8, C['denim']); q = curve([(690, 459), (704, 458.8), (716, 458.4), (728, 457.6), (744, 456)]); L.line([(a, b+.9) for a, b in q], 4.4, C['denim_d'], .5, .5); L.line(q, 2.7, C['stitch'])
    L.line([(747.4, 428), (749.6, 446), (753, 494)], 1, C['denim_d'], .7, .4); L.line([(744.6, 428), (746.8, 446), (750.4, 494)], 3, C['stitch'], .6)
    # which of the three drawings owns a texel: front and back where the cloth faces them, the side drawing in between; the pocket is joined along its stitch
    t = np.degrees(np.arctan2(np.where(y < 749, (749-y)/66, (749-y)/67), np.abs(x)/np.interp(z, [410, 430, 446, 462, 478, 500], [65, 76, 84, 91, 97, 101])))
    c = np.where((t > 33)[:, None], F.read(x, z), np.where((t < -28)[:, None], B.read(-x, z), L.read(y, z))); up = z < np.interp(y, [682, 790], [424, 409.6]); inner = ss(20, 6, np.abs(x))*ss(503, 514, z)
    c = mix(c, C['waist'], up*1.); c = mix(c, C['denim_d'], inner*.7)
    if part.name == 'loops': c = np.broadcast_to(C['waist'], c.shape)
    return c
def fringe(p, n, part): x, y, z = p.T; return np.broadcast_to(C['fringe'], (len(p), 3))
def flat(k): return lambda p, n, part: np.broadcast_to(C[k], (len(p), 3)).copy()

# ------------------------------------------------------------------ shoe: lines of the side drawing, on both flanks
def shoe(p, n, part):
    x, y, z = p.T; s = Sheet((640, 850, 810, 985), 9, C['shoe']); X = np.abs(x)-S.splay(y)
    if part.name == 'tongue': return mix(np.broadcast_to(C['shoe'], (len(p), 3)), C['shoe_d'], .55*ss(860, 864, z))
    q = curve([(759.4, 874), (757.4, 890), (753.6, 904), (749.4, 916), (742, 926), (730, 934.6), (716, 942), (705.4, 948.6)]); s.line(q, 1.5, C['shoe_d'], .85, .25); s.line([(705.4, 948.6), (707.6, 960)], 1.4, C['shoe_d'], .85, .25)
    s.line([(757, 894.6), (800, 895.4)], 1.4, C['shoe_d'], .6, .4); s.fill([(757, 883), (800, 883), (800, 895), (756, 895)], C['shoe_d'], .32, .4)
    s.fill([(704, 951), (775, 930), (786, 921), (775, 958), (704, 960)], C['shoe_d'], .34, .6)
    toe = curve([(680, 933), (685.6, 938), (690.6, 944.6), (694, 951.6), (695.4, 961)]); s.fill([(640, 930)]+toe+[(640, 961)], C['cap']); s.line(toe, 1.5, C['shoe_d'], .9, .25)
    Y = y+np.maximum(0, np.abs(X)/26-.55)*7*(y < 700)   # the rubber cap runs back a little less far on the flanks
    c = s.read(Y, z); gap = (y < 752)*(np.abs(X-.9) < np.interp(z, [872, 900, 925, 936], [15, 11.5, 10.5, 12]))*ss(700, 690, -y*0+700)*0
    front = (n[:, 1] < -.25) & (np.abs(X) < np.interp(z, [880, 905, 930, 940], [14, 11, 10, 9.5])) & (z < 938.5) & (y < 750) & (y > 688); return mix(c, C['shoe_d'], front*.42)
def sole(p, n, part):
    x, y, z = p.T; c = np.broadcast_to(C['sole'], (len(p), 3)); k = (np.abs(y-757) < (z-969.5)*.6)*1.; c = mix(c, C['skin_d'], k*.35); return mix(c, C['line'], ss(976.5, 979, z)*.45)

# ------------------------------------------------------------------ hair
def hair(p, n, part): return np.broadcast_to(C['hair'], (len(p), 3)).copy()   # one colour; every plane gets its own tone when the paint is baked
def ear(p, n, part):
    x, y, z = p.T; c = np.broadcast_to(C['skin'], (len(p), 3)).copy(); x = np.abs(x); q = Sheet((742, 115, 780, 165), 20, (0, 0, 0)); w = np.array([255., 255, 255])
    q.fill(curve([(752, 148.6), (755.6, 143.6), (753, 139), (753.4, 133), (757, 129), (762, 127.6), (766, 129), (767.6, 133), (765, 131.6), (760, 133), (758, 136.6), (762, 141), (762.6, 145.4), (759, 148), (752, 148.6)]), w, .62, .7); m = q.read(y, z)[:, 0]/255
    return mix(c, C['skin_d'], m*(n[:, 1] < .3))

# ------------------------------------------------------------------ face, drawn from the front in columns of the sheet
def face_sheet(mode='open'):
    s = Sheet((246, 60, 350, 200), 16, C['skin'], .05); d = C['skin_d']
    # soft tones: hollow of the eyes, side of the nose, temple under the hair
    for e in (((276, 116), (12, 7)), ((321, 116), (14, 7))): s.oval(*e, d, .34, 3.4)
    s.fill([(290, 118), (293.6, 128), (292.6, 143), (289, 150), (286, 140), (285, 126)], d, .10, 2.2); s.fill([(304.6, 118), (302, 128), (303, 143), (306, 150), (309, 140), (309.4, 126)], d, .07, 2.2)
    s.oval((262, 146), (9, 8), hexc('#c8683a'), .25, 4); s.oval((331, 146), (9, 8), hexc('#c8683a'), .25, 4)
    # nose: lit bridge and tip, wings, one clear under-side with two nostrils
    s.fill([(293.6, 122), (301, 122), (302.4, 140), (292, 140)], hexc('#e8925a'), .3, 2); s.oval((297.2, 146), (4.8, 3.6), hexc('#f0a36a'), .75, 1.2)
    s.line(curve([(289.4, 146.4), (287.4, 149.4), (288.4, 152.4)]), 1.1, d, .8, .5); s.line(curve([(305, 146.4), (307, 149.4), (306, 152.4)]), 1.1, d, .8, .5)
    s.fill(curve([(287.8, 151.6), (291, 150.6), (294, 151.4), (297.2, 152.2), (300.4, 151.4), (303.4, 150.6), (306.6, 151.6)])+curve([(304.6, 154.6), (301, 156), (297.2, 157.4), (293.4, 156), (289.8, 154.6)]), hexc('#aa5930'), 1, .4)
    s.oval((292, 153.4), (2.1, .95), hexc('#6e3015'), .85, .35); s.oval((302.4, 153.4), (2.1, .95), hexc('#6e3015'), .85, .35); s.oval((297, 159.6), (3.4, 1.6), d, .25, .9)
    # brows
    up = [(306.6, 106.8), (313, 105.4), (320, 104.2), (326, 105), (330.4, 107.8), (333.4, 112.4)]; lo = [(330, 111.4), (325, 110.2), (318, 109.9), (311, 111.4), (306.8, 112.8)]; dz = -1.6 if mode == 'happy' else 0
    s.fill([(x, z+dz) for x, z in curve(up)+curve(lo)], C['brow'], 1, .25); up = [(285.8, 106.8), (280, 105.4), (274, 104.4), (267, 105.4), (262, 108.4), (259, 112.4)]; lo = [(263.4, 111), (269, 109.8), (276, 110), (281, 111), (285.2, 112)]; s.fill([(x, z+dz) for x, z in curve(up)+curve(lo)], C['brow'], 1, .25)
    # eyes: her left on the right of the picture. corner points, iris centre, highlight
    for L, up, lo, ir, hl, sg in ((0, [(308.4, 134.4), (310, 128.6), (313.6, 123.4), (319, 121), (325, 121.4), (329.6, 123.4), (331.4, 126)], [(330, 130), (326, 133.4), (319, 135.2), (312.4, 135)], (318.8, 127.4), (321.4, 125), 1), (1, [(284.2, 134.6), (283, 129.4), (280.2, 124.6), (275.4, 121.4), (270, 121), (265, 122.8), (262, 126.4)], [(263.4, 129.6), (268, 133.4), (274.4, 135.2), (281, 135)], (275, 127.6), (277.8, 125.4), -1)):
        U, D = curve(up), curve(lo); cx = ir[0]
        if mode != 'open':
            q = curve([(up[0][0], 131.6), (up[2][0], 134 if mode == 'blink' else 127.6), (cx, 135.4 if mode == 'blink' else 125.4), (up[-2][0], 133.8 if mode == 'blink' else 127.8), (up[-1][0]+sg*1.6, 131.4 if mode == 'blink' else 131.8)]+([(up[-1][0]+sg*3.8, 128.8)] if mode == 'blink' else [])); s.oval((cx, 128), (12, 6.4), hexc('#c06f3f'), .4, 2.4); s.line(q, 2.1, C['line'], 1, .2); s.line([(a, b+3.2) for a, b in q[8:-8]], 1, d, .45, .8); continue
        eye = s.mask(lambda dr: dr.polygon(s.pts(U+D), fill=255)); im = s.im.copy(); s.fill(U+D, C['white'])
        s.oval(ir, (6.7, 8.4), C['iris']); s.oval((ir[0], ir[1]+4), (4.6, 3.6), C['iris_l'], .75, 1); s.oval((ir[0], ir[1]-.4), (3.9, 5.2), C['pupil'], 1, .3); s.line([(x, z+1.6) for x, z in U], 3, C['line'], .32, 1); s.oval(hl, (1, 1.15), hexc('#c9b8a8'), .95, .2)
        s.im = Image.composite(s.im, im, eye.filter(ImageFilter.GaussianBlur(.12*s.K)))
        s.fill([(x, z) for x, z in U]+[(up[-1][0]+sg*.5, up[-1][1]+.5), (up[-1][0]+sg*2.6, up[-1][1]-3)]+[(x, z-np.interp(i, [0, len(U)*.3, len(U)*.8], [.3, 1.9, 2.3])) for i, (x, z) in list(enumerate(U))[:int(len(U)*.8)][::-1]], C['line'], 1, .16)
        s.line([(x, z-4.6) for x, z in U[14:-6]], 1, d, .7, .6); s.line(D, .7, d, .75, .4)
    if mode == 'happy':
        a = curve([(277.6, 161), (283, 163.8), (290, 165), (297, 165.2), (304, 164.8), (310, 163.4), (315.8, 160.4)]); b = curve([(314.6, 162), (310, 168.6), (303.6, 172.4), (297, 173.4), (290, 172.4), (283.6, 168.8), (278.8, 162.6)]); s.fill(a+b, C['mouth'], 1, .2); s.fill(a[4:-4]+[(309, 167), (297, 168.6), (285, 167.2)], hexc('#f0dcc8'), 1, .25); s.oval((297, 172), (6.6, 2), C['lip_l'], .8, .6); s.line(a, 1, C['line'], .5, .3); s.oval((297, 177.4), (9, 1.5), d, .4, 1)
    else:
        a = curve([(278.4, 162.4), (283, 164.6), (290, 165), (297, 164.6), (304, 165), (310.6, 164), (315.6, 161.6)]); b = curve([(311, 165.6), (304, 167.6), (297, 168.2), (290, 167.8), (283.6, 166.2)]); low = curve([(311, 165.4), (306.4, 169), (301, 171), (297, 171.5), (293, 171), (287.6, 169), (283, 165.6)]); s.line([(x, z+1) for x, z in low[4:-4]], 1.6, d, .6, .7); s.fill(b[::-1]+low, hexc('#c26c42'), 1, .3); s.oval((297, 169.2), (5, .9), hexc('#d27c50'), .6, .6); s.fill(a+b, C['lip'], 1, .25); s.line(a, 1.05, C['mouth'], 1, .22)
    return s
def face(p, n, part, mode='open'):
    x, y, z = p.T; c = face_sheet(mode).read(np.clip(x+S.XF, 247, 349), z); far = ss(.25, -.05, -n[:, 1])*0+ss(735, 748, y)
    c = mix(c, C['skin'], far*(z > 100)); c = mix(c, C['skin_d'], .4*ss(-.35, -.85, n[:, 2])*(y > 694)); dark = ss(88, 80, z)*.75
    # the jaw: a lit plane down to one clear edge from the ear to the chin, shadow below it
    e = np.interp(y, [690, 698, 712, 730, 741, 745.4, 748], [193, 190.4, 184.6, 177, 171, 165, 156]); k = ss(700, 712, y)*(z > 140); c = c*(1+(.13*ss(-.1, -.6, n[:, 2])*ss(e+.7, e-.7, z)*k)[:, None]); c = mix(c, C['skin_d'], .6*ss(e-.7, e+.7, z)*k)
    return mix(c, C['skin_d'], np.maximum(dark, .5*ss(-14, -30, x)*ss(118, 96, z)))
PAINT = dict(torso=torso, shorts=shorts, fringe=fringe, belt=flat('belt'), plate=flat('plate'), metal=flat('metal'), cuff=flat('cuff'), skin=flat('skin'), shoe=shoe, sole=sole, lace=flat('lace'), hair=hair, tie=flat('tie'), ear=ear, face=face)
