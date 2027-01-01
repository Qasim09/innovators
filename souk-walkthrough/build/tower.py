"""The Souk tower, garden, road and the surrounding city, on the footprint of the V7 layout sheets with the look of the project renders, on its real plot.
x runs along the road front (y=0). Run: python tower.py [size] [samples] [--view]"""
import sys, math, pickle, numpy as np
from lib import *
import furn as fu
from sky import SUN
args = [a for a in sys.argv[1:] if not a.startswith('-')]; SIZE = int(args[0]) if args else 4096; SPP = int(args[1]) if len(args) > 1 else 96
M = dict(white=('#ebe7df',0), white2=('#d9d4ca',0), dark=('#2f2d2c',0), dark2=('#46423f',0), slab=('#3a3735',0), blackm=('#1b1a19',0), walnut=('#7b5a40',0), soffit=('#a5835f',0), brass=('#b98d4f',0), wallin=('#cdbda6',0),
  win=('#ffc68a',1.15), winc=('#ffc68a',1.15), podwin=('#ffc27e',2.6), podwinc=('#ffc27e',2.6), cove=('#ffcf98',14), sign=('#ffe9cc',7), lamp=('#ffd9a6',30), glassr=('#ffffff',0), roofl=('#c9c0b2',0),
  grass=('#5b7038',0), paving=('#b3a491',0), brick=('#9a6650',0), road=('#4a4a4c',0), kerb=('#b9b4aa',0), water=('#23413f',0), line=('#e6e2d6',0), soil=('#3a2d22',0), rock=('#8f8678',0), pool=('#3d8f98',0), deck=('#927154',0), linen=('#ece6da',0), screen=('#22282a',0),
  car1=('#16181b',0), car2=('#c9c9c6',0), car3=('#5b1f1d',0), carg=('#15191c',0), head=('#fff1d2',22), tail=('#ff3a22',9), charcoal=('#34322f',0), rattan=('#a87b4e',0), ceramic=('#e9e4da',0),
  leaf=('#4f7034',0), leaf2=('#5f7a35',0), leafp=('#b06f98',0), leafstem=('#5a6236',0), bark=('#5a4636',0))
sc = reset(WORK+'/sky.exr', 1.15, SPP); k = Kit(M); rnd = random.Random(3)
Z0, FH, N = 11.4, 3.5, 7; ROOF = Z0+FH*N; LX, LY = 64.6, 40.8
def panel(x0, x1, proj, seed, rows=range(N), glassy=1.35, cells=2, green=True):
    """white picture-frame bay facing -y in local space; proj = how far it stands out"""
    r = random.Random(seed); y = -proj; z0 = Z0+FH*rows[0]; z1 = Z0+FH*(rows[-1]+1); t = .34
    k.box('white', x0, y, z0-.25, x0+t, glassy, z1); k.box('white', x1-t, y, z0-.25, x1, glassy, z1); k.box('white', x0, y, z1, x1, glassy, z1+.3); k.box('white', x0, y, z0-.25, x1, glassy, z0)
    side = r.random() < .5
    for i in rows:
        a, b = Z0+FH*i, Z0+FH*(i+1)
        if i > rows[0]: k.box('white', x0+t, y, a-.16, x1-t, glassy, a+.12)
        side = not side; w = x1-x0-2*t; cut = [x0+t]; q = r.uniform(.28, .36)
        if cells == 2: cut += [x0+t+w*(q if side else 1-q)]
        elif cells == 3: cut += [x0+t+w*(.22 if side else .46), x0+t+w*(.54 if side else .78)]
        cut += [x1-t]
        for j in range(len(cut)-1):
            u0, u1 = cut[j], cut[j+1]
            if j: k.box('white', u0-.13, y, a+.12, u0+.13, glassy, b-.16)
            u0 += .13 if j else 0; u1 -= .13 if j < len(cut)-2 else 0; ww = u1-u0
            wood = ww < 2.6; k.box('win', u0, glassy-.05, a+.1, u1, glassy, b-.1); k.box('soffit', u0, y+.1, b-.19, u1, glassy-.05, b-.165)
            if wood: k.box('walnut', u0, glassy-.35, a+.12, u0+ww*.42, glassy-.06, b-.16)
            n = max(1, round(ww/1.25))
            for m in range(n+1): X = u0+ww*m/n; k.box('blackm', X-.035, glassy-.12, a+.1, X+.035, glassy-.05, b-.1)
            k.box('blackm', u0, glassy-.12, b-.62, u1, glassy-.05, b-.56); k.box('glassr', u0, y+.12, a+.12, u1, y+.14, a+1.05); k.box('blackm', u0, y+.10, a+1.05, u1, y+.16, a+1.09)
            if green and r.random() < (.75 if ww > 2.6 else .45):
                L = min(ww*.6, 2.4); cx = (u1-L/2-.1) if r.random() < .6 else (u0+L/2+.1); k.box('white2', cx-L/2, y+.18, a+.12, cx+L/2, y+.55, a+.55); hedge(cx-L/2, cx+L/2, y+.2, y+.55, a+.5, .55, r, 'leaf2' if r.random() < .5 else 'leaf', 26)
