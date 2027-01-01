# the ground floor's front: arcade, steps down to the forecourt; runs inside shops.py
z0 = -1.37
for x0_, x1_ in ((800, 890), (903, 1010), (1030, 1160), (1174, 1390), (1404, 1550)):
    for i in range(8): q = PS((x0_, 1070+i*6.5), (x1_, 1070+i*6.5), (x1_, 1070+(i+1)*6.5), (x0_, 1070+(i+1)*6.5)); prism('marble', q, z0-.1, -(i+1)*(-z0)/9)
    for x in (x0_, x1_):
        a, b = S((x, 1071))[0], S((x, 1122))[0]; vs = lambda h0, h1, t: [(a[0]-t, a[1], h0), (b[0]-t, b[1], h0+z0), (b[0]-t, b[1], h1+z0), (a[0]-t, a[1], h1), (a[0]+t, a[1], h0), (b[0]+t, b[1], h0+z0), (b[0]+t, b[1], h1+z0), (a[0]+t, a[1], h1)]
        for mat, h0, h1, t in (('white', -.15, .10, .05), ('glasst', .10, .9, .006), ('brass', .9, .94, .025)): k.add(mat, vs(h0, h1, t), [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (1, 0, 4, 5), (0, 3, 7, 4), (2, 1, 5, 6)])
for x0_, x1_ in ((712, 800), (890, 903), (1010, 1030), (1160, 1174), (1390, 1404), (1550, 1604)):
    a, b = S((x0_, 1068))[0], S((x1_, 1068))[0]; l = LineString([a, b]); prism('white', l.buffer(.05, cap_style=2), -.3, .08); prism('glasst', l.buffer(.006, cap_style=2), .08, 1.05, False); prism('brass', l.buffer(.025, cap_style=2), 1.05, 1.09); railg.append(l)
    prism('white', PS((x0_, 1070), (x1_, 1070), (x1_, 1122), (x0_, 1122)), z0-.1, -.5)
    if x1_-x0_ > 50:
        q = S(((x0_+x1_)/2, 1096))[0]
        with k.push(q[0], q[1], -.5): fu.bush(k, .55, .3, random.Random(x0_), 120, size=.16, sx=1.8)
front_y = S((0, 1124))[0][1]; xa, xb = S((560, 0))[0][0], S((1780, 0))[0][0]
prism('paving', box(xa, front_y-11, xb, front_y+.02), z0-.1, z0, sides=False); prism('wall', cols.intersection(box(xa, front_y-.5, xb, front_y+.8)).difference(OUTP), z0, H, 'cap')
prism('ceil', box(S((700, 0))[0][0], front_y-.1, S((1752, 0))[0][0], S((0, 1068))[0][1]), H, H+.03, False, bottom=True, sides=False)
for x in np.arange(740, 1600, 85): p = S((x, 1042))[0]; lamp(p[0], p[1], H-.002, 30)
def desk(): k.box('walnut', -1.1, -.3, 0, 1.1, .2, 1.02); k.box('marble', -1.16, -.36, 1.02, 1.16, .24, 1.06); k.box('cove', -1.05, -.315, .1, 1.05, -.3, .13)
put(1815, 226, 0, desk); put(1745, 240, 180, lambda: fu.armchair(k, 'green'))
STOPS = (('arcade', 'Front Arcade', "8'-9\" wide", (1240, 1055), (800, 1035)), ('lobby', 'Main Lobby', "16'-0\" wide", (1240, 1030), (1210, 640)), ('atrium', 'Atrium', 'Open to the sky', (932, 582), (1300, 570)), ('lift', 'Capsule Lift', 'Glass lifts at two corners', (905, 528), (1000, 494)), ('north', 'North Passage', "8'-0\" wide", (1440, 155), (1000, 168)), ('stair', 'Stair Hall & Reception', "19'-4\" × 24'-10\"", (1735, 185), (1830, 190)), ('east', 'East Passage', "8'-0\" wide", (1695, 240), (1697, 640)), ('lifts', 'South Lift Lobby', "8'-0\" wide", (690, 860), (590, 880)), ('west', 'West Passage', "8'-0\" wide", (320, 800), (520, 480)))
