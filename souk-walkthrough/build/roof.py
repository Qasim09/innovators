# the Sky Garden on the roof, runs inside floor34.py. No sheet was drawn for it: pool, lounge, lawn, screen, pods and cabanas stand where tower.py shows them, stairs and lifts come up where the floors below have them
from shapely.geometry import box
from geo import BODY
OUTP = Polygon(BODY); CO = box(20.6, 13.6, 45.7, 27.2); DK = box(22, 1.6, 45, 12.6); PL = box(23, 1.4, 39.4, 6.6); LAWN = box(24.4, 28.9, 43, 34); LO = box(49, 15, 58.5, 28); rn = random.Random(5)
HEAD = [box(15.8, 31.9, 20.5, 35.8), box(20.2, 27.25, 23.5, 29.9), box(13.9, 4.35, 20.4, 8.9), box(58.0, 36.1, 64.0, 40.5)]; HU = unary_union(HEAD).intersection(OUTP.buffer(-.02))
body = OUTP.difference(CO); prism('white', body, -.3, -.06, False); prism('paving', body.difference(unary_union([DK, LAWN, LO, HU])), -.06, 0, sides=False); prism('deck', DK.difference(PL), -.02, .05)
cen = lambda a, b: ((a[0]+b[0])/2, (a[1]+b[1])/2)
def parapet(a, b):
    a, b = np.array(a, float), np.array(b, float); l = strip([a, b], .24); prism('white', l, -.3, .35); prism('glasst', strip([a, b], .014), .35, 1.13, False); prism('brass', strip([a, b], .05), 1.13, 1.17, bottom=True); n = max(1, round(math.dist(a, b)/2)); [prism('blackm', Point(*(a+(b-a)*i/n)).buffer(.022, 2), .35, 1.13) for i in range(n+1)]
ring = list(OUTP.buffer(-.12, join_style=2).exterior.coords)
for a, b in zip(ring, ring[1:]): parapet(a, b)
c_ = list(CO.buffer(.12, join_style=2).exterior.coords)
for a, b in zip(c_, c_[1:]): parapet(a, b)
# the two round towers end in a white lip with a lit halo above
HAL = []
for x, y, rz in ((20.3+32.65, 0, 0), (*cen(BODY[7], BODY[0]), math.degrees(math.atan2(BODY[0][1]-BODY[7][1], BODY[0][0]-BODY[7][0])))):
    with k.push(x, y, 0, rz):
        k.box('white', -6.36, .0, .0, 6.36, .45, .95, .03, 1); k.box('white', -5.0, -1.1, -.3, 5.0, .0, 1.25, .25, 3)
        k.lathe('white', [(4.7, 2.95), (6.9, 2.95), (7.15, 3.12), (6.95, 3.42), (4.75, 3.42), (4.6, 3.2), (4.7, 2.95)], 64, 0, 1.6); k.lathe('cove', [(5.4, 2.944), (5.2, 2.944)], 64, 0, 1.6, 0, False); M_ = k.stack[-1]; HAL.append((M_ @ Vector((0, 1.6, 0)))[:2]); a_ = [200, 270, 340, 60, 120]
        for a in a_: k.cyl('dark', 5.6*math.cos(math.radians(a)), 1.6+5.6*math.sin(math.radians(a)), 0, 2.97, .11, seg=12)
# ---------- stair and lift heads
for g in HEAD:
    g = g.intersection(OUTP.buffer(-.13)); prism('dark2', g, 0, 3.0, 'cap'); prism('white', g.buffer(.45, join_style=2).intersection(OUTP), 3.0, 3.22, bottom=True)
