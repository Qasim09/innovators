"""The land beyond the traced map: real relief, real fields, the lake at its real level, the airport terminal, houses where the picture shows houses.
Works in metres east and north of the map centre; en2xy moves them to the tower's axes."""
import numpy as np, math, cv2
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter
from lib import WORK
from geo import xy, px
import os
D = np.load(WORK+'/survey.npz'); H, R = 9000, 5; n = 2*H//R; RECT = (-1000/3, -496/3, 1000/3, 496/3)
en2xy = lambda p: xy(np.stack([1000+3*np.asarray(p, float)[..., 0], 496-3*np.asarray(p, float)[..., 1]], -1))
def at(a, p): p = np.asarray(p, float); q = p.reshape(-1, 2); return map_coordinates(a, [(H-q[:, 1])/R-.5, (q[:, 0]+H)/R-.5], order=1, mode='nearest').reshape(p.shape[:-1])
rgb = D['rgb'].astype(np.float32)/255; ndvi = D['ndvi'].reshape(n, n)
# ---- lake: the largest sheet of water; its level is the height of its shore
_, lab, st, _ = cv2.connectedComponentsWithStats((D['ndwi'] > .05).astype(np.uint8)); big = 1+st[1:, 4].argmax(); LAKE = lab == big; LAKE = cv2.morphologyEx(LAKE.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0
PX, PY = px((34, 20)); HERE = (float((PX-1000)/3), float((496-PY)/3)); h = gaussian_filter(D['h'], 4); BASE = float(at(h, HERE)); rim = (cv2.dilate(LAKE.astype(np.uint8), np.ones((5, 5))) > 0) & ~LAKE; LEVEL = float(np.median(h[rim]))
c = np.arange(n)*R+R/2-H; E_, N_ = np.meshgrid(c, -c); d_ = np.hypot(np.maximum(0, np.abs(E_)-RECT[2]), np.maximum(0, np.abs(N_)-RECT[3])); w = np.clip(d_/420, 0, 1); w = w*w*(3-2*w)
away = cv2.distanceTransform((~LAKE).astype(np.uint8), cv2.DIST_L2, 5)*R; k = np.clip(away/160, 0, 1); h = np.where(LAKE, LEVEL, np.maximum(h, LEVEL+.4)*k+(LEVEL+.4)*(1-k))      # the shore meets the water
Z = ((h-BASE)*w-.02).astype(np.float32); WATER = LEVEL-BASE
print('plot %.1f m, lake level %.1f m, %.0f ha' % (BASE, LEVEL, LAKE.sum()*R*R/1e4))
def mesh():      # from the edge of the traced map outwards in ever wider rings; points, triangles
    az = np.sort(np.concatenate([np.linspace(0, 2*math.pi, 420, False), [math.atan2(y, x) % (2*math.pi) for x in (RECT[0], RECT[2]) for y in (RECT[1], RECT[3])]])); ca, sa = np.cos(az), np.sin(az)
    t = 1/np.maximum(np.abs(ca)/RECT[2], np.abs(sa)/RECT[3]); edge = np.stack([ca*t, sa*t], 1); r = [0, 25, 55, 90, 130, 175]
    while r[-1] < 8400: r.append(r[-1]+(52 if r[-1] < 5200 else 110+.1*(r[-1]-5200)))
    f = lambda p: np.clip(p, -H+20, H-20); P = np.stack([f(edge+np.stack([ca, sa], 1)*q) for q in r]); m = len(az); I = []
    for i in range(len(r)-1):
        a = np.arange(m)+i*m; b = (np.arange(m)+1) % m+i*m; I.append(np.stack([a, a+m, b+m, a, b+m, b], 1).ravel())
    P = P.reshape(-1, 2); z = at(Z, P); z[:m] = -.02; return P, z, np.concatenate(I)
A_ = .36
def warp(p): t = np.asarray(p, float)/H; u = np.abs(t); return .5+.5*np.sign(t)*(np.sqrt(A_*A_+4*(1-A_)*u)-A_)/(2*(1-A_))      # more of the picture goes to what is close
def unwarp(v): s = (v-.5)*2; u = np.abs(s); return np.sign(s)*(A_*u+(1-A_)*u*u)*H
def colour():      # plain surface colour, linear; the haze between satellite and ground is taken out
    a = rgb*.355; a = np.maximum(a-np.array([.012, .016, .022]), .004)*1.28; g = a.mean(-1, keepdims=True); a = g+(a-g)*1.02; return np.minimum(a, .46)*np.array([1.0, .97, .93])
def spots(mask_score, gap, lo, far, near=0):      # local peaks of a score
    s = mask_score*(d_ > 14)*(np.hypot(E_-HERE[0], N_-HERE[1]) < far); p = (s == maximum_filter(s, size=gap)) & (s > lo) & ~LAKE; j, i = np.nonzero(p); o = np.argsort(np.hypot(E_[j, i], N_[j, i])); return np.stack([E_[j, i][o], N_[j, i][o]], 1)
white = gaussian_filter(rgb.min(-1)-.5*np.maximum(0, rgb[..., 0]-rgb[..., 2]), .6); HOUSE = white-gaussian_filter(white, 7)
TREE = gaussian_filter(ndvi, 1)-1.1*gaussian_filter(rgb.mean(-1), 1)
TERMINAL = [(-1385, -2170), (-1350, -2215), (-1368, -2310), (-1345, -2390), (-1345, -2505), (-1225, -2530), (-1195, -2582), (-1110, -2588), (-1068, -2622), (-1078, -2634), (-1300, -2602), (-1420, -2580), (-1600, -2692), (-1626, -2650), (-1440, -2538), (-1422, -2400)]
HALL = [(-1219, -2290), (-1106, -2440), (-1168, -2482), (-1278, -2338)]; LINK = [(-1276, -2355), (-1250, -2395), (-1338, -2450), (-1352, -2412)]
PLANES = [(-1674, -2605, 2.6), (-1844, -2741, 2.6), (-1549, -2525, 2.6), (-1475, -2394, 3.1), (-1407, -2627, 1.4), (-1674, -2798, 2.6), (-1538, -2718, 2.6), (-1430, -2156, 3.1), (-1300, -2640, 1.5), (-1190, -2655, 1.5)]
def sight(eye):      # how much of the lake the land leaves in view from a height above the plot, and the middle of what is seen
    j, i = np.nonzero(LAKE); j, i = j[::17], i[::17]; a = np.stack([E_[j, i], N_[j, i]], 1); o = np.array(HERE); k = np.linspace(.03, .99, 170)[:, None]; p = o+(a-o)*k[..., None]; g = at(Z, p); ok = (g-(eye+(WATER-eye)*k)).max(0) < .5; return round(float(ok.mean()), 2), a[ok].mean(0)
if __name__ == '__main__':
    for f, y in ((1, 9.8), (2, 13), (3, 16.5), (4, 20), (5, 23.5), (6, 27), (7, 30.5), (8, 34), ('roof', 37.5)):
        s_ = sight(y); T_ = np.array([-1219, -2290.]); o = np.array(HERE); k = np.linspace(.03, .97, 200)[:, None]; zt = float(at(Z, T_)); g = at(Z, o+(T_-o)*k); print(f, 'lake seen', s_, 'terminal: the land stays', round(float(((y+(zt+20-y)*k[:, 0])-g).min()), 1), 'm under the line to its roof')
