"""Shape of the blonde character, traced from art/reference/next_character_sheet.png.
Every number is a pixel of that sheet: x = distance from her middle line (+ = her left), y = column in the side drawing
(small = front), z = row (small = up). The front drawing gives x and z, the side drawing y, the back drawing the rear."""
import math
import numpy as np
import blonde_hair as H

MID, SIDE0, FLOOR, PX = 302.0, 755.0, 979.0, 540.0   # middle line, depth zero, ground row, pixels per metre
sin, cos, pi = math.sin, math.cos, math.pi

def lin(tab, v):
    a = np.asarray(tab, float); return float(np.interp(v, a[:, 0], a[:, 1]))
def step(a, b, x):
    t = max(0., min(1., (x-a)/(b-a))); return t*t*(3-2*t)
# the drawn figure leans a little: middle line of each height, for the body, the arms and the head
LEAN = [(0, -4.5), (185, -4.5), (206, -2), (226, -2), (290, -.4), (364, 1), (500, 1.5), (600, .5), (748, -1), (990, -1)]
def lean(kind, z): return lin(LEAN, z)+(-2.8-lin(LEAN, z))*step(302, 350, z) if kind == 'arm' else -4.5 if kind == 'head' else lin(LEAN, z)
def world(p, kind):
    x, y, z = p; return ((x+lean(kind, z))/PX, (y-SIDE0)/PX, (FLOOR-z)/PX)