def dbl(x, y, rz, lift=False):
    with k.push(x, y, 0, rz):
        k.box('brass', -.62, -.05, 0, .62, .02, 2.28); m = 'steel' if lift else 'walnut'; k.box(m, -.55, -.065, .01, -.004, -.03, 2.2); k.box(m, .004, -.065, .01, .55, -.03, 2.2); k.box('cove', -.3, -.06, 2.45, .3, -.02, 2.48)
        if lift: k.box('tv', .72, -.02, 1.02, .8, 0, 1.2)
        else: [k.box('brass', s*.08-.012, -.11, .9, s*.08+.012, -.065, 1.3) for s in (-1, 1)]
    a = math.radians(rz); spots.append((x+.5*math.sin(a), y-.5*math.cos(a), 2.9, 30, 1))
dbl(20.5, 33.8, 90); dbl(21.85, 29.9, 180, True); dbl(19.3, 8.9, 180); dbl(17.2, 8.9, 180, True); dbl(58.95, 36.1, 0); dbl(61.15, 36.1, 0, True)
# ---------- pool and sun deck
pin = box(23.4, 1.8, 39, 6.2); prism('white', PL.difference(pin), 0, .46, bottom=False); prism('tiled', pin, 0, .05, sides=False); prism('pool', pin, .30, .40, sides=False); prism('cove', pin.buffer(-.02).difference(pin.buffer(-.05)), .402, .407, sides=False)
prism('walnut', box(36.2, 6.6, 38.4, 7.1), 0, .24); prism('walnut', box(22, 6.6, 22.01, 6.61), 0, .01)
def sunbed():
    k.box('walnut', -.36, -1.0, .15, .36, .95, .22); [k.box('blackm', sx*.3-.025, y-.025, 0, sx*.3+.025, y+.025, .15) for sx in (-1, 1) for y in (-.85, .8)]; k.box('linen', -.34, -.98, .22, .34, .42, .32, .04, 2)
    with k.push(0, .40, .24, 0, 32): k.box('linen', -.34, 0, 0, .34, .72, .10, .04, 2); k.box('rust', -.22, .48, .1, .22, .68, .18, .04, 2)
for i in range(6):
    with k.push(24.6+i*2.3, 9.3, .05, 0): sunbed()
    if i % 2 == 0:
        with k.push(25.75+i*2.3, 9.9, .05): k.cyl('blackm', 0, 0, 0, 2.5, .03, seg=8); k.cyl('charcoal', 0, 0, 0, .08, .28, seg=20); k.lathe('canvas', [(1.45, 2.28), (0, 2.72)], 8, 0, 0, 0, False); k.lathe('sand', [(0, 2.66), (1.43, 2.25), (1.45, 2.28)], 8, 0, 0, 0, False); k.cyl('walnut', .0, -.0, .42, .45, .26, seg=18)
