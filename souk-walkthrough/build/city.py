"""The real neighbourhood of the plot on New Islamabad Airport Road, from the traced features in geo.py: painted ground, houses, walls, poles and trees,
shaded analytically for the same evening sun. Beyond the traced 660 x 330 m comes the real land from survey.py and land.py. Writes city.pkl and data/land.js"""
import numpy as np, pickle, random, math, cv2, base64
from scipy.ndimage import gaussian_filter
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from lib import WORK, OUT, srgb
from sky import SUN
import geo
from geo import xy, px
rnd = random.Random(12); rng = np.random.default_rng(5); VS = 3.0          # vertex light is stored divided by VS
S = SUN; SC = np.array([1, .62, .34])*2.3; UP = np.array([.50, .52, .62]); SIDE = np.array([.62, .54, .54]); GND = np.array([.16, .13, .10])
def lit(n, ao=1.0, sun=1.0): n = np.asarray(n, float); amb = UP*max(n[2], 0)+SIDE*(1-abs(n[2]))+GND*max(-n[2], 0); return (amb*ao+SC*max(0, n@S)*sun)/VS
class Buf:
    def __init__(s): s.r = []; s.i = []
    def quad(s, p, n, uv, c):
        o = len(s.r)
        for a, b, d in zip(p, uv, c): s.r.append([a[0], a[2], -a[1], n[0], n[2], -n[1], b[0], b[1], 0, 0, *d])
        s.i += [o, o+1, o+2, o, o+2, o+3]
    def out(s, m): return dict(mat=m, a=np.array(s.r, np.float32), idx=np.array(s.i, np.uint32))
B = {k: Buf() for k in ('cbld', 'croof', 'cgreen', 'land', 'landfar')}; SH = []          # SH: what throws a shadow, (outline, height)
W0 = np.array(srgb('#ebe5da')); tints = [W0, W0*.92, np.array(srgb('#ddd2bf')), np.array(srgb('#d8d2c6')), np.array(srgb('#cbb9a0')), np.array(srgb('#b9b2a6'))]
def ccw(k): return k if Polygon(k).exterior.is_ccw else k[::-1]
def block(k, h, t, win=True, parapet=True, shadow=True, z0=-.3):
    k = ccw([tuple(map(float, p)) for p in k]); t = np.array(t); off = rnd.randrange(8)*3.2; b = B['cbld' if win else 'croof']
    if shadow: SH.append((k, h))
    for i in range(len(k)):
        a, c = k[i], k[(i+1) % len(k)]; L = math.dist(a, c)
        if L < .05: continue
        n = ((c[1]-a[1])/L, -(c[0]-a[0])/L, 0); lo, hi = lit(n, .55, .75)*t, lit(n, 1)*t; b.quad([(*a, z0), (*c, z0), (*c, h), (*a, h)], n, [(off, 0), (off+L, 0), (off+L, h), (off, h)], [lo, lo, hi, hi])
    if len(k) == 4: B['croof'].quad([(*p, h) for p in k], (0, 0, 1), [(0, 0)]*4, [lit((0, 0, 1))*t*.8]*4)
    if parapet and len(k) == 4:
        c = np.mean(k, 0)
        for i in range(4):
            a, d = np.array(k[i]), np.array(k[(i+1) % 4]); a1, d1 = a+(c-a)*.05, d+(c-d)*.05; L = math.dist(a, d); n = np.array([(d[1]-a[1])/L, -(d[0]-a[0])/L, 0]); col = lit((0, 0, 1))*t
            B['croof'].quad([(*a, h), (*d, h), (*d, h+.8), (*a, h+.8)], n, [(0, 0)]*4, [lit(n)*t]*4); B['croof'].quad([(*d1, h), (*a1, h), (*a1, h+.8), (*d1, h+.8)], -n, [(0, 0)]*4, [lit(-n)*t]*4); B['croof'].quad([(*a, h+.8), (*d, h+.8), (*d1, h+.8), (*a1, h+.8)], (0, 0, 1), [(0, 0)]*4, [col]*4)