def hedge(x0, x1, y0, y1, z, h, r, mat='leaf', dens=22, hang=0, size=.3):
    n = int((x1-x0)*max(.5, (y1-y0))*dens); P = []
    for _ in range(n):
        x = r.uniform(x0, x1); y = r.uniform(y0-.12, y1+.12); q = r.random(); P.append(((x, y, z+h*q*(.7+.3*math.sin(x*2.3))), ((r.random()-.5), (y-(y0+y1)/2)*2, .7)))
    if hang:
        for _ in range(int((x1-x0)*dens*.7)): x = r.uniform(x0, x1); d = r.random()**1.4*hang*(.55+.45*math.sin(x*1.7+math.sin(x*.6)*3)); P.append(((x, y0-.12-.1*r.random(), z-d), (0, -1, -.3)))
    k.leaves(mat, P, size, r)
def tree(x, y, z, h, r, mat='leaf', n=520, size=.55):
    with k.push(x, y, z, r.uniform(0, 360)):
        k.tube('bark', [(0, 0, 0), (.05*h*.2, 0, h*.25), (0, .03*h*.3, h*.5)], .028*h, 7)
        blobs = [(0, 0, h*.72, h*.27)]
        for i in range(5): a = i*1.257+r.random(); d = h*r.uniform(.16, .24); zz = h*r.uniform(.52, .78); blobs.append((d*math.cos(a), d*math.sin(a), zz, h*r.uniform(.14, .2))); k.tube('bark', [(0, 0, h*.38), (d*.6*math.cos(a), d*.6*math.sin(a), zz-h*.08)], .012*h, 5)
        P = []; S = sum(b[3]**2 for b in blobs)
        for bx, by, bz, br in blobs:
            for _ in range(int(n*br*br/S)):
                a = r.uniform(0, 6.2832); c = r.uniform(-.75, 1); s = math.sqrt(1-min(1, c*c)); q = br*r.uniform(.72, 1.05); P.append(((bx+q*s*math.cos(a), by+q*s*math.sin(a), bz+q*c*.85), (s*math.cos(a), s*math.sin(a), c+.25)))
        k.leaves(mat, P, size, r, .15)
def sweep(mat, loops):
    """closed tubes between 2D loops: loops = list of [(x, z)...] with y"""
    n = len(loops[0][0]); v = [(p[0], y, p[1]) for pts, y in loops for p in pts]; f = []
    for a in range(len(loops)):
        b = (a+1) % len(loops)
        for i in range(n): j = (i+1) % n; f.append((a*n+i, a*n+j, b*n+j, b*n+i))
    # flat shaded across the section, smooth along it: split by strip
    for a in range(len(loops)):
        b = (a+1) % len(loops); sv = v[a*n:a*n+n]+v[b*n:b*n+n]; k.add(mat, sv, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], True)
def rr(hw, z0, z1, r, n=14):
    P = []
    for cx, cz, a0 in ((hw-r, z0+r, -90), (hw-r, z1-r, 0), (-hw+r, z1-r, 90), (-hw+r, z0+r, 180)):
        for i in range(n+1): a = math.radians(a0+90*i/n); P.append((cx+r*math.cos(a), cz+r*math.sin(a)))
    return P
