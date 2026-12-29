"""Low-rise neighbourhood around the plot, shaded analytically for the same evening sun. Writes city.pkl. Run: python city.py"""
import numpy as np, pickle, random, math
from lib import WORK, srgb
from sky import SUN
rnd = random.Random(12); VS = 3.0          # vertex light is stored divided by VS
S = SUN; SC = np.array([1, .62, .34])*2.3; UP = np.array([.50, .52, .62]); SIDE = np.array([.62, .54, .54]); GND = np.array([.16, .13, .10])
def lit(n, ao=1.0, sun=1.0):
    n = np.asarray(n, float); amb = UP*max(n[2], 0)+SIDE*(1-abs(n[2]))+GND*max(-n[2], 0); return (amb*ao+SC*max(0, n@S)*sun)/VS
class Buf:
    def __init__(s): s.r = []; s.i = []
    def quad(s, p, n, uv, c):
        o = len(s.r); 
        for a, b, d in zip(p, uv, c): s.r.append([a[0], a[2], -a[1], n[0], n[2], -n[1], b[0], b[1], 0, 0, *d])
        s.i += [o, o+1, o+2, o, o+2, o+3]
    def out(s, m): return dict(mat=m, a=np.array(s.r, np.float32), idx=np.array(s.i, np.uint32))
B = {k: Buf() for k in ('cbld', 'croof', 'cgreen', 'cground', 'croad')}
def box(cx, cy, w, d, h, rot, tint):
    c, s = math.cos(rot), math.sin(rot); R = lambda x, y: (cx+x*c-y*s, cy+x*s+y*c); X, Y = w/2, d/2; k = [R(-X, -Y), R(X, -Y), R(X, Y), R(-X, Y)]; t = np.array(tint); off = rnd.randrange(8)*3.2
    for i in range(4):
        a, b = k[i], k[(i+1) % 4]; L = math.dist(a, b); n = ((b[1]-a[1])/L, -(b[0]-a[0])/L, 0); lo, hi = lit(n, .55, .75)*t, lit(n, 1)*t
        B['cbld'].quad([(*a, 0), (*b, 0), (*b, h), (*a, h)], n, [(off, 0), (off+L, 0), (off+L, h), (off, h)], [lo, lo, hi, hi])
    c4 = [lit((0, 0, 1))*t*.9]*4; B['croof'].quad([(*p, h) for p in k], (0, 0, 1), [(0, 0)]*4, c4)
    if h < 17 and rnd.random() < .6:       # stair head and water tank
        x, y = R(rnd.uniform(-X*.5, X*.5), rnd.uniform(-Y*.5, Y*.5)); q = 1.4
        for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
            P = [(x-q, y-q), (x+q, y-q), (x+q, y+q), (x-q, y+q)]; a, b = P[i], P[(i+1) % 4]; B['croof'].quad([(*a, h), (*b, h), (*b, h+2.4), (*a, h+2.4)], n, [(0, 0)]*4, [lit(n)*t]*4)
        B['croof'].quad([(*p, h+2.4) for p in P], (0, 0, 1), [(0, 0)]*4, c4)
phi = (1+5**.5)/2; IV = np.array([(-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0), (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi), (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)])/math.hypot(1, phi)
IF = [(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
def tree(x, y, h):
    if math.hypot(x-5, y) < 185: return leafy(x, y, h)
    b = B['cgreen']; g = np.array(srgb(rnd.choice(['#5c7440', '#51693a', '#6b7a42', '#47603a']))); 
    for _ in range(1):
        ox, oy, oz, r = rnd.uniform(-.2, .2)*h, rnd.uniform(-.2, .2)*h, h*rnd.uniform(.5, .66), h*rnd.uniform(.26, .36); o = len(b.r); j = [rnd.uniform(.78, 1.2) for _ in IV]
        for v, q in zip(IV, j): b.r.append([x+ox+v[0]*r*q, max(.1, oz+v[2]*r*q*.9), -(y+oy+v[1]*r*q), v[0], v[2], -v[1], 0, 0, 0, 0, *(lit(v, .8, .8)*g*(1.0+.35*v[2]))])
        for f in IF: b.i += [o+i for i in f]
def leafy(x, y, h):          # near the plot, trees are made of leaves like the ones in the garden
    b = B['cgreen']; g = np.array(srgb(rnd.choice(['#5c7440', '#51693a', '#6b7a42', '#47603a']))); bl = [(rnd.uniform(-.17, .17)*h, rnd.uniform(-.17, .17)*h, h*rnd.uniform(.5, .74), h*rnd.uniform(.2, .3)) for _ in range(4)]
    for i in range(3): a = i*2.094; o = len(b.r); r = .028*h; [b.r.append([x+r*math.cos(q), z, -(y+r*math.sin(q)), 0, 0, 0, 0, 0, 0, 0, *(np.array([.05, .035, .025]))]) for q, z in ((a, 0), (a+2.094, 0), (a+2.094, h*.6), (a, h*.6))]; b.i += [o, o+1, o+2, o, o+2, o+3]
    for i in range(int(34+h*6)):
        ox, oy, oz, r = bl[i % 4]; v = np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(.25, .8)]); v /= np.linalg.norm(v); p = np.array([x+ox, y+oy, oz])+v*r*rnd.uniform(.7, 1.05); d = v+np.array([rnd.uniform(-.9, .9), rnd.uniform(-.9, .9), rnd.uniform(-.7, .3)]); d /= np.linalg.norm(d); w = np.cross(d, [rnd.uniform(-1, 1), rnd.uniform(-1, 1), 1]); w /= max(np.linalg.norm(w), 1e-3); L = rnd.uniform(1.0, 1.7)*(.6+h*.055); o = len(b.r); c = lit(v, .55+.45*max(0, v[2]), .75)*g*rnd.uniform(.75, 1.25)
        for q in (p, p+d*L*.5+w*L*.3, p+d*L, p+d*L*.5-w*L*.3): b.r.append([q[0], q[2], -q[1], 0, 0, 0, 0, 0, 0, 0, *c])
        b.i += [o, o+1, o+2, o, o+2, o+3]
