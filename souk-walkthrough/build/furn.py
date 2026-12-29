"""Furniture. Every piece sits on z=0 with its front facing -y unless noted; place it with k.push(x, y, z, rz)."""
import math, random
R = random.Random(11)

def plant(k, h=1.3, pot='ceramic', rnd=R, kind='palm', r=.17):
    k.lathe(pot, [(0, 0), (r*.78, 0), (r, .06), (r*1.06, r*1.7), (r*.96, r*1.7), (r*.94, r*1.5), (0, r*1.5)], 24)
    k.lathe('soil', [(r*.95, r*1.52), (0, r*1.55)], 16)
    z0 = r*1.5
    if kind == 'palm':
        n = 15
        for i in range(n):
            a = i*2.4; el = .35+.75*(i/n); L = (h-z0)*rnd.uniform(.75, 1.05); pts = []
            for t in range(9):
                s = t/8; x = L*(s*math.cos(el)*.85); z = z0+L*(s*math.sin(el)*1.15 - .55*s**2.4*math.cos(el)); pts.append((x*math.cos(a), x*math.sin(a), z))
            k.tube('leafstem', pts, .006, 5)
            v = []; f = []
            for t in range(14):
                s = .22+.78*t/13; q = s*8; i0 = min(7, int(q)); u = q-i0; P = [pts[i0][c]*(1-u)+pts[i0+1][c]*u for c in range(3)]
                wl = .24*h/1.3*math.sin(math.pi*min(1, s*.86+.1))+.05; tx, ty = math.cos(a), math.sin(a)
                for sd in (-1, 1):
                    b = len(v); ex = (P[0]-ty*sd*wl+tx*wl*.55, P[1]+tx*sd*wl+ty*wl*.55, P[2]-wl*.42); m = ((P[0]+ex[0])/2+tx*.016, (P[1]+ex[1])/2+ty*.016, (P[2]+ex[2])/2+.02)
                    m2 = ((P[0]+ex[0])/2-tx*.016, (P[1]+ex[1])/2-ty*.016, (P[2]+ex[2])/2+.02); v += [tuple(P), m, ex, m2]; f.append((b, b+1, b+2, b+3))
            k.add('leaf', v, f)
    elif kind == 'broad':
        for i in range(15):
            a = i*2.4+rnd.random(); el = rnd.uniform(.5, 1.35); L = (h-z0)*rnd.uniform(.6, 1); w = L*.23; ca, sa = math.cos(a), math.sin(a); st = L*.42
            base = (st*math.cos(el)*ca, st*math.cos(el)*sa, z0+st*math.sin(el)*1.3); k.tube('leafstem', [(0, 0, z0), base], .007, 5)
            def fn(u, v2, base=base, ca=ca, sa=sa, L=L, w=w, el=el):
                s = u; W = w*math.sin(math.pi*min(1, s**.75))*(v2-.5)*2; d = L*.62*s; dr = .5*s*s*L*.6; fold = abs(v2-.5)*w*.5
                return (base[0]+ca*d*math.cos(el*.7)-sa*W, base[1]+sa*d*math.cos(el*.7)+ca*W, base[2]+d*math.sin(el)*.9-dr+fold)
            k.grid('leaf', fn, 7, 4)
    else: bush(k, h*.45, z0, rnd)
def bush(k, r, z=0, rnd=R, n=130, mat='leaf', sx=1, sy=1, size=.075):
    pts = []
    for _ in range(n):
        a = rnd.uniform(0, 6.283); c = rnd.uniform(-.25, 1); q = math.sqrt(1-c*c*.99); rr = r*rnd.uniform(.55, 1); pts.append(((rr*q*math.cos(a)*sx, rr*q*math.sin(a)*sy, z+rr*max(0, c+.25)), (q*math.cos(a), q*math.sin(a), c+.3)))
    k.leaves(mat, pts, size, rnd)
