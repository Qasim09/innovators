# a shop floor in one piece; runs inside floor34.py. Glass-fronted shops, each fitted out differently as an example, round the atrium with its escalators and glass lifts
from shapely.geometry import box
S = lambda *a: np.array(W2(PX(*a))); PS = lambda *a: Polygon(S(*a)).buffer(0); G = KEY == 'g'; TWO = KEY == '2'; LOW = KEY == 'lg'; OPENP = TWO or LOW; BASE = {'2': 11.4, '1': 8.2, 'm': 4.0, 'g': 0., 'lg': -4.}[KEY]; FH = {'2': 3.5, '1': 3.2, 'm': 4.2, 'g': 4.0, 'lg': 4.0}[KEY]; FB = {'2': 3.2, '1': 4.2, 'm': 4.0, 'g': 4.0, 'lg': 3.5}[KEY]
OUTP = Polygon(W2(D['out'])).buffer(0); SHOP = {s['n']: Polygon(W2(s['p'])).buffer(0) for s in D['shops']}; tag = lambda u: tagger.__setitem__(0, u)
# ---------- stairs and lifts stand in the same place on every floor
def quad(a, b): return [S(a)[0], S(b)[0]]
def flight(a, b, c, d, n): a, b, c, d = (S(q)[0] for q in (a, b, c, d)); return [np.array([a+(c-a)*i/n, b+(d-b)*i/n, b+(d-b)*(i+1)/n, a+(c-a)*(i+1)/n]) for i in range(n)]
land = lambda *p: [S(*p)]
STAIR = dict(
  A=(flight((671, 262), (709, 262), (671, 212), (709, 212), 6)+land((671, 212), (709, 212), (709, 176), (671, 176))+flight((671, 212), (671, 176), (636, 210), (612, 176), 4)+flight((636, 210), (612, 176), (598, 262), (560, 237), 9), [(560, 237), (598, 262), (709, 262), (709, 175), (604, 175)]),
  B=(flight((543, 893), (584, 893), (543, 968), (584, 968), 8)+land((543, 968), (584, 968), (584, 1008), (543, 1008))+flight((584, 968), (584, 1008), (668, 968), (668, 1008), 8)+land((668, 968), (707, 968), (707, 1008), (668, 1008))+flight((668, 968), (707, 968), (668, 893), (707, 893), 8), [(545, 893), (707, 893), (707, 1008), (545, 1008)]),
  C=(flight((1721, 153), (1762, 153), (1721, 78), (1762, 78), 8)+land((1721, 78), (1762, 78), (1762, 36), (1721, 36))+flight((1762, 78), (1762, 36), (1841, 78), (1841, 36), 8)+land((1841, 78), (1890, 78), (1890, 36), (1841, 36))+flight((1841, 78), (1890, 78), (1841, 153), (1884, 153), 8), [(1721, 153), (1884, 153), (1890, 36), (1721, 36)]))
LIFT = [PS((712, 329), (790, 329), (790, 395), (712, 395)), PS((584, 892), (668, 892), (668, 968), (584, 968)), PS((1762, 79), (1840, 79), (1840, 157), (1762, 157))]
if LOW: del STAIR['A']
zones = []
for key, (path, out) in STAIR.items():
    z = PS(*out).difference(unary_union(LIFT).buffer(.02)).difference(cols.buffer(.01)); z = max(polys(z), key=lambda p: p.area); zones.append(z); r = (FH if FH < 3.6 else 3.9)/(len(path)+1)
    for sq, sg in ((path, 1), (path[::-1], -1)):
        for i, q in enumerate(sq):
            t = sg*(i+1)*r; g = Polygon(q).buffer(0).intersection(z)
            if t < H-.02: prism('marble', g, t-r-.10 if sg > 0 else t-.16, t, bottom=True)
    prism('wall', z.buffer(.06, join_style=2).difference(z), -FB, -.02, False); prism('tile', z, -FB-.1, -FB, sides=False); prism('plaster', z.buffer(.05, join_style=2).difference(z), H, H+.35, False); prism('ceil', z, H+.35, H+.36, sides=False, bottom=True)
