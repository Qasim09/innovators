"""The Souk tower, garden, road and the surrounding city, modelled from the project renders.
x runs along the garden front (y=0), 60 m x 33 m. Run: python tower.py [size] [samples] [--view]"""
import sys, math, pickle, numpy as np
from lib import *
import furn as fu
from sky import SUN
args = [a for a in sys.argv[1:] if not a.startswith('-')]; SIZE = int(args[0]) if args else 4096; SPP = int(args[1]) if len(args) > 1 else 96
M = dict(white=('#ebe7df',0), white2=('#d9d4ca',0), dark=('#2f2d2c',0), dark2=('#46423f',0), slab=('#3a3735',0), blackm=('#1b1a19',0), walnut=('#7b5a40',0), soffit=('#a5835f',0), brass=('#b98d4f',0), wallin=('#cdbda6',0),
  win=('#ffc68a',1.15), winc=('#ffc68a',1.15), podwin=('#ffc27e',2.6), podwinc=('#ffc27e',2.6), cove=('#ffcf98',14), sign=('#ffe9cc',7), lamp=('#ffd9a6',30), glassr=('#ffffff',0), roofl=('#c9c0b2',0),
  grass=('#5b7038',0), paving=('#b3a491',0), brick=('#9a6650',0), road=('#4a4a4c',0), kerb=('#b9b4aa',0), water=('#23413f',0), line=('#e6e2d6',0), soil=('#3a2d22',0), rock=('#8f8678',0), pool=('#3d8f98',0), deck=('#927154',0), linen=('#ece6da',0), screen=('#22282a',0),
  car1=('#16181b',0), car2=('#c9c9c6',0), car3=('#5b1f1d',0), carg=('#15191c',0), head=('#fff1d2',22), tail=('#ff3a22',9), charcoal=('#34322f',0), rattan=('#a87b4e',0), ceramic=('#e9e4da',0),
  leaf=('#4f7034',0), leaf2=('#5f7a35',0), leafp=('#b06f98',0), leafstem=('#5a6236',0), bark=('#5a4636',0))
sc = reset(WORK+'/sky.exr', 1.15, SPP); k = Kit(M); rnd = random.Random(3)
Z0, FH, N = 11.4, 3.5, 7; ROOF = Z0+FH*N; LX, LY = 60., 33.; C = 9.
def panel(x0, x1, proj, seed, rows=range(N), glassy=1.35, cells=2, green=True):
    """white picture-frame bay facing -y in local space; proj = how far it stands out"""
    r = random.Random(seed); y = -proj; z0 = Z0+FH*rows[0]; z1 = Z0+FH*(rows[-1]+1); t = .34
    k.box('white', x0, y, z0-.25, x0+t, glassy, z1); k.box('white', x1-t, y, z0-.25, x1, glassy, z1); k.box('white', x0, y, z1, x1, glassy, z1+.3); k.box('white', x0, y, z0-.25, x1, glassy, z0)
    side = r.random() < .5
    for i in rows:
        a, b = Z0+FH*i, Z0+FH*(i+1)
        if i > rows[0]: k.box('white', x0+t, y, a-.16, x1-t, glassy, a+.12)
        side = not side; w = x1-x0-2*t; cut = [x0+t]; q = r.uniform(.28, .36)
        if cells == 2: cut += [x0+t+w*(q if side else 1-q)]
        elif cells == 3: cut += [x0+t+w*(.22 if side else .46), x0+t+w*(.54 if side else .78)]
        cut += [x1-t]
        for j in range(len(cut)-1):
            u0, u1 = cut[j], cut[j+1]
            if j: k.box('white', u0-.13, y, a+.12, u0+.13, glassy, b-.16)
            u0 += .13 if j else 0; u1 -= .13 if j < len(cut)-2 else 0; ww = u1-u0
            wood = ww < 2.6; k.box('win', u0, glassy-.05, a+.1, u1, glassy, b-.1); k.box('soffit', u0, y+.1, b-.19, u1, glassy-.05, b-.165)
            if wood: k.box('walnut', u0, glassy-.35, a+.12, u0+ww*.42, glassy-.06, b-.16)
            n = max(1, round(ww/1.25))
            for m in range(n+1): X = u0+ww*m/n; k.box('blackm', X-.035, glassy-.12, a+.1, X+.035, glassy-.05, b-.1)
            k.box('blackm', u0, glassy-.12, b-.62, u1, glassy-.05, b-.56); k.box('glassr', u0, y+.12, a+.12, u1, y+.14, a+1.05); k.box('blackm', u0, y+.10, a+1.05, u1, y+.16, a+1.09)
            if green and r.random() < (.75 if ww > 2.6 else .45):
                L = min(ww*.6, 2.4); cx = (u1-L/2-.1) if r.random() < .6 else (u0+L/2+.1); k.box('white2', cx-L/2, y+.18, a+.12, cx+L/2, y+.55, a+.55); hedge(cx-L/2, cx+L/2, y+.2, y+.55, a+.5, .55, r, 'leaf2' if r.random() < .5 else 'leaf', 26)
