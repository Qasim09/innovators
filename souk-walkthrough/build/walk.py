"""Works out where a visitor can stand: a 6 cm grid of the floor minus everything between ankle and head height, with room for shoulders."""
import numpy as np, base64
from PIL import Image
from scipy.ndimage import distance_transform_edt, label
CELL = .06
def grid(parts, W, D, bal, gates, start, body=.13, debug=None):
    x0, y0 = -.1, -bal-.1; nx, ny = int((W+.2)/CELL)+1, int((D+bal+.2)/CELL)+1; hit = np.zeros((ny, nx), bool)
    for mat, v, faces, _ in parts:
        if mat.startswith(('glasst', 'curtain', 'leaf', 'cap', 'ceil', 'spot', 'cove')) or v[:, 2].max() < .10 or v[:, 2].min() > 1.75: continue
        for f in faces:
            p = v[list(f)]; 
            if p[:, 2].max() < .10 or p[:, 2].min() > 1.75: continue
            for i in range(1, len(p)-1):
                a, b, c = p[0], p[i], p[i+1]; n = int(max(np.linalg.norm(b-a), np.linalg.norm(c-a), np.linalg.norm(c-b))/(CELL*.7))+2; u, w = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n)); k = u+w <= 1.0001; q = a+(b-a)*u[k][:, None]+(c-a)*w[k][:, None]; q = q[(q[:, 2] > .10) & (q[:, 2] < 1.75)]
                X = ((q[:, 0]-x0)/CELL).astype(int); Y = ((q[:, 1]-y0)/CELL).astype(int); m = (X >= 0) & (X < nx) & (Y >= 0) & (Y < ny); hit[Y[m], X[m]] = True
    cx = x0+(np.arange(nx)+.5)*CELL; cy = y0+(np.arange(ny)+.5)*CELL
    for a, b, c, d in gates: hit[np.ix_((cy > c) & (cy < d), (cx > a) & (cx < b))] = False      # sliding balcony doors stand open
    free = distance_transform_edt(~hit)*CELL > body; free[0] = free[-1] = False; free[:, 0] = free[:, -1] = False
    lab, _ = label(free); Y, X = np.nonzero(free); n = np.argmin((x0+(X+.5)*CELL-start[0])**2+(y0+(Y+.5)*CELL-start[1])**2); s = lab[Y[n], X[n]]
    if debug: Image.fromarray((np.where(hit, 0, np.where(lab == s, 255, np.where(free, 150, 70)))[::-1]).astype(np.uint8)).resize((nx*4, ny*4), 0).save(debug)
    free = lab == s
    print('walkable', round(free.sum()*CELL**2, 1), 'm2')
    return dict(c=CELL, x=x0, z=-(y0+ny*CELL), w=nx, h=ny, b=base64.b64encode(np.packbits(free[::-1].ravel()).tobytes()).decode()), (free, x0, y0)
