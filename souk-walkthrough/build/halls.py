# the open floors: food court, gym, prayer hall and children's play (2), market halls round the foot of the atrium (lg); runs inside shops.py
def chair_(mat, leg='blackm'):          # few faces: there are many of them
    k.box(mat, -.21, -.21, .42, .21, .21, .47); k.box(mat, -.20, .17, .52, .20, .21, .84)
    for x in (-.18, .18): k.box(leg, x-.012, -.19, 0, x+.012, -.166, .42); k.box(leg, x-.012, .17, 0, x+.012, .194, .80)
def glassline(a, b, gates=(), top=None):   # a glazed screen from a to b, open at the gates (metres along it)
    a, b = S(a)[0], S(b)[0]; L = math.dist(a, b); d = (b-a)/L; top = top or H2; u = 0; runs = []
    for g0, g1 in [*gates, (L, L)]: runs.append((u, g0)); u = g1
    prism('white', strip([a, b], .12), top, H, 'cap', bottom=True)
    for u0, u1 in runs:
        if u1-u0 < .1: continue
        l = strip([a+d*u0, a+d*u1], .07); prism('blackm', l, 0, .10); prism('glasst', strip([a+d*u0, a+d*u1], .012), .1, top, False); n = max(1, round((u1-u0)/1.5))
        for i in range(n+1): p = a+d*(u0+(u1-u0)*i/n); prism('blackm', strip([p-d*.025, p+d*.025], .07), .1, top, False)
    for g0, g1 in gates:
        for q in (g0, g1): p = a+d*q; prism('brass', strip([p-d*.03, p+d*.03], .13), 0, top, False)
def lights(g, sx, sy, e, z=None):
    b = g.bounds; i_ = g.buffer(-.5)
    for x in np.arange(b[0]+sx/2, b[2], sx):
        for y in np.arange(b[1]+sy/2, b[3], sy):
            if i_.contains(Point(x, y)) and cols.distance(Point(x, y)) > .3: lamp(x, y, z or H-.002, e)
def flat_(g, m, e=34, s=2.9): prism(m, g, -.05, 0, sides=False); prism('ceil', g, H, H+.03, False, bottom=True, sides=False); lights(g, s, s, e)
def disc(m, x, y, r, z=.012, sx=1): k.lathe(m, [(r, 0), (r, z), (0, z)], 36, x, y)
CHUTE = PS((256, 683), (294, 702), (262, 747), (218, 717))
if TWO:
    WL += [strip(S((494, 328.5), (712, 328.5)), .14), strip(S((717, 761), (820, 761)), .14), strip(S((856, 761), (957, 761)), .14), strip(S((717, 761), (717, 893)), .14), strip(S((957, 755), (957, 1124)), .14)]
    GYM, PRAY, KIDS, STN, STE = PS((150, 328.5), (722, 328.5), (722, 761), (717, 761), (717, 1130), (150, 1130)), PS((717, 761), (957, 761), (957, 1130), (717, 1130)), PS((957, 761), (1900, 761), (1900, 1130), (957, 1130)), PS((759, 60), (770, 213.6), (1214.7, 158.5), (1712.4, 160.4), (1712.4, 20), (1100, 20)), PS((1744, 212), (1671, 741), (1830, 741), (1900, 200))
    WL.append(strip(S((759, 84), (770, 213.6)), .16)); OFF = []; OPEN_ = Polygon(); ex = lambda y: 1902-(y-27)*149/1097
    WIN2 = [S((a, 1124), (b, 1124)) for a, b in ((728, 836), (846, 948), (967, 1060), (1068, 1157), (1172, 1278), (1284, 1387), (1402, 1485), (1492, 1570), (1584, 1740))]+[S((ex(y0), y0), (ex(y1), y1)) for y0, y1 in ((1005, 1095), (913, 1000), (775, 888))]
    c_ = [(440, 1015), (330, 1015), (285, 1008), (240, 985), (205, 950), (180, 905), (172, 860), (180, 815)]; WIN2 += [S(a, b) for a, b in zip(c_, c_[1:])]+[S((455, 1015), (528, 1015))]
    k_d = np.array([.0789, -.9969])           # the way to Makkah, 256 degrees from north, in the building's own axes (geo.py)
    NS = [((770, 213.6), (759, 84)), ((884.3, 199.5), (868, 72)), ((966.4, 189), (951, 59)), ((1047.6, 179.3), (1031, 46)), ((1131.6, 169), (1115, 34)), ((1214.7, 158.5), (1214.7, 33)), ((1297.8, 158.9), (1297.8, 32)), ((1380.9, 159.2), (1380.9, 31)), ((1463, 159.5), (1463, 30)), ((1547, 159.8), (1547, 29)), ((1630, 160), (1630, 28)), ((1712.4, 160.4), (1712.4, 27))]
    ES = [((1744, 212), (1872, 229)), ((1732.5, 295), (1862, 313)), ((1721, 377.5), (1851, 396)), ((1709.5, 460), (1840, 478)), ((1698, 542.7), (1829, 561)), ((1686.5, 625), (1817, 643)), ((1675, 708), (1806, 726))]
