"""Reads one apartment floor of the V7 set room by room: walls, doors (with their swing), windows, rooms and their names.
   python rooms.py <dir with im-010.png> [34|67|5|8]  ->  rooms<floor>.json   (positions in metres on the 5th floor sheet, like data/f_34.js)
   --look also writes the reading over the drawing, to check it by eye"""
import cv2, numpy as np, sys, json, math, os
import plans
import re
FL = next((a for a in sys.argv[2:] if a[0] != '-'), '34'); K = {v: k for k, v in plans.NAME.items()}[FL]; HERE = os.path.dirname(os.path.abspath(__file__)); DIR = (0, 90, 34.7, 124.7, 97.6, 172.9)      # the directions walls run in
mo = cv2.morphologyEx; Rk = lambda w, h=None: np.ones((h or w, w), np.uint8)
def load(d):
    im = plans.sheet(d, K); ref = plans.sheet(d, '011')
    if K == '011': s, o = 1., np.zeros(2); fit(s * plans.MPP, o); return im, plans.MPP, o
    s, o, n, t = plans.register(plans.columns(im)[1], plans.columns(ref)[1]); fit(plans.MPP * s, o * plans.MPP); return im, plans.MPP * s, o * plans.MPP
# positions noted by hand are in pixels of the 3rd/4th floor sheet; every other sheet is laid on it
def fit(mpp, off):
    global SC, SH
    if FL == '34': SC, SH = 1., np.zeros(2); return
    D = json.load(open(HERE + '/rooms34.json')); SC = D['mpp'] / mpp; SH = (np.array(D['off']) - off) / mpp
to = lambda p: (np.asarray(p, float) * SC + SH).tolist()          # 3rd/4th floor sheet -> this sheet
un = lambda x, y: ((x - SH[0]) / SC / 3.881, (y - SH[1]) / SC / 3.881)
def rot(m, a, inv=False, shape=None):        # turn a mask by a degrees about its middle on a canvas that holds it
    h, w = m.shape; D = int(math.hypot(h, w)) + 8; A = cv2.getRotationMatrix2D((w / 2, h / 2), a, 1); A[:, 2] += (D / 2 - w / 2, D / 2 - h / 2)
    return cv2.warpAffine(m, A, (D, D), flags=cv2.INTER_NEAREST), A
def gaps(w, mpp, ang, lo=.5, hi=4.6):
    """straight breaks in walls that run at this angle: [(x0, y0, x1, y1, thickness)] in sheet pixels"""
    r, A = rot(w, ang); q = int(.20 / mpp); H = mo(r, cv2.MORPH_OPEN, Rk(q, 1)); live = []; done = []
    for y in range(r.shape[0]):         # follow each break from row to row; its two ends must stay put
        nxt = []
        if H[y].any():
            d = np.diff(np.concatenate([[0], r[y].astype(int), [0]])); a = np.flatnonzero(d == 1); b = np.flatnonzero(d == -1)
            for i in range(len(a) - 1):
                g0, g1 = int(b[i]), int(a[i + 1]); L = (g1 - g0) * mpp
                if not (lo < L < hi and (H[y, g0 - 1] or H[y, g1])): continue
                t = next((t for t in live if abs(t[0] - g0) < 5 and abs(t[1] - g1) < 5), None)
                if t: live.remove(t); t[0], t[1] = g0, g1; t[3] = y; t[4].append((g0, g1))
                else: t = [g0, g1, y, y, [(g0, g1)]]
                nxt.append(t)
        done += live; live = nxt
    inv = cv2.invertAffineTransform(A); res = []
    for _, _, y0, y1, R in done:
        h = y1 - y0 + 1; g0, g1 = np.median(np.array(R), 0); W = g1 - g0
        if h * mpp > .42 or h * mpp < .05 or W < 1.6 * h: continue
        p = inv @ np.array([[g0, (y0 + y1) / 2, 1], [g1, (y0 + y1) / 2, 1]]).T; res.append([*p[:, 0], *p[:, 1], h])
    return res
