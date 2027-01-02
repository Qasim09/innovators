"""The shop floors , halls and basements (1, m, g, 2, lg, b1, b2) as floor34.py wants them: outline, shops, columns, atrium, in metres. python prep_shops.py"""
import json, os, numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from sheets import FRAME
B = os.path.dirname(os.path.abspath(__file__)); f = FRAME[0]*3.881; A = json.load(open(B+'/rooms34.json')); X = lambda u: [round(u[0]*f+FRAME[1], 4), round(u[1]*f+FRAME[2], 4)]
OUT = [(1166, 33), (1902, 27), (1753, 1124), (709, 1124), (709, 1015), (330, 1015), (285, 1008), (240, 985), (205, 950), (180, 905), (172, 860), (180, 815), (190, 772), (531, 266), (650, 88), (765, 86)]
OUTG = OUT[:2]+[(1782, 912), (1618, 912), (1605, 1070), (709, 1070)]+OUT[4:]
OUTL = OUT[:2]+[(1751, 1124), (709, 1124), (709, 1015)]+OUT[5:]
OUTB = [(587, -2), (1377, -104), (2021, -68), (1946, 483), (1832, 468), (1739, 1204), (765, 1204), (643, 1081), (643, 1011), (320, 1011), (282, 1003), (247, 988), (215, 963), (190, 930), (174, 893), (169, 855), (173, 815), (183, 785), (196, 761), (104, 698)]
for K in ('1', 'm', 'g', '2', 'lg', 'b1', 'b2'):
    s = open(f'{B}/../data/f_{K}.js').read(); d = json.loads(s[s.index('{'):s.rindex('}')+1]); tri = lambda o: unary_union([Polygon(np.array(o[0], float).reshape(-1, 2)[t]/100).buffer(.004, join_style=2) for t in np.array(o[2]).reshape(-1, 3) if Polygon(np.array(o[0], float).reshape(-1, 2)[t]).area > 20])
    C = tri(d['col']); cols = [np.round(np.array(g.minimum_rotated_rectangle.exterior.coords)[:4], 3).tolist() for g in C.geoms]
    shops = [dict(n=u['n'], p=np.round(np.array(Polygon(np.array(u['p'], float).reshape(-1, 2)/100).buffer(.45, join_style=2).buffer(-.45, join_style=2).simplify(.03).exterior.coords)[:-1], 3).tolist()) for u in d['units']]
    json.dump(dict(walls=[], cols=cols, shafts=A['shafts'], rooms=[], open=[], off=A['off'], mpp=A['mpp'], out=[X(p) for p in (OUTG if K == 'g' else OUTL if K == 'lg' else OUTB if K[0] == 'b' else OUT)], shops=shops, void=[np.round(np.array(g.simplify(.05).exterior.coords)[:-1], 3).tolist() for g in ([max(tri(d['hole']).geoms, key=lambda g: g.area) if tri(d['hole']).geom_type != 'Polygon' else tri(d['hole'])] if K not in ('lg', 'b1', 'b2') else [])]), open(f'{B}/rooms{K}.json', 'w'), separators=(',', ':'))
    json.dump(dict(units=[]), open(f'{B}/layout{K}.json', 'w')); print(K, len(shops), 'shops', len(cols), 'columns')
