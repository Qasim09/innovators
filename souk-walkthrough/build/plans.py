"""Turns the V7 layout sheets into 3D floors: data/f_<sheet>.js
   pdfimages -png The_Souk_Layout_Plans_V7.pdf <dir>/im      then      python plans.py <dir> [sheet ...]
   Walls come from the red double lines, columns from the black squares, shops from the orange cells. Nothing is redrawn."""
import cv2, numpy as np, sys, os, json, base64, math
from multiprocessing import Pool
from scipy.spatial import cKDTree
import mapbox_earcut as earcut
U = 12.5; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
LEG = {'001': (34, 37, 160, 100), '002': (34, 37, 160, 100), '003': (34, 33, 160, 97), '004': (34, 37, 160, 109), '006': (30, 24, 143, 79), '008': (30, 24, 143, 79), '009': (31, 23, 162, 104), '010': (31, 23, 157, 92), '013': (27, 23, 153, 95), '014': (23, 19, 154, 92)}
NAME = {'001': 'b2', '002': 'b1', '003': 'lg', '004': 'g', '006': 'm', '008': '1', '009': '2', '010': '34', '011': '5', '013': '67', '014': '8'}
REF = '011'; MPP = .3048 / 33      # metres per pixel on the 5th floor sheet, measured from its printed room sizes
E = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); Rk = lambda n: np.ones((n, n), np.uint8); mo = cv2.morphologyEx

