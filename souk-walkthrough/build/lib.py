"""Small modelling kit for The Souk walkthrough. Geometry is collected per material,
turned into one Blender mesh, light-baked with Cycles, then packed for the web viewer.
Units are metres, z is up. The viewer converts to y-up."""
import bpy, bmesh, math, random, json, gzip, base64, os, sys, re, time
import numpy as np
from mathutils import Matrix, Vector

F = 0.3048
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
WORK = os.environ.get('SOUK_WORK', '/tmp/souk-work')
os.makedirs(WORK, exist_ok=True)

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

class Kit:
    def __init__(s, mats):
        s.mats = mats            # name -> (hex, emission strength or 0)
        s.parts = []             # (mat, verts Nx3, faces, smooth)
        s.stack = [Matrix.Identity(4)]; s.clip = None
    # --- transforms
    def push(s, x=0, y=0, z=0, rz=0, rx=0, ry=0, sc=1):
        m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Scale(sc, 4)
        s.stack.append(s.stack[-1] @ m); return s
    def __enter__(s): return s
    def __exit__(s, *a): s.stack.pop()
    # --- low level
    def add(s, mat, verts, faces, smooth=False):
        assert mat in s.mats, mat
        v = np.asarray(verts, float); M = np.array(s.stack[-1])
        v = v @ M[:3, :3].T + M[:3, 3]
        if s.clip: v[:, 0] = v[:, 0].clip(s.clip[0], s.clip[1]); v[:, 1] = v[:, 1].clip(s.clip[2], s.clip[3])   # keeps foliage off the walls
        faces = [tuple(f) for f in faces]
        if smooth:      # curved shells must face outwards, or their light bake lands on the inside
            c = v.mean(0); vol = sum(float(np.dot(np.cross(v[f[1]]-v[f[0]], v[f[2]]-v[f[0]]), v[f[0]]-c)) for f in faces)
            if vol < 0: faces = [f[::-1] for f in faces]
        s.parts.append((mat, v, faces, smooth))
    def bm(s, mat, bm, smooth=False):
        bm.verts.index_update()
        s.add(mat, [v.co[:] for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], smooth); bm.free()
    # --- primitives
    def box(s, mat, x0, y0, z0, x1, y1, z1, r=0, seg=2):
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1); z0, z1 = min(z0, z1), max(z0, z1)
        if r <= 0:
            v = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
            s.add(mat, v, [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); return
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1)
        for v in b.verts: v.co = ((x0+x1)/2 + v.co.x*(x1-x0), (y0+y1)/2 + v.co.y*(y1-y0), (z0+z1)/2 + v.co.z*(z1-z0))
        r = min(r, .49 * min(x1-x0, y1-y0, z1-z0))
        bmesh.ops.bevel(b, geom=b.edges[:], offset=r, segments=seg, profile=.5, affect='EDGES')
        s.bm(mat, b, True)
    def lathe(s, mat, prof, seg=28, x=0, y=0, z=0, smooth=True, a0=0, a1=360):
        full = abs(a1 - a0) >= 360; n = seg if full else seg + 1; v = []
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * i / seg)
            v += [(x + r * math.cos(a), y + r * math.sin(a), z + h) for r, h in prof]
        m = len(prof); f = []
        for i in range(seg):
            j = (i + 1) % n
            for k in range(m - 1):
                q = [i*m+k, j*m+k, j*m+k+1, i*m+k+1]
                if prof[k][0] < 1e-6: q = [i*m+k, j*m+k+1, i*m+k+1]
                elif prof[k+1][0] < 1e-6: q = [i*m+k, j*m+k, i*m+k+1]
                f.append(q)
        s.add(mat, v, f, smooth)
    def cyl(s, mat, x, y, z0, z1, r, r2=None, seg=24, b=0.0):
        r2 = r if r2 is None else r2
        if b: p = [(0,z0),(r-b,z0),(r,z0+b),(r2,z1-b),(r2-b,z1),(0,z1)]
        else: p = [(0,z0),(r,z0),(r,z0),(r2,z1),(r2,z1),(0,z1)]
        if b: s.lathe(mat, p, seg, x, y)
        else:   # hard edges: three separate shells
            s.lathe(mat, [(0,z0),(r,z0)], seg, x, y, smooth=False); s.lathe(mat, [(r,z0),(r2,z1)], seg, x, y); s.lathe(mat, [(r2,z1),(0,z1)], seg, x, y, smooth=False)
    def ell(s, mat, x, y, z, rx, ry, rz, seg=16, p=1.0):
        """superellipsoid: p<1 gives a boxier, cushion-like shape"""
        sp = lambda t, e: math.copysign(abs(t) ** e, t); v = []; f = []; n = seg; m = seg // 2 + 2
        for i in range(m):
            t = -math.pi/2 + math.pi * i / (m - 1)
            for j in range(n):
                a = 2 * math.pi * j / n
                v.append((x + rx * sp(math.cos(t), 1) * sp(math.cos(a), p), y + ry * sp(math.cos(t), 1) * sp(math.sin(a), p), z + rz * sp(math.sin(t), 1)))
        for i in range(m - 1):
            for j in range(n):
                q = [i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j]
                if i == 0: q = [j, (n+(j+1) % n), n+j]
                elif i == m-2: q = [i*n+j, i*n+(j+1) % n, (i+1)*n+j]
                f.append(q)
        s.add(mat, v, f, True)
    def pillow(s, mat, w, h, t, x=0, y=0, z=0, rz=0, rx=0, ry=0):
        """upright pillow standing on its edge, width along x, height along z"""
        n = 9; v = []; f = []
        for sd in (-1, 1):
            for i in range(n):
                for j in range(n):
                    a = 2*i/(n-1)-1; b = 2*j/(n-1)-1
                    th = (max(0, (1-a**4)) * max(0, (1-b**4))) ** .55
                    pin = 1 - .07 * (1 - a*a) * abs(b)**3 ; pin2 = 1 - .07 * (1 - b*b) * abs(a)**3
                    v.append((a*w/2*pin2, sd*t/2*th, h/2 + b*h/2*pin))
        for sd in (0, 1):
            for i in range(n-1):
                for j in range(n-1):
                    q = [sd*n*n+i*n+j, sd*n*n+(i+1)*n+j, sd*n*n+(i+1)*n+j+1, sd*n*n+i*n+j+1]
                    f.append(q if sd == 0 else q[::-1])
        with s.push(x, y, z, rz, rx, ry): s.add(mat, v, f, True)
    def tube(s, mat, pts, r, seg=8, closed=False):
        P = [Vector(p) for p in pts]; n = len(P); v = []; f = []; up = Vector((0, 0, 1)); prev = None
        for i, p in enumerate(P):
            a = P[(i-1) % n] if (closed or i > 0) else p; b = P[(i+1) % n] if (closed or i < n-1) else p
            t = (b - a).normalized()
            u = prev - t * prev.dot(t) if prev is not None else t.cross(up if abs(t.z) < .95 else Vector((1, 0, 0)))
            u.normalize(); w = t.cross(u); prev = u
            for k in range(seg):
                c = 2 * math.pi * k / seg; q = p + r * (math.cos(c) * u + math.sin(c) * w); v.append(q[:])
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            for k in range(seg): f.append((i*seg+k, i*seg+(k+1) % seg, j*seg+(k+1) % seg, j*seg+k))
        if not closed: f += [tuple(range(seg))[::-1], tuple((n-1)*seg+k for k in range(seg))]
        s.add(mat, v, f, True)
    def ring(s, mat, x, y, z, R, r, seg=48): s.tube(mat, [(x+R*math.cos(2*math.pi*i/seg), y+R*math.sin(2*math.pi*i/seg), z) for i in range(seg)], r, 8, True)
    def grid(s, mat, fn, nu, nv, smooth=True, flip=False):
        v = [fn(i/nu, j/nv) for i in range(nu+1) for j in range(nv+1)]
        f = [(i*(nv+1)+j, (i+1)*(nv+1)+j, (i+1)*(nv+1)+j+1, i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]
        s.add(mat, v, [q[::-1] for q in f] if flip else f, smooth)
    def poly(s, mat, pts, z0, z1, top=None):
        n = len(pts); a = sum(pts[i][0]*pts[(i+1)%n][1]-pts[(i+1)%n][0]*pts[i][1] for i in range(n))
        if a < 0: pts = pts[::-1]
        b = bmesh.new(); vs = [b.verts.new((p[0], p[1], z1)) for p in pts]; b.faces.new(vs)
        bmesh.ops.triangulate(b, faces=b.faces[:]); s.bm(top or mat, b)
        if z1 > z0: s.add(mat, [(p[0], p[1], z) for z in (z0, z1) for p in pts], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)])
    def wall(s, mat, a, b, t, z0, z1, holes=(), cap=None):
        """axis-aligned wall from a to b (centre line), holes = (start, end, zlo, zhi) measured along it"""
        (ax, ay), (bx, by) = a, b; hor = abs(bx-ax) > abs(by-ay); L = abs(bx-ax) + abs(by-ay); sx, sy = min(ax, bx), min(ay, by)
        def seg(u0, u1, za, zb, m):
            if u1-u0 < 1e-4 or zb-za < 1e-4: return
            if hor: s.box(m, sx+u0, ay-t/2, za, sx+u1, ay+t/2, zb)
            else: s.box(m, ax-t/2, sy+u0, za, ax+t/2, sy+u1, zb)
        u = 0
        for h0, h1, lo, hi in sorted(holes):
            seg(u, h0, z0, z1, mat); seg(h0, h1, z0, lo, mat); seg(h0, h1, hi, z1, mat); u = h1
        seg(u, L, z0, z1, mat)
        if cap: seg(0, L, z1, z1+.015, cap)
    # --- leaves: small folded blades, used for every plant and tree
    def leaves(s, mat, pts, size, rnd, droop=.3):
        v = []; f = []
        for p, n in pts:
            n = Vector(n).normalized(); a = Vector((rnd.uniform(-1,1), rnd.uniform(-1,1), rnd.uniform(-.6,.8))).normalized()
            d = (n + a*.8 - Vector((0,0,droop))).normalized(); w = d.cross(Vector((rnd.uniform(-1,1), rnd.uniform(-1,1), 1))).normalized()
            L = size * rnd.uniform(.7, 1.35); W = L * .3; p = Vector(p); k = len(v)
            v += [p[:], (p+d*L*.5+w*W)[:], (p+d*L)[:], (p+d*L*.5-w*W)[:]]; f.append((k, k+1, k+2, k+3))
        s.add(mat, v, f, False)
    # --- build
    def mesh(s, name):
        order = []; V = []; Fa = []; mi = []; sm = []; off = 0
        for m, v, f, smooth in s.parts:
            if m not in order: order.append(m)
            V.append(v); Fa += [tuple(i+off for i in q) for q in f]; mi += [order.index(m)]*len(f); sm += [smooth]*len(f); off += len(v)
        me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(), [], Fa)
        for m in order: me.materials.append(s.material(m))
        me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', sm); me.update()
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
    def material(s, name):
        if name in bpy.data.materials: return bpy.data.materials[name]
        col, em = s.mats[name][:2]; m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        if name.startswith('glass'):
            sh = nt.nodes.new('ShaderNodeBsdfTransparent'); sh.inputs[0].default_value = (.93, .95, .95, 1)
        elif em:
            sh = nt.nodes.new('ShaderNodeEmission'); sh.inputs[0].default_value = (*srgb(col), 1); sh.inputs[1].default_value = em
        else:
            sh = nt.nodes.new('ShaderNodeBsdfDiffuse'); sh.inputs[0].default_value = (*srgb(col), 1)
            if name.startswith(('leaf', 'curtain', 'shade')):
                tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (*srgb(col), 1); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .4
                nt.links.new(sh.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); sh = mx
        nt.links.new(sh.outputs[0], out.inputs[0]); return m