def hedge(x0, x1, y0, y1, z, h, r, mat='leaf', dens=22, hang=0, size=.3):
    n = int((x1-x0)*max(.5, (y1-y0))*dens); P = []
    for _ in range(n):
        x = r.uniform(x0, x1); y = r.uniform(y0-.12, y1+.12); q = r.random(); P.append(((x, y, z+h*q*(.7+.3*math.sin(x*2.3))), ((r.random()-.5), (y-(y0+y1)/2)*2, .7)))
    if hang:
        for _ in range(int((x1-x0)*dens*.7)): x = r.uniform(x0, x1); d = r.random()**1.4*hang*(.55+.45*math.sin(x*1.7+math.sin(x*.6)*3)); P.append(((x, y0-.12-.1*r.random(), z-d), (0, -1, -.3)))
    k.leaves(mat, P, size, r)
def tree(x, y, z, h, r, mat='leaf', n=520, size=.55):
    with k.push(x, y, z, r.uniform(0, 360)):
        k.tube('bark', [(0, 0, 0), (.05*h*.2, 0, h*.25), (0, .03*h*.3, h*.5)], .028*h, 7)
        blobs = [(0, 0, h*.72, h*.27)]
        for i in range(5): a = i*1.257+r.random(); d = h*r.uniform(.16, .24); zz = h*r.uniform(.52, .78); blobs.append((d*math.cos(a), d*math.sin(a), zz, h*r.uniform(.14, .2))); k.tube('bark', [(0, 0, h*.38), (d*.6*math.cos(a), d*.6*math.sin(a), zz-h*.08)], .012*h, 5)
        P = []; S = sum(b[3]**2 for b in blobs)
        for bx, by, bz, br in blobs:
            for _ in range(int(n*br*br/S)):
                a = r.uniform(0, 6.2832); c = r.uniform(-.75, 1); s = math.sqrt(1-min(1, c*c)); q = br*r.uniform(.72, 1.05); P.append(((bx+q*s*math.cos(a), by+q*s*math.sin(a), bz+q*c*.85), (s*math.cos(a), s*math.sin(a), c+.25)))
        k.leaves(mat, P, size, r, .15)
def sweep(mat, loops):
    """closed tubes between 2D loops: loops = list of [(x, z)...] with y"""
    n = len(loops[0][0]); v = [(p[0], y, p[1]) for pts, y in loops for p in pts]; f = []
    for a in range(len(loops)):
        b = (a+1) % len(loops)
        for i in range(n): j = (i+1) % n; f.append((a*n+i, a*n+j, b*n+j, b*n+i))
    # flat shaded across the section, smooth along it: split by strip
    for a in range(len(loops)):
        b = (a+1) % len(loops); sv = v[a*n:a*n+n]+v[b*n:b*n+n]; k.add(mat, sv, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], True)
def rr(hw, z0, z1, r, n=14):
    P = []
    for cx, cz, a0 in ((hw-r, z0+r, -90), (hw-r, z1-r, 0), (-hw+r, z1-r, 90), (-hw+r, z0+r, 180)):
        for i in range(n+1): a = math.radians(a0+90*i/n); P.append((cx+r*math.cos(a), cz+r*math.sin(a)))
    return P
