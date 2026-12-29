"""The Souk apartments, from the 'Apartment Layouts' sheet (Studio 481, 1 Bed 678, 2 Bed 876 sq ft).
Plan axes in feet: x to the right, y from the balcony glass (0) back to the entrance. Run: python apartment.py bed2|bed1|studio [size] [samples]"""
import sys, math, json, numpy as np
from lib import *
import furn as fu
from sky import SUN
which = sys.argv[1]; SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 2048; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 256
M = dict(wall=('#e6e0d6',0), accent=('#b7a48c',0), ceil=('#efe9df',0), cap=('#1d2a28',0), floor=('#b59a7c',0), deck=('#80604a',0), tile=('#cfc7ba',0), tiled=('#a89d8e',0),
  walnut=('#735540',0), walnutd=('#46352a',0), panel=('#cdbfae',0), plaster=('#ddd3c5',0), cream=('#d8cdbd',0), marble=('#e6dfd6',0), boucle=('#d9cfc0',0), linen=('#e9e3d8',0), taupe=('#8d7a68',0),
  olive=('#6b6a48',0), green=('#1f4438',0), rust=('#a3522b',0), grey=('#77706a',0), charcoal=('#34322f',0), sand=('#bfae93',0), rug=('#cbbfae',0), rugc=('#cbbfae',0), canvas=('#e8dfd0',0), curtain=('#efe8dc',0),
  blackm=('#1b1a19',0), brass=('#b98d4f',0), chrome=('#b9b9b9',0), steel=('#8f9091',0), tv=('#0c0c0d',0), sinkd=('#4c4c4c',0), mirror=('#c9cdcd',0), ceramic=('#efece6',0), white=('#ece7de',0), rattan=('#a87b4e',0),
  soil=('#2f241b',0), leaf=('#4a6b34',0), leafstem=('#5a6236',0), glassw=('#ffffff',0), glasst=('#ffffff',0),
  cove=('#ffe0bd',15), ringglow=('#ffe0b8',22), lampglow=('#ffcf96',26), spot=('#ffe6c4',30), wood_c=('#b0906e',0), cap2=('#1d2a28',0), cove_c=('#ffe0bd',14), ceil2=('#efe9df',0), brass_c=('#b98d4f',0), blackm_c=('#1b1a19',0), ringglow_c=('#ffe0b8',22), lampglow_c=('#ffcf96',26))
H = 2.85; T = .4*F; TE = .6*F
sc = reset(WORK+'/sky.exr', 1.15, SPP); k = Kit(M); rnd = random.Random(5); spots = []
f = lambda *a: [x*F for x in a]

def rect_wall(ax, ay, bx, by, holes=(), t=T, mat='wall'): k.wall(mat, (ax*F, ay*F), (bx*F, by*F), t, 0, H, [(a*F, b*F, lo, hi) for a, b, lo, hi in holes], cap='cap')
def door(x, y, hor, w=2.8, open_=95, flip=1, side=1):  # open_=None: pocket door, frame only
    """hinge at (x,y) feet; leaf swings open; frame around the opening"""
    W = w*F; X, Y = x*F, y*F
    with k.push(X, Y, 0, rz=0 if hor else 90):
        for u in (0, W): k.box('walnut', u-.03, -T/2-.012, 0, u+.03, T/2+.012, 2.18)
        k.box('walnut', -.03, -T/2-.012, 2.12, W+.03, T/2+.012, 2.18)
        if open_ is None: return
        with k.push(0 if flip > 0 else W, side*T/2, 0, rz=(open_*side if flip > 0 else 180-open_*side)):
            k.box('walnut', .03, -.02, .01, W-.03, .02, 2.11, .003, 1); 
            for s in (-1, 1): k.tube('brass', [(W-.10, 0, 1.0), (W-.10, s*.055, 1.0), (W-.21, s*.055, 1.0)], .009, 7)
def cove_ceiling(x0, y0, x1, y1, w=.42, drop=.17):
    """feet; perimeter bulkhead with a hidden warm strip and a raised centre"""
    X0, Y0, X1, Y1 = f(x0, y0, x1, y1); z = H-drop
    for a in ((X0, Y0, X1, Y0+w), (X0, Y1-w, X1, Y1), (X0, Y0+w, X0+w, Y1-w), (X1-w, Y0+w, X1, Y1-w)): k.box('ceil2', a[0], a[1], z, a[2], a[3], z+.05)
    e = w-.05
    for a in ((X0+e, Y0+e, X1-e, Y0+e+.02), (X0+e, Y1-e-.02, X1-e, Y1-e), (X0+e, Y0+e, X0+e+.02, Y1-e), (X1-e-.02, Y0+e, X1-e, Y1-e)): k.box('ceil2', a[0], a[1], z+.05, a[2], a[3], z+.075)
    e = w-.11
    for a in ((X0+e, Y0+e, X1-e, Y0+e+.02), (X0+e, Y1-e-.02, X1-e, Y1-e), (X0+e, Y0+e, X0+e+.02, Y1-e), (X1-e-.02, Y0+e, X1-e, Y1-e)): k.box('cove_c', a[0], a[1], z+.052, a[2], a[3], z+.062)
