# the two parking levels, runs inside floor34.py. Bays, ramps, service rooms and stair halls stand where sheets A-01 and A-02 draw them
from shapely.geometry import box
S = lambda *a: np.array(W2(PX(*a))); PS = lambda *a: Polygon(S(*a)).buffer(0); ONE = KEY == 'b1'; FH = 3.5; H2 = 2.3
UD = (lambda x, y: ((x-369.4)/.822, (y-175.5)/.8215)) if ONE else (lambda x, y: ((x-40.8)/1.0033, (y-188.1)/1.0035))          # a point of the sheet as displayed -> plan units
OUTP = Polygon(W2(D['out'])).buffer(0); INN = OUTP.buffer(-.40, join_style=2); BAY = 'bay1' if ONE else 'bay2'
if ONE:
    BH = [(1061, 161), (1306, 147), (952, 270), (1061, 270), (952, 324), (1061, 324), (1061, 392), (707, 392), (707, 446), (707, 501), (707, 569), (707, 624), (707, 678), (952, 501), (1061, 501), (952, 569), (1061, 569), (1306, 392), (1415, 392), (1306, 501), (1415, 501), (1306, 569), (1415, 569), (952, 855), (1061, 855), (1306, 855), (1415, 855), (1659, 855), *[(x, 921+54.4*i) for x in (1061, 1306, 1415, 1659) for i in range(3)], *[(x, 1098) for x in (1061, 1306, 1415, 1659)]]
    BV = [(652, 570), *[(x+54.4*i, 746) for x in (993, 1346) for i in range(3)], *[(639+54.4*i, 887) for i in range(3)]]; BA = [(570, 689, 34), (531, 745, 34), (569, 877, -56)]; bw, bh = 109, 54.4
else:
    BH = [(883, 169), (1182, 153), *[(x, y) for x in (750, 883) for y in (303, 369)], (883, 452), *[(450, y) for y in (452, 519, 586, 669, 735, 802)], *[(x, y) for x in (750, 883, 1182, 1315) for y in (586, 669)], (1182, 452), (1315, 452), *[(1615, y) for y in (303, 369, 452, 519, 586, 669, 735, 802, 885, 951, 1018, 1099, 1165, 1232, 1315)], *[(x, 1018) for x in (750, 883, 1182, 1315)], *[(x, 1099+66.5*i) for x in (883, 1182, 1315) for i in range(3)], *[(x, 1315) for x in (883, 1182, 1315)]]
    BV = [(384, 670), *[(x+66.5*i, 885) for x in (800, 1232) for i in range(3)], *[(367+66.5*i, 1057) for i in range(3)]]; BA = [(284, 815, 34), (236, 884, 34), (283, 1044, -56)]; bw, bh = 133, 66.5
BAYS = [(x+bw/2, y+bh/2, 0) for x, y in BH]+[(x+bh/2, y+bw/2, 90) for x, y in BV]+BA
BAYS.sort(key=lambda b: (round(b[1]/90), b[0])); print('bays', len(BAYS)); BP = [(S(UD(x, y))[0], -a) for x, y, a in BAYS]; BL, BW = bw/(1.0033 if not ONE else .822)*.0374, bh/(1.0033 if not ONE else .822)*.0374
# ---------- ramps
RUP = [(1673, 470), (1843, 470), (1751, 1124), (1583, 1124)]; RZ = lambda y: 6.13*(y-470)/654          # from the front road down to this level, past the lower ground
yT = 470+654*3.5/6.13; ex0 = lambda y: 1673-(y-470)*90/654; ex1 = lambda y: 1820-(y-470)*90/654; RW = PS((ex0(470), 470), (ex1(470), 470), (ex1(yT), yT), (ex0(yT), yT))
RL = PS((1138, 48), (1569, 48), (1569, 263), (1402, 263), (1402, 197), (1138, 197)); z0 = -FH if ONE else 0          # between the two levels: straight, a turn, straight
def slab4(m, q, z): k.add(m, [(*S(p)[0], zz) for p, zz in zip(q, z)], [(0, 1, 2, 3)]); k.add('ceil2' if not ONE else m, [(*S(p)[0], zz-.2) for p, zz in zip(q, z)], [(3, 2, 1, 0)])
def wallz(a, b, za, zb, lo=None, m='wall', w=.16):          # a side wall whose top follows the ramp
    a, b = S(a)[0], S(b)[0]; d = (b-a)/math.dist(a, b); n_ = np.array([-d[1], d[0]])*w/2; f0, f1 = (lo, lo) if lo is not None else (za-.45, zb-.45); v = [(*(a-n_), f0), (*(b-n_), f1), (*(b+n_), f1), (*(a+n_), f0), (*(a-n_), za), (*(b-n_), zb), (*(b+n_), zb), (*(a+n_), za)]; k.add(m, v, [(0, 1, 5, 4), (2, 3, 7, 6), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7), (3, 2, 1, 0)])
