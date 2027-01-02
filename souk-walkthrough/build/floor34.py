"""3rd and 4th floor in full 3D, straight from the drawing (rooms34.json) and the furniture plan (layout34.json).
   python floor34.py 7 [size] [samples]      apartment 7 in detail  -> a34_7
   python floor34.py floor [size] [samples]  the whole storey: every wall, door and window, corridors, lifts, stairs, light furniture -> w34
   add --fl=67, --fl=5 or --fl=8 for another floor (a67_7, w67), --view for quick test pictures, --dry to check doors, balconies and cameras, --meta to refresh rooms and walking only"""
import sys, math, json, pickle, numpy as np, mapbox_earcut
from shapely.geometry import Polygon, LineString, Point, box as sbox, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
from lib import *
import furn as fu, walk
from sheets import KEY, FIX, FRAME; NOTE = FIX[KEY]
from sky import SUN
ARG = [a for a in sys.argv[1:] if a[0] != '-']; WHO = ARG[0]; ALL = WHO == 'floor'; N = 0 if ALL else int(WHO); SIZE = int(ARG[1]) if len(ARG) > 1 else (4096 if ALL else 1536); SPP = int(ARG[2]) if len(ARG) > 2 else 48
HERE = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(HERE+'/rooms%s.json' % KEY)); L34 = {u['n']: u for u in json.load(open(HERE+'/layout%s.json' % KEY))['units']}
for n_ in (6, 9, 13, 14, 19) if KEY == '34' else ():          # these mirrors stood level with the tiles or behind them: the vanity moves 3.5 cm into the room
    for i_ in next(r for r in L34[n_]['rooms'] if r['id'] == 'bath')['items']:
        if i_['t'] == 'vanity': a_ = math.radians(i_['rz']); i_['x'] += .035*math.sin(a_); i_['y'] -= .035*math.cos(a_)
def once(ops):         # the sheet sometimes draws one opening as two strips on top of each other: keep one
    out = []
    for o in ops:
        m = np.mean(o['p'], 0)
        if not any(q['k'] == o['k'] and math.dist(np.mean(q['p'], 0), m) < .3 for q in out): out.append(o)
    return out
for u_ in L34.values(): u_['open'] = once(u_['open'])
D['open'] = once(D['open'])
for n_, r_ in ((14, [64, 76]), (15, [65, 79])) if KEY == '34' else NOTE.get('hinge', ()):          # bedroom doors that opened across the bathroom doorway: hinged on the other side
    for o in L34[n_]['open']:
        if o['k'] == 'door' and sorted(o['r']) == r_: o['s'] = [1-o['s'][0], *o['s'][1:]]
for n_, r_ in NOTE.get('swing', ()):            # a door that stood open across the next doorway: opens the other way, from its other side
    for o in L34[n_]['open']:
        if o['k'] == 'door' and sorted(o['r']) == r_: o['s'] = [1-o['s'][0], -o['s'][1], *o['s'][2:]]
M = dict(wall=('#e6e0d6',0), accent=('#b7a48c',0), ceil=('#efe9df',0), cap=('#1d2a28',0), floor=('#b59a7c',0), deck=('#80604a',0), tile=('#cfc7ba',0), tiled=('#a89d8e',0), paving=('#b3a491',0), dark=('#2f2d2c',0),
  walnut=('#735540',0), walnutd=('#46352a',0), panel=('#cdbfae',0), plaster=('#ddd3c5',0), cream=('#d8cdbd',0), marble=('#e6dfd6',0), boucle=('#d9cfc0',0), linen=('#e9e3d8',0), taupe=('#8d7a68',0),
  olive=('#6b6a48',0), green=('#1f4438',0), rust=('#a3522b',0), grey=('#77706a',0), charcoal=('#34322f',0), sand=('#bfae93',0), rug=('#cbbfae',0), rugc=('#cbbfae',0), canvas=('#e8dfd0',0), curtain=('#efe8dc',0),
  blackm=('#1b1a19',0), brass=('#b98d4f',0), chrome=('#b9b9b9',0), steel=('#8f9091',0), tv=('#0c0c0d',0), sinkd=('#4c4c4c',0), mirror=('#c9cdcd',0), ceramic=('#efece6',0), white=('#ece7de',0), rattan=('#a87b4e',0),
  soil=('#2f241b',0), leaf=('#4a6b34',0), leafstem=('#5a6236',0), glassw=('#ffffff',0), glasst=('#ffffff',0),
  cove=('#ffe0bd',15), lampglow=('#ffcf96',26), spot=('#ffe6c4',30), cove_c=('#ffe0bd',14), ceil2=('#efe9df',0), brass_c=('#b98d4f',0), blackm_c=('#1b1a19',0), lampglow_c=('#ffcf96',26))
H = NOTE.get('H', 2.85); BD = .92; k = Kit(M); spots = []; tagger = [0]
# ---------- the drawing, in viewer metres (x, y = -z); an apartment is turned so its walls run with the axes
ANG = 0 if ALL else L34[N]['a']; ca, sa = math.cos(math.radians(-ANG)), math.sin(math.radians(-ANG)); ORG = np.zeros(2)
def turn(p): p = np.asarray(p, float); return np.stack([p[..., 0]*ca-p[..., 1]*sa, p[..., 0]*sa+p[..., 1]*ca], -1)-ORG
def W2(p): p = np.asarray(p, float); return turn(np.stack([p[..., 0]-5, 45.6-p[..., 1]], -1))
PX = lambda *a: [(x*3.881*FRAME[0]+FRAME[1], y*3.881*FRAME[0]+FRAME[2]) for x, y in a]
def polys(g): return [] if g.is_empty else [g] if g.geom_type == 'Polygon' else [q for s in getattr(g, 'geoms', []) for q in polys(s)]
def shape(r): return Polygon(r[0], r[1:]).buffer(0)
def plan():
    global walls, cols, shafts, rooms
    walls = unary_union([shape([W2(a) for a in w]) for w in D['walls']]); cols = unary_union([Polygon(W2(c)) for c in D['cols']]); shafts = [Polygon(W2(s)) for s in D['shafts']]; rooms = {r['id']: dict(r, g=shape([W2(a) for a in r['poly']])) for r in D['rooms']}