ZS = unary_union(zones)
# ---------- the atrium: openings, moving stairs, glass lifts
AT = box(*[*np.minimum(*S((956, 462), (1404, 693))), *np.maximum(*S((956, 462), (1404, 693)))]); ESC = [PS((1190, 475), (1404, 475), (1404, 511), (1190, 511)), PS((957, 638), (1170, 638), (1170, 676), (957, 676))]
CAP = [(996, 499, 1), (1366, 659, -1)]; capg = []
for x, y, s in CAP: capg.append(PS((x-21*s, y-24), (x+8*s, y-24), (x+21*s, y-17), (x+29*s, y), (x+21*s, y+17), (x+8*s, y+24), (x-21*s, y+24)))
VOID = (Polygon(W2(D['void'][0])).buffer(0) if D['void'] else Polygon()).buffer(-.02).difference(unary_union(ESC+capg).buffer(.10, join_style=2)).buffer(-.15, join_style=2).buffer(.15, join_style=2); VOID = unary_union([p for p in polys(VOID) if p.area > 2]); HOLE = Polygon() if LOW else unary_union([VOID, *ESC, *capg]).buffer(.2, join_style=2).buffer(-.2, join_style=2); HOLE = unary_union([Polygon(p.exterior) for p in polys(HOLE)]) if TWO else HOLE
BATH = PS((642, 92), (753, 87), (764, 171), (710, 180), (691, 195), (617, 145)) if LOW else PS((642, 92), (768, 94), (774, 168), (604, 168)).buffer(.05).intersection(OUTP); CHUTE = PS((186, 776), (250, 818), (222, 858), (172, 822)).intersection(OUTP); skinw = .2; INN = OUTP.buffer(-skinw, join_style=2)
allshop = unary_union([g.buffer(.02, join_style=2) for g in SHOP.values()])
WL = [strip(S((1716, 34), (1716, 163)), .16), strip(S((1716, 203), (1716, 210 if not G else 256)), .16), strip(S((1716, 210), (1874, 210)) if not G else S((1716, 256), (1868, 256)), .14), strip(S((711, 172), (711, 250)), .14), strip(S((598, 172), (774, 172)), .14), strip(S((543, 893), (543, 1012)), .12), strip(S((709, 893), (709, 1012)), .12)]
if OPENP: exec(open(HERE+'/halls.py').read())
WL = unary_union(WL).intersection(OUTP)
HALL = INN.difference(unary_union([allshop, BATH, CHUTE, WL, cols, *LIFT, HOLE, *(OFF if OPENP else [])])); HALL = HALL.buffer(-.12, join_style=2).buffer(.12, join_style=2); HALL = max(polys(HALL), key=lambda p: p.area); hall = HALL.difference(ZS.buffer(.004)); hall = max(polys(hall), key=lambda p: p.area)
# ---------- shops: glass where a shop meets the passage, a wall everywhere else
from shapely.ops import linemerge
def lines(g): g = linemerge(g) if g.geom_type == 'MultiLineString' else g; return [g] if g.geom_type == 'LineString' else [q for q in getattr(g, 'geoms', []) if q.geom_type == 'LineString']
FR = {}; near_h = hall.buffer(.16, join_style=2).difference(WL.buffer(.12, join_style=2)).difference(ZS.buffer(.1, join_style=2)); doors = []; gates = []; front_all = []; AREA = {}
for n, g in SHOP.items():
    g = g.difference(cols.buffer(.01)).buffer(-.05, join_style=2).buffer(.05, join_style=2); g = max(polys(g), key=lambda p: p.area); SHOP[n] = g = Polygon(g.exterior).simplify(.03); sg = []
    for a, b in zip(g.exterior.coords, g.exterior.coords[1:]):
        for l in lines(LineString([a, b]).intersection(near_h)):
            if l.length > (.14 if len(g.exterior.coords) > 9 else .7): sg.append((l.length, np.array(l.coords[0]), np.array(l.coords[-1])))
    sg.sort(key=lambda s: -s[0]); FR[n] = sg
    if not sg: print('no front', n)
fronts = unary_union([LineString([a, b]).buffer(.07, cap_style=2) for s in FR.values() for _, a, b in s])
walls = unary_union([*[g.exterior.buffer(.055, join_style=2) for g in SHOP.values()], WL, CHUTE, OUTP.difference(INN)]).difference(fronts).difference(cols)
ARC = PS((700, 1016), (1606, 1016), (1606, 1080), (700, 1080)) if G else OPEN_.buffer(.3, join_style=2) if OPENP else Polygon()          # the ground floor's front passage is open to the forecourt
WIN = [S((1808, 702), (1799, 764)), S((1771, 980), (1763, 1030))]+([S((1196, 1124), (1196, 1124))] if 0 else []); WIN = WIN if not G else WIN[:1]; WIN = WIN2 if OPENP else WIN; wing = unary_union([strip(w, .7) for w in WIN]); walls = walls.difference(wing); walls = walls.difference(ARC) if G or LOW else walls
walls = unary_union([p for p in polys(walls) if p.area > .004]); body = OUTP.difference(HOLE).difference(ZS)
prism('wall', walls, 0, H, 'cap'); prism('wall', cols.intersection(OUTP.buffer(.5)), 0, H, 'cap'); prism('white', body, -.34, -.06, False); prism('cap', CHUTE, H-.01, H, sides=False)
for w in WIN:
    a, b = w; L = math.dist(a, b); d = (b-a)/L; c = OUTP.exterior.interpolate(OUTP.exterior.project(Point((a+b)/2))); m = np.array(c.coords[0]); n_ = np.array([-d[1], d[0]])
    a, b = m-d*L/2, m+d*L/2; q = strip([a-d*.02, b+d*.02], .2); prism('wall', q, 0, .12); prism('wall', q, H2+.1, H, 'cap', bottom=True); prism('glasst', strip([a, b], .012), .12, H2+.1, False)
    for u in np.linspace(0, 1, 4): p = a+(b-a)*u; prism('blackm', strip([p-d*.03, p+d*.03], .09), .12, H2+.1)
# floors and ceilings
if OPENP: regions()
else:
    core = inset(hall, .30); prism('paving', hall.difference(core), -.05, 0, sides=False); prism('brass', core.difference(inset(hall, .33)), -.05, .001, sides=False); prism('tile', inset(hall, .33), -.05, 0, sides=False)
    roof = OUTP.difference(HOLE.union(AT)).difference(ZS); ceiling(dict(g=hall.difference(AT.buffer(.01)), type='hall') if 0 else dict(g=max(polys(hall.difference(AT.buffer(.01))), key=lambda p: p.area), type='hall'), 'Passage'); prism('ceil', OUTP.difference(AT).difference(ZS).difference(allshop), H, H+.03, False, bottom=True, sides=False)
    prism('ceil', AT.intersection(hall), H, H+.03, False, bottom=True, sides=False)
SHFT = [(0, 734, 767, 328, 1), (1, 610, 643, 893, 1), (2, 1785, 1818, 156, -1)]
for i, x0_, x1_, y_, s in SHFT:
    prism('accent', LIFT[i], 0, H, 'cap'); a, b = S((x0_, y_))[0], S((x1_, y_))[0]
    with k.push((a[0]+b[0])/2, a[1]+(.02 if s > 0 else -.06), 0, 0 if s < 0 else 180):
        w = abs(b[0]-a[0])/2; k.box('brass', -w-.09, -.045, 0, w+.09, 0, 2.24); k.box('steel', -w, -.06, .01, -.004, -.01, 2.14); k.box('steel', .004, -.06, .01, w, -.01, 2.14); k.box('cove', -.16, -.05, 2.33, .16, -.02, 2.36); k.box('tv', w+.2, -.02, 1.02, w+.28, 0, 1.2)
