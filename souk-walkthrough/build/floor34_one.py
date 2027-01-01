# one apartment in full detail; runs inside floor34.py
U = L34[N]; cells = [r['cell'] for r in U['rooms']]; home = unary_union([rooms[c]['g'] for c in cells]); doors = [strip([turn(p) for p in o['p']], max(o['t'], .125)+.006) for o in U['open']]; zone = unary_union([home, *doors]).buffer(.19, join_style=2)
mywalls = walls.intersection(zone); mycols = cols.intersection(zone); prism('wall', mywalls.difference(mycols), 0, H, 'cap'); prism('wall', mycols, 0, H, 'cap')
for r in U['rooms']:
    g = rooms[r['cell']]['g']; prism(FL[r['type']], g, -.05, 0, sides=False); ceiling(rooms[r['cell']], r['name'])
    if r['type'] != 'bath': skirt(g, unary_union([s.buffer(.06) for s in doors]))
for o, s in zip(U['open'], doors):
    if o['k'] in ('door', 'open') or o['bal']: prism('floor' if 'bath' not in [rooms[i]['type'] for i in o['r'] if i in rooms] else 'tile', s, -.05, 0, sides=False)
    opening(o, N)
prism('ceil', zone, H, H+.05, 'cap2' if 'cap2' in M else None, bottom=True)
bal = balcony(U); TERR = terrace(N) if NOTE.get('terr') else None
for j, r in enumerate(U['rooms']): furnish(r, N, j)
# the rest of the building, so that light and shade are those of this place: not baked, not shipped
ctx = Kit(M); me = k
k = ctx; fj = json.load(open(OUT+'/build/slab34.json')); slab = shape([W2(np.array(r)) for r in fj]); allbal = unary_union([LineString([tuple(q) for q in turn(np.array(l))]).buffer(BD, join_style=2) for u in L34.values() for l in u['bal']]); body = slab.union(walls.buffer(.02))
yard = rooms[D['yard']]['g']; body = Polygon(max(polys(body), key=lambda p: p.area).exterior).difference(yard.buffer(.02)); over = body.union(allbal)
if TERR: allT = unary_union([terr_shape(n)[0].buffer(.1) for n in NOTE['terr']]); body = body.union(allT); over = over.union(allT)
prism('ceil', over.difference(zone.union(TERR[0]).buffer(.07) if TERR else zone.buffer(.01)), H+.36, H+.50, bottom=True); prism('ceil', over, H+.52, H+.66, bottom=True); prism('plaster', body, H+.66, H+1.9 if TERR else 18, bottom=False); prism('floor', over, -.55, -.35); prism('plaster', body, -11, -.56)
prism('plaster', walls.difference(unary_union([zone.buffer(.02), TERR[0].buffer(.4)]) if TERR else zone.buffer(.02)), 0, H+.36, False); prism('floor', rooms[D['hall']]['g'], -.3, -.01, sides=False); prism('floor', yard, -11.1, -11, sides=False)
k = me
T_ = lambda p: [round(float(v), 3) for v in turn(np.array(p))]
import re as _re
RM = []
for r in U['rooms']:
    c, l = T_(r['cam']), T_(r['look']); small = r['type'] in ('bath', 'kitchen', 'dress'); d = math.dist(c, l)
    RM.append(dict(id=r['id'], name=r['name'], dims=r['dims'], at=[T_(r['at'])[0], -T_(r['at'])[1]], cam=[c[0], 1.5, -c[1]], look=[l[0], 1.08 if d < 1.8 else 1.2, -l[1]], fov=78 if r['type'] == 'bath' else 74 if small else 66))
gates = [zone.intersection(b.buffer(.0)) for b in []]
for o in U['open']:
    if o['k'] == 'win' and o['bal'] and len(o['p']) == 2:
        a, b = np.array(turn(o['p'][0])), np.array(turn(o['p'][1])); m = max(2, round(math.dist(a, b)/.85)); m = m if math.dist(a, b)/m >= .7 or m > 2 else 1; q = a+(b-a)/m; gates.append(LineString([a+(q-a)*.06, a+(q-a)*.94]).buffer(.45, cap_style=2))