plan()
if KEY != '34':          # mirrors stand 3 cm clear of the tiles
    for u_ in L34.values():
        for r_ in u_['rooms']:
            for i_ in r_['items']:
                if i_['t'] == 'vanity': g_, p_ = rooms[r_['cell']]['g'], Point(turn([i_['x'], i_['y']])); s_ = .03-g_.exterior.distance(p_)*(1 if g_.contains(p_) else -1); a_ = math.radians(i_['rz']); i_['x'] += max(0, s_)*math.sin(a_); i_['y'] -= max(0, s_)*math.cos(a_)
MY = [r for r in D['rooms'] if r['unit'] == N] if not ALL else []
if KEY != '34' and not ALL and len(ARG) < 2: SIZE = 2048 if NOTE.get('terr') else int(np.clip(round(1536*math.sqrt(sum(rooms[r['id']]['g'].area for r in MY)/50)/64)*64, 960, 1536))          # smaller homes need a smaller light picture
if not ALL:
    a = unary_union([rooms[r['id']]['g'] for r in MY]+([Polygon(W2(PX(*NOTE['terr'][N]['p']))).buffer(0)] if NOTE.get('terr') else [])).buffer(1.25).bounds; ORG = np.array([a[0], a[1]]); plan(); BOX = (a[2]-a[0], a[3]-a[1])
H1, H2 = 2.12, 2.45
def prism(mat, g, z0, z1, top=None, bottom=False, sides=True, holes=True):
    for p in polys(g):
        if p.area < 1e-4: continue
        R = [np.array(r.coords)[:-1] for r in [p.exterior, *p.interiors]]; V = np.concatenate(R); ends = np.cumsum([len(r) for r in R]).astype(np.uint32); T = mapbox_earcut.triangulate_float64(V, ends).reshape(-1, 3)
        A = lambda z: np.c_[V, np.full(len(V), z)]; up = lambda t: t if (V[t[1]]-V[t[0]])[0]*(V[t[2]]-V[t[0]])[1]-(V[t[1]]-V[t[0]])[1]*(V[t[2]]-V[t[0]])[0] > 0 else t[::-1]; T = [up(t) for t in T]
        if top is not False: k.add(top or mat, A(z1), T)
        if bottom: k.add(mat, A(z0), [t[::-1] for t in T])
        if sides and z1 > z0:
            for r, hole in zip(R, [0]+[1]*(len(R)-1)):
                ar = sum(r[i][0]*r[(i+1) % len(r)][1]-r[(i+1) % len(r)][0]*r[i][1] for i in range(len(r)))
                if (ar < 0) != bool(hole): r = r[::-1]
                side(mat, r, z0, z1)
def side(mat, r, z0, z1):        # one upright face per wall run, so each can belong to the room it looks into
    n = len(r)
    for i in range(n):
        a, b = r[i], r[(i+1) % n]; L = math.hypot(*(b-a))
        if L < 1e-5: continue
        u = (b-a)/L; nn = np.array([u[1], -u[0]]); cuts = [0.]; own = [face(a+u*min(.06, L/2)+nn*.05, mat)]; m = max(1, int(L/.12)) if mat == 'wall' else 1
        for j in range(1, m+1):
            f = face(a+u*(L*(j-.5)/m if m > 1 else L/2)+nn*.05, mat)
            if f != own[-1] and f[1] >= 0: cuts.append(L*(j-1)/m); own.append(f)
        cuts.append(L)
        for c0, c1, (mt, tg) in zip(cuts, cuts[1:], own):
            if c1-c0 < 1e-4: continue
            p, q = a+u*c0, a+u*c1; tag = tagger[0]; tagger[0] = max(tg, 0) if ALL else 0; k.add(mt, [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], [(0, 1, 2, 3)]); tagger[0] = tag
GR = {}
def face(p, mat):
    if mat != 'wall': return mat, tagger[0]
    for i, r in rooms.items():
        b = GR.setdefault(i, r['g'].bounds)
        if b[0]-.1 < p[0] < b[2]+.1 and b[1]-.1 < p[1] < b[3]+.1 and r['g'].buffer(.02).contains(Point(p)): return ('tiled' if r['type'] == 'bath' else 'wall'), r['unit']
    return 'wall', -1