# ---------- fittings
rn = random.Random(7); CLO = ['olive', 'sand', 'rust', 'charcoal', 'linen', 'taupe', 'green', 'boucle', 'grey']
def rack(w, r):
    k.box('walnut', -w/2, -.42, 2.02, w/2, 0, 2.06); k.box('cove', -w/2+.02, -.40, 2.0, w/2-.02, -.37, 2.02); k.box('brass', -w/2+.04, -.27, 1.62, w/2-.04, -.245, 1.645); k.box('walnutd', -w/2, -.42, .0, w/2, 0, .16)
    x = -w/2+.12
    while x < w/2-.12:
        m = r.choice(CLO)
        for _ in range(r.randint(3, 6)):
            if x > w/2-.12: break
            gb(m, x, -.44, 1.62-r.uniform(.62, .95), x+.045, -.06, 1.60); x += .075
        x += .06
    for x in np.arange(-w/2+.2, w/2-.15, .36): gb(r.choice(CLO), x-.12, -.34, 2.06, x+.12, -.08, 2.06+r.uniform(.08, .2))
def shelves(w, r, fn, back='panel', n=5):
    k.box(back, -w/2, -.03, 0, w/2, 0, 2.3); k.box('walnutd', -w/2, -.36, 0, w/2, 0, .22)
    for s in (-1, 1): k.box('walnut', s*w/2-.015, -.36, 0, s*w/2+.015, 0, 2.3)
    for i in range(n):
        z = .22+(i)*(2.0/n); k.box('walnut', -w/2, -.34, z, w/2, 0, z+.025) if i else None; k.box('cove', -w/2+.02, -.035, z+2.0/n-.03, w/2-.02, -.028, z+2.0/n-.01); fn(w, z+.025, r)
    k.box('walnut', -w/2, -.36, 2.22, w/2, 0, 2.3)
def gb(m, x0, y0, z0, x1, y1, z1): k.add(m, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], [(0, 1, 5, 4)][:0]+[(0, 1, 2, 3), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7)])          # goods: no back, no underside
def g_shoes(w, z, r):
    for x in np.arange(-w/2+.16, w/2-.12, .30):
        m = r.choice(CLO)
        for s in (-.05, .05): gb(m, x+s-.038, -.28, z, x+s+.038, -.05, z+.055); gb(m, x+s-.036, -.13, z+.05, x+s+.036, -.05, z+.11)
def g_bags(w, z, r):
    for x in np.arange(-w/2+.2, w/2-.15, .38): h = r.uniform(.16, .24); gb(r.choice(CLO), x-.13, -.24, z, x+.13, -.10, z+h); gb('brass', x-.07, -.175, z+h, x+.07, -.165, z+h+.07)
def g_books(w, z, r):
    x = -w/2+.05
    while x < w/2-.08: t = r.uniform(.05, .16); gb(r.choice(CLO), x, -.24, z, x+t, -.05, z+r.uniform(.2, .29)); x += t+.008
def g_pots(w, z, r):
    for x in np.arange(-w/2+.15, w/2-.1, .26): k.cyl(r.choice(['ceramic', 'rust', 'sand', 'charcoal', 'brass', 'green']), x, -.17, z, z+r.uniform(.1, .26), r.uniform(.045, .085), r.uniform(.03, .08), seg=7)
def g_bottle(w, z, r):
    m = r.choice(CLO)
    for x in np.arange(-w/2+.1, w/2-.07, .13): gb(m if r.random() < .6 else r.choice(['brass', 'linen', 'rust']), x-.032, -.17, z, x+.032, -.10, z+r.uniform(.1, .21))
def g_tech(w, z, r):
    for x in np.arange(-w/2+.22, w/2-.15, .4): gb('tv', x-.15, -.12, z, x+.15, -.10, z+.2) if r.random() < .6 else gb('white', x-.1, -.22, z, x+.1, -.06, z+.16)
def jewel(w, r, back=False):
    k.box('walnutd', -w/2, -.5, 0, w/2, 0, .72); k.box('linen', -w/2+.03, -.47, .72, w/2-.03, -.03, .76); k.box('glassw', -w/2, -.5, .76, w/2, 0, 1.0); k.box('brass', -w/2-.005, -.505, 1.0, w/2+.005, .005, 1.015) if 0 else None
    for q in ((-w/2, -.5), (w/2-.015, -.5), (-w/2, -.015), (w/2-.015, -.015)): k.box('brass', q[0], q[1], .72, q[0]+.015, q[1]+.015, 1.0)
    k.box('cove', -w/2+.02, -.03, .97, w/2-.02, -.02, .985)
    for x in np.arange(-w/2+.14, w/2-.1, .2): gb('charcoal', x-.045, -.29, .76, x+.045, -.21, .80); gb('brass', x-.02, -.27, .80, x+.02, -.23, .85)
def wallcase(w, r): k.box('panel', -w/2, -.03, 0, w/2, 0, 2.5); [(k.box('walnutd', x-.34, -.10, 1.15, x+.34, -.03, 1.95), k.box('linen', x-.31, -.105, 1.18, x+.31, -.09, 1.92), k.box('cove', x-.31, -.12, 1.92, x+.31, -.10, 1.935), [gb('brass', x+dx-.045, -.135, 1.30+dz, x+dx+.045, -.11, 1.38+dz) for dx in (-.18, 0, .18) for dz in (0, .3)]) for x in np.linspace(-w/2+.45, w/2-.45, max(1, int((w-.2)/.85)))]
def table(w, d, r, kind):
    k.box('walnut', -w/2, -d/2, .72, w/2, d/2, .76); [k.box('blackm', sx*(w/2-.03)-.02, sy*(d/2-.03)-.02, 0, sx*(w/2-.03)+.02, sy*(d/2-.03)+.02, .72) for sx in (-1, 1) for sy in (-1, 1)]; k.box('walnut', -w/2+.04, -d/2+.04, .22, w/2-.04, d/2-.04, .25)
    for x in np.arange(-w/2+.17, w/2-.12, .32):
        if kind == 'tech': k.box('tv', x-.10, -.16, .76, x+.10, .12, .775); continue
        if kind in ('home', 'beauty'): k.cyl(r.choice(['ceramic', 'rust', 'brass', 'green']), x, r.uniform(-.1, .1), .76, .76+r.uniform(.12, .3), .06, .05, seg=10); continue
        for y in (-d/4, d/4): [k.box(r.choice(CLO), x-.12, y-.13, .76+i*.035, x+.12, y+.13, .79+i*.035) for i in range(r.randint(1, 4))]