def spot(x, y, z=H-.17, e=26):
    X, Y = x*F, y*F; k.lathe('ceil2', [(.052, z-.004), (.040, z-.001)], 20, X, Y, 0); k.lathe('spot', [(.040, z-.002), (0, z-.002)], 20, X, Y, 0, False); spots.append((X, Y, z-.03, e))
def ceiling(x0, y0, x1, y1): k.box('ceil', *f(x0, y0), H, *f(x1, y1), H+.05)
def glazing(x0, x1, y=0, zlo=0, hi=2.55, n=3, cur=True):
    X0, X1 = f(x0, x1); w = X1-X0
    k.box('blackm', X0, -.05, zlo, X1, .05, zlo+.03); k.box('blackm', X0, -.05, hi-.05, X1, .05, hi)
    for i in range(n+1): u = X0+w*i/n; k.box('blackm', u-.022, -.045, zlo, u+.022, .045, hi)
    k.box('glasst', X0, -.006, zlo+.03, X1, .006, hi-.05)
    if cur:
        cw = min(.62, w*.24)
        for u in (X0+cw/2-.12, X1-cw/2+.12):
            with k.push(u, .17, 0): fu.curtain(k, cw, H-.05)
        k.box('blackm', X0-.2, .15, H-.06, X1+.2, .19, H-.04)
def balcony(x0, x1, d):
    X0, X1, D = *f(x0, x1), d*F
    k.box('deck', X0, -D, -.12, X1, -TE/2, -.005); k.box('white', X0-.1, -D-.12, -.3, X1+.1, -D, .02)
    for u in (X0-.12, X1): k.box('white', u, -D-.12, -.3, u+.12, -TE/2, 2.62)
    k.box('wood_c', X0-.12, -D-.12, 2.62, X1+.12, -TE/2, 2.70); n = int((X1-X0)/.14)
    with k.push((X0+X1)/2, -D+.02, 0): k.box('glasst', -(X1-X0)/2, -.006, .42, (X1-X0)/2, .006, 1.08); k.box('blackm', -(X1-X0)/2, -.02, 1.08, (X1-X0)/2, .02, 1.11)
    if d > 4:
        with k.push((X0+X1)/2, -D+.20, 0): fu.planter(k, X1-X0-.02, .30, .40)
    else:
        with k.push((X0+X1)/2, -D+.10, 0): fu.planter(k, X1-X0-.02, .16, .34, 45)
    for u in ((X0*.75+X1*.25), (X0*.25+X1*.75)): k.cyl('blackm_c', u, -D/2, 2.52, 2.62, .045); spots.append((u, -D/2, 2.50, 12)); k.lathe('spot', [(.035, 2.518), (0, 2.518)], 16, u, -D/2, 0, False)
def at(x, y, z=0, rz=0): return k.push(x*F, y*F, z, rz)

rooms = []
def room(id, name, dims, x, y, cx, cy, tx, ty, th=1.35, eye=1.5, fov=62): rooms.append(dict(id=id, name=name, dims=dims, at=[x*F, -y*F], cam=[cx*F, eye, -cy*F], look=[tx*F, th, -ty*F], fov=fov))

