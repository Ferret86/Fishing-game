"""Hair of the blonde character. Every lobe is one convex body spanned by a few hand-picked corners, and the lobes run deep into each other:
there are no open edges, slits or thin sheets, and every crease is a clean cut between two solids. Units as in blonde_shape.py: x = her left, y = column of
the side drawing, z = row. Facets that nearly share a direction become one plane; every plane has one flat colour."""
import math
import numpy as np
from scipy.spatial import ConvexHull

def both(*pts): return [(s*x, y, z) for x, y, z in pts for s in ((1, -1) if x else (1,))]
RC, RA, RR = np.array([0, 786.8, 63.2]), np.array([0, .74, -.67])/math.hypot(.74, .67), 21.2   # the tie: middle, axis (up and back), radius
RU = np.cross(RA, [1, 0, 0])
def rim(d, r, n, ph=0.): return [tuple(RC+RA*d+np.array([1, 0, 0])*r*math.sin(2*math.pi*(i+ph)/n)+RU*r*math.cos(2*math.pi*(i+ph)/n)) for i in range(n)]

LOBES = dict(
 # top and sides of the head: the rows are the edges of the drawn planes, each sweeping from the hairline back to the tie
 crown=both((0, 733, 48.2), (0, 757, 48.2), (13, 713, 59), (18, 733, 51.4), (20, 757, 52.6),
            (43.6, 763, 66), (19, 710.4, 79.4),
            (56, 746, 95.6), (47, 783, 87),
            (32, 713.4, 84.6), (38, 721, 93), (43.6, 732, 109), (54.6, 763, 114), (46, 789, 104),
            (44.4, 737, 122), (48, 764, 129), (40, 788, 130), (17, 801, 122))+rim(-6, 16, 10),
 burn=both((43, 733, 108), (42.9, 737, 135), (42.6, 744.6, 136), (36, 741, 144), (48, 758, 129), (52, 761, 112), (30, 757, 110)),
 nape=both((40, 766, 108), (33, 784, 108), (12, 794, 108), (48.8, 764.4, 131.6), (41, 789.4, 132.6), (17.6, 803, 124.6), (40, 786, 142), (17, 798, 140), (38.6, 758, 156), (31, 763.6, 165.6), (16, 771.6, 176), (13, 787, 160)),
 # the fringe, all of it on her right of the parting: outer sweep, front lock, the bridge between parting and front lock, narrow lock below
 sweep=[(14, 712, 59), (5, 724, 51.2), (13, 727, 57), (4, 762, 52), (-16, 772, 84), (-9, 742, 46), (-34, 738, 47.8), (-47, 730, 53), (-61, 722, 73), (-74, 706, 101), (-72, 704, 126), (-68, 698, 142), (-66, 694, 152),
        (-9, 700, 59.6), (-34, 686, 60), (-52, 676, 77), (-63, 674, 100), (-46, 764, 66), (-57.6, 756, 97), (-55.6, 750, 116), (-48, 744, 131), (-16, 724, 72), (-36, 718, 100), (-46, 716, 128)],
 front=[(-6, 690, 57), (-30, 673, 64.6), (-47, 663.6, 84), (-58, 657, 104), (-64, 663, 128), (-67, 674, 150), (-66, 682, 163),
        (-1, 687, 68), (-10, 673.6, 80), (-22, 656, 103.6), (-36, 660, 120), (-50, 666.4, 136), (-59, 674, 149), (-6, 700, 74), (-17, 694, 98), (-34, 696, 122), (-54, 696, 146), (-40, 704, 84)],
 bridge=[(14, 728, 54), (22, 724, 76), (15.6, 709, 58), (19.4, 709.6, 79.6), (12, 702, 58.6), (12.6, 700.6, 73), (-6, 690.4, 57), (-1.4, 687, 68.6), (-15, 695, 60), (-10, 688, 74), (-14, 710, 60), (4, 712, 81), (-14, 704, 82)],
 strand=[(-60, 712, 118), (-44, 710, 118), (-42, 744, 118), (-57, 748, 118), (-58.6, 705.6, 142), (-45, 707, 142), (-43, 738, 142), (-56, 738, 142), (-53.6, 708.4, 166), (-45.4, 709.4, 166), (-46, 728, 166), (-47, 716, 188)])