def pergola(x, y, w, d, h=2.75, rz=0, kind='sofa'):
    with k.push(x, y, 0, rz):
        for a in (0, w):
            for b in (0, d): k.box('dark', a-.07, b-.07, 0, a+.07, b+.07, h)
        k.box('dark', -.25, -.1, h, w+.25, .1, h+.18); k.box('dark', -.25, d-.1, h, w+.25, d+.1, h+.18); n = int(w/.34)
        for i in range(n+1): k.box('walnut', w*i/n-.035, -.3, h+.18, w*i/n+.035, d+.3, h+.3)
        for a in (.14, w-.14):
            with k.push(a, d-.45, 0, 90): fu.curtain(k, .6, h)
        prism_ = k.box('walnut', .0, .0, .0, w, d, .05) if kind == 'sofa' else None
        if kind == 'sofa':
            with k.push(w/2, d-.15, .05): fu.sofa(k, min(2.6, w-.9), .9, 0, 'linen')
            with k.push(w/2, d-1.75, .05): fu.coffee(k, .42, .36)
            with k.push(.75, d-2.1, .05, 60): fu.lounge_chair(k)
        else:          # BBQ pod: grill counter, high table
            k.box('walnutd', .25, d-.75, 0, w-.25, d-.1, .9); k.box('marble', .2, d-.8, .9, w-.2, d-.05, .95); k.box('steel', w/2-.5, d-.72, .95, w/2+.5, d-.14, 1.06); k.box('blackm', w/2-.46, d-.68, 1.06, w/2+.46, d-.18, 1.075)
            [k.box('steel', w/2-.44+j*.08, d-.68, 1.08, w/2-.42+j*.08, d-.18, 1.095) for j in range(12)]; k.box('cove', .3, d-.765, .1, w-.3, d-.75, .13); k.box('walnut', w/2-.95, .55, .71, w/2+.95, 1.35, .75); [k.box('blackm', w/2+s*.75-.03, .65, 0, w/2+s*.75+.03, 1.25, .71) for s in (-1, 1)]
            for s in (-1, 1): k.box('olive', w/2-.9, .95+s*.72-.16, .42, w/2+.9, .95+s*.72+.16, .47); [k.box('blackm', w/2+q*.7-.02, .95+s*.72-.12, 0, w/2+q*.7+.02, .95+s*.72+.12, .42) for q in (-1, 1)]
            fu.vase(k, w/2, .95, .75, .18, .06)
        for a in np.arange(.5, w-.2, .8): k.ell('lampglow', a, d/2, h-.18, .055, .055, .07, 8); k.box('blackm', a-.004, d/2-.004, h-.12, a+.004, d/2+.004, h+.2)
        k.box('dark', .0, d/2-.02, h+.14, w, d/2+.02, h+.18); v = k.stack[-1] @ Vector((w/2, d/2, 0)); spots.append((v.x, v.y, h-.3, 45, 1))
pergola(40.0, 7.6, 4.4, 4)
for i in range(4): pergola(22+i*5.2, 35.2, 4, 3.0, kind='bbq' if i % 2 == 0 else 'sofa')
# ---------- lawn and the open-air screen
prism('white', LAWN.buffer(.14, join_style=2).difference(LAWN), 0, .035); prism('grass', LAWN, 0, .03, sides=False)
k.box('screen', 44.62, 28.9, .9, 44.8, 33.9, 3.7); k.box('dark', 44.8, 29.2, 0, 45.0, 29.5, 3.72); k.box('dark', 44.8, 33.3, 0, 45.0, 33.6, 3.72); k.box('blackm', 44.60, 28.84, .84, 44.82, 33.96, .9); k.box('blackm', 44.60, 28.84, 3.7, 44.82, 33.96, 3.76); k.box('sand', 44.60, 28.95, .95, 44.615, 33.85, 3.65)
for i, (x, y) in enumerate(((40.2, 30.2), (40.4, 31.6), (40.1, 33.0), (37.9, 29.9), (37.6, 31.3), (37.9, 32.8), (35.4, 30.4), (35.2, 32.2))):
    with k.push(x, y, .03, rn.uniform(-15, 15)): m = ['rust', 'linen', 'olive', 'sand', 'green'][i % 5]; k.ell(m, 0, 0, .24, .46, .44, .26, 18); k.ell(m, -.2, 0, .5, .24, .36, .30, 14)
P_ = [(24.8, 29.4), (43.0, 29.4)], [(24.8, 33.6), (43.0, 33.6)], [(24.8, 29.4), (43.0, 33.6)]
for x, y in ((24.5, 29.1), (43.1, 29.1), (24.5, 33.9), (43.1, 33.9)): k.cyl('blackm', x, y, 0, 3.3, .035, seg=8)
for a, b in (((24.5, 29.1), (43.1, 29.1)), ((24.5, 33.9), (43.1, 33.9)), ((24.5, 29.1), (43.1, 33.9)), ((24.5, 33.9), (43.1, 29.1))):
    pt = [(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, 3.28-.5*4*t*(1-t)) for t in np.linspace(0, 1, 25)]; k.tube('blackm', pt, .006, 4); [k.ell('lampglow', *p[:2], p[2]-.07, .035, .035, .045, 6) for p in pt[1:-1]]