def tank(k, h):       # stair room and water tank on the roof
    c, a = np.mean(k, 0), np.array(k[0]); e = np.array(k[1])-a; e /= np.linalg.norm(e); f = np.array([-e[1], e[0]]); o = c+(a-c)*.45
    block([o+e*u*1.6+f*v*1.4 for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], h+2.6, W0*.9, False, False, False)
def strip(P, w, h, t, closed=False):        # low walls
    for a, b in zip(P[:-1], P[1:]):
        a, b = np.array(a), np.array(b); d = (b-a)/max(.01, math.dist(a, b)); n = np.array([-d[1], d[0]])*w/2; block([a-n, b-n, b+n, a+n], h, t, False, False)
phi = (1+5**.5)/2; IV = np.array([(-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0), (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi), (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)])/math.hypot(1, phi)
IF = [(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
GR = ['#4f5f35', '#475a33', '#5f6a3a', '#3f5230', '#6b6c40']
def tree(x, y, h, near=170):
    SH.append((None, (x, y, h))); d = math.hypot(x-32, y-16)
    if d < near: return leafy(x, y, h)
    b = B['cgreen']; g = np.array(srgb(rnd.choice(GR))); ox, oy, oz, r = rnd.uniform(-.1, .1)*h, rnd.uniform(-.1, .1)*h, h*.55, h*rnd.uniform(.38, .5); o = len(b.r)
    for v in IV: q = rnd.uniform(.72, 1.2); b.r.append([x+ox+v[0]*r*q, max(.05, oz+v[2]*r*q*.9), -(y+oy+v[1]*r*q), v[0], v[2], -v[1], 0, 0, 0, 0, *(lit(v, .8, .8)*g*(1.0+.35*v[2]))])
    for f in IF: b.i += [o+i for i in f]
def leafy(x, y, h):
    b = B['cgreen']; g = np.array(srgb(rnd.choice(GR))); low = h < 3.4; bl = [(rnd.uniform(-.22, .22)*h, rnd.uniform(-.22, .22)*h, h*(rnd.uniform(.3, .6) if low else rnd.uniform(.5, .74)), h*rnd.uniform(.26, .36)) for _ in range(3)]
    if not low:
        for i in range(3): a = i*2.094; o = len(b.r); r = .028*h; [b.r.append([x+r*math.cos(q), z, -(y+r*math.sin(q)), 0, 0, 0, 0, 0, 0, 0, .05, .035, .025]) for q, z in ((a, 0), (a+2.094, 0), (a+2.094, h*.6), (a, h*.6))]; b.i += [o, o+1, o+2, o, o+2, o+3]
    for i in range(int(20+h*6)):
        ox, oy, oz, r = bl[i % 3]; v = np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(.25, .8)]); v /= np.linalg.norm(v); p = np.array([x+ox, y+oy, oz])+v*r*rnd.uniform(.7, 1.05); d = v+np.array([rnd.uniform(-.9, .9), rnd.uniform(-.9, .9), rnd.uniform(-.7, .3)]); d /= np.linalg.norm(d)
        w = np.cross(d, [rnd.uniform(-1, 1) for _ in range(3)]); w /= max(.1, np.linalg.norm(w)); L = rnd.uniform(.55, .95)*(.8+h*.05); c = lit(v, .55+.45*(p[2]/h), .85)*g*rnd.uniform(.7, 1.25); o = len(b.r)
        for q in (p, p+d*L*.5+w*L*.3, p+d*L, p+d*L*.5-w*L*.3): b.r.append([q[0], max(.03, q[2]), -q[1], 0, 0, 0, 0, 0, 0, 0, *c])
        b.i += [o, o+1, o+2, o, o+2, o+3]