def wrap(pts, rx=77, rf=104, mid=763, n=2.5):
    """lays the fringe around the head: a corner may reach far to the side or far to the front, not both, or it sticks out like the peak of a cap"""
    return [(x, max(y, mid-rf*(1-min(abs(x)/rx, .985)**n)**(1/n)) if x < 0 else y, z) for x, y, z in pts]
for k in ('sweep', 'front', 'strand'): LOBES[k] = wrap(LOBES[k])
# the ponytail: two bodies described by lines that run along the hair, from its top middle (line 0) round to its underside. Narrow in the ring it swells at once
# to the broad crown above and behind it; the hanging strand comes out below the crown and has the outline of a drop.
def lines(rows):
    at = {}
    for k, r in enumerate(rows):
        for x, y, z in r:
            for q in both((x, y, z)): at[q] = k
    return at
def spoke(a, d=2, r=13): q = RC+RA*d+np.array([1, 0, 0])*r*math.sin(math.radians(a))+RU*r*math.cos(math.radians(a)); return tuple(float(v) for v in q)
KNOT = lines([[spoke(0), (0, 796, 36), (0, 811, 32.6), (0, 830, 45), (0, 845, 59.6), (0, 847, 74)],
              [spoke(36), (15, 808, 35), (14, 829, 46.4), (11, 842.4, 61.4)],
              [spoke(72), (27, 811, 41), (23, 829, 53), (12, 841, 67)],
              [spoke(104), (31.6, 812, 48.8), (14.6, 832, 61.2)],
              [spoke(150), (12, 811, 58), (9.6, 832, 73), (6, 844, 84), (4, 815, 76)]])
TAIL = lines([[(0, 841, 57), (0, 852.4, 76), (8.4, 849.6, 80), (10, 856, 99), (9.4, 853, 126), (7.6, 845, 154), (5.2, 837, 177)],
              [(8, 840, 61.6), (16, 846, 80), (24, 846, 110), (24, 842.6, 138)],
              [(11, 818, 58), (19.6, 822, 80), (31, 824, 112), (34.4, 822, 138), (26.6, 818, 175)],
              [(9, 802, 60), (17, 804, 82), (26, 805, 112), (28, 803, 138), (20.4, 804, 174)],
              [(6, 791, 72), (9, 789, 100), (11, 790, 132), (9, 787, 158), (7, 790, 178), (4, 799, 200), (0, 819, 227.6)]])
LOBES.update(knot=list(KNOT), tail=list(TAIL))
BANDS = dict(knot=lambda p: KNOT[p], tail=lambda p: TAIL[p])
LOCKS = ('sweep', 'front', 'bridge', 'strand')
# tone of a lobe, and of single planes chosen by their direction: log of the brightness
TONE = dict(crown=0, burn=-.1, nape=-.15, sweep=0, front=.05, bridge=-.02, strand=-.12, knot=.06, tail=.06)

# rows of the crown, from the middle of the head down to the ears: the bands between two rows are the sweeping planes of the drawing
ROWS = ((0, 733), (0, 757), (13, 713), (18, 733), (20, 757)), ((43.6, 763), (19, 710.4)), ((56, 746), (47, 783), (32, 713.4)), ((38, 721), (43.6, 732), (54.6, 763), (46, 789)), ((44.4, 737), (48, 764), (40, 788), (17, 801))
def row(p):
    for i, r in enumerate(ROWS):
        if (abs(p[0]), p[1]) in r: return i
    return 1 if p[2] < 62 else 1.5   # at the tie
