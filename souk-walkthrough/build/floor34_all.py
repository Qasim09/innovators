# the whole storey; runs inside floor34.py. Every face of an apartment carries its number, so the viewer can swap in the detailed one
S = lambda *a: np.array(W2(PX(*a))); HALL = rooms[D['hall']]['g']; YARD = rooms[D['yard']]['g']; tag = lambda u: tagger.__setitem__(0, u)
EVENT = TERRS = None
if NOTE.get('event'): exec(open(HERE+'/event.py').read()); EVENT = Polygon(S((601.5, 170), (670, 70), (1148, 8), (1716, 8), (1716, 400), (1396, 400), (1396, 391), (790, 391), (790, 257), (718, 257), (718, 170))).buffer(0); TERRS = {n: terr_shape(n)[:2] for n in NOTE['terr']}
inside = lambda g: g.difference(EVENT) if EVENT else g          # under the roof, not on the event terrace
OP = []; seen_ = set(); vw = lambda p: np.stack([np.asarray(p)[..., 0]-5, 45.6-np.asarray(p)[..., 1]], -1)
for u in L34.values():
    for o in u['open']: OP.append((u['n'], o)); seen_.add(tuple(np.mean(o['p'], 0)))
for o in D['open']:
    q = dict(o, p=np.round(vw(o['p']), 4).tolist(), bal=False)
    if min(math.dist(np.mean(q['p'], 0), m) for m in seen_) > .3: OP.append((0, q))
# ---------- stairs: each a path of flights and landings, climbing one way and going down the other
def quad(a, b): return [S(a)[0], S(b)[0]]
def flight(a, b, c, d, n):       # from edge a-b to edge c-d
    a, b, c, d = (S(q)[0] for q in (a, b, c, d)); return [np.array([a+(c-a)*i/n, b+(d-b)*i/n, b+(d-b)*(i+1)/n, a+(c-a)*(i+1)/n]) for i in range(n)]
land = lambda *p: [S(*p)]
STAIR = dict(
  A=(flight((671, 262), (709, 262), (671, 212), (709, 212), 6)+land((671, 212), (709, 212), (709, 166), (671, 166))+flight((671, 212), (671, 166), (636, 210), (606, 166), 4)+flight((636, 210), (606, 166), (598, 262), (560, 237), 9), [(560, 237), (598, 262), (709, 262), (709, 160), (596, 160)]),
  B=(flight((543, 893), (584, 893), (543, 968), (584, 968), 8)+land((543, 968), (584, 968), (584, 1012), (543, 1012))+flight((584, 968), (584, 1012), (668, 968), (668, 1012), 8)+land((668, 968), (709, 968), (709, 1012), (668, 1012))+flight((668, 968), (709, 968), (668, 893), (709, 893), 8), [(541, 893), (711, 893), (711, 1014), (541, 1014)]),
  C=(flight((1721, 153), (1762, 153), (1721, 78), (1762, 78), 8)+land((1721, 78), (1762, 78), (1762, 28), (1721, 28))+flight((1762, 78), (1762, 28), (1841, 78), (1841, 28), 8)+land((1841, 78), (1900, 78), (1900, 28), (1841, 28))+flight((1841, 78), (1900, 78), (1841, 153), (1890, 153), 8), [(1719, 153), (1900, 153), (1900, 26), (1719, 26)]))
zones = []
for key, (path, out) in STAIR.items():
    z = HALL.intersection(Polygon(S(*out)).buffer(0)); z = max(polys(z), key=lambda p: p.area); zones.append(z); r = 3.5/(len(path)+1)
    for sq, sg in ((path, 1), (path[::-1], -1)):
        for i, q in enumerate(sq):
            t = sg*(i+1)*r; g = Polygon(q).buffer(0).intersection(z)
            if t < 3.15: prism('marble' if len(sq) else 'tile', g, t-r-.10 if sg > 0 else t-.16, t, bottom=True)
    prism('wall', z.buffer(.06, join_style=2).difference(z), -3.5, -.02, False); prism('tile', z, -3.6, -3.5, sides=False); prism('plaster', z.buffer(.05, join_style=2).difference(z), H, 3.2, False); prism('ceil', z, 3.2, 3.21, sides=False, bottom=True)