if which == 'bed2':
    W, D = 25.5, 25.4; title = '2 Bed Apartment'; area = 876; bal = 7
    rect_wall(-.3, 0, W+.3, 0, [(1.7, 9.3, 0, 2.55), (11.6, 14.6, 1.35, 2.35), (16.9, 24.5, 0, 2.55)], TE); rect_wall(-.3, D+.3, W+.3, D+.3, [(11.4, 14.6, 0, 2.15)], TE)
    rect_wall(-.3, 0, -.3, D+.3, (), TE); rect_wall(W+.3, 0, W+.3, D+.3, (), TE)
    rect_wall(10.2, 0, 10.2, 12.2, [(4.3, 6.9, 0, 2.15)]); rect_wall(15.3, 0, 15.3, 12.2)                        # bedroom / centre walls
    rect_wall(0, 12.2, 10.2, 12.2, [(7.0, 9.8, 0, 2.15)]); rect_wall(15.3, 12.2, W, 12.2, [(.4, 3.2, 0, 2.15)])
    rect_wall(10.2, 7.4, 15.3, 7.4); rect_wall(10.2, 10.6, 15.3, 10.6); rect_wall(5.0, 18.2, 5.0, D, [(3.6, 6.2, 0, 2.15)]); rect_wall(0, 18.2, 5.0, 18.2)
    k.box('cap2', *f(10.4, 7.6), H-.02, *f(15.1, 10.4), H)
    k.box('floor', *f(0, 0), -.05, *f(10.2, 12.2), 0); k.box('floor', *f(15.3, 0), -.05, *f(W, 12.2), 0); k.box('floor', *f(10.2, 10.6), -.05, *f(15.3, 12.2), 0); k.box('floor', *f(0, 12.2), -.05, *f(W, 18.2), 0); k.box('floor', *f(5.0, 18.2), -.05, *f(W, D), 0)
    k.box('tile', *f(10.2, 0), -.05, *f(15.3, 7.4), .002); k.box('tile', *f(0, 18.2), -.05, *f(5.0, D), .002)
    ceiling(-.3, -.3, W+.3, D+.6); cove_ceiling(.0, .0, 10.0, 12.0); cove_ceiling(15.5, 0, W, 12.0); cove_ceiling(0, 12.4, W, D)
    glazing(1.4, 9.0); glazing(16.6, 24.2); glazing(11.3, 14.3, 0, 1.35, 2.35, 2, False); balcony(.6, W-.6, bal)
    door(7.0, 12.2, True, flip=-1, side=-1, open_=88); door(15.7, 12.2, True, flip=1, side=-1, open_=88); door(10.2, 4.3, False, 2.6, open_=None); door(5.0, 21.8, False, 2.6, open_=None); door(11.1, D+.3, True, 3.2, open_=0)
    # primary bedroom: headboard on the outer wall
    for x, side, cov in ((0, -90, 'olive'), (W, 90, 'sand')):
        s = 1 if x == 0 else -1
        with at(x, 5.4, 0, 90 if x == 0 else -90): fu.headwall(k, 10.6*F, H-.0)
        with at(x+s*(.35+3.4), 5.4, 0, 90 if x == 0 else -90): fu.bed(k, cov, 1.55, 1.95)
        for dy in (-3.35, 3.35):
            with at(x+s*.18, 5.4+dy, 0, 90 if x == 0 else -90): fu.nightstand(k, True, .42)
        with at(x+s*3.2, 12.0, 0, 0): fu.wardrobe(k, 6.2*F, 2.5, .5)
        with at(x+s*3.8, 5.4, H-.0, 0):
            pass
        for sx, sy in ((1.0, 2), (1.0, 8.8), (8.9, 1.2), (8.9, 10.6)): spot(x+s*sx, sy)
    with at(9.95, 9.6, 0, -90): fu.slats(k, 1.0, 2.45, .03)
    with at(15.55, 5.0, 0, 90): fu.tvunit(k, 1.7, H, 1.1)
    with at(9.96, 9.6, 1.55, -90): fu.art(k, .62, .86, 1)
    # ensuite between the bedrooms
    with at(15.1, 3.4, 0, -90): fu.vanity(k, .8)
    with at(15.1, 6.1, 0, -90): fu.wc(k)
    with at(10.4, 0.35, 0, 0):
        k.box('tiled', 0, .0, 0, 4.7*F, .02, 1.3)
    k.box('glassw', *f(10.4, 2.35), .04, *f(12.7, 2.38), 2.05); k.box('blackm', *f(10.4, 2.3), 0, *f(15.1, 2.42), .03)
    with at(12.7, .42, 0, 180):
        k.tube('blackm', [(0, 0, 1.0), (0, 0, 1.25)], .012); k.cyl('blackm', 0, -.33, 2.10, 2.12, .11); k.tube('blackm', [(0, -.33, 2.12), (0, -.33, H)], .010)
    spot(12.7, 4.8, H-.002, 30); spot(12.7, 1.3, H-.002, 22)
    # lounge
    with at(0, 15.4, 0, 90): fu.slats(k, 1.55, H-.18, .03)
    with at(4.5, 16.6, 0, 0): fu.rug(k, 2.6, 2.1)
    with at(.35, 15.35, 0, 90): fu.sofa(k, 1.75, .90, 0)
    with at(5.0, 15.3): fu.coffee(k, .40, .34)
    with at(7.3, 18.3, 0, -28): fu.armchair(k)
    with at(9.0, 13.4, 0, -115): pass
    with at(3.7, 12.42, 0, 180): fu.tvunit(k, 1.9, H, 1.25)
    with at(12.75, 10.8, 0, 180): k.box('accent', -2.35*F, -.02, 0, 2.35*F, 0, H-.18); 
    with at(12.75, 10.88, 1.6, 180): fu.art(k, .9, 1.15, 0)
    with at(12.75, 11.2, 0, 180): k.box('walnut', -.55, -.16, .72, .55, .10, .78, .006); fu.vase(k, .3, -.03, .78, .24, .07, 'ceramic', .4); fu.vase(k, .12, -.05, .78, .15, .05, 'charcoal', 0)
    k.clip = (.05*F, 9*F, 12.5*F, 18.0*F)
    with at(1.0, 17.3): fu.plant(k, 1.6, kind='palm')
    k.clip = None
    with at(5.3, 19.6, 1.55, 90): fu.art(k, .72, .95, 2)
    # dining + kitchen
    with at(20.0, 16.1, 0, 0): fu.dining(k, 1.75, .9, 3)
    for x in (18.1, 20.0, 21.9):
        with at(x, 16.3): 
            k.cyl('blackm_c', 0, 0, H-.025, H, .05); k.cyl('blackm_c', 0, 0, 1.85, H, .003, seg=6); k.lathe('blackm_c', [(0, 1.87), (.025, 1.86), (.035, 1.80), (.10, 1.785), (.17, 1.755), (.166, 1.751)], 32); k.lathe('lampglow_c', [(.095, 1.775), (.05, 1.745), (0, 1.735)], 20); spots.append((x*F, 16.3*F, 1.72, 9))
    with at(W, 13.6, 0, -90): pass
    k.clip = (0, (W-.05)*F, 12.5*F, D*F)
    with at(W-.9, 13.6): fu.plant(k, 1.9, kind='broad')
    k.clip = None
    with at(W, 21.7, 0, -90): fu.counter(k, 6.4*F, .6, hob=True, oven=True, upper=1, H=H-.17)
    with at(W-1.25, D, 0, 0): pass
    with at(21.0, D, 0, 0): fu.counter(k, 4.9*F, .6, sink=0.0, upper=1, H=H-.17)
    with at(17.35, D, 0, 0): fu.fridge(k, .72, 2.0)
    k.box('walnut', *f(18.56, D-2.2), 2.01, *f(16.18, D), H-.17); k.box('walnut', *f(16.1, D-2.25), 0, *f(16.17, D), H-.17)
    with at(19.6, 21.1, 0, 0):
        k.box('cream', -.95, -.32, .0, .95, .32, .88); k.box('walnut', -.95, -.335, .0, .95, -.32, .88); k.box('marble', -1.05, -.42, .88, 1.05, .36, .92, .006, 2)
        for x in (-.6, 0, .6):
            with k.push(x, -.52, 0, 180): fu.stool(k)
        k.lathe('ceramic', [(0, .92), (.08, .92), (.19, 1.0), (.185, 1.005), (.07, .935), (0, .935)], 32, .35, .02); k.ell('rust', .31, 0, .985, .038, .038, .036, 12); k.ell('olive', .39, .05, .985, .038, .038, .036, 12); k.ell('rust', .37, -.04, .985, .036, .036, .036, 12)
    # common bath
    with at(0, 23.9, 0, 90): fu.wc(k)
    with at(2.3, 18.4, 0, 180): fu.vanity(k, .85)
    with at(4.8, 24.6, 0, -90): pass
    k.box('tiled', *f(0, D-.06), 0, *f(4.8, D), H); spot(2.4, 20.2, H-.002, 30); spot(2.4, 23.6, H-.002, 24)
    with at(10.2, D-.0, 0, 0): k.box('walnut', -.75, -.06, 0, .30, 0, H-.18); k.box('mirror', -.62, -.066, .35, -.1, -.058, 2.1)
    for x, y in ((3, 13.2), (8.5, 13.2), (3, 17.6), (7.6, 18.6), (12.8, 14.5), (12.8, 19), (12.8, 23.5), (16.5, 13.2), (21.5, 13.2), (17.5, 19.2), (22, 19.2), (16.6, 22.4), (21.5, 22.6)): spot(x, y, H-.002 if not (y < 13.4 or x > W-1.4 or y > D-1.4) else H-.17, 24)
    for x, r in ((4.2, 180), (6.9, 180)): 
        with at(x, -5.0 + (0 if x < 5 else .1), 0, 0 if x < 5 else 0): pass
    with at(3.0, -1.35, 0, 25): fu.lounge_chair(k)
    with at(7.6, -1.35, 0, -25): fu.lounge_chair(k)
    with at(5.3, -2.7): fu.teatable(k)
    with at(1.5, -1.3, -.005): pass
    k.clip = (0, W*F, -6*F, -.45*F)
    with at(12.8, -2.6, -.005): fu.plant(k, 1.35, 'charcoal', kind='palm')
    k.clip = None
    with at(18.4, -1.35, 0, 25): fu.lounge_chair(k)
    with at(22.4, -1.35, 0, -25): fu.lounge_chair(k)
    with at(20.4, -2.7): fu.teatable(k)
    room('living', 'Lounge', "11'-0\" × 12'-6\"", 5.6, 15.6, 12.1, 14.5, 1.6, 15.7, 1.0); room('kitchen', 'Kitchen & Dining', "Kitchen 7'-0\" × 6'-0\"", 20.4, 18.8, 11.2, 14.6, 22.5, 20.6, 1.0)
    room('bed1', 'Primary Bedroom', "10'-0\" × 12'-0\"", 5.2, 5.4, 9.2, 10.4, 2.0, 4.2, .85); room('bed2', 'Second Bedroom', "10'-0\" × 12'-0\"", 20.5, 5.4, 16.3, 10.4, 23.4, 4.2, .85)
    room('bath1', 'Ensuite Bath', "7'-0\" × 4'-6\"", 12.7, 4.0, 11.1, 6.7, 14.0, 1.0, 1.15, 1.5, 78); room('bath2', 'Common Bath', "7'-0\" × 4'-6\"", 2.4, 21.6, 4.2, 24.8, 1.6, 19.0, 1.15, 1.5, 78); room('balcony', 'Balcony', "7'-0\" wide", 12.8, -3.4, 24.4, -3.5, 6, -4.0, 1.12, 1.55, 66)
    gates = [(1.7, 9.0, -.9, .9), (17.2, 24.2, -.9, .9)]; start = (12.8, 14.2)
