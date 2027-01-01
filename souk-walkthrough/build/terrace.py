# private terraces of the penthouses: deck, lawn, pool, loungers, glass parapet. Runs inside floor34.py when the floor's notes hold 'terr'
TP = lambda q: Polygon(W2(PX(*q))).buffer(0)
def terr_shape(n):          # (the terrace, its pool, loungers, ducts) cut free of everything that is built
    Z = NOTE['terr'][n]; duct = [TP(d) for d in Z['duct']]; op = [strip([turn(p) for p in o['p']], max(o['t'], .125)+.02) for o in L34[n]['open']]
    blk = unary_union([walls, cols, *[r['g'] for r in rooms.values()], *duct, *op]).buffer(.03, join_style=2).buffer(-.026, join_style=2); T = TP(Z['p']).difference(blk).buffer(-.08, join_style=2).buffer(.08, join_style=2); T = max(polys(T), key=lambda p: p.area)
    W = TP(Z['pool']).buffer(.3).buffer(-.6).buffer(.3).intersection(T.buffer(-.08)); W = max(polys(W), key=lambda p: p.area); beds = [(*W2(PX((x, y)))[0], a) for x, y, a in Z['sun']]
    return T, W, beds, duct, blk
def sunbed(k, lite=False):
    k.box('walnut', -.33, -.95, .18, .33, .95, .25, .01, 1)
    for x in (-.28, .28):
        for y in (-.85, .85): k.box('walnut', x-.03, y-.03, 0, x+.03, y+.03, .2)
    k.box('linen', -.31, -.93, .25, .31, .35, .34, .03, 2)
    with k.push(0, .34, .25, rx=32): k.box('linen', -.31, 0, 0, .31, .68, .09, .03, 2)
    if not lite:
        with k.push(0, .62, .47, rx=32): k.box('olive', -.24, 0, 0, .24, .26, .08, .03, 2)