else:
    RAMP = PS((1663, 545), (1845, 545), (1760, 1130), (1583, 1130)); FRONT = PS((700, 1066), (1595, 1066), (1595, 1130), (700, 1130)).difference(RAMP); OFF = [RAMP, FRONT]; OPEN_ = FRONT; WIN2 = []
    WL = [g for i, g in enumerate(WL) if i not in (3, 4)]+[strip(S((753, 87), (764, 171), (710, 180), (691, 195), (617, 145)), .14)]
    WL += [strip(S((1663, 545), (1583, 1124)), .2), strip(S((1655, 545), (1845, 545)), .2)]
    STOPS = (('atrium', 'Atrium', "54' × 28', open to the sky", (1180, 668), (1290, 500)), ('market', 'West Halls', 'Market stalls, one idea of many', (820, 700), (420, 560)), ('north', 'North Halls', 'Open floor by the stair hall', (1640, 300), (1100, 170)), ('steps', 'Front Steps', 'Up to the front road', (800, 1030), (1300, 1110)), ('south', 'South Halls', 'Open floor along the front', (1500, 960), (1000, 850)), ('bay', 'Round Bay', 'The curved corner', (520, 800), (250, 900)), ('stair', 'Stair Hall', "19'-4\" × 24'-10\"", (1740, 190), (1815, 120)))
if TWO: STOPS = (('food', 'Food Court', 'Seating round the atrium', (1560, 690), (1130, 330)), ('stalls', 'Food Stalls', "10' × 15' each", (900, 232), (1400, 190)), ('atrium', 'Atrium Gallery', 'Open to the sky', (932, 600), (1300, 570)), ('gym', 'Gym', '5,160 sq ft', (690, 560), (330, 790)), ('gym2', 'Gym, Round Bay', '5,160 sq ft', (505, 760), (230, 900)), ('kids', "Kids' Play", "98' × 43'", (1262, 900), (1105, 1010)), ('kids2', "Kids' Play, Ball Pit", "98' × 43'", (1700, 800), (1400, 1020)), ('pray', 'Prayer Hall', 'Rows face Makkah', (838, 790), (850, 1100)), ('stair', 'Stair Hall', "19'-4\" × 24'-10\"", (1740, 190), (1815, 120)), ('liftw', 'West Lift Lobby', 'By the washrooms', (735, 250), (752, 330)))
def regions():
    global SIT
    if TWO:
        cl = [hall.intersection(g) for g in (GYM, PRAY, KIDS)]; st = hall.intersection(STN.union(STE)); SIT = max(polys(hall.difference(unary_union([GYM, PRAY, KIDS, STN, STE])).buffer(-.05).buffer(.05)), key=lambda p: p.area)
        flat_(cl[0], 'grey', 70, 2.8); flat_(cl[1], 'green', 30, 2.8); flat_(cl[2], 'floor', 42, 3.1); prism('tiled', st, -.05, 0, sides=False); prism('ceil', st, H-.02, H+.01, False, bottom=True, sides=False)
        rest = hall.difference(unary_union([*cl, st, SIT])); prism('tile', rest, -.05, 0, sides=False); prism('ceil', rest, H, H+.03, False, bottom=True, sides=False)
    else: SIT = hall
    core = inset(SIT, .30); prism('paving', SIT.difference(core), -.05, 0, sides=False); prism('brass', core.difference(inset(SIT, .33)), -.05, .001, sides=False); q = inset(SIT, .33)
    if LOW: prism('marble', q.intersection(AT), -.05, 0, sides=False); prism('tile', q.difference(AT), -.05, 0, sides=False)
    else: prism('tile', q, -.05, 0, sides=False)
    top = max(polys(SIT.difference(AT.buffer(.01))), key=lambda p: p.area); ceiling(dict(g=top, type='hall'), 'Hall'); prism('ceil', OUTP.difference(AT).difference(ZS).difference(OPEN_), H+.031, H+.04, False, bottom=True, sides=False); prism('ceil', SIT.difference(AT).difference(top), H, H+.03, False, bottom=True, sides=False)
    lights(top.buffer(-1.6), 3.6, 3.4, 48)
    if TWO:
        m_ = lambda a, b: abs(b-a)*.0374
        glassline((722, 398), (722, 755), [(m_(398, 545), m_(398, 600))]); glassline((965, 761), (1792, 761), [(m_(965, 1285), m_(965, 1340)), (m_(965, 1640), m_(965, 1690))])