inside = lambda x, y, m=0: -75-m < x < 85+m and -62-m < y < 60+m
road = lambda x, y, m=0: (-49-m < y < -36+m) or (73-m < x < 86+m)
W = np.array(srgb('#ebe5da')); tints = [W, W*.92, np.array(srgb('#ddd2bf')), np.array(srgb('#e6dfd2')), np.array(srgb('#cbb9a0')), np.array(srgb('#e2d9cc'))]
STEP = 25
for i in range(-34, 35):
    for j in range(-34, 35):
        cx, cy = 5+i*STEP+(abs(i)//4)*8*(1 if i > 0 else -1), -5+j*STEP+(abs(j)//4)*8*(1 if j > 0 else -1); r = math.hypot(cx, cy)
        if inside(cx, cy, 16) or road(cx, cy, 14) or r > 840: continue
        q = rnd.random(); park = math.sin(i*.55+1)*math.cos(j*.47) > .72
        if not park and q < .84-.25*(r/840):
            hh = rnd.choice([7, 7.4, 10.4, 10.4, 10.8, 13.6]); 
            if r > 220 and rnd.random() < .035: hh = rnd.uniform(22, 44)
            w, d = rnd.uniform(13, 20), rnd.uniform(12, 19); t = rnd.choice(tints); box(cx+rnd.uniform(-2, 2), cy+rnd.uniform(-2, 2), w, d, hh, 0, t)
            if rnd.random() < .4 and hh < 15: box(cx+rnd.uniform(-3, 3), cy+rnd.uniform(-3, 3), w*.6, d*.7, hh+3.2, 0, t)
        for _ in range((5 if park else 1) if r < 420 else (2 if park else (rnd.random() < .5))):
            x, y = cx+rnd.uniform(-12, 12), cy+rnd.choice([-1, 1])*rnd.uniform(9, 13); 
            if not road(x, y, 4) and not inside(x, y, 3): tree(x, y, rnd.uniform(4.5, 9))
for a in range(-800, 801, 13):         # avenue trees
    for y in (-54, -31):
        if not inside(a, y, 2) and rnd.random() < .8: tree(a+rnd.uniform(-2, 2), y+rnd.uniform(-1, 1), rnd.uniform(5, 8))
    for x in (69, 91):
        if not inside(x, a, 2) and rnd.random() < .8: tree(x, a, rnd.uniform(5, 8))
# hedges and trees right against the plot edge soften the join
for _ in range(170):
    s = rnd.randrange(3); x, y = [(rnd.uniform(-84, -76), rnd.uniform(-34, 66)), (rnd.uniform(-76, 72), rnd.uniform(61, 70)), (rnd.uniform(-80, 72), rnd.uniform(-72, -62.5))][s]; tree(x, y, rnd.uniform(4, 8.5))
gl = lit((0, 0, 1)); gc = np.array(srgb('#7d7a55'))*gl; n = 40; R = [0, 60, 160, 340, 620, 1000, 1700, 3200]
for a in range(n):
    for b in range(len(R)-1):
        P = [(R[b+(u in (1, 2))]*math.cos(2*math.pi*(a+(u in (2, 3)))/n), R[b+(u in (1, 2))]*math.sin(2*math.pi*(a+(u in (2, 3)))/n), -.45) for u in range(4)]; B['cground'].quad(P, (0, 0, 1), [(p[0], p[1]) for p in P], [gc*(1-.25*math.sin(a*2.1+b))]*4)
rc = np.array(srgb('#55524f'))*gl
def rd(x0, y0, x1, y1, c=rc, z=.02): B['croad'].quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1), [(0, 0)]*4, [c]*4)
rd(-1500, -48, -75, -37.5); rd(74, -48, 1500, -37.5); rd(74, -1500, 85, -62); rd(74, 60, 85, 1500); pv = np.array(srgb('#b3a491'))*gl
rd(-1500, -37.5, -75, -34, pv); rd(85, -37.5, 1500, -34, pv); rd(-1500, -51, -75, -48, pv); rd(-75, -51, 74, -48, pv, -.1); rd(85, -51, 1500, -48, pv)
for i in range(-34, 35, 4):
    x = 5+i*STEP+(abs(i)//4)*8*(1 if i > 0 else -1)-16.5
    if abs(x-79) > 14 and not -92 < x < 85: rd(x-3.5, -900, x+3.5, 900)
    y = -5+i*STEP+(abs(i)//4)*8*(1 if i > 0 else -1)-16.5
    if abs(y+42) > 14 and not -66 < y < 66: rd(-900, y-3.5, 900, y+3.5)
out = [b.out(m) for m, b in B.items()]; print({m['mat']: len(m['idx'])//3 for m in out}); pickle.dump(out, open(WORK+'/city.pkl', 'wb'))