def terrace(n):
    T, W, beds, duct, blk = terr_shape(n); rnd = random.Random(n); foot = [affinity.translate(affinity.rotate(Polygon([(-.35, -1), (.35, -1), (.35, 1), (-.35, 1)]), a-ANG, origin=(0, 0)), x, y) for x, y, a in beds]; beds_ = unary_union(foot)
    doors_ = unary_union([Point(np.mean([turn(p) for p in o['p']], 0)).buffer(1.25) for o in L34[n]['open'] if o['bal']]+[Point(0, 0).buffer(.001)])
    cop = W.buffer(.30, join_style=1).difference(W).intersection(T); lawn = T.buffer(-.75, join_style=2).difference(unary_union([W.buffer(1.15), beds_.buffer(.55), doors_])).buffer(-.55, join_style=2).buffer(.55, join_style=2); lawn = unary_union([p for p in polys(lawn) if p.area > 2.5])
    prism('deck', T.difference(unary_union([W, cop, lawn])), -.05, 0, sides=False); prism('marble', cop, -.06, .03); prism('grass', lawn, -.05, .025)
    prism('tiled', W.buffer(.015).difference(W), -.5, 0); prism('pool', W, -.2, -.10, sides=False); prism('cove', W.difference(W.buffer(-.025)), -.055, -.045, sides=False)
    for d in duct: prism('plaster', d.difference(walls), 0, H, 'cap')
    run = T.exterior.difference(blk.buffer(.10))
    runs = [r for r in ([run] if run.geom_type == 'LineString' else list(run.geoms)) if r.length > .25]
    from shapely.ops import linemerge
    m_ = linemerge(runs) if len(runs) > 1 else runs[0]; runs = [m_] if m_.geom_type == 'LineString' else list(m_.geoms); par = unary_union(runs)
    for r in runs: prism('white', r.buffer(.055, cap_style=2, join_style=2), -.28, .12); prism('glasst', r.buffer(.006, cap_style=2, join_style=2), .12, 1.05, False); prism('blackm', r.buffer(.022, cap_style=2, join_style=2), 1.05, 1.09, bottom=True)
    busy = unary_union([W.buffer(.35), beds_.buffer(.25), doors_, cols.buffer(.05)]); segs = sorted([(math.dist(a, b), np.array(a), np.array(b)) for r in runs for a, b in zip(r.simplify(.05).coords, list(r.simplify(.05).coords)[1:])], key=lambda s: -s[0]); pots = []
    for L, a, b in segs:            # planting along the edge
        u = (b-a)/max(L, .01); nn = np.array([-u[1], u[0]]); nn = nn if T.contains(Point((a+b)/2+nn*.3)) else -nn
        for j in range(int(L/2.1)):
            c = a+u*(L*(j+.5)/int(L/2.1))+nn*.30; f = LineString([c-u*.8, c+u*.8]).buffer(.18, cap_style=2)
            if not T.buffer(-.02).contains(f) or busy.intersects(f): continue
            pots.append(f)
            with k.push(c[0], c[1], 0, math.degrees(math.atan2(u[1], u[0]))): k.box('white', -.8, -.16, 0, .8, .16, .36) if ALL else None; fu.planter(k, 1.6, .32, .36, 22 if ALL else 60)
    for (x, y, a) in beds:
        if T.buffer(.05).contains(Point(x, y)):
            with k.push(x, y, 0, a-ANG+180): sunbed(k, ALL)
    free_ = T.difference(unary_union([busy, par.buffer(.3), *[p.buffer(.1) for p in pots]])).buffer(-.05); c = None
    if not free_.is_empty:          # a sofa corner where the terrace is widest, turned to the water
        b = free_.bounds; rr = np.random.RandomState(n); Q = [q for q in rr.uniform(b[:2], b[2:], (900, 2)) if free_.contains(Point(q))]; bd = free_.boundary; c = max(Q, key=lambda q: bd.distance(Point(q))-.04*W.distance(Point(q)), default=None)
        if c is not None and bd.distance(Point(c)) > 1.15:
            w = np.array(W.centroid.coords[0])-c; rz = round(math.degrees(math.atan2(w[1], w[0]))/90)*90+90
            with k.push(c[0], c[1], .027, rz):
                if ALL: k.box('linen', -.9, .2, 0, .9, 1.0, .42, .03, 1); k.box('linen', -.9, .8, .4, .9, 1.0, .75, .03, 1); k.cyl('walnut', 0, -.45, 0, .36, .36)
                else:
                    with k.push(0, 1.05, 0): fu.sofa(k, 1.9, .9, 0, 'linen')
                    with k.push(0, -.35, 0): fu.coffee(k, .36, .34)
                    with k.push(1.05, -.55, 0, -70, sc=.95): fu.lounge_chair(k)
    for q in [Point(p) for p in T.buffer(-.38, join_style=2).simplify(.3).exterior.coords[:-1]][::2]:
        if busy.distance(q) < .25 or any(p.distance(q) < .35 for p in pots) or (c is not None and math.dist(c, q.coords[0]) < 1.5): continue
        with k.push(q.x, q.y): fu.plant(k, 1.5, 'charcoal', kind='palm' if rnd.random() < .5 else 'broad', r=.18)
        pots.append(q.buffer(.5))
    G = T.buffer(-.55); b = T.bounds
    for x in np.arange(b[0]+1, b[2], 2.5):
        for y in np.arange(b[1]+1, b[3], 2.5):
            if G.contains(Point(x, y)): lamp(x, y, H-.002, 22)
    if not ALL:
        prism('ceil', T.buffer(.06).difference(walls), H, H+.05, 'cap2' if 'cap2' in M else None, bottom=True)
        near_ = T.buffer(.35).difference(unary_union([r['g'] for r in rooms.values() if r['unit'] == n]+[zone])); prism('wall', walls.intersection(near_).difference(cols), 0, H, 'cap'); prism('wall', cols.intersection(near_), 0, H, 'cap')
    return T, W