def dummy(m, m2): k.cyl('blackm', 0, 0, 0, .02, .16, seg=12); k.cyl('blackm', 0, 0, .02, .75, .012, seg=6); k.lathe(m2, [(0, .62), (.17, .64), (.15, .95), (.0, .96)], 12, 0, 0); k.lathe(m, [(.15, .9), (.12, 1.08), (.17, 1.28), (.19, 1.42), (.07, 1.5), (.045, 1.56)], 12, 0, 0); k.lathe('linen', [(.045, 1.54), (.085, 1.64), (.085, 1.74), (.04, 1.82), (0, 1.83)], 10, 0, 0)
def till(w=1.2): k.box('walnutd', -w/2, -.28, 0, w/2, .28, 1.0); k.box('marble', -w/2-.03, -.31, 1.0, w/2+.03, .31, 1.04); k.box('tv', -.17, -.03, 1.1, .17, -.015, 1.32); k.box('blackm', -.02, -.03, 1.04, .02, .0, 1.1); k.box('cove', -w/2+.02, -.295, .08, w/2-.02, -.28, .10)
def cafe(w): k.box('walnut', -w/2, -.3, 0, w/2, .3, 1.02); k.box('marble', -w/2-.03, -.36, 1.02, w/2+.03, .33, 1.06); k.box('steel', -w/2+.1, -.05, 1.06, -w/2+.6, .28, 1.45); k.box('glassw', .1, -.25, 1.06, w/2-.05, .2, 1.34); [k.cyl('rust' if i % 2 else 'sand', .25+i*.17, -.02, 1.07, 1.13, .06, seg=10) for i in range(int((w/2-.3)/.17))]
def stool_(m='walnut'): k.cyl(m, 0, 0, .42, .47, .17, seg=14); [k.box('blackm', .12*math.cos(a)-.01, .12*math.sin(a)-.01, 0, .12*math.cos(a)+.01, .12*math.sin(a)+.01, .42) for a in (0, 2.1, 4.2)]
FX = []
KINDS = ['fashion', 'jewel', 'shoes', 'beauty', 'fashion', 'tech', 'bags', 'home', 'fashion', 'books', 'cafe', 'shoes', 'beauty', 'fashion', 'jewel', 'bags']; WALLM = dict(fashion='plaster', jewel='accent', shoes='panel', beauty='cream', tech='white', bags='plaster', home='accent', books='panel', cafe='accent')
def at(p, t, fn):           # local -y looks along t
    with k.push(p[0], p[1], 0, math.degrees(math.atan2(t[1], t[0]))+90): fn()