def openings(im, mpp, w):
    """every door, window and plain opening, told apart by what is drawn in the break"""
    G = []; out = []; H, W = w.shape; at = lambda m, x, y: m[np.clip(np.round(y).astype(int), 0, H - 1), np.clip(np.round(x).astype(int), 0, W - 1)]
    for a in DIR:
        for g in gaps(w, mpp, a):
            X, Y = un((g[0] + g[2]) / 2, (g[1] + g[3]) / 2)
            if any(math.hypot(X - q[1], Y - q[2]) < 3.6 for q in G): continue
            left = (Y - 900 < -(X - 310) * 1.4436 and X < 640 and 300 < Y < 900) or (X < 300 and 760 < Y < 900); d = -(X - 690) * 1.4436 - (Y - 455)
            wing = left or (470 < Y < 800 and X < 660 and 0 < d < 60); right = X > 1690 and abs(X - (1870 - (Y - 245) * .134)) < 16; top = Y < 180 and 600 < X < 1180 and abs(Y - (98 - (X - 650) * .1245)) < 16
            if (a in (34.7, 124.7) and not wing) or (a in (0, 90) and left) or (a == 97.6) != right and (a == 97.6 or a == 90) or (a == 172.9) != top and (a == 172.9 or a == 0): continue
            G.append((g, X, Y))
    for g, X, Y in G:
        x0, y0, x1, y1, h = g; L = math.hypot(x1 - x0, y1 - y0); u = np.array([x1 - x0, y1 - y0]) / L; n = np.array([-u[1], u[0]]); t = np.linspace(.15, .85, 60) * L; e = np.arange(-h * .8, h * .8 + 1)
        v = at(im, x0 + t[:, None] * u[0] + e * n[0], y0 + t[:, None] * u[1] + e * n[1]).astype(int).min(2); dark = (v < np.median(v, 1)[:, None] - 14).mean(0); lines = int((np.diff((dark > .6).astype(int)) == 1).sum())
        side = lambda q: (x0 + t * u[0] + q * n[0], y0 + t * u[1] + q * n[1])
        if max(at(w, *side(q)).mean() for q in (-24, -18, -12, 12, 18, 24)) > .5 or (lines < 2 and L * mpp > 1.35): continue        # runs beside a wall, or plain empty space
        out.append(dict(p=[[x0, y0], [x1, y1]], t=h, k='win' if lines > 1 else 'door'))
    return out
# ---- what the reader cannot settle alone, checked against the drawing by eye. Sheet position / 3.881
M = lambda *a: [[x * 3.881, y * 3.881] for x, y in a]; A = lambda *a: [[2250 + x * 2.031, 20 + y * 2.031] for x, y in a]; C = lambda *a: [[600 + x * 1.831, 1150 + y * 1.831] for x, y in a]; E = lambda *a: [[5100 + x * 1.625, 1900 + y * 1.625] for x, y in a]; B = lambda *a: [[5200 + x * 1.4375, 20 + y * 1.4375] for x, y in a]; D = lambda *a: [[2700 + x * 1.625, 2900 + y * 1.625] for x, y in a]
FALSE34 = C((628, 1514)) + A((68, 293)) + B((639, 730)); PLAIN34 = C((653, 536), (247, 1418)) + B((502, 737)) + E((505, 515), (505, 700), (505, 915), (547, 562))
MORE34 = [(C((563, 1521), (668, 1521)), 'win'), (C((713, 66), (652, 153)), 'win'), (C((600, 230), (540, 318)), 'win'), (C((485, 395), (424, 485)), 'win'), (C((371, 560), (309, 650)), 'win'), (C((1177, 843), (1177, 982)), 'win'), (C((56, 1318), (74, 1345), (92, 1370)), 'win'), (C((95, 1374), (140, 1430), (198, 1475)), 'win'), (C((262, 1503), (325, 1516), (380, 1521), (470, 1521)), 'win'), (C((762, 1521), (790, 1521)), 'win'), (C((885, 262), (908, 281)), 'win'), (C((540, 725), (565, 745)), 'win'), (C((327, 1070), (352, 1087)), 'win'),
  (C((1035, 430), (1000, 480)), 'door'), (C((683, 935), (648, 988)), 'door'), (C((247, 1306), (247, 1350)), 'door'), (C((398, 912), (361, 963)), 'open'), (A((97, 232), (77, 262)), 'win'), (A((1273, 256), (1273, 303)), 'door'), (A((1573, 303), (1573, 328)), 'win'), (E((605, 322), (632, 322)), 'win'), (E((838, 317), (855, 317)), 'win'), (E((838, 832), (856, 832)), 'win'), (E((183, 488), (183, 645)), 'win'), (E((1071, 1342), (1056, 1440)), 'win'), (B((138, 1053), (138, 1232)), 'win'), (B((1424, 755), (1405, 885)), 'win'),
  (B((1160, 74), (1338, 74)), 'glaze'), (B((1494, 196), (1470, 374)), 'glaze'), (B((1463, 436), (1434, 640)), 'glaze'), (C((928, 1517), (1068, 1517)), 'glaze'), (M((503, 303), (542, 250)), 'glaze'), (M((709, 394), (709, 463)), 'rail'), (M((719, 775), (791, 775)), 'rail')]