# ---------- the food court
def stall(a0, a1, b0, b1, i):
    a0, a1, b0, b1 = (S(q)[0] for q in (a0, a1, b0, b1)); p = (a0+a1)/2; w = math.dist(a0, a1); t = a1-a0; n_ = np.array([-t[1], t[0]])/w; n_ = n_ if n_ @ (b0+b1-a0-a1) < 0 else -n_; dp = min(abs((b0-a0) @ n_), abs((b1-a1) @ n_))-.25; r = random.Random(i*7); m = ('rust', 'green', 'olive', 'walnut', 'charcoal', 'sand')[i % 6]
    def fn():
        W = w/2-.1; k.box(m, -W, .0, 2.35, W, .12, H-.02, .01, 1); k.box('cove', -W+.05, -.012, 2.33, W-.05, .0, 2.355); k.box('white', -W, .12, 2.5, W, .16, H-.02)
        k.box('walnutd', -W, .15, 0, W-1.0, .75, .92); k.box('marble', -W, .10, .92, W-1.0, .80, .97); k.box('cove', -W+.03, .135, .08, W-1.03, .15, .10); k.box('glassw', -W+.1, .2, .97, 0, .65, 1.28)
        for q in np.arange(-W+.25, -.1, .26): k.cyl(r.choice(['rust', 'sand', 'olive', 'ceramic', 'sun1']), q, .42, .975, 1.06, .09, .07, seg=10)
        k.box('tv', .2, .3, .97, .5, .33, 1.2); D_ = dp-.05
        k.box('panel', -W, D_-.03, 0, W, D_, H-.05); k.box('steel', -W+.05, D_-.68, 0, W-.05, D_-.04, .9); k.box('marble', -W+.03, D_-.70, .9, W-.03, D_-.03, .94); k.box('steel', -.75, D_-.62, 1.9, .75, D_-.03, 2.3); k.box('cove', -.6, D_-.5, 1.885, .6, D_-.2, 1.9); k.box('walnut', -W+.1, D_-.3, 1.5, -.85, D_-.03, 1.53); k.box('walnut', .85, D_-.3, 1.5, W-.1, D_-.03, 1.53)
        for q in (-.4, 0, .4): k.cyl('steel', q, D_-.35, .94, r.uniform(1.05, 1.2), .13, seg=14)
        for s in (-1, 1):
            for q in np.arange(.95, W-.15, .2): k.cyl(r.choice(['ceramic', 'rust', 'brass', 'green']), s*q, D_-.17, 1.53, 1.53+r.uniform(.1, .25), .05, seg=8)
        for q in (-.9, 0, .9):           # menu boards: pictures, no names
            k.box('blackm', q-.4, D_-.95, 2.36, q+.4, D_-.92, 2.76)
            for j in range(3): k.box(r.choice(['sun1', 'rust', 'linen', 'olive']), q-.34+j*.24, D_-.955, 2.46, q-.16+j*.24, D_-.949, 2.66)
        for q in (-.8, .8): lampat(q, 1.3); lampat(q, D_-.9)
    def lampat(x, y): M_ = k.stack[-1]; v = M_ @ Vector((x, y, 0)); lamp(v.x, v.y, H-.022, 30)
    at(p, n_, fn)
def table4(r):
    c = r.choice(['green', 'sand', 'rust', 'linen', 'olive'])
    if r.random() < .6: k.box('walnut', -.4, -.4, .72, .4, .4, .75)
    else: k.cyl('marble', 0, 0, .72, .75, .45, seg=22)
    k.cyl('blackm', 0, 0, 0, .72, .03, seg=8); k.cyl('blackm', 0, 0, 0, .02, .24, seg=14)
    for a in (0, 90, 180, 270):
        with k.push(0, 0, 0, a), k.push(0, .62): chair_(c)
    if r.random() < .35: k.cyl('ceramic', .1, .05, .75, .84, .04, seg=8); k.cyl('ceramic', -.15, -.1, .75, .765, .11, seg=12)
def court2():
    for i, (a, b) in enumerate(zip(NS, NS[1:])): stall(a[0], b[0], a[1], b[1], i)
    for i, (a, b) in enumerate(zip(ES, ES[1:])): stall(a[0], b[0], a[1], b[1], i+11)
    for a, b in NS[1:-1]+ES: prism('wall', strip([S(a)[0], S(b)[0]], .12).difference(cols).intersection(INN), 0, H, 'cap')
    r = random.Random(5); keep = unary_union([HOLE.buffer(2.1), *[g.buffer(1.7) for g in LIFT], ZS.buffer(1.6), cols.buffer(.3), PS((715, 530), (800, 530), (800, 615), (715, 615)), PS((1260, 690), (1365, 690), (1365, 761), (1260, 761)), PS((1615, 690), (1715, 690), (1715, 761), (1615, 761)), PS((790, 690), (890, 690), (890, 761), (790, 761)), PS((700, 160), (800, 160), (800, 330), (700, 330)), STN.buffer(1.9), STE.buffer(1.9), GYM.buffer(.7)]); z = SIT.buffer(-1.25).difference(keep); b = z.bounds; n = 0
    for i, x in enumerate(np.arange(b[0]+.1, b[2], 2.42)):
        for j, y in enumerate(np.arange(b[1]+.1, b[3], 2.42)):
            if z.contains(Point(x, y)):
                with k.push(x, y, 0, r.choice((0, 0, 45))): table4(r)
                n += 1
    print('tables', n)
    for x, y, rz, L_ in ((935, 560, 90, 1.6),): pass
    for x, y, t in ((1000, 432, 1.7), (1200, 432, 1.6), (1380, 432, 1.7), (1000, 722, 1.6), (1440, 722, 1.7), (1440, 440, 1.8), (742, 420, 1.6), (742, 735, 1.7), (1690, 180, 1.6), (742, 640, 1.7)): put(x, y, 0, lambda: fu.plant(k, t, 'charcoal', kind='palm', r=.18))
