"""Lightmap denoiser that works in the room, not in the texture: each texel is averaged with its neighbours in 3D that face the same way,
so noise and seams disappear across thousands of small islands while shadow edges stay."""
import numpy as np
from scipy.spatial import cKDTree
def raster(meshes, size):
    pos = np.zeros((size, size, 3), np.float32); nor = np.zeros((size, size, 3), np.float32); hit = np.zeros((size, size), bool); fac = np.zeros((size, size, 3), np.float32)      # fac: the way the face itself points, without the soft shading of rounded edges
    for m in meshes:
        A, I = m['a'], m['idx'].reshape(-1, 3); uv = A[:, 8:10]*size-.5; T = uv[I]; P = A[:, :3][I]; N = A[:, 3:6][I]
        lo = np.floor(T.min(1)-.6).astype(int).clip(0, size-1); hi = np.ceil(T.max(1)+.6).astype(int).clip(0, size-1)
        a = T[:, 1]-T[:, 0]; b = T[:, 2]-T[:, 0]; D = a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0]; D = np.where(np.abs(D) < 1e-9, 1e-9, D); L = np.sqrt(np.maximum((a**2).sum(1), (b**2).sum(1)))
        G = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-12); G = np.where((G*N.sum(1)).sum(1, keepdims=True) < 0, -G, G)
        for t in range(len(I)):
            x0, y0 = lo[t]; x1, y1 = hi[t]; X = np.arange(x0, x1+1)-T[t, 0, 0]; Y = (np.arange(y0, y1+1)-T[t, 0, 1])[:, None]
            u = (X*b[t, 1]-Y*b[t, 0])/D[t]; v = (Y*a[t, 0]-X*a[t, 1])/D[t]; e = .75*max(1, L[t])/abs(D[t])**.5/max(abs(D[t])**.5, 1)*1.0 if abs(D[t]) > .5 else 9
            k = (u > -e) & (v > -e) & (u+v < 1+e) & ~hit[y0:y1+1, x0:x1+1]
            if not k.any(): continue
            uu = np.clip(np.broadcast_to(u, k.shape)[k], 0, 1)[:, None]; vv = np.clip(np.broadcast_to(v, k.shape)[k], 0, 1)[:, None]; w = 1-uu-vv
            s = np.s_[y0:y1+1, x0:x1+1]; pos[s][k] = w*P[t, 0]+uu*P[t, 1]+vv*P[t, 2]; nor[s][k] = w*N[t, 0]+uu*N[t, 1]+vv*N[t, 2]; fac[s][k] = G[t]; hit[s] |= k
    return pos, nor, hit, fac