zs = lambda x: z0+1.85*(x-1138)/264
slab4('road', [(1138, 197), (1402, 197), (1402, 48), (1138, 48)], [z0, z0+1.85, z0+1.85, z0]); C0 = (1402, 197); fan = [(1402, 48), (1458, 48), (1513, 48), (1569, 48), (1569, 98), (1569, 148), (1569, 197)]; zf = [z0+1.85+1.1*i/6 for i in range(7)]
for i in range(6): k.add('road', [(*S(C0)[0], (z0+1.85+z0+2.95)/2 if 0 else zf[3]), (*S(fan[i+1])[0], zf[i+1]), (*S(fan[i])[0], zf[i])], [(0, 1, 2)])
slab4('road', [(1402, 263), (1569, 263), (1569, 197), (1402, 197)], [z0+FH, z0+FH, z0+2.95, z0+2.95])
for x in range(1146, 1400, 13): q = S((x, 52), (x, 193)); z_ = zs(x)+.012; prism('line', LineString(q).buffer(.02, cap_style=2), z_-.01, z_+.002, sides=False)
kerb = .95; base_ = -FH if ONE else 0
for a, b, za, zb in (((1138, 48), (1402, 48), z0, z0+1.85), ((1402, 48), (1569, 48), z0+1.85, zf[3]), ((1569, 48), (1569, 197), zf[3], z0+2.95), ((1569, 197), (1569, 263), z0+2.95, z0+FH), ((1138, 197), (1402, 197), z0, z0+1.85), ((1402, 197), (1402, 263), z0+2.95, z0+FH)):
    if ONE: wallz(a, b, kerb, kerb, -FH, 'wall')
    else: wallz(a, b, min(za+kerb, H), min(zb+kerb, H), 0, 'wall')
if ONE: prism('wall', strip(S((1138, 48), (1138, 197)), .16), -.34, kerb); prism('epoxy', RL.buffer(3, join_style=2).difference(PS((1138, 48), (1569, 48), (1569, 263), (1402, 263), (1402, 197), (1138, 197))), -FH-.05, -FH, sides=False)
else: prism('wall', strip(S((1402, 263), (1569, 263)), .16), 0, H)
if ONE:
    slab4('road', [(ex0(yT), yT), (ex1(yT), yT), (ex1(470), 470), (ex0(470), 470)], [FH, FH, 0, 0]); y1 = 704
    wallz((ex0(470), 470), (ex0(y1), y1), .95, RZ(y1)+.95, 0); wallz((ex0(y1), y1), (ex0(yT), yT), RZ(y1)+.95, FH+.95)
    for y in np.arange(480, yT-6, 15): q = S((ex0(y)+4, y), (ex1(y)-4, y)); prism('line', LineString(q).buffer(.02, cap_style=2), RZ(y)+.012, RZ(y)+.014, sides=False)
    prism('wall', strip(S((ex0(y1), y1), (ex1(y1), y1)), .16), 0, RZ(y1)-.1)