# ---------- the gym
def treadmill():
    k.box('blackm', -.40, -.95, .04, .40, .85, .18); k.box('grey', -.27, -.9, .18, .27, .78, .19)
    for s in (-1, 1): k.box('steel', s*.37-.025, .62, .18, s*.37+.025, .70, 1.25); k.box('blackm', s*.37-.03, .05, .92, s*.37+.03, .70, .97)
    k.box('blackm', -.36, .60, 1.12, .36, .72, 1.40); k.box('tv', -.24, .585, 1.17, .24, .60, 1.37)
def bike():
    k.box('blackm', -.25, -.55, 0, .25, -.47, .06); k.box('blackm', -.25, .47, 0, .25, .55, .06); k.box('steel', -.03, -.5, .06, .03, .5, .14); k.cyl('blackm', 0, .32, .1, .13, .01); k.box('rust', -.05, .1, .12, .05, .5, .62)
    k.box('steel', -.025, -.32, .1, .025, -.26, .85); k.box('blackm', -.11, -.45, .85, .11, -.17, .92); k.box('steel', -.025, .36, .5, .025, .42, 1.05); k.box('blackm', -.24, .34, 1.03, .24, .38, 1.08); k.box('tv', -.13, .40, 1.1, .13, .42, 1.28)
def gbench(): k.box('blackm', -.15, -.62, .40, .15, .62, .48, .02, 1); [k.box('steel', -.2, y-.03, 0, .2, y+.03, .05) for y in (-.5, .5)]; [k.box('steel', -.03, y-.03, .05, .03, y+.03, .4) for y in (-.5, .5)]
def rackp():
    for x in (-.6, .6):
        for y in (-.55, .55): k.box('blackm', x-.035, y-.035, 0, x+.035, y+.035, 2.25)
        k.box('blackm', x-.035, -.55, 2.18, x+.035, .55, 2.25); k.box('blackm', x-.035, -.7, 0, x+.035, .7, .06)
    for y in (-.55, .55): k.box('blackm', -.6, y-.035, 2.18, .6, y+.035, 2.25)
    with k.push(-1.1, -.64, 1.25, 0, 0, 90): k.cyl('chrome', 0, 0, 0, 2.2, .014, seg=8); [k.cyl('blackm' if q != .12 else 'rust', 0, 0, z, z+.05, r_, seg=18) for q, z, r_ in ((.0, .06, .22), (.12, .13, .2), (1, 2.02, .2), (2, 2.09, .22))]
    gbench()
def dumb(w=2.4):
    for z in (.28, .62, .96): k.box('steel', -w/2, -.42+z*.15, z, w/2, -.12+z*.15, z+.03); [(k.box('blackm', x-.09, -.38+z*.15, z+.03, x-.03, -.18+z*.15, z+.16), k.box('blackm', x+.03, -.38+z*.15, z+.03, x+.09, -.18+z*.15, z+.16), k.box('chrome', x-.03, -.295+z*.15, z+.08, x+.03, -.265+z*.15, z+.11)) for x in np.arange(-w/2+.15, w/2-.1, .24)]
    for s in (-1, 1): k.box('blackm', s*w/2-.03, -.42, 0, s*w/2+.03, 0, 1.15)
def cable():
    for s in (-1, 1): k.box('blackm', s*1.35-.06, -.25, 0, s*1.35+.06, .25, 2.2); k.box('steel', s*1.35-.1, -.14, .2, s*1.35+.1, .14, 1.1); k.box('chrome', s*1.2-.01, -.01, .3, s*1.2+.01, .01, 2.1)
    k.box('blackm', -1.4, -.05, 2.15, 1.4, .05, 2.25); gbench()