_add = k.add; TAG = []
def add(mat, v, f, smooth=False): _add(mat, v, f, smooth); TAG.append(tagger[0])
k.add = add
# ---------- openings
def frame(o): a, b = np.array(turn(o['p'][0])), np.array(turn(o['p'][-1])); L = math.hypot(*(b-a)); return a, b, L, math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
def strip(p, t): return LineString(p).buffer(t/2, cap_style=2, join_style=2)
def opening(o, unit):
    a, b, L, rz = frame(o); t = max(o['t'], .125)+.006; typ = [rooms[i]['type'] if i in rooms else 'out' for i in o['r']]; bath = 'bath' in typ; full = o.get('bal')
    if len(o['p']) > 2:          # the curved front: panes between posts
        q = [tuple(turn(p)) for p in o['p']]; prism('wall', strip(q, t), 0, .9); prism('wall', strip(q, t), H2, H, False); prism('blackm', strip(q, .07), .9, .94); prism('blackm', strip(q, .07), H2-.04, H2); prism('glasst', strip(q, .012), .94, H2-.04, False)
        for p in q: k.cyl('blackm', p[0], p[1], .9, H2, .03, seg=8)
        return
    st = strip([a, b], t); cross = rooms.get(o['r'][0], {}).get('g'); mid = (a+b)/2; n = np.array([-(b-a)[1], (b-a)[0]])/L       # n: local +y
    inn = 1 if any(rooms[i]['g'].buffer(.05).contains(Point(mid+n*(t/2+.15))) for i in o['r'] if i in rooms and rooms[i]['unit'] == unit) else -1
    if o['k'] == 'vent':
        prism('wall', st, 0, H, False)
        if bath or not ALL:
            with k.push(mid[0], mid[1], 0, rz):
                for s in (-1, 1): k.box('blackm', -.2, s*t/2-.006, 2.2, .2, s*t/2+.006, 2.42)
        return
    if o['k'] in ('door', 'entry', 'open', 'glaze', 'rail'):
        hi = {'door': H1, 'entry': H1}.get(o['k'], H2)
        if o['k'] != 'rail': prism('wall', st, hi, H, False, bottom=True)
        with k.push(a[0], a[1], 0, rz):
            if o['k'] in ('door', 'entry'):
                for u in (0, L): k.box('walnut', u-.03, -t/2-.012, 0, u+.03, t/2+.012, hi+.05)
                k.box('walnut', -.03, -t/2-.012, hi-.01, L+.03, t/2+.012, hi+.05); h, sd, _ = o['s'] or (0, 1, 1); sd = -sd          # side as read, turned to local +y
                deg = 0 if o['k'] == 'entry' else 88
                with k.push(0 if h == 0 else L, (sd*t/2 if deg else 0), 0, rz=(deg*sd if h == 0 else 180-deg*sd)):
                    k.box('walnut', .035, -.02, .01, L-.035, .02, hi-.01, 0 if ALL else .003, 1)
                    for s in (-1, 1): k.box('brass', L-.22, s*.05-.008, .99, L-.10, s*.05+.008, 1.01) if ALL else k.tube('brass', [(L-.10, 0, 1.0), (L-.10, s*.055, 1.0), (L-.21, s*.055, 1.0)], .009, 7)
                if o['k'] == 'entry': k.box('walnutd', 0, -t/2, -.02, L, t/2, .008)
            elif o['k'] == 'glaze':
                m = max(1, round(L/.9)); k.box('blackm', 0, -.03, 0, L, .03, .05); k.box('blackm', 0, -.03, H2-.05, L, .03, H2); k.box('glasst', 0, -.006, .05, L, .006, H2-.05)
                for i in range(m+1): k.box('blackm', max(0, L*i/m-.025), -.03, 0, min(L, L*i/m+.025), .03, H2)
            elif o['k'] == 'rail': k.box('marble', 0, -.07, 0, L, .07, .12); k.box('glasst', 0, -.008, .12, L, .008, 1.08); k.box('brass', 0, -.03, 1.08, L, .03, 1.12)
        return
    lo, hi = (0, H2) if full else (1.45, 2.3) if bath else (.9, 2.35)
    if lo: prism('wall', st, 0, lo, 'marble')
    prism('wall', st, hi, H, False, bottom=True)
    with k.push(a[0], a[1], 0, rz):
        m = max(1, round(L/.85)); m = max(m, 2) if full else m; w = .022
        k.box('blackm', 0, -.05, lo, L, .05, lo+.03); k.box('blackm', 0, -.05, hi-.05, L, .05, hi)
        for i in range(m+1):
            if full and i == 1 and m == 2 and L/m < .7: continue
            u = min(max(L*i/m, w), L-w); k.box('blackm', u-w, -.045, lo, u+w, .045, hi)
        gl = (L/m+w, L) if full else (0, L)       # one leaf stands slid open
        k.box('glasst', gl[0], -.006, lo+.03, gl[1], .006, hi-.05)
        if full: k.box('glasst', L/m, -inn*.03-.006, .03, min(L, 2*L/m), -inn*.03+.006, hi-.05); k.box('blackm', L/m+.0, -inn*.03-.012, .03, L/m+.05, -inn*.03+.012, hi-.05)
        if not ALL and not bath and 'kitchen' not in typ:
            cw = min(.55, L*.2); y = inn*(t/2+.11)
            for u in (cw/2+.0, L-cw/2-.0):
                with k.push(u, y, 0): fu.curtain(k, cw, H-.05)
            k.box('blackm', -.03, y-.02, H-.06, L+.03, y+.02, H-.04)
        elif ALL and not bath:
            for u in (.02, L-.30): k.box('curtain', u, inn*(t/2+.08)-.03, .02, u+.28, inn*(t/2+.08)+.03, H-.1)
def balcony(u):
    out = []
    for line in u['bal']:
        q = [tuple(p) for p in turn(np.array(line))]; ls = LineString(q); mine = unary_union([rooms[r['cell']]['g'] for r in u['rooms']]); best = None
        for s in (1, -1):
            g = ls.buffer(s*BD, single_sided=True, join_style=2); ar = g.intersection(mine).area
            if best is None or ar < best[0]: best = (ar, g, s)
        g = best[1].difference(walls.buffer(.005)).difference(mine); g = max(polys(g), key=lambda p: p.area); out.append(g)
        prism('deck', g, -.15, -.012, bottom=True); e = ls.parallel_offset(BD-.04, 'left' if best[2] > 0 else 'right', join_style=2); pts = list(e.coords); ends = [q[0], q[-1]]
        if math.hypot(pts[0][0]-q[0][0], pts[0][1]-q[0][1]) > math.hypot(pts[-1][0]-q[0][0], pts[-1][1]-q[0][1]): pts = pts[::-1]
        run = LineString([q[0], *pts, q[-1]]).difference(walls.buffer(.01)).difference(unary_union([v['g'] for v in rooms.values()]).difference(mine).buffer(-.02))
        for r in ([run] if run.geom_type == 'LineString' else list(run.geoms)):
            if r.length < .2: continue
            prism('white', r.buffer(.05, cap_style=2, join_style=2), -.28, .10); prism('glasst', r.buffer(.006, cap_style=2, join_style=2), .10, 1.05, False); prism('blackm', r.buffer(.022, cap_style=2, join_style=2), 1.05, 1.09, bottom=True)
        if not ALL:
            c = g.buffer(-.34).representative_point() if not g.buffer(-.34).is_empty else g.representative_point()
            lx = np.array(pts[0]), np.array(pts[1]); v = (lx[1]-lx[0]); l = math.hypot(*v); v = v/l
            for f in ((.5/l, 1-.5/l) if l > 2.5 else (.5/l,)):
                p = lx[0]+v*l*f; inw = np.array(ls.interpolate(ls.project(Point(p))).coords[0])-p; inw = inw/max(math.hypot(*inw), .01); p = p+inw*.24; b = g.bounds; k.clip = (b[0]+.06, b[2]-.06, b[1]+.06, b[3]-.06)
                with k.push(p[0], p[1], -.01): fu.plant(k, 1.15, 'charcoal', kind='broad' if f > .5 else 'palm', r=.14)
                k.clip = None
            p = lx[0]+v*l*.5; inw = np.array(ls.interpolate(ls.project(Point(p))).coords[0])-p; d = math.hypot(*inw); inw = inw/d
            if l > 3.4:       # one chair to sit in the evening sun, in front of a fixed pane
                q2 = [(f, min([Point(lx[0]+v*l*f+inw*(d-.1)).distance(LineString([turn(o['p'][0]), turn(o['p'][-1])])) for o in u['open'] if o['k'] == 'win' and o['bal']] or [0])) for f in np.linspace(1.3/l, 1-1.3/l, 15)]; f = max(q2, key=lambda t: t[1])[0]; p = lx[0]+v*l*f+inw*(d*.52)
                with k.push(p[0], p[1], -.01, math.degrees(math.atan2(-v[1], -v[0]))+90): 
                    with k.push(0, .36, 0, 0, sc=.92): fu.lounge_chair(k)
        cu = g.centroid; spots.append((cu.x, cu.y, H-.2, 12, 0))
    return out