if not ONE: prism('ceil2', RL, H+.42, H+.46, bottom=True); [spots.append((*S(q)[0], H+.36, 75, 1)) for q in ((1210, 122), (1330, 122), (1470, 122), (1485, 230))]
# ---------- stairs and lifts, in line with the floors above
def flight(a, b, c, d, n): a, b, c, d = (S(q)[0] for q in (a, b, c, d)); return [np.array([a+(c-a)*i/n, b+(d-b)*i/n, b+(d-b)*(i+1)/n, a+(c-a)*(i+1)/n]) for i in range(n)]
land = lambda *p: [S(*p)]
STAIR = dict(
  B=(flight((543, 893), (584, 893), (543, 968), (584, 968), 8)+land((543, 968), (584, 968), (584, 1008), (543, 1008))+flight((584, 968), (584, 1008), (668, 968), (668, 1008), 8)+land((668, 968), (707, 968), (707, 1008), (668, 1008))+flight((668, 968), (707, 968), (668, 893), (707, 893), 8), [(545, 893), (707, 893), (707, 1008), (545, 1008)]),
  C=(flight((1721, 153), (1762, 153), (1721, 78), (1762, 78), 8)+land((1721, 78), (1762, 78), (1762, 36), (1721, 36))+flight((1762, 78), (1762, 36), (1841, 78), (1841, 36), 8)+land((1841, 78), (1890, 78), (1890, 36), (1841, 36))+flight((1841, 78), (1890, 78), (1841, 153), (1884, 153), 8), [(1721, 153), (1876, 153), (1888, 36), (1721, 36)]))
LIFT = [PS((712, 329), (790, 329), (790, 395), (712, 395)), PS((584, 892), (668, 892), (668, 968), (584, 968)), PS((1762, 79), (1840, 79), (1840, 157), (1762, 157))]; zones = []
for key, (path, out) in STAIR.items():
    z = PS(*out).difference(unary_union(LIFT).buffer(.02)).difference(cols.buffer(.01)).intersection(OUTP); z = max(polys(z), key=lambda p: p.area); zones.append(z); r = FH/(len(path)+1)
    for sq, sg in ((path, 1), (path[::-1], -1)):
        if sg < 0 and not ONE: continue
        for i, q in enumerate(sq):
            t = sg*(i+1)*r; g = Polygon(q).buffer(0).intersection(z)
            if t < H-.02: prism('marble', g, t-r-.10 if sg > 0 else t-.16, t, bottom=True)
    if ONE: prism('wall', z.buffer(.06, join_style=2).difference(z), -FH, -.02, False); prism('epoxy', z, -FH-.1, -FH, sides=False)
    else: prism('epoxy', z, -.05, 0, sides=False)
    prism('ceil', z, H+.35, H+.36, sides=False, bottom=True); prism('ceil', z.buffer(.05, join_style=2).difference(z), H, H+.35, False)
ZS = unary_union(zones)
# ---------- walls: the retaining wall, stair halls, service rooms along the north-east
yn = lambda x: -104+(x-1377)*36/644+12          # inner face of the north wall
SV = [strip(S((1397, yn(1397)), (1397, 32)), .14), strip(S((1397, 32), (1602, 32)), .14), strip(S((1644, 32), (2002, 32)), .14), strip(S((1474, -2), (1560, -2)), .1)]
DX = [(1474, 1560, 1601, 1644), (1601, 1644, 1724, 1724), (1724, 1805, 1843, 1843)]; VX = [1474, 1559, 1596, 1681, 1719, 1805, 1842, 1878]
RMS = []; xs = [1397, 1474, 1559, 1596, 1681, 1719, 1805, 1842, 1878]
SV += [strip(S((x, yn(x)), (x, -2 if x not in (1474, 1878) else -2)), .1) for x in VX]+[strip(S((1474, -2), (1878, -2)), .1), strip(S((1397, -60), (1474, -60)), .1), strip(S((1474, -2), (1474, 32)), .1), strip(S((1878, -2), (1878, 32)), .1)]
HC = [strip(S((1715, 34), (1715, 190 if ONE else 249)), .14), strip(S((1715, 239), (1715, 249)), .14), strip(S((1715, 249), (1719, 249)) if not ONE else S((1715, 249), (1863, 249)), .14)]+([] if ONE else [strip(S((1772, 249), (1863, 249)), .14)])+[strip(S((1888, 36), (1863, 249)), .14)]
HB = [strip(S((543, 893), (543, 1012)), .12), strip(S((709, 893), (709, 1012)), .12)]
WL = unary_union(SV+HC+HB).intersection(OUTP); walls = unary_union([WL, OUTP.difference(INN)]).difference(cols); walls = walls.difference(RW) if ONE else walls
prism('wall', walls, 0, H, 'cap'); prism('wall', cols.intersection(OUTP), 0, H, 'cap'); body = OUTP.difference(ZS).difference(RL if ONE else Polygon()).difference(RW if 0 else Polygon()); prism('epoxy', body.difference(walls), -.05, 0, sides=False); prism('white', body, -.34, -.06, False)
band = INN.difference(INN.buffer(-.015, join_style=2)); prism(BAY, band, .9, 1.35)
for g in polys(cols.intersection(OUTP)):
    c_ = g.buffer(.012, join_style=2); prism('sun1', c_, 0, .9, 'cap')
    for z in (.12, .42, .72): prism('charcoal', g.buffer(.02, join_style=2), z, z+.15)
    prism(BAY, c_, 1.35, 1.8)