ZS = unary_union(zones); hall = HALL.difference(ZS.buffer(.004)); hall = max(polys(hall), key=lambda p: p.area)
# ---------- shell
slab = Polygon(shape([W2(np.array(r)) for r in json.load(open(HERE+'/slab34.json'))[:1]]).exterior); body = slab.union(walls.buffer(.02)); body = Polygon(max(polys(body), key=lambda p: p.area).exterior).difference(YARD.buffer(.02))
if TERRS: body = unary_union([body, EVENT.buffer(.06).difference(YARD.buffer(.02)), *[t[0].buffer(.08) for t in TERRS.values()]]); body = max(polys(body), key=lambda p: p.area)
prism('wall', walls.difference(cols.buffer(.001)), 0, H, 'cap'); prism('wall', cols, 0, H, 'cap'); prism('white', body.difference(unary_union([t[1].buffer(.015) for t in TERRS.values()])) if TERRS else body, -.34, -.06 if TERRS else -.03, False)
shellring = body.difference(body.buffer(-.13, join_style=2)).difference(ZS.buffer(.06)); prism('ceil2', shellring, H+.02, 3.25, bottom=True)      # closes the gap up to the storey above
SH = [(0, 734, 767, 328, 1), (1, 610, 643, 893, 1), (2, 1785, 1818, 156, -1)]
for i, x0_, x1_, y_, s in SH:
    prism('accent', shafts[i], 0, H, 'cap'); a, b = S((x0_, y_))[0], S((x1_, y_))[0]
    with k.push((a[0]+b[0])/2, a[1], 0, 0 if s < 0 else 180):       # doors face local -y
        w = abs(b[0]-a[0])/2; k.box('brass', -w-.09, -.045, 0, w+.09, 0, 2.24); k.box('steel', -w, -.06, .01, -.004, -.01, 2.14); k.box('steel', .004, -.06, .01, w, -.01, 2.14); k.box('cove', -.16, -.05, 2.33, .16, -.02, 2.36); k.box('tv', w+.2, -.02, 1.02, w+.28, 0, 1.2); k.box('marble', -w-.5, -.02, 0, -w-.09, 0, H-.17); k.box('marble', w+.3, -.02, 0, w+.5, 0, H-.17)
for i, r in rooms.items():
    g = r['g']
    if r['type'] == 'duct': prism('cap', g.buffer(.02), H-.3, H-.29, sides=False); continue
    if r['type'] in ('hall', 'yard'): continue
    tag(r['unit']); prism(FL[r['type']], g, -.05, 0, sides=False)
    e = sorted(np.ptp(np.array(g.exterior.coords), 0)); n = 2 if r['type'] in ('bed', 'lounge') else 1; c = g.representative_point() if n == 1 else None
    if n == 1: lamp(c.x, c.y, H-.004, 30)
    else:
        b = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; m = b.mean(0)
        for fx in (-.27, .27):
            for fy in (-.27, .27):
                p = m+(b[1]-b[0])*fx+(b[2]-b[1])*fy
                if g.contains(Point(p)): lamp(p[0], p[1], H-.004, 34)