def capsule(sign=True):
    zb, zt = 8.9, 37.6; hw = 5.45; r = random.Random(9)
    k.box('white', -6.36, 0, 8.6, 6.36, .8, ROOF+1.1); k.box('dark', -5.0, -.03, 9.3, 5.0, .05, 37.0)
    o, i1, i2 = rr(hw, zb, zt, 4.6), rr(hw-.62, zb+.62, zt-.62, 4.0), rr(hw-1.5, zb+1.5, zt-1.5, 3.1)
    sweep('white', [(o, .1), (rr(hw-.1, zb+.1, zt-.1, 4.5), -1.05), (rr(hw-.2, zb+.2, zt-.2, 4.4), -1.15), (rr(hw-.5, zb+.5, zt-.5, 4.1), -1.15), (i1, -1.05), (i1, .1)])
    sweep('dark2', [(rr(hw-.6, zb+.6, zt-.6, 4.0), -.35), (rr(hw-.62, zb+.62, zt-.62, 4.0), -.72), (rr(hw-1.46, zb+1.46, zt-1.46, 3.15), -.62), (i2, -.45), (i2, .1)])
    cy, R0 = 3.0, 4.95; am = math.degrees(math.asin(3.9/R0)); a0, a1 = -90-am, -90+am; b, t = 10.6, 36.0
    lv = [b]+[Z0+FH*i for i in range(1, N)]+[t]
    k.lathe('winc', [(R0-.12, b), (R0-.12, t)], 26, 0, cy, 0, True, a0, a1)
    for z in lv: k.lathe('slab', [(R0-.2, z-.28), (R0+.1, z-.28), (R0+.14, z-.24), (R0+.14, z+.20), (R0+.1, z+.24), (R0-.2, z+.24)], 26, 0, cy, 0, False, a0, a1)
    for i in range(N):
        za, zc = lv[i]+.24, lv[i+1]-.28; n = 15
        for j in range(n):
            a = math.radians(a0+(a1-a0)*(j+.5+.22*(r.random()-.5))/n); lo = za+(0 if r.random() < .6 else r.uniform(.1, .9)); hi = zc-(0 if r.random() < .6 else r.uniform(.1, .9))
            with k.push(R0*math.cos(a)+.12*math.cos(a), cy+(R0+.12)*math.sin(a), 0, math.degrees(a)): k.box('white', -.13, -.075, lo, .15, .075, hi)
        for j in range(9): a = math.radians(a0+(a1-a0)*(j+.5)/9); k.box('blackm', (R0-.08)*math.cos(a)-.03, cy+(R0-.08)*math.sin(a)-.03, za, (R0-.08)*math.cos(a)+.03, cy+(R0-.08)*math.sin(a)+.03, zc)
    # drum of glass at street level with its white skirt canopy
    pc = 2.6; k.lathe('podwinc', [(6.0, .15), (6.0, 7.3)], 36, 0, pc, 0, True, 188, 352); k.lathe('slab', [(6.1, 0), (6.1, .3)], 36, 0, pc, 0, True, 188, 352)
    for z in (2.9, 5.2): k.lathe('blackm', [(6.02, z-.04), (6.1, z-.04), (6.1, z+.04), (6.02, z+.04)], 36, 0, pc, 0, False, 188, 352)
    for j in range(27): a = math.radians(188+164*j/26); w = .1 if j % 5 == 0 else .035; k.box('blackm', 6.05*math.cos(a)-w, pc+6.05*math.sin(a)-w, 0, 6.05*math.cos(a)+w, pc+6.05*math.sin(a)+w, 7.3)
    k.lathe('white', [(5.9, 7.25), (7.5, 7.32), (7.75, 7.42), (7.7, 7.58), (6.9, 7.95), (6.2, 8.5), (5.7, 9.0), (0, 9.0)], 44, 0, pc, 0, True, 180, 360); k.lathe('cove', [(6.7, 7.285), (6.62, 7.28)], 44, 0, pc, 0, False, 190, 350)
    # halo canopy over the roof
    k.lathe('white', [(4.7, 38.95), (6.9, 38.95), (7.15, 39.12), (6.95, 39.42), (4.75, 39.42), (4.6, 39.2), (4.7, 38.95)], 56, 0, 1.6); k.lathe('cove', [(5.2, 38.945), (5.1, 38.945)], 56, 0, 1.6, 0, False)
    for a in (200, 270, 340, 60, 120): k.cyl('dark', 5.6*math.cos(math.radians(a)), 1.6+5.6*math.sin(math.radians(a)), ROOF, 39, .11, seg=10)
    if sign:
        k.box('dark2', -2.35, -2.42, 9.75, 2.35, -2.0, 11.55, .03, 1)
        for txt, sz, x, z in (('The', .74, -.30, 10.98), ('Souk', 1.55, 0, 9.98)):
            cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.size = sz; cu.extrude = .05; cu.align_x = 'CENTER'; cu.resolution_u = 4
            try: cu.font = bpy.data.fonts.load(WORK+'/marcellus.ttf')
            except Exception as e: print('font', e)
            o = bpy.data.objects.new('t', cu); sc.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            k.add('sign', [(v.co.x+x, -2.47-v.co.z, z+v.co.y) for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); bpy.data.objects.remove(o)
# ---------------------------------------------------------------- body
core = [(C+1.4, 1.4), (LX-C-1.4, 1.4), (LX-1.4, C+1.4), (LX-1.4, LY-1.4), (1.4, LY-1.4), (1.4, C+1.4)]
k.poly('dark2', core, Z0-.3, ROOF); ring_ = [(C, 0), (LX-C, 0), (LX, C), (LX, LY), (0, LY), (0, C)]
k.poly('white', ring_, Z0-.55, Z0-.3); k.poly('white', ring_, ROOF, ROOF+.3, 'roofl')
# garden front
k.box('white', 43.2, -.3, Z0-.3, LX-C, 1.5, ROOF+1.1); k.box('white', C, 0, Z0-.3, C+1.2, 1.5, ROOF+1.1)
panel(10.2, 17.6, .35, 1); panel(23.0, 32.6, .55, 2); panel(32.6, 43.2, 1.1, 5, range(N-1)); 
for i in range(N):      # recessed dark balcony stack
    a = Z0+FH*i; k.box('win', 17.6, 1.35, a, 23, 1.4, a+FH); k.box('slab', 17.6, -.25, a-.2, 23, 1.4, a+.12); k.box('glassr', 17.6, -.2, a+.12, 23, -.18, a+1.05); k.box('blackm', 17.6, -.22, a+1.05, 23, -.16, a+1.09); k.box('white2', 18.2, -.1, a+.12, 22.4, .3, a+.5); hedge(18.2, 22.4, -.15, .3, a+.45, .6, rnd, 'leaf2', 24)
    for u in range(5): k.box('blackm', 17.6+5.4*u/4-.035, 1.27, a, 17.6+5.4*u/4+.035, 1.36, a+FH)
# terrace where the front bay steps back on the 8th floor
zt = Z0+FH*(N-1); k.box('win', 32.6, 1.35, zt+.3, 43.2, 1.4, ROOF-.1); k.box('glassr', 32.9, -.95, zt+.3, 43, -.93, zt+1.25); hedge(33, 42.8, -.8, -.2, zt+.3, .9, rnd, 'leaf', 26)
for u in range(9): k.box('blackm', 32.6+10.6*u/8-.04, 1.27, zt+.3, 32.6+10.6*u/8+.04, 1.36, ROOF)
tree(35, .1, zt+.3, 2.6, rnd, 'leaf', 160, .34); tree(41, .1, zt+.3, 2.9, rnd, 'leaf2', 170, .34)
# street side (+x), rear, far side
def sidewall(L, seeds, dark_end=True):
    k.box('white', 0, -.0, Z0-.3, 3.0, 1.5, ROOF+1.1); panel(3.0, 10.4, .5, seeds[0]); panel(10.4, 18.2, .15, seeds[1]); k.box('dark', 18.2, -.1, 0, L, 1.6, ROOF+1.6)
    for i in range(N): k.box('win', 19.4, -.13, Z0+FH*i+.7, 20.1, -.1, Z0+FH*(i+1)-.6); k.box('win', 21.6, -.13, Z0+FH*i+.7, 22.3, -.1, Z0+FH*(i+1)-.6)
with k.push(LX, C, 0, 90): sidewall(LY-C, (7, 8))
with k.push(0, LY, 0, -90):
    with k.push(0, 0, 0): k.box('dark', 0, -.1, 0, 5.8, 1.6, ROOF+1.6); panel(5.8, 13.2, .15, 11); panel(13.2, 21, .5, 12); k.box('white', 21, 0, Z0-.3, LY-C, 1.5, ROOF+1.1)
with k.push(LX, LY, 0, 180):
    x = .6
    for j, w in enumerate((8.4, 7.4, 9.6, 8.2, 9, 7.6, 8.4)): panel(x, x+w, .15+.4*(j % 2), 20+j); x += w
    k.box('white', 0, 0, Z0-.3, .6, 1.5, ROOF+1.1); k.box('white', x, 0, Z0-.3, LX, 1.5, ROOF+1.1)
with k.push(LX-C/2, C/2, 0, 45): capsule(True)
with k.push(C/2, C/2, 0, -45): capsule(False)
# ---------------------------------------------------------------- podium
def glassrun(mat, L, z0, z1, step=1.6, trans=(2.9, 5.2)):
    k.box(mat, 0, 0, z0, L, .06, z1); n = max(1, round(L/step))
    for i in range(n+1): w = .09 if i % 4 == 0 else .035; k.box('blackm', L*i/n-w, -.1, z0, L*i/n+w, .02, z1)
    for z in trans:
        if z0 < z < z1: k.box('blackm', 0, -.07, z-.04, L, .02, z+.04)
k.poly('slab', [(C-1, 3.4), (LX-C+1, 3.4), (LX-1.2, C+1), (LX-1.2, LY-1), (1.2, LY-1), (1.2, C+1)], 0, 0.05)
with k.push(8.2, 3.4): glassrun('podwin', LX-16.4, .1, 7.9)
with k.push(LX-1.2, C-1, 0, 90): glassrun('podwin', 19.2, .1, 7.9)
with k.push(1.2, LY-6, 0, -90): glassrun('podwin', 20, .1, 7.9)
with k.push(LX, LY-1, 0, 180): glassrun('podwin', LX, .1, 7.9, 2.4)
k.poly('soffit', [(C-1.5, -.4), (LX-C+1.5, -.4), (LX-.1, C-1), (LX-.1, LY), (.1, LY), (.1, C-1)], 7.9, 8.2)
with k.push(C, 1.3): glassrun('podwin', LX-2*C, 8.2, Z0-.5, 1.6, (9.8,))
with k.push(LX-.7, C, 0, 90): glassrun('podwin', LY-C, 8.2, Z0-.5, 1.6, (9.8,))
with k.push(.7, LY, 0, -90): glassrun('podwin', LY-C, 8.2, Z0-.5, 1.6, (9.8,))
with k.push(LX, LY-.7, 0, 180): glassrun('podwin', LX, 8.2, Z0-.5, 2.4, (9.8,))
for i in range(8): x = 10.4+i*5.5; k.box('dark', x-.32, -.5, 0, x+.32, .2, 7.9); k.box('cove', x-.05, .22, 6.6, x+.05, .26, 7.0)
k.box('dark2', C-.6, -1.15, 7.75, LX-C+.4, -.1, 8.55); hedge(C-.5, LX-C+.3, -1.1, -.2, 8.45, .75, rnd, 'leaf', 20, 1.15)
with k.push(LX, C, 0, 90): k.box('dark2', .6, -1.0, 7.75, 18.2, .1, 8.55); hedge(.7, 18, -.95, 0, 8.45, .7, rnd, 'leaf', 18, 1.1)
with k.push(0, LY, 0, -90): k.box('dark2', 5.8, -1.0, 7.75, LY-C-.6, .1, 8.55); hedge(6, LY-C-.7, -.95, 0, 8.45, .7, rnd, 'leaf', 16, 1.0)
for i in range(16): x = 11+i*2.6; k.box('cove', x, 1.4, 7.885, x+.9, 1.5, 7.9)
# ---------------------------------------------------------------- Sky Garden
zr = ROOF+.3
def rail(a, b): 
    L = math.dist(a, b)
    with k.push(a[0], a[1], zr, math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))): k.box('white', 0, -.12, -.3, L, .12, .35); k.box('glassr', 0, -.01, .35, L, .01, 1.15); k.box('blackm', 0, -.025, 1.15, L, .025, 1.19)