opn = unary_union([*([RW] if ONE else [RL])]); prism('ceil', OUTP.difference(ZS).difference(opn), H, H+.03, False, bottom=True, sides=False); CX = [S((x, 0))[0][0] for x in (719, 964, 1164, 1396, 1572)]; CY = [S((0, y))[0][1] for y in (-10, 253, 468, 683, 898, 1113)]; b_ = OUTP.bounds
beams = unary_union([*[box(x-.15, b_[1], x+.15, b_[3]) for x in CX], *[box(b_[0], y-.15, b_[2], y+.15) for y in CY]]).intersection(INN).difference(opn.buffer(.1)).difference(ZS).difference(unary_union(LIFT)).difference(PS((1390, -140), (2030, -140), (2030, 32), (1390, 32))); prism('ceil2', beams, H-.34, H, 'cap', bottom=True)
SHFT = [(0, 734, 767, 328, 1), (1, 610, 643, 893, 1), (2, 1785, 1818, 156, -1)]
for i, x0_, x1_, y_, s in SHFT:
    prism('accent', LIFT[i], 0, H, 'cap'); a, b = S((x0_, y_))[0], S((x1_, y_))[0]
    with k.push((a[0]+b[0])/2, a[1]+(.02 if s > 0 else -.06), 0, 0 if s < 0 else 180):
        w = abs(b[0]-a[0])/2; k.box('brass', -w-.09, -.045, 0, w+.09, 0, 2.24); k.box('steel', -w, -.06, .01, -.004, -.01, 2.14); k.box('steel', .004, -.06, .01, w, -.01, 2.14); k.box('cove', -.16, -.05, 2.33, .16, -.02, 2.36); k.box('tv', w+.2, -.02, 1.02, w+.28, 0, 1.2)
def door(x, y, rz, w=.9): p = S((x, y))[0]; k.push(p[0], p[1], 0, rz); [(k.box('blackm', -w/2-.05, s*.05-.012, 0, w/2+.05, s*.05+.012, 2.15), k.box('white', -w/2, s*.06-.014, .01, w/2, s*.06+.014, 2.1), k.box('steel', w/2-.14, s*.09-.02, 1.0, w/2-.04, s*.09+.02, 1.03)) for s in (-1, 1)]; k.stack.pop()
for x in (1543, 1664, 1789): door(x, -2, 0)
door(1474, 14, 90); door(1878, 14, 90); door(1434, -60, 0, .75)
for x0_, x1_ in ((1474, 1559), (1596, 1681), (1719, 1805), (1878, 1990), (1397, 1474)):          # staff rooms: lockers and a table
    m = (x0_+x1_)/2; ya = yn(m)+4 if x0_ != 1397 else -56; p = S((m, ya+6))[0]; R_ = PS((x0_+3, yn(x0_)), (x1_-3, yn(x1_)), (x1_-3, -5 if x0_ not in (1397, 1878) else 29), (x0_+3, -5 if x0_ not in (1397, 1878) else 29)).intersection(INN); prism('floor', R_, 0, .006, sides=False); c = R_.centroid
    with k.push(p[0], p[1], 0, 0): [(k.box('olive' if j % 2 else 'sand', -1+.4*j, -.45, 0, -.61+.4*j, 0, 1.9)) for j in range(5)]
    with k.push(c.x, c.y-.3): k.box('walnut', -.6, -.35, .72, .6, .35, .76); [k.box('blackm', sx*.55-.02, sy*.3-.02, 0, sx*.55+.02, sy*.3+.02, .72) for sx in (-1, 1) for sy in (-1, 1)]; [k.box('green', sx*.35-.2, -.8, .42, sx*.35+.2, -.42, .47) for sx in (-1, 1)]; spots.append((c.x, c.y, H-.3, 20, 1))