for idx, (n, g) in enumerate(sorted(SHOP.items())):
    tag(0); r = random.Random(n*31+ord(KEY)); kind = KINDS[(idx*5+ord(KEY)) % len(KINDS)]; sg = FR[n]; cx0 = np.array(g.centroid.coords[0]); big = g.area > 14
    prism({'jewel': 'marble', 'tech': 'tile', 'beauty': 'marble', 'cafe': 'tile'}.get(kind, 'floor'), g.buffer(.0).difference(fronts.buffer(-.02)), -.05, .0, sides=False); prism('tile', g.intersection(fronts.buffer(-.02)), -.05, 0, sides=False); prism('ceil', g, H-.10, H-.07, False, bottom=True, sides=False)
    b = g.bounds; mm = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; e1, e2 = mm[1]-mm[0], mm[3]-mm[0]; nx, ny = max(1, round(np.hypot(*e1)/1.9)), max(1, round(np.hypot(*e2)/1.9))
    for i in range(nx):
        for j in range(ny):
            p = mm[0]+e1*(i+.5)/nx+e2*(j+.5)/ny
            if g.buffer(-.2).contains(Point(p)): lamp(p[0], p[1], H-.102, 24)
    if not sg: continue
    # front: glass panes, one opening wide enough to walk in, a lit band with the number above
    flat = [s for s in sg if s[0] > 1.5] or sg[:1]
    if len(sg) > 3 and not any(s[0] > 1.5 for s in sg): flat = sg[:1]
    main = max(flat, key=lambda s: s[0]-(.8 if hall.distance(Point((s[1]+s[2])/2)) > .2 else 0)+.0); L, a, b_ = main; d = (b_-a)/L; nn = np.array([-d[1], d[0]]); mid = (a+b_)/2; nn = nn if g.contains(Point(mid+nn*.3)) else -nn          # nn: into the shop
    w0 = min(1.7, max(.95, L-.5)); cand = [t for t in np.linspace(w0/2+.1, L-w0/2-.1, 21)] if L > w0+.25 else [L/2]; cb = cols.buffer(.1); t0 = min(cand, key=lambda t: abs(t-L/2)+(5 if LineString([a+d*t-nn*.9, a+d*t+nn*1.0]).buffer(w0/2-.05, cap_style=2).intersects(cb) else 0)); E0 = a+d*t0; gates.append(LineString([a+d*(t0-w0/2), a+d*(t0+w0/2)]).buffer(.12, cap_style=2)); tp = H2+.12
    for L_, p, q in sg:
        dd = (q-p)/L_; parts = [(0, L_)]
        if L_ == L and np.allclose(p, a): parts = [(0, t0-w0/2), (t0+w0/2, L)]
        st = LineString([p, q]); prism('charcoal', st.buffer(.05, cap_style=2), tp, H, 'cap', bottom=True); prism('blackm', st.buffer(.06, cap_style=2), tp-.05, tp, bottom=True)
        for u0, u1 in parts:
            if u1-u0 < .05: continue
            l = LineString([p+dd*u0, p+dd*u1]); prism('blackm', l.buffer(.035, cap_style=2), 0, .10); prism('glasst', l.buffer(.006, cap_style=2), .10, tp-.05, False); m = max(1, round((u1-u0)/1.3))
            for i in range(m+1): u = u0+(u1-u0)*i/m; prism('blackm', LineString([p+dd*(u-.018), p+dd*(u+.018)]).buffer(.036, cap_style=2), .1, tp-.05, False)
    for s in (-1, 1): prism('brass', LineString([a+d*(t0+s*w0/2-.025), a+d*(t0+s*w0/2+.025)]).buffer(.06, cap_style=2), 0, tp, False)
    o = -nn; pl = E0+o*.062; at(E0+o*.05, o, lambda: (k.box('brass', -.40, -.012, tp+.03, .40, 0, H-.02) if 0 else None, k.box('cove', -w0/2, -.022, tp+.0, w0/2, 0, tp+.018)))
    doors.append(dict(n=n, at=[round(float(E0[0]), 3), round(float(-E0[1]), 3)], out=[round(float(o[0]), 4), round(float(-o[1]), 4)], plate=[round(float(pl[0]), 3), round(tp+(H-tp)/2+.005, 3), round(float(-pl[1]), 3)], w=round(w0, 3), shop=1))
    # fittings along the walls
    keep = unary_union([LineString([E0, E0+nn*1.5]).buffer(w0/2+.05, cap_style=2), *[LineString([p, q]).buffer(.16) for _, p, q in sg], cols.buffer(.03)]); inner = g.buffer(-.06, join_style=2); placed = []; run = []
    co = list(g.exterior.coords)
    for p, q in zip(co, co[1:]):
        p, q = np.array(p), np.array(q); l = math.dist(p, q)
        if l < .7 or LineString([p, q]).buffer(.05).intersection(fronts).area > .05*l: continue
        u = (q-p)/l; m = np.array([-u[1], u[0]]); m = m if g.contains(Point((p+q)/2+m*.1)) else -m; run.append((l, p, q, u, m))
    run.sort(key=lambda s: -2*int(abs(s[4] @ nn) < .5)-s[0]/9); dep = .46 if kind == 'fashion' else .5 if kind == 'jewel' else .38
    fn = dict(shoes=g_shoes, bags=g_bags, books=g_books, home=g_pots, beauty=g_bottle, tech=g_tech, cafe=g_pots, jewel=g_bags).get(kind)
    for l, p, q, u, m in run:
        lo, hi = .08, l-.08; best = None; free_ = inner.difference(unary_union([keep, *placed])).buffer(.012)
        for W_ in np.arange(min(2.9, hi-lo), .65, -.1):
            for c in np.arange(lo+W_/2, hi-W_/2+.01, .1):
                f = Polygon([p+u*(c-W_/2)+m*.07, p+u*(c+W_/2)+m*.07, p+u*(c+W_/2)+m*(.07+dep), p+u*(c-W_/2)+m*(.07+dep)])
                if free_.contains(f): best = (W_, c, f); break
            if best: break
        if not best: continue
        W_, c, f = best; placed.append(f.buffer(.03)); pt = p+u*c+m*.07; backw = m @ nn < -.5
        if kind == 'fashion': at(pt, m, lambda: rack(W_, r))
        elif kind == 'jewel' and not backw and W_ > 1: at(pt, m, lambda: wallcase(W_, r)); placed[-1] = Polygon([p+u*(c-W_/2), p+u*(c+W_/2), p+u*(c+W_/2)+m*.2, p+u*(c-W_/2)+m*.2])
        else: at(pt, m, lambda: shelves(W_, r, fn, 'panel' if kind != 'tech' else 'white'))
    FX += placed; room_ = inner.difference(unary_union(placed)); cenr = room_.difference(keep.buffer(-.1)); dpt = max((nn @ (np.array(c)-E0) for c in co)); wd = g.area/max(dpt, 1)
    def fits(c, w, dd, gap): f = Polygon([c-d*w/2-nn*dd/2, c+d*w/2-nn*dd/2, c+d*w/2+nn*dd/2, c-d*w/2+nn*dd/2]); return f if room_.buffer(-gap+.001).contains(f) or room_.contains(f.buffer(gap*.98, join_style=2)) else None
    def spot(w, dd, gap, want):        # nearest place to where it should go
        best = None
        for s in np.arange(-3, 3.01, .2):
            for v in np.arange(.9, dpt, .15):
                c = E0+d*s+nn*v; e = math.hypot(s*.9, v-want)
                if (best is None or e < best[0]) and (v > 1.9 or abs(s) > w0/2+w/2) and g.contains(Point(c)) and fits(c, w, dd, gap): best = (e, c)
        if best: placed.append(Polygon([best[1]-d*w/2-nn*dd/2, best[1]+d*w/2-nn*dd/2, best[1]+d*w/2+nn*dd/2, best[1]-d*w/2+nn*dd/2])); return best[1]
    if kind == 'cafe':
        c = spot(min(2.0, wd-1.2), .7, .5, dpt-1.0) if wd > 2.2 else spot(1.1, .7, .25, dpt-1)
        if c is not None: at(c, -nn, lambda: cafe(min(2.0, wd-1.2) if wd > 2.2 else 1.1))
        for want in (1.6, 2.2):
            room_ = inner.difference(unary_union(placed).buffer(.0)); c = spot(1.3, .6, .22, want)
            if c is not None: at(c, -nn, lambda: (k.cyl('marble', 0, 0, .72, .75, .3, seg=18), k.cyl('blackm', 0, 0, 0, .72, .03, seg=8), k.cyl('blackm', 0, 0, 0, .02, .2, seg=12), k.stack.append(k.stack[-1] @ Matrix.Translation((-.5, 0, 0))), stool_(), k.stack.pop(), k.stack.append(k.stack[-1] @ Matrix.Translation((.5, 0, 0))), stool_('green'), k.stack.pop()))
    else:
        c = spot(1.1, .6, .12, dpt-.95)
        if c is not None: at(c, -nn, lambda: till(1.1))
        room_ = inner.difference(unary_union(placed))
        if kind == 'jewel': T_ = (.5, 1.5)
        else: T_ = (.62, 1.05)
        c = spot(T_[0], T_[1], .60, 1.9)
        if c is not None: at(c, d, (lambda: (k.stack.append(k.stack[-1] @ Matrix.Translation((0, .25, 0))), jewel(1.5, r), k.stack.pop())) if kind == 'jewel' else (lambda: table(1.1, .65, r, kind)))
        if kind in ('fashion', 'bags'):
            for s in (-1, 1):
                c = E0+d*s*(w0/2+.34)+nn*.45; f = Point(c).buffer(.2)
                if inner.contains(f) and not any(q.intersects(f) for q in placed) and not any(LineString([p, q]).distance(f) < .06 for _, p, q in sg): at(c, -nn, lambda: dummy(r.choice(CLO), r.choice(CLO))); placed.append(f)