T = lambda P: [tuple(v) for v in xy(P).tolist()]
# ---------------------------------------------------------------- traced buildings
for k, h in geo.HOUSES: q = T(k); block(q, h, rnd.choice(tints)); (h > 6 and tank(ccw(q), h))
k, h = geo.SHED; q = T(k); block(q, h, srgb('#bdb3a4'), True, False); n = 14
for i in range(n):        # rooflights along the long shed
    a = np.array(q[0])+(np.array(q[1])-q[0])*(i+.3)/n; b = np.array(q[0])+(np.array(q[1])-q[0])*(i+.6)/n; d = np.array(q[3])-q[0]; block([a+d*.35, b+d*.35, b+d*.65, a+d*.65], h+.7, srgb('#9a9388'), False, False, False)
for P in geo.LOWWALL: strip(T(P), .35, 2.2, srgb('#a89f92'))
for P in geo.WALL: strip(T(P), .28, 1.9, srgb('#b4a893'))
for p in geo.POLES:
    x, y = xy(p)
    if Polygon(geo.PLOT).buffer(1).contains(Point(x, y)): continue
    block([(x-.11, y-.11), (x+.11, y-.11), (x+.11, y+.11), (x-.11, y+.11)], 8.6, srgb('#8d8780'), False, False); block([(x-.9, y-.06), (x+.9, y-.06), (x+.9, y+.06), (x-.9, y+.06)], 8.1, srgb('#5a5650'), False, False, False, 7.95)
def scatter(P, n):
    g = Polygon(P); a, b, c, d = g.bounds; o = []
    while len(o) < n:
        p = (rnd.uniform(a, c), rnd.uniform(b, d))
        if g.contains(Point(p)): o.append(p)
    return o
for P, n in geo.RUBBLE:
    for p in scatter(P, n): x, y = xy(p); r = rnd.uniform(.4, 1.3); a = rnd.uniform(0, 1.5); block([(x+r*math.cos(a+i*1.571), y+r*.8*math.sin(a+i*1.571)) for i in range(4)], rnd.uniform(.3, 1.1), srgb('#c9c2b6'), False, False)
# ---------------------------------------------------------------- the real land beyond the trace
import land; from land import en2xy
def raised(z, f, *a, **k):      # the same builders, standing on higher or lower ground
    n0 = {m: len(b.r) for m, b in B.items()}; f(*a, **k)
    for m, b in B.items():
        for v in b.r[n0[m]:]: v[1] += z