free, x0, y0, C, nx, ny = grid(k.parts, [g.difference(walls.buffer(.01)) for g in gates], None); ent = next(o for o in U['open'] if o['k'] == 'entry'); e = np.array(turn(np.mean(ent['p'], 0))); near = rooms[next(i for i in ent['r'] if i in cells)]['g'].representative_point()
inner = np.array(T_(next(r for r in U['rooms'] if r['cell'] in ent['r'])['cam'])); free = reachable(free, x0, y0, C, inner)
ok = unary_union([home.buffer(.02), *[d.buffer(.02) for d in doors], *bal, *([TERR[0].difference(TERR[1].buffer(.22))] if TERR else [])]); import cv2 as _cv
msk = np.zeros(free.shape, np.uint8)
for p in polys(ok): _cv.fillPoly(msk, [np.round((np.array(p.exterior.coords)-(x0, y0))/C*16-8).astype(np.int32)], 1, shift=4)
free &= msk > 0
for j, g in enumerate(bal):       # the balcony is a place to stand too
    c = g.minimum_rotated_rectangle; q = np.array(c.exterior.coords)[:4]; e0 = (q[1]-q[0]) if math.dist(q[0], q[1]) > math.dist(q[1], q[2]) else (q[2]-q[1]); L = math.hypot(*e0); e0 = e0/L; c = np.array(g.centroid.coords[0]); ins = [(-e0), e0]; yy, xx = np.nonzero(free); P = np.c_[x0+(xx+.5)*C, y0+(yy+.5)*C]; inb = np.array([g.contains(Point(p)) for p in P[::7]]); Q = P[::7][inb]
    if not len(Q): print('no way out to balcony', N, j); continue
    t = (Q-c)@e0; p = Q[t.argmin()]; far = c+e0*L*.5; outw = c-np.array(home.centroid.coords[0]); outw = outw/max(math.hypot(*outw), .1); lk = far+outw*1.1
    RM.append(dict(id='balcony'+(str(j+1) if j else ''), name='Balcony', dims="3'-0\" wide", at=[round(float(c[0]), 3), round(float(-c[1]), 3)], cam=[round(float(p[0]), 3), 1.5, round(float(-p[1]), 3)], look=[round(float(lk[0]), 3), 1.25, round(float(-lk[1]), 3)], fov=70)); break
if TERR:       # out on the terrace: across the pool, as far back as the eye can see it
    T_w, W_w = TERR; yy, xx = np.nonzero(free); Pq = np.c_[x0+(xx+.5)*C, y0+(yy+.5)*C][::23]; wc = np.array(W_w.centroid.coords[0]); hd = unary_union([walls, cols, *[Polygon(W2(PX(*q))).buffer(0) for q in NOTE['terr'][N]['duct']]]).buffer(.05); best = None
    for p in Pq:
        if not T_w.buffer(-.45).contains(Point(p)): continue
        L = math.dist(p, wc); see = 1-hd.intersects(LineString([p, wc])); v = 3*see-abs(L-6.5)*.35+min(hd.distance(Point(p)), 1.2)
        if best is None or v > best[0]: best = (v, p)
    if best is None: print('no way out to terrace', N)
    else:
        p = best[1]; c_ = T_w.centroid; RM.append(dict(id='balcony', name='Terrace', dims='Private terrace with pool', at=[round(c_.x, 3), round(-c_.y, 3)], cam=[round(float(p[0]), 3), 1.5, round(float(-p[1]), 3)], look=[round(float(wc[0]), 3), .55, round(float(-wc[1]), 3)], fov=72))
cen = np.array(home.centroid.coords[0])
def OUT_(c, n):
    p = Point(c[0]+n[0]*.04, c[1]+n[1]*.04); return .25 if abs(n[2]) < .5 and not zone.contains(p) and not (TERR and TERR[0].buffer(.02).contains(p)) else 1
w0 = ORG; wx = [w0[0]*math.cos(math.radians(ANG))-w0[1]*math.sin(math.radians(ANG)), w0[0]*math.sin(math.radians(ANG))+w0[1]*math.cos(math.radians(ANG))]
ed = e-np.array(near.coords[0])
meta = dict(id='a%s_%d' % (KEY, N), title='Apartment %d' % N, area=0, W=BOX[0], D=BOX[1], H=H, bal=0, rooms=RM, pos=[round(float(wx[0]), 4), round(float(-wx[1]), 4)], rot=round(math.radians(ANG), 6), entry=[round(float(e[0]), 3), round(float(-e[1]), 3)])
finish(meta['id'], meta, free, x0, y0, C)