def stems(k, h=.35, n=9, z=0, rnd=R):
    for i in range(n):
        a = i*2.4; t = rnd.uniform(.12, .34)*h*2; p = [(0, 0, z), (t*.3*math.cos(a), t*.3*math.sin(a), z+h*.55), (t*math.cos(a), t*math.sin(a), z+h*rnd.uniform(.8, 1.1))]
        k.tube('leafstem', p, .0025, 4); k.leaves('leaf', [((p[1][0]*(1-s)+p[2][0]*s, p[1][1]*(1-s)+p[2][1]*s, p[1][2]*(1-s)+p[2][2]*s), (math.cos(a+s*9), math.sin(a+s*9), .5)) for s in [j/9 for j in range(10)]], .045, rnd)
def vase(k, x, y, z, h=.2, r=.07, mat='ceramic', st=.36):
    with k.push(x, y, z):
        k.lathe(mat, [(0, 0), (r*.6, 0), (r*.95, h*.25), (r, h*.45), (r*.75, h*.75), (r*.4, h*.88), (r*.46, h), (r*.36, h), (r*.3, h*.85), (0, h*.8)], 24)
        if st: stems(k, st, z=h*.85)
def bed(k, cover='olive', w=1.6, L=2.0):
    """headboard on +y"""
    k.box('rugc', -w/2-.55, -L/2-.45, 0, w/2+.55, L/2-.55, .012, .005)
    k.box('taupe', -w/2-.03, -L/2, .06, w/2+.03, L/2, .30, .03, 3); k.box('taupe', -w/2-.08, L/2-.02, .06, w/2+.08, L/2+.09, 1.08, .04, 3)
    k.box('linen', -w/2+.03, -L/2+.04, .28, w/2-.03, L/2-.03, .53, .08, 4)
    def duvet(u, v):
        x = (u-.5)*2; y = -L/2-.05+v*(L*.70); e = abs(x); over = max(0, e-.82)/.18; X = (w/2+.045)*min(1, e/.86)*(1 if x > 0 else -1); X += (1 if x > 0 else -1)*over*.035
        z = .565-.012*math.cos(v*9+x*3)-.27*over**1.15 + .008*math.sin(x*13+v*7); 
        if v < .1: z -= .30*(1-v/.1)**1.5
        return (X+.012*math.sin(v*21)*over, y, max(z, .21))
    k.grid(cover, duvet, 44, 34)
    k.box(cover+'2' if cover+'2' in k.mats else 'linen', -w/2-.035, L/2-.62, .53, w/2+.035, L/2-.42, .585, .025, 3)
    def throw(u, v):
        x = (u-.5)*2; e = abs(x); over = max(0, e-.8)/.2; return ((w/2+.068)*min(1.02, e/.84)*(1 if x > 0 else -1), -L/2+.18+v*.52+.03*math.sin(x*4), .596+.006*math.sin(v*24+x*4)-.33*over**1.1)
    k.grid('charcoal', throw, 40, 12)
    for s in (-1, 1):
        k.pillow('linen', .70, .46, .20, s*.39, L/2-.13, .52, 0, -22); k.pillow('grey', .55, .34, .16, s*.39, L/2-.33, .53, 0, -28)
def nightstand(k, lamp=True, w=.46):
    k.box('cream', -w/2, -.36, .28, w/2, 0, .48, .008); k.box('blackm', -w/2+.02, -.362, .378, w/2-.02, -.358, .382)
    if lamp:
        k.lathe('ceramic', [(0, .48), (.05, .48), (.058, .5), (.04, .6), (0, .62)], 20, 0, -.18); k.cyl('blackm', 0, -.18, .6, .66, .006)
        k.lathe('lampglow', [(.012, .665), (.085, .652)], 24, 0, -.18); k.lathe('blackm', [(.13, .65), (.125, .69), (.09, .735), (.04, .757), (0, .76)], 28, 0, -.18)
