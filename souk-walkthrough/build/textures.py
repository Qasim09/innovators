"""Seamless detail textures (neutral, average 0.8) that the viewer multiplies by each material colour. Grain runs along v. Run: python textures.py"""
import numpy as np, base64, io, os
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, gaussian_filter1d
from lib import OUT
R = np.random.default_rng(4); out = {}
def n2(h, w, fy, fx, o=4, seed=0):          # tileable value noise, fy/fx cycles per tile
    r = np.random.default_rng(seed); a = np.zeros((h, w)); s = 0
    for i in range(o):
        gy, gx = fy*2**i, fx*2**i
        if gy > h or gx > w: break
        g = r.random((gy, gx)); y, x = np.meshgrid(np.arange(h)*gy/h, np.arange(w)*gx/w, indexing='ij'); a += map_coordinates(g, [y, x], order=3 if min(gy, gx) > 3 else 1, mode='grid-wrap')*.5**i; s += .5**i
    return a/s-.5 if s else a
def save(name, t, size, q=82):
    t = np.asarray(t, float); t = t if t.ndim == 3 else np.repeat(t[..., None], 3, 2); t = t/t.mean()*.62; im = Image.fromarray((np.clip(t, 0, 1)**(1/2.2)*255).astype(np.uint8)); b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6); out[name] = dict(s=size, d=base64.b64encode(b.getvalue()).decode()); print(name, len(b.getvalue())//1024)
def grain(h, w, seed, ring=1.0):
    x = np.arange(w)/w; warp = n2(h, w, 2, 6, 4, seed)*.10+n2(h, w, 1, 3, 3, seed+1)*.10; X = x[None]+warp
    g = .5+.5*np.sin(2*np.pi*X*14*ring); g = g**2*.5+n2(h, w, 4, 128, 3, seed+2)*.55+n2(h, w, 3, 32, 3, seed+3)*.45; p = (n2(h, w, 24, 512, 1, seed+4) > .38); return g-p*.22
# oak planks 0.18 x 2.0 m, tile 1.44 x 2.0 m
h, w, n = 1024, 1024, 8; T = np.zeros((h, w, 3)); pw = w//n
for i in range(n):
    g = np.roll(grain(h, pw*2, 30+i, .45)[:, :pw], int(R.integers(h)), 0); c = np.array([1, R.uniform(.965, 1.0), R.uniform(.90, .985)])*R.uniform(.80, 1.08); q = (1+.20*g)[..., None]*c; s = int(R.integers(h)); T[:, i*pw:(i+1)*pw] = q
    k = np.roll(np.arange(h), -s) < 3; T[k, i*pw:(i+1)*pw] *= .62; 
    other = R.uniform(.88, 1.08); half = (np.arange(h)-s) % h > h//2; T[half, i*pw:(i+1)*pw] *= other; T[np.abs((np.arange(h)-s) % h-h//2) < 2, i*pw:(i+1)*pw] *= .62; T[:, i*pw:i*pw+2] *= .62
save('oak', T, (1.44, 2.0), 80)
g = grain(1024, 512, 5, .6); save('wood', (1+.42*g)[..., None]*np.array([1, .985, .96]), (.9, 1.8))
# deck boards .12 m
x = np.arange(512) % 64; d = 1+.30*grain(512, 512, 71, .7); d *= np.where(x < 4, .35, 1); d *= np.repeat(R.uniform(.85, 1.1, 8), 64)[None]; save('deck', d, (.96, 1.6))
# marble
b = n2(1024, 1024, 2, 2, 6, 11); c = n2(1024, 1024, 3, 3, 6, 12); v = np.exp(-np.abs(b*1.0+c*.35)*46)*.55+np.exp(-np.abs(c-.06)*80)*.28; m = 1+n2(1024, 1024, 3, 3, 5, 13)*.10; save('marble', m[..., None]-gaussian_filter(v, .7, mode='wrap')[..., None]*np.array([.34, .40, .48]), (1.6, 1.6))
# large-format stone tile .6 m
t = 1+n2(1024, 1024, 4, 4, 6, 21)*.16+n2(1024, 1024, 64, 64, 3, 22)*.06; a = np.arange(1024) % 512; gr = (a < 4); t[gr] *= .74; t[:, gr] *= .74; save('tile', t, (1.2, 1.2))
# woven cloth, 0.2 m
y, x = np.mgrid[0:512, 0:512]; f = 48; u = np.sin(2*np.pi*x*f/512); q = np.sin(2*np.pi*y*f/512); chk = (np.floor(x*f*2/512)+np.floor(y*f*2/512)) % 2; wv = np.where(chk, np.abs(u), np.abs(q)); save('cloth', .80+.24*wv+.02+n2(512, 512, 16, 16, 4, 31)*.04, (.36, .36), 72)
# boucle / rug pile
r = gaussian_filter(R.random((512, 512)), 2.2, mode='wrap'); r = (r-r.mean())/r.std(); save('boucle', 1+.13*r+n2(512, 512, 6, 6, 3, 41)*.03, (.45, .45), 72)
z = 1+.12*gaussian_filter(R.normal(size=(512, 512)), (1.0, 2.6), mode='wrap')*3; ln = np.abs(((y*8/512) % 1)-.5); save('rug', z*(1-.10*(ln < .06)), (.9, .9), 72)
# plaster
save('plaster', 1+n2(512, 512, 5, 5, 6, 51)*.07+R.normal(size=(512, 512))*.006, (2.4, 2.4), 80)
# outside
gn = 1+n2(1024, 1024, 5, 5, 7, 61)*.5+gaussian_filter(R.normal(size=(1024, 1024)), .8, mode='wrap')*.35; save('grass', gn[..., None]*np.array([1, 1, 1])+(n2(1024, 1024, 9, 9, 3, 62)*.25)[..., None]*np.array([1, .2, -.4]), (9, 9), 74)
p = 1+n2(1024, 1024, 6, 6, 6, 63)*.12; sz = 128
for i in range(8):
    for j in range(8): p[i*sz:(i+1)*sz, j*sz:(j+1)*sz] *= R.uniform(.90, 1.07)
a = np.arange(1024) % sz; p[a < 3] *= .70; p[:, a < 3] *= .70; save('paving', p, (4.8, 4.8), 76)
bk = np.ones((512, 512)); 
for i in range(16):
    for j in range(8):
        o = 32 if i % 2 else 0; xs = (np.arange(j*64+2, j*64+62)+o) % 512; bk[np.ix_(range(i*32+2, i*32+30), xs)] = R.uniform(1.25, 1.7)
save('brick', bk*(1+n2(512, 512, 32, 32, 3, 64)*.2), (1.6, 1.6), 76)
save('road', 1+R.normal(size=(512, 512))*.10+n2(512, 512, 3, 3, 5, 65)*.20, (5, 5), 70)
# neighbours: 3.2 m storeys, 3.2 m bays; alpha-less, lit windows are bright
C = np.ones((512, 512, 3)); E = np.zeros((512, 512)); u = 64
for i in range(8):
    for j in range(8):
        w0, w1 = (10, 54) if R.random() < .5 else (18, 46); lit_ = R.random() < .20; y0, y1 = 14, 46; C[i*u+y0:i*u+y1, j*u+w0:j*u+w1] = (np.array([4.0, 2.5, 1.15])*R.uniform(.5, 1) if lit_ else np.array([.20, .23, .28])*R.uniform(.7, 1.6)); C[i*u+y0:i*u+y1, j*u+(w0+w1)//2-1:j*u+(w0+w1)//2+1] = .3
    C[i*u+56:i*u+60] *= .78
im = Image.fromarray((np.clip(C/4, 0, 1)**(1/2.2)*255).astype(np.uint8)); b = io.BytesIO(); im.save(b, 'WEBP', quality=82); out['city'] = dict(s=(25.6, 25.6), d=base64.b64encode(b.getvalue()).decode())
sk = os.path.join(os.environ.get('SOUK_WORK', '/tmp/souk-work'), 'sky.jpg'); out['sky'] = dict(s=(1, 1), d=base64.b64encode(open(sk, 'rb').read()).decode(), jpg=1)
import json; os.makedirs(OUT+'/data', exist_ok=True); open(OUT+'/data/tex.js', 'w').write('(self.SOUK=self.SOUK||{})["tex"]='+json.dumps(out, separators=(',', ':'))+';\n'); print('tex KB', os.path.getsize(OUT+'/data/tex.js')//1024)
if __name__ == '__main__':
    k = list(out)[:-1]; S = Image.new('RGB', (256*5, 256*((len(k)+4)//5)))
    for i, n in enumerate(k): S.paste(Image.open(io.BytesIO(base64.b64decode(out[n]['d']))).resize((256, 256)), (i % 5*256, i//5*256))
    S.save(os.environ.get('SOUK_WORK', '/tmp/souk-work')+'/tex.png')