for x0_, x1_ in ((1559, 1596), (1681, 1719), (1805, 1842), (1842, 1878), (1397, 1474)):
    R_ = PS((x0_+3, yn(x0_)), (x1_-3, yn(x1_)), (x1_-3, -5 if x0_ != 1397 else -63), (x0_+3, -5 if x0_ != 1397 else -63)).intersection(INN); prism('tiled', R_, 0, .006, sides=False); q = S(((x0_+x1_)/2, yn((x0_+x1_)/2)+4))[0]
    with k.push(q[0], q[1], 0, 0): fu.wc(k)
# ---------- bays: painted floor, white lines, a number, and cars in most of them
SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
def digits(s, h=.55):
    w = .5*h; t = .09*h/.55; P = dict(a=(0, h-t, w, h), d=(0, 0, w, t), g=(0, h/2-t/2, w, h/2+t/2), f=(0, h/2, t, h), b=(w-t, h/2, w, h), e=(0, 0, t, h/2), c=(w-t, 0, w, h/2)); x = -len(s)*(w+.1)/2+.05
    for c in s: [k.add('line', [(x+p[0], p[1], .014), (x+p[2], p[1], .014), (x+p[2], p[3], .014), (x+p[0], p[3], .014)], [(0, 1, 2, 3)]) for p in (P[q] for q in SEG[c])]; x += w+.1
def car(r, suv):
    body = r.choice(['car1', 'car2', 'car2', 'car3', 'white', 'charcoal', 'grey']); dz = .12 if suv else 0
    k.box(body, -2.25, -.89, .28, 2.25, .89, .80+dz, .17, 3)
    def cab(u, v): a = u*2*math.pi; e = 2.6; c, s = math.cos(a), math.sin(a); sx = math.copysign(abs(c)**(2/e), c); sy = math.copysign(abs(s)**(2/e), s); X = (1.75 if suv else 1.5)-.58*v; Y = .82-.15*v; return (-.15+X*sx, Y*sy, .76+dz+(.66 if suv else .58)*math.sin(v*math.pi/2))
    k.grid('carg', cab, 20, 4, flip=True); k.box(body, -1.0-.15*suv, -.60, 1.30+.2*suv, .70, .60, 1.37+.2*suv, .03, 2)
    for a in (-1.38, 1.38):
        for b in (-.82, .82):
            with k.push(a, b, .32, 0, 90): k.cyl('charcoal', 0, 0, -.11, .11, .32, seg=16); k.cyl('steel', 0, 0, -.118, .118, .19, seg=10)
    for b in (-.6, .6): k.box('ceramic', 2.22, b-.2, .58+dz, 2.265, b+.2, .68+dz); k.box('rust', -2.265, b-.22, .60+dz, -2.23, b+.22, .70+dz)
    k.box('blackm', 2.2, -.45, .36, 2.262, .45, .52)
mid_ = Point(S((1180, 560))[0]); BU = []
for i, (p, a) in enumerate(BP):
    r = random.Random(i*13+(0 if ONE else 400))
    with k.push(p[0], p[1], 0, a):
        g = [(-BL/2, -BW/2), (BL/2, -BW/2), (BL/2, BW/2), (-BL/2, BW/2)]; k.add(BAY, [(x*.995, y*.99, .006) for x, y in g], [(0, 1, 2, 3)])
        for y in (-BW/2, BW/2): k.box('line', -BL/2, y-.045, .0, BL/2, y+.045, .010)
        M_ = k.stack[-1]; n_ = lambda s: min(INN.boundary.distance(Point(*(M_ @ Vector((s*(BL/2+.6), 0, 0)))[:2])), 9)
        fr = -1 if sum(Point(*(M_ @ Vector((-BL/2-2.0, 0, 0)))[:2]).distance(Point(q)) < 2.6 for q, _ in BP) < sum(Point(*(M_ @ Vector((BL/2+2.0, 0, 0)))[:2]).distance(Point(q)) < 2.6 for q, _ in BP) or n_(-1) > n_(1)+.5 else 1          # the end that opens on the driveway
        with k.push(fr*(BL/2-.62), 0, 0, 90*fr): digits(str(i+1), .5)
        k.box('blackm', -fr*(BL/2-.55)-.07, -.75, 0, -fr*(BL/2-.55)+.07, .75, .11)
        full = r.random() < .58; BU.append(full)
        if full:
            with k.push(-fr*.12+r.uniform(-.06, .06), r.uniform(-.06, .06), 0, (0 if fr*r.choice((1, 1, -1)) > 0 else 180)+r.uniform(-.8, .8)): car(r, r.random() < .4)