def headwall(k, w, H, y=0):
    """upholstered + walnut feature wall as in the 2-bed render, spans x in -w/2..w/2, face at y"""
    k.box('walnut', -w/2, y-.035, .0, w/2, y, 1.12)
    n = 6; 
    for i in range(n): k.box('panel', -w/2+i*w/n+.004, y-.05, 1.40, -w/2+(i+1)*w/n-.004, y, H-.24, .006, 1)
    m = int(w/.055)
    for i in range(m): k.box('plaster', -w/2+(i+.2)*w/m, y-.03, 1.12, -w/2+(i+.75)*w/m, y, 1.40)
    k.box('cove', -w/2+.01, y-.044, 1.392, w/2-.01, y-.034, 1.399)
def wardrobe(k, w=2.0, H=2.35, d=.55):
    """open glass-fronted wardrobe, back on +y"""
    k.box('walnut', -w/2, -.02, 0, w/2, 0, H); 
    n = max(2, round(w/.75))
    for i in range(n+1): x = -w/2+i*w/n; k.box('walnut', x-.01, -d, 0, x+.01, 0, H)
    k.box('walnut', -w/2, -d, H-.03, w/2, 0, H); k.box('walnut', -w/2, -d, 0, w/2, 0, .08)
    for i in range(n):
        x0 = -w/2+i*w/n+.01; x1 = x0+w/n-.02; hang = i % 2 == 0
        k.box('cove', x0+.02, -d+.05, H-.045, x1-.02, -d+.065, H-.032)
        for z in ([.42, 1.95] if hang else [.35, .62, .95, 1.3, 1.65, 1.95]): k.box('walnut', x0, -d+.04, z-.012, x1, 0, z)
        if hang:
            k.tube('brass', [(x0, -.26, 1.84), (x1, -.26, 1.84)], .01)
            c = x0+.06
            while c < x1-.07:
                m = R.choice(['linen', 'grey', 'charcoal', 'taupe', 'linen']); L = R.uniform(.62, .9); q = R.uniform(-.01, .01)
                def cloth(u, v, c=c, L=L, q=q): a = u*2*math.pi; ww = .20*(.62+.38*min(1, v*5)); return (c+.022*math.sin(a)*(1+.3*math.sin(v*9)), -.26+ww*math.cos(a), 1.80-.07*abs(math.cos(a))*(1-min(1, v*5))-v*L)
                k.grid(m, cloth, 12, 8); c += R.uniform(.06, .085)
        else:
            for z in (.35, .62, .95, 1.3, 1.65):
                h = 0
                for _ in range(R.randint(1, 4)): k.box(R.choice(['linen', 'grey', 'taupe', 'charcoal']), x0+.08, -.42, z+h, x1-.08, -.1, z+h+.045, .015, 2); h += .047
    for i in range(n+1): x = -w/2+i*w/n; k.box('blackm', x-.014, -d-.025, .02, x+.014, -d-.003, H)
    k.box('blackm', -w/2, -d-.025, H-.03, w/2, -d-.003, H); k.box('blackm', -w/2, -d-.025, 0, w/2, -d-.003, .03); k.box('glassw', -w/2, -d-.016, .03, w/2, -d-.012, H-.03)
def sofa(k, w=2.2, d=.92, chaise=0, mat='boucle'):
    """back on +y; chaise>0 adds a return at the right-hand side coming forward"""
    k.box('blackm', -w/2+.06, -d+.06, 0, w/2-.06, -.06, .07); k.box(mat, -w/2, -d, .06, w/2, 0, .30, .05, 4)
    a = .2; n = 2 if w < 2.4 else 3; iw = w-2*a
    for i in range(n): k.box(mat, -w/2+a+i*iw/n+.004, -d-.02, .28, -w/2+a+(i+1)*iw/n-.004, -.2, .455, .065, 4)
    for i in range(n): 
        with k.push(-w/2+a+(i+.5)*iw/n, -.21, .43, rx=-9): k.box(mat, -iw/n/2+.004, -.09, 0, iw/n/2-.004, .11, .42, .08, 4)
    k.box(mat, -w/2, -.17, .1, w/2, 0, .74, .07, 4)
    for s in (-1, 1): k.box(mat, s*w/2, -d, .1, s*(w/2-a), 0, .58, .07, 4)
    if chaise: k.box(mat, w/2-a-.62, -d-chaise, .06, w/2, -d+.1, .30, .05, 4); k.box(mat, w/2-a-.6, -d-chaise, .28, w/2-.02, -d+.0, .455, .065, 4)
    k.pillow('rust', .48, .46, .17, -w/2+a+.26, -.40, .44, 14, -18); k.pillow('grey', .44, .42, .16, -w/2+a+.60, -.44, .44, -8, -22); k.pillow('olive', .46, .44, .16, w/2-a-.28, -.40, .44, -12, -18)
    def th(u, v): x = w/2-.21-.36*u; q = v*1.9; y = -d-.03-min(0, 0) if q < .4 else -d+(q-.4)*.62; z = .08+q if q < .4 else .468+.006*math.sin(u*20); return (x+.012*math.sin(v*9), min(y, -.22), z)
    k.grid('sand', th, 14, 30)
