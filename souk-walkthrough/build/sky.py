"""Golden-hour sky with the Margalla ridge line: an HDR for baking and a JPEG for the viewer."""
import numpy as np, os, sys
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
from lib import WORK, OUT, bpy
SUN = np.array([-.80, -.58, .15]); SUN /= np.linalg.norm(SUN)
rng = np.random.default_rng(7)
def noise3(P, seed):
    r = np.random.default_rng(seed); g = r.random((33, 33, 33)); g[32] = g[0]; g[:, 32] = g[:, 0]; g[:, :, 32] = g[:, :, 0]
    return map_coordinates(g, [np.mod(P[..., i], 32) for i in range(3)], order=1, mode='wrap')
def fbm(P, o=6, seed=1): return sum(noise3(P * 2**i + 7.3*i, seed+i) * .5**i for i in range(o)) / sum(.5**i for i in range(o))
def make(w, h):
    u = (np.arange(w)+.5)/w; v = 1-(np.arange(h)+.5)/h; U, V = np.meshgrid(u, v)
    az = -(U-.5)*2*np.pi; el = (V-.5)*np.pi
    D = np.stack([np.cos(el)*np.cos(az), np.cos(el)*np.sin(az), np.sin(el)], -1); mu = np.clip(D@SUN, -1, 1); e = np.clip(np.sin(el), 0, 1)
    saz = np.arctan2(SUN[1], SUN[0]); near = .5+.5*np.cos(az-saz)
    zen = np.array([.10, .20, .44]); mid = np.array([.36, .47, .68]); horA = np.array([1.55, .78, .36]); horB = np.array([.86, .60, .58]); 
    hor = horB + (horA-horB)*(near**2.2)[..., None]
    a = np.clip(e/.24, 0, 1)**.62; b = np.clip((e-.16)/.75, 0, 1)**.7
    c = hor*(1-a[..., None]) + mid*a[..., None]; c = c*(1-b[..., None]) + zen*b[..., None]
    c += np.array([1.0, .52, .22])*(np.exp((mu-1)*14)*.75)[..., None] + np.array([1, .7, .4])*(np.exp((mu-1)*220)*2.2)[..., None]
    # clouds on a flat layer, lit from the sun side
    t = 1/np.maximum(np.sin(el), .035); C = np.stack([D[..., 0]*t*1.15, D[..., 1]*t*2.1, np.full_like(t, 3.)], -1)
    d0 = fbm(C, 6, 3); L = np.stack([np.full_like(t, SUN[0]*.16), np.full_like(t, SUN[1]*.16), np.zeros_like(t)], -1); d1 = fbm(C+L, 5, 3)
    cov = np.clip((d0-.52)/.17, 0, 1)**1.3 * np.clip((np.sin(el)-.03)/.12, 0, 1) * .82
    lit = np.clip(.5+(d0-d1)*5, 0, 1)[..., None]; warm = np.array([1.75, .98, .62])*(.55+.6*near[..., None]); cool = np.array([.50, .46, .60])
    cc = cool*(1-lit)+warm*lit; c = c*(1-cov[..., None]) + cc*cov[..., None]
    # ridges
    for k, (base, amp, fr, mixv) in enumerate([(.10, .150, 2.2, .80), (.05, .105, 3.6, .58), (.012, .050, 6.5, .36)]):
        R = np.stack([np.cos(az)*fr+k*9, np.sin(az)*fr+4, np.full_like(az, k*3.)], -1); ridge = base*.4 + amp*(fbm(R, 6, 20+k)*1.7-.45)*(1.05-.35*near)
        m = np.clip((ridge-el)*w/9, 0, 1)[..., None]; col = np.array([.17, .20, .26])*(1-mixv) + (hor*.52+np.array([.05, .08, .14]))*mixv
        tex = (fbm(np.stack([np.cos(az)*40, np.sin(az)*40, el*60], -1), 4, 40)-.5)[..., None]*.18*(1-mixv)
        c = c*(1-m) + (col*(1+tex))*m
    g = np.clip(-el*30, 0, 1)[..., None]; c = c*(1-g) + np.array([.26, .23, .19])*g
    return np.clip(c, 0, None)
if __name__ == '__main__':
    h = make(1024, 512).astype(np.float32); A = np.concatenate([h[::-1], np.ones((512, 1024, 1), np.float32)], -1)
    im = bpy.data.images.new('sky', 1024, 512, float_buffer=True); im.pixels.foreach_set(A.ravel()); im.filepath_raw = WORK+'/sky.exr'; im.file_format = 'OPEN_EXR'; im.save()
    c = make(4096, 2048)[:1170]      # keep everything above -13 degrees
    s = c/(1+c*.18); s = np.clip(s, 0, 1)**(1/2.2) + (rng.random(s.shape)-.5)/255*1.5
    os.makedirs(OUT+'/img', exist_ok=True); Image.fromarray((np.clip(s, 0, 1)*255).astype(np.uint8)).save(WORK+'/sky.jpg', quality=88)
    Image.open(WORK+'/sky.jpg').resize((1600, 457)).save(WORK+'/sky_s.jpg'); print('sky ok', os.path.getsize(WORK+'/sky.jpg')//1024)
