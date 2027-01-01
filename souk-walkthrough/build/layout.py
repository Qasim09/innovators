"""Furnishes every apartment of rooms<floor>.json inside its own walls: nothing may stand in a doorway, a door swing or in front of a balcony opening,
and every room must stay reachable. Result: layout<floor>.json (positions in viewer metres, x and y = -z).  python layout.py [unit ...] [--draw] [--fl=34|67|5|8]"""
import json, math, sys, os, numpy as np, cv2
from multiprocessing import Pool
from scipy.ndimage import distance_transform_edt, label
HERE = os.path.dirname(os.path.abspath(__file__)); C = .025; PAD = 24
S = lambda *a: [(x * 3.881, y * 3.881) for x, y in a]
from sheets import FIX, KEY as FL, FRAME        # balcony edges, kitchens and other notes of each floor
BAL = [(u, CURVE if p == 'curve' else S(*p)) for u, p in FIX[FL]['bal']] if (CURVE := [(x * 3.881, y * 3.881) for x, y in __import__('sheets').CURVE]) else []; KIT = FIX[FL]['kit']; KIT = {k: v for k, v in KIT.items()}
def px(p, D): return [p[0] * FRAME[0] + FRAME[1], p[1] * FRAME[0] + FRAME[2]]
def rot2(p, a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); p = np.asarray(p, float); return np.stack([p[..., 0] * c - p[..., 1] * s, p[..., 0] * s + p[..., 1] * c], -1)
W2 = lambda p: np.stack([np.asarray(p, float)[..., 0] - 5, 45.6 - np.asarray(p, float)[..., 1]], -1)        # sheet metres -> viewer x, y (= -z)
class Room:
    def __init__(s, U, r):
        s.U, s.r, s.type, s.id = U, r, r['type'], r['id']; P = [U.L(a) for a in r['poly']]; s.lo = P[0].min(0) - PAD * C; hi = P[0].max(0) + PAD * C; s.n = np.ceil((hi - s.lo) / C).astype(int)[::-1]
        s.cell = s.fill(P) ; s.walk = s.cell.copy(); s.items = []
        solid = s.fill([a for w in U.walls for a in w[:1]], each=[w for w in U.walls]) | s.fill([], each=[[c] for c in U.cols]) ; s.col = s.fill([], each=[[c] for c in U.cols]); s.free = s.cell & ~s.col; s.solid = solid | s.col; s.glass = np.zeros_like(s.cell); s.keep = np.zeros_like(s.cell); s.soft = np.zeros_like(s.cell); s.doors = []; s.wins = []
        for o in U.open:
            if r['id'] not in o['r']: continue
            q = np.array(o['q']); a, b = q[0], q[-1]; L = np.hypot(*(b - a)); u = (b - a) / L; n = np.array([-u[1], u[0]]); m = (a + b) / 2; t = o['t'] / 2 + .03
            if not s.at(s.cell, m + n * (t + .10)): n = -n
            if o['k'] == 'vent': s.solid |= s.fill([np.array([a - n * t, b - n * t, b + n * t, a + n * t])]); continue
            if o['k'] == 'win':
                s.glass |= s.fill([np.concatenate([q - n * t, (q + n * t)[::-1]])]); s.wins.append(dict(a=a, b=b, m=m, n=n, L=L, bal=o['bal'])); s.keep |= s.fill([np.concatenate([q - n * t, (q + n * (.40 if o['bal'] else .12))[::-1]])]); continue
            s.doors.append(dict(a=a, b=b, m=m, n=n, L=L, k=o['k'])); dp = .9 if o['k'] == 'entry' else .12 if s.type == 'dress' and r['area'] < 1.6 else .30 if s.type == 'kitchen' and r['area'] < 3.1 else .66 if o['k'] != 'open' else .70; s.keep |= s.fill([np.array([a - n * .1, b - n * .1, b + n * dp, a + n * dp])])
            if 's' in o:        # the quarter the leaf sweeps, on whichever side it opens
                h, sd, _ = o['s']; hp = [a, b][h]; d = (u if h == 0 else -u); nn = np.array(o['n']) * sd; t2 = np.radians(np.linspace(0, 90, 12)); s.keep |= s.fill([np.concatenate([[hp], hp + L * (np.cos(t2)[:, None] * d + np.sin(t2)[:, None] * nn)])])
        s.keep &= s.cell; s.occ = np.zeros_like(s.cell)
    def fill(s, rings, each=None):
        m = np.zeros(s.n, np.uint8); f = lambda p: np.round((np.asarray(p) - s.lo) / C * 16 - 8).astype(np.int32)
        for g in (each if each is not None else [rings]):
            if len(g): cv2.fillPoly(m, [f(p) for p in g], 1, shift=4)
        return m > 0
    def at(s, m, p): i = ((np.asarray(p) - s.lo) / C).astype(int); return 0 <= i[1] < s.n[0] and 0 <= i[0] < s.n[1] and bool(m[i[1], i[0]])
    def reach(s, occ):          # can every door and balcony still be reached, by someone .5 m wide
        f = s.cell & ~s.col & ~occ; d = distance_transform_edt(np.pad(f | s.glass | s.fill([np.array([q['a'] - q['n'] * .3, q['b'] - q['n'] * .3, q['b'] + q['n'] * .1, q['a'] + q['n'] * .1]) for q in s.doors], each=[[np.array([q['a'] - q['n'] * .3, q['b'] - q['n'] * .3, q['b'] + q['n'] * .1, q['a'] + q['n'] * .1])] for q in s.doors]), 1))[1:-1, 1:-1] * C; lab, _ = label(d > .25); ids = []
        for q in s.doors + [w for w in s.wins if w['bal']]:
            p = ((q['m'] + q['n'] * .45 - s.lo) / C).astype(int); y, x = np.ogrid[:s.n[0], :s.n[1]]; k = lab[(abs(y - p[1]) < 11) & (abs(x - p[0]) < 11)]; k = k[k > 0]
            if not len(k): return False
            ids.append(set(k.tolist()))
        return not ids or bool(set.intersection(*ids))
    def spots(s, w, d, clear, glass=False, back=.94, rzs=(0, 90, 180, 270), gap=0, air=False):
        """every place a w x d piece fits with its back to a wall: (rz, x, y) of the middle of its back edge"""
        out = []; use = s.free & ~s.occ & ~s.keep; roomy = s.free & ~s.occ; wall = s.solid | (s.glass if glass else False); wn, dn, cn = round(w / C), round(d / C), round(clear / C)
        for rz in rzs:
            k = rz // 90; R = lambda m: np.rot90(m, k) ; u, v, g = R(use), R(roomy), R(wall); H, Wd = u.shape           # grids are y up; rot90 by k turns the piece's back towards +y
            I = lambda m: np.pad(np.cumsum(np.cumsum(m.astype(np.int32), 0), 1), ((1, 0), (1, 0))); iu, iv, ig = I(u), I(v), I(g); box = lambda i, y0, y1, x0, x1: i[y1, x1] - i[y0, x1] - i[y1, x0] + i[y0, x0]
            ys = np.arange(dn + cn, H - 5); xs = np.arange(0, Wd - wn); Y, X = np.meshgrid(ys, xs, indexing='ij'); ok = (box(iu, Y - dn, Y, X, X + wn) >= wn * dn - 2) & (box(iv, Y - dn - cn, Y - dn, X, X + wn) >= wn * cn * .97)
            if not air: ok &= box(ig, Y + 1, Y + 5, X, X + wn) >= wn * 4 * back
            y, x = Y[ok], X[ok]; px_ = x + wn / 2; py_ = y.astype(float)
            # back to room axes
            A, B = s.n[1], s.n[0]
            if k == 0: qx, qy = px_, py_
            elif k == 1: qx, qy = A - py_, px_
            elif k == 2: qx, qy = A - px_, B - py_
            else: qx, qy = py_, B - px_
            out += [(rz, a * C + s.lo[0], b * C + s.lo[1]) for a, b in zip(qx, qy)]
        return out
    def foot(s, rz, x, y, w, d, f=0): p = np.array([[-w / 2, 0], [w / 2, 0], [w / 2, -d - f], [-w / 2, -d - f]]); return rot2(p, rz) + (x, y)
    def put(s, kind, sizes, clear, score, glass=False, back=.94, tries=60, air=False, n=14, rzs=(0, 90, 180, 270), **extra):
        if kind in FIX[FL].get('skip', {}).get(s.U.n, ()): return None
        for sz in sizes:
            w, d = sz[:2]; c = s.spots(w, d, clear, glass, back, rzs, air=air)
            if not c: continue
            v = [score(*q, w, d) for q in c]; od = np.argsort(v)[::-1]; seen = []
            for i in od:
                if v[i] < -50: break
                rz, x, y = c[i]
                if any(a == rz and math.hypot(x - b, y - e) < .12 for a, b, e in seen): continue
                seen.append((rz, x, y)); occ = s.occ | s.fill([s.foot(rz, x, y, w, d)])
                if s.reach(occ): s.occ = occ; it = dict(t=kind, rz=rz, x=x, y=y, w=w, d=d, **(sz[2] if len(sz) > 2 else {}), **extra); s.items.append(it); return it
                if len(seen) >= n: break
        return None
    def run(s, rz, x, y, lim=2.4):          # how far the same solid wall goes on either side of a piece
        u = rot2([1, 0], rz); b = rot2([0, 1], rz); e = []
        for sg in (-1, 1):
            t = 0
            while t < lim and s.at(s.solid, (x, y) + u * sg * (t + .03) + b * .06) and s.at(s.cell & ~s.col, (x, y) + u * sg * (t + .03) - b * .05): t += .03
            e.append(t)
        return e