def armchair(k, mat='green'):
    k.box(mat, -.36, -.72, .2, .36, -.05, .42, .07, 4)
    def back(u, v): 
        a = math.radians(-20+220*u); t = .5; r = .40; h = .42+.36*(.35+.65*math.sin(math.radians(180*min(1, max(0, (u*220-20+10)/200))))**.8); th = .05*math.cos(v*2*math.pi); z = .22+(h-.0)*(.5+.5*math.sin(v*2*math.pi)); return ((r+th)*math.cos(a), -.36+(r+th)*math.sin(a), z)
    k.grid(mat, back, 28, 14, flip=True); k.pillow('sand', .42, .38, .14, 0, -.18, .40, 0, -18)
    for x, y in ((-.27, -.62), (.27, -.62), (-.25, -.12), (.25, -.12)): k.cyl('brass', x, y, 0, .22, .011, .016, 10)
def coffee(k, r=.42, h=.36):
    k.lathe('blackm', [(0, 0), (r*.62, 0), (r*.86, .05), (r*.95, .16), (r*.95, h-.05), (0, h-.05)], 40); k.cyl('marble', 0, 0, h-.05, h, r, seg=48, b=.008)
    vase(k, -.12, .08, h, .17, .075, 'ceramic', .26); k.box('linen', .02, -.2, h, .28, -.02, h+.025, .003, 1); k.box('charcoal', .04, -.18, h+.025, .25, -.03, h+.045, .003, 1); k.lathe('blackm', [(0, h+.046), (.05, h+.046), (.075, h+.075), (.07, h+.075), (.045, h+.055), (0, h+.055)], 24, .15, -.1)
def rug(k, w, d, mat='rug'): k.box(mat, -w/2, -d/2, 0, w/2, d/2, .014, .006, 2)
def chair(k, mat='boucle'):
    k.box(mat, -.225, -.23, .42, .225, .21, .50, .035, 3)
    def bk(u, v): a = math.radians(20+140*u); r = .25; t = .022*math.cos(v*2*math.pi); return ((r+t)*math.cos(a)*1.02, .0+(r+t)*math.sin(a), .56+.30*(.5+.5*math.sin(v*2*math.pi))*(1-.22*abs(u-.5)*2))
    k.grid(mat, bk, 18, 12, flip=True)
    for x, y in ((-.18, -.18), (.18, -.18), (-.17, .17), (.17, .17)): k.tube('blackm', [(x*1.12, y*1.12, 0), (x, y, .43)], .010, 7)
    for x in (-.17, .17): k.tube('blackm', [(x, .17, .43), (x*1.05, .225, .6)], .009, 6)
def dining(k, w=1.5, d=.85, n=2, ends=False):
    k.box('marble', -w/2, -d/2, .72, w/2, d/2, .75, .012, 2)
    for s in (-1, 1): k.box('walnut', s*w*.30-.03, -d*.32, 0, s*w*.30+.03, d*.32, .72, .015, 2)
    for s in (-1, 1):
        for i in range(n):
            x = (i-(n-1)/2)*(w/n)*.92
            with k.push(x, s*(d/2+.10), rz=0 if s > 0 else 180): chair(k)
            k.lathe('ceramic', [(0, .752), (.1, .752), (.135, .766), (.13, .768), (.09, .758), (0, .758)], 28, x, s*(d/2-.18)); k.lathe('charcoal', [(0, .7585), (.075, .7585), (.095, .772), (.09, .774), (.07, .765), (0, .765)], 24, x, s*(d/2-.18))
    vase(k, 0, 0, .75, .22, .075, 'glassv' if 'glassv' in k.mats else 'ceramic', .42)