def wide(m, op, n):        # large openings and erosions, done at a quarter of the size
    q = op(cv2.resize(m, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), E(n // 4 | 1)); return (cv2.GaussianBlur(cv2.resize(q * 255, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_LINEAR), (0, 0), 2) > 127).astype(np.uint8)
def sheet(d, k):
    a = cv2.imread(f'{d}/im-{k}.png')
    if k == '011': return a
    x0, y0, x1, y1 = [int(v * U) for v in LEG[k]]; a[y0:y1, x0:x1] = 255; return a[int(20 * U):int(418 * U), int(8 * U):int(629 * U)]
def outline(a, k):
    s = cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); m = ((s.max(2).astype(int) - s.min(2)) > 5).astype(np.uint8) if k == '004' else (s.min(2) < 247).astype(np.uint8)
    if k == '004': m = mo(m, cv2.MORPH_OPEN, E(5))
    m = mo(m, cv2.MORPH_CLOSE, E(7)); c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(m, c, -1, 1, -1); m = mo(m, cv2.MORPH_OPEN, E(25))
    n, l, st, _ = cv2.connectedComponentsWithStats(m); m = (l == 1 + st[1:, 4].argmax()).astype(np.uint8); return (cv2.GaussianBlur(cv2.resize(m * 255, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR), (0, 0), 4) > 127).astype(np.uint8)
def columns(a):
    m = mo((a.max(2) < 95).astype(np.uint8), cv2.MORPH_OPEN, E(27)); n, l, st, c = cv2.connectedComponentsWithStats(m); return m, np.array([c[i] for i in range(1, n) if 700 < st[i, 4] < 6000])
def walls(a):
    B, G, R = [a[..., i].astype(int) for i in range(3)]; red = ((R > 120) & (G < 110) & (B < 100) & (R - G > 60)).astype(np.uint8); return mo(mo(red, cv2.MORPH_CLOSE, Rk(17)), cv2.MORPH_OPEN, Rk(10))
def void(a):       # the open middle: the big pale blue area (courtyard, or the atrium you look down into), without the escalators
    m = mo((np.abs(a.astype(int) - (241, 224, 201)).max(2) < 9).astype(np.uint8), cv2.MORPH_CLOSE, Rk(31)); red = cv2.resize(mo(m, cv2.MORPH_OPEN, Rk(41)), None, fx=1, fy=1); n, l, st, c = cv2.connectedComponentsWithStats(red); i = 1 + st[1:, 4].argmax(); return (l == i).astype(np.uint8)
def orange(a): return (np.abs(a.astype(int) - (160, 217, 249)).max(2) < 22).astype(np.uint8)
def register(p, q):       # scale and shift that lays one sheet's columns on another's
    t = cKDTree(q); best = (0,)
    for i in range(len(p)):
        for j in range(len(p)):
            dx = p[j] - p[i]
            if dx[0] < 2500: continue
            for u in range(len(q)):
                dq = q - q[u]; r = dq[:, 0] / dx[0]
                for v in np.where((r > .7) & (r < 1.9) & (np.abs(dq[:, 1] - dx[1] * r) < 14))[0]:
                    s = r[v]; o = q[u] - p[i] * s; n = (t.query(p * s + o)[0] < 22).sum()
                    if n > best[0]: best = (n, s, o)
    s, o = best[1:]; d, ix = t.query(p * s + o); g = d < 22; A = np.c_[p[g].ravel(), np.tile([1, 0], g.sum()), np.tile([0, 1], g.sum())]; x = np.linalg.lstsq(A, q[ix[g]].ravel(), rcond=None)[0]; return x[0], x[1:], int(g.sum()), len(p)
def rings(m, eps, amin):       # outlines with their holes, lightly straightened
    c, h = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = []
    if h is None: return out
    for i in range(len(c)):
        if h[0][i][3] >= 0 or cv2.contourArea(c[i]) < amin: continue
        R = [cv2.approxPolyDP(c[i], eps, True)[:, 0]]; j = h[0][i][2]
        while j >= 0:
            if cv2.contourArea(c[j]) > 60: R.append(cv2.approxPolyDP(c[j], eps, True)[:, 0])
            j = h[0][j][0]
        out.append([r for r in R if len(r) > 2])
    return [r for r in out if r]
def solid(polys, W):       # [flat xz in cm], [ring ends], [triangles]
    P, ends, tri = [], [], []; n = 0
    for R in polys:
        v = np.concatenate([W(r) for r in R]); e = np.cumsum([len(r) for r in R]); t = earcut.triangulate_float64(v.astype(np.float64), e.astype(np.uint32)); tri += (t + n).tolist(); P += np.round(v * 100).astype(int).ravel().tolist(); ends += (e + n).tolist(); n += len(v)
    return [P, ends, tri]
def prep(a):
    d, k = a; im = sheet(d, k); cm, cc = columns(im); return k, cc
def make(a):
    d, k, s, o, seeds = a; im = sheet(d, k); H, Wd = im.shape[:2]; out = outline(im, k); colm, _ = columns(im); colm &= out; wl = walls(im) & cv2.dilate(out, E(9)); org = orange(im)
    mpp = MPP * s; off = o * MPP; W = lambda p: np.asarray(p, float) * mpp + off; res = {'id': NAME[k]}
    hole = void(im) if k not in ('001', '002', '003') else np.zeros_like(out); hole[(colm | wl) > 0] = 0; hole &= wide(out, cv2.erode, 61); hole = mo(hole, cv2.MORPH_OPEN, Rk(25)); wl[colm > 0] = 0; wl = mo(wl, cv2.MORPH_OPEN, Rk(7)); low = np.zeros_like(wl); cells = []
    if k in ('004', '006', '008'):
        n, l, st, c = cv2.connectedComponentsWithStats(mo(org, cv2.MORPH_ERODE, Rk(3)), connectivity=4); every = np.zeros_like(org); lab = np.zeros(org.shape, np.int32)
        for i in range(1, n):
            x, y, w, h, A = st[i]
            if A * mpp * mpp < 3.2 or w < 60: continue
            t = np.pad((l[y:y + h, x:x + w] == i).astype(np.uint8), 2); cs, _ = cv2.findContours(t, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); q = max(cs, key=cv2.contourArea); t[:] = 0; cv2.drawContours(t, [q], -1, 1, -1); t = t[2:-2, 2:-2]; cells.append((i, (x, y, w, h), q[:, 0] + (x - 2, y - 2))); lab[y:y + h, x:x + w][t > 0] = len(cells)
        big = cv2.dilate(lab.astype(np.float32), Rk(13)).astype(np.int32); tmp = lab.astype(np.float32); tmp[lab == 0] = 1e6; small = cv2.erode(tmp, Rk(13)); small[small > 9e5] = 0; party = ((big != small) & (big > 0) & (small > 0)).astype(np.uint8); every = (lab > 0).astype(np.uint8)
        edge = every - cv2.erode(every, Rk(9)); solidpart = mo(party, cv2.MORPH_OPEN, Rk(7)); low = ((edge > 0) & (cv2.dilate(party, Rk(13)) == 0)).astype(np.uint8); wl |= solidpart; wl[colm > 0] = 0; low[(wl > 0) | (colm > 0)] = 0
    if k in ('001', '002', '003'): ring = out - cv2.erode(out, E(21)); wl |= ring; wl[colm > 0] = 0
    rail = cv2.dilate(hole, Rk(7)) - hole; rail[(wl | colm) > 0] = 0; low |= rail; out = wide(out, lambda a, e: mo(a, cv2.MORPH_OPEN, e), 61) & out
    wr, cr, lr, orr, hr = rings(wl, 2.2, 260), rings(colm, 4, 500), rings(low, 2.6, 200), rings(out & (1 - hole), 6 if k != '004' else 3, 4e4), rings(hole, 4, 2e4)
    # drawing with the shade of the walls laid over it
    sh = ((wl | colm) > 0).astype(np.float32); f = .5; sm = cv2.resize(sh, None, fx=f, fy=f, interpolation=cv2.INTER_AREA); px = mpp / f; ao = np.clip(cv2.GaussianBlur(sm, (0, 0), .22 / px) * 1.3, 0, 1); cast = np.zeros_like(sm); N = 14
    for i in range(1, N + 1): t = i / N; cast = np.maximum(cast, cv2.warpAffine(sm, np.float32([[1, 0, .62 * t / px], [0, 1, .48 * t / px]]), (sm.shape[1], sm.shape[0])) * (1 - .45 * t))
    cast = cv2.GaussianBlur(cast, (0, 0), .07 / px); shade = (1 - .30 * ao) * (1 - .42 * cast); shade = cv2.resize(shade, (Wd, H))
    ys, xs = np.where(out); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; tint = np.stack([shade ** 0.9, shade, shade ** 1.06], 2); pic = im.astype(np.float32); pic[pic.min(2) > 250] = (246, 249, 251); pic = (pic * tint)[y0:y1, x0:x1]; tw = 4096; th = int(round(tw * (y1 - y0) / (x1 - x0))); pic = cv2.resize(pic, (tw, th), interpolation=cv2.INTER_AREA)
    ok, b = cv2.imencode('.webp', np.clip(pic, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 80]); a0, a1 = W([x0, y0]), W([x1, y1]); res.update(box=[round(float(v), 3) for v in (*a0, *a1)], wall=solid(wr, W), col=solid(cr, W), low=solid(lr, W), slab=solid(orr, W), hole=solid(hr, W), img=base64.b64encode(b).decode())
    # apartments: everything reachable from the room label without crossing a wall or the passage
    units = []
    if seeds:
        B, G, R = [im[..., i].astype(int) for i in range(3)]; fill = (((R - B > 14) | ((R - G > 8) & (B - G > 8)) | ((G - B > 6) & (G - R > 2))) & (im.min(2) < 245)).astype(np.uint8)
        if k == '014': fill = ((R - B > 62) & (im.min(2) < 245)).astype(np.uint8)        # orange rooms only, not terraces and pools
        n = len(seeds); mark = np.zeros((H // 2 + 1, Wd // 2 + 1), np.int32); free = cv2.resize(mo(fill, cv2.MORPH_CLOSE, Rk(15)), (mark.shape[1], mark.shape[0]), interpolation=cv2.INTER_NEAREST); block = cv2.resize(cv2.dilate(wl | colm, Rk(3)), (mark.shape[1], mark.shape[0]), interpolation=cv2.INTER_NEAREST) > 0; free[block] = 0; free = free > 0
        import heapq; D = np.full(mark.shape, 1e9, np.float32); q = []
        for i, (num, x, y) in enumerate(seeds):
            p = ((np.array([x, y]) - o) / s / 2).astype(int); yy, xx = np.ogrid[:mark.shape[0], :mark.shape[1]]; hit = (abs(yy - p[1]) < 14) & (abs(xx - p[0]) < 14) & ~block; 
            for Y, X in zip(*np.where(hit)): D[Y, X] = 0; mark[Y, X] = i + 1; q.append((0., int(Y), int(X)))
        from collections import deque; q = deque(q)
        while q:
            dd, Y, X = q.popleft()
            for e, g in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                v, u = Y + e, X + g
                if 0 <= v < mark.shape[0] and 0 <= u < mark.shape[1] and free[v, u] and not mark[v, u]: mark[v, u] = mark[Y, X]; q.append((0., v, u))
        for i, (num, x, y) in enumerate(seeds):
            t = mo(mo((mark == i + 1).astype(np.uint8), cv2.MORPH_CLOSE, Rk(11)), cv2.MORPH_OPEN, Rk(7)); cs, _ = cv2.findContours(t, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea); units.append({'n': num, 'p': np.round(W(cv2.approxPolyDP(c, 2.5, True)[:, 0] * 2) * 100).astype(int).ravel().tolist(), 'at': [round(float(v), 2) for v in (x * MPP, y * MPP)], 'sq': round(float(cv2.contourArea(c)) * 4 * mpp * mpp / .092903)})
    for i, r, q in cells:
        x, y, w, h = r; M = cv2.distanceTransform(np.pad((lab[y:y + h, x:x + w] == cells.index((i, r, q)) + 1).astype(np.uint8), 1), cv2.DIST_L2, 5) if False else None; m = cv2.moments(q.astype(np.int32)); at = (m['m10'] / m['m00'], m['m01'] / m['m00']); units.append({'n': 0, 'p': np.round(W(cv2.approxPolyDP(q, 4, True)[:, 0]) * 100).astype(int).ravel().tolist(), 'at': [round(float(v), 2) for v in W(at)], 'sq': round(float(cv2.contourArea(q)) * mpp * mpp / .092903, 1), 'r': [int(v) for v in r]})
    res['units'] = units; return k, res, len(b), sum(len(x) for x in res['wall'][1:2]), len(res['wall'][0]) // 2

if __name__ == '__main__':
    d = sys.argv[1]; ks = sys.argv[2:] or list(NAME); S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'units.json')))
    with Pool(4) as p:
        cols = dict(p.map(prep, [(d, k) for k in set(ks + [REF])])); regs = p.starmap(register, [(cols[k], cols[REF]) for k in ks]); jobs = []
        for k, (s, o, n, t) in zip(ks, regs): print(k, 'scale %.4f' % s, 'columns matched', n, 'of', t, flush=True); jobs.append((d, k, s, np.array(o), S['seeds'].get(k, [])))
        read = S.get('shops', {})
        for k, r, n, a, b in p.imap_unordered(make, jobs, chunksize=1):
            f = r['id']
            for u in r['units']:
                if 'r' in u and f in read: u['n'], u['a'] = read[f].get('%d,%d' % (u['r'][0], u['r'][1]), [0, 0])
                u.pop('r', None)
            r['units'] = [u for u in r['units'] if u['n'] > 0]
            for u in r['units']: v = np.array(u['p'], np.float64).reshape(-1, 2); u['t'] = earcut.triangulate_float64(v, np.array([len(v)], np.uint32)).ravel().tolist()
            js = 'window.SOUK["f_%s"]=%s;' % (f, json.dumps(r, separators=(',', ':'))); open(f'{OUT}/f_{f}.js', 'w').write(js); print(f, 'image', n // 1024, 'KB, file', len(js) // 1024, 'KB, wall points', b, 'units', len(r['units']), flush=True)
