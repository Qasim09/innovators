"""Real land around the plot, 9 km each way: terrain heights (public elevation tiles) and a Copernicus Sentinel-2 picture (free, credit in README).
Run once with the folder that holds rasterio as argument; writes survey.npz beside the other working files. land() and ground() are what city.py uses."""
import numpy as np, math, sys, os
from lib import WORK
LAT, LON, H, R = 33.5782527, 72.8476431, 9000, 5          # centre of the traced map, half width and pixel in metres
def fetch():
    import cv2, rasterio, urllib.request; from concurrent.futures import ThreadPoolExecutor as E
    from rasterio.windows import from_bounds; from rasterio.warp import transform, reproject, Resampling; from rasterio.transform import from_origin; from rasterio.crs import CRS
    L = CRS.from_proj4(f'+proj=aeqd +lat_0={LAT} +lon_0={LON} +datum=WGS84 +units=m'); n = 2*H//R; T = from_origin(-H, H, R, R)
    U = 'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/43/S/BT/2026/10/S2B_43SBT_20261001_0_L2A/'
    def band(b):
        with rasterio.open(U+b+'.tif') as s:
            x, y = transform(L, s.crs, [0], [0]); w = from_bounds(x[0]-H*1.05, y[0]-H*1.05, x[0]+H*1.05, y[0]+H*1.05, s.transform).round_offsets().round_lengths(); a = s.read(window=w, boundless=True, fill_value=0).astype(np.float32); o = np.zeros((len(a), n, n), np.float32)
            reproject(a, o, src_transform=s.window_transform(w), src_crs=s.crs, dst_transform=T, dst_crs=L, resampling=Resampling.cubic); return o
    z = 14; m = 2**z; x = (LON+180)/360*m; y = (1-math.asinh(math.tan(math.radians(LAT)))/math.pi)/2*m; X0, Y0 = int(x)-6, int(y)-6
    def tile(q): i, j = q; p = cv2.imdecode(np.frombuffer(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{X0+i}/{Y0+j}.png', timeout=60).read(), np.uint8), 1).astype(np.float32); return i, j, p[..., 2]*256+p[..., 1]+p[..., 0]/256-32768
    dem = np.zeros((13*256, 13*256), np.float32)
    with E(12) as e:
        b = e.map(band, ['TCI', 'B03', 'B08'])
        for i, j, p in e.map(tile, [(i, j) for i in range(13) for j in range(13)]): dem[j*256:j*256+256, i*256:i*256+256] = p
        rgb, g, nir = b
    c = np.arange(n)*R+R/2-H; E_, N_ = np.meshgrid(c, -c); lat = LAT+N_/110922.; lon = LON+E_/(111320*math.cos(math.radians(LAT))*1.0011)
    u = ((lon+180)/360*m-X0)*256-.5; v = ((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*m-Y0)*256-.5; h = cv2.remap(dem, u.astype(np.float32), v.astype(np.float32), cv2.INTER_CUBIC)
    np.savez_compressed(WORK+'/survey.npz', rgb=rgb.clip(0, 255).astype(np.uint8).transpose(1, 2, 0), ndvi=((nir-rgb[0]*0-band('B04')[0])/(nir+band('B04')[0]+1)).astype(np.float32), ndwi=((g-nir)/(g+nir+1))[0].astype(np.float32), h=h.astype(np.float32)); print('survey', h.shape, h.min(), h.max())
if __name__ == '__main__': sys.path.append(sys.argv[1]); fetch()