def mats(): [(k.box(m, x-.32, -.9, .0, x+.32, .9, .02)) for x, m in ((-1.6, 'sky1'), (-.8, 'rust'), (0, 'sky1'), (.8, 'rust'), (1.6, 'sky1'))]; k.ell('sun1', 2.4, .5, .32, .32, .32, .32, 16); k.ell('sky1', 2.5, -.4, .28, .28, .28, .28, 16)
def gym():
    cx, cy = 330, 858
    for a in range(92, 184, 15): x, y = cx+112*math.cos(math.radians(a)), cy+112*math.sin(math.radians(a)); put(x, y, 270-a, treadmill)
    for a in (100, 122, 144, 166): x, y = cx+48*math.cos(math.radians(a)), cy+48*math.sin(math.radians(a)); put(x, y, 270-a, bike)
    A_, B_ = S((531, 266))[0], S((190, 772))[0]; d = (B_-A_)/math.dist(A_, B_); n_ = np.array([-d[1], d[0]]); n_ = n_ if GYM.contains(Point((A_+B_)/2+n_*2)) else -n_; q0 = A_+n_*.21; L = math.dist(A_, B_)
    for u in np.arange(3.9, L-5.0, 1.55):
        p = q0+d*u
        if cols.distance(Point(p)) > .85: at(p, n_, lambda: (k.box('mirror', -.74, -.03, .35, .74, -.005, 2.35), k.box('cove', -.74, -.02, 2.37, .74, 0, 2.39)))
    for u in (5.2, 9.4, 13.4): at(q0+d*u+n_*.06, n_, dumb)
    for u in (5.0, 7.0, 9.2, 11.4, 13.5): at(q0+d*u+n_*2.3, n_, gbench)
    for x, y in ((560, 480), (560, 560), (560, 640)): put(x, y, 90, rackp)
    put(430, 690, 0, cable); put(640, 690, 0, cable); put(600, 400, 0, mats); put(480, 800, 0, mats) if 0 else None
    for x, y in ((400, 960), (430, 960), (460, 960)): put(x, y, 180, bike)
    put(688, 520, 90, lambda: (k.box('walnutd', -1.0, -.3, 0, 1.0, .2, 1.02), k.box('marble', -1.05, -.36, 1.02, 1.05, .24, 1.06), k.box('cove', -.95, -.315, .1, .95, -.3, .13), k.box('tv', .3, 0, 1.06, .7, .02, 1.34)))
    for x, y, t in ((655, 352, 1.5), (700, 735, 1.6), (530, 1000, 1.5)): put(x, y, 0, lambda: fu.plant(k, t, 'charcoal', kind='palm', r=.18))
# ---------- the prayer hall
def prayer():
    g = hall.intersection(PRAY).buffer(-.25); c0 = np.array(g.centroid.coords[0]); u = np.array([k_d[1], -k_d[0]])
    for i in np.arange(-9, 9, 1.25):
        for w_, m in ((.05, 'brass'), (.34, 'sand')): prism(m if m != 'brass' else 'sun1', LineString([c0+k_d*(i+(.0 if m == 'sand' else .3))-u*9, c0+k_d*(i+(.0 if m == 'sand' else .3))+u*9]).buffer(w_/2, cap_style=2).intersection(g), 0, .006 if m == 'sand' else .007)
    rz = 184.5          # the niche looks back at the rows
    def mihrab():
        k.box('walnut', -1.7, .0, 0, 1.7, .10, 2.5); k.box('cove', -1.72, .1, .1, 1.72, .12, 2.45); P_ = [(-.55, 0), (.55, 0), (.55, 1.55)]+[(.55*math.cos(t), 1.55+.62*math.sin(t)) for t in np.linspace(0, math.pi, 15)][1:]+[(-.55, 0)]
        k.add('green', [(x, -.012, z) for x, z in P_[:-1]], [tuple(range(len(P_)-1))]); [k.box('brass', s*.58-.02, -.03, 0, s*.58+.02, 0, 1.55) for s in (-1, 1)]
        arc = [(.58*math.cos(t), -.015, 1.55+.65*math.sin(t)) for t in np.linspace(0, math.pi, 17)]; k.tube('brass', arc, .018, 6)
        for s in (-1, 1): k.box('walnutd', s*1.2-.28, -.02, .9, s*1.2+.28, 0, 2.0); k.box('linen', s*1.2-.24, -.03, .94, s*1.2+.24, -.02, 1.96)
    put(842, 1104, rz, mihrab); r = random.Random(3)
    put(950, 900, 90, lambda: shelves(2.4, r, g_books)) if 0 else at(S((955, 880))[0]+np.array([-.08, 0]), np.array([-1., 0]), lambda: shelves(2.2, r, g_books))
    at(S((770, 763))[0]+np.array([0, -.09]), np.array([0, -1.]), lambda: [(k.box('walnut', -.9, -.34, z, .9, 0, z+.03)) for z in (.1, .4, .7, 1.0)]+[k.box('walnut', s*.9-.02, -.34, 0, s*.9+.02, 0, 1.1) for s in (-1, 1)])