def capsule(sign=True):
    zb, zt = 8.9, 37.6; hw = 5.45; r = random.Random(9)
    k.box('white', -6.36, 0, 8.6, 6.36, .8, ROOF+1.1); k.box('dark', -5.0, -.03, 9.3, 5.0, .05, 37.0)
    o, i1, i2 = rr(hw, zb, zt, 4.6), rr(hw-.62, zb+.62, zt-.62, 4.0), rr(hw-1.5, zb+1.5, zt-1.5, 3.1)
    sweep('white', [(o, .1), (rr(hw-.1, zb+.1, zt-.1, 4.5), -1.05), (rr(hw-.2, zb+.2, zt-.2, 4.4), -1.15), (rr(hw-.5, zb+.5, zt-.5, 4.1), -1.15), (i1, -1.05), (i1, .1)])
    sweep('dark2', [(rr(hw-.6, zb+.6, zt-.6, 4.0), -.35), (rr(hw-.62, zb+.62, zt-.62, 4.0), -.72), (rr(hw-1.46, zb+1.46, zt-1.46, 3.15), -.62), (i2, -.45), (i2, .1)])
    cy, R0 = 3.0, 4.95; am = math.degrees(math.asin(3.9/R0)); a0, a1 = -90-am, -90+am; b, t = 10.6, 36.0
    lv = [b]+[Z0+FH*i for i in range(1, N)]+[t]
    k.lathe('winc', [(R0-.12, b), (R0-.12, t)], 26, 0, cy, 0, True, a0, a1)
    for z in lv: k.lathe('slab', [(R0-.2, z-.28), (R0+.1, z-.28), (R0+.14, z-.24), (R0+.14, z+.20), (R0+.1, z+.24), (R0-.2, z+.24)], 26, 0, cy, 0, False, a0, a1)
    for i in range(N):
        za, zc = lv[i]+.24, lv[i+1]-.28; n = 15
        for j in range(n):
            a = math.radians(a0+(a1-a0)*(j+.5+.22*(r.random()-.5))/n); lo = za+(0 if r.random() < .6 else r.uniform(.1, .9)); hi = zc-(0 if r.random() < .6 else r.uniform(.1, .9))
            with k.push(R0*math.cos(a)+.12*math.cos(a), cy+(R0+.12)*math.sin(a), 0, math.degrees(a)): k.box('white', -.13, -.075, lo, .15, .075, hi)
        for j in range(9): a = math.radians(a0+(a1-a0)*(j+.5)/9); k.box('blackm', (R0-.08)*math.cos(a)-.03, cy+(R0-.08)*math.sin(a)-.03, za, (R0-.08)*math.cos(a)+.03, cy+(R0-.08)*math.sin(a)+.03, zc)
    # drum of glass at street level with its white skirt canopy
    pc = 2.6; k.lathe('podwinc', [(6.0, .15), (6.0, 7.3)], 36, 0, pc, 0, True, 188, 352); k.lathe('slab', [(6.1, 0), (6.1, .3)], 36, 0, pc, 0, True, 188, 352)
    for z in (2.9, 5.2): k.lathe('blackm', [(6.02, z-.04), (6.1, z-.04), (6.1, z+.04), (6.02, z+.04)], 36, 0, pc, 0, False, 188, 352)
    for j in range(27): a = math.radians(188+164*j/26); w = .1 if j % 5 == 0 else .035; k.box('blackm', 6.05*math.cos(a)-w, pc+6.05*math.sin(a)-w, 0, 6.05*math.cos(a)+w, pc+6.05*math.sin(a)+w, 7.3)
    k.lathe('white', [(5.9, 7.25), (7.5, 7.32), (7.75, 7.42), (7.7, 7.58), (6.9, 7.95), (6.2, 8.5), (5.7, 9.0), (0, 9.0)], 44, 0, pc, 0, True, 180, 360); k.lathe('cove', [(6.7, 7.285), (6.62, 7.28)], 44, 0, pc, 0, False, 190, 350)
    # halo canopy over the roof
    k.lathe('white', [(4.7, 38.95), (6.9, 38.95), (7.15, 39.12), (6.95, 39.42), (4.75, 39.42), (4.6, 39.2), (4.7, 38.95)], 56, 0, 1.6); k.lathe('cove', [(5.2, 38.945), (5.1, 38.945)], 56, 0, 1.6, 0, False)
    for a in (200, 270, 340, 60, 120): k.cyl('dark', 5.6*math.cos(math.radians(a)), 1.6+5.6*math.sin(math.radians(a)), ROOF, 39, .11, seg=10)
    if sign:
        k.box('dark2', -2.35, -2.42, 9.75, 2.35, -2.0, 11.55, .03, 1)
        for txt, sz, x, z in (('The', .74, -.30, 10.98), ('Souk', 1.55, 0, 9.98)):
            cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.size = sz; cu.extrude = .05; cu.align_x = 'CENTER'; cu.resolution_u = 4
            try: cu.font = bpy.data.fonts.load(WORK+'/marcellus.ttf')
            except Exception as e: print('font', e)
            o = bpy.data.objects.new('t', cu); sc.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            k.add('sign', [(v.co.x+x, -2.47-v.co.z, z+v.co.y) for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); bpy.data.objects.remove(o)
# ---------------------------------------------------------------- body
# the footprint is the one on the floor plan sheets; the middle is open: an 81 x 44 ft courtyard from the 3rd floor up, and below it the 54 x 28 ft atrium down to the ground
from geo import BODY, PLOT, ROAD, xy
from shapely.geometry import Polygon, box as sbox
CX0, CX1, CY0, CY1 = 20.6, 45.7, 13.6, 27.2; AX0, AX1, AY0, AY1 = 29.8, 44.4, 18.0, 26.0; ZC = Z0+FH; NE = len(BODY)
import mapbox_earcut as earcut
def flat(mat, P, z0, z1, top=None):      # like Kit.poly, but safe for outlines with inward corners
    P = [tuple(map(float, p)) for p in P]; P = P if Polygon(P).exterior.is_ccw else P[::-1]; n = len(P); v = np.array(P); t = earcut.triangulate_float64(v, np.array([n], np.uint32)).reshape(-1, 3).tolist()
    t = [q if (v[q[1]][0]-v[q[0]][0])*(v[q[2]][1]-v[q[0]][1])-(v[q[1]][1]-v[q[0]][1])*(v[q[2]][0]-v[q[0]][0]) > 0 else q[::-1] for q in t]; k.add(top or mat, [(*p, z1) for p in P], [tuple(q) for q in t])
    if z1 > z0: k.add(mat, [(*p, z) for z in (z0, z1) for p in P], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)])
k.poly = flat
def inset(d):      # move every side in by its own distance
    d = d if isinstance(d, (list, tuple)) else [d]*NE; L = []
    for i in range(NE): a, b = np.array(BODY[i]), np.array(BODY[(i+1) % NE]); t = (b-a)/np.linalg.norm(b-a); L.append((a+np.array([-t[1], t[0]])*d[i], t))
    O = []
    for i in range(NE): (p, t), (q, u) = L[i-1], L[i]; s_ = np.linalg.solve(np.c_[t, -u], q-p)[0]; O.append(tuple((p+t*s_).tolist()))
    return O
def side(i, P=BODY): a, b = P[i], P[(i+1) % NE]; return k.push(a[0], a[1], 0, math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))), math.dist(a, b)
def holed(mat, P, z0, z1, hole, top=None):
    a, b, p, q = hole; B = Polygon(P)
    for c in (sbox(-99, -99, 199, p), sbox(-99, q, 199, 199), sbox(-99, p, a, q), sbox(b, p, 199, q)):
        g = B.intersection(c)
        for h in getattr(g, 'geoms', [g]):
            if h.geom_type == 'Polygon' and h.area > .01: k.poly(mat, list(h.exterior.coords)[:-1], z0, z1, *([top] if top else []))
