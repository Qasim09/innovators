"""Denoise the light bakes and pack everything for the web. Run: python pack.py tower city bed2 bed1 studio"""
import sys, pickle, numpy as np, base64, io, os
from PIL import Image
from scipy.ndimage import distance_transform_edt
from lib import WORK, OUT, pack
import denoise
VS = 3.0
def light(lm, name, meshes, size=None, q=88):
    fine = name[1:3] == '34'; denoise.WIDE = .3 if name == 'w34' else .13 if fine else 0; a = lm.astype(np.float32); rgb, cov = denoise.smooth(np.nan_to_num(a), meshes)
    ix = distance_transform_edt(~cov, return_distances=False, return_indices=True); rgb = rgb[ix[0], ix[1]]     # fill gaps so nothing bleeds
    d = np.clip(rgb, 0, None); scale = min(4.0 if fine else 6.0, float(np.percentile(d[cov].max(1), 99.6))); print(name, 'coverage', round(cov.mean(), 2), 'mean', d[cov].mean(0).round(3), 'scale', round(scale, 2))
    e = np.clip(d/scale, 0, 1); s = np.where(e <= .0031308, e*12.92, 1.055*e**(1/2.4)-.055)[::-1]
    im = Image.fromarray((s*255+.5).astype(np.uint8)); 
    if size: im = im.resize((size, size), Image.LANCZOS)
    # fine: no lossy compression, its blocks show up as patches on plain walls
    b = io.BytesIO(); im.save(b, 'WEBP', **(dict(lossless=True, quality=70, method=4) if fine else dict(quality=q, method=4))); open(f'{OUT}/data/{name}_lm.js', 'w').write(f'(self.SOUK=self.SOUK||{{}})["{name}_lm"]="{base64.b64encode(b.getvalue()).decode()}";\n'); print('  lightmap KB', len(b.getvalue())//1024); return scale
os.makedirs(OUT+'/data', exist_ok=True)
def leafs(L):
    for m in L:         # drop what these unlit materials never read, then merge equal corners
        a = m['a']; a[:, 10:13] /= VS; a[:, 3:10] = 0; m['a'], inv = np.unique(a, axis=0, return_inverse=True); m['idx'] = inv.ravel()[m['idx']].astype(np.uint32)
    return L
def old(u):            # --meta: keep the light already packed, only rooms and cameras changed
    import gzip, re, json; b = gzip.decompress(base64.b64decode(re.search(r'"([A-Za-z0-9+/=]{100,})"', open(f'{OUT}/data/{u}.js').read()).group(1))); n = int.from_bytes(b[:4], 'little'); return json.loads(b[4:4+n])['meta']['scale']
for u in [a for a in sys.argv[1:] if a[0] != '-']:
    if '--meta' in sys.argv: p = pickle.load(open(f'{WORK}/{u}.pkl', 'rb')); pack(u, p['main'], dict(p['meta'], scale=old(u))); continue
    if u == 'city': pack('city', pickle.load(open(WORK+'/city.pkl', 'rb')), dict(vs=VS), vcol=True, uv=False); continue
    z = np.load(f'{WORK}/{u}.npz'); p = pickle.load(open(f'{WORK}/{u}.pkl', 'rb'))
    if u == 'tower':
        s1, s2 = light(z['lm'], 'tower', p['main']), light(z['ls'], 'site', p['site']); pack('tower', p['main'], dict(scale=s1)); pack('site', p['site'], dict(scale=s2)); pack('trees', leafs(p['leaf']), dict(vs=VS), vcol=True, uv=False, tex=False)
    else:
        s = light(z['lm'], u, p['main'], q=90); pack(u, p['main'], dict(p['meta'], scale=s)); pack(u+'_leaf', leafs(p['leaf']), dict(vs=VS), vcol=True, uv=False, tex=False)