THICK34 = [B((1012, 66), (1028, 66), (1028, 478), (1012, 478)), B((1012, 66), (1160, 66), (1160, 82), (1012, 82)), B((1338, 66), (1480, 66), (1480, 82), (1338, 82)), B((1501, 105), (1517, 105), (1502, 197), (1487, 195)), B((1463, 373), (1479, 375), (1470, 437), (1454, 435)), B((1427, 638), (1443, 640), (1440, 660), (1424, 658)), D((30, 352), (46, 352), (46, 898), (30, 898)), C((820, 1510), (928, 1510), (928, 1525), (820, 1525)), C((1068, 1510), (1190, 1510), (1190, 1525), (1068, 1525)), A((1103, 46), (1140, 46), (1140, 56), (1103, 56))]
LIFT = [M((709, 328), (787, 328), (787, 394), (709, 394)), M((584, 893), (668, 893), (668, 966), (584, 966)), M((1762, 78), (1841, 78), (1841, 156), (1762, 156))]
from sheets import READ, FIX
SAYS = FIX[FL].get('says', {})
if FL == '34': FALSE, PLAIN, MORE, THICK = FALSE34, PLAIN34, MORE34, THICK34
else: FALSE, PLAIN, MORE, THICK, LIFT = READ(FL, M, MORE34, THICK34, LIFT)
def snap(r, mpp):        # straight edges: pull every edge onto the direction it was drawn in
    n = len(r); e = np.roll(r, -1, 0) - r; L = np.hypot(*e.T); a = np.degrees(np.arctan2(e[:, 1], e[:, 0])) % 180; ln = []
    for i in range(n):
        d = min(DIR, key=lambda q: min(abs(a[i] - q), 180 - abs(a[i] - q))); off = min(abs(a[i] - d), 180 - abs(a[i] - d)); tol = 2.5 if L[i] * mpp > .6 else 9 if L[i] * mpp > .07 else 30
        q = math.radians(d if off < tol else a[i]); m = (r[i] + r[(i + 1) % n]) / 2; ln.append((math.cos(q), math.sin(q), m))
    out = []
    for i in range(n):
        (c0, s0, p), (c1, s1, q) = ln[i - 1], ln[i]; det = c0 * s1 - s0 * c1
        if abs(det) < .25: out.append(r[i].astype(float)); continue
        t = ((q[0] - p[0]) * s1 - (q[1] - p[1]) * c1) / det; v = p + t * np.array([c0, s0]); out.append(v if np.hypot(*(v - r[i])) * mpp < .06 else r[i].astype(float))
    return np.array(out)