# ---------- children's play
def playframe():
    posts = [(-3, -1.3), (-1, -1.3), (1, -1.3), (3, -1.3), (-3, 1.3), (-1, 1.3), (1, 1.3), (3, 1.3)]
    for i, (x, y) in enumerate(posts): k.cyl(('sky1', 'sun1', 'rust', 'olive')[i % 4], x, y, 0, 2.5, .06, seg=12)
    for x0_, x1_, z, m in ((-3, -1, 1.2, 'sun1'), (-1, 1, .8, 'sky1'), (1, 3, 1.2, 'rust')): k.box(m, x0_, -1.3, z-.08, x1_, 1.3, z, .02, 1); k.box('linen', x0_, 1.26, z, x1_, 1.3, z+.7); k.box(m, x0_, -1.3, z+.6, x1_, -1.26, z+.68)
    for x0_, x1_, m in ((-3, -1, 'rust'), (1, 3, 'sky1')):          # little roofs
        xm = (x0_+x1_)/2; v = [(x0_, -1.35, 2.2), (x1_, -1.35, 2.2), (x1_, 1.35, 2.2), (x0_, 1.35, 2.2), (xm, -1.35, 2.75), (xm, 1.35, 2.75)]; k.add(m, v, [(0, 3, 5, 4), (1, 4, 5, 2), (0, 4, 1), (3, 2, 5), (0, 1, 2, 3)])
    def slide(x, s, z0_, m):
        pts = [(u, z0_*(1-u)**1.25+.16*(u > .9)*0+.12*u) for u in np.linspace(0, 1, 12)]
        for (u0, a), (u1, b) in zip(pts, pts[1:]):
            y0_, y1_ = s*(1.3+2.5*u0), s*(1.3+2.5*u1); V_ = [(x-.32, y0_, a), (x+.32, y0_, a), (x+.32, y1_, b), (x-.32, y1_, b)]; k.add(m, V_, [(0, 1, 2, 3), (3, 2, 1, 0)])
            for q in (-.34, .34): V_ = [(x+q-.02, y0_, a-.05), (x+q+.02, y0_, a-.05), (x+q+.02, y0_, a+.2), (x+q-.02, y0_, a+.2), (x+q-.02, y1_, b-.05), (x+q+.02, y1_, b-.05), (x+q+.02, y1_, b+.2), (x+q-.02, y1_, b+.2)]; k.add(m, V_, [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (0, 3, 7, 4), (2, 1, 5, 6)])
    slide(-2, -1, 1.2, 'sky1'); slide(2, -1, 1.2, 'sun1')
    for i in range(5): k.box('walnut', -.5, -1.3-.28*(5-i), 0, .5, -1.3-.28*(4-i), .16*(i+1)-.02)
def ballpit():
    k.lathe('sun1', [(2.3, 0), (2.3, .5), (2.0, .5), (2.0, .05), (0, .05)], 40, 0, 0); r = random.Random(8)
    for _ in range(520):
        a, q = r.uniform(0, 6.28), 1.93*math.sqrt(r.random()); k.ell(r.choice(['rust', 'sky1', 'linen', 'olive', 'sun1']), q*math.cos(a), q*math.sin(a), .33+r.uniform(-.03, .07), .07, .07, .07, 6)
def tramp(m='sky1'): k.lathe(m, [(1.05, .0), (1.05, .28), (.85, .30)], 30, 0, 0); k.lathe('blackm', [(.85, .29), (0, .285)], 30, 0, 0)
def kids():
    for m, x, y, r_ in (('sky1', 1150, 955, 4.6), ('sand', 1440, 995, 3.3), ('olive', 1650, 905, 2.9), ('sun1', 1030, 840, 1.7)):
        p = S((x, y))[0]; prism(m, Point(p).buffer(r_, 32).intersection(hall.intersection(KIDS).buffer(-.3)).difference(cols), 0, .012)
    put(1135, 975, 0, playframe); put(1440, 995, 0, ballpit); put(1620, 880, 0, tramp); put(1690, 880, 0, lambda: tramp('rust')); put(1650, 945, 0, lambda: tramp('olive')); r = random.Random(2)
    for x, y in ((1010, 830), (1055, 855)):
        put(x, y, 0, lambda: (k.cyl('linen', 0, 0, .46, .50, .45, seg=24), k.cyl('walnut', 0, 0, 0, .46, .05, seg=8), [k.cyl(('rust', 'sky1', 'sun1', 'olive')[i], .68*math.cos(i*1.571+.8), .68*math.sin(i*1.571+.8), 0, .28, .15, seg=14) for i in range(4)]))
    for x, y, m in ((1300, 900, 'rust'), (1330, 930, 'sky1'), (1290, 1050, 'sun1'), (1560, 1060, 'sky1'), (1600, 1040, 'rust')): put(x, y, r.uniform(0, 90), lambda: k.box(m, -.35, -.35, 0, .35, .35, .5, .05, 2) if m != 'sun1' else k.ell(m, 0, 0, .42, .42, .42, .42, 18))
    for x in (1020, 1100, 1200, 1430, 1530, 1750): put(x, 778, 180, lambda: bench(1.7))
    at(S((959, 960))[0]+np.array([.08, 0]), np.array([1., 0]), lambda: [(k.cyl(m, x, -.02, .0, .01, .01), k.box(m, x-.25, -.05, .5+.3*(i % 3), x+.25, 0, .8+.3*(i % 3), .02, 1)) for i, (x, m) in enumerate(((-2.2, 'rust'), (-1.5, 'sky1'), (-.8, 'sun1'), (0, 'olive'), (.8, 'rust'), (1.6, 'sky1'), (2.3, 'sun1')))])