CH, AH = (CX0, CX1, CY0, CY1), (AX0, AX1, AY0, AY1); grow = lambda h, d: (h[0]-d, h[1]+d, h[2]-d, h[3]+d); core = inset(1.4)
holed('dark2', core, ZC-.3, ROOF, grow(CH, 1.4)); holed('dark2', core, Z0-.3, ZC-.3, grow(AH, 2.4)); holed('white', BODY, Z0-.55, Z0-.3, AH); holed('white', BODY, ROOF, ROOF+.3, CH, 'roofl')
# courtyard: balconies on all four sides, a planted terrace round the glass roof of the atrium
for (x, y, a, L, sd) in ((CX0, CY1, 0, CX1-CX0, 41), (CX1, CY0, 180, CX1-CX0, 43), (CX0, CY0, 90, CY1-CY0, 45), (CX1, CY1, -90, CY1-CY0, 47)):
    with k.push(x, y, 0, a):
        n = 3 if L > 20 else 1; w = L/n
        for j in range(n): panel(j*w, (j+1)*w, 0, sd+j, range(1, N), cells=3 if n > 1 else 2)
        k.box('white', 0, -.05, ROOF-.1, L, 1.5, ROOF+.31)
for P in ([(CX0-1.4, CY0-1.4), (CX1+1.4, CY0-1.4), (CX1+1.4, AY0), (CX0-1.4, AY0)], [(CX0-1.4, AY1), (CX1+1.4, AY1), (CX1+1.4, CY1+1.4), (CX0-1.4, CY1+1.4)], [(CX0-1.4, AY0), (AX0, AY0), (AX0, AY1), (CX0-1.4, AY1)], [(AX1, AY0), (CX1+1.4, AY0), (CX1+1.4, AY1), (AX1, AY1)]): k.poly('white', P, ZC-.3, ZC+.02, 'roofl')
for a, b, c, d in ((AX0-.35, AY0-.35, AX1+.35, AY0), (AX0-.35, AY1, AX1+.35, AY1+.35), (AX0-.35, AY0, AX0, AY1), (AX1, AY0, AX1+.35, AY1)): k.box('white', a, b, ZC, c, d, ZC+.55)
for i in range(7): x = AX0+(AX1-AX0)*i/6; k.box('blackm', x-.05, AY0, ZC+.42, x+.05, AY1, ZC+.55)
for i in range(4): y = AY0+(AY1-AY0)*i/3; k.box('blackm', AX0, y-.05, ZC+.42, AX1, y+.05, ZC+.55)
k.box('glassr', AX0, AY0, ZC+.56, AX1, AY1, ZC+.58)
for x, y in ((22.6, 15.2), (22.6, 24.8), (26.2, 20.5), (33, 15.2), (41.5, 15.2)): k.box('white2', x-.8, y-.8, ZC, x+.8, y+.8, ZC+.6); tree(x, y, ZC+.5, 3.8, rnd, 'leaf', 210, .36)
for a, b, y in ((24.5, 31, 15.2), (35, 39.5, 15.2)): k.box('white2', a, y-.35, ZC, b, y+.35, ZC+.5); hedge(a+.1, b-.1, y-.25, y+.25, ZC+.45, .6, rnd, 'leaf2', 24)
# atrium: galleries of lit shopfronts stepping down to a marble floor
AT = [0.05, 4.0, 8.2, Z0, ZC-.3]
for i in range(4):
    a, b = AT[i], AT[i+1]
    for (x, y, rz, L) in ((AX0, AY1, 0, AX1-AX0), (AX1, AY0, 180, AX1-AX0), (AX0, AY0, 90, AY1-AY0), (AX1, AY1, -90, AY1-AY0)):
        with k.push(x, y, 0, rz):
            k.box('podwin', -2.3, 2.3, a, L+2.3, 2.36, b-.4); n = max(2, round((L+4.6)/2.6))
            for j in range(n+1): X = -2.3+(L+4.6)*j/n; k.box('blackm', X-.05, 2.2, a, X+.05, 2.3, b-.4)
            k.box('soffit', -2.3, .05, b-.42, L+2.3, 2.4, b-.38)
            if i: k.box('white', -.1, -.1, a-.42, L+.1, .12, a+.10); k.box('cove', 0, .14, a-.43, L, .2, a-.40); k.box('glassr', 0, -.02, a+.1, L, 0, a+1.05); k.box('blackm', 0, -.04, a+1.05, L, .02, a+1.1); k.box('roofl', -2.3, .05, a-.02, L+2.3, 2.35, a+.02)
k.box('roofl', AX0-2.4, AY0-2.4, .05, AX1+2.4, AY1+2.4, .08)
for x, y, h in ((33.6, 22, 5.2), (40.6, 22, 5.2)): k.cyl('white2', x, y, .08, .8, 1.3, 1.5, 24); tree(x, y, .7, h, rnd, 'leaf2', 240, .42)
for z0, x0, x1, y in ((.1, 32, 38.5, 19.0), (4.0, 42, 35.5, 23.6)):      # escalators
    for d in (0, 1.3):
        v = [(x0, y+d, z0), (x1, y+d, z0+4), (x1, y+d+.95, z0+4), (x0, y+d+.95, z0)]; k.add('dark2', v+[(a, b, c-.45) for a, b, c in v], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3)])