class Part:
    def __init__(s, name, paint, kind='body', sm=0., lim=60, w=None, tex='body', dens=1., open=False):
        s.name, s.paint, s.kind, s.sm, s.lim, s.wf, s.tex, s.dens, s.open = name, paint, kind, sm, lim, w, tex, dens, open; s.src = None; s.lift = (0, -.45, .7) if paint in ('face', 'ear') else (0, 0, .42); s.v = []; s.f = []; s.g = {}   # g: face -> plane it belongs to (one flat colour, one direction)
    def add(s, vs): b = len(s.v); s.v += [tuple(map(float, p)) for p in vs]; return list(range(b, b+len(vs)))
    def skin(s, a, b, close=True, g=None):
        n = len(a)
        for i in range(n if close else n-1):
            if g: s.g[len(s.f)] = g(i)
            s.f.append((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    def loft(s, rings, caps=(1, 1), close=True, g=None):
        ids = [s.add(r) for r in rings]
        for j, (a, b) in enumerate(zip(ids, ids[1:])): s.skin(a, b, close, g and (lambda i: g(j, i)))
        for k, r in ((0, ids[0]), (1, ids[-1])):
            if caps[k]: s.cap(r)
        return ids
    def cap(s, r, p=None):
        P = np.array([s.v[i] for i in r]); c = s.add([p if p is not None else P.mean(0)])[0]
        for i in range(len(r)): s.f.append((r[i], r[(i+1) % len(r)], c))
    def mirrored(s, name=None):
        o = Part(name or s.name, s.paint, s.kind, s.sm, s.lim, s.wf, s.tex, s.dens, s.open); o.lift = s.lift; o.v = [(-x, y, z) for x, y, z in s.v]; o.f = [f[::-1] for f in s.f]; return o

def sp(v, e): return math.copysign(abs(v)**e, v) if abs(v) > 1e-9 else 0.
def ring(O, I, F, B, n=12, e=.9, ph=0., cy=None, ang=None, eb=None):
    """closed cross-section through an outer (x,z), an inner (x,z), a front (y,z) and a back point (y,z)"""
    A = [a*pi/180 for a in ang] if ang else [2*pi*(i+ph)/n for i in range(n)]
    ms = max(abs(sp(sin(a), e)) for a in A); mc = max(abs(sp(cos(a), e)) for a in A) if ph else 1.
    cx, hw, zc = (O[0]+I[0])/2, (O[0]-I[0])/2, (O[1]+I[1])/2; cy = (F[0]+B[0])/2 if cy is None else cy; out = []
    for a in A:
        c = cos(a); q = e if c > 0 or eb is None else eb; u, v = sp(sin(a), q)/ms, sp(c, q)/mc
        out.append((cx+hw*u, cy-(cy-F[0])*v if v > 0 else cy-(B[0]-cy)*v, zc+u*(O[1]-I[1])/2+(v*(F[1]-zc) if v > 0 else -v*(B[1]-zc))))
    return out
def slim(r, d): O, I, F, B = r; return (O[0]-d, O[1]), (I[0]+d, I[1]), F, B
def blend(a, b, t): return [tuple(p+(q-p)*t for p, q in zip(u, v)) for u, v in zip(a, b)]

# ------------------------------------------------------------------ weights (functions of the sheet position)
def w_torso(p):
    x, y, z = p; S = '.L' if x > 0 else '.R'; h = step(425, 385, z); c = step(362, 318, z); n = step(228, 208, z); hd = step(196, 172, z)
    W = {'hips': 1-h, 'spine': h*(1-c), 'chest': h*c*(1-n), 'neck': n*(1-hd), 'head': hd}
    s = step(34, 74, abs(x))*step(300, 262, z)*(1-n)*.75
    if s: W['chest'] -= s*W['chest']; W['clav'+S] = s*h*c
    return W
def w_leg(p):
    x, y, z = p; S = '.L' if x > 0 else '.R'; t = step(446, 516, z)*step(0, 26, abs(x)); k = step(664, 722, z); a = step(850, 884, z)
    return {'hips': 1-t, 'thigh'+S: t*(1-k), 'shin'+S: t*k*(1-a), 'foot'+S: t*k*a}
def w_shorts(p): return w_leg((p[0], p[1], p[2]+6))   # cloth follows the thigh a little earlier than the leg inside it
def w_shoe(p):
    x, y, z = p; S = '.L' if x > 0 else '.R'; a = step(862, 892, z); t = step(705, 678, y)*step(915, 940, z)
    return {'shin'+S: 1-a, 'foot'+S: a*(1-t), 'toe'+S: a*t}
def w_only(b): return lambda p: {b+('.L' if p[0] > 0 else '.R') if b[-1] == '.' and 0 else b: 1.}
def w_side(b): return lambda p: {b+('.L' if p[0] > 0 else '.R'): 1.}
def w_arm(p):
    x, y, z = p; S = '.L' if x > 0 else '.R'; x = abs(x); d = (x-60)*.62+(z-226)*.78   # along the shoulder
    a = step(-8, 34, d); f = step(352, 402, z+(x-122)*-.28); h = step(490, 508, z); g = step(536, 552, z); c = step(0, 30, d+22)
    return {'chest': (1-a)*(1-c), 'clav'+S: (1-a)*c, 'arm'+S: a*(1-f), 'fore'+S: a*f*(1-h), 'hand'+S: a*f*h*(1-g), 'fing'+S: a*f*h*g}
def w_thumb(p): S = '.L' if p[0] > 0 else '.R'; t = step(512, 530, p[2]); return {'hand'+S: 1-t, 'thumb'+S: t}
def w_tail(p): t = step(792, 815, p[1]); return {'head': 1-t, 'hair2': t}
def w_lock(p): t = step(95, 150, p[2])*.8; return {'head': 1-t, 'hair1': t}

# ------------------------------------------------------------------ torso, neck
#  row(side) half width, front(y,z), back(y,z), y of the widest point, exponent front / back
TORSO = [(150, 19, (735, 150), (764, 150), 750, 1, 1), (180, 21.5, (727.5, 184), (773, 178), 750, 1, 1), (200, 22.6, (731, 202), (780, 197), 754, 1, 1), (208, 25.4, (732.2, 210), (784.5, 206), 757, 1, 1),
 (212.5, 30, (732.6, 217), (787, 211), 759, 1, 1), (219, 41.5, (727, 225), (791, 218), 762, .95, .95), (224.5, 58, (719, 232), (796.5, 227), 764, .9, .9), (236, 68, (706, 244), (801.5, 238), 764, .85, .66),
 (252, 66, (692, 255), (804.5, 252), 760, .8, .6), (264, 66, (676, 266), (805, 264), 752, .8, .6), (274, 67.5, (664.5, 275), (804, 274), 744, 0.92, .62), (284, 69.6, (656.6, 285), (802, 284), 743, 1, .7),
 (295, 70.2, (653, 296), (799, 295), 743, 1.04, .8), (305, 68, (653.8, 306), (796, 305), 743, 1.04, .82), (315, 63.5, (657.4, 316), (791.5, 315), 743, 1.04, .84), (324, 59.2, (663, 326), (787, 324), 743, 1.04, .86),
 (331, 56.2, (671.5, 333), (783, 331), 742, 1.04, .88), (337, 53.4, (674, 339), (779, 337), 739, 1.02, .9), (347, 50, (676.2, 348), (772.5, 347), 738, 1.05, .92), (358, 48, (678.8, 359), (765, 358), 737, 1.05, .95),
 (375.5, 48, (680, 378), (761.5, 375), 737, 1.05, .95), (375.6, 45.4, (683, 378.2), (758.5, 375.1), 736, 1.05, .95), (380, 46, (683, 382), (760, 380), 735, 1.05, .95), (390, 51.2, (683, 392), (767, 388), 735, 1.02, .95),
 (400, 57.5, (683, 402), (775, 397), 737, 1, .92), (409, 63, (683, 414), (781, 406), 739, .98, .9), (424, 66, (685, 434), (786, 420), 742, .95, .9)]
def torso():
    m = Part('torso', 'torso', sm=.85, lim=50, w=w_torso, dens=1.6); N = 32
    m.loft([ring((h, z), (-h, z), F, B, N, ef, cy=cy, eb=eb) for z, h, F, B, cy, ef, eb in TORSO]); return m

# ------------------------------------------------------------------ arm and hand (her left; mirrored for the right)
ARM = [((40, 221.4), (44, 258), (752, 244), (778, 244)), ((60, 223.8), (46, 266), (747, 250), (784, 249)), ((88, 229), (52, 278), (737.5, 255), (800, 254)), ((108.6, 260.5), (58, 290), (737, 268), (803.4, 266)),
 ((110, 290.5), (66, 301), (747, 293), (799.6, 292)), ((126.4, 337), (78.5, 338), (757.5, 339), (801.2, 338)), ((131, 355), (96, 370), (766, 368), (800, 356)), ((150.3, 383), (98.6, 401), (757, 394), (808, 388)),
 ((174.6, 470), (147.6, 478), (764.4, 474), (791.6, 474)), ((177, 486), (153.8, 492), (766.6, 489), (788.4, 489)), ((181, 499), (160, 503.5), (765, 501), (788.4, 501))]
def arm():
    m = Part('arm', 'skin', 'arm', sm=.22, lim=50, w=w_arm); m.loft([ring(*slim(r, .8), n=8, e=.86, ph=.5) for r in ARM]); return m
def hand():
    m = Part('hand', 'skin', 'arm', sm=.15, lim=45, w=w_arm, dens=1.2)
    m.loft([ring(*r, n=8, e=.7, ph=.5) for r in [((182, 494), (157, 499), (764, 497), (790, 497)), ((190.6, 519), (161, 526), (757.5, 520), (793.5, 519)), ((199.4, 545), (175.2, 549.5), (757, 546), (797, 543)), ((194, 546.6), (180, 550), (761, 547.4), (792.6, 544.6))]])
    for F0, F1, F2, z1, z2 in (((757.2, 774), (759.4, 773), (756.4, 766), 578, 600), ((773.4, 786), (772.4, 784.4), (766, 775.8), 578, 600), ((785.4, 796.8), (783.8, 794.2), (776, 786), 573, 593)):
        d = z1-578; m.loft([ring(O, I, (F[0], O[1]), (F[1], O[1]), n=8, e=.66, ph=.5) for O, I, F in (((192, 536), (181, 539), (F0[0]+2, F0[1]-2)), ((200.1, 543.4), (174.6, 548), (F0[0]-.9*(F0[0] < 760), F0[1]+.9*(F0[1] > 790))), ((192.2, 580+d), (174, 573+d), F1), ((174.4, 598.5+d), (163.6, 588+d), (F2[0]+.6, F2[1]-.6)), ((169.6, 602.6+d), (162.4, 593+d), (F2[0]+1.8, F2[1]-1.8)), ((166.4, 603.6+d), (163, 598+d), (F2[0]+3.6, F2[1]-3.6)))])
    t = Part('thumb', 'skin', 'arm', sm=.15, lim=45, w=w_thumb, dens=1.2)
    t.loft([ring(*r, n=8, e=.6, ph=.5) for r in [((172, 508), (157, 505), (760, 507), (776, 507)), ((172, 537), (151.8, 526), (746, 527.5), (760, 533)), ((165.6, 549), (150.2, 548), (744, 548), (756.4, 550)), ((162.6, 567), (150, 564.6), (740.6, 566), (751.6, 564)), ((159, 571.6), (152.6, 570), (742.4, 570), (749, 569))]]); m.lift = t.lift = (0, 0, .7); return [m, t]
def cuff():
    m = Part('cuff', 'cuff', 'arm', sm=.35, lim=40, w=w_side('fore'), dens=1.2); T = ((176.6, 468.4), (146.2, 478.6), (762.4, 473.4), (793.6, 473.4)); L = ((184.6, 495.2), (156.6, 503.6), (760.8, 499), (792.6, 499))
    def off(r, d): O, I, F, B = r; return ((O[0]+d, O[1]), (I[0]-d, I[1]), (F[0]-d, F[1]), (B[0]+d, B[1]))
    m.loft([ring(*off(T, -4), n=12, e=.92), ring(*off(T, 1.5), n=12, e=.92), ring(*off(L, 1.3), n=12, e=.92), ring(*off(L, -4), n=12, e=.92)]); out = [m]
    for s, y in ((-1, 760), (1, 794.4)):   # metal stud in front and at the back
        q = Part('stud', 'metal', 'arm', sm=.5, w=w_side('fore'), dens=2); c = (166.6, y, 486.2)
        q.loft([[(c[0]+r*sin(2*pi*i/10), c[1]+s*d, c[2]+r*1.1*cos(2*pi*i/10)) for i in range(10)] for r, d in ((5.4, -3), (5.4, .8), (4, 2.2))]); out.append(q)
    return out

# ------------------------------------------------------------------ legs
LEG = [((86, 470), (14, 478), (704, 476), (788, 476)), ((99.6, 497), (7, 510), (693, 503), (798, 505)), ((105, 517), (5, 526), (687.4, 520), (803, 523)), ((109.6, 548), (6.6, 550), (685.4, 552), (801, 550)),
 ((107.8, 594), (18.4, 604), (693.4, 603), (793, 600)), ((97.2, 667), (42.6, 676), (714.6, 661), (775, 667)), ((101.2, 693.5), (46, 697.5), (716.4, 695), (778.4, 690)),
 ((105.2, 700), (50.4, 712), (727, 725), (785, 703)), ((128.4, 748), (51.2, 766), (727.6, 767), (808, 753)), ((125, 796), (62.4, 800), (733.6, 800), (800.4, 796)), ((120.4, 850), (80, 852), (742, 852), (786.6, 850)), ((119, 868), (82, 868), (745, 868), (783, 868)), ((114, 877), (92, 877), (752, 877), (780, 877))]
def leg(): m = Part('leg', 'skin', sm=.22, lim=50, w=w_leg); m.loft([ring(*slim(r, .8), n=12, e=.92) for r in LEG]); return m

# ------------------------------------------------------------------ shorts
SHORTS = [(409.5, 65.6, (683, 420.6), (782.6, 406.6), 740), (419, 71, (682, 430), (787.5, 416), 741), (430.5, 76.8, (681.6, 441.4), (793, 427.2), 743), (446, 84, (681.6, 455), (804.6, 444), 746), (462, 91.4, (682.6, 468), (813.6, 462), 749), (478, 97.2, (685.4, 482), (817.4, 480), 750)]
SN = 24
def srow(z, h, F, B, cy): return ring((h, z), (-h, z), F, B, SN, .84, cy=cy, eb=.8)
HEMA = [-62, -40, -18, 4, 27, 50, 72, 92, 112, 134, 157, 180, 204, 242, 256, 270, 284]
HEM = ((101.6, 493.6), (4.4, 523), (685.6, 507), (809, 515))
def shorts():
    m = Part('shorts', 'shorts', sm=.8, lim=50, w=w_shorts, dens=1.2); R = [m.add(srow(*r)) for r in SHORTS]
    for a, b in zip(R, R[1:]): m.skin(a, b)
    inn = m.add(srow(412, 60, (688, 423), (777, 409), 740)); m.skin(R[0], inn)
    top = R[-1]; mids = m.add([(0, 707, 512.5), (0, 727, 514), (0, 748, 514.5), (0, 770, 514), (0, 789, 511)]); cf, cb = m.add([(0, 690, 502), (0, 806, 500)])
    m.crotch = []
    for s in (1, -1):
        half = [(s*k) % SN for k in range(SN//2+1)]; loop = [cf]+[None]*11+[cb]; lo = ring(*HEM, ang=HEMA, e=.8); lo = [(s*x, y, z) for x, y, z in lo]
        # first leg row: below the half ring, half way to the hem
        mid = []
        for k in range(1, 12): p = m.v[top[half[k]]]; q = lo[k]; t = .45; mid.append(tuple(p[i]+(q[i]-p[i])*t+(((1.2 if s*p[0] > 60 else 0)*s) if i == 0 else 0) for i in range(3)))
        ids = m.add(mid); loop[1:12] = ids; h = m.add(lo); up = loop+mids[::-1]; # 13 + 5
        lower = h[:13]+h[13:]
        tq = [top[k] for k in half]
        for k in range(12): m.f.append((tq[k], tq[k+1], up[k+1], up[k]))
        # leg loop has 18 corners, the hem 17: the crotch row is joined by a fan
        A = up; B_ = lower
        a = A[12:]+[A[0]]; ar = m.add([(s*3.3, m.v[i][1], m.v[i][2]+1.2) for i in a])   # the gap between the legs is a narrow arch
        for k in range(12): m.f.append((A[k], A[k+1])+((ar[0],) if k == 11 else ())+(B_[k+1], B_[k])+((ar[-1],) if k == 0 else ()))
        m.skin(a, ar, False); a = ar; b = B_[12:]+[B_[0]]; # 7 against 6
        for k in range(5): m.f.append((a[k], a[k+1], b[k+1], b[k]))
        m.f.append((a[5], a[6], b[5]))
        ih = m.add([(s*x, y, z) for x, y, z in ring((97, 493), (9, 521), (692, 506), (801, 513), ang=HEMA, e=.8)]); m.skin(h, ih); m.f.append(tuple(ih))
    return m
def fringe():
    m = Part('fringe', 'fringe', sm=.1, w=w_shorts, dens=1.2); H = ring(*HEM, ang=HEMA, e=.8); P = np.array(H+[H[0]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T = 15
    at = lambda t: np.array([np.interp(t*L[-1], L, P[:, i]) for i in range(3)]); c = P[:-1].mean(0); up, lo, li, ui = [], [], [], []; rs = np.random.RandomState(5)
    for i in range(T*2):
        t = ((i+(rs.uniform(-.28, .28) if i % 2 else rs.uniform(-.2, .2)))/(T*2)) % 1; p = at(t); d = p-c; d[2] = 0; d /= np.linalg.norm(d)+1e-9; inner = p[0] < 30 and abs(p[1]-748) < 45
        h = (12.4+rs.uniform(-1.2, 1.4) if i % 2 else 6.6+rs.uniform(-.8, .8))*(.7+.3*step(4, 26, p[0])); g = step(4, 26, p[0]); f = .6+2.2*g
        e = np.array([0, (-1 if p[1] < 748 else 1)*step(40, 20, p[0])*step(18, 40, abs(p[1]-748)), 0]); h += (8.6-h)*step(16, 8, p[0]); up.append(p+d*(1.2+.5*g)+e*1.2-[0, 0, .1+.8*step(24, 44, p[0])]); lo.append(p+d*f+e*1.8+[0, 0, h]); li.append(p+d*(f-1.8)+e*1.8+[0, 0, h-.8]); ui.append(p-d*3)
    ids = [m.add(q) for q in (up, lo, li, ui)]
    for a, b in zip(ids, ids[1:]+ids[:1]): m.skin(a, b)
    return m
def on_shorts(a, t, d):
    """point of the shorts' waist: angle in degrees (0 front, 90 her left), t = 0 upper edge .. 1 lower edge of the belt, d = distance off the cloth"""
    r = blend(srow(*SHORTS[0]), srow(*SHORTS[1]), min(1, t*2)) if t < .5 else blend(srow(*SHORTS[1]), srow(*SHORTS[2]), t*2-1); k = (a % 360)/360*SN; i = int(k) % SN; p, q = np.array(r[i]), np.array(r[(i+1) % SN]); o = p+(q-p)*(k-int(k)); n = np.array([(q-p)[1], -(q-p)[0], 0]); n = -n/np.linalg.norm(n)
    c = np.array([0, 742, o[2]]); n = n if n.dot(o-c) > 0 else -n; return o+n*d
def belt():
    m = Part('belt', 'belt', sm=.6, lim=40, w=w_leg, dens=1.2); A = [360*i/SN for i in range(SN)]
    ids = [m.add([on_shorts(a, t, d) for a in A]) for t, d in ((.1, -1), (.1, 2), (1.0, 2.2), (1.0, -1))]
    for a, b in zip(ids, ids[1:]+ids[:1]): m.skin(a, b)
    return m
def slab(m, P, N, d0, d1, bev=.0):
    """plate over the polygon P (points), from d0 to d1 along N, upper edge drawn in by bev"""
    P = np.array(P, float); N = np.array(N, float); N /= np.linalg.norm(N); c = P.mean(0); a = [P+N*d0, P+N*(d1-bev), P+(c-P)/np.linalg.norm(c-P, axis=1)[:, None]*bev+N*d1]; m.loft(a if bev else a[:2])
def loops():
    m = Part('loops', 'shorts', sm=0, w=w_leg, dens=1.5)
    for a0, a1, w in ((30.5, 27.5, 4.4), (144, 144.6, 4.6), (180, 180, 5), (216, 215.4, 4.6), (329.5, 332.5, 4.4)):
        row = []
        for t in (-.02, .35, .7, 1.16):
            a = a0+(a1-a0)*t; c = on_shorts(a, min(max(t, 0), 1), 0); r = on_shorts(a+2, min(max(t, 0), 1), 0); T = r-c; T /= np.linalg.norm(T); n = on_shorts(a, min(max(t, 0), 1), 1)-c; z = np.array([0, 0, (t-1)*21 if t > 1 else 0])
            row.append([c+z+T*w+n*-1.5, c+z+T*w+n*4.6, c+z-T*w+n*4.6, c+z-T*w+n*-1.5])
        m.loft(row)
    return m
def buckle():
    x0, x1, z0, z1 = -15.8, 19, 421.8, 445.2; m = Part('buckle', 'metal', sm=0, w=w_only('hips'), dens=2); o = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; i = [(x0+5.4, z0+5.4), (x1-5.6, z0+5.4), (x1-5.6, z1-5.4), (x0+5.4, z1-5.4)]
    y = lambda x, z: 681+abs(x-1.6)**2*.012; R = []
    for pts, d in ((o, 3), (o, -3.2), ([(x+(1 if x < 0 else -1), z+(1 if z < 430 else -1)) for x, z in o], -4.4), ([(x-(.8 if x < 0 else -.8), z-(.8 if z < 430 else -.8)) for x, z in i], -4.4), (i, -3.4), (i, 0)): R.append([(x, y(x, z)+d, z) for x, z in pts])
    m.loft(R, caps=(1, 0)); p = Part('plate', 'plate', w=w_only('hips'), dens=2); p.loft([[(x, y(x, z)+d, z) for x, z in i] for d in (2, -1.6)]); s = Part('pin', 'metal', w=w_only('hips'), dens=2); s.loft([[(x0+7.6+a, y(0, 0)+d, 433.5+b) for a, b in ((-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1))] for d in (0, -2.8)])
    return [m, p, s]

# ------------------------------------------------------------------ shoes
def splay(y): return 101.4+(778-y)*.150
SOLE = [(651.6, 7, 7), (655, 17, 17), (664, 26.6, 27), (680, 31.6, 32), (700, 32, 32), (735, 28.6, 29), (770, 27.6, 27), (788, 24, 24), (796.5, 16, 16), (799, 8, 8)]
def plan(tab, d=0.): return [(splay(y)+o-d*(o > 9), y+(d if y < 660 else -d if y > 794 else 0)) for y, i, o in tab]+[(splay(y)-i+d*(i > 9), y+(d if y < 660 else -d if y > 794 else 0)) for y, i, o in tab[::-1]]
UP = [(958, 655, 796.4, 28.6, 0), (949, 656.6, 797, 28.4, 0), (943, 659.6, 796.8, 27.2, .05), (938.5, 666, 796.4, 26.6, .2), (936, 680, 796, 26, .45), (929, 691.5, 795, 25, .75), (919, 707, 792.6, 24.4, .9), (907, 722, 790.6, 24.6, 1), (895, 731.5, 789, 24.8, 1), (884, 738, 791, 27, 1), (872.5, 748, 793.4, 28.4, 1)]
ST = [0, .025, .1, .24, .42, .6, .8, .94, 1]; LOW = [.26, .56, .88, 1, .95, .86, .86, .62, .3]; HIGH = [.22, .36, .53, .72, .9, 1, .96, .66, .3]
def uprow(z, f, b, h, t, d=0.):
    q = [(f+d+(b-f-2*d)*s, (l+(g-l)*t)*(h-d)) for s, l, g in zip(ST, LOW, HIGH)]; k = 1-.5*t
    return [(splay(y)*k+102.6*(1-k)+w, y, z) for y, w in q]+[(splay(y)*k+102.6*(1-k)-w, y, z) for y, w in q[::-1]]
def shoe_front(x, z):
    """front of the shoe upper at a height, and at an offset from its own middle"""
    U = UP[::-1]; i = next((k for k in range(len(U)-1) if U[k][0] <= z <= U[k+1][0]), len(U)-2); a, b = U[i], U[i+1]; t = (z-a[0])/(b[0]-a[0]); r = np.array(blend(uprow(*a), uprow(*b), min(1, max(0, t)))); n = len(ST); L = np.concatenate([r[n:][::-1], r[:n]]); f = np.concatenate([r[n:][::-1][:4][::-1], r[:4]]); f = f[np.argsort(f[:, 0])]; c = (f[3, 0]+f[4, 0])/2; return c+x, float(np.interp(c+x, f[:, 0], f[:, 1]))
def shoe():
    out = []; s = Part('sole', 'sole', sm=.15, lim=40, w=w_shoe); bot = lambda y, z: z-max(0, 664-y)*.25
    s.loft([[(x, y, z if z < 970 else bot(y, z)) for x, y in plan(SOLE, d)] for z, d in ((959.5, 6), (956.4, 1.6), (959, 0), (978.4, 0), (979, 2.5))]); out.append(s)
    u = Part('upper', 'shoe', sm=.3, lim=42, w=w_shoe, dens=1.25); R = [uprow(*r) for r in UP]; R += [uprow(868.6, 751, 791.6, 26, 1), uprow(869.6, 755, 787, 21.6, 1), uprow(886, 757, 785, 20.5, 1)]; u.loft(R); out.append(u)
    t = Part('tongue', 'shoe', sm=.1, w=w_shoe, dens=1.2); X = 103.5; box = lambda z, y0, y1, h, zb=None, b=4: [(X+h-b, y0, z), (X+h, y0+b, z), (X+h, y1, zb or z), (X-h, y1, zb or z), (X-h, y0+b, z), (X-h+b, y0, z)]
    t.loft([box(856.6, 730.6, 750, 14), box(859.6, 727.4, 752.5, 16.2, 861), box(884, 730.2, 754, 14.4), box(900, 727.6, 754, 13), box(912, 722, 752, 12)]); out.append(t)
    l = Part('laces', 'lace', sm=.1, w=w_shoe, dens=1.4)
    def lace(pts, h, up=2.6):
        rows = []; Q = [np.array(shoe_front(x, z)+(z,)) for x, z in pts]; Q = [q+np.array([0, -yo, 0]) for q, yo in zip(Q, [up*.3]+[up*.7]*(len(Q)-2)+[up*.3])]
        for i, q in enumerate(Q):
            T = Q[min(i+1, len(Q)-1)]-Q[max(i-1, 0)]; T /= np.linalg.norm(T); N = np.array([q[0]-102.6-(790-q[1])*.09, -26, -13.]); N -= T*N.dot(T); N /= np.linalg.norm(N); U = np.cross(N, T); U = U if U[2] < 0 else -U
            rows.append([q+U*h/2-N*3, q+U*h/2+N*.4, q+U*(h/2-1)+N*1.4, q-U*(h/2-1)+N*1.4, q-U*h/2+N*.4, q-U*h/2-N*3])
        l.loft(rows)
    band = [(X+17, 748, 887.4), (X+16.4, 734, 887.2), (X+9, 727.6, 887.6), (X, 727, 887.6), (X-9, 727.6, 887.6), (X-16.4, 734, 888.2), (X-17, 748, 889.6)]; B = np.array(band); rows = []
    for i, q in enumerate(B): T = B[min(i+1, 6)]-B[max(i-1, 0)]; T /= np.linalg.norm(T); N = np.array([T[1], -T[0], 0]); N = N if N.dot(q-np.array([X, 750, q[2]])) > 0 else -N; U = np.array([0, 0, -1.]); rows.append([q+U*4.2-N*4, q+U*4.2+N*.6, q+U*3+N*1.6, q-U*3+N*1.6, q-U*4.2+N*.6, q-U*4.2-N*4])
    l.loft(rows)
    lace([(17.6, 908), (10, 903.5), (3, 899.5), (-6, 896.8)], 7.6); lace([(-18, 909), (-10, 904), (-3, 900), (5, 896.8)], 7.4, 2.0)
    lace([(19, 921.5), (12, 917), (3, 914.4), (-8, 911.6)], 7.4); lace([(-18.6, 922.5), (-11, 917.5), (-3, 915), (7, 912.4)], 7.2, 2.0)
    lace([(9.6, 924.8), (0, 924), (-9.6, 925)], 6, 2.0); lace([(20, 935), (12, 931), (0, 929.6), (-11, 931), (-19, 935)], 7.4); out.append(l); return out

# ------------------------------------------------------------------ head
#  row: centre profile without nose, half width, y of the widest point, back, exponent
FACE = [(58, 738, 12, 750, 760, 2), (63, 728, 22, 750, 768, 2), (70, 716, 30, 750, 776, 2), (79, 705, 37, 748, 787, 2.05), (88, 693, 39.6, 747, 790, 2.1), (97, 686.4, 41, 746, 791, 2.1), (106, 683.6, 41.8, 746, 791, 2.05), (113, 683.4, 42, 746, 790, 2.02), (119, 684.6, 42, 746, 788, 2),
 (125, 686.4, 42, 746, 785, 2), (131, 688, 42, 746, 782, 2), (136, 688.4, 42, 746, 779, 2), (141, 688.2, 42, 746, 776, 1.95), (145.5, 687.8, 41.9, 746, 774, 1.9), (149.5, 687.4, 41.6, 746.5, 772, 1.85), (152.5, 687, 41.2, 747, 770, 1.8), (156, 686.4, 40.4, 747, 768, 1.75), (160, 685, 39, 746, 766, 1.7), (163.4, 684.6, 37.4, 744, 765, 1.7), (166.4, 685.4, 35.6, 741, 765, 1.7),
 (170, 685.6, 33, 737, 765, 1.7), (174, 687.2, 29.8, 731, 765, 1.72), (179, 688.6, 25.4, 723, 765, 1.8), (184, 689.4, 19.4, 713, 765, 1.9), (188, 691.4, 13.4, 705, 765, 2), (190.6, 695, 7.6, 701, 765, 2)]
NOSE = [(128, 0), (131, .5), (136, 3), (141, 7.6), (145.5, 11.2), (149.5, 13.6), (152.5, 11), (156, 5.2), (160, 1.2), (163.4, 0)]
LIPS = [(156, 0), (160, .4), (163.4, 2.2), (166.4, 1.2), (170, 1.8), (174, .4), (179, 0)]
COLS = [0, 3.4, 6.6, 9.4, 13, 18, 23.5, 29, 34, 38, 40.8, 42]
def face_y(x, row):
    z, P, W, cy, bk, p = row; u = min(1, abs(x)/W); y = P+(cy-P)*(1-(1-u**p)**(1/p)); n = lin(NOSE, z); a = abs(x)
    if n: w = lin([(131, 5.5), (141, 7), (149.5, 10.4), (154, 10), (160, 7)], z); y -= n*(1-step(w*.18, w, a))
    l = lin(LIPS, z)
    if l: y -= l*max(0, 1-(a/16)**2)
    if 104 < z < 146: y += 2.6*math.exp(-((a-20)/8)**2-((z-126)/8)**2)+8.2*math.exp(-((a-10.5)/6)**2-((z-127)/11)**2)-1.1*math.exp(-((a-22)/11)**2-((z-108.5)/5)**2)   # eye socket below the brow
    return y
def jaw(y, z): return 13*step(712, 768, y)*step(150, 184, z)   # the lower edge of the jaw rises towards the ear
def face():
    m = Part('face', 'face', 'head', sm=1, lim=75, w=w_only('head'), tex='face'); rows = []
    for r in FACE:
        z, P, W, cy, bk, p = r; q = [(c*W/42, face_y(c*W/42, r), z) for c in COLS]; h = min(W, 17)
        back = [(W-(W-h)*.25, cy+(bk-cy)*.3, z), (W-(W-h)*.6, cy+(bk-cy)*.65, z), (h*.8, bk-1.5, z), (0, bk, z)]; half = q+back; rows.append(half+[(-x, y, z) for x, y, z in half[-2:0:-1]])
    rows = [[(x, y, z-jaw(y, z)) for x, y, z in r] for r in rows]; ids = m.loft(rows, caps=(1, 0)); m.cap(ids[-1], (0, 722, 187)); return m
EAR = [(751, 131, 46.4), (755, 125, 49.4), (761.5, 121.8, 53.4), (768, 124.6, 57), (771.8, 132, 59), (771.6, 141, 58.4), (768, 149, 55), (762, 155.6, 49.6), (755, 158.2, 45), (747, 156.4, 38), (747.6, 148, 39.6), (749, 139, 42)]
EAR = [(760+(y-760)*.95, 140+(z-140)*.93, x-.5) for y, z, x in EAR]
def ear():
    m = Part('ear', 'ear', 'head', sm=.75, lim=65, w=w_only('head'), tex='body', dens=2.2); E = np.array([(x, y, z) for y, z, x in EAR]); c = np.array([48, 759.5, 141.]); n = np.array([.62, -.78, 0.])
    A = c+(E-c)*.80+n*.8; B = c+(E-c)*.60-n*1.6; b1 = E+[-1.6, 2.4, 0]; b2 = c+(E-c)*.8+[-7, 6, 0]; b3 = c+(E-c)*.5+[-13, 6, 0]
    ids = m.loft([b3, b2, b1, E, A, B]); return m

# ------------------------------------------------------------------ hair
XF = 297.5   # column of the front drawing that is the middle of the head
def hair():
    out = []
    for name in H.LOBES:
        m = Part(name, 'hair', 'head', w=w_lock if name in H.LOCKS else w_tail if name in ('tail', 'knot') else w_only('head')); v, f, g, _, t = H.solid(name); m.add(v); m.f = list(f); m.g = dict(enumerate(g)); m.tone = t; out.append(m)
    return out
def tie():
    m = Part('tie', 'tie', 'head', sm=.8, lim=70, w=w_only('head')); m.loft([H.rim(d, H.RR+r, 20) for d, r in ((-5, -10), (-7.6, -6.4), (-7, -2.8), (-4, -.5), (0, 0), (4, -.5), (7, -2.8), (7.6, -6.4), (5, -10))]); return m

def parts():
    P = [torso(), shorts(), belt(), loops()]+buckle()+[face()]+hair()+[tie()]; left = [arm()]+hand()+cuff()+[leg(), fringe()]+shoe()+[ear()]
    out = P
    for p in left: q = p.mirrored(); q.src = p; out += [p, q]
    return out

# ------------------------------------------------------------------ joints, same names and hierarchy as the player: (parent, head, tail, middle line)
J = {'hips': (None, (0, 748, 468), (0, 736, 414), 'body'), 'spine': ('hips', (0, 736, 414), (0, 728, 346), 'body'), 'chest': ('spine', (0, 728, 346), (0, 752, 236), 'body'), 'neck': ('chest', (0, 758, 224), (0, 752, 184), 'body'), 'head': ('neck', (0, 752, 182), (0, 745, 50), 'body'),
 'hair1': ('head', (-40, 700, 72), (-60, 682, 160), 'head'), 'hair2': ('head', (0, 797, 56), (0, 822, 190), 'head'), 'clav.L': ('chest', (14, 756, 240), (76, 770, 246), 'body'), 'arm.L': ('clav.L', (80, 771, 252), (124, 783, 378), 'arm'), 'fore.L': ('arm.L', (124, 783, 378), (170, 777, 500), 'arm'),
 'hand.L': ('fore.L', (170, 777, 500), (187, 777, 544), 'arm'), 'fing.L': ('hand.L', (187, 777, 544), (168, 770, 600), 'arm'), 'thumb.L': ('hand.L', (163, 765, 516), (156, 746, 568), 'arm'), 'thigh.L': ('hips', (53, 748, 482), (73.5, 746, 692), 'body'), 'shin.L': ('thigh.L', (73.5, 746, 692), (101, 764, 880), 'body'),
 'foot.L': ('shin.L', (101, 764, 880), (117, 694, 962), 'body'), 'toe.L': ('foot.L', (117, 694, 962), (123, 654, 966), 'body')}
ORDER = ['hips', 'spine', 'chest', 'neck', 'head', 'hair1', 'hair2', 'clav.L', 'arm.L', 'fore.L', 'hand.L', 'fing.L', 'thumb.L', 'thigh.L', 'shin.L', 'foot.L', 'toe.L']
def bones():
    out = {}
    for k in ORDER: p, a, b, c = J[k]; out[k] = (p, world(a, c), world(b, c))
    for k in ORDER:
        if k.endswith('.L'): p, a, b, c = J[k]; f = lambda q: world((-q[0], q[1], q[2]), c); out[k[:-1]+'R'] = (p[:-1]+'R' if p.endswith('.L') else p, f(a), f(b))
    return out