# ---------- washrooms: two doors on the passage
tag(0)
for x, y_, rz_ in ((729, 172, 0), (755, 172, 0)) if not LOW else ((700, 187.5, 38), (741, 174.5, 9)):
    p = S((x, y_))[0]; t_ = math.radians(rz_)
    with k.push(p[0]+.071*math.sin(t_), p[1]-.071*math.cos(t_), 0, rz_): k.box('walnutd', -.43, -.03, 0, .43, .01, 2.12); k.box('walnut', -.38, -.045, .01, .38, -.02, 2.07); k.box('brass', .26, -.08, .98, .30, -.045, 1.1); k.box('brass', -.09, -.05, 1.5, .09, -.045, 1.72)
# ---------- rails, moving stairs, lifts
rl = HOLE.union(AT.difference(HALL).buffer(-.3).intersection(HOLE)).buffer(.02).exterior if HOLE.geom_type == 'Polygon' else HOLE.buffer(.12, join_style=2).buffer(-.10, join_style=2); rl = rl if rl.geom_type in ('LineString', 'LinearRing') else unary_union([p.exterior for p in polys(rl)])
gap = unary_union([*([PS((1398, 472), (1420, 472), (1420, 514), (1398, 514)), PS((1164, 634), (1180, 634), (1180, 680), (1164, 680))] if not TWO else []), PS((1180, 472), (1196, 472), (1196, 514), (1180, 514)), PS((940, 634), (963, 634), (963, 680), (940, 680)), *[PS((x-24*s, y-18), (x-16*s, y-18), (x-16*s, y+18), (x-24*s, y+18)) for x, y, s in CAP]])
railg = []
for l in lines(LineString(rl.coords).difference(gap.union(cols.buffer(.02))) if rl.geom_type != 'MultiLineString' else rl.difference(gap.union(cols.buffer(.02)))):
    if l.length < .2 or l.intersection(HALL.buffer(.25)).length < .1: continue
    l = l.simplify(.03); railg.append(l); prism('white', l.buffer(.05, cap_style=2, join_style=2), -.34, .08); prism('glasst', l.buffer(.007, cap_style=2, join_style=2), .08, 1.05, False); prism('brass', l.buffer(.025, cap_style=2, join_style=2), 1.05, 1.09, bottom=True)
def esc(x0, x1, y0, y1, z0, z1, hide):       # from x0 at z0 to x1 at z1
    a, b = S((x0, (y0+y1)/2))[0], S((x1, (y0+y1)/2))[0]; L = b[0]-a[0]; w = abs(S((0, y0))[0][1]-S((0, y1))[0][1])/2; s = np.sign(L); L = abs(L); M_, GL_, ST = ('blackm_c', 'ceil2', 'ceil2') if hide else ('blackm', 'glasst', 'steel')
    with k.push(a[0], a[1], z0, 0 if s > 0 else 180):
        dz = z1-z0; f0, f1 = .9, L-.9; n = 18; zz = lambda u: dz*min(1, max(0, (u-f0)/(f1-f0)))
        k.box(ST, 0, -w+.14, -.12, f0, w-.14, .0); k.box(ST, f1, -w+.14, dz-.12, L, w-.14, dz)
        for i in range(n): u = f0+(f1-f0)*i/n; z = dz*(i+.5)/n; k.box(M_, u, -w+.16, z-.26, u+(f1-f0)/n+.01, w-.16, z)
        for v in (-w+.08, w-.08):
            P = [(0, 0), (f0, 0), (f1, dz), (L, dz)]; T = .05
            for (u0, q0), (u1, q1) in zip(P, P[1:]):
                for mat, h0, h1, t in ((('white' if not hide else 'ceil2'), -.45, .12, .05),)+(((GL_, .12, .88, .006),) if not hide else ())+((M_, .88, .95, .035),):
                    vs = [(u0, v-t, q0+h0), (u1, v-t, q1+h0), (u1, v-t, q1+h1), (u0, v-t, q0+h1), (u0, v+t, q0+h0), (u1, v+t, q1+h0), (u1, v+t, q1+h1), (u0, v+t, q0+h1)]; k.add(mat, vs, [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (1, 0, 4, 5), (0, 3, 7, 4), (2, 1, 5, 6)])