# ---------- sky lounge: a glass pavilion to walk into, with the bar at its back
hl = 3.3; prism('walnut', LO, -.06, 0, sides=False); prism('ceil', LO.buffer(1.2, join_style=2), hl, hl+.05, bottom=True, sides=False); prism('white', LO.buffer(1.2, join_style=2), hl+.05, hl+.4, 'cap', bottom=True)
LW = [((58.5, 15), (58.5, 28)), ((49, 28), (58.5, 28))]
for a, b in LW: prism('wall', strip([np.array(a), np.array(b)], .2), 0, hl, 'cap')
def glass(a, b, gate=None):
    a, b = np.array(a, float), np.array(b, float); L = math.dist(a, b); d = (b-a)/L; n = round(L/1.45)
    for i in range(n+1): p = a+d*L*i/n; prism('blackm', strip([p-d*.03, p+d*.03], .1), 0, hl, False)
    for i in range(n):
        if gate and i in gate: continue
        prism('glasst', strip([a+d*L*i/n, a+d*L*(i+1)/n], .012), .08, hl, False); prism('blackm', strip([a+d*L*i/n, a+d*L*(i+1)/n], .08), 0, .08)
glass((49, 15), (58.5, 15), (2, 3)); glass((49, 15), (49, 28), (4,))
with k.push(58.38, 21.5, 0, -90):
    k.box('walnutd', -3.6, -.42, 0, 3.6, 0, .9); k.box('marble', -3.65, -.46, .9, 3.65, 0, .94); k.box('panel', -3.6, -.03, .94, 3.6, 0, 2.9)
    for z in (1.4, 1.85, 2.3): k.box('walnut', -3.5, -.28, z, 3.5, -.03, z+.03); k.box('cove', -3.45, -.05, z-.02, 3.45, -.03, z); [k.cyl(rn.choice(['green', 'rust', 'sand', 'olive', 'ceramic', 'brass']), x, -.15, z+.03, z+.03+rn.uniform(.2, .32), .042, .02, seg=8) for x in np.arange(-3.35, 3.4, .17)]
    k.box('walnut', -3.0, -2.0, 0, 3.0, -1.5, 1.04); k.box('marble', -3.08, -2.15, 1.04, 3.08, -1.42, 1.09); k.box('cove', -2.95, -2.015, .1, 2.95, -2.0, .13)
    for x in np.arange(-2.6, 2.7, .74):
        with k.push(x, -2.5): k.lathe('green', [(0, .70), (.17, .70), (.18, .76), (0, .78)], 14, 0, 0); k.cyl('brass', 0, 0, 0, .7, .016, seg=8); k.cyl('brass', 0, 0, 0, .02, .18, seg=16)
def tset(c):
    k.cyl('marble', 0, 0, .72, .75, .42, seg=26); k.cyl('blackm', 0, 0, 0, .72, .03, seg=8); k.cyl('blackm', 0, 0, 0, .02, .24, seg=16); k.cyl('ceramic', 0, 0, .75, .82, .03, seg=8); k.ell('lampglow', 0, 0, .86, .03, .03, .04, 8)
    for a in (0, 90, 180, 270):
        with k.push(0, 0, 0, a), k.push(0, .68): fu.chair(k, c)
for x, y in ((50.9, 17.3), (53.4, 17.3), (50.9, 20.0), (50.9, 25.6), (53.5, 25.6)):
    with k.push(x, y, 0, rn.choice((0, 45))): tset(rn.choice(['green', 'boucle', 'rust']))
    with k.push(x, y): fu.pendant(k, 2.1, hl)
for x in (50.6, 53.4, 56.2):
    for y in (16.6, 19.2, 21.8, 24.4, 27): k.lathe('spot', [(.04, hl-.003), (0, hl-.003)], 8, x, y, 0, False); spots.append((x, y, hl-.03, 42, 1))