def near(p, q): return math.hypot(p[0] - q[0], p[1] - q[1])
def face(rz): return rot2([0, -1], rz)
def bedroom(s, studio=False, big=False):
    win = s.wins[0]['n'] if s.wins else np.array([0, 1.]); door = [q for q in s.doors if q['L'] < 1.6] or s.doors; D = door[0]['m'] if door else s.lo; wm = s.wins[0]['m'] if s.wins else D
    mid = np.argwhere(s.free).mean(0)[::-1] * C + s.lo
    def sc(rz, x, y, w, d):
        f = face(rz); c = np.array([x, y]) + f * d / 2; l, r = s.run(rz, x, y, 2.2); side = abs(f @ win); return 2.2 * (side < .3) - (f @ -win > .8) * 1.5 - .5 * abs(l - r) + .28 * min(near(c, q['m']) for q in s.doors) + .25 * (f @ (mid - c)) - (.35 * near(c, wm) if studio else .12 * near(c, wm))
    b = s.put('bed', [(2.56, 2.12, dict(bw=1.6, n=2)), (2.36, 2.12, dict(bw=1.5, n=2)), (2.04, 2.10, dict(bw=1.5, n=1)), (1.86, 2.06, dict(bw=1.35, n=1)), (1.7, 2.06, dict(bw=1.35, n=1)), (1.42, 2.04, dict(bw=1.35, n=0))], .55, sc)
    if not b: print('   no bed in', s.U.n, s.id); return
    l, r = s.run(b['rz'], b['x'], b['y']); b['run'] = [round(min(l, 2.2), 2), round(min(r, 2.2), 2)]; f = face(b['rz']); bc = np.array([b['x'], b['y']]) + f * 1.1; s.focus = bc; un = rot2([1, 0], b['rz'])
    opp = (b['rz'] + 180) % 360; tv = s.put('tv', [(1.7, .42), (1.5, .42), (1.3, .42)], .45, lambda rz, x, y, w, d: 5 - 2.2 * abs((np.array([x, y]) - bc) @ un) + (.3 if studio else 0), rzs=(opp,))
    has_dress = any(q['k'] == 'open' and s.U.type(o) == 'dress' for q, o in s.links()) or len(s.r['dims']) > 1
    sw = lambda rz, x, y, w, d: .45 * near((x, y), bc) + .9 * w + .25 * near((x, y), wm) - .25 * near((x, y), D) * 0
    if not any(s.U.type(o) == 'dress' for q, o in s.links()):
        a = s.put('wardrobe', [(w, .58) for w in (2.4, 2.1, 1.8, 1.5, 1.2, 1.0)], .55, sw)
        if a and len(s.r['dims']) > 1 and not studio: s.put('wardrobe', [(w, .58) for w in (1.5, 1.2, 1.0)], .5, lambda rz, x, y, w, d: 3 - near((x, y), (a['x'], a['y'])) + w)
    if not tv: s.put('dresser', [(1.1, .42), (.9, .42)], .5, lambda rz, x, y, w, d: 1.5 - .3 * abs((np.array([x, y]) - bc) @ un))
    return b