for i in range(6): rail(ring_[i], ring_[(i+1) % 6])
k.box('deck', 11, 2, zr, 40, 12, zr+.06); k.box('pool', 13, 1.2, zr+.02, 30, 5.4, zr+.42); k.box('white', 12.6, 5.4, zr, 30.4, 5.8, zr+.46); k.box('white', 12.6, 1.0, zr, 13, 5.8, zr+.46); k.box('white', 30, 1.0, zr, 30.4, 5.8, zr+.46)
for i in range(7):
    with k.push(14.5+i*2.2, 8.2, zr+.06, 180): k.box('walnut', -.36, -1.0, .15, .36, .9, .24); k.box('linen', -.34, -.98, .24, .34, .5, .34, .03, 2); 
    with k.push(14.5+i*2.2, 8.7, zr+.40, 0, 28): k.box('linen', -.34, 0, -.05, .34, .75, .05, .03, 2)
k.box('grass', 18, 14.5, zr, 40, 27, zr+.12); k.box('screen', 40.6, 16.5, zr+1.0, 40.9, 25, zr+5.6); k.box('dark', 40.9, 17, zr, 41.2, 17.4, zr+5.6); k.box('dark', 40.9, 24.1, zr, 41.2, 24.5, zr+5.6)
def pergola(x, y, w, d, h=2.9, cur=False):
    with k.push(x, y, zr):
        for a in (0, w):
            for b in (0, d): k.box('dark', a-.08, b-.08, 0, a+.08, b+.08, h)
        k.box('dark', -.3, -.12, h, w+.3, .12, h+.2); k.box('dark', -.3, d-.12, h, w+.3, d+.12, h+.2); n = int(w/.42)
        for i in range(n+1): k.box('walnut', w*i/n-.05, -.35, h+.2, w*i/n+.05, d+.35, h+.36)
        k.box('linen', .3, d-1.0, .1, w-.3, d-.25, .5, .06, 2); k.box('linen', .3, d-.4, .4, w-.3, d-.15, .95, .06, 2); k.box('walnut', w/2-.5, d-2.1, .1, w/2+.5, d-1.5, .45); k.box('cove', .1, .1, h-.03, w-.1, .14, h)