_kadd = k.add; k.add = lambda mat, vs, fs, smooth=False: _kadd(mat, vs, fs, smooth)
if not TWO: esc(1400, 1192, 475, 511, 0, FH, True); esc(961, 1168, 638, 676, FH, 0, True)
if not LOW: esc(1400, 1192, 475, 511, -FB, 0, False); esc(961, 1168, 638, 676, 0, -FB, False)
k.add = _kadd
for g, (x, y, s) in zip(capg, CAP if not LOW else []):
    low = -BASE-4.0; front_ = S((x-21*s, y-24), (x-21*s, y+24)); side_ = LineString([tuple(p) for p in S((x-21*s, y-24), (x+8*s, y-24), (x+21*s, y-17), (x+29*s, y), (x+21*s, y+17), (x+8*s, y+24), (x-21*s, y+24))])
    prism('glasst', side_.buffer(.008, cap_style=2), low, H, False)
    for p in side_.coords: k.cyl('brass', p[0], p[1], low, H, .028, seg=8)
    prism('tile', g, -.05, .0, bottom=True); prism('blackm', g.buffer(.03), -.2, -.05); prism('ceil2', g, 2.5, 2.55, bottom=True); q = g.centroid; lamp(q.x, q.y, 2.498, 20)
    a, b = front_; m = (a+b)/2; L = math.dist(a, b); dr = -1 if s > 0 else 1
    with k.push(m[0], m[1], 0, 90): k.box('brass', -L/2, -.05, 2.2, L/2, .05, 2.5); k.box('brass', -L/2, -.05, 0, -L/2+.1, .05, 2.2); k.box('brass', L/2-.1, -.05, 0, L/2, .05, 2.2); k.box('glasst', -L/2+.1, -.012, .02, L/2-.1, .012, 2.18); k.box('steel', -.012, -.02, .02, .012, .02, 2.18); k.box('steel', -L/2+.1, -.02, 0, L/2-.1, .02, .04)
# ---------- what is seen over the rail: the floors below down to the foot of the atrium, and above up to the open courtyard
LEVELS = [z-BASE for z in (8.2, 4.0, 0., -4.0) if z < BASE-.1]; AV = HOLE.intersection(AT.buffer(.1)); deep = AT.buffer(2.6, join_style=2)
for z in LEVELS:
    last = z == LEVELS[-1]; top_ = min([q for q in [0]+LEVELS if q > z]); fl = deep if last else deep.difference(HOLE); prism('tile', fl, z-.05, z, sides=False); prism('wall', deep.buffer(.1, join_style=2).difference(deep), z, top_-.34, False); prism('walnutd', deep.difference(deep.buffer(-.05, join_style=2)), z, z+2.5, False); prism('cove', deep.difference(deep.buffer(-.07, join_style=2)), z+2.5, z+2.53, bottom=True)
    prism('ceil2', deep.difference(HOLE), top_-.36, top_-.34, False, bottom=True, sides=False)
    if not last:
        prism('white', deep.difference(HOLE), z-.34, z-.06, False)
        for l in railg: prism('glasst', l.buffer(.007, cap_style=2, join_style=2), z, z+1.05, False); prism('brass', l.buffer(.025, cap_style=2, join_style=2), z+1.05, z+1.09)
    for p in S((930, 560), (1060, 445), (1290, 445), (1425, 580), (1240, 712), (1060, 712)):
        if deep.contains(Point(p)): spots.append((p[0], p[1], top_-.4, 60, 1))
zb = LEVELS[-1] if LEVELS else 0
for x, y in ((1040, 575), (1180, 560), (1300, 590)):
    p = S((x, y))[0]
    with k.push(p[0], p[1], zb): k.lathe('walnut', [(1.25, 0), (1.25, .42), (.78, .44), (.78, .5), (.72, .5)], 28, 0, 0); k.lathe('soil', [(.74, .46), (0, .47)], 20, 0, 0); fu.bush(k, .62, 1.0, random.Random(x), 150, size=.17)
for z in ([FH] if TWO else [FH, FH+4.0, FH+8.2, FH+11.4, FH+14.9] if LOW else [FH, FH+3.5] if KEY == '1' else [FH, FH+3.2, FH+6.7] if KEY == 'm' else [FH, FH+4.2, FH+7.4, FH+10.9]):
    prism('ceil', deep.difference(AV.union(VOID) if not LOW else AT), z-.34, z, bottom=True); [(prism('blackm_c', l.buffer(.025, cap_style=2, join_style=2), z+1.05, z+1.09, bottom=True), prism('ceil2', l.buffer(.05, cap_style=2, join_style=2), z, z+.12)) for l in (railg or [LineString(AT.exterior.coords)])]
# ---------- greenery and places to sit
def put(x, y, rz, fn): p = S((x, y))[0]; k.push(p[0], p[1], 0, rz); fn(); k.stack.pop()
def bench(w=1.5): k.box('walnut', -w/2, -.42, .36, w/2, 0, .43, .01, 1); [k.box('brass', s*(w/2-.18)-.02, -.38, 0, s*(w/2-.18)+.02, -.04, .36) for s in (-1, 1)]; k.box('green', -w/2+.02, -.41, .43, w/2-.02, -.01, .50, .03, 2)
for x, y, t in ((1060, 486, 1.5), (1150, 700, 1.4), (1240, 700, 1.4), (1728, 218 if not G else 246, 1.5), (560, 268, 1.5), (660, 408, 1.5), (1792, 755, 1.4), (1686, 205, 1.3)):
    if hall.buffer(-.2).contains(Point(S((x, y))[0])) and cols.distance(Point(S((x, y))[0])) > .25: put(x, y, 0, lambda: fu.plant(k, t, 'charcoal', kind='broad' if x % 2 else 'palm', r=.16))
if OPENP: fitout()
if G:       # the way in from the front road: arcade, steps, forecourt
    exec(open(HERE+'/front.py').read())