def living(s, d=None):
    m = s.fill([]); doors = s.doors; wm = np.mean([w['m'] for w in s.wins], 0) if s.wins else np.argwhere(s.free).mean(0)[::-1] * C + s.lo; ent = next((q['m'] for q in doors if q['k'] == 'entry'), doors[0]['m']); best = None; base = s.occ.copy()
    for w, tvw in ((2.3, 1.9), (2.1, 1.7), (1.9, 1.5), (1.7, 1.3)):
        A = s.spots(w, .95, 1.0, True, .55); B = s.spots(tvw, .42, .7); A = A[::7]; B = np.array([(a, b, c) for a, b, c in B]) if B else np.zeros((0, 3))
        for rz, x, y in A:
            o = B[B[:, 0] == (rz + 180) % 360] if len(B) else B
            if not len(o): continue
            f = face(rz); u = rot2([1, 0], rz); v = o[:, 1:] - (x, y); lat = np.abs(v @ u); dist = v @ f; ok = (lat < .5) & (dist > 2.5) & (dist < 5.4)
            if not ok.any(): continue
            l, r = s.run(rz, x, y, 1.6); q = -1.6 * lat - .55 * np.abs(dist - 3.5) - .22 * near((x, y), wm) + .10 * near((x, y), ent) - .12 * abs(l - r) + w; q[~ok] = -99; i = int(q.argmax())
            best = max(best or (-99,), (float(q[i]), rz, x, y, w, tuple(float(t) for t in o[i]), tvw)) if True else best
        if best:            # the best few of this size that leave the way through free
            _, rz, x, y, w, (tz, tx, ty), tvw = best; occ = s.occ | s.fill([s.foot(rz, x, y, w, .95)]) | s.fill([s.foot(tz, tx, ty, tvw, .42)])
            if s.reach(occ): break
            best = None
    if not best:
        t = s.put('sofa', [(2.1, .95), (1.9, .95), (1.7, .95), (1.5, .9)], .7, lambda rz, x, y, w, d: w - .2 * near((x, y), wm) + .15 * near((x, y), ent), glass=True, back=.5)
        if not t: print('   no sofa in', s.U.n); return
        rz, x, y = t['rz'], t['x'], t['y']
    else:
        s.occ = occ; s.items += [dict(t='sofa', rz=rz, x=x, y=y, w=w, d=.95), dict(t='tv', rz=int(tz), x=tx, y=ty, w=tvw, d=.42, big=1)]
    f = face(rz); u = rot2([1, 0], rz); p = np.array([x, y]) + f * 1.55; occ = s.occ | s.fill([rot2(np.array([[-.36, -.36], [.36, -.36], [.36, .36], [-.36, .36]]), rz) + p]); s.focus = np.array([x, y]) + f * .8
    dist = near((tx, ty), (x, y)) if best else 3
    s.items.append(dict(t='rug', rz=rz, x=float(np.array([x, y]) @ [1, 0] + f[0] * 1.5), y=float(y + f[1] * 1.5), w=2.3 if dist > 3 else 2.0, d=min(1.9, dist - 1.0), free=1))
    if (occ & s.keep).sum() == (s.occ & s.keep).sum() and s.reach(occ): s.occ = occ; s.items.append(dict(t='coffee', rz=rz, x=float(p[0]), y=float(p[1]), w=.7, d=.7, r=.36, free=1))
    # dining, then an armchair, where there is still room
    kd = next((q['m'] for q, o in s.links() if s.U.type(o) == 'kitchen'), None); kd = kd if kd is not None else s.kit if s.kit is not None else ent
    s.put('dining', [(1.75, 1.95, dict(tw=1.5, n=2)), (1.95, 1.75, dict(tw=1.5, n=2, turn=1)), (1.45, 1.95, dict(tw=1.25, n=2)), (1.95, 1.45, dict(tw=1.25, n=2, turn=1)), (.85, 1.75, dict(tw=.8, n=1)), (1.75, .85, dict(tw=.8, n=1, turn=1))], 0, lambda rz, x, y, w, d: -.5 * near((x, y), kd) - .5 * max(0, 1.5 - near((x, y), s.focus)), air=True, rzs=(0,), n=25)
    s.put('armchair', [(.85, .85)], .25, lambda rz, x, y, w, d: -abs(near((x, y), s.focus) - 1.9) + .6 * (face(rz) @ (s.focus - (x, y))) - .2 * near((x, y), wm), glass=True, back=0, air=True, n=8)