for i in range(4): pergola(20.5+i*5.2, 28.2, 4, 3.4)
pergola(33, 6.4, 6, 4.2)
k.box('white', 44, 11, zr, 55, 23, zr+3.6); k.box('podwin', 43.93, 11.5, zr+.1, 44, 22.5, zr+3.2); k.box('podwin', 44.5, 10.93, zr+.1, 54.5, 11, zr+3.2); k.box('white', 42.6, 9.4, zr+3.6, 55.6, 23.6, zr+3.95); k.box('dark2', 6, 14, zr, 15, 26, zr+3.4); k.box('white', 5.4, 13.4, zr+3.4, 15.6, 26.6, zr+3.7)
for i in range(8): k.box('blackm', 44.5+10*i/7-.04, 10.88, zr+.1, 44.5+10*i/7+.04, 10.95, zr+3.3); k.box('blackm', 43.88, 11.5+11*i/7-.04, zr+.1, 43.95, 11.5+11*i/7+.04, zr+3.3)
for x, y, h in ((10.5, 5, 4.2), (32, 3, 4.6), (41.5, 3.6, 4.4), (45, 5, 5.0), (49, 4, 4.4), (56.5, 14, 4.6), (56.8, 20, 4.2), (17, 13.3, 3.6), (3.2, 13, 4.2), (3.4, 20, 4.4), (42, 28, 4.8), (49, 27, 4.6), (55, 28, 4.4), (8, 29.5, 4.4), (15, 30, 4)):
    k.cyl('white2', x, y, zr, zr+.75, 1.0, 1.15, 20); k.cyl('soil', x, y, zr+.7, zr+.76, 1.0, seg=16); tree(x, y, zr+.7, h, rnd, rnd.choice(['leaf', 'leaf2']), 260, .42)