tag(0); core = inset(inside(hall), .38); prism('paving', inside(hall).difference(core), -.05, 0, sides=False); prism('brass', core.difference(inset(inside(hall), .41)), -.05, .001, sides=False); prism('tile', inset(inside(hall), .41), -.05, 0, sides=False)
[ceiling(dict(g=p, type='hall'), 'Passage') for p in polys(inside(hall)) if p.area > 1]; prism('ceil', inside(Polygon(body.exterior).difference(YARD).difference(ZS)), H, H+.03, False, bottom=True, sides=False)
near = unary_union([strip([turn(p) for p in o['p']], o['t']+.3).buffer(.05) for u, o in OP if o['k'] in ('entry', 'glaze', 'rail', 'door')]+[s.buffer(.1) for s in shafts]+[ZS.buffer(.02)]); prism('walnutd', hall.boundary.buffer(.014).intersection(hall).difference(near), 0, .11)
doors = []
for u, o in OP:
    tag(u); st = strip([turn(p) for p in o['p']], max(o['t'], .125)+.006)
    if o['k'] in ('door', 'open', 'entry') or o['bal']: prism('floor' if u else 'tile', st, -.05, 0, sides=False)
    elif o['k'] in ('glaze', 'rail'): prism('tile', st, -.05, 0, sides=False)
    opening(o, u)
    if o['k'] == 'entry' and u:
        tag(0); a, b, L, rz = frame(o); m = (a+b)/2; n = np.array([-(b-a)[1], (b-a)[0]])/L; s = 1 if HALL.buffer(.02).contains(Point(m+n*.35)) else -1; h = o['s'][0]; t = o['t']/2; U2 = (b-a)/L
        side_w = [walls.buffer(.02).contains(Point(a-U2*(.12+.1*j))) for j in range(4)], [walls.buffer(.02).contains(Point(b+U2*(.12+.1*j))) for j in range(4)]; at_ = -.30 if (h == 1 and all(side_w[0])) or not all(side_w[1]) else L+.30
        with k.push(a[0], a[1], 0, rz): k.box('brass', at_-.115, s*t, 1.43, at_+.115, s*(t+.014), 1.72); k.box('brass', L/2-.26, s*t, 2.27, L/2+.26, s*(t+.07), 2.30); k.box('cove', L/2-.24, s*(t+.01), 2.262, L/2+.24, s*(t+.055), 2.27)
        p = a+U2*at_+n*s*(t+.018); doors.append(dict(n=u, at=[round(float(m[0]), 3), round(float(-m[1]), 3)], out=[round(float(n[0]*s), 4), round(float(-n[1]*s), 4)], plate=[round(float(p[0]), 3), 1.575, round(float(-p[1]), 3)], w=round(L, 3)))
for u in L34.values():
    tag(u['n']); balcony(u); terrace(u['n']) if TERRS else None
    for j, r in enumerate(u['rooms']): furnish(r, u['n'], j)
tag(0)
if EVENT: event()
ring = [np.array(r.coords) for r in (hall.exterior, *hall.interiors)]; v = 0       # a picture wherever a wall runs free for a while
busy = [Point(turn(np.mean(o['p'], 0))) for u, o in OP if o['k'] in ('entry', 'glaze', 'rail', 'door')]+[s.centroid for s in shafts]
for r in ring:
    for a, b in zip(r, r[1:]):
        L = math.dist(a, b); u = (b-a)/max(L, 1e-6)
        for j in range(int(L/4.6)):
            p = a+u*(L*(j+.5)/int(L/4.6)); n = np.array([-u[1], u[0]]); n = n if hall.contains(Point(p+n*.2)) else -n
            if min(q.distance(Point(p)) for q in busy) < 1.5 or ZS.distance(Point(p)) < .8: continue
            with k.push(p[0], p[1], 1.55, math.degrees(math.atan2(n[1], n[0]))+90): fu.art(k, .8, 1.05, v % 3); v += 1
print('pictures', v)
STD = not EVENT
def put(x, y, rz, fn): p = S((x, y))[0]; k.push(p[0], p[1], 0, rz); fn(); k.stack.pop()
def bench(w=1.6): k.box('walnut', -w/2, -.42, .36, w/2, 0, .43, .01, 1); [k.box('brass', s*(w/2-.18)-.02, -.38, 0, s*(w/2-.18)+.02, -.04, .36) for s in (-1, 1)]; k.box('green', -w/2+.02, -.41, .43, w/2-.02, -.01, .50, .03, 2)
put(697, 430 if STD else 560, -90, bench); put(757, 788, 180, bench); put(560, 306, 145, lambda: fu.armchair(k)); put(588, 318, 165, lambda: fu.armchair(k, 'rust'))
for x, y, t in ((722, 790, 1.5), (1862, 232, 1.7), (1596, 255, 1.6), (535, 272, 1.5)) if STD else ((722, 790, 1.5), (1862, 232, 1.7), (1415, 420, 1.5), (535, 272, 1.5)):
    put(x, y, 0, lambda: fu.plant(k, t, 'charcoal', kind='broad' if x % 2 else 'palm', r=.17))