# ---------- the lower ground: market stalls on the open floor, as one idea of its use
def kiosk(r, kind):
    m = {'cloth': 'rust', 'spice': 'green', 'lamp': 'charcoal', 'pot': 'olive', 'book': 'sky1', 'sweet': 'sand'}[kind]; W, D_ = 1.5, 1.05
    for x in (-W, W):
        for y in (-D_, D_): k.box('walnut', x-.04, y-.04, 0, x+.04, y+.04, 2.35)
    for y in (-D_, D_): k.box('walnut', -W, y-.035, 2.28, W, y+.035, 2.35)
    for i in range(8):           # striped awning, a gentle tent
        x0_, x1_ = -W-.2+i*(2*W+.4)/8, -W-.2+(i+1)*(2*W+.4)/8; c = m if i % 2 else 'canvas'; V_ = [(x0_, -D_-.3, 2.2), (x1_, -D_-.3, 2.2), (x1_, 0, 2.75), (x0_, 0, 2.75), (x1_, D_+.3, 2.2), (x0_, D_+.3, 2.2)]; k.add(c, V_, [(0, 1, 2, 3), (3, 2, 4, 5), (3, 2, 1, 0), (5, 4, 2, 3)])
        for y in (-D_-.3, D_+.3): V_ = [(x0_, y, 2.04), (x1_, y, 2.04), (x1_, y, 2.2), (x0_, y, 2.2)]; k.add(c, V_, [(0, 1, 2, 3), (3, 2, 1, 0)])
    k.box('walnutd', -W+.05, -D_, 0, W-.05, -D_+.55, .86); k.box('walnut', -W, -D_-.05, .86, W, -D_+.6, .90); k.box('walnutd', -W+.05, D_-.35, 0, W-.05, D_, 1.9); k.box('cove', -W+.1, D_-.37, 1.86, W-.1, D_-.35, 1.88)
    with k.push(0, D_-.35):
        for z in (.55, .98, 1.41): k.box('walnut', -W+.06, -.26, z, W-.06, 0, z+.025); (g_books if kind == 'book' else g_bags if kind == 'cloth' else g_pots)(2*W-.2, z+.025, r)
    for x in np.arange(-W+.25, W-.1, .36):
        if kind in ('spice', 'sweet'): k.cyl('brass', x, -D_+.26, .90, .98, .15, .13, seg=14); k.lathe(r.choice(['rust', 'sun1', 'olive', 'sand', 'walnut']), [(.14, .97), (.08, 1.07), (0, 1.13)], 12, x, -D_+.26)
        elif kind == 'cloth': [k.box(r.choice(CLO), x-.15, -D_+.08, .90+j*.045, x+.15, -D_+.46, .94+j*.045) for j in range(r.randint(1, 5))]
        elif kind == 'lamp': k.cyl('brass', x, -D_+.26, .9, .92, .08, seg=12); k.cyl('brass', x, -D_+.26, .92, 1.1, .01, seg=6); k.ell('lampglow' if int(x*10) % 2 else 'ceramic', x, -D_+.26, 1.2, .1, .1, .11, 10)
        elif kind == 'book': k.box(r.choice(CLO), x-.11, -D_+.1, .90, x+.11, -D_+.42, .93)
        else: k.cyl(r.choice(['ceramic', 'rust', 'sand']), x, -D_+.26, .9, .9+r.uniform(.15, .35), .09, .06, seg=12)
    if kind == 'lamp': [(k.box('brass', x-.004, -.3, 2.05, x+.004, -.292, 2.5), k.ell('lampglow', x, -.296, 1.98, .09, .09, .11, 12)) for x in (-1, -.35, .35, 1)]
    v = k.stack[-1] @ Vector((0, 0, 0)); spots.append((v.x, v.y, 2.3, 26, 1))