# ---------- light from the rest of the building
ctx = Kit(M); me = k; k = ctx; over = OUTP.difference(AV.union(AT)).difference(OPEN_ if OPENP else Polygon()); prism('ceil', over, H+.38, H+.5, bottom=True); prism('plaster', over, H+.5, 18 if KEY in ('1', '2') else 30); LOW or prism('plaster', OUTP.difference(deep.union(ZS).buffer(.1)), -11, -.56); k = me
Q = lambda x, y: [round(float(v), 3) for v in S((x, y))[0]]; RM = []
for id, name, dims, c, l in STOPS if G or OPENP else (('atrium', 'Atrium Gallery', 'Open to the sky', (932, 582), (1300, 570)), ('lift', 'Capsule Lift', 'Glass lifts at two corners', (905, 528), (1000, 494)), ('north', 'North Passage', "8'-0\" wide", (1440, 155), (1000, 168)), ('stair', 'Stair Hall', "19'-4\" × 24'-10\"", (1740, 190), (1815, 120)), ('east', 'East Passage', "8'-0\" wide", (1695, 240), (1697, 640)), ('south', 'South Passage', "7'-0\" wide", (1700, 1004), (1200, 1004)), ('lifts', 'South Lift Lobby', "8'-0\" wide", (690, 860), (590, 880)), ('west', 'West Passage', "8'-0\" wide", (320, 800), (520, 480)), ('liftw', 'West Lift Lobby', 'By the washrooms', (765, 215), (745, 320))):
    c, l = Q(*c), Q(*l); RM.append(dict(id=id, name=name, dims=dims, at=[c[0], -c[1]], cam=[c[0], 1.5, -c[1]], look=[l[0], 1.2, -l[1]], fov=70))
b = OUTP.bounds; gatesu = unary_union(gates); free, x0, y0, C, nx, ny = grid(k.parts, [], None, lim=b); import cv2 as _cv
msk = np.zeros(free.shape, np.uint8); zone_ = unary_union([hall.buffer(.01), gatesu, *[SHOP[n].buffer(-.02) for n in SHOP]]).difference(unary_union([walls.buffer(.15), HOLE.buffer(.2), ZS])).difference(fronts.buffer(.1).difference(gatesu.buffer(.02)))
for p in polys(zone_):
    m1 = np.zeros_like(msk); R_ = [np.round((np.array(r.coords)-(x0, y0))/C*16-8).astype(np.int32) for r in (p.exterior, *p.interiors)]; _cv.fillPoly(m1, R_, 1, shift=4); msk |= m1
free &= msk > 0; free = reachable(free, x0, y0, C, Q(925, 600 if OPENP else 560))
Y_, X_ = np.nonzero(free); import shapely as _sh; PT = np.c_[x0+(X_+.5)*C, y0+(Y_+.5)*C]; ar = {n: round(float(_sh.contains_xy(g, PT[:, 0], PT[:, 1]).sum())*C*C, 1) for n, g in SHOP.items()}; print('shops with little room to walk', {n: v for n, v in ar.items() if v < 2.5}, 'doors', len(doors))
ih = hall.union(allshop)
from shapely.prepared import prep; FXP = prep(unary_union(FX)); ihp = prep(ih.buffer(.03)); OUP = prep(OUTP)
def OUT_(c, n):
    if c[2] < -.4: return .45
    if .03 < c[2] < 2.34 and FXP.contains(Point(c[0]+n[0]*-.02, c[1]-n[1]*.02)): return .5          # shelves and goods
    return 1.0 if ihp.contains(Point(c[0]+n[0]*.05, c[1]+n[1]*.05)) else .3 if not OUP.contains(Point(c[0]+n[0]*.3, c[1]+n[1]*.3)) else .6
bb = OUTP.bounds; meta = dict(id='w'+KEY, title={'2': 'Food court and leisure', 'lg': 'Halls and atrium'}.get(KEY, 'Shops and passages'), area=0, W=bb[2], D=bb[3], H=H, bal=0, rooms=RM, pos=[0, 0], rot=0, shops=0 if OPENP else 1, doors=sorted(doors, key=lambda d: d['n']))
finish('w'+KEY, meta, free, x0, y0, C)
if '--dry' in sys.argv:          # a plan to check by eye
    z_ = 30; x1_, y1_ = b[2], b[3]; im = np.full((int((b[3]-b[1])*z_)+60, int((b[2]-b[0])*z_)+60, 3), 255, np.uint8); px_ = lambda q: np.round(np.c_[(np.array(q)[:, 0]-b[0])*z_+30, (b[3]-np.array(q)[:, 1])*z_+30]).astype(np.int32)
    def dr(g, c):
        for p in polys(g): _cv.fillPoly(im, [px_(p.exterior.coords)]+[px_(i.coords) for i in p.interiors], c)
    dr(hall, (235, 235, 225)); dr(HOLE, (250, 215, 180)); [dr(g, (190, 228, 250)) for g in SHOP.values()]; dr(ZS, (230, 190, 160))
    fy, fx = np.nonzero(free); q = px_(np.c_[x0+(fx+.5)*C, y0+(fy+.5)*C]); im[q[:, 1], q[:, 0]] = (90, 170, 90)
    for mat, v, faces, _ in k.parts:
        if v[:, 2].max() < .3 or v[:, 2].min() > 1.5 or v[:, 2].max() < 0 or mat.startswith(('ceil', 'leaf')): continue
        for f in faces:
            p = v[list(f)]
            if p[:, 2].min() > -.1 and .1 < p[:, 2].max() and p[:, 2].min() < 1.6: _cv.polylines(im, [px_(p[:, :2])], True, (60, 60, 60) if mat != 'glasst' else (200, 120, 0), 1)
    for d in doors: q = px_([(d['at'][0], -d['at'][1])])[0]; _cv.putText(im, str(d['n']), (int(q[0])-8, int(q[1])+4), 0, .5, (0, 0, 220), 1)
    _cv.imwrite(f'{WORK}/plan_{KEY}.png', im)
if '--count' in sys.argv:
    from collections import Counter
    c_ = Counter(); [c_.update({p[0]: len(p[2])}) for p in k.parts]; print(sum(c_.values()), c_.most_common(25))