# ---------------------------------------------------------------- facades
def stack(x0, x1):      # recessed dark balcony stack
    for i in range(N):
        a = Z0+FH*i; k.box('win', x0, 1.35, a, x1, 1.4, a+FH); k.box('slab', x0, -.25, a-.2, x1, 1.4, a+.12); k.box('glassr', x0, -.2, a+.12, x1, -.18, a+1.05); k.box('blackm', x0, -.22, a+1.05, x1, -.16, a+1.09); k.box('white2', x0+.5, -.1, a+.12, x1-.5, .3, a+.5); hedge(x0+.5, x1-.5, -.15, .3, a+.45, .6, rnd, 'leaf2', 24)
        for u in range(5): k.box('blackm', x0+(x1-x0)*u/4-.035, 1.27, a, x0+(x1-x0)*u/4+.035, 1.36, a+FH)
def pier(x0, x1): k.box('white', x0, 0, Z0-.3, x1, 1.5, ROOF+1.1)
def dark(x0, x1):
    k.box('dark', x0, -.1, 0, x1, 1.6, ROOF+1.6); n = max(1, int((x1-x0)/2.4))
    for i in range(N):
        for j in range(n): x = x0+(x1-x0)*(j+.5)/n; k.box('win', x-.35, -.13, Z0+FH*i+.7, x+.35, -.1, Z0+FH*(i+1)-.6)
def bays(items, sd):
    x = 0
    for j, (kind, w) in enumerate(items):
        if kind == 'p': pier(x, x+w)
        elif kind == 'd': dark(x, x+w)
        elif kind == 's': stack(x, x+w)
        else: panel(x, x+w, kind, sd+j)
        x += w
p, L = side(0)
with p: bays([('p', .6), (.25, L-1.2), ('p', .6)], 60)
p, L = side(1)
with p: pier(0, L)
p, L = side(2)          # the front, on the road
with p:
    bays([('p', 1.0), (.35, 6.9), ('s', 4.0), (.55, 7.0)], 1); panel(18.9, 25.9, 1.1, 5, range(N-1)); pier(25.9, 26.3); zt = Z0+FH*(N-1)
    k.box('win', 18.9, 1.35, zt+.3, 25.9, 1.4, ROOF-.1); k.box('glassr', 19.2, -.95, zt+.3, 25.7, -.93, zt+1.25); hedge(19.3, 25.5, -.8, -.2, zt+.3, .9, rnd, 'leaf', 26); tree(21, .1, zt+.3, 2.6, rnd, 'leaf', 160, .34)
    for u in range(7): k.box('blackm', 18.9+7*u/6-.04, 1.27, zt+.3, 18.9+7*u/6+.04, 1.36, ROOF)
with k.push(20.3+32.65, 0): capsule(True)
p, L = side(3)
with p: bays([('p', 1.2), (.5, 7.6), (.15, 7.4), (.5, 7.8), (.15, 7.4), ('d', L-31.4)], 7)
p, L = side(4)
with p: bays([('d', 3.0), (.15, 8), (.55, 8), (.15, L-19.6), ('p', .6)], 20)
p, L = side(5)
with p: bays([('p', .6), (.45, 6.6), (.15, 6.4), ('d', L-13.6)], 30)
p, L = side(6)
with p: bays([('d', 5.2), (.15, 7.2), (.5, 7.4), (.15, L-20.4), ('p', .6)], 11)
with k.push((BODY[7][0]+BODY[0][0])/2, (BODY[7][1]+BODY[0][1])/2, 0, math.degrees(math.atan2(BODY[0][1]-BODY[7][1], BODY[0][0]-BODY[7][0]))): capsule(True)
# ---------------------------------------------------------------- podium
def glassrun(mat, L, z0, z1, step=1.6, trans=(2.9, 5.2)):
    k.box(mat, 0, 0, z0, L, .06, z1); n = max(1, round(L/step))
    for i in range(n+1): w = .09 if i % 4 == 0 else .035; k.box('blackm', L*i/n-w, -.1, z0, L*i/n+w, .02, z1)
    for z in trans:
        if z0 < z < z1: k.box('blackm', 0, -.07, z-.04, L, .02, z+.04)
k.poly('slab', inset(.6), 0, .05)
for d, z0, z1, tr in (([1.2, 1.2, 3.4, 1.2, 1, 1, 1.2, 1.2], .1, 7.9, (2.9, 5.2)), (.8, 8.2, Z0-.5, (9.8,))):
    G = inset(d)
    for i in range(NE):
        p, L = side(i, G)
        with p: glassrun('podwin', L, z0, z1, 1.6 if i in (0, 2, 3) else 2.4, tr)
holed('soffit', inset([-.2, -.2, -.4, .1, .1, .1, .1, -.2]), 7.9, 8.2, AH)
p, L = side(2)
with p:
    for i in range(5): x = 1.2+i*5.2; k.box('dark', x-.32, -.5, 0, x+.32, .2, 7.9); k.box('cove', x-.05, .22, 6.6, x+.05, .26, 7.0)
    for i in range(10): x = 1+i*2.5; k.box('cove', x, 1.4, 7.885, x+.9, 1.5, 7.9)
for i, a, b in ((0, .3, 11.8), (2, .2, 26), (3, .6, 31), (6, 5.6, 27)):
    p, L = side(i)
    with p: k.box('dark2', a, -1.05, 7.75, b, -.05, 8.55); hedge(a+.1, b-.1, -1.0, -.1, 8.45, .75, rnd, 'leaf', 20, 1.1)