# ---------- under the halos: round seats; a fire bowl in the west garden
def ringseat(R_, a0, a1, m='linen'):
    k.lathe('walnut', [(R_, .0), (R_, .36), (R_+.85, .36), (R_+.85, 0)], 30, 0, 0, 0, True, a0, a1); k.lathe(m, [(R_+.02, .36), (R_, .40), (R_+.02, .48), (R_+.60, .50), (R_+.62, .50), (R_+.66, .82), (R_+.84, .82), (R_+.85, .36)], 30, 0, 0, 0, True, a0, a1)
def firebowl(): k.lathe('charcoal', [(.3, 0), (.62, .34), (.60, .36), (.52, .32), (0, .30)], 28, 0, 0); [k.ell('lampglow', .2*math.cos(a), .2*math.sin(a), .40, .05, .05, .13, 8) for a in np.arange(0, 6.2, 1.05)]; k.ell('lampglow', 0, 0, .46, .08, .08, .2, 10); v = k.stack[-1] @ Vector((0, 0, 0)); spots.append((v.x, v.y, 2.6, 22, 1))
with k.push(HAL[0][0], HAL[0][1]+1.7): ringseat(1.75, 190, 350); firebowl()
with k.push(HAL[1][0]+2.0, HAL[1][1]+1.2): ringseat(1.75, 140, 300, 'sand'); firebowl()
with k.push(11.3, 21.0): ringseat(1.75, 100, 260, 'linen'); firebowl()
for x, y, a in ((12.9, 22.6, 130), (12.9, 19.4, 50), (50.6, 5.9, 200), (55.3, 5.9, 160), (47.4, 8.0, 90)):
    with k.push(x, y, 0, a): fu.lounge_chair(k)
for x, y in ((13.5, 26.6), (16.6, 26.6), (16.6, 22.4), (16.4, 18.0)):
    with k.push(x, y): tset('olive'); k.cyl('blackm', 0, 0, .75, 2.55, .025, seg=8); k.lathe('canvas', [(1.5, 2.3), (0, 2.75)], 8, 0, 0, 0, False); k.lathe('sand', [(0, 2.69), (1.48, 2.27), (1.5, 2.3)], 8, 0, 0, 0, False)
# ---------- planting
def tree(x, y, h, mat, n=620, size=.20):
    r = rn; k.cyl('white2', x, y, 0, .62, .95, 1.08, 26); k.cyl('soil', x, y, .58, .625, .98, seg=20)
    with k.push(x, y, .6, r.uniform(0, 360)):
        k.tube('bark', [(0, 0, 0), (.05*h*.2, 0, h*.25), (0, .03*h*.3, h*.5)], .022*h, 8); bl = [(0, 0, h*.72, h*.27)]
        for i in range(5): a = i*1.257+r.random(); d = h*r.uniform(.16, .24); zz = h*r.uniform(.52, .78); bl.append((d*math.cos(a), d*math.sin(a), zz, h*r.uniform(.14, .2))); k.tube('bark', [(0, 0, h*.38), (d*.6*math.cos(a), d*.6*math.sin(a), zz-h*.08)], .011*h, 5)
        P = []; S_ = sum(b[3]**2 for b in bl)
        for bx, by, bz, br in bl:
            for _ in range(int(n*br*br/S_)): a = r.uniform(0, 6.2832); c = r.uniform(-.75, 1); s = math.sqrt(1-min(1, c*c)); q = br*r.uniform(.62, 1.05); P.append(((bx+q*s*math.cos(a), by+q*s*math.sin(a), bz+q*c*.85), (s*math.cos(a), s*math.sin(a), c+.25)))
        k.leaves(mat, P, size, r, .15)
    with k.push(x, y, .6): fu.bush(k, .72, .05, random.Random(int(x*9)), 90, size=.13)