def kitchen(s, hint=None, compact=False):
    far = lambda x, y: min([near((x, y), q['m']) for q in s.doors] or [0]); H = (lambda x, y: -1.1 * near((x, y), hint) if near((x, y), hint) < (2.2 if compact else 1.7) else -99) if hint is not None else (lambda x, y: .25 * far(x, y)); wall = dict(glass=False, back=.9)
    a = s.put('counter', [(w, .6) for w in ((1.9, 1.6, 1.4, 1.2) if compact else (3.0, 2.7, 2.4, 2.1, 1.8, 1.5, 1.2, 1.0, .85))], .7 if s.r['area'] > 3.1 else .5, lambda rz, x, y, w, d: H(x, y), hob=1, sink=1 if compact else 0, **wall)
    if not a: print('   no counter in', s.U.n, s.id); return
    k = np.array([a['x'], a['y']]); s.kit = k; fr = s.put('fridge', [(.74, .68), (.62, .64)], .5, lambda rz, x, y, w, d: -near((x, y), k) - .5 * (rz != a['rz']) if near((x, y), k) < 3 else -99, **wall)
    if not compact: s.put('counter', [(w, .6) for w in (2.4, 2.1, 1.8, 1.5, 1.2, .9)], .6, lambda rz, x, y, w, d: (1.1 * w - 1.2 * near((x, y), k) if near((x, y), k) < 1.9 else -99) if hint is not None else w - .1 * near((x, y), k), sink=1, **wall) or a.update(sink=1)
    s.focus = k if getattr(s, 'focus', None) is None else s.focus