# main entrance, in line with the lobby on the ground floor sheet, facing the road
ex0, ex1 = 37.7, 43.5; k.box('white', ex0-1.2, -5.2, 5.1, ex1+1.2, .6, 5.55); k.box('dark2', ex0-.9, -4.9, 5.02, ex1+.9, .3, 5.1); k.box('cove', ex0-.6, -4.6, 5.0, ex1+.6, -4.5, 5.03); k.box('cove', ex0-.6, -.4, 5.0, ex1+.6, -.3, 5.03)
for x in (ex0-.9, ex1+.6): k.box('white', x, -4.9, 0, x+.3, -4.5, 5.1); k.box('walnut', x-.1, -.3, 0, x+.4, .6, 5.1)
k.box('podwin', ex0, .55, .1, ex1, .6, 4.9); k.box('paving', ex0-1.4, -6.4, .05, ex1+1.4, .5, .12)
for i in range(5): x = ex0+(ex1-ex0)*i/4; k.box('brass', x-.05, .44, .1, x+.05, .56, 4.9)
def lettering(txt, sz, x, y, z):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.size = sz; cu.extrude = .05; cu.align_x = 'CENTER'; cu.resolution_u = 3; cu.font = bpy.data.fonts.load(WORK+'/marcellus.ttf')
    o = bpy.data.objects.new('t', cu); sc.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    k.add('sign', [(v.co.x+x, y-v.co.z, z+v.co.y) for v in me.vertices], [tuple(q.vertices) for q in me.polygons]); bpy.data.objects.remove(o)
lettering('The Souk', 1.5, (ex0+ex1)/2, -5.1, 5.72)
# ---------------------------------------------------------------- Sky Garden
zr = ROOF+.3
def rail(a, b): 
    L = math.dist(a, b)
    with k.push(a[0], a[1], zr, math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))): k.box('white', 0, -.12, -.3, L, .12, .35); k.box('glassr', 0, -.01, .35, L, .01, 1.15); k.box('blackm', 0, -.025, 1.15, L, .025, 1.19)
for i in range(NE): rail(BODY[i], BODY[(i+1) % NE])
for a, b in (((CX0, CY0), (CX1, CY0)), ((CX1, CY0), (CX1, CY1)), ((CX1, CY1), (CX0, CY1)), ((CX0, CY1), (CX0, CY0))): rail(a, b)
k.box('deck', 22, 1.6, zr, 45, 12.6, zr+.06); k.box('pool', 23.4, 1.8, zr+.02, 39, 6.2, zr+.42)
for a, b, c, d in ((23, 6.2, 39.4, 6.6), (23, 1.4, 39.4, 1.8), (23, 1.4, 23.4, 6.6), (39, 1.4, 39.4, 6.6)): k.box('white', a, b, zr, c, d, zr+.46)
for i in range(7):
    with k.push(24.6+i*2.2, 9.2, zr+.06, 180): k.box('walnut', -.36, -1.0, .15, .36, .9, .24); k.box('linen', -.34, -.98, .24, .34, .5, .34, .03, 2)
    with k.push(24.6+i*2.2, 9.7, zr+.40, 0, 28): k.box('linen', -.34, 0, -.05, .34, .75, .05, .03, 2)
k.box('grass', 22, 28.6, zr, 43, 34, zr+.12); k.box('screen', 44.6, 28.8, zr+.9, 44.9, 33.8, zr+3.7); k.box('dark', 44.9, 29.2, zr, 45.1, 29.5, zr+3.7); k.box('dark', 44.9, 33.1, zr, 45.1, 33.4, zr+3.7)
def pergola(x, y, w, d, h=2.9, cur=False):
    with k.push(x, y, zr):
        for a in (0, w):
            for b in (0, d): k.box('dark', a-.08, b-.08, 0, a+.08, b+.08, h)
        k.box('dark', -.3, -.12, h, w+.3, .12, h+.2); k.box('dark', -.3, d-.12, h, w+.3, d+.12, h+.2); n = int(w/.42)
        for i in range(n+1): k.box('walnut', w*i/n-.05, -.35, h+.2, w*i/n+.05, d+.35, h+.36)
        k.box('linen', .3, d-1.0, .1, w-.3, d-.25, .5, .06, 2); k.box('linen', .3, d-.4, .4, w-.3, d-.15, .95, .06, 2); k.box('walnut', w/2-.5, d-2.1, .1, w/2+.5, d-1.5, .45); k.box('cove', .1, .1, h-.03, w-.1, .14, h)
for i in range(4): pergola(22+i*5.2, 35.2, 4, 3.2)
pergola(40.2, 7.6, 4.4, 4)
k.box('white', 49, 15, zr, 58.5, 28, zr+3.6); k.box('podwin', 48.93, 15.5, zr+.1, 49, 27.5, zr+3.2); k.box('podwin', 49.5, 14.93, zr+.1, 58, 15, zr+3.2); k.box('white', 47.6, 13.6, zr+3.6, 59.2, 28.6, zr+3.95); k.box('dark2', 12, 17, zr, 18.2, 29, zr+3.4); k.box('white', 11.4, 16.4, zr+3.4, 18.8, 29.6, zr+3.7)
for i in range(8): k.box('blackm', 49.5+8.5*i/7-.04, 14.88, zr+.1, 49.5+8.5*i/7+.04, 14.95, zr+3.3); k.box('blackm', 48.88, 15.5+12*i/7-.04, zr+.1, 48.95, 15.5+12*i/7+.04, zr+3.3)
for x, y, h in ((13, 8.5, 4.2), (17.5, 9.5, 4.4), (42.5, 3.6, 4.4), (46, 10, 4.6), (57.5, 9, 4.8), (61, 20, 4.4), (61.5, 27, 4.2), (47.5, 31, 4.8), (53, 36, 4.6), (59, 33, 4.4), (20, 32, 4.4), (17.8, 34, 4), (9.3, 18.5, 4)):
    k.cyl('white2', x, y, zr, zr+.75, 1.0, 1.15, 20); k.cyl('soil', x, y, zr+.7, zr+.76, 1.0, seg=16); tree(x, y, zr+.7, h, rnd, rnd.choice(['leaf', 'leaf2']), 260, .42)