def reset(world_img=None, strength=1.0, samples=256):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 7; sc.cycles.diffuse_bounces = 6; sc.cycles.transparent_max_bounces = 16
    sc.cycles.sample_clamp_indirect = 6; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.render.threads_mode = 'AUTO'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background'] if 'Background' in w.node_tree.nodes else w.node_tree.nodes.new('ShaderNodeBackground')
    if world_img:
        t = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(world_img); w.node_tree.links.new(t.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength; return sc

def light(kind, loc, energy, color=(1, .74, .48), size=.1, rot=None, spot=None, blend=.6):
    d = bpy.data.lights.new('l', kind); d.energy = energy; d.color = color
    if kind == 'SPOT': d.spot_size = math.radians(spot or 90); d.spot_blend = blend; d.shadow_soft_size = size
    elif kind == 'POINT': d.shadow_soft_size = size
    elif kind == 'SUN': d.angle = math.radians(size)
    elif kind == 'AREA': d.size = size
    o = bpy.data.objects.new('l', d); o.location = loc
    if rot is not None: o.rotation_euler = rot
    bpy.context.scene.collection.objects.link(o); return o

def select(ob):
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob

DULL = re.compile(r'^(cap2?|cove|spot|lampglow|ringglow|win|podwin|sign|lamp|head|tail|glass|tv|mirror)')
def unwrap(ob, size, island, gap=3, seen=None):
    """smart-project, then repack: big plain surfaces get most of the texels, slivers and light sources almost none"""
    from bpy_extras.mesh_utils import mesh_linked_uv_islands
    me = ob.data; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    nl = len(me.loops); uv = np.empty(nl*2, np.float32); lay = me.uv_layers[0].data; lay.foreach_get('uv', uv); uv = uv.reshape(-1, 2).astype(float); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    names = [m.name for m in me.materials]; P = me.polygons; isl = mesh_linked_uv_islands(me); box = []; loops = []
    for I in isl:
        L = np.concatenate([np.arange(P[i].loop_start, P[i].loop_start+P[i].loop_total) for i in I]); loops.append(L); u = uv[L]; lo, hi = u.min(0), u.max(0)
        k = P[I[0]]; a, b = k.loop_start, k.loop_start+1; ed = [(np.linalg.norm(co[vi[k.loop_start+j]]-co[vi[k.loop_start+(j+1) % k.loop_total]]), np.linalg.norm(uv[k.loop_start+j]-uv[k.loop_start+(j+1) % k.loop_total])) for j in range(k.loop_total)]; r = max(ed); sc = r[0]/max(r[1], 1e-9)
        w, h = (hi-lo)*sc; dull = bool(DULL.match(names[k.material_index])); z = 1.0 if seen is None else seen(np.array(k.center), np.array(k.normal)); box.append((w, h, dull or z == 0, lo, hi, z))
    def sizes(d):
        out = []
        for w, h, dull, lo, hi, z in box:
            if dull: out.append((2, 2)); continue
            t = min(w, h); q = 1.0 if t > .5 else .75 if t > .18 else .5; e = d*q*z
            tw = max(2, math.ceil(w*(e if w > .12 else e*.6)))+1; th = max(2, math.ceil(h*(e if h > .12 else e*.6)))+1
            if t < .10: tw, th = (max(2, tw//2), th) if h == t else (tw, max(2, th//2))     # slats and frames: coarse along their length
            out.append((min(tw, size-gap*2), min(th, size-gap*2)))
        return out
    def shelves(S):
        rot = [h > w for w, h in S]; od = sorted(range(len(S)), key=lambda i: (-min(S[i]), -max(S[i]))); y = gap; pos = [None]*len(S); rows = []
        for i in od:         # heights only fall, so any open shelf with room will do
            w, h = max(S[i]), min(S[i])
            for r in rows:
                if r[0]+w+gap <= size: break
            else: r = [gap, y]; rows.append(r); y += h+gap
            pos[i] = (r[0], r[1]); r[0] += w+gap
            if len(rows) > 60: rows = [r for r in rows if r[0]+gap+4 < size]
        return y <= size, pos, rot
    a, b = 2., 400.
    for _ in range(18):
        m = (a+b)/2; a, b = (m, b) if shelves(sizes(m))[0] else (a, m)
    S = sizes(a); _, pos, rot = shelves(S); print('texels per metre', round(a, 1), 'islands', len(isl), flush=True)
    for i, L in enumerate(loops):
        w, h, dull, lo, hi, _ = box[i]; t = (uv[L]-lo)/np.maximum(hi-lo, 1e-9); tw, th = S[i]; t = t*(np.array([tw, th])-1)+.5
        if rot[i]: t = t[:, ::-1]
        uv[L] = (t+np.array(pos[i]))/size
    lay.foreach_set('uv', uv.astype(np.float32).ravel()); me.update()

BOUNCE = .25       # bounced-light samples per direct sample
def bake_lightmap(ob, size, samples, margin=2, island=.0012, seen=None):
    me = ob.data; select(ob)
    while len(me.uv_layers) < 1: me.uv_layers.new(name='lm')
    unwrap(ob, size, island, seen=seen)
    img = bpy.data.images.new('lm', size, size, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
    for m in me.materials:
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n
    sc = bpy.context.scene; sc.cycles.samples = samples; sc.render.bake.margin = margin; sc.render.bake.margin_type = 'EXTEND'
    out = []        # direct light keeps its shadow edges; bounced light is soft, so it needs fewer samples and takes heavier smoothing
    for kind, n in (('DIRECT', samples), ('INDIRECT', max(8, int(samples*BOUNCE)))):
        sc.cycles.samples = n; t = time.time(); bpy.ops.object.bake(type='DIFFUSE', pass_filter={kind}, use_clear=True, margin=margin); a = np.empty(size*size*4, np.float32); img.pixels.foreach_get(a); out.append(a.reshape(size, size, 4)[..., :3].copy()); print(kind, n, round(time.time()-t), 's', flush=True)
    return np.concatenate(out, -1)

def bake_vertex(ob, samples):
    me = ob.data; select(ob); at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = at
    bpy.context.scene.cycles.samples = samples; bpy.context.scene.render.bake.target = 'VERTEX_COLORS'
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}); bpy.context.scene.render.bake.target = 'IMAGE_TEXTURES'
    c = np.empty(len(me.vertices)*4, np.float32); at.data.foreach_get('color', c); return c.reshape(-1, 4)[:, :3]

def extract(ob, uv=False, vcol=None, tags=None):
    """-> list of {mat, pos, nor, uv, uv1, col, idx} in viewer axes (x, z, -y)"""
    me = ob.data; me.calc_loop_triangles(); nl = len(me.loops)
    vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    no = np.empty(nl*3, np.float32); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3)
    T = len(me.loop_triangles); tl = np.empty(T*3, np.int32); me.loop_triangles.foreach_get('loops', tl); tm = np.empty(T, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    pn = np.empty(len(me.polygons)*3, np.float32); me.polygons.foreach_get('normal', pn); pn = pn.reshape(-1, 3); tp = np.empty(T, np.int32); me.loop_triangles.foreach_get('polygon_index', tp)
    if uv: u1 = np.empty(nl*2, np.float32); me.uv_layers[0].data.foreach_get('uv', u1); u1 = u1.reshape(-1, 2)
    res = []; tl = tl.reshape(-1, 3)
    for k, m in enumerate(me.materials):
        t = np.where(tm == k)[0]
        if not len(t): continue
        if tags is not None: t = t[np.argsort(tags[tp[t]], kind='stable')]; g = tags[tp[t]]; cut = np.flatnonzero(np.diff(g, prepend=g[0]-1)); zones = [[int(g[c]), int(c*3), int((e-c)*3)] for c, e in zip(cut, [*cut[1:], len(g)])]      # triangles of one apartment stay together
        l = tl[t].ravel(); P = co[vi[l]]; N = no[l]; ax = np.abs(np.repeat(pn[tp[t]], 3, 0)).argmax(1)
        # box-projected texture coordinates in metres; planks and grain run along the longer horizontal
        U = np.where((ax == 0)[:, None], P[:, [1, 2]], np.where((ax == 1)[:, None], P[:, [0, 2]], P[:, [0, 1]]))
        cols = [P[:, [0]], P[:, [2]], -P[:, [1]], N[:, [0]], N[:, [2]], -N[:, [1]], U]
        cols.append(u1[l] if uv else np.zeros((len(l), 2)))
        cols.append(vcol[vi[l]] if vcol is not None else np.zeros((len(l), 3)))
        A = np.concatenate(cols, 1).astype(np.float32)
        Q, inv = np.unique(np.round(A, 5), axis=0, return_inverse=True)
        res.append(dict(mat=m.name, a=Q, idx=inv.ravel().astype(np.uint32), **(dict(z=zones) if tags is not None else {})))
    return res

def pack(name, meshes, meta, vcol=False, uv=True, tex=True):
    """quantised, gzipped, base64 in a .js file so the page also opens straight from disk"""
    head = dict(meta=meta, meshes=[]); blob = b''
    def put(arr):
        nonlocal blob
        while len(blob) % 4: blob += b'\0'
        o = len(blob); blob += arr.tobytes(); return o
    for m in meshes:
        A = m['a']; P = A[:, :3]; lo = P.min(0); ex = max(float((P.max(0)-lo).max()), 1e-4); n = len(A)
        h = dict(mat=m['mat'], n=n, ni=len(m['idx']), lo=[round(float(x), 5) for x in lo], ex=round(ex, 6), **({'z': m['z']} if 'z' in m else {}))
        # reorder by first use so gzip and the GPU cache both do better
        first = np.full(n, len(m['idx']), np.int64); np.minimum.at(first, m['idx'], np.arange(len(m['idx']))); od = np.argsort(first); rk = np.empty(n, np.int64); rk[od] = np.arange(n)
        A = A[od]; idx = rk[m['idx']]
        h['p'] = put(np.round((A[:, :3]-lo)/ex*65535).astype(np.uint16))
        if not vcol: h['nr'] = put(np.round(np.clip(A[:, 3:6], -1, 1)*127).astype(np.int8))
        if tex: U = A[:, 6:8]; h['u'] = put(U.astype(np.float32))
        if uv: h['l'] = put(np.round(np.clip(A[:, 8:10], 0, 1)*65535).astype(np.uint16))
        if vcol: h['c'] = put(np.round(np.clip(A[:, 10:13], 0, 1)**(1/2.2)*255).astype(np.uint8))
        h['i32'] = int(n > 65535); h['i'] = put(idx.astype(np.uint32 if n > 65535 else np.uint16)); head['meshes'].append(h)
    j = json.dumps(head, separators=(',', ':')).encode(); raw = len(j).to_bytes(4, 'little') + j; raw += b'\0' * (-len(raw) % 4); raw += blob
    os.makedirs(OUT+'/data', exist_ok=True); z = base64.b64encode(gzip.compress(raw, 9)).decode()
    open(f'{OUT}/data/{name}.js', 'w').write(f'(self.SOUK=self.SOUK||{{}})["{name}"]="{z}";\n')
    print(name, 'tris', sum(m['ni'] for m in head['meshes'])//3, 'KB', len(z)//1024)