def pendant(k, z, H, r=.17):
    k.cyl('blackm', 0, 0, H-.025, H, .05); k.cyl('blackm', 0, 0, z+.1, H, .003, seg=6); k.lathe('blackm', [(0, z+.12), (.025, z+.11), (.035, z+.045), (r*.6, z+.03), (r, z), (r*.98, z-.004)], 32); k.lathe('lampglow', [(r*.55, z+.02), (.05, z-.01), (0, z-.02)], 20)
def ringlight(k, z, H, R1=.42):
    n = 64; k.tube('brass', [(R1*math.cos(6.2832*i/n), R1*math.sin(6.2832*i/n), z) for i in range(n)], .014, 8, True); k.tube('ringglow', [((R1-.013)*math.cos(6.2832*i/n), (R1-.013)*math.sin(6.2832*i/n), z-.006) for i in range(n)], .009, 6, True)
    for i in range(3): a = 2.0944*i; k.cyl('brass', R1*math.cos(a), R1*math.sin(a), z, H, .0025, seg=5)
def tvunit(k, w=1.9, H=2.6, tv=1.25):
    """against +y wall"""
    k.box('cream', -w/2, -.38, .16, w/2, 0, .46, .012); k.box('walnut', -w/2-.01, -.39, .46, w/2+.01, 0, .49, .006)
    for i in (1, 2): x = -w/2+i*w/3; k.box('blackm', x-.002, -.383, .17, x+.002, -.379, .45)
    k.box('cove', -w/2+.05, -.02, .145, w/2-.05, -.01, .155)
    h = tv*.5625; k.box('tv', -tv/2, -.055, 1.0, tv/2, -.02, 1.0+h, .006, 1); vase(k, w/2-.25, -.2, .49, .22, .08, 'ceramic', .34); k.lathe('ceramic', [(0, .49), (.05, .49), (.13, .54), (.125, .545), (.045, .5), (0, .5)], 28, w/2-.62, -.2); k.box('charcoal', -w/2+.15, -.28, .49, -w/2+.42, -.1, .515, .003, 1); k.box('sand', -w/2+.17, -.27, .515, -w/2+.40, -.11, .535, .003, 1)
def slats(k, w, H, d=.035, p=.05, back='walnutd'):
    k.box(back, -w/2, -.008, 0, w/2, 0, H); n = int(w/p)
    for i in range(n): x = -w/2+(i+.5)*w/n; k.box('walnut', x-.014, -d, 0, x+.014, -.006, H)
def art(k, w=.9, h=1.1, v=0):
    k.box('walnut', -w/2-.02, -.035, -h/2-.02, w/2+.02, 0, h/2+.02); k.box('canvas', -w/2, -.04, -h/2, w/2, -.03, h/2)
    def disc(cx, cz, r, m, a0=0, a1=360, y=-.0415):
        n = 40; pts = [(cx, y, cz)]+[(min(w/2, max(-w/2, cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)))), y, min(h/2, max(-h/2, cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))))) for i in range(n+1)]; k.add(m, pts, [(0, i+1, i+2) for i in range(n)])
    if v == 0: disc(-w*.12, h*.12, w*.30, 'rust'); disc(w*.16, -h*.22, w*.34, 'green', 0, 180, -.042); disc(w*.16, -h*.24, w*.34, 'sand', 180, 360, -.042)
    elif v == 1: disc(0, -h*.5, w*.62, 'olive', 0, 180); disc(0, -h*.5, w*.44, 'sand', 0, 180, -.042); disc(0, -h*.5, w*.26, 'rust', 0, 180, -.0425); disc(w*.2, h*.3, w*.12, 'brass')
    else: disc(-w*.5, 0, w*.55, 'charcoal', -90, 90); disc(w*.5, h*.1, w*.42, 'sand', 90, 270, -.042)
