"""Lightmap denoiser that works in the room, not in the texture: each texel is averaged with its neighbours in 3D that face the same way,
so noise and seams disappear across thousands of small islands while shadow edges stay."""
import numpy as np
from scipy.spatial import cKDTree
def raster(meshes, size):
    pos = np.zeros((size, size, 3), np.float32); nor = np.zeros((size, size, 3), np.float32); hit = np.zeros((size, size), bool)
    for m in meshes:
        A, I = m['a'], m['idx'].reshape(-1, 3); uv = A[:, 8:10]*size-.5; T = uv[I]; P = A[:, :3][I]; N = A[:, 3:6][I]
        lo = np.floor(T.min(1)-.6).astype(int).clip(0, size-1); hi = np.ceil(T.max(1)+.6).astype(int).clip(0, size-1)
        a = T[:, 1]-T[:, 0]; b = T[:, 2]-T[:, 0]; D = a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0]; D = np.where(np.abs(D) < 1e-9, 1e-9, D); L = np.sqrt(np.maximum((a**2).sum(1), (b**2).sum(1)))
        for t in range(len(I)):
            x0, y0 = lo[t]; x1, y1 = hi[t]; X = np.arange(x0, x1+1)-T[t, 0, 0]; Y = (np.arange(y0, y1+1)-T[t, 0, 1])[:, None]
            u = (X*b[t, 1]-Y*b[t, 0])/D[t]; v = (Y*a[t, 0]-X*a[t, 1])/D[t]; e = .75*max(1, L[t])/abs(D[t])**.5/max(abs(D[t])**.5, 1)*1.0 if abs(D[t]) > .5 else 9
            k = (u > -e) & (v > -e) & (u+v < 1+e) & ~hit[y0:y1+1, x0:x1+1]
            if not k.any(): continue
            uu = np.clip(np.broadcast_to(u, k.shape)[k], 0, 1)[:, None]; vv = np.clip(np.broadcast_to(v, k.shape)[k], 0, 1)[:, None]; w = 1-uu-vv
            s = np.s_[y0:y1+1, x0:x1+1]; pos[s][k] = w*P[t, 0]+uu*P[t, 1]+vv*P[t, 2]; nor[s][k] = w*N[t, 0]+uu*N[t, 1]+vv*N[t, 2]; hit[s] |= k
    return pos, nor, hit
def smooth(six, meshes):
    rgb, ind = six[..., :3], six[..., 3:]; size = rgb.shape[0]; pos, nor, hit = raster(meshes, size); hit &= six.sum(-1) > 0; P = pos[hit]; N = nor[hit]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); C = rgb[hit].astype(np.float32); n = len(P); rng = np.random.default_rng(1)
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
    l = lum(C); _, j = full.query(key[::1], k=9, workers=-1); m = np.median(l[j], 1); cap = np.maximum(m*3.5, .05); C *= np.minimum(1, cap/l)[:, None]      # stray bright samples
    g = lum(run(full, key, C, None, None, 14, .8)); A = run(full, key, C, g, g, 44, .75)
    s = rng.random(n) < .16; tr = cKDTree(key[s]); g = lum(A); A = run(tr, key[s], A[s], g, g[s], 44, .75, edge=.22)
    B = ind[hit].astype(np.float32); l = lum(B); m = np.median(l[j], 1); B *= np.minimum(1, np.maximum(m*3, .05)/l)[:, None]; B = run(full, key, B, None, None, 30, .8); g = lum(B); B = run(tr, key[s], B[s], g, g[s], 44, .8, edge=.6)
    s = rng.random(n) < .03; tr = cKDTree(key[s]); g = lum(B); B = run(tr, key[s], B[s], g, g[s], 40, .75, edge=.35); A = A+B
    out = rgb.copy(); out[hit] = A; print('  smoothed', n, 'texels'); return out, hit