hedge(33, 50, .5, 1.1, zr+.3, .7, rnd, 'leaf2', 18); k.box('white2', 33, .4, zr, 50, 1.2, zr+.4)
# ---------------------------------------------------------------- site
def curve(pts, w, z, mat, n=60):
    P = []
    for i in range(n+1):
        t = i/n*(len(pts)-1); a = min(int(t), len(pts)-2); u = t-a; p0 = pts[max(0, a-1)]; p1 = pts[a]; p2 = pts[a+1]; p3 = pts[min(len(pts)-1, a+2)]
        P.append([.5*((2*p1[c])+(-p0[c]+p2[c])*u+(2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*u*u+(-p0[c]+3*p1[c]-3*p2[c]+p3[c])*u**3) for c in (0, 1)])
    L = []; Q = []
    for i, p in enumerate(P):
        a, b = P[max(0, i-1)], P[min(n, i+1)]; d = math.hypot(b[0]-a[0], b[1]-a[1]); nx, ny = -(b[1]-a[1])/d, (b[0]-a[0])/d; L.append((p[0]+nx*w/2, p[1]+ny*w/2, z)); Q.append((p[0]-nx*w/2, p[1]-ny*w/2, z))
    k.add(mat, L+Q, [(n+1+i, n+2+i, i+1, i) for i in range(n)])
def blob(cx, cy, rx, ry, z, mat, seed, n=48, zlo=None):
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(3)]; P = [(cx+rx*(1+.13*math.sin(2*a+ph[0])+.08*math.sin(3*a+ph[1]))*math.cos(a), cy+ry*(1+.13*math.sin(2*a+ph[0])+.08*math.sin(3*a+ph[2]))*math.sin(a)) for a in [6.28318*i/n for i in range(n)]]
    k.poly(mat, P, z if zlo is None else zlo, z); return P