# ---------- driveway: arrows, lights, pipes
def arrow(x, y, rz):
    p = S(UD(x, y))[0]
    with k.push(p[0], p[1], 0, rz): k.add('line', [(-.9, -.07, .012), (.3, -.07, .012), (.3, .07, .012), (-.9, .07, .012)], [(0, 1, 2, 3)]); k.add('line', [(.3, -.28, .012), (1.0, 0, .012), (.3, .28, .012)], [(0, 1, 2)])
if ONE: AR = [(1237, 250, -90), (1237, 470, -90), (1237, 680, -90), (1237, 900, -90), (1237, 1060, -90), (883, 450, 90), (883, 640, 90), (883, 780, 90), (1590, 480, 90), (1590, 660, 90), (1590, 900, -90), (1590, 1040, -90), (1060, 700, 0), (1420, 700, 0), (1400, 1158, 0)]
else: AR = [(1099, 260, -90), (1099, 560, -90), (1099, 800, -90), (1099, 1060, -90), (1099, 1240, -90), (667, 520, 90), (667, 720, 90), (667, 940, 90), (1530, 560, 90), (1530, 800, 90), (1530, 1060, -90), (1530, 1230, -90), (880, 800, 0), (1320, 800, 0), (1820, 620, -90), (1800, 960, -90)]
for q in AR[:-1] if ONE else AR: arrow(*q)
allow = INN.buffer(-.6).difference(unary_union([ZS, *LIFT, opn]).buffer(.5)).difference(beams.buffer(.12)).difference(PS((1390, -140), (2030, -140), (2030, 32), (1390, 32))); cx_ = sorted([b_[0]+1.5, *CX, b_[2]-1]); cy_ = sorted([b_[1]+1, *CY, b_[3]-1]); nl = 0
for xa, xb in zip(cx_, cx_[1:]):
    nx_ = max(1, round((xb-xa)/4.3))
    for ya, yb in zip(cy_, cy_[1:]):
        ny_ = max(1, round((yb-ya)/4.0))
        for i in range(nx_):
            for j in range(ny_):
                x, y = xa+(xb-xa)*(i+.5)/nx_, ya+(yb-ya)*(j+.5)/ny_
                if allow.contains(box(x-.62, y-.05, x+.62, y+.05)): k.box('blackm_c', x-.64, y-.045, H-.16, x+.64, y+.045, H-.10); k.box('cove_c', x-.62, y-.035, H-.17, x+.62, y+.035, H-.16); [k.box('blackm_c', x+s*.5-.006, y-.006, H-.1, x+s*.5+.006, y+.006, H) for s in (-1, 1)]; spots.append((x, y, H-.19, 62, 1)); nl += 1