elif which == 'bed1':
    W, D = 21.6, 21.4; title = '1 Bed Apartment'; area = 678; bal = 5
    rect_wall(-.3, 0, W+.3, 0, [(1.7, 9.3, 0, 2.55), (12.0, 21.0, 0, 2.55)], TE); rect_wall(-.3, D+.3, W+.3, D+.3, [(18.0, 21.2, 0, 2.15)], TE); rect_wall(-.3, 0, -.3, D+.3, (), TE); rect_wall(W+.3, 0, W+.3, D+.3, (), TE)
    rect_wall(10.2, 0, 10.2, 15.0, [(11.2, 14.0, 0, 2.15)]); rect_wall(0, 15.0, 10.2, 15.0, [(4.0, 6.6, 0, 2.15)]); rect_wall(7.2, 15.0, 7.2, D); rect_wall(10.2, 15.0, 10.2, D)
    k.box('cap2', *f(7.4, 15.2), H-.02, *f(10.0, D), H)
    k.box('floor', *f(0, 0), -.05, *f(W, 15.0), 0); k.box('floor', *f(10.2, 15.0), -.05, *f(W, D), 0); k.box('tile', *f(0, 15.0), -.05, *f(7.2, D), .002)
    ceiling(-.3, -.3, W+.3, D+.6); cove_ceiling(0, 0, 10.0, 14.8); cove_ceiling(10.4, 0, W, D)
    glazing(1.4, 9.0); glazing(11.7, 20.7, n=4); balcony(.6, W-.6, bal)
    door(10.2, 11.2, False, side=1, open_=88, flip=-1); door(4.0, 15.0, True, 2.6, open_=None); door(17.7, D+.3, True, 3.2, open_=0)
    with at(0, 6.0, 0, 90): fu.headwall(k, 11.6*F, H)
    with at(3.75, 6.0, 0, 90): fu.bed(k, 'olive', 1.6, 2.0)
    for dy in (-3.5, 3.5):
        with at(.18, 6.0+dy, 0, 90): fu.nightstand(k, True, .44)
    with at(9.98, 5.4, 0, -90): fu.tvunit(k, 1.8, H, 1.1)
    with at(1.9, 14.8, 0, 0): fu.wardrobe(k, 3.7*F, 2.5, .5)
    k.clip = (0, 9.95*F, .7*F, 14*F)
    with at(9.1, 1.7): fu.plant(k, 1.4, kind='palm')
    k.clip = None
    for sx, sy in ((1.0, 2.2), (1.0, 9.8), (8.9, 1.3), (8.9, 9.0), (5, 13.6)): spot(sx, sy)
    with at(3.4, D, 0, 0): k.box('tiled', -3.4*F, -.02, 0, 3.7*F, 0, H)
    with at(0, 17.0, 0, 90): fu.vanity(k, .85)
    with at(7.0, 17.6, 0, -90): fu.wc(k)
    with at(0, D-.1, 0, 0): fu.shower(k, 7.0*F, .82, 2.05)
    spot(3.5, 16.9, H-.002, 30); spot(3.5, 20.0, H-.002, 24)
    # lounge
    with at(10.42, 6.0, 0, 90): fu.slats(k, 2.3, H-.18, .03); 
    with at(10.52, 6.0, 0, 90): fu.tvunit(k, 2.0, H, 1.35)
    with at(W-3.6, 5.6, 0, 0): fu.rug(k, 1.75, 2.9)
    with at(W-.1, 5.8, 0, -90): fu.sofa(k, 2.35, .92, 0)
    with at(W-5.0, 5.6): fu.coffee(k, .42, .34)
    with at(W-.02, 5.8, 1.65, -90): fu.art(k, 1.25, .85, 1)
    k.clip = (0, (W-.05)*F, .7*F, D*F)
    with at(W-.9, 1.3): fu.plant(k, 1.6, kind='broad')
    k.clip = None
    with at(15.3, 1.9, 0, 165): fu.armchair(k)
    with at(W-2.75, 11.7, 0, 90): fu.dining(k, 1.2, .8, 2)
    with at(W-2.75, 11.7): k.cyl('blackm_c', 0, 0, H-.025, H, .05); k.cyl('blackm_c', 0, 0, 1.85, H, .003, seg=6); k.lathe('blackm_c', [(0, 1.89), (.03, 1.88), (.04, 1.80), (.16, 1.785), (.26, 1.745), (.255, 1.741)], 36); k.lathe('lampglow_c', [(.15, 1.775), (.06, 1.735), (0, 1.725)], 20); spots.append(((W-2.75)*F, 11.7*F, 1.71, 14))
    with at(W, 11.7, 1.55, -90): fu.art(k, .75, 1.0, 0)
    # kitchen 7 x 6
    with at(13.9, D, 0, 0): fu.counter(k, 7.0*F, .6, sink=.45, hob=False, upper=1, H=H-.17)
    with at(10.4, 17.4, 0, 90): fu.counter(k, 4.0*F, .6, hob=True, oven=True, upper=1, H=H-.17)
    with at(16.9, D, 0, 0): k.box('walnut', .15, -.62, 0, .17, 0, H-.17)
    with at(15.2, 15.6, 0, 0):
        k.box('cream', -.62, -.22, 0, .62, .22, .88); k.box('walnut', -.62, -.235, 0, .62, -.22, .88); k.box('marble', -.70, -.42, .88, .70, .27, .92, .006, 2)
        for x in (-.33, .33):
            with k.push(x, -.50, 0, 180): fu.stool(k)
        k.lathe('ceramic', [(0, .92), (.07, .92), (.16, .99), (.155, .995), (.06, .935), (0, .935)], 32, -.2, .05); k.ell('rust', -.23, .04, .98, .036, .036, .034, 12); k.ell('olive', -.16, .07, .98, .036, .036, .034, 12)
    with at(W-.05, 19.0, 0, -90): k.box('walnut', -.55, -.02, 0, .55, 0, H-.18); k.box('mirror', -.3, -.03, .4, .3, -.02, 2.1)
    for x, y in ((12, 1.3), (16, 1.3), (20.3, 9), (11.8, 10.8), (15.2, 9.4), (15.6, 13), (19.6, 15.6), (13.6, 18.4), (16.5, 18.6), (19.6, 19)): spot(x, y, H-.17 if (y < 1.4 or x > W-1.4 or y > D-1.4 or x < 11.7) else H-.002, 24)
    with at(13.4, -1.15, 0, 22): fu.lounge_chair(k)
    with at(18.0, -1.15, 0, -22): fu.lounge_chair(k)
    with at(15.7, -1.9): fu.teatable(k, .24)
    k.clip = (.7*F, W*F, -4*F, -.45*F)
    with at(2.2, -1.5, -.005): fu.plant(k, 1.5, 'charcoal', kind='palm')
    k.clip = None
    room('living', 'Lounge', "11'-0\" × 12'-6\"", 15.8, 5.6, 12.0, 13.2, 18.8, 3.0, 1.0); room('kitchen', 'Kitchen & Dining', "Kitchen 7'-0\" × 6'-0\"", 15.2, 16.2, 17.2, 8.6, 13.2, 19.0, 1.0)
    room('bed1', 'Bedroom', "10'-0\" × 12'-0\"", 5.2, 6.4, 9.2, 12.6, 1.6, 4.4, .85); room('bath1', 'Bath', "7'-0\" × 4'-6\"", 3.6, 18.0, 6.5, 15.7, 1.6, 19.4, 1.15, 1.5, 78); room('balcony', 'Balcony', "5'-0\" wide", 10.8, -2.4, 3.6, -3.1, 17, -2.0, 1.05, 1.5, 68)
    gates = [(2.0, 9.0, -.9, .9), (12.3, 20.4, -.9, .9)]; start = (13.4, 12.6)