def curtain(k, w, H, z=.02, amp=.035, p=.11):
    n = max(8, int(w/p*8)); k.grid('curtain', lambda u, v: ((u-.5)*w, amp*math.sin(u*w/p*2*math.pi)*(.75+.25*v)+.012*math.sin(u*37), z+v*(H-z)), n, 3)
def counter(k, w, d=.6, hob=False, sink=False, oven=False, upper=0, H=2.7, splash=True, doors=None, front='cream'):
    """against +y wall"""
    k.box('blackm', -w/2+.01, -d+.06, 0, w/2-.01, 0, .09); k.box(front, -w/2, -d+.02, .09, w/2, 0, .86); k.box('marble', -w/2-.01, -d-.015, .86, w/2+.01, 0, .895, .004, 1); n = doors or max(1, round(w/.55))
    for i in range(n):
        x0 = -w/2+i*w/n; x1 = x0+w/n; k.box(front, x0+.003, -d, .095, x1-.003, -d+.02, .815, .002, 1); k.box('brass', x0+.003, -d+.004, .82, x1-.003, -d+.018, .835)
    if oven: k.box('tv', -.29, -d-.004, .2, .29, -d+.01, .8, .004, 1); k.tube('chrome', [(-.24, -d-.035, .72), (.24, -d-.035, .72)], .008); k.box('blackm', -.28, -d-.006, .76, .28, -d, .795)
    if hob:
        k.box('tv', -.29, -d+.07, .895, .29, -.08, .901, .002, 1)
        for x, y in ((-.15, -.2), (.15, -.2), (-.15, -.42), (.15, -.42)): k.ring('grey', x, y, .9012, .075, .0015, 32)
    if sink is not False:
        x = sink; k.box('chrome', x-.24, -d+.12, .896, x+.24, -.13, .899, .001, 1); k.box('sinkd', x-.22, -d+.14, .8995, x+.22, -.15, .9003)
        k.tube('blackm', [(x, -.09, .89), (x, -.09, 1.12), (x, -.11, 1.18), (x, -.16, 1.21), (x, -.22, 1.19), (x, -.24, 1.13)], .011)
    if splash: k.box('marble', -w/2, -.012, .895, w/2, 0, 1.45)
    if upper:
        k.box('walnut', -w/2, -.34, 1.45, w/2, 0, H)
        m = max(1, round(w/.5))
        for i in range(1, m): x = -w/2+i*w/m; k.box('walnutd', x-.002, -.342, 1.46, x+.002, -.338, H-.01)
        k.box('cove', -w/2+.03, -.31, 1.438, w/2-.03, -.29, 1.449)
def fridge(k, w=.72, H=2.0): k.box('steel', -w/2, -.66, .04, w/2, 0, H, .012); k.box('blackm', -w/2+.01, -.664, .78, w/2-.01, -.655, .786); k.tube('chrome', [(-w/2+.06, -.70, .9), (-w/2+.06, -.70, 1.6)], .009); k.tube('chrome', [(-w/2+.06, -.70, .3), (-w/2+.06, -.70, .7)], .009)
def stool(k):
    k.box('green', -.19, -.19, .62, .19, .17, .70, .03, 3)
    def bk(u, v): a = math.radians(25+130*u); t = .018*math.cos(v*6.2832); return ((.2+t)*math.cos(a), (.2+t)*math.sin(a)-.02, .74+.18*(.5+.5*math.sin(v*6.2832)))
    k.grid('green', bk, 14, 10, flip=True)
    for x, y in ((-.15, -.15), (.15, -.15), (-.15, .14), (.15, .14)): k.tube('blackm', [(x*1.2, y*1.2, 0), (x, y, .63)], .009, 6)
    k.tube('brass', [(-.175, -.175, .22), (.175, -.175, .22), (.175, .165, .22), (-.175, .165, .22)], .006, 6, True)