def lower():
    for x in (1030, 1120, 1210, 1300): [spots.append((*S((x, y))[0], 3.9, 42, 1)) for y in (520, 600)]
    KS = ['cloth', 'spice', 'lamp', 'pot', 'sweet', 'book']; r = random.Random(4)
    K_ = [(420, 480, 56), (365, 565, 56), (560, 480, 56), (505, 565, 56), (450, 650, 56), (330, 800, 0), (430, 800, 0), (330, 900, 180), (620, 560, 90), (620, 660, 90), (850, 480, 90), (850, 600, 90), (1040, 180, 0), (1160, 180, 0), (1290, 180, 180), (1440, 180, 180), (1040, 320, 180), (1290, 320, 0), (1500, 320, 180), (1490, 590, -90), (1490, 470, -90), (830, 830, 0), (960, 830, 0), (1090, 830, 180), (1230, 830, 180), (1370, 830, 0), (1080, 980, 180), (1250, 980, 0), (1400, 980, 180), (880, 980, 0), (1640, 400, 97), (1760, 400, 97), (1600, 250, 180)]
    bad = unary_union([cols.buffer(.1), *[g.buffer(1.3) for g in LIFT], ZS.buffer(1.5), AT.buffer(.9), BATH.buffer(1.2)]); n = 0
    for i, (x, y, rz) in enumerate(K_):
        best = None
        for dx in range(-24, 25, 6):
            for dy in range(-24, 25, 6):
                p = S((x+dx, y+dy))[0]; f = affinity.translate(affinity.rotate(box(-1.75, -1.4, 1.75, 1.4), rz, origin=(0, 0)), *p); e = dx*dx+dy*dy
                if SIT.contains(f) and not f.intersects(bad) and (best is None or e < best[0]): best = (e, x+dx, y+dy, f)
        if best: bad = bad.union(best[3].buffer(1.35, join_style=2)); put(best[1], best[2], rz, lambda: kiosk(r, KS[i % 6])); n += 1
    print('stalls', n)
    for x, y, rz in ((1085, 600, 90), (1110, 535, 180), (1255, 620, 0), (1350, 560, -90)): put(x, y, rz, lambda: bench(1.8))
    for x, y, t in ((975, 480, 2.0), (1385, 680, 2.0), (1180, 480, 1.9), (700, 700, 1.9), (700, 430, 1.8), (1560, 640, 1.9), (1550, 840, 1.9), (760, 1040, 1.8), (1170, 1040, 1.8), (520, 340, 1.9), (1690, 180, 1.6)): put(x, y, 0, lambda: fu.plant(k, t, 'charcoal', kind='palm' if x % 20 else 'broad', r=.2))
    # the way up to the front road, and the car ramp passing behind its wall
    zt = 2.63; fl = ((805, 967), (984, 1188), (1209, 1494), (1514, 1580)); n = 12
    for x0_, x1_ in fl[:3]+((1514, 1583),):
        for i in range(n): q = PS((x0_, 1070+i*4.4), (x1_, 1070+i*4.4), (x1_, 1124), (x0_, 1124)).difference(RAMP); prism('marble', q, zt*i/n, zt*(i+1)/n)
        for x in np.linspace(x0_, x1_, 3 if x1_-x0_ < 240 else 4):
            a, b = S((x, 1071))[0], S((x, 1122))[0]; P_ = [(a[0], a[1], .95), (b[0], b[1], zt+.95)]; k.tube('brass', P_, .02, 8); [k.tube('blackm', [(q[0], q[1], q[2]-.95), q], .014, 6) for q in P_]
    for x0_, x1_ in ((709, 805), (967, 984), (1188, 1209), (1494, 1514)):
        q = PS((x0_, 1072), (x1_, 1072), (x1_, 1124), (x0_, 1124)).difference(cols.buffer(.01)); prism('white', q, 0, .55); p = S(((x0_+x1_)/2, 1092))[0]
        with k.push(p[0], p[1], .5): fu.bush(k, .5, .35, random.Random(x0_), 140, size=.16, sx=2.2 if x1_-x0_ > 50 else .6)
    a = S((560, 1124))[0]; b = S((1900, 1124))[0]; prism('paving', box(a[0], a[1]-9, b[0], a[1]), zt-.1, zt, sides=False); prism('wall', box(a[0], a[1]-.05, b[0], a[1]), -.1, zt-.02, False); prism('wall', cols.intersection(box(a[0], a[1]-.5, b[0], a[1]+1.5)), 0, H, 'cap')
    w = [S((1672, 548))[0], S((1835, 548))[0], S((1752, 1124))[0], S((1590, 1124))[0]]; z_ = lambda q: -3.3+(S((0, 548))[0][1]-q[1])/(S((0, 548))[0][1]-S((0, 1124))[0][1])*(zt+3.3); k.add('road', [(*q, z_(q)) for q in w], [(0, 3, 2, 1), (0, 1, 2, 3)])
def fitout():
    if TWO: court2(); gym(); prayer(); kids()
    else: lower()