else:
    W, D = 13.0, 24.6; title = 'Studio Apartment'; area = 481; bal = 3
    rect_wall(-.3, 0, W+.3, 0, [(1.4, 12.2, 0, 2.55)], TE); rect_wall(-.3, D+.3, W+.3, D+.3, [(1.2, 4.4, 0, 2.15)], TE); rect_wall(-.3, 0, -.3, D+.3, (), TE); rect_wall(W+.3, 0, W+.3, D+.3, (), TE)
    rect_wall(5.8, 13.6, W, 13.6); rect_wall(5.8, 13.6, 5.8, 18.6, [(1.4, 4.0, 0, 2.15)]); rect_wall(5.8, 18.6, W, 18.6)
    k.box('floor', *f(0, 0), -.05, *f(W, 13.6), 0); k.box('floor', *f(0, 13.6), -.05, *f(5.8, 18.6), 0); k.box('floor', *f(0, 18.6), -.05, *f(W, D), 0); k.box('tile', *f(5.8, 13.6), -.05, *f(W, 18.6), .002)
    ceiling(-.3, -.3, W+.3, D+.6); cove_ceiling(0, 0, W, 13.4); glazing(1.1, 11.9, n=4); balcony(.4, W-.4, bal)
    door(5.8, 15.0, False, 2.6, side=-1, open_=88); door(.9, D+.3, True, 3.2, open_=0)
    with at(W, 7.6, 0, -90): fu.headwall(k, 11.4*F, H)
    with at(W-3.75, 7.8, 0, -90): fu.bed(k, 'olive', 1.6, 2.0)
    for dy in (-3.5, 3.5):
        with at(W-.18, 7.8+dy, 0, -90): fu.nightstand(k, True, .44)
    with at(0, 7.8, 0, 90): fu.slats(k, 2.1, H-.18, .03)
    with at(.1, 7.8, 0, 90): fu.tvunit(k, 1.9, H, 1.25)
    with at(2.6, 2.5, 0, 150): fu.armchair(k)
    with at(5.6, 1.9): fu.teatable(k, .22, .46)
    k.clip = (.05*F, W*F, .7*F, 18*F)
    with at(.95, 12.4): fu.plant(k, 1.6, kind='palm')
    k.clip = None
    k.clip = (0, (W-.05)*F, .7*F, D*F)
    with at(W-1.0, 1.3): fu.plant(k, 1.6, kind='broad')
    k.clip = None
    with at(W, 16.8, 0, -90): fu.wc(k)
    with at(9.6, 18.4, 0, 0): fu.vanity(k, .8)
    with at(W, 13.8, 0, 180): fu.shower(k, 1.0, .75, 2.05)
    k.box('tiled', *f(6.0, 13.8), 0, *f(W, 13.86), H)
    spot(8.6, 16.2, H-.002, 28); spot(11.4, 15.6, H-.002, 24)
    with at(W, 21.8, 0, -90): fu.counter(k, 5.4*F, .6, hob=True, oven=True, upper=1, H=H-.17)
    with at(8.6, 18.8, 0, 180): fu.counter(k, 4.0*F, .6, sink=0.0, upper=1, H=H-.17)
    with at(9.6, D, 0, 0): fu.fridge(k, .7, 2.0)
    with at(7.0, D-.6, 0, 0): k.box('marble', -.38, -.6, .86, .38, .12, .90, .005, 2); k.box('walnut', -.36, -.58, 0, -.32, .1, .86); k.box('walnut', .32, -.58, 0, .36, .1, .86)
    with at(6.6, 21.3, 0, 0): fu.stool(k)
    with at(0, 16.6, 0, 90): k.box('mirror', -.35, -.03, .4, .35, -.02, 2.1); k.box('brass', -.37, -.02, .38, .37, 0, 2.12)
    with at(0, 20.6, 1.55, 90): fu.art(k, .8, 1.0, 0)
    for sx, sy in ((1.1, 1.3), (6.5, .9), (11.9, 1.3), (11.9, 12.4), (1.1, 12.4)): spot(sx, sy)
    for sx, sy in ((2.9, 15.4), (2.9, 19), (2.9, 22.6), (7.4, 21.4), (10, 21.4)): spot(sx, sy, H-.002, 24)
    with at(9.6, -.55, 0, 10): fu.lounge_chair(k)
    k.clip = (.5*F, W*F, -2.6*F, -.45*F)
    with at(1.8, -1.1, -.005): fu.plant(k, 1.4, 'charcoal', kind='palm')
    k.clip = None
    room('living', 'Studio Room', "10'-0\" × 12'-0\"", 6.0, 7.2, 2.0, 12.9, 10.6, 4.4, .9, 1.5, 66); room('kitchen', 'Kitchen', "7'-0\" × 5'-0\"", 9.4, 21.6, 2.2, 20.4, 11.6, 21.9, 1.05, 1.5, 68); room('bath1', 'Bath', "7'-0\" × 4'-6\"", 9.4, 16.2, 6.5, 17.6, 12.0, 14.8, 1.1, 1.5, 78); room('balcony', 'Balcony', "3'-0\" wide", 6.5, -1.5, 3.4, -1.6, 12, -2.4, 1.1, 1.5, 70)
    gates = [(1.8, 11.6, -.9, .9)]; start = (3.0, 16.8)