def bath(s):
    D = s.doors[0]['m']; lo = np.argwhere(s.free).min(0)[::-1] * C + s.lo; hi = np.argwhere(s.free).max(0)[::-1] * C + s.lo; m = (lo + hi) / 2
    base = s.occ.copy(); best = (-1,)
    for sz in [(w, d) for w, d in ((1.9, .85), (1.7, .85), (1.5, .85), (1.35, .85), (1.2, .85), (1.5, .75), (1.2, .78), (1.05, .78), (.95, .78), (.85, .75))]:
        for first in ('wc', 'vanity'):
            s.items = []; s.occ = base.copy(); sh = s.put('shower', [sz], .35, lambda rz, x, y, w, d: 1.2 * near((x, y), D) - 3 * (min(s.run(rz, x, y)) > w / 2 + .10), back=.9)
            if not sh: break
            W_ = lambda: s.put('wc', [(.70, .68), (.6, .66), (.52, .64)], .36, lambda rz, x, y, w, d: .5 * near((x, y), D) - .5 * (face(rz) @ (D - (x, y)) > 1.2), back=.93); V_ = lambda: s.put('vanity', [(.95, .5), (.8, .5), (.65, .48), (.5, .42)], .36, lambda rz, x, y, w, d: w - .15 * near((x, y), D), back=.93)
            if first == 'wc': w = W_(); v = V_()
            else: v = V_(); w = W_()
            q = 10 * bool(w) + 10 * bool(v) + sz[0] + (w['w'] if w else 0) + (v['w'] if v else 0)
            if q > best[0]: best = (q, s.items, s.occ.copy(), w, v)
    _, s.items, s.occ, w, v = best
    if not (w and v): print('   bath', s.U.n, s.id, [i['t'] for i in s.items])
    s.focus = np.array([v['x'], v['y']]) if v else m
def dress(s):
    if s.r['area'] < 1.6:       # a built-in cupboard
        a = s.put('wardrobe', [(w, .5) for w in (1.1, 1.0, .9, .8, .7)], .2, lambda rz, x, y, w, d: w + .5 * near((x, y), s.doors[0]['m'])); s.focus = np.array([a['x'], a['y']]) if a else np.argwhere(s.free).mean(0)[::-1] * C + s.lo; return
    a = s.put('wardrobe', [(w, .55) for w in (2.4, 2.1, 1.8, 1.6, 1.4, 1.2, 1.0, .8)], .5, lambda rz, x, y, w, d: w); s.focus = np.array([a['x'], a['y']]) if a else np.argwhere(s.free).mean(0)[::-1] * C + s.lo
    if a and not (FL == '8' and s.r['unit'] == 6): s.put('wardrobe', [(w, .55) for w in (1.5, 1.2, 1.0, .8)], .45, lambda rz, x, y, w, d: w, back=.9)