hedge(40.2, 45, .5, 1.1, zr+.3, .7, rnd, 'leaf2', 18); k.box('white2', 40, .4, zr, 45.2, 1.2, zr+.4)
# ---------------------------------------------------------------- the plot and its stretch of road
def curve(pts, w, z, mat, n=60):
    P = []
    for i in range(n+1):
        t = i/n*(len(pts)-1); a = min(int(t), len(pts)-2); u = t-a; p0 = pts[max(0, a-1)]; p1 = pts[a]; p2 = pts[a+1]; p3 = pts[min(len(pts)-1, a+2)]
        P.append([.5*((2*p1[c])+(-p0[c]+p2[c])*u+(2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*u*u+(-p0[c]+3*p1[c]-3*p2[c]+p3[c])*u**3) for c in (0, 1)])
    L = []; Q = []
    for i, p in enumerate(P):
        a, b = P[max(0, i-1)], P[min(n, i+1)]; d = math.hypot(b[0]-a[0], b[1]-a[1]); nx, ny = -(b[1]-a[1])/d, (b[0]-a[0])/d; L.append((p[0]+nx*w/2, p[1]+ny*w/2, z)); Q.append((p[0]-nx*w/2, p[1]-ny*w/2, z))
    k.add(mat, L+Q, [(n+1+i, n+2+i, i+1, i) for i in range(n)])
def cafe(x, y, umb, r):
    with k.push(x, y, .06, r.uniform(0, 90)):
        k.cyl('walnut', 0, 0, .70, .74, .42, seg=20); k.cyl('blackm', 0, 0, 0, .7, .04, seg=8)
        for a in range(4):
            with k.push(0, 0, 0, a*90+45): k.box('linen', -.23, -.98, .40, .23, -.55, .47, .03, 2); k.box('rattan', -.24, -1.03, .36, .24, -.95, .82, .03, 2); k.box('blackm', -.2, -.95, 0, -.17, -.92, .4); k.box('blackm', .17, -.95, 0, .2, -.92, .4); k.box('blackm', -.2, -.6, 0, -.17, -.57, .4); k.box('blackm', .17, -.6, 0, .2, -.57, .4)
        if umb: k.cyl('walnut', 0, 0, .7, 2.75, .03, seg=8); k.lathe('linen', [(1.55, 2.25), (1.5, 2.3), (.05, 2.78), (0, 2.78)], 8, 0, 0, 0, False)
def car(x, y, rz, body):
    with k.push(x, y, .03, rz):
        k.box(body, -2.3, -.90, .32, 2.3, .90, .86, .20, 4)
        def cab(u, v): a = u*2*math.pi; e = 2.6; c, s = math.cos(a), math.sin(a); sx = math.copysign(abs(c)**(2/e), c); sy = math.copysign(abs(s)**(2/e), s); t = v; X = 1.55-.62*t; Y = .82-.16*t; return (-.15+X*sx, Y*sy, .80+.60*math.sin(t*math.pi/2))
        k.grid('carg', cab, 32, 6, flip=True); k.box(body, -.95, -.62, 1.34, .72, .62, 1.42, .04, 2)
        for a in (-1.42, 1.42):
            for b in (-.84, .84): 
                with k.push(a, b, .33, 0, 90): k.cyl('charcoal', 0, 0, -.11, .11, .33, seg=20); k.cyl('ceramic', 0, 0, -.118, .118, .19, seg=12)
        for b in (-.62, .62): k.box('head', 2.27, b-.2, .60, 2.315, b+.2, .70); k.box('tail', -2.315, b-.22, .62, -2.28, b+.22, .72)
r = random.Random(21); k.poly('paving', PLOT, 0, .05)
k.poly('brick', [(18.5, -3.2), (21.5, -6.4), (62.0, -6.4), (62.2, -4.6), (21.9, -4.6), (19.6, -2.4)], .05, .065)
GL = [[(-14.6, -4.9), (11.6, .2), (7.2, 2.6), (.6, 14.2), (-.6, 15.0), (-2.2, 12.6)], [(16.4, -1.9), (19.2, -3.6), (28.8, -13.0), (30.0, -14.6), (33.6, -11.2), (34.6, -8.4), (23.4, -7.6), (19.4, -3.9)], [(46.6, -8.6), (61.4, -8.4), (61.4, -7.3), (46.6, -7.3)]]
for g in GL: k.poly('grass', g, .05, .17)
k.poly('road', [(63.0, -9.2), (66.6, -9.0), (70.6, 20), (66.7, 20)], .05, .07)
def boundary(a, b, h=1.1):
    L = math.dist(a, b)
    with k.push(a[0], a[1], 0, math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))): k.box('white2', 0, -.12, 0, L, .12, h); k.box('dark2', 0, -.16, h, L, .16, h+.08); hedge(.2, L-.2, .25, .8, .1, 1.3, rnd, 'leaf', 16)