dx = dict(bed2=(11.4, 14.6), bed1=(18.0, 21.2), studio=(1.2, 4.4))[which]; k.box('walnutd', dx[0]*F, D*F-.004, -.05, dx[1]*F, (D+.6)*F, .013)      # entrance threshold
for x, y, z, e in spots: light('SPOT', (x, y, z), e*1.0, (1, .85, .68), .04, (0, 0, 0), 118, .85)
sdir = Vector(SUN.tolist()); light('SUN', (0, 0, 20), 7.5, (1, .62, .34), 1.6, sdir.to_track_quat('Z', 'Y').to_euler())
# neighbouring slab, so the balcony is lit like one floor of a tower rather than a lone box
import walk, pickle
ground, (free, gx, gy) = walk.grid(k.parts, W*F, D*F, bal*F, [f(*g) for g in gates], f(*start), debug=f'{WORK}/walk_{which}.png')
for r in rooms:
    x, y = r['cam'][0], -r['cam'][2]; Y, X = np.nonzero(free); d = np.hypot(gx+(X+.5)*walk.CELL-x, gy+(Y+.5)*walk.CELL-y); print(r['id'], 'camera is', round(float(d.min()), 2), 'm from open floor')
meta = dict(id=which, title=title, area=area, W=W*F, D=D*F, H=H, bal=bal*F, rooms=rooms, walk=ground)
if '--meta' in sys.argv:      # rooms, cameras and walkable floor only; keeps the finished bake
    q = f'{WORK}/{which}.pkl'; d = pickle.load(open(q, 'rb')); d['meta'] = meta; pickle.dump(d, open(q, 'wb')); sys.exit()