for x, y, h in ((13.3, 11.2, 3.1), (19.0, 11.2, 3.0), (46.9, 12.2, 3.2), (57.4, 11.2, 3.2), (61.0, 31.2, 3.0), (47.2, 30.2, 3.2), (53, 37.4, 3.2), (55.5, 32.2, 3.1), (21.9, 31.7, 2.8), (8.4, 15.4, 2.9)): tree(x, y, h, rn.choice(['leaf', 'leaf2']))
def pl(x0, y0, x1, y1):
    L = math.dist((x0, y0), (x1, y1))
    with k.push((x0+x1)/2, (y0+y1)/2, 0, math.degrees(math.atan2(y1-y0, x1-x0))): fu.planter(k, L, .5, .5, 55)
for q in ((40.2, .75, 45, .75), (46.3, 14.2, 46.3, 19.2), (46.3, 21.8, 46.3, 26.8), (22.5, 27.85, 44.5, 27.85) if 0 else (25, 27.95, 33, 27.95), (35, 27.95, 43.5, 27.95), (62.3, 29.5, 63.0, 34.5), (59.3, 6.2, 60.7, 17), (5.2, 17.6, 8.6, 22.5), (9.6, 24.1, 13.2, 29.4), (42.5, 39.9, 50, 39.9)): pl(*q)
# ---------- where a visitor can stand, the views
RM = []
for id, name, dims, c, l in (('pool', 'Infinity Pool', 'Pool and sun deck', (40.0, 7.0), (27.0, 5.0)), ('lounge', 'Sky Lounge', 'Restaurant and bar', (50.0, 15.8), (57.0, 22.6)), ('terrace', 'Halo Terrace', 'Round seats above the city', (49.6, 10.6), (53.6, 1.0)), ('lawn', 'Event Lawn', 'Open-air screen', (26.2, 31.3), (44, 31.3)), ('bbq', 'BBQ Pods', 'Grills under timber pergolas', (29.6, 34.6), (22.5, 37.2)), ('garden', 'West Garden', 'Fire bowl and garden tables', (17.9, 15.9), (11.2, 22.4)), ('court', 'Courtyard Edge', "Open courtyard, 81' × 44'", (19.6, 14.6), (38, 23.5)), ('round', 'Round Tower', 'Halo above the round bay', (11.0, 14.0), (5.0, 8.4)), ('lift', 'Lift Lobby', 'East lifts and stair', (59.6, 32.6), (60.6, 38))):
    RM.append(dict(id=id, name=name, dims=dims, at=[c[0], -c[1]], cam=[c[0], 1.55, -c[1]], look=[l[0], 1.1 if id != 'court' else .5, -l[1]], fov=72))
b = OUTP.bounds; free, x0, y0, C, nx, ny = grid(k.parts, [], None, lim=b); import cv2 as _cv
msk = np.zeros(free.shape, np.uint8); zone_ = OUTP.buffer(-.42, join_style=2).difference(unary_union([CO.buffer(.4), HU.buffer(.15), PL.buffer(.15)]))
for p in polys(zone_):
    m1 = np.zeros_like(msk); R_ = [np.round((np.array(r.coords)-(x0, y0))/C*16-8).astype(np.int32) for r in (p.exterior, *p.interiors)]; _cv.fillPoly(m1, R_, 1, shift=4); msk |= m1
free &= msk > 0; free = reachable(free, x0, y0, C, (47.6, 10.4))
OUP = OUTP.buffer(.02)
OUT_ = lambda c, n: .4 if c[2] < -.1 else 1.0
bb = OUTP.bounds; meta = dict(id='wr', title='Sky Garden', area=0, W=bb[2], D=bb[3], H=H, bal=0, rooms=RM, pos=[0, 0], rot=0, shops=0, doors=[])
finish('wr', meta, free, x0, y0, C)
if '--count' in sys.argv:
    from collections import Counter
    c_ = Counter(); [c_.update({p[0]: len(p[2])}) for p in k.parts]; print(sum(c_.values()), c_.most_common(20))