for i in range(4): boundary(PLOT[i], PLOT[i+1])
boundary((67.0, -2), PLOT[0]); boundary(PLOT[4], (22.5, -8.95), .7)
RP = [tuple(xy(p).tolist()) for p in ROAD[6:17]]; curve(RP, 9.2, .012, 'kerb', 120); curve(RP, 6.0, .03, 'road', 120)
for i in range(13):
    x = 22.6+i*2.9+r.uniform(-.3, .3)
    if not 35.5 < x < 46: cafe(min(x, 46+(x-46)*.7), -2.2-(i % 2)*.9, i % 3 == 1, r)
for x, y, h in ((-9, -2.6, 5), (-2, 3.5, 6), (3.5, 3.4, 5.2), (-1.5, 9.5, 5.6), (22.5, -6.2, 4.6), (27.5, -9.4, 5.2), (31.6, -11.2, 4.4)): tree(x, y, .1, h, r, 'leafp' if h < 5 else r.choice(['leaf', 'leaf2']), int(300+h*24), .55)
for cx, cy, a, b, n in ((-8, -2.4, 3, 1.2, 9), (1, 7, 3, 4, 14), (27, -9.5, 4, 2.4, 16), (54, -7.9, 6.5, .3, 16), (-3, 6, 3, 4, 10)):
    for _ in range(n):
        with k.push(cx+r.uniform(-a, a), cy+r.uniform(-b, b), .1): fu.bush(k, r.uniform(.4, .8), .05, r, 36, r.choice(['leaf', 'leaf2', 'leafp', 'leaf']), size=.27)
for x, y in [(23+i*5.5, -6.9) for i in range(8)]+[(35, -11.6), (31, -14.6), (48, -8.9), (60.5, -8.8)]: k.cyl('blackm', x, y, 0, .85, .07, seg=10); k.cyl('lamp', x, y, .85, 1.02, .075, seg=10); k.cyl('blackm', x, y, 1.02, 1.06, .09, seg=10)
for i, off, rev, body in ((1.6, 1.5, 0, 'car2'), (3.3, -1.5, 1, 'car1'), (5.5, 1.5, 0, 'car3'), (7.4, -1.5, 1, 'car2'), (8.7, 1.5, 0, 'car1')):
    a, b = RP[int(i)], RP[int(i)+1]; t = i-int(i); d = math.atan2(b[1]-a[1], b[0]-a[0]); car(a[0]+(b[0]-a[0])*t-math.sin(d)*off, a[1]+(b[1]-a[1])*t+math.cos(d)*off, math.degrees(d)+180*rev, body)
# ---------------------------------------------------------------- bake + export
sd = Vector(SUN.tolist()); light('SUN', (0, 0, 90), 7.5, (1, .62, .34), 1.6, sd.to_track_quat('Z', 'Y').to_euler())
for i in range(7): light('POINT', (22+i*5.5, -2.2, 6.8), 260, (1, .78, .52), .3)
LF = ('leaf', 'leaf2', 'leafp', 'leafstem', 'bark'); SITE = ('grass', 'paving', 'brick', 'road', 'kerb', 'line')
ap = k.parts; k.parts = [p for p in ap if p[0] in LF]; leaf = k.mesh('leaf'); k.parts = [p for p in ap if p[0] not in LF and p[0] not in SITE]; ob = k.mesh('tower'); k.parts = [p for p in ap if p[0] in SITE]; site = k.mesh('site')
print('tower', len(ob.data.polygons), 'leaf', len(leaf.data.polygons), 'site', len(site.data.polygons), flush=True)
if '--view' in sys.argv:
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = 720, 540; sc.cycles.samples = 12; sc.cycles.use_denoising = True; cam.clip_end = 5000; sc.view_settings.exposure = .1
    for i, (c, l, fv) in enumerate([((84, -66, 14), (34, 6, 19), 56), ((-34, -58, 30), (30, 10, 16), 54), ((48, -24, 4), (36, 6, 10), 72), ((-30, 76, 44), (30, 20, 16), 50), ((30, -60, 92), (33, 16, 28), 44), ((36, 20, 84), (36, 20.4, 12), 36)]):
        if '--one' in sys.argv and i != int(sys.argv[-1]): continue
        c, l = Vector(c), Vector(l); co.location = c; co.rotation_euler = (l-c).to_track_quat('-Z', 'Y').to_euler(); cam.angle = math.radians(fv); sc.render.filepath = f'{WORK}/t_{i}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
vc = bake_vertex(leaf, 48); print('leaf baked', flush=True); lm = bake_lightmap(ob, SIZE, SPP, seen=lambda c, n: .5 if c[1] > LY-1.5 else .8 if CX0-2 < c[0] < CX1+2 and CY0-2 < c[1] < CY1+2 and c[2] > ZC-1 else .7 if c[1] > 3 and c[2] < ROOF and c[0] < LX-4 else 1); print('tower baked', flush=True); ls = bake_lightmap(site, 2048, SPP)
np.savez_compressed(f'{WORK}/tower.npz', lm=lm.astype(np.float16), ls=ls.astype(np.float16))
pickle.dump(dict(main=extract(ob, uv=True), site=extract(site, uv=True), leaf=extract(leaf, vcol=vc)), open(f'{WORK}/tower.pkl', 'wb')); print('baked tower')