ISL = ('leaf', 'leafstem')
if '--dump' in sys.argv: print(json.dumps(meta)[:300])
all_parts = k.parts; k.parts = [p for p in all_parts if p[0] in ISL]; leaf = k.mesh('leaves'); k.parts = [p for p in all_parts if p[0] not in ISL]; ob = k.mesh('apt')
print(which, 'faces', len(ob.data.polygons), len(leaf.data.polygons), flush=True)
if '--view' in sys.argv:      # quick Cycles look at each room for checking the model
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = 480, 300; sc.cycles.samples = 10; sc.cycles.use_denoising = True; sc.view_settings.exposure = .3
    for r in rooms:
        c = Vector((r['cam'][0], -r['cam'][2], r['cam'][1])); l = Vector((r['look'][0], -r['look'][2], r['look'][1])); co.location = c; co.rotation_euler = (l-c).to_track_quat('-Z', 'Y').to_euler(); cam.angle = math.radians(r['fov']*1.35); cam.clip_start = .02
        sc.render.filepath = f'{WORK}/v_{which}_{r["id"]}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
vc = bake_vertex(leaf, 48); 
def seen(c, n):       # undersides and roof slab are never on show, outer faces only from far away in the floor plan
    if (n[2] < -.9 and c[2] < .01) or (n[2] > .9 and c[2] > H+.03): return 0
    o = .3*F+TE*.4; return .25 if (c[0] < -o and n[0] < -.5) or (c[0] > W*F+o and n[0] > .5) or (c[1] > D*F+o and n[1] > .5) or c[1] < -bal*F-.1 else 1
lm = bake_lightmap(ob, SIZE, SPP, seen=seen)
np.savez_compressed(f'{WORK}/{which}.npz', lm=lm.astype(np.float16), vc=vc.astype(np.float32))
pickle.dump(dict(meta=meta, main=extract(ob, uv=True), leaf=extract(leaf, vcol=vc)), open(f'{WORK}/{which}.pkl', 'wb')); print('baked', which)