k.box('grass', -75, -62, -.4, 74, 60, 0)
k.poly('paving', [(-6, -7.5), (62, -7.5), (69, -1), (69, 40), (-9, 40), (-9, -4)], 0, .05); k.poly('brick', [(-6, -11.5), (60, -11.5), (71.5, -1), (69, -1), (62, -7.5), (-6, -7.5)], 0, .06)
RX = 78.5
k.box('road', -75, -48, 0, 74, -37.5, .03); k.box('road', 74, -62, 0, 85, 60, .03)
for y in (-37.2, -48.3): k.box('kerb', -75, y-.15, 0, 74, y+.15, .18)
k.box('kerb', 73.7, -37.2, 0, 74, 60, .18)
for i in range(24): k.box('line', -72+i*6.1, -42.85, .03, -69+i*6.1, -42.7, .036); 
for i in range(15): k.box('line', 79.4, -34+i*6.3, .03, 79.55, -31+i*6.3, .036)
for y in (-38.0, -47.5): k.box('line', -75, y-.06, .03, 74, y+.06, .036)
k.box('paving', -75, -37, 0, 73.7, -33.6, .10)
for w, pts in ((2.6, [(-8, -9), (2, -18), (14, -26), (30, -28), (46, -24), (60, -16), (70, -8)]), (2.0, [(24, -11), (27, -18), (22, -24), (20, -34)]), (2.0, [(46, -11), (44, -18), (49, -25), (52, -34)])): curve(pts, w, .07, 'paving')
ponds = [(34, -18.6, 8.6, 4.4, 4), (8, -15.6, 5.2, 2.5, 6), (60, -25, 5.4, 3.2, 8)]
for cx, cy, a, b, s in ponds:
    blob(cx, cy, a*1.1, b*1.14, .10, 'rock', s, zlo=0); P = blob(cx, cy, a, b, .13, 'water', s, zlo=.05); r = random.Random(s)
    for i in range(30):
        p = P[int(i*48/30)]; q = r.uniform(.25, .75)
        with k.push(p[0]+r.uniform(-.2, .4), p[1]+r.uniform(-.3, .3), .1, r.uniform(0, 90)): k.ell('rock', 0, 0, .05, q, q*.75, q*.55, 10, .7)
        if r.random() < .8: 
            with k.push(cx+(p[0]-cx)*1.2, cy+(p[1]-cy)*1.25, 0): fu.bush(k, r.uniform(.5, .95), .05, r, 42, r.choice(['leaf', 'leaf2', 'leafp', 'leaf']), size=.27)
for i in range(3): k.box('rock', 25.2+i*.5, -16.8+i*.9, .1, 27+i*.5, -15.2+i*.8, .5+.42*i, .2, 2)
r = random.Random(21)
for x0, x1, y0, y1, n, q in ((-6, 64, -12.8, -12.0, 60, .7), (-70, 72, -33.0, -32.2, 95, .75), (70, 72.6, 2, 55, 40, .8), (-74, 73, -52, -49.6, 60, .9)):
    for i in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if y > -14 and (23 < x < 27 or 45 < x < 48) or (y > -35 and y < -30 and (18.6 < x < 21.6 or 50.4 < x < 53.8)): continue
        with k.push(x, y, 0): fu.bush(k, r.uniform(.5, .5+q*.5), .05, r, 34, r.choice(['leaf', 'leaf2', 'leaf', 'leafp']), size=.3)
T = [(-3, -20, 7), (3, -28, 8.5), (12, -21, 5.5), (17, -30, 7), (27, -31, 6.5), (40, -30, 7.5), (54, -30, 7), (64, -31, 8), (52, -17, 5.2), (66, -18, 6.5), (70.8, 6, 7), (71, 16, 7.6), (71, 27, 7), (71, 38, 8), (-14, -8, 8), (-16, 4, 8.6), (-14, 16, 8), (-16, 28, 9), (-13, 40, 8), (-24, -18, 9), (-34, -28, 9), (-30, -6, 9.5), (-48, -20, 9), (-60, -29, 9), (-44, 6, 10), (-62, 4, 9), (-34, 22, 10), (-56, 26, 10), (6, 46, 9), (20, 48, 9), (34, 46, 9), (50, 48, 9), (62, 46, 8.6), (-20, -54, 9), (4, -55, 9.5), (28, -54, 9), (56, -55, 9), (-46, -55, 9)]
for x, y, h in T: tree(x, y, .02, h, r, r.choice(['leaf', 'leaf', 'leaf2']) if h > 5.6 else 'leafp', int(330+h*22), .62)
for x, y in [(-4+i*7.4, -12.4) for i in range(10)]+[(-66+i*9.5, -33.3) for i in range(15)]+[(9, -23), (22, -29), (38, -25), (53, -20)]: k.cyl('blackm', x, y, 0, .85, .07, seg=10); k.cyl('lamp', x, y, .85, 1.02, .075, seg=10); k.cyl('blackm', x, y, 1.02, 1.06, .09, seg=10)
for x in range(-66, 74, 20): k.tube('blackm', [(x, -36.4, 0), (x, -36.4, 6.6), (x, -36.7, 7.2), (x, -38.4, 7.5)], .07, 7); k.box('lamp', x-.12, -39, 7.42, x+.12, -38.2, 7.5)
def cafe(x, y, umb, r):
    with k.push(x, y, .06, r.uniform(0, 90)):
        k.cyl('walnut', 0, 0, .70, .74, .42, seg=20); k.cyl('blackm', 0, 0, 0, .7, .04, seg=8)
        for a in range(4):
            with k.push(0, 0, 0, a*90+45): k.box('linen', -.23, -.98, .40, .23, -.55, .47, .03, 2); k.box('rattan', -.24, -1.03, .36, .24, -.95, .82, .03, 2); k.box('blackm', -.2, -.95, 0, -.17, -.92, .4); k.box('blackm', .17, -.95, 0, .2, -.92, .4); k.box('blackm', -.2, -.6, 0, -.17, -.57, .4); k.box('blackm', .17, -.6, 0, .2, -.57, .4)
        if umb: k.cyl('walnut', 0, 0, .7, 2.75, .03, seg=8); k.lathe('linen', [(1.55, 2.25), (1.5, 2.3), (.05, 2.78), (0, 2.78)], 8, 0, 0, 0, False)