mainline = LineString([tuple(v) for v in xy(geo.ROAD).tolist()]).buffer(9); HS = []
for e, n_ in land.spots(land.HOUSE, 5, .045, 4300)[:2600]:
    x, y = en2xy((e, n_)); d = math.hypot(e, n_)
    if mainline.contains(Point(x, y)) or (-1700 < e < -250 and -3100 < n_ < -1900 and land.at(land.white, (e, n_)) > .8): continue
    a = 1.404+.25*math.sin(e*.004)+.2*math.cos(n_*.005); w, t = rnd.uniform(9, 16), rnd.uniform(8, 13); c_, s_ = math.cos(a), math.sin(a); q = [(x+u*w/2*c_-v*t/2*s_, y+u*w/2*s_+v*t/2*c_) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    HS.append((e, n_)); raised(float(land.at(land.Z, (e, n_))), block, q, rnd.choice([3.8, 4.2, 7, 7.2, 7.2, 10.4]), rnd.choice(tints), True, d < 500, False, -2.0)
# the airport terminal: glass walls under a pale roof, and aircraft on their real stands
def prism(P, z0, h, wall, roof):
    from shapely.ops import triangulate; k = ccw([tuple(map(float, v)) for v in en2xy(P)]); g = Polygon(k)
    for i in range(len(k)):
        a, c = k[i], k[(i+1) % len(k)]; L = math.dist(a, c); nn = ((c[1]-a[1])/L, -(c[0]-a[0])/L, 0)
        for lo, hi, col in ((0, .76, wall), (.76, 1, roof)): B['croof'].quad([(*a, z0+h*lo), (*c, z0+h*lo), (*c, z0+h*hi), (*a, z0+h*hi)], nn, [(0, 0)]*4, [lit(nn)*col]*4)
    for t_ in triangulate(g):
        if g.contains(t_.centroid): q = ccw(list(t_.exterior.coords)[:3]); B['croof'].quad([(*q[0], z0+h), (*q[1], z0+h), (*q[2], z0+h), (*q[2], z0+h)], (0, 0, 1), [(0, 0)]*4, [lit((0, 0, 1))*roof]*4)
GLASS, ROOF = np.array(srgb('#6f8a94')), np.array(srgb('#f1ede4')); zt = float(land.at(land.Z, (-1350, -2420))); prism(land.TERMINAL, zt-2, 20, GLASS, ROOF); prism(land.LINK, zt-2, 23, GLASS, ROOF); prism(land.HALL, zt-2, 33, GLASS, ROOF)
for e, n_, a in land.PLANES:
    z = float(land.at(land.Z, (e, n_))); f = np.array([math.cos(a), math.sin(a)]); s_ = np.array([-f[1], f[0]]); o = np.array([e, n_]); pt = lambda u, v: tuple(en2xy(o+f*u+s_*v)); col = W0*1.05
    B['croof'].i; raised(z, block, [pt(-19, -2), pt(19, -2), pt(19, 2), pt(-19, 2)], 6.2, col, False, False, False, 2.4); raised(z, block, [pt(-5, -17), pt(-1, -17), pt(5, 0), pt(-1, 0)], 3.6, col*.9, False, False, False, 3.2); raised(z, block, [pt(-1, 0), pt(5, 0), pt(-1, 17), pt(-5, 17)], 3.6, col*.9, False, False, False, 3.2); raised(z, block, [pt(-19, -.3), pt(-14, -.3), pt(-14, .3), pt(-19, .3)], 12, np.array(srgb('#2f6b55')), False, False, False, 6)
# ---------------------------------------------------------------- trees and scrub
plot = Polygon(geo.PLOT).buffer(1.5); mainxy = LineString([tuple(v) for v in xy(geo.ROAD).tolist()]).buffer(5.5); hard = unary_union([Polygon(T(k)).buffer(1.2) for k, h in geo.HOUSES]+[Polygon(T(geo.SHED[0])).buffer(2), plot, mainxy]+[LineString(T(P)).buffer(w/2+.6) for w, _, P in geo.TRACKS])
def grow(p, h):
    x, y = xy(p); d = math.hypot(x-32, y-16)
    if y < 4 and d < 120: h = min(h, 2.9)        # the real scrub across the road is low; it must not hide the building either
    if not hard.contains(Point(x, y)): tree(x, y, h)
for P in geo.SCRUB:
    A = Polygon(P).area/9
    for p in scatter(P, int(A/26)): grow(p, rnd.choice([1.6, 2.2, 2.8, 3.6, 4.6]))
for p, h in [((1085, 235), 5), ((1135, 232), 5.5), ((1180, 250), 6), ((1232, 275), 5), ((972, 205), 9), ((960, 185), 7), ((985, 228), 8), ((884, 30), 5), ((885, 15), 5.5), ((1388, 222), 4), ((1300, 470), 3.5), ((1100, 128), 5), ((765, 470), 6), ((800, 420), 4), ((1620, 670), 6), ((1630, 680), 5), ((1600, 660), 5), ((1655, 890), 7), ((1660, 905), 6), ((1670, 920), 7), ((1910, 795), 6), ((1915, 810), 6), ((1860, 798), 4), ((866, 780), 5), ((560, 740), 5), ((325, 425), 5), ((590, 340), 4), ((1690, 380), 4), ((1535, 280), 3.5), ((1840, 350), 5), ((1865, 358), 4), ((725, 275), 5), ((714, 255), 4), ((485, 930), 5), ((940, 880), 6), ((960, 900), 5)]: grow(p, h)
for P in (geo.WALL[0], geo.WALL[2], geo.WALL[4], [(1700, 945), (1990, 935)], [(795, 20), (820, 130), (760, 230), (735, 262)], [(880, 10), (872, 150), (838, 300)]):
    L = LineString(P)
    for i in range(int(L.length/16)): q = L.interpolate(i*16+rnd.uniform(-6, 6)); grow((q.x+rnd.uniform(-6, 6), q.y+rnd.uniform(-6, 6)), rnd.uniform(1.4, 3.6))
for i in range(260): p = (rnd.uniform(0, 2000), rnd.uniform(0, 992)); any(Polygon(Q).contains(Point(p)) for Q in geo.CROP+geo.PLOUGH) or grow(p, rnd.uniform(1.0, 2.4))
TR = land.spots(land.TREE+.05*np.random.default_rng(3).random(land.TREE.shape), 7, .25, 2600)
for e, n_ in TR[np.sort(np.random.default_rng(4).permutation(len(TR))[:3000])]:
    x, y = en2xy((e, n_)); raised(float(land.at(land.Z, (e, n_))), tree, x, y, rnd.uniform(3, 7.5))
# ---------------------------------------------------------------- painted ground
C = {'base': '#857a5a', 'crop': '#4b6038', 'plough': '#9a805e', 'olive': '#756f48', 'bare': '#b49a76', 'stripe': '#7e7f52', 'scrub': '#5d6040', 'dirt': '#b1876a', 'pale': '#b9a688', 'dust': '#a8987f', 'road': '#8d867c', 'verge': '#a19379'}
def noise(h, w, s): a = gaussian_filter(rng.standard_normal((h//4+2, w//4+2)), s/4); a = cv2.resize(a.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); return a/a.std()
def paint(x0, y0, x1, y1, k):      # map window, pixels per map px; returns linear light
    w, h = int((x1-x0)*k), int((y1-y0)*k); I = np.ones((h, w, 3), np.float32)*srgb(C['base']); q = lambda P: np.round((np.asarray(P, float)-(x0, y0))*k*16).astype(np.int64).clip(-2**30, 2**30).astype(np.int32); big, mid, fine = noise(h, w, 46*k), noise(h, w, 11*k), rng.standard_normal((h, w)).astype(np.float32)
    def roi(P, pad):        # only the patch a shape touches is repainted
        v = (np.asarray(P, float)-(x0, y0))*k; a, b = np.floor(v.min(0)-pad).astype(int), np.ceil(v.max(0)+pad).astype(int); a, b = np.maximum(a, 0), np.minimum(b, (w, h)); return None if (b <= a).any() else (slice(a[1], b[1]), slice(a[0], b[0]))
    def lay(m, c, a, blur, r):
        m = cv2.GaussianBlur(m[r], (0, 0), max(.4, blur*k))[..., None].astype(np.float32)/255*a; I[r] = I[r]*(1-m)+np.array(srgb(c) if isinstance(c, str) else c, np.float32)*m
    def area(P, c, a=1.0, blur=1.6):
        m = np.zeros((h, w), np.uint8); r = roi(P, 4*blur*k+4)
        if r: cv2.fillPoly(m, [q(P)], 255, cv2.LINE_AA, 4); lay(m, c, a, blur, r)
        return m
    def rows(P, m, ang, step, a):
        g = (np.cos(ang)*np.arange(w)[None]+np.sin(ang)*np.arange(h)[:, None])/k; I[:] = I*(1-(m[..., None]/255.)*a*(.5+.5*np.sin(g*6.283/step+mid*.5))[..., None])
    I *= (1+.10*big)[..., None]
    for P in geo.SCRUB: area(P, C['scrub'], .8, 7)
    for P in geo.BARE: area(P, C['bare'], .95, 5)
    for P in geo.PLOUGH+[geo.STRIPE]+geo.OLIVE+geo.CROP:
        t = 'crop' if P in geo.CROP else 'olive' if P in geo.OLIVE else 'stripe' if P is geo.STRIPE else 'plough'; v = np.array(P, float); e = v[np.argmax(np.linalg.norm(np.roll(v, -1, 0)-v, axis=1))-len(v)+0]; j = int(np.argmax(np.linalg.norm(np.roll(v, -1, 0)-v, axis=1))); e = np.roll(v, -1, 0)[j]-v[j]
        b = np.zeros((h, w), np.uint8); cv2.polylines(b, [q(P)], True, 255, max(1, int(3*k)), cv2.LINE_AA, 4); m = area(P, C[t], .96); rows(P, m, math.atan2(e[1], e[0])+1.5708, 5 if t != 'stripe' else 8, .16 if t != 'stripe' else .3); lay(b, '#5f5c3c', .55, 1.4, roi(P, 12*k+8))
    for P, n in geo.RUBBLE: area(P, '#c3bbae', .6, 5)
    def line(P, w_, c, a=1, blur=.9): m = np.zeros((h, w), np.uint8); cv2.polylines(m, [q(P)], False, 255, max(1, int(round(w_*3*k))), cv2.LINE_AA, 4); r = roi(P, (w_*3+5*blur)*k+4); r and lay(m, c, a, blur, r)
    for w_, t, P in geo.TRACKS: line(P, w_*1.5, '#8f8263', .5, 4); line(P, w_, C[t]); w_ > 3 and line(P, w_*.18, '#9d8a68', .5, 1.5)
    line(geo.ROAD, 10.5, C['verge'], .9, 4); line(geo.ROAD, 6.0, C['road'], 1, .5)
    I *= np.clip(1+.07*mid+.05*fine, .6, 1.5)[..., None]
    m = np.zeros((h, w), np.uint8); d = -S[:2]/S[2]*.55        # evening shadows, shortened so they read as soft pools of shade
    for a, b in SH:
        if a is None: x, y, t = b; P = [(x+t*.33*math.cos(i*.785)+u*d[0]*t*.55, y+t*.33*math.sin(i*.785)+u*d[1]*t*.55) for u in (0, 1) for i in range(8)]
        else: P = list(a)+[(p[0]+d[0]*b, p[1]+d[1]*b) for p in a]
        H = cv2.convexHull(q(px(P))); cv2.fillConvexPoly(m, H, 255, cv2.LINE_AA, 4)
    bd = np.array(geo.BODY)
    for i in range(len(bd)): a, b = bd[i], bd[(i+1) % len(bd)]; cv2.fillConvexPoly(m, cv2.convexHull(q(px([a, b, b+d*30, a+d*30]))), 255, cv2.LINE_AA, 4)
    m = cv2.GaussianBlur(m, (0, 0), max(.5, 2.0*k))[..., None]/255.; full, shade = lit((0, 0, 1))*VS, lit((0, 0, 1), 1, 0)*VS; return I*(full*(1-m)+shade*m)
def store(I): e = np.clip(I/1.1, 0, 1); s = np.where(e <= .0031308, e*12.92, 1.055*e**(1/2.4)-.055); ok, b = cv2.imencode('.webp', (s*255+.5).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 78]); print('ground KB', len(b)//1024); return base64.b64encode(b).decode()
NEAR = (0, 0, 2000, 992); SUNLIT = lit((0, 0, 1))*VS; COL = land.colour()
def far_picture(m=3072):      # the satellite picture, lit by the same low sun over the real relief
    gy, gx = np.gradient(land.h, 5.0); e1, e2 = en2xy((1, 0))-en2xy((0, 0)), en2xy((0, 1))-en2xy((0, 0)); sE, sN = float(S[:2]@e1), float(S[:2]@e2); q = 1/np.sqrt(1+gx**2+gy**2); nl = np.clip((-gx*sE+gy*sN+S[2])*q, 0, None); I = COL*(UP*.96+SC*np.clip(nl, .02, .6)[..., None])
    v = (np.arange(m)+.5)/m; E1 = land.unwarp(v); mx, my = np.meshgrid(((E1+land.H)/land.R-.5).astype(np.float32), ((land.H-land.unwarp(1-v))/land.R-.5).astype(np.float32)); return cv2.remap(gaussian_filter(I.astype(np.float32), (.35, .35, 0)), mx, my, cv2.INTER_CUBIC)
near = paint(*NEAR, 2.0); nh, nw = near.shape[:2]; X, Y = np.meshgrid((np.arange(nw)+.5)/2, (np.arange(nh)+.5)/2); edge = np.minimum(np.minimum(X, 2000-X), np.minimum(Y, 992-Y)); k = np.clip(edge/150+.16*gaussian_filter(rng.standard_normal((nh, nw)), 22)*22, 0, 1)*np.clip(edge/25, 0, 1); k = (k*k*(3-2*k))[..., None]
e = np.stack([(X-1000)/3, (496-Y)/3], -1); sat = np.stack([land.at(COL[..., i], e) for i in range(3)], -1)*SUNLIT; print('mean colour painted', near.mean((0, 1)).round(3), 'picture', sat.mean((0, 1)).round(3)); near = near*k+sat*(1-k)
j, i = np.nonzero(land.LAKE); i0, i1, j0, j1 = i.min()-4, i.max()+5, j.min()-4, j.max()+5; m = cv2.resize(cv2.GaussianBlur(land.LAKE[j0:j1, i0:i1].astype(np.float32), (0, 0), .8), None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC); ok, lake = cv2.imencode('.webp', np.repeat((np.clip(m, 0, 1)*255).astype(np.uint8)[..., None], 3, 2), [cv2.IMWRITE_WEBP_QUALITY, 85]); print('lake KB', len(lake)//1024)
o_ = en2xy((0, 0)); M = np.linalg.inv(np.stack([en2xy((1, 0))-o_, en2xy((0, 1))-o_], 1)); meta = dict(box=[int(i0*5-9000), int(9000-j1*5), int(i1*5-9000), int(9000-j0*5)], m=M.round(8).tolist(), o=np.round(o_, 3).tolist(), level=round(land.WATER, 2))
j, i = np.nonzero(land.LAKE); en = np.stack([land.E_[j, i], land.N_[j, i]], 1); dd = np.hypot(*(en-np.array(land.HERE)).T); mid = np.median(en, 0); pin = lambda e, z: [round(float(v), 1) for v in (en2xy(e)[0], z, -en2xy(e)[1])]; meta['pins'] = dict(dam=pin(land.sight(24)[1], land.WATER), airport=pin((-1230, -2400), zt+30)); meta['km'] = dict(dam=round(float(np.percentile(dd, .5))/1000, 1), airport=round(float(np.hypot(*(np.array((-1219, -2290))-land.HERE)))/1000, 1)); print(meta)
js = 'window.SOUK=window.SOUK||{};window.SOUK["land"]='+__import__('json').dumps(dict(near=store(near), far=store(far_picture()), lake=base64.b64encode(lake).decode(), **meta), separators=(',', ':'))+';\n'; open(OUT+'/data/land.js', 'w').write(js)
g = (0, 0, 1); one = np.ones(3)*1.0/VS*1.1
def sheet(name, win, z, hole=None):
    x0, y0, x1, y1 = win; n = 12 if not hole else 28; gx = sorted(set(np.linspace(x0, x1, n).tolist()+([hole[0], hole[2]] if hole else []))); gy = sorted(set(np.linspace(y0, y1, n).tolist()+([hole[1], hole[3]] if hole else [])))
    for a, b in zip(gx[:-1], gx[1:]):
        for c, d in zip(gy[:-1], gy[1:]):
            if hole and hole[0] <= (a+b)/2 <= hole[2] and hole[1] <= (c+d)/2 <= hole[3]: continue
            P = [(a, d), (b, d), (b, c), (a, c)]; B[name].quad([(*xy(p), z) for p in P], g, [((p[0]-x0)/(x1-x0), 1-(p[1]-y0)/(y1-y0)) for p in P], [one]*4)
sheet('land', NEAR, -.02); 
P_, z_, I_ = land.mesh(); q_ = en2xy(P_); uv_ = land.warp(P_); B['landfar'].r = [[q_[i, 0], z_[i], -q_[i, 1], 0, 1, 0, uv_[i, 0], uv_[i, 1], 0, 0, *one] for i in range(len(P_))]; B['landfar'].i = I_.tolist()
out = [b.out(m) for m, b in B.items()]; print({m['mat']: len(m['idx'])//3 for m in out}, 'houses', len(HS)); pickle.dump(out, open(WORK+'/city.pkl', 'wb'))