def hull(pts, band=None):
    """closed convex body: corners, triangles facing outwards, plane number of every triangle"""
    p = np.array(pts, float); q = p*[1, 1, -1]; h = ConvexHull(q); used = sorted({k for s in h.simplices for k in s}); at = {k: i for i, k in enumerate(used)}; T, N, A = [], [], []
    for s, e in zip(h.simplices, h.equations):
        a, b, c = q[s]; n = np.cross(b-a, c-a); T.append(tuple(at[k] for k in (s if n@e[:3] > 0 else s[::-1]))); N.append(e[:3]); A.append(np.linalg.norm(n)/2)
    N = np.array(N); A = np.array(A); g = list(range(len(T))); nb = [(i, j) for i in range(len(T)) for j in h.neighbors[i] if i < j]
    kin = [None]*len(T)
    if band:
        for i, s in enumerate(h.simplices): b = sum(band(tuple(pts[k])) for k in s)/3; kin[i] = (math.floor(b), p[s, 0].mean() > 0) if b or band is row else -1   # -1: the middle plane
    M = {i: N[i]*A[i] for i in g}   # join neighbours that nearly share a direction, flattest pair first
    for i, t in enumerate(h.simplices):   # a needle of a triangle never gets a colour of its own: it joins the plane behind its longest edge
        e = [np.linalg.norm(q[t[k-1]]-q[t[k-2]]) for k in range(3)]; k = int(np.argmax(e))
        if 2*A[i]/e[k] < .8:
            a, b = g[h.neighbors[i][k]], g[i]
            if a != b: M[a] = M[a]+M[b]; g = [a if v == b else v for v in g]
    while True:
        best = None
        for i, j in nb:
            a, b = g[i], g[j]
            if a == b: continue
            d = math.degrees(math.acos(min(1, (M[a]/np.linalg.norm(M[a]))@(M[b]/np.linalg.norm(M[b])))))/((BAND if band is row else 44) if band and kin[i] == kin[j] else JOIN)
            if best is None or d < best[0]: best = (d, a, b)
        if best is None or best[0] > 1: break
        _, a, b = best; M[a] = M[a]+M[b]; g = [a if k == b else k for k in g]
    ids = sorted(set(g)); C = [np.average([q[list(s)].mean(0)*[1, 1, -1] for s, k in zip(h.simplices, g) if k == e], 0, [a for a, k in zip(A, g) if k == e]) for e in ids]
    return p[used], T, [ids.index(k) for k in g], [M[k]/np.linalg.norm(M[k]) for k in ids], C
JOIN, BAND = 9, 34
def ramp(a, b, x): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
def tone(name, n, c):
    """n: direction of the plane (z up), c: its middle. Lighter on top, darker towards the nape and where hair lies against the head"""
    t = TONE[name]+.22*(n[2]-.4)
    if name in ('crown', 'burn', 'nape'):
        t -= .62*ramp(76, 150, c[2])
        if name == 'nape' and n[2] > .1: t -= .5   # the narrow step under the edge of the crown
        if name != 'nape': t += dict(burn=.5, crown=.18)[name]*ramp(0, .5, -n[2])   # its lower end runs into the skin, no edge there
    elif name in ('tail', 'knot'): t -= .16*ramp(95, 170, c[2]); t += .14*ramp(.5, .9, n[1])-.5*ramp(.15, .5, -n[1])*(name == 'tail')-.13*ramp(.25, .45, n[1])*(1-ramp(.7, .85, n[1]))
    else: t -= .16*ramp(90, 130, c[2])
    return t-(0 if name in ('crown', 'burn', 'knot') else .3)*ramp(.25, .6, -n[2])
def solid(name): v, f, g, n, c = hull(LOBES[name], row if name == 'crown' else BANDS.get(name)); return v, f, g, n, [tone(name, a, b) for a, b in zip(n, c)]