ctx = Kit(M); me = k; k = ctx; allbal = unary_union([LineString([tuple(q) for q in turn(np.array(l))]).buffer(BD, join_style=2) for u in L34.values() for l in u['bal']]); over = body.union(allbal)
prism('ceil', over, H+.52, H+.66, bottom=True); prism('ceil', over.difference(body), H+.36, H+.52, bottom=True); prism('plaster', body, H+.66, 18 if STD else H+1.9); prism('plaster', body.difference(ZS.buffer(.1)), -11, -.56); prism('floor', YARD, -11.1, -11, sides=False); k = me
Q = lambda x, y: [round(float(v), 3) for v in S((x, y))[0]]
RM = []
for id, name, dims, c, l in (('event', 'Event Terrace', 'Canopied terrace, 5,517 sq ft', (810, 205), (1180, 205)), ('event2', 'Event Terrace, Stage', 'Canopied terrace, 5,517 sq ft', (1440, 290), (1625, 190)), ('court', 'Courtyard Gallery', "Open courtyard, 81' × 44'", (672, 436), (860, 452)), ('reception', 'Reception', 'By the east glazing', (1640, 425), (1800, 345)), ('stair', 'Stair Hall', "19'-4\" × 24'-10\"", (1735, 290), (1815, 130)), ('liftw', 'West Lift Lobby', 'By the event terrace', (690, 300), (755, 325)), ('east', 'East Passage', "8'-0\" wide", (1434, 440), (1430, 790)), ('south', 'South Passage', "8'-0\" wide", (1400, 798), (700, 798)), ('lifts', 'South Lift Lobby', "8'-0\" wide", (690, 830), (612, 905)), ('west', 'West Passage', "8'-0\" wide", (684, 770), (684, 430))) if EVENT else (('liftw', 'West Lift Lobby', "8'-0\" wide", (757, 222), (749, 332)), ('court', 'Courtyard Gallery', "Open courtyard, 81' × 44'", (672, 436), (860, 452)), ('north', 'North Passage', "8'-0\" wide", (770, 208), (1250, 216)), ('stair', 'Stair Hall', "19'-4\" × 24'-10\"", (1722, 232), (1815, 130)), ('east', 'East Passage', "8'-0\" wide", (1630, 262), (1618, 640)), ('south', 'South Passage', "8'-0\" wide", (1560, 950), (1000, 938)), ('lifts', 'South Lift Lobby', "8'-0\" wide", (735, 850), (612, 905)), ('west', 'West Passage', "8'-0\" wide", (345, 858), (560, 560))):
    c, l = Q(*c), Q(*l); RM.append(dict(id=id, name=name, dims=dims, at=[c[0], -c[1]], cam=[c[0], 1.5, -c[1]], look=[l[0], 1.15 if id == 'court' else 1.32, -l[1]], fov=68))
b = HALL.bounds; free, x0, y0, C, nx, ny = grid(k.parts, [], None, lim=b); import cv2 as _cv
msk = np.zeros(free.shape, np.uint8)
for p in polys(hall.buffer(-.16)):
    _cv.fillPoly(msk, [np.round((np.array(r.coords)-(x0, y0))/C*16-8).astype(np.int32) for r in (p.exterior, *p.interiors)], 1, shift=4)
free &= msk > 0; free = reachable(free, x0, y0, C, Q(1100, 212) if STD else Q(684, 600))
def OUT_(c, n):
    if c[2] < -.4: return .4
    if HALL.buffer(.03).contains(Point(c[0]+n[0]*.05, c[1]+n[1]*.05)): return 1.9       # visitors walk here; the rest is seen from above
    return .3 if abs(n[2]) < .5 and not body.contains(Point(c[0]+n[0]*.1, c[1]+n[1]*.1)) else 1
bb = body.bounds; meta = dict(id='w'+KEY, title='Passages and courtyard', area=0, W=bb[2], D=bb[3], H=H, bal=0, rooms=RM, pos=[0, 0], rot=0, doors=sorted({d['n']: d for d in doors}.values(), key=lambda d: d['n']))
finish('w'+KEY, meta, free, x0, y0, C)