# ---------- rooms: floors, ceilings with a lit edge, spots
if KEY in ('2', 'lg', 'b1', 'b2', 'r'): M.update(sky1=('#7fa7ad',0), bark=('#5a4636',0), leaf2=('#64803a',0), dark=('#2f2d2c',0), dark2=('#46423f',0), white2=('#d9d4ca',0), screen=('#22282a',0), rock=('#8f8678',0), epoxy=('#a3a39e',0), bay1=('#3c6f60',0), bay2=('#9a6a45',0), rust_c=('#a3522b',0), sun1=('#d9a441',0), grass=('#5b7038',0), pool=('#3d8f98',0), wood_c=('#b0906e',0), car1=('#16181b',0), car2=('#c9c9c6',0), car3=('#5b1f1d',0), carg=('#0b0e11',0), line=('#e6e2d6',0), road=('#4a4a4c',0))
if NOTE.get('terr'): M.update(grass=('#5b7038',0), pool=('#3d8f98',0), wood_c=('#b0906e',0)); exec(open(HERE+'/terrace.py').read())
def inset(g, d): return g.buffer(-d, join_style=2)
def ceiling(r, name):
    g = r['g']; big = r['type'] in ('bed', 'lounge', 'hall') and not inset(g, 1.0).is_empty; w = .42; drop = .17; z = H-drop
    if big:
        core = inset(g, w); ring = g.difference(core); prism('ceil2', ring, z, z+.05, bottom=True, sides=False); lip = inset(g, w-.02).difference(core); prism('ceil2', lip, z, z+.075, sides=True)
        prism('cove_c', inset(g, w-.11).difference(inset(g, w-.09)), z+.052, z+.062, sides=False); line = inset(g, .22); step = 2.3
        for p in polys(line):
            for e in [p.exterior, *p.interiors]:
                if e.length < 2: continue
                n = max(3, round(e.length/(step if r['type'] != 'hall' else 3.2)))
                for i in range(n): q = e.interpolate((i+.5)/n, normalized=True); lamp(q.x, q.y, z, 24 if r['type'] != 'hall' else 34)
    else:
        b = g.minimum_rotated_rectangle.exterior.coords; e = sorted([(math.dist(b[i], b[i+1]), i) for i in range(2)])[-1]; n = max(1, round(e[0]/1.5)); i = e[1]; m0 = (np.array(b[i])+np.array(b[(i+3) % 4]))/2; m1 = (np.array(b[i+1])+np.array(b[i+2]))/2
        for j in range(n):
            p = m0+(m1-m0)*(j+.5)/n
            if g.buffer(-.1).contains(Point(p)): lamp(p[0], p[1], H-.002, 48 if r['type'] == 'dress' else 27)
def lamp(x, y, z, e):
    s = 20 if not ALL else 8; k.lathe('ceil2', [(.052, z-.004), (.040, z-.001)], s, x, y, 0); k.lathe('spot', [(.040, z-.002), (0, z-.002)], s, x, y, 0, False); spots.append((x, y, z-.03, e, 1))
FL = dict(bed='floor', lounge='floor', kitchen='tile', dress='floor', bath='tile', nook='floor', store='paving', hall='tile', duct='dark')
def skirt(g, near):
    run = g.exterior.buffer(.013, single_sided=False).intersection(g).difference(near)
    prism('white', run, 0, .08)
