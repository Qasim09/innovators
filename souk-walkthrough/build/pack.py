"""Denoise the light bakes and pack everything for the web. Run: python pack.py tower city bed2 bed1 studio"""
import sys, re, pickle, numpy as np, base64, io, os
from PIL import Image
from scipy.ndimage import distance_transform_edt
from lib import WORK, OUT, pack
import denoise
VS = 3.0
def light(lm, name, meshes, size=None, q=88):
    fine = bool(re.match(r'a\d|w', name)); denoise.WIDE = .3 if fine and name[0] == 'w' else .13 if fine else 0; a = lm.astype(np.float32); a = strips(a, meshes) if name.startswith('a8') else a; rgb, cov = denoise.smooth(np.nan_to_num(a), meshes)
    ix = distance_transform_edt(~cov, return_distances=False, return_indices=True); rgb = water(rgb[ix[0], ix[1]], a, meshes)     # fill gaps so nothing bleeds
    d = np.clip(rgb, 0, None); scale = min(4.0 if fine else 6.0, float(np.percentile(d[cov].max(1), 99.6))); print(name, 'coverage', round(cov.mean(), 2), 'mean', d[cov].mean(0).round(3), 'scale', round(scale, 2))
    e = np.clip(d/scale, 0, 1); s = np.where(e <= .0031308, e*12.92, 1.055*e**(1/2.4)-.055)[::-1]
    im = Image.fromarray((s*255+.5).astype(np.uint8)); 
    if size: im = im.resize((size, size), Image.LANCZOS)
    # fine: no lossy compression, its blocks show up as patches on plain walls
    b = io.BytesIO(); im.save(b, 'WEBP', **(dict(lossless=True, quality=70, method=4) if fine else dict(quality=q, method=4))); open(f'{OUT}/data/{name}_lm.js', 'w').write(f'(self.SOUK=self.SOUK||{{}})["{name}_lm"]="{base64.b64encode(b.getvalue()).decode()}";\n'); print('  lightmap KB', len(b.getvalue())//1024); return scale
os.makedirs(OUT+'/data', exist_ok=True)
STAIR = ('w34', 'w67', 'w5', 'w8')
def stairtop(L):       # the shell of the storey above came down into the top of the stairwell: a lower ceiling over the far flight hides it, in the light of the faces it covers
    x0, x1, z0, z1, top, y = 58.17, 60., -40.66, -39.09, 3.2, 2.86
    for m in L:
        T = m['a'][:, :3][m['idx'].reshape(-1, 3)]; lo, hi = T.min(1), T.max(1); new = []
        if m['mat'] == 'plaster': k = (np.abs(lo-[x0, 2.85, z0]).max(1) < .03) & (np.abs(hi-[x1, top, z0]).max(1) < .03); to = lambda p: [p[0], p[1], z1]
        elif m['mat'] == 'ceil': k = (np.abs(lo[:, 1]-top) < .004) & (np.abs(hi[:, 1]-top) < .004) & (hi[:, 0] > x0-.02) & (lo[:, 0] < x1) & (hi[:, 2] < -36.2) & (lo[:, 2] < z1-.5); to = None; x1 = 62.5
        else: continue
        I = m['idx'].reshape(-1, 3)[k]
        if not len(I): print('  stairwell ceiling: nothing to patch in', m['mat']); continue
        if to: V = m['a'][I.ravel()].copy(); V[:, 2] = z1
        else:       # a plain quad, its light read off the ceiling above by its place
            A = m['a'][I[0]]; M = np.linalg.solve(np.c_[A[:, [0, 2]], np.ones(3)].astype(float), A[:, 6:10].astype(float)); Q = np.array([[x0, z0], [x1, z0], [x1, z1], [x0, z0], [x1, z1], [x0, z1]]); V = np.repeat(A[:1], 6, 0).copy(); V[:, 0] = Q[:, 0]; V[:, 1] = y; V[:, 2] = Q[:, 1]; V[:, 6:10] = np.c_[Q, np.ones(6)]@M
        n = len(m['a']); m['a'] = np.concatenate([m['a'], V.astype(m['a'].dtype)]); m['idx'] = np.concatenate([m['idx'].ravel(), np.arange(n, n+len(V))]).astype(np.uint32)
        print('  stairwell ceiling', m['mat'], len(V)//3)
def corners(lm, L):      # the wooden undersides round the atrium lie on top of each other at the corners and baked each other dark: carry on the light of the free part
    n = lm.shape[1]
    for m in L:
        if m['mat'] != 'soffit': continue
        I = m['idx'].reshape(-1, 3); P, U = m['a'][I][:, :, :3], m['a'][I][:, :, 8:10]*n; lo, hi = P.min(1), P.max(1); flat = (np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])[:, 1] < 0) & (hi[:, 1]-lo[:, 1] < .01) & (lo[:, 0] > 27) & (hi[:, 0] < 47.2) & (lo[:, 2] > -28.8) & (hi[:, 2] < -15.2) & ((hi-lo).max(1) > 12)
        for i in np.flatnonzero(flat)[::2]:
            (x0, y0), (x1, y1) = np.floor(U[i].min(0)).astype(int)-1, np.ceil(U[i].max(0)).astype(int)+2; k = int((x1-x0)*2.5/(hi[i]-lo[i]).max())+2; rows = lm[y0:y1]
            rows[:, x0:x0+k] = rows[:, x0+k:x0+k+6].mean(1, keepdims=True); rows[:, x1-k:x1] = rows[:, x1-k-6:x1-k].mean(1, keepdims=True)
    return lm