def swing(im, p):        # [hinge end, side]: the quarter circle that is really drawn
    (x0, y0), (x1, y1) = p; L = math.hypot(x1 - x0, y1 - y0); u = np.array([x1 - x0, y1 - y0]) / L; n = np.array([-u[1], u[0]]); best = (-1,)
    for h in (0, 1):
        for s in (-1, 1):
            o = np.array(p[h]); d = u if h == 0 else -u; sc = 0
            for r in np.linspace(.86, 1.06, 11) * L:
                t = np.radians(np.linspace(12, 78, 70)); q = o + r * (np.cos(t)[:, None] * d + np.sin(t)[:, None] * s * n); v = [im[int(b), int(a)].astype(int) for a, b in q]; i = [im[int(b), int(a)].astype(int) for a, b in o + (r - 7) * (np.cos(t)[:, None] * d + np.sin(t)[:, None] * s * n)]
                sc = max(sc, np.mean([np.abs(a - b).max() > 22 for a, b in zip(v, i)]))
            best = max(best, (sc, h, s))
    return [best[1], best[2], round(float(best[0]), 2)]
def tidy(q):        # the small half sign is often read as a figure
    q = re.sub(r"(10|9|7|5|3|1)1[½/]", r"\1½", q.replace("11½", "1½").replace("11/", "1½")); m = re.findall(r"(\d+)'?-?(\d+½?|)", q)[:2]; return ' × '.join("%s'-%s\"" % (a, b or '0') for a, b in m)
def look(im, l, cen, wl, col, O, R, who, top, cells, skip):
    o = (im * .55 + 110).clip(0, 255).astype(np.uint8); rnd = np.random.RandomState(3)
    T = np.zeros((l.max() + 1, 3), np.float32); on = np.zeros(l.max() + 1, bool)
    for i in cells:
        if i not in skip: T[i] = rnd.randint(60, 255, 3); on[i] = True
    k = on[l]; o[k] = (o[k] * .6 + T[l[k]] * .4).astype(np.uint8)
    o[wl > 0] = (60, 60, 60); o[col > 0] = (0, 0, 0); C_ = dict(win=(255, 90, 0), door=(0, 0, 255), entry=(220, 0, 220), open=(0, 190, 0), vent=(150, 150, 0), glaze=(255, 200, 0), rail=(0, 200, 255))
    for q in O:
        cv2.polylines(o, [np.array(q['p']).round().astype(np.int32)], False, C_[q['k']], 14)
    for i in cells:
        if i in skip: continue
        y, x = [int(v) for v in cen[i][::-1]]; cv2.putText(o, '%s %s' % (who.get(top(i), '?'), R[i]['type']), (x - 90, y), 0, 1.3, (0, 0, 120), 4)
    cv2.imwrite('/tmp/souk-work/look_%s.png' % FL, o)