# ---------- furniture of one room
def solid(x, y, rz, w, z=0):
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz)); return all(walls.buffer(.01).contains(Point(x+c*u-s*.07, y+s*u+c*.07)) for u in np.linspace(-w/2, w/2, 7))
COV = ['olive', 'sand', 'green', 'rust', 'taupe']
def furnish(r, n, seed):
    rnd = random.Random(seed); ids = [i['t'] for i in r['items']]; cell = rooms[r['cell']]['g']; b = cell.bounds
    for j, i in enumerate(r['items']):
        t, w, d = i['t'], i['w'], i['d']; x, y = turn([i['x'], i['y']]); rz = i['rz']-ANG
        with k.push(x, y, 0, rz):
            if ALL: lite(i, t, w, d, n); continue
            k.clip = (b[0]+.004, b[2]-.004, b[1]+.004, b[3]-.004) if t in ('bed', 'plant') else None
            if t == 'bed':
                bw, m = i['bw'], i['n']; l, q = i.get('run', [w/2, w/2]); hw = min(2*min(l, q), 3.4, max(w, 2.9)); nw = .36; off = -(nw+.02)/2 if m == 1 else 0
                k.clip = None; fu.headwall(k, max(hw, bw), H-.17-.01); k.clip = (b[0]+.004, b[2]-.004, b[1]+.004, b[3]-.004)
                with k.push(off, -1.075, 0): fu.bed(k, COV[(n+seed) % 5], bw, 1.93)
                for s in ((-1, 1) if m == 2 else (1,) if m == 1 else ()):
                    with k.push(off+s*(bw/2+.085+nw/2+.005), -.05, 0): fu.nightstand(k, True, nw)
            elif t == 'tv': fu.tvunit(k, w-.02, H, min(1.25 if i.get('big') else 1.05, w-.3))
            elif t == 'dresser': k.box('walnut', -w/2, -d, .1, w/2, 0, .78, .006); [k.box('blackm', -w/2+.02, -d-.002, z, w/2-.02, -d+.002, z+.004) for z in (.32, .55)]; fu.vase(k, w*.28, -.2, .78, .2, .065, 'ceramic', .34); k.box('mirror', -.3, -.02, 1.05, .3, -.008, 1.95) if solid(x, y, rz, .7) else None
            elif t == 'wardrobe': fu.wardrobe(k, w, 2.35, d-.03)
            elif t == 'sofa':
                fu.sofa(k, w, .92, 0, ['boucle', 'linen', 'taupe'][n % 3])
                if solid(x, y, rz, 1.3):
                    with k.push(0, 0, 1.58, 0): fu.art(k, min(1.1, w*.5), .85, n % 3)
            elif t == 'rug': k.clip = (b[0]+.02, b[2]-.02, b[1]+.02, b[3]-.02); fu.rug(k, w, d)
            elif t == 'coffee': fu.coffee(k, i.get('r', .36), .34)
            elif t == 'armchair': 
                with k.push(0, -.03, .012 if r['type'] == 'lounge' else 0, 0): fu.armchair(k, ['green', 'rust', 'olive'][(n+1) % 3])
            elif t == 'plant': 
                with k.push(0, -d/2, 0): fu.plant(k, 1.55, kind='palm' if (n+seed) % 2 else 'broad', r=.16)
            elif t == 'dining':
                with k.push(0, -d/2, 0, 90 if i.get('turn') else 0): fu.dining(k, i['tw'], .80 if i['n'] > 1 else .62, i['n'])
                pend(0, -d/2, 1.75 if i['n'] > 1 else 1.8, i['tw'], i.get('turn'))
            elif t == 'counter':
                hob = bool(i.get('hob')); sk = bool(i.get('sink')); so = (w/2-.34 if hob and w > 1.15 else 0.0) if sk else False
                if hob and sk and w > 1.15:       # hob moved to the other end
                    with k.push(0, 0, 0): fu.counter(k, w, .6, sink=so, upper=1, H=H-.02, oven=False)
                    with k.push(-w/2+.36, 0, 0): hobtop()
                else: fu.counter(k, w, .6, hob=hob, oven=hob, sink=so, upper=1, H=H-.02)
            elif t == 'fridge': fu.fridge(k, w-.04, 1.95)
            elif t == 'wc': fu.wc(k)
            elif t == 'vanity': fu.vanity(k, w-.03)
            elif t == 'shower':
                k.box('tiled', -w/2, -.012, 0, w/2, 0, H-.01); 
                with k.push(-w/2, 0, 0): fu.shower(k, w, d-.03, 2.05)
        k.clip = None
def hobtop():
    k.box('tv', -.29, -.53, .895, .29, -.08, .901, .002, 1); k.box('tv', -.29, -.604, .2, .29, -.59, .8, .004, 1); k.tube('chrome', [(-.24, -.635, .72), (.24, -.635, .72)], .008)
    for x, y in ((-.15, -.2), (.15, -.2), (-.15, -.42), (.15, -.42)): k.ring('grey', x, y, .9012, .075, .0015, 32)
def pend(x, y, z, w, turned):
    for u in ((-.3, .3) if w > 1.2 else (0,)):
        px, py = (x, y+u*1.1) if turned else (x+u*1.1, y)
        with k.push(px, py, 0):
            k.cyl('blackm_c', 0, 0, H-.025, H, .05, seg=16); k.cyl('blackm_c', 0, 0, z+.1, H, .003, seg=6); k.lathe('blackm_c', [(0, z+.12), (.025, z+.11), (.035, z+.05), (.10, z+.035), (.17, z+.005), (.166, z)], 32); k.lathe('lampglow_c', [(.095, z+.025), (.05, z-.005), (0, z-.015)], 20)
            p = np.array(k.stack[-1]) @ np.array([0, 0, z-.04, 1]); spots.append((p[0], p[1], p[2], 9, 1))