for x, y in ((1500, 15), (1620, 15), (1740, 15), (1850, 15), (1735, 215), (1835, 215)): p = S((x, y))[0]; lamp(p[0], p[1], H-.002, 30)
for yy in (470, 690): l = LineString(S((300, yy-26), (1800, yy-26))).intersection(allow.buffer(1)); [k.tube('rust_c', [(*c, H-.42) for c in q.coords], .05, 8) for q in (l.geoms if hasattr(l, 'geoms') else [l]) if q.length > 1]
print('lights', nl, 'cars', sum(BU), 'of', len(BU))
# ---------- what shuts the light out above, where a visitor can stand, the views
ctx = Kit(M); me = k; k = ctx; over = OUTP.difference(RW if ONE else Polygon()); prism('plaster', over.buffer(1), H+.5, 8, bottom=True); prism('plaster', OUTP.buffer(1.2).difference(OUTP.buffer(.05)), -4, 8, bottom=True); k = me
Q = lambda x, y: [round(float(v), 3) for v in S(UD(x, y))[0]]; RM = []
STOPS = (('drive', 'Main Driveway', "20'-0\" wide", (1237, 690), (1237, 240)), ('bays', 'Parking Bays', '57 bays drawn', (1237, 1120), (1420, 820)), ('ramp', 'Ramp to the Road', "19'-9\" wide", (1620, 470), (1800, 640)), ('down', 'Ramp to Basement 2', 'Turns down to the level below', (1590, 480), (1590, 260)), ('stairhall', 'Stair Hall', "19'-4\" × 24'-10\"", (1806, 369), (1847, 267)), ('service', 'Service Corridor', "4'-0\" wide", (1598, 188), (1910, 188)), ('liftw', 'West Lift', "8'-0\" × 6'-0\"", (1040, 402), (975, 465)), ('south', 'South Driveway', "20'-0\" wide", (1590, 1130), (1590, 700)), ('bay', 'Round Bay', 'Bays along the curve', (770, 830), (540, 780))) if ONE else (('drive', 'Main Driveway', "20'-0\" wide", (1099, 800), (1099, 240)), ('bays', 'Parking Bays', '67 bays drawn', (1530, 1370), (1260, 1000)), ('ramp', 'Ramp to Basement 1', 'Up and round to the level above', (1110, 420), (1350, 310)), ('stairhall', 'Stair Hall', "19'-4\" × 24'-10\"", (1794, 425), (1845, 300)), ('service', 'Service Corridor', "4'-0\" wide", (1535, 203), (1900, 203)), ('liftw', 'West Lift', "8'-0\" × 6'-0\"", (858, 466), (785, 535)), ('east', 'East Driveway', "28'-0\" wide", (1815, 600), (1775, 1250)), ('south', 'South Driveway', "20'-0\" wide", (1530, 1290), (1530, 700)), ('bay', 'Round Bay', 'Bays along the curve', (540, 980), (280, 930)))
for id, name, dims, c, l in STOPS: c, l = Q(*c), Q(*l); RM.append(dict(id=id, name=name, dims=dims, at=[c[0], -c[1]], cam=[c[0], 1.5, -c[1]], look=[l[0], 1.15, -l[1]], fov=70))
b = OUTP.bounds; free, x0, y0, C, nx, ny = grid(k.parts, [], None, lim=b); import cv2 as _cv
ROOMS_ = PS((1397, -140), (2030, -140), (2030, -2), (1397, -2)).union(PS((1397, -10), (1474, -10), (1474, 32), (1397, 32))).union(PS((1878, -10), (2030, -10), (2030, 32), (1878, 32)))
msk = np.zeros(free.shape, np.uint8); zone_ = INN.difference(unary_union([walls.buffer(.15), ZS, RL.buffer(.25), *LIFT, ROOMS_, *([PS((ex0(470), 470), (ex1(470), 470), (ex1(704), 704), (ex0(704), 704)).buffer(.25)] if ONE else [])]))
for p in polys(zone_):
    m1 = np.zeros_like(msk); R_ = [np.round((np.array(r.coords)-(x0, y0))/C*16-8).astype(np.int32) for r in (p.exterior, *p.interiors)]; _cv.fillPoly(m1, R_, 1, shift=4); msk |= m1
free &= msk > 0; free = reachable(free, x0, y0, C, Q(*STOPS[0][3]))
from shapely.prepared import prep; INP = prep(INN.buffer(.03)); OUP = prep(OUTP)
def OUT_(c, n): return .4 if c[2] < -.4 else 1.0 if INP.contains(Point(c[0]+n[0]*.05, c[1]+n[1]*.05)) else .25
bb = OUTP.bounds; meta = dict(id='w'+KEY, title='Parking', area=0, W=bb[2], D=bb[3], H=H, bal=0, rooms=RM, pos=[0, 0], rot=0, shops=0, doors=[])
finish('w'+KEY, meta, free, x0, y0, C)
if '--count' in sys.argv:
    from collections import Counter
    c_ = Counter(); [c_.update({p[0]: len(p[2])}) for p in k.parts]; print(sum(c_.values()), c_.most_common(20))
