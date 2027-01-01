# the canopied event terrace and the reception of the 8th floor; runs inside floor34_all.py
def chair_(k, mat):          # few faces: there are many of them
    k.box(mat, -.22, -.22, .42, .22, .22, .48); k.box(mat, -.21, .17, .48, .21, .22, .86)
    for x in (-.19, .19):
        for y in (-.19, .19): k.box('brass', x-.012, y-.012, 0, x+.012, y+.012, .42)
def banquet(k, n=8):
    k.lathe('linen', [(.82, .0), (.80, .70), (.79, .745), (0, .75)], 24, 0, 0); k.lathe('ceramic', [(.05, .75), (.07, .85), (.045, .95), (.06, 1.0)], 10, 0, 0)
    k.leaves('leaf', [((.16*math.cos(a)*r, .16*math.sin(a)*r, 1.02+.16*(1-r)), (math.cos(a), math.sin(a), .8)) for a in np.linspace(0, 6.1, 9) for r in (.3, .9)], .09, random.Random(4))
    for i in range(n):
        a = 2*math.pi*i/n; k.lathe('ceramic', [(0, .757), (.12, .762)], 12, .58*math.cos(a), .58*math.sin(a))
        with k.push(1.06*math.cos(a), 1.06*math.sin(a), 0, math.degrees(a)-90): chair_(k, 'cream')
def event():
    g = EVENT.intersection(HALL).buffer(-.02); ps = S; at = lambda x, y, rz, fn, *a: (k.stack.append(None), k.stack.pop()) and None
    def put_(x, y, rz, fn):
        p = S((x, y))[0]
        with k.push(p[0], p[1], 0, rz): fn()
    prism('deck', g, -.05, 0, sides=False); inn = g.buffer(-.10, join_style=2)
    prism('ceil2', g, H+.16, H+.2, bottom=True, sides=False); prism('ceil2', g.difference(inn), H, H+.17, bottom=True)          # the canopy: a lit white frame with timber battens
    b = g.bounds
    for x in np.arange(b[0]+.25, b[2], .42):
        for l in polys(Polygon([(x, b[1]), (x+.07, b[1]), (x+.07, b[3]), (x, b[3])]).intersection(inn)): prism('wood_c', l, H+.02, H+.15, bottom=True, top=False)
    for x in np.arange(b[0]+1.5, b[2], 3.1):
        for y in np.arange(b[1]+1.3, b[3], 2.9):
            if inn.buffer(-.4).contains(Point(x, y)): lamp(x, y, H+.02, 46)
    for x, y in ((880, 205), (985, 215), (1235, 205), (1330, 215), (1490, 215), (925, 110), (1030, 100), (1245, 95), (1345, 90), (1480, 95)): put_(x, y, 0, lambda: banquet(k))
    def stage(): k.box('walnut', -2.6, -1.2, 0, 2.6, 1.2, .22); k.box('brass', -2.6, -1.21, .18, 2.6, -1.2, .2); k.box('charcoal', -2.3, 1.0, .22, 2.3, 1.1, 2.3); k.box('cove', -2.3, .985, 2.3, 2.3, 1.1, 2.33); k.box('walnutd', -1.9, -.5, .22, -1.35, -.1, 1.28)
    put_(1625, 200, -90, stage)
    def bar(): k.box('walnutd', -1.9, -.3, 0, 1.9, .3, 1.02); k.box('marble', -1.96, -.38, 1.02, 1.96, .34, 1.07); k.box('cove', -1.85, -.315, .1, 1.85, -.3, .13); [fu.vase(k, q, .1, 1.07, .22, .06, 'ceramic', .3) for q in (-1.6, 1.6)]
    put_(1300, 360, 180, bar)
    for q in (-1.3, -.45, .45, 1.3): put_(1300+q/.0374, 325, 0, lambda: (k.lathe('green', [(0, .70), (.17, .70), (.18, .76), (0, .78)], 14, 0, 0), k.box('brass', -.015, -.015, 0, .015, .015, .7), k.lathe('brass', [(.17, 0), (.17, .02), (0, .03)], 14, 0, 0)))
    def corner(w=2.0): k.box('linen', -w/2, .15, .08, w/2, 1.0, .42, .03, 1); k.box('linen', -w/2, .82, .42, w/2, 1.0, .78, .03, 1); k.cyl('walnut', 0, -.5, 0, .36, .38); k.box('rust', w/2-.5, .62, .42, w/2-.12, .8, .74, .03, 1)
    for x, y, r in ((850, 340, 0), (1060, 345, 0), (1625, 350, 90), (760, 130, -125)):
        put_(x, y, r+180, corner)
    for x0, x1 in ((800, 880), (930, 1110), (1190, 1360)): p = S(((x0+x1)/2, 380))[0]; w = (x1-x0)*.0374; (k.push(p[0], p[1]), fu.planter(k, w, .34, .5, 16), k.stack.pop())          # green edge along the courtyard
    for x, y, t in ((735, 185, 2.0), (1700, 30, 2.1), (1700, 300, 1.9), (690, 88, 1.9), (1160, 30, 2.0), (1420, 30, 2.0), (1410, 385, 1.7), (1560, 320, 1.8)): put_(x, y, 0, lambda: fu.plant(k, t, 'charcoal', kind='palm', r=.2))
    def desk(): k.box('walnut', -1.9, -.35, 0, 1.9, .15, 1.0); k.box('marble', -2.0, -.45, 1.0, 2.0, .2, 1.06); k.box('cove', -1.85, -.365, .12, 1.85, -.35, .15); k.box('brass', -.5, -.362, .5, .5, -.35, .56); k.box('tv', .9, -.02, 1.06, 1.35, .0, 1.38); fu.vase(k, -1.4, -.1, 1.06, .24, .07, 'ceramic', .36)
    put_(1800, 350, -83, desk)
    for x, y, r in ((1740, 432, 180), (1660, 432, 180)): put_(x, y, r, lambda: fu.armchair(k, 'green'))