class Unit:
    def __init__(s, n, D, a=None):       # a: turned for a room that stands at another angle than the first
        s.n = n; s.D = D; s.rs = [r for r in D['rooms'] if r['unit'] == n]; s.a = -s.rs[0]['a'] if a is None else a; s.L = lambda p: rot2(W2(p), -s.a); ids = {r['id'] for r in s.rs}
        s.walls = [[s.L(r) for r in w] for w in D['walls']]; s.cols = [s.L(c) for c in D['cols']]; s.open = []
        from shapely.geometry import LineString, Point, Polygon; from shapely.ops import unary_union
        bl = [LineString([px(q, D) for q in p]) for u, p in BAL if u == n]
        tz = FIX[FL].get('terr', {}).get(n); tz = tz and Polygon([px(q, D) for q in S(*tz['p'])]).buffer(0).difference(unary_union([Polygon([px(q, D) for q in S(*g)]).buffer(.15) for g in (tz['pool'], *tz['duct'])]))        # a window becomes a way out where it opens on the terrace itself
        for o in D['open']:
            if not ids & set(o['r']): continue
            q = s.L(o['p']); u = q[-1] - q[0]; u = u / np.hypot(*u); m = np.mean(o['p'], 0); e_ = np.array(o['p'][-1]) - o['p'][0]; e_ = np.array([-e_[1], e_[0]]) / max(np.hypot(*e_), .01); tb = tz is not None and o['k'] == 'win' and len(o['p']) == 2 and np.hypot(*(np.array(o['p'][1]) - o['p'][0])) > .95 and not any(r['id'] in o['r'] and r['type'] in ('bath', 'kitchen') for r in s.rs) and any(tz.contains(Point(m + e_ * g * .5)) for g in (-1, 1)); s.open.append(dict(o, q=q, n=[u[1], -u[0]], bal=tb or o['k'] == 'win' and any(b.distance(Point(*(o['p'][len(o['p']) // 2] if len(o['p']) > 2 else m))) < .35 for b in bl)))
    def type(s, i): return next((r['type'] for r in s.rs if r['id'] == i), '')
    def go(s):
        T = dict(nook='dress') if s.n in FIX[FL]['dress'] else dict(nook='kitchen') if s.n in FIX[FL].get('cook', ()) else {}; out = []; s.rooms = []; s.other = {}
        for r in s.rs: r['type'] = T.get(r['type'], r['type'])
        studio = not any(r['type'] == 'lounge' for r in s.rs)
        for r in s.rs:
            V = s if -r['a'] == s.a else s.other.setdefault(-r['a'], None) or s.other.update({-r['a']: Unit(s.n, s.D, -r['a'])}) or s.other[-r['a']]; R = Room(V, r); R.kit = None; R.focus = None; L = [(q, next((i for i in o['r'] if i != r['id']), 0)) for q, o in zip(R.doors, [o for o in s.open if r['id'] in o['r'] and o['k'] not in ('win', 'vent')])]; R.links = lambda L=L: L; h = V.L(px((KIT[s.n][0] * 3.881, KIT[s.n][1] * 3.881), s.D)) if KIT.get(s.n) and (r['type'] == 'lounge' or studio) else None
            if r['type'] == 'bed':
                if h is not None: kitchen(R, h, True)
                R.focus = None; bedroom(R, studio)
                if studio: R.put('dining', [(.85, 1.75, dict(tw=.8, n=1)), (1.75, .85, dict(tw=.8, n=1, turn=1))], 0, lambda rz, x, y, w, d: -near((x, y), R.kit) if R.kit is not None else (-99 if FL != '34' and R.focus is not None and near((x, y), R.focus) < 2.1 else -.1 * near((x, y), R.wins[0]['m']) if FL != '34' and R.wins else 0), air=True, rzs=(0,)) if s.n not in FIX[FL].get('nodine', ()) else None
                if studio: R.put('armchair', [(.85, .85)], .2, lambda rz, x, y, w, d: -near((x, y), R.wins[0]['m']) if R.wins else 0, back=0, air=True)
                else: R.put('armchair', [(.85, .85)], .3, lambda rz, x, y, w, d: -near((x, y), R.wins[0]['m']) + .4 * (face(rz) @ (R.focus - (x, y))) if R.wins and R.focus is not None else -99, back=0, air=True)
            elif r['type'] == 'lounge':
                if h is not None: kitchen(R, h)
                R.focus = None; living(R)
            elif r['type'] == 'kitchen': kitchen(R)
            elif r['type'] == 'bath': bath(R)
            elif r['type'] == 'dress': dress(R)
            if r['type'] in ('bed', 'lounge'): R.put('plant', [(.55, .55), (.45, .45)], 0, lambda rz, x, y, w, d: min(near((x, y), q['m']) for q in R.doors) * .2 - .5 * (near((x, y), R.wins[0]['m']) if R.wins else 0), glass=True, back=.8)
            R.cam = R.view(); pl = next((i for i in R.items if i['t'] == 'plant'), None)
            if pl:
                q = np.array([pl['x'], pl['y']]) + face(pl['rz']) * pl['d'] / 2
                if seg(q, *R.cam) < .75 or near(q, R.cam[0]) < 1.5:       # not in front of the visitor
                    R.items.remove(pl); R.occ &= ~R.fill([R.foot(pl['rz'], pl['x'], pl['y'], pl['w'], pl['d'])]); R.put('plant', [(.5, .5)], 0, lambda rz, x, y, w, d: -99 if seg((x, y), *R.cam) < .95 or near((x, y), R.cam[0]) < 1.7 else min(near((x, y), q['m']) for q in R.doors) * .2, glass=True, back=.8)
            s.rooms.append(R)
        return s
def seg(p, a, b): a, b, p = map(np.asarray, (a, b, p)); t = np.clip((p-a) @ (b-a) / max((b-a) @ (b-a), 1e-6), 0, 1); return near(p, a+(b-a)*t)
def view(R):        # where to stand and where to look: the longest view across the room towards its main piece
    c = np.argwhere(R.free).mean(0)[::-1] * C + R.lo
    if R.type in ('bath', 'kitchen', 'dress') and R.doors:        # small rooms are best seen from the doorway
        q = max(R.doors, key=lambda q: near(q['m'], c)); F = R.focus if R.focus is not None else c; F = np.asarray(F) * .45 + c * .55
        if R.type == 'kitchen': it = next((i for i in R.items if i['t'] == 'counter'), None); F = np.array([it['x'], it['y']]) + face(it['rz']) * .3 if it else F; F = F * .6 + c * .4
        return q['m'] + q['n'] * .10, q['m'] + (F - q['m']) * max(1, 1.3 / max(near(F, q['m']), .1))
    f = R.cell & ~R.col & ~R.occ; d = distance_transform_edt(np.pad(f, 1))[1:-1, 1:-1] * C; best = (-9, None); F = R.focus if R.focus is not None else np.argwhere(R.free).mean(0)[::-1] * C + R.lo; c = np.argwhere(R.free).mean(0)[::-1] * C + R.lo; F = F * .6 + c * .4
    need = .34 if (d > .34).any() else d.max() * .9; w = R.wins[0]['n'] if R.wins else None; tall = np.zeros_like(f)
    for i in R.items:
        if i['t'] in ('wardrobe', 'fridge', 'shower'): tall |= R.fill([R.foot(i['rz'], i['x'], i['y'], i['w'], i['d'])])
    for y, x in np.argwhere(d >= need)[::11]:
        p = np.array([x, y]) * C + R.lo + C / 2; L = near(p, F); t = np.linspace(0, 1, 40)[:, None]; q = ((p + (F - p) * t - R.lo) / C).astype(int); see = R.cell[q[:, 1], q[:, 0]] & ~tall[q[:, 1], q[:, 0]]
        if see[:-4].mean() < .99: continue
        v = (F - p) / max(L, .01); s = min(L, 5) + (.9 * (v @ -w) if w is not None else 0) + min(d[y, x], .7) * .5
        if s > best[0]: best = (s, p)
    if best[1] is None: y, x = np.unravel_index(d.argmax(), d.shape); best = (0, np.array([x, y]) * C + R.lo)
    return best[1], F
Room.view = view
def label_(R, U, beds):
    if R.type == 'bed': return ('Studio Room' if not any(q.type == 'lounge' for q in U.rooms) else 'Bedroom' if len(beds) == 1 else 'Primary Bedroom' if R is beds[0] else 'Second Bedroom')
    if R.type == 'bath':
        o = [U.type(o) for q, o in R.links()]; return 'Bath' if 'lounge' in o or not any(q.type == 'lounge' for q in U.rooms) else 'Ensuite Bath'
    return dict(lounge='Lounge', kitchen='Kitchen', dress='Dressing', nook='Entrance')[R.type]
def one(a):
    n, D = a; U = Unit(n, D).go(); beds = sorted([r for r in U.rooms if r.type == 'bed'], key=lambda r: -r.r['area']); g = lambda p, a=None: np.round(rot2(p, U.a if a is None else a), 3).tolist(); rooms = []; cnt = {}
    od = dict(lounge=0, bed=1, kitchen=2, dress=3, bath=4, nook=5)
    for R in sorted(U.rooms, key=lambda r: (od[r.type], -r.r['area'])):
        nm = label_(R, U, beds); its = []; A = R.U.a
        for i in R.items: q = dict(i); q['x'], q['y'] = g([i['x'], i['y']], A); q['rz'] = round(i['rz'] + A, 2); q['w'] = round(i['w'], 3); its.append(q)
        big = max(R.r['dims'], key=lambda t: np.prod([float(x.split("'")[0]) for x in t.split(' × ')]), default=''); cnt[R.type] = cnt.get(R.type, 0) + 1
        rooms.append(dict(id=R.type + (str(cnt[R.type]) if cnt[R.type] > 1 else ''), cell=R.id, type=R.type, name=nm, dims=big, area=R.r['area'], cam=g(R.cam[0], A), look=g(R.cam[1], A), items=its, at=g(np.argwhere(R.free).mean(0)[::-1] * C + R.lo, A)))
    print(n, ' '.join('%s[%s]' % (r['name'], ','.join(i['t'] for i in r['items'])) for r in rooms), flush=True)
    if '--draw' in sys.argv: draw(U)
    return dict(n=n, a=U.a, rooms=rooms, open=[dict(p=np.round(W2(o['p']), 4).tolist(), t=o['t'], k=o['k'], r=o['r'], s=o.get('s'), bal=bool(o['bal'])) for o in U.open], bal=[np.round(W2([px(q, D) for q in p]), 3).tolist() for u, p in BAL if u == n])
def draw(U):
    P = np.concatenate([U.L(r['poly'][0]) for r in U.rs]); lo = P.min(0) - .6; hi = P.max(0) + .6; k = 70; h, w = ((hi - lo) * k).astype(int)[::-1]; o = np.full((h, w, 3), 255, np.uint8); f = lambda p: np.array([((np.asarray(p) - lo) * k)]).round().astype(np.int32)
    for w_ in U.walls: cv2.fillPoly(o, [f(r)[0] for r in w_], (70, 70, 70))
    for c in U.cols: cv2.fillPoly(o, f(c), (30, 30, 30))
    for q in U.open: cv2.polylines(o, f(q['q']), False, dict(win=(230, 120, 0), vent=(150, 150, 150), door=(0, 0, 230), entry=(200, 0, 200), open=(0, 180, 0)).get(q['k'], 0), 5)
    col = dict(bed=(190, 160, 120), sofa=(120, 190, 120), tv=(60, 60, 60), wardrobe=(90, 120, 170), counter=(140, 200, 230), fridge=(170, 170, 170), shower=(240, 220, 170), wc=(220, 200, 255), vanity=(200, 220, 160), dining=(120, 170, 240), plant=(60, 160, 60), armchair=(150, 210, 150), coffee=(100, 140, 100), rug=(235, 235, 220), dresser=(90, 120, 170))
    f0 = f
    for R in U.rooms:
        f = lambda p, d=R.U.a - U.a: f0(rot2(p, d))
        for i in sorted(R.items, key=lambda q: q['t'] != 'rug'):
            p = R.foot(i['rz'], i['x'], i['y'], i['w'], i['d']) if not i.get('free') else R.foot(i['rz'], *(np.array([i['x'], i['y']]) - face(i['rz']) * i['d'] / 2), i['w'], i['d']); cv2.fillPoly(o, f(p), col[i['t']]); cv2.polylines(o, f(p), True, (40, 40, 40), 1); m = f(p)[0].mean(0).astype(int); o2 = np.ascontiguousarray(o)
            e = f([(i['x'], i['y']), np.array([i['x'], i['y']]) + face(i['rz']) * .3])[0]; cv2.line(o, tuple(int(t) for t in e[0]), tuple(int(t) for t in e[1]), (0, 0, 0), 2)
        a, b = f(R.cam[0])[0], f(R.cam[1])[0]; cv2.arrowedLine(o, tuple(int(t) for t in a), tuple(int(t) for t in b), (0, 0, 255), 2); cv2.circle(o, tuple(int(t) for t in a), 5, (0, 0, 255), -1)
    o = o[::-1].copy(); cv2.putText(o, str(U.n), (8, 40), 0, 1.3, (0, 0, 200), 3); cv2.imwrite(f'/tmp/souk-work/r{FL}/u{U.n}.png', o)
if __name__ == '__main__':
    D = json.load(open(HERE + '/rooms%s.json' % FL)); al = sorted({r['unit'] for r in D['rooms']} - {0}); ns = [int(a) for a in sys.argv[1:] if a.isdigit()] or al; os.makedirs('/tmp/souk-work/r' + FL, exist_ok=True)
    with Pool(4) as p: r = p.map(one, [(n, D) for n in ns], chunksize=1)
    if '--save' in sys.argv: old = json.load(open(HERE + '/layout%s.json' % FL))['units']; new = {u['n']: u for u in r}; r = [new.get(u['n'], u) for u in old]; ns = al       # redo only the units named
    if len(ns) == len(al): json.dump(dict(units=r), open(HERE + '/layout%s.json' % FL, 'w'), separators=(',', ':'), default=float)