def main(d):
    im, mpp, off = load(d); FALSE_, PLAIN_, THICK_, SHAFT = to(FALSE) if FALSE else [], to(PLAIN) if PLAIN else [], [to(p) for p in THICK], [to(p) for p in LIFT]; MORE_ = [(to(p), k) for p, k in MORE]; wl = plans.walls(im); col, _ = plans.columns(im); w = ((wl | col) > 0).astype(np.uint8); H, W = wl.shape
    O = openings(im, mpp, w); near = lambda o, L: any(math.hypot(np.mean([p[0] for p in o['p']]) - q[0], np.mean([p[1] for p in o['p']]) - q[1]) < 30 for q in L)
    O = [dict(o, k='open' if near(o, PLAIN_) else o['k']) for o in O if not near(o, FALSE_)] + [dict(p=p, t=13, k=k) for p, k in MORE_]
    for p in THICK_: cv2.fillPoly(wl, [np.array(p).round().astype(np.int32)], 1)
    for p in FIX[FL].get('wipe', []): cv2.fillPoly(wl, [np.array(to(M(*p))).round().astype(np.int32)], 0)
    s = np.zeros_like(wl); sh = np.zeros_like(wl)
    for o in O: cv2.polylines(s, [np.array(o['p']).round().astype(np.int32)], False, 1, int(max(10, o['t'])))
    if FL != '34':        # an opening added by hand where the reader had taken the whole stretch for wall
        for p, k in MORE_: m_ = np.zeros_like(wl); cv2.polylines(m_, [np.array(p).round().astype(np.int32)], False, 1, 24); q_ = np.array([p[0], p[-1]], float); d_ = (q_[1] - q_[0]) / np.hypot(*(q_[1] - q_[0])); e_ = np.zeros_like(wl); cv2.fillPoly(e_, [np.array([q_[0] + n_ for n_ in (np.array([-d_[1], d_[0]]) * 14, -np.array([-d_[1], d_[0]]) * 14)] + [q_[1] - n_ for n_ in (np.array([-d_[1], d_[0]]) * 14, -np.array([-d_[1], d_[0]]) * 14)]).round().astype(np.int32)], 1); wl[(m_ > 0) & (e_ > 0)] = 0
    for p in SHAFT: cv2.fillPoly(sh, [np.array(p).round().astype(np.int32)], 1)
    raw = np.pad(((wl | col | s | sh) > 0).astype(np.uint8), 40); tilt = np.zeros((35, 35), np.uint8); cv2.fillPoly(tilt, [np.round(cv2.boxPoints(((17, 17), (22, 22), 34.7))).astype(np.int32)], 1); wing = np.zeros_like(wl); cv2.fillPoly(wing, [np.array(to(M((498, 296), (645, 392), (312, 872), (178, 782)))).astype(np.int32)], 1)
    block = np.where(np.pad(wing, 40) > 0, mo(raw, cv2.MORPH_CLOSE, tilt), mo(raw, cv2.MORPH_CLOSE, Rk(23)))[40:-40, 40:-40]; wl |= ((block > 0) & (s == 0) & (col == 0) & (sh == 0)).astype(np.uint8); wl[sh > 0] = 0; wl = mo(wl, cv2.MORPH_OPEN, Rk(5))
    n, l, st, cen = cv2.connectedComponentsWithStats(1 - block, connectivity=4); cells = [i for i in range(1, n) if st[i, 4] * mpp * mpp > .5]; OUTS = int(l[5, 5]); at = lambda x, y: int(l[tuple(int(v) for v in to((x * 3.881, y * 3.881))[::-1])]); HALL = at(1130, 209); YARD = at(1090, 620); print('hall', HALL, 'courtyard', YARD, 'outside', OUTS, 'cells', len(cells))
    for o in O:
        p = np.array(o['p']); m = p.mean(0) if len(p) == 2 else p[len(p) // 2]; u = p[-1] - p[0]; u = u / np.hypot(*u); nn = np.array([-u[1], u[0]]); o['r'] = []
        for e in (-1, 1): o['r'].append(next((h for h in (int(l[min(max(int(round(q[1])), 0), H - 1), min(max(int(round(q[0])), 0), W - 1)]) for q in (m + nn * e * k for k in range(12, 64, 4))) if h), 0))
    from rapidocr import RapidOCR; eng = RapidOCR(); R = {}; cache = '/tmp/souk-work/labels_%s.json' % FL; seen = json.load(open(cache)) if os.path.exists(cache) else {}
    for i in cells:
        if i in (OUTS, HALL, YARD): continue
        x, y, ww, hh = st[i, :4]; X, Y = un(x + ww / 2, y + hh / 2); wing = X < 640 and 300 < Y < 895 and X + .7 * Y < 1000
        m = cv2.dilate((l[y:y + hh, x:x + ww] == i).astype(np.uint8), Rk(9)); c = im[y:y + hh, x:x + ww].copy(); c[m == 0] = 255; c = cv2.copyMakeBorder(c, 60, 60, 60, 60, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        if wing: h2, w2 = c.shape[:2]; q = int(math.hypot(h2, w2)); AA = cv2.getRotationMatrix2D((w2 / 2, h2 / 2), -55, 1); AA[:, 2] += (q / 2 - w2 / 2, q / 2 - h2 / 2); c = cv2.warpAffine(c, AA, (q, q), borderValue=(255, 255, 255))
        q = f'{x},{y},{ww},{hh}'
        if q not in seen: seen[q] = [s.replace('–', '-') for s in (eng(c).txts or [])]
        R[i] = dict(t=seen[q], wing=wing)
    json.dump(seen, open(cache, 'w'))
    TYPE = (('DUCT', 'duct'), ('BATH', 'bath'), ('LOUNGE', 'lounge'), ('GARBAGE', 'store'), ('SERVICES', 'store'), ('ROOM', 'bed'), ('KIT', 'kitchen'), ('DRESS', 'dress'))
    for i, r in R.items(): r['type'] = next((v for k, v in TYPE if any(k in q.upper() for q in r['t'])), 'nook'); r['dims'] = [tidy(q) for q in r['t'] if re.search(r"\d.*[xX]\d", q)]
    par = {i: i for i in cells}
    def top(i):
        while par[i] != i: i = par[i]
        return i
    for o in O:
        a, b = o['r']; ty = [R[q]['type'] if q in R else '' for q in (a, b)]
        if 'duct' in ty: o['k'] = 'vent'
        elif o['k'] in ('glaze', 'rail'): pass
        elif OUTS in (a, b) or YARD in (a, b): o['k'] = 'win'
        elif HALL in (a, b): o['k'] = 'entry'
        elif o['k'] == 'win': o['k'] = 'open'
        if o['k'] in ('door', 'open') and a in par and b in par: par[top(a)] = top(b)
    seeds = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'units.json')))['seeds'][K]; who = {}
    for num, x, y in seeds:
        p = (np.array([x, y]) * plans.MPP - off) / mpp; c = int(l[int(p[1]), int(p[0])]); who[top(c)] = num
    w2m = lambda p: np.round(np.asarray(p, float) * mpp + off, 4).tolist()
    res = dict(walls=[[w2m(snap(r, mpp)) for r in q] for q in plans.rings(wl, 2.2, 150)], cols=[w2m(cv2.boxPoints(cv2.minAreaRect(q[0]))) for q in plans.rings(col, 4, 500)], shafts=[w2m(p) for p in SHAFT],
        open=[dict(p=w2m(o['p']), t=round(max(10, o['t']) * mpp, 3), k=o['k'], r=o['r'], **(dict(s=swing(im, o['p'])) if o['k'] in ('door', 'entry') else {})) for o in O], rooms=[], hall=HALL, yard=YARD, out=OUTS, mpp=float(mpp), off=[float(t) for t in off])
    for i in cells:
        if i == OUTS: continue
        q = plans.rings((l == i).astype(np.uint8), 2.2, 300); q = max(q, key=lambda a: cv2.contourArea(a[0].astype(np.int32))); r = R.get(i, dict(type='hall' if i == HALL else 'yard', dims=[], wing=False)); res['rooms'].append(dict(id=i, unit=who.get(top(i), 0), type=r['type'], dims=r['dims'], a=34.7 if r['wing'] else 0, area=round(float(st[i, 4] * mpp * mpp), 2), poly=[w2m(snap(a, mpp)) for a in q]))
    for r in res['rooms']: r['type'], r['dims'] = SAYS.get((r['unit'], r['type'], round(r['area'])), SAYS.get((r['unit'], r['type']), (r['type'], r['dims'])))
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rooms%s.json' % FL), 'w'), separators=(',', ':'))
    print('weak swings', [(o['s'], np.round(np.mean(o['p'], 0), 1).tolist()) for o in res['open'] if 's' in o and o['s'][2] < .5])
    for u in sorted({q[0] for q in seeds}): print(u, [(r['type'], r['area'], r['dims']) for r in res['rooms'] if r['unit'] == u])
    if '--look' in sys.argv: look(im, l, cen, wl, col, O, R, who, top, cells, (OUTS, HALL, YARD))
    print('left over', [(r['type'], r['id'], r['area']) for r in res['rooms'] if not r['unit'] and r['type'] != 'duct'], {k: sum(o['k'] == k for o in res['open']) for k in ('entry', 'door', 'open', 'win', 'vent', 'glaze', 'rail')})
if __name__ == '__main__': main(sys.argv[1])