def lite(i, t, w, d, n):        # the same pieces with few faces, for the view of the whole floor
    B = k.box
    if t == 'bed':
        bw = i['bw']; B('walnut', -w/2, -.05, 0, w/2, 0, 1.1); B('taupe', -bw/2-.05, -2.08, .06, bw/2+.05, -.05, .32); B('linen', -bw/2, -2.04, .3, bw/2, -.14, .55, .06, 1); B(COV[n % 5], -bw/2-.04, -2.1, .24, bw/2+.04, -.78, .585, .05, 1); B('taupe', -bw/2-.05, -.16, .1, bw/2+.05, -.05, 1.05, .03, 1)
        for s in (-1, 1): B('linen', s*bw*.25-.3, -.52, .53, s*bw*.25+.3, -.17, .72, .07, 1)
        if i['n'] > 1: [B('cream', s*(bw/2+.24)-.15, -.38, .2, s*(bw/2+.24)+.15, -.05, .48) or B('lampglow', s*(bw/2+.24)-.05, -.24, .6, s*(bw/2+.24)+.05, -.14, .7) for s in (-1, 1)]
    elif t == 'tv': B('cream', -w/2, -.38, .14, w/2, 0, .48); B('tv', -.58, -.05, .95, .58, -.01, 1.62)
    elif t == 'dresser': B('walnut', -w/2, -d, .1, w/2, 0, .78)
    elif t == 'wardrobe': B('walnut', -w/2, -d, 0, w/2, 0, 2.3); [B('blackm', -w/2+j*w/3-.008, -d-.006, .05, -w/2+j*w/3+.008, -d, 2.28) for j in (1, 2)]
    elif t == 'sofa':
        m = ['boucle', 'linen', 'taupe'][n % 3]; B(m, -w/2, -.9, .08, w/2, 0, .3); B(m, -w/2, -.2, .1, w/2, 0, .74, .05, 1); [B(m, s*w/2, -.9, .1, s*(w/2-.2), 0, .58, .05, 1) for s in (-1, 1)]; [B(m, s*(w/4-.1)-(w/4-.11), -.92, .28, s*(w/4-.1)+(w/4-.11), -.18, .46, .05, 1) for s in (-1, 1)]; B('rust', -w/2+.25, -.34, .46, -w/2+.65, -.2, .8, .05, 1); B('olive', w/2-.65, -.34, .46, w/2-.25, -.2, .8, .05, 1)
    elif t == 'rug': B('rug', -w/2, -d/2, 0, w/2, d/2, .014)
    elif t == 'coffee': k.cyl('marble', 0, 0, .3, .35, .36, seg=16); k.cyl('blackm', 0, 0, .01, .3, .25, seg=10)
    elif t == 'armchair': m = ['green', 'rust', 'olive'][(n+1) % 3]; B(m, -.36, -.76, .14, .36, -.06, .42, .06, 1); B(m, -.4, -.2, .2, .4, -.04, .78, .06, 1); [B(m, s*.42, -.72, .2, s*.28, -.05, .6, .05, 1) for s in (-1, 1)]
    elif t == 'plant':
        with k.push(0, -d/2, 0): k.cyl('ceramic', 0, 0, 0, .26, .13, .17, seg=10); fu.bush(k, .42, .62, random.Random(n), 46, sx=.62, sy=.62, size=.2)
    elif t == 'dining':
        with k.push(0, -d/2, 0, 90 if i.get('turn') else 0):
            tw = i['tw']; dd = .4 if i['n'] > 1 else .31; B('marble', -tw/2, -dd, .71, tw/2, dd, .75); [B('walnut', s*tw*.3-.03, -.25, 0, s*tw*.3+.03, .25, .71) for s in (-1, 1)]
            for s in (-1, 1):
                for j in range(i['n']): x = (j-(i['n']-1)/2)*tw/i['n']*.92; B('boucle', x-.21, s*(dd+.02), .1, x+.21, s*(dd+.42), .46, .04, 1); B('boucle', x-.21, s*(dd+.34), .4, x+.21, s*(dd+.42), .8, .03, 1)
    elif t == 'counter': B('cream', -w/2, -.58, .08, w/2, 0, .86); B('marble', -w/2, -.6, .86, w/2, 0, .9); B('walnut', -w/2, -.34, 1.45, w/2, 0, 2.5); B('tv', -.28, -.5, .9, .28, -.1, .905) if i.get('hob') else None; B('chrome', -.22, -.5, .9, .22, -.14, .906) if i.get('sink') and not i.get('hob') else None
    elif t == 'fridge': B('steel', -w/2+.02, -.66, .03, w/2-.02, 0, 1.95)
    elif t == 'wc': B('ceramic', -.18, -.56, .1, .18, -.02, .42, .08, 2)
    elif t == 'vanity': B('walnut', -w/2, -.45, .4, w/2, 0, .8); B('marble', -w/2, -.47, .8, w/2, 0, .83); k.cyl('ceramic', 0, -.23, .83, .93, .17, seg=14); B('mirror', -w/2+.04, -.014, 1.15, w/2-.04, -.004, 1.95)
    elif t == 'shower': B('glassw', -w/2, -d-.004, .03, w/2-.45, -d+.004, 2.05); B('blackm', -w/2, -d-.01, 0, w/2, -d+.01, .03); B('blackm', -w/2, -d-.01, 2.03, w/2, -d+.01, 2.06); k.cyl('blackm', 0, -.32, 2.1, 2.12, .11, seg=12)

# ---------- light, walking, baking
def grid(parts, gates, start, debug=None, lim=None):
    """where a visitor can stand, on a 6 cm grid (see walk.py); gates = polygons that always stand open"""
    from scipy.ndimage import distance_transform_edt, label; import base64, cv2
    C = .06; P = np.concatenate([p[1][:, :2] for p in parts]); x0, y0 = (P.min(0) if lim is None else np.array(lim[:2]))-.1; x1, y1 = (P.max(0) if lim is None else np.array(lim[2:]))+.1; nx, ny = int((x1-x0)/C)+1, int((y1-y0)/C)+1; hit = np.zeros((ny, nx), np.uint8)
    px = lambda p: np.round((np.asarray(p)-(x0, y0))/C*16-8).astype(np.int32)
    for mat, v, faces, _ in parts:
        if mat.startswith(('glasst', 'curtain', 'leaf', 'cap', 'ceil', 'spot', 'cove', 'rug')) or v[:, 2].max() < .10 or v[:, 2].min() > 1.75: continue
        for f in faces:
            p = v[list(f)]
            if p[:, 2].max() < .10 or p[:, 2].min() > 1.75: continue
            cv2.fillPoly(hit, [px(p[:, :2])], 1, shift=4); cv2.polylines(hit, [px(p[:, :2])], True, 1, 1, shift=4)
    op = np.zeros_like(hit)
    for g in gates:
        for p in polys(g): cv2.fillPoly(op, [px(np.array(p.exterior.coords))], 1, shift=4)
    hit[op > 0] = 0; free = distance_transform_edt(hit == 0)*C > .13; free[0] = free[-1] = False; free[:, 0] = free[:, -1] = False; return free, x0, y0, C, nx, ny
def reachable(free, x0, y0, C, start):
    from scipy.ndimage import label
    lab, _ = label(free); Y, X = np.nonzero(free); i = np.argmin((x0+(X+.5)*C-start[0])**2+(y0+(Y+.5)*C-start[1])**2); return lab == lab[Y[i], X[i]]
def tall(parts):                 # everything that hides the view at eye height: walls, tall furniture, open door leaves
    o = []
    for mat, v, faces, _ in parts:
        if mat.startswith(('glass', 'curtain', 'leaf', 'black')) or v[:, 2].max() < 1.6: continue
        for f in faces:
            p = v[list(f)]
            if p[:, 2].max() > 1.6 and p[:, 2].min() < 1.2: o.append(LineString(p[:, :2]).convex_hull.buffer(.01))
    return unary_union(o)