for i in range(13): cafe(11.5+i*3.0+r.uniform(-.4, .4), -3.9+(i % 2)*1.9, i % 3 == 1, r)
def car(x, y, rz, body):
    with k.push(x, y, .03, rz):
        k.box(body, -2.3, -.90, .32, 2.3, .90, .86, .20, 4)
        def cab(u, v): a = u*2*math.pi; e = 2.6; c, s = math.cos(a), math.sin(a); sx = math.copysign(abs(c)**(2/e), c); sy = math.copysign(abs(s)**(2/e), s); t = v; X = 1.55-.62*t; Y = .82-.16*t; return (-.15+X*sx, Y*sy, .80+.60*math.sin(t*math.pi/2))
        k.grid('carg', cab, 32, 6, flip=True); k.box(body, -.95, -.62, 1.34, .72, .62, 1.42, .04, 2)
        for a in (-1.42, 1.42):
            for b in (-.84, .84): 
                with k.push(a, b, .33, 0, 90): k.cyl('charcoal', 0, 0, -.11, .11, .33, seg=20); k.cyl('ceramic', 0, 0, -.118, .118, .19, seg=12)
        for b in (-.62, .62): k.box('head', 2.27, b-.2, .60, 2.315, b+.2, .70); k.box('tail', -2.315, b-.22, .62, -2.28, b+.22, .72)
for a in ((12, -45.3, 0, 'car1'), (-34, -45.4, 0, 'car2'), (52, -40.3, 180, 'car3'), (-10, -40.2, 180, 'car2'), (81.8, -18, 90, 'car1'), (76.8, 14, -90, 'car2'), (71.6-6.2, 36, 90, 'car1')): car(*a)
# ---------------------------------------------------------------- bake + export
sd = Vector(SUN.tolist()); light('SUN', (0, 0, 90), 7.5, (1, .62, .34), 1.6, sd.to_track_quat('Z', 'Y').to_euler())
for i in range(7): light('POINT', (12+i*6, -2.2, 6.8), 260, (1, .78, .52), .3)
LF = ('leaf', 'leaf2', 'leafp', 'leafstem', 'bark'); SITE = ('grass', 'paving', 'brick', 'road', 'kerb', 'line')
ap = k.parts; k.parts = [p for p in ap if p[0] in LF]; leaf = k.mesh('leaf'); k.parts = [p for p in ap if p[0] not in LF and p[0] not in SITE]; ob = k.mesh('tower'); k.parts = [p for p in ap if p[0] in SITE]; site = k.mesh('site')
print('tower', len(ob.data.polygons), 'leaf', len(leaf.data.polygons), 'site', len(site.data.polygons), flush=True)
if '--view' in sys.argv:
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = 720, 540; sc.cycles.samples = 12; sc.cycles.use_denoising = True; cam.clip_end = 5000; sc.view_settings.exposure = .1
    for i, (c, l, fv) in enumerate([((78, -72, 9), (34, 0, 19), 52), ((20, -74, 52), (32, 8, 16), 50), ((100, -34, 14), (54, 4, 18), 50), ((30, -36, 5), (40, 6, 14), 70)]):
        if '--one' in sys.argv and i != int(sys.argv[-1]): continue
        c, l = Vector(c), Vector(l); co.location = c; co.rotation_euler = (l-c).to_track_quat('-Z', 'Y').to_euler(); cam.angle = math.radians(fv); sc.render.filepath = f'{WORK}/t_{i}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
vc = bake_vertex(leaf, 48); print('leaf baked', flush=True); lm = bake_lightmap(ob, SIZE, SPP, seen=lambda c, n: .4 if c[1] > LY-1.5 or c[0] < 1.5 else .7 if c[1] > 3 and c[2] < ROOF and c[0] < LX-4 else 1); print('tower baked', flush=True); ls = bake_lightmap(site, 2048, SPP)
np.savez_compressed(f'{WORK}/tower.npz', lm=lm.astype(np.float16), ls=ls.astype(np.float16))
pickle.dump(dict(main=extract(ob, uv=True), site=extract(site, uv=True), leaf=extract(leaf, vcol=vc)), open(f'{WORK}/tower.pkl', 'wb')); print('baked tower')