def wc(k):
    k.box('ceramic', -.19, -.16, .38, .19, 0, 1.0, .02) if False else None
    k.ell('ceramic', 0, -.32, .26, .185, .27, .16, 24, .8); k.box('ceramic', -.17, -.2, .12, .17, 0, .40, .05, 3); k.lathe('ceramic', [(0, 0), (.185, 0), (.19, .02), (.18, .035), (0, .04)], 28, 0, -.33, .40); k.box('chrome', -.11, -.012, .95, .11, 0, 1.1, .004, 1)
def vanity(k, w=.8):
    k.box('walnut', -w/2, -.45, .45, w/2, 0, .80, .006); k.box('marble', -w/2-.01, -.47, .80, w/2+.01, 0, .83, .004, 1); k.lathe('ceramic', [(0, .83), (.12, .83), (.19, .93), (.18, .935), (.11, .85), (0, .845)], 32, 0, -.23)
    k.tube('blackm', [(0, -.04, .83), (0, -.04, 1.05), (0, -.08, 1.08), (0, -.15, 1.06)], .010); k.box('mirror', -w/2+.05, -.012, 1.15, w/2-.05, -.004, 1.98); k.box('cove', -w/2+.03, -.01, 1.13, w/2-.03, -.002, 2.0); k.lathe('ceramic', [(0, .83), (.03, .83), (.03, .95), (.012, .97), (.012, 1.0), (0, 1.0)], 16, w/2-.1, -.15)
def shower(k, w, d, H=2.1):
    """corner at (0,0) extending +x w, -y d; glass at the front"""
    k.box('glassw', 0, -d-.004, .04, w*.55, -d+.004, H); k.box('blackm', 0, -d-.012, 0, w, -d+.012, .04); k.box('blackm', 0, -d-.012, H-.02, w, -d+.012, H); k.box('blackm', w*.55-.01, -d-.01, 0, w*.55+.01, -d+.01, H)
    k.tube('blackm', [(w*.5, -.03, 1.0), (w*.5, -.03, 2.08), (w*.5, -.08, 2.13), (w*.5, -.34, 2.13)], .010); k.cyl('blackm', w*.5, -.36, 2.10, 2.12, .12); k.box('blackm', w*.5-.07, -.05, 1.05, w*.5+.07, -.01, 1.11, .01, 2)
def lounge_chair(k):
    k.box('linen', -.28, -.66, .30, .28, -.08, .43, .05, 4)
    with k.push(0, -.12, .40, rx=-14): k.box('linen', -.26, -.07, 0, .26, .06, .42, .05, 4)
    def sh(u, v): a = math.radians(-25+230*u); t = .012*math.cos(v*6.2832); h = .28+.22*math.sin(math.radians(180*min(1, max(0, (u*230-25)/180)))); return ((.36+t)*math.cos(a), -.36+(.36+t)*math.sin(a), .27+h*(.5+.5*math.sin(v*6.2832)))
    k.grid('rattan', sh, 26, 10, flip=True); k.lathe('rattan', [(0, .27), (.34, .27), (.36, .3)], 28, 0, -.36)
    for x, y in ((-.26, -.6), (.26, -.6), (-.24, -.14), (.24, -.14)): k.tube('walnut', [(x*1.1, y*1.05, 0), (x, y, .3)], .015, 8)
def teatable(k, r=.27, h=.42): k.cyl('walnut', 0, 0, h-.035, h, r, seg=36, b=.008); k.cyl('walnut', 0, 0, 0, h-.035, r*.5, r*.62); vase(k, .04, .02, h, .15, .06, 'ceramic', .2)
def planter(k, L, d=.32, h=.36, dens=70):
    k.box('white', -L/2, -d/2, 0, L/2, d/2, h, .01); pts = []
    for _ in range(int(L*dens*2)):
        x = R.uniform(-L/2+.03, L/2-.03); y = R.uniform(-d/2+.02, d/2-.02)*1.25; hh = .16+.16*R.random()+.07*math.sin(x*5); pts.append(((x, y, h-.02+hh*R.random()), (y*2.5, R.uniform(-.3, .3), 1)))
    k.leaves('leaf', pts, .085, R)