def frame_room(r, cx, hide):          # stand where the picture is filled by the room, not by a wall beside the visitor
    import shapely
    R = next((q for q in L34[N]['rooms'] if q['id'] == r['id']), None)
    if R is None or R['type'] == 'dress': return
    AGAIN = NOTE.get('again', {}); hard = R['id'] in AGAIN.get(N, ())       # first pick looked at a door or into the next room
    VIEW = NOTE.get('view', {})      # chosen by eye
    if (N, R['id']) in VIEW:
        c, l = (np.array(turn(q)) for q in VIEW[N, R['id']]); i = np.hypot(*(cx-c).T).argmin(); c = cx[i]; r['cam'][0], r['cam'][2] = round(float(c[0]), 3), round(float(-c[1]), 3); r['look'] = [round(float(l[0]), 3), 1.12, round(float(-l[1]), 3)]; print('  ', name_(r), 'new view'); return
    if (N, R['id']) in NOTE.get('at', ()):          # straight at the bed, or at the basin, from as far back as the room allows
        g = rooms[R['cell']]['g']; q = next((i for i in R['items'] if i['t'] == 'bed'), None) ; q = np.array(turn([q['x'], q['y']])) if q else np.array(g.centroid.coords[0]); W_ = walls.union(hide); m = 3.9 if R['type'] != 'bath' else 2.2
        C_ = cx[shapely.contains_xy(g.buffer(-.3 if R['type'] != 'bath' else .25), cx[:, 0], cx[:, 1])][::3]; best = (-9, C_[0])
        for p in C_:
            d = q-p; n = np.linalg.norm(d)
            if n < .7: continue
            a_ = math.atan2(d[1], d[0]); w = [min(Point(p).distance(h) if not (h := LineString([p, p+6*np.array([math.cos(a_+math.radians(t)), math.sin(a_+math.radians(t))])]).intersection(W_)).is_empty else 6, 3) for t in range(-36, 37, 8)]; best = max(best, (min(n, m)*1.1-.4*max(0, n-m)+float(np.mean(w))+1.5*min(min(w), 1.2), tuple(p)))
        p = np.array(best[1]); l = p+(q-p)/np.linalg.norm(q-p)*2.6; r['cam'][0], r['cam'][2] = round(float(p[0]), 3), round(float(-p[1]), 3); r['look'] = [round(float(l[0]), 3), 1.05, round(float(-l[1]), 3)]; print('  ', name_(r), 'at'); return
    if (N, R['id']) in NOTE.get('door', ()):        # no room to stand inside: the view from its door
        c = np.array(rooms[R['cell']]['g'].centroid.coords[0]); o = np.argsort(np.hypot(*(cx-c).T))[:4000]; W_ = shapely.union_all([walls, hide]); L_ = shapely.linestrings(np.stack([cx[o], np.broadcast_to(c, (len(o), 2))], 1)); free_ = ~shapely.intersects(W_, L_); p = cx[o[free_.argmax()]]; l = p+(c-p)/np.linalg.norm(c-p)*2; r['cam'][0], r['cam'][2] = round(float(p[0]), 3), round(float(-p[1]), 3); r['look'] = [round(float(l[0]), 3), 1.0, round(float(-l[1]), 3)]; print('  ', name_(r), 'from the door'); return
    K = .7 if R['type'] in ('bath', 'kitchen') else 1.5; g = rooms[R['cell']]['g']; I = [i for i in R['items'] if i['t'] in ('wardrobe', 'fridge', 'plant', 'shower')]; near_ = walls.union(hide).intersection(g.buffer(.6));
    for i in I: q = np.array(turn([i['x'], i['y']])); near_ = near_.union(Point(q).buffer(.36))
    win = [np.mean([turn(p) for p in o['p']], 0) for o in L34[N]['open'] if (o['k'] == 'win' or o['bal']) and g.distance(Point(np.mean([turn(p) for p in o['p']], 0))) < .35]; main = [np.array(turn([i['x'], i['y']])) for i in R['items'] if i['t'] in ('bed', 'sofa', 'table', 'dining', 'basin', 'vanity', 'counter')]
    A = np.radians(np.arange(0, 360, 5)); U = np.c_[np.cos(A), np.sin(A)]; B = near_.boundary; B = unary_union([B, g.buffer(.14).boundary]) if hard and K < 1 else B; mid = np.array(g.centroid.coords[0])
    def score(p):
        rays = shapely.linestrings(np.stack([np.broadcast_to(p, U.shape), p+U*9], 1)); h = shapely.intersection(rays, B); n = np.array([9. if q.is_empty else Point(p).distance(q) for q in h]); out = []
        for a in range(0, 72, 2):
            w = np.arange(a-7, a+8) % 72; L = np.minimum(n[w], 5.5); v = L.mean()-3*(L < K).mean(); c = math.cos(math.radians(32))
            f = lambda Q: max([1. if (q-p) @ U[a] > c*np.linalg.norm(q-p) and np.linalg.norm(q-p) > 1.4 else 0. for q in Q], default=0.)
            if hard: v -= 1.6*(L[4:11] < (1.2 if K < 1 else 2.8)).mean()+.9*(L < 2).mean()*(K > 1); d = mid-p; v -= 4*(not g.buffer(.14).contains(Point(p)) and d @ U[a] < .8*np.linalg.norm(d))
            out.append((v+.9*f(win)+1.1*f(main), a))
        return max(out)
    p0 = np.array([r['cam'][0], -r['cam'][2]]); d0 = np.array([r['look'][0], -r['look'][2]])-p0; a0 = math.degrees(math.atan2(d0[1], d0[0]))
    rays = shapely.linestrings(np.stack([np.broadcast_to(p0, (15, 2)), p0+9*np.c_[np.cos(np.radians(a0+np.arange(-35, 36, 5))), np.sin(np.radians(a0+np.arange(-35, 36, 5)))]], 1)); n0 = np.array([9. if q.is_empty else Point(p0).distance(q) for q in shapely.intersection(rays, B)])
    if (n0 < K).mean() < .2 and not hard: return          # already a clear view
    C_ = cx[shapely.contains_xy(g.buffer(-.3), cx[:, 0], cx[:, 1])]; C_ = C_ if len(C_) or not hard else cx[shapely.contains_xy(g.buffer(-.1), cx[:, 0], cx[:, 1])]; C_ = C_ if len(C_) else cx[shapely.contains_xy(g.buffer(.5), cx[:, 0], cx[:, 1])]; C_ = C_[::max(1, len(C_)//110)]
    if not len(C_): return
    b = max(((*score(p), *p) for p in C_), key=lambda t: t[0]); p = np.array(b[2:]); l = p+U[b[1]]*2.6; r['cam'][0], r['cam'][2] = round(float(p[0]), 3), round(float(-p[1]), 3); r['look'] = [round(float(l[0]), 3), 1.12, round(float(-l[1]), 3)]; print('  ', name_(r), 'new view')
name_ = lambda r: f"{N} {r['id']}"
def finish(name, meta, free, x0, y0, C):
    import base64
    from PIL import Image
    ny, nx = free.shape; Image.fromarray((free[::-1]*255).astype(np.uint8)).save(f'{WORK}/walk_{name}.png'); print(name, 'walkable', round(float(free.sum())*C*C, 1), 'm2')
    meta['walk'] = dict(c=C, x=round(float(x0), 4), z=round(float(-(y0+ny*C)), 4), w=nx, h=ny, b=base64.b64encode(np.packbits(free[::-1].ravel()).tobytes()).decode()); Y, X = np.nonzero(free); cx = np.c_[x0+(X+.5)*C, y0+(Y+.5)*C]
    for r in meta['rooms']:
        p = np.array([r['cam'][0], -r['cam'][2]]); d = np.hypot(*(cx-p).T); i = d.argmin()
        if d[i] > .05: p = cx[i]; r['cam'][0], r['cam'][2] = round(float(p[0]), 3), round(float(-p[1]), 3)
        if d[i] > .35: print('  ', name, r['id'], 'camera moved', round(float(d[i]), 2), 'm')
    if not ALL:
        hide = tall(k.parts)
        for r in meta['rooms']: frame_room(r, cx, hide)
    if '--plan' in sys.argv:          # what stands where, seen from above
        import cv2; z_ = 110; im = np.full((int(ny*C*z_), int(nx*C*z_), 3), 255, np.uint8); im[cv2.resize(free[::-1].astype(np.uint8), (im.shape[1], im.shape[0]), interpolation=0) > 0] = (190, 235, 190)
        for mat, v, faces, _ in k.parts:
            for f in faces:
                p = v[list(f)]
                if p[:, 2].max() > .1 and p[:, 2].min() < 1.75 and not mat.startswith('leaf'): cv2.polylines(im, [np.round(np.c_[(p[:, 0]-x0)*z_, im.shape[0]-(p[:, 1]-y0)*z_]).astype(np.int32)], True, (40, 40, 40) if mat != 'walnut' else (0, 90, 200), 1)
        cv2.imwrite(f'{WORK}/plan_{name}.png', im)
    if '--dry' in sys.argv: json.dump(meta, open(f'{WORK}/dry_{name}.json', 'w')); return
    if '--meta' in sys.argv: q = f'{WORK}/{name}.pkl'; d = pickle.load(open(q, 'rb')); d['meta'].update(meta); pickle.dump(d, open(q, 'wb')); return
    sc = bpy.context.scene; LE = ('leaf', 'leaf2', 'leafstem'); parts, tags = k.parts, TAG; assert len(parts) == len(tags)
    k.parts = [p for p in parts if p[0] in LE]; tl = [t for p, t in zip(parts, tags) for _ in p[2] if p[0] in LE]; leaf = k.mesh('leaves') if k.parts else None; k.parts = [p for p in parts if p[0] not in LE]; tm = [t for p, t in zip(parts, tags) for _ in p[2] if p[0] not in LE]; ob = k.mesh('apt')
    if ctx: ctx.mesh('ctx')
    for x, y, z, e, on in spots: light('SPOT', (x, y, z), e, (1, .85, .68), .04, (0, 0, 0), 118, .85)
    sd = Vector(SUN.tolist()); sd.rotate(Matrix.Rotation(math.radians(-ANG), 3, 'Z')); light('SUN', (0, 0, 20), 7.5, (1, .62, .34), 1.6, sd.to_track_quat('Z', 'Y').to_euler())
    if ANG:       # the sky turns with the apartment
        nt = sc.world.node_tree; env = next(n for n in nt.nodes if n.type == 'TEX_ENVIRONMENT'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = math.radians(ANG); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0])
    print(name, 'faces', len(ob.data.polygons), len(leaf.data.polygons) if leaf else 0, 'lamps', len(spots), flush=True)
    if '--view' in sys.argv:
        cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = 480, 300; sc.cycles.samples = 10; sc.cycles.use_denoising = True; sc.view_settings.exposure = .3
        for r in meta['rooms']:
            c = Vector((r['cam'][0], -r['cam'][2], r['cam'][1])); l = Vector((r['look'][0], -r['look'][2], r['look'][1])); co.location = c; co.rotation_euler = (l-c).to_track_quat('-Z', 'Y').to_euler(); cam.angle = math.radians(min(150, r['fov']*1.35)); cam.clip_start = .02; sc.render.filepath = f'{WORK}/v_{name}_{r["id"]}.png'; bpy.ops.render.render(write_still=True)
        return
    vc = bake_vertex(leaf, 48) if leaf else None
    def seen(c, n): return 0 if (n[2] < -.9 and c[2] < .01) or (n[2] > .9 and c[2] > H+.03) else OUT_(c, n)
    lm = bake_lightmap(ob, SIZE, SPP, seen=seen); np.savez_compressed(f'{WORK}/{name}.npz', lm=lm.astype(np.float16))
    pickle.dump(dict(meta=meta, main=extract(ob, uv=True, tags=np.array(tm) if ALL else None), leaf=extract(leaf, vcol=vc, tags=np.array(tl) if ALL else None) if leaf else []), open(f'{WORK}/{name}.pkl', 'wb')); print('baked', name)
OUT_ = lambda c, n: 1
ctx = None
reset(WORK+'/sky.exr', 1.15, SPP); bpy.context.scene.cycles.sample_clamp_indirect = 2.5; import lib; lib.BOUNCE = float(os.environ.get('BOUNCE', .5))
exec(open(HERE+('/roof.py' if NOTE.get('roof') else '/park.py' if NOTE.get('park') else '/shops.py' if NOTE.get('shops') else '/floor34_all.py' if ALL else '/floor34_one.py')).read())