def strips(lm, L):      # penthouses: the ceiling of the terrace runs over the ceiling of the rooms along the walls and the two baked each other dark: fill those strips from the clean ceiling beside them
    from shapely.geometry import Polygon; from shapely.strtree import STRtree; from shapely import contains_xy; from shapely.ops import unary_union; from scipy.spatial import cKDTree
    S = lm.shape[0]; C = [m for m in L if m['mat'] == 'ceil']; pos, nor, hit, fac = denoise.raster(C, S); m = C[0]; T = np.concatenate([m['a'][:, :3][m['idx'].reshape(-1, 3)] for m in C]); c = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); low = np.ptp(T[:, :, 1], axis=1) < .002
    for h in np.unique(np.round(T[low & (c[:, 1] < 0)][:, 0, 1], 2)):
        D = np.flatnonzero(low & (c[:, 1] < 0) & (np.abs(T[:, 0, 1]-h) < .006) & (np.linalg.norm(c, axis=1) > 1e-5)); P = [Polygon(T[i][:, [0, 2]]).buffer(0) for i in D]; tree = STRtree(P); O = [o for a, p in enumerate(P) for b in tree.query(p) if b > a for o in [p.intersection(P[b])] if o.area > 1e-4]
        if not O: continue
        on = hit & (fac[:, :, 1] < -.9) & (np.abs(pos[:, :, 1]-h) < .006); Y, X = np.nonzero(on); Q = pos[Y, X][:, [0, 2]]; lum = np.nan_to_num(lm[Y, X, :3]).mean(1); bad = contains_xy(unary_union(O).buffer(.05), Q[:, 0], Q[:, 1]); ref = np.median(lum[~bad]); bad |= lum < .12*ref
        good = ~bad & (lum > .3*ref); d, k = cKDTree(Q[good]).query(Q[bad], 24); w = 1/(d+.02)[:, :, None]; lm[Y[bad], X[bad]] = (lm[Y[good], X[good]][k]*w).sum(1)/w.sum(1); print('  ceiling strips', round(sum(o.area for o in O), 2), 'm2,', int(bad.sum()), 'of', len(bad), 'texels filled')
    return lm
def water(rgb, raw, L):      # a pool is one even sheet: its light straight from the bake, softly blurred
    import cv2; n = raw.shape[0]
    for m in L:
        if m['mat'] != 'pool': continue
        k = np.zeros((n, n), np.uint8); U = np.round(m['a'][:, 8:10][m['idx'].reshape(-1, 3)]*n-.5).astype(np.int32)
        for t in U: cv2.fillConvexPoly(k, t, 1)
        r = np.nan_to_num(raw[:, :, :3]).astype(np.float32); ins = cv2.erode(k, np.ones((3, 3), np.uint8)).astype(np.float32); v = cv2.GaussianBlur(r*ins[:, :, None], (0, 0), 2.2)/np.maximum(cv2.GaussianBlur(ins, (0, 0), 2.2), 1e-4)[:, :, None]; out = cv2.dilate(k, np.ones((5, 5), np.uint8)) > 0; rgb[out] = v[out]
    return rgb