def pieces(g, Q, step=.2):
    """split groups of points into connected pieces: cells of the given size that touch, also at a corner"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    c = np.floor((Q-Q.min(0))/step).astype(np.int64)+1; key = (g.astype(np.int64)*4096+c[:, 0])*4096+c[:, 1]; u, j = np.unique(key, return_inverse=True); A, B = [], []
    for d in (1, 4096, 4097, 4095): k = np.searchsorted(u, u+d); ok = (k < len(u)) & (u[np.minimum(k, len(u)-1)] == u+d); A.append(np.flatnonzero(ok)); B.append(k[ok])
    A, B = np.concatenate(A), np.concatenate(B); return connected_components(coo_matrix((np.ones(len(A)), (A, B)), (len(u),)*2), directed=False)[1][j.ravel()]
def flats(P, N, C, I):
    """Walls, floors, ceilings and table tops: every flat surface is laid out as one picture and cleaned with Open Image Denoise,
    so the light runs evenly over a whole wall. Returns the clean light and which texels were done."""
    import pyoidn
    from scipy.ndimage import map_coordinates, gaussian_filter
    out = np.zeros_like(C); done = np.zeros(len(P), bool); q = np.round(N*50); off = (P*N).sum(1); _, way = np.unique(q.astype(np.int64), axis=0, return_inverse=True); way = way.ravel()
    o = np.lexsort((off, way)); inv = np.empty(len(P), np.int64); inv[o] = np.cumsum((np.diff(way[o], prepend=-1) != 0) | (np.diff(off[o], prepend=-99) > .0015))-1; cnt = np.bincount(inv)      # one group per plane: same facing, and no gap between their depths
    if WIDE:          # a big storey has many unrelated things in one plane, a shelf here and a wall forty metres on: every connected piece is its own picture
        ax = np.abs(N).argmax(1); Q = np.where(ax[:, None] == 0, P[:, [1, 2]], np.where(ax[:, None] == 1, P[:, [0, 2]], P[:, [0, 1]])); inv = pieces(inv, Q); cnt = np.bincount(inv)
    order = np.argsort(inv, kind='stable'); start = np.concatenate([[0], np.cumsum(cnt)])
    clean = lambda a: np.maximum(pyoidn.denoise(np.ascontiguousarray(a, np.float32), hdr=True, filter_type='RTLightmap') if LM else pyoidn.denoise(np.ascontiguousarray(a, np.float32), hdr=True), 0)
    far_ = WIDE > .2; arc = cKDTree(P[bent(N) & (np.abs(N[:, 1]) < .3) & tall(P, N)][::3]) if far_ else None
    for g in np.flatnonzero(cnt > (70 if WIDE else 250)):
        t = order[start[g]:start[g+1]]; p = P[t]; n = N[t[0]]; a = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0]); a /= np.linalg.norm(a); b = np.cross(n, a); q2 = np.stack([p@a, p@b], 1); lo = q2.min(0); ext = np.ptp(q2, axis=0)
        post = WIDE and not far_ and abs(n[1]) < .3 and ext[1] > 1.2 and ext[0] < .45          # the narrow end of a wall, or a slim pillar
        if ext.min() < (.05 if post else .10): continue
        if far_ and abs(n[1]) < .5 and (ext.min() < .62 and len(t) > 250 or (ext.min() < 1.5 and (bent(n) or arc.query(p[::4])[0].min() < .10))): continue        # strips of a curved wall are blended into each other below
        tree = cKDTree(q2); gap = lambda a: tree.query(a, k=6, workers=-1)[0][:, 5]/1.42; d = gap(q2[::max(1, len(q2)//4000)]) if WIDE else tree.query(q2[::max(1, len(q2)//4000)], k=2, workers=-1)[0][:, 1]; h = float(np.clip(np.median(d), .006, .6 if far_ else .2)); 
        if len(t) < 250 and h < (.12 if far_ else .05) and not post: continue
        w, hh = (np.ceil(ext/h).astype(int)+17)
        if w*hh > 9e6 and not far_: continue
        if w*hh > 9e6: h *= (w*hh/8e6)**.5; w, hh = (np.ceil(ext/h).astype(int)+17)
        X, Y = np.meshgrid((np.arange(w)-8)*h+lo[0], (np.arange(hh)-8)*h+lo[1]); near, j = tree.query(np.stack([X.ravel(), Y.ravel()], 1), workers=-1); real = near.reshape(hh, w) < h*.9; rough = None
        if WIDE: sp = np.minimum(gap(q2), .5)[j].reshape(hh, w); real |= near.reshape(hh, w) < sp*.75; rough = real & (sp > (.12 if far_ else .05))     # outside walls have far coarser light than the passages in the same plane
        at = (q2-lo)/h+8; res = 0
        for src, soft in ((C, 0), (I, .05)):
            pic = src[t][j].reshape(hh, w, 3)
            if WIDE:        # lone bright samples would be left over as sparkles
                for _ in range(2): v = pic.mean(-1); pic = pic*np.minimum(1, (3.5*gaussian_filter(v, 2.5)+.01)/np.maximum(v, 1e-5))[..., None]
            im = clean(pic)
            if soft and not WIDE: im = gaussian_filter(im, (soft/h, soft/h, 0), mode='nearest')
            elif WIDE and soft: im = spread(im, real, max(WIDE/h, 2.5))
            elif WIDE:      # lamps: soft areas are evened out, real shadow edges stay
                lo_ = spread(im, real, max(WIDE*.55/h, 1.6 if far_ else .8)); m0, m1 = im.mean(-1), lo_.mean(-1); e = gaussian_filter(np.abs(m0-m1), 1.6)/(m1+.04); raw = pic.mean(-1); far = max(WIDE*.55/h, .8); grain = np.sqrt(np.maximum(gaussian_filter(raw**2, far)-gaussian_filter(raw, far)**2, 0))/(m1+.04)*.34; k = np.clip((e-.14-grain)/.22, 0, 1)[..., None]; im = lo_*(1-k)+im*k
            if WIDE and not far_:          # a few bright dots can survive in very grainy light: anything small that is brighter than its surroundings is brought down
                from scipy.ndimage import median_filter
                for _ in range(2): v = im.mean(-1); im = im*np.minimum(1, (1.12*median_filter(v, 9)+.004)/np.maximum(v, 1e-5))[..., None]
            if far_ and abs(n[1]) < .3 and min(im.shape[:2]) > 24:          # and small dark marks on a big plain wall are filled in
                from scipy.ndimage import median_filter
                for _ in range(2): v = im.mean(-1); im = im*np.maximum(1, np.minimum(.9*median_filter(v, 11)/np.maximum(v, 1e-4), 6))[..., None]
            if WIDE and not far_ and abs(n[1]) < .3:          # a low strip along a wall, such as the marble above a worktop: too few samples in its height, so the light is evened out along it
                from scipy.ndimage import label, find_objects
                lab, _ = label(real)
                for i, box in enumerate(find_objects(lab), 1):
                    if (box[0].stop-box[0].start)*h < .8 and (box[1].stop-box[1].start)*h > 1.1: m_ = lab[box] == i; im[box] = np.where(m_[..., None], spread(im[box], m_, (.035/h, .3/h)), im[box])
            if post: im = spread(im, real, (.45/h, .06/h)); rough = None          # too few samples across it: the light is evened out up and down
            if rough is not None and rough.any(): im = np.where(rough[..., None], spread(im, rough, (.8 if far_ else .25)/h), im)
            res = res+np.stack([map_coordinates(im[..., c], [at[:, 1], at[:, 0]], order=1, mode='nearest') for c in range(3)], 1)
        out[t] = res; done[t] = True
    print('  flat surfaces', round(done.mean(), 2), 'of the texels'); return out, done
LM = True
WIDE = 0           # metres; for coarse maps: bounced light is spread this far along a surface, but never past its edge into the next room
bent = lambda N: np.minimum(np.abs(N[..., 0]), np.abs(N[..., 2])) > .06       # not square to the building: part of a curve
def tall(P, N):       # part of something that stands from floor to ceiling: a wall, not a vase or a picture
    _, j = np.unique(np.round(np.stack([P[:, 0]/.12, P[:, 2]/.12, N[:, 0]*3, N[:, 2]*3], 1)).astype(int), axis=0, return_inverse=True); j = j.ravel(); lo = np.full(j.max()+1, 99.); hi = -lo; np.minimum.at(lo, j, P[:, 1]); np.maximum.at(hi, j, P[:, 1]); return (hi-lo)[j] > 1.6
def spread(im, real, s):
    from scipy.ndimage import gaussian_filter, label
    lab, n = label(real); out = im.copy()
    from scipy.ndimage import find_objects
    for i, box in enumerate(find_objects(lab), 1):
        m = (lab[box] == i); w = gaussian_filter(m.astype(np.float32), s, mode='constant'); a = np.stack([gaussian_filter(im[box][..., c]*m, s, mode='constant') for c in range(3)], -1)/np.maximum(w, 1e-4)[..., None]
        out[box] = np.where(m[..., None], a, out[box])
    return out
def lit(on, hit, pos, fac):
    """A texel that got no light is either hidden inside a wall, or in a dim place where the few samples all missed. The second kind has lit
    texels on every side of it and has to count as dark: leaving it out makes dim walls patchy and too bright."""
    k = np.concatenate([pos[hit], fac[hit]*3], 1).astype(np.float32); o = on[hit]; z = np.flatnonzero(~o); t = cKDTree(k); keep = o.copy()
    for i in range(0, len(z), 60000):
        q = z[i:i+60000]; d, j = t.query(k[q], k=48, workers=-1, distance_upper_bound=.9); ok = np.isfinite(d); j = np.minimum(j, len(k)-1); w = ok & o[j]; n = w.sum(1); r = np.where(ok, d, 0).max(1)
        mid = ((k[j][..., :3]-k[q][:, None, :3])*w[..., None]).sum(1)/np.maximum(n, 1)[:, None]; keep[q] = (n >= 5) & (np.linalg.norm(mid, axis=1) < .3*np.maximum(r, 1e-6))
    out = np.zeros_like(hit); out[hit] = keep; print('  dim texels kept', int(keep.sum()-o.sum()), 'of', len(z)); return out
def smooth(six, meshes):
    rgb, ind = six[..., :3], six[..., 3:]; size = rgb.shape[0]; pos, nor, hit, fac = raster(meshes, size); hit &= lit(six.sum(-1) > 0, hit, pos, fac) if WIDE else six.sum(-1) > 0; P = pos[hit]; N = nor[hit]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
    Cl, done = flats(P, fac[hit], rgb[hit].astype(np.float32), ind[hit].astype(np.float32)); full_ = hit.copy(); rest = hit.copy(); rest[hit] = ~done; out = rgb.copy(); out[hit] = Cl
    hit = rest; P = pos[hit]; N = nor[hit]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); C = rgb[hit].astype(np.float32); n = len(P); rng = np.random.default_rng(1)
    key = np.concatenate([P, N*.22], 1).astype(np.float32)          # different facings are far apart
    lum = lambda c: np.maximum(c@np.array([.3, .55, .15], np.float32), 1e-3)
    def run(tree, src, val, gd, gs, k, sig, chunk=60000, edge=.30):
        out = np.empty_like(C)
        for i in range(0, n, chunk):
            d, j = tree.query(key[i:i+chunk], k=k, workers=-1); r = np.maximum(d[:, -1:], .008)*sig; w = np.exp(-(d/r)**2)
            if gd is not None: w = w*np.exp(-((np.log(gd[i:i+chunk])[:, None]-np.log(gs[j]))/edge)**2)+1e-6
            out[i:i+chunk] = (val[j]*w[..., None]).sum(1)/w.sum(1)[:, None]
        return out
    full = cKDTree(key); J = None
    def calm(X, k, top, rounds=2):        # cap stray bright samples against the local mean (a median would throw light away where most samples are black)
        for _ in range(rounds): m = lum(run(full, key, X, None, None, k, 1.)); X = X*np.minimum(1, np.maximum(m*top, .03)/lum(X))[:, None]
        return X
    def coarse(X, share, k, sig, edge): s = rng.random(n) < share; g = lum(X); return run(cKDTree(key[s]), key[s], X[s], g, g[s], k, sig, edge=edge)
    C = calm(C, 40, 6); g = lum(run(full, key, C, None, None, 56, .8)); A = run(full, key, C, g, g, 90, .85, edge=.6); A = coarse(A, .2, 60, .85, .38); A = coarse(A, .06, 28, .85, .22)
    B = calm(ind[hit].astype(np.float32), 40, 4); B = run(full, key, B, None, None, 48, .8); B = coarse(B, .16, 60, .8, .6); B = coarse(B, .03, 40, .75, .35); B = run(full, key, B, None, None, 160 if WIDE > .2 else 110, .8) if WIDE else B
    A = A+B
    out[hit] = A
    if WIDE > .2:          # a curved wall is built of narrow strips: one even sweep of light across them, fading out where the straight wall begins
        P = pos[full_]; N = nor[full_]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); F = fac[full_]; up = (np.abs(F[:, 1]) < .3) & tall(P, N); c = bent(F) & up; d = cKDTree(P[c][::3]).query(P, distance_upper_bound=.9, workers=-1)[0]; c = np.flatnonzero(up & (c | (d < .9))); d = np.where(bent(F[c]), 0, d[c])
        if len(c):
            X = out[full_]; k2 = np.concatenate([P[c], N[c]*.06], 1).astype(np.float32); s = rng.random(len(c)) < .12; t = cKDTree(k2[s]); r, j = t.query(k2, k=60, workers=-1); w = np.exp(-(r/(r[:, -1:]*.6))**2); w = (X[c][s][j]*w[..., None]).sum(1)/w.sum(1)[:, None]; m = np.clip((.9-d)/.5, 0, 1)[:, None]; X[c] = w*m+X[c]*(1-m); out[full_] = X; print('  curved', len(c), 'texels')
    print('  smoothed', n, 'texels'); return out, full_