def leafs(L):
    for m in L:         # drop what these unlit materials never read, then merge equal corners
        a = m['a']; a[:, 10:13] /= VS; a[:, 3:10] = 0; m['a'], inv = np.unique(a, axis=0, return_inverse=True); m['idx'] = inv.ravel()[m['idx']].astype(np.uint32)
    return L
def old(u):            # --meta: keep the light already packed, only rooms and cameras changed
    import gzip, re, json; b = gzip.decompress(base64.b64decode(re.search(r'"([A-Za-z0-9+/=]{100,})"', open(f'{OUT}/data/{u}.js').read()).group(1))); n = int.from_bytes(b[:4], 'little'); return json.loads(b[4:4+n])['meta']['scale']
def twins(L):           # two upright panels in exactly the same plane flicker against each other: keep the larger one
    gone = 0
    for m in L:
        T = m['a'][:, :3][m['idx'].reshape(-1, 3)]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); ar = np.linalg.norm(n, axis=1)/2; n = n/np.maximum(ar[:, None]*2, 1e-9); ok = (ar > 1.5) & (np.abs(n[:, 1]) < .1) & (np.abs(n).max(1) > .9999)
        lo, hi = T.min(1).round(3), T.max(1).round(3); w = np.sort(hi-lo, axis=1); half = ok & (np.abs(w[:, 1]*w[:, 2]/2-ar) < .01*ar); J = np.flatnonzero(half); key = np.concatenate([n.round(), lo, hi], 1).round(3); drop = np.zeros(len(T), bool); full = {}
        for i in J: full.setdefault(tuple(key[i]), []).append(i)
        Q = [(k, v) for k, v in full.items() if len(v) == 2]
        for k, v in Q:
            a = np.array(k)
            for k2, v2 in Q:
                b = np.array(k2)
                if k != k2 and (a[:3] == b[:3]).all() and (b[3:6] <= a[3:6]+.002).all() and (b[6:] >= a[6:]-.002).all(): 
                    drop[v] = True; print('  twin panel', m['mat'], a[3:], 'inside', b[3:]); ax = int(np.argmax((b[6:]-b[3:6])-(a[6:]-a[3:6])))       # the shared part baked dark: take its light from the free part
                    V = np.unique(m['idx'].reshape(-1, 3)[v2]); x = m['a'][V, ax]; low = abs(a[3+ax]-b[3+ax]) < .01; end = b[3+ax] if low else b[6+ax]; at = (a[6+ax]+.12 if low else a[3+ax]-.12); A = np.c_[m['a'][V, :3], np.ones(len(V))]; F = np.linalg.lstsq(A, m['a'][V, 8:10], rcond=None)[0]
                    for i in V[np.abs(x-end) < .01]: q = np.r_[m['a'][i, :3].astype(float), 1.]; q[ax] = at; m['a'][i, 8:10] = q@F
                    break
        m['idx'] = m['idx'].reshape(-1, 3)[~drop].ravel(); gone += drop.sum()
    return L
for u in [a for a in sys.argv[1:] if a[0] != '-']:
    if '--meta' in sys.argv and u == 'tower': pack('tower', twins(pickle.load(open(f'{WORK}/tower.pkl', 'rb'))['main']), dict(scale=old('tower'))); continue
    if '--meta' in sys.argv: p = pickle.load(open(f'{WORK}/{u}.pkl', 'rb')); u in STAIR and stairtop(p['main']); pack(u, p['main'], dict(p['meta'], scale=old(u))); continue
    if u == 'city': pack('city', pickle.load(open(WORK+'/city.pkl', 'rb')), dict(vs=VS), vcol=True, uv=False); continue
    z = np.load(f'{WORK}/{u}.npz'); p = pickle.load(open(f'{WORK}/{u}.pkl', 'rb'))
    if u == 'tower':
        s1, s2 = light(corners(z['lm'].copy(), p['main']), 'tower', p['main']), light(z['ls'], 'site', p['site']); pack('tower', twins(p['main']), dict(scale=s1)); pack('site', p['site'], dict(scale=s2)); pack('trees', leafs(p['leaf']), dict(vs=VS), vcol=True, uv=False, tex=False)
    else:
        s = light(z['lm'], u, p['main'], q=90); u in STAIR and stairtop(p['main']); pack(u, p['main'], dict(p['meta'], scale=s)); pack(u+'_leaf', leafs(p['leaf']), dict(vs=VS), vcol=True, uv=False, tex=False)
