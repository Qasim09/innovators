/* The Souk 3D walkthrough. Plain script, no build step: opens from a web server, an iframe or straight from disk. */
(function () {
'use strict';
var T = window.THREE, CFG = window.SOUK_CONFIG, $ = function (s) { return document.querySelector(s); }, body = document.body;
var Q = new URLSearchParams(location.search), HASH = new URLSearchParams(location.hash.slice(1)), opt = function (k) { return HASH.get(k) || Q.get(k); };
var PHONE = Math.min(innerWidth, innerHeight) < 600 || (matchMedia('(pointer:coarse)').matches && innerWidth < 1100);
var CALM = matchMedia('(prefers-reduced-motion:reduce)').matches;
var EYE = 1.5, clamp = function (x, a, b) { return Math.min(b, Math.max(a, x)); }, mix = function (a, b, t) { return a + (b - a) * t; };
var smooth = function (t) { t = clamp(t, 0, 1); return t * t * t * (t * (t * 6 - 15) + 10); };
var V = function (x, y, z) { return new T.Vector3(x, y, z); };
window.SOUK = window.SOUK || {};
function fail(msg) { body.dataset.view = 'load'; $('#load p').textContent = msg; $('.bar').style.display = 'none'; }

/* ---------- loading ---------- */
var scripts = {};
function load(name) {
  if (scripts[name]) return scripts[name];
  var part = window.SOUK_CONFIG.packed && name.match(/^(a\d\w*_\d+|w\w+?)_(lm|leaf)$/);      // in the packed folder these are inside the home's own file
  if (part) return scripts[name] = load(part[1]).then(function () { var d = window.SOUK[name]; delete window.SOUK[name]; if (!d) throw new Error(name); return d; });
  return scripts[name] = new Promise(function (ok, no) {
    if (window.SOUK[name]) return ok(window.SOUK[name]);
    var s = document.createElement('script'); s.src = 'data/' + name + '.js'; s.onload = function () { var d = window.SOUK[name]; delete window.SOUK[name]; s.remove(); d ? ok(d) : no(new Error(name)); };
    s.onerror = function () { delete scripts[name]; no(new Error('Could not load ' + name)); }; document.head.appendChild(s);
  });
}
/* files made by ship.py: two printable signs carry 13 bits, so they are a tenth smaller than base64. '~', how many bytes to drop at the end, then the signs */
var SIGN = (function () { var t = new Uint8Array(128), n = 0; for (var c = 33; c < 127; c++) if (c !== 34 && c !== 92 && c !== 60) t[c] = n++; return t; })();
function dense(s) { var n = s.length, a = new Uint8Array(Math.floor((n - 2) / 2 * 13 / 8)), b = 0, k = 0, j = 0; for (var i = 2; i < n; i += 2) { b |= (SIGN[s.charCodeAt(i)] * 91 + SIGN[s.charCodeAt(i + 1)]) << k; k += 13; while (k > 7) { a[j++] = b & 255; b >>>= 8; k -= 8; } } return a.subarray(0, a.length - s.charCodeAt(1) + 48); }
function text64(a) { var s = ''; for (var i = 0; i < a.length; i += 32766) s += btoa(String.fromCharCode.apply(null, a.subarray(i, i + 32766))); return s; }
function bytes(b64) { if (b64[0] === '~') return dense(b64); var s = atob(b64), n = s.length, a = new Uint8Array(n); for (var i = 0; i < n; i++) a[i] = s.charCodeAt(i); return a; }
async function geo(name) {
  var z = bytes(await load(name)), buf = await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  var hl = new DataView(buf).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hl))), base = 4 + hl; base += (4 - base % 4) % 4;
  head.meshes.forEach(function (m) {
    var g = new T.BufferGeometry(), n = m.n, q = new Uint16Array(buf, base + m.p, n * 3), p = new Float32Array(n * 3);
    for (var i = 0; i < n * 3; i++) p[i] = m.lo[i % 3] + q[i] / 65535 * m.ex;
    g.setAttribute('position', new T.BufferAttribute(p, 3));
    if (m.nr !== undefined) { var ns = new Int8Array(buf, base + m.nr, n * 3), n4 = new Int8Array(n * 4); for (i = 0; i < n; i++) { n4[i * 4] = ns[i * 3]; n4[i * 4 + 1] = ns[i * 3 + 1]; n4[i * 4 + 2] = ns[i * 3 + 2]; }
    g.setAttribute('normal', new T.BufferAttribute(n4, 4, true)); }
    if (m.u !== undefined) g.setAttribute('uv', new T.BufferAttribute(new Float32Array(buf, base + m.u, n * 2), 2));
    if (m.l !== undefined) g.setAttribute('uv1', new T.BufferAttribute(new Uint16Array(buf, base + m.l, n * 2), 2, true));
    if (m.c !== undefined) { var cs = new Uint8Array(buf, base + m.c, n * 3), c = new Float32Array(n * 3); for (i = 0; i < n * 3; i++) c[i] = Math.pow(cs[i] / 255, 2.2); g.setAttribute('color', new T.BufferAttribute(c, 3)); }
    g.setIndex(new T.BufferAttribute(m.i32 ? new Uint32Array(buf, base + m.i, m.ni) : new Uint16Array(buf, base + m.i, m.ni), 1)); m.g = g;
  });
  return head;
}
function image(b64, type) { return new Promise(function (ok, no) { var im = new Image(); im.onload = function () { ok(im); }; im.onerror = function () { no(new Error('image')); }; im.src = 'data:' + type + ';base64,' + (b64[0] === '~' ? text64(dense(b64)) : b64); }); }
function shrink(im, max) { var m = Math.max(im.width, im.height); if (m <= max) return im; var c = document.createElement('canvas'); c.width = im.width * max / m; c.height = im.height * max / m; c.getContext('2d').drawImage(im, 0, 0, c.width, c.height); return c; }
async function lightmap(name) {
  var t = new T.Texture(shrink(await image(await load(name + '_lm'), 'image/webp'), Math.min(MAXTEX, PHONE ? 2048 : 4096)));
  t.colorSpace = T.SRGBColorSpace; t.channel = 1; t.generateMipmaps = false; t.minFilter = T.LinearFilter; t.needsUpdate = true; return t;
}

/* ---------- renderer ---------- */
var canvas = $('#gl'), R, scene = new T.Scene(), cam = new T.PerspectiveCamera(45, 1, .6, 15000), MAXTEX = 4096, composer, bloom, DPR = Math.min(devicePixelRatio || 1, PHONE ? 1.75 : 2);
try { R = new T.WebGLRenderer({ canvas: canvas, antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: !!opt('shot') }); } catch (e) { fail('This device cannot show 3D graphics. Please try another browser.'); return; }
MAXTEX = R.capabilities.maxTextureSize; R.toneMapping = T.AgXToneMapping; R.toneMappingExposure = .84; R.info.autoReset = true;
var WARM = new T.Color('#0a201d'), HAZE = new T.Color(.36, .30, .325);
R.localClippingEnabled = true; var CUT = new T.Plane(V(0, -1, 0), 1000), CUTSITE = new T.Plane(V(0, -1, 0), 1000), CUTUP = new T.Plane(V(0, 1, 0), -1000);      // everything of the tower above this height is hidden when a floor is open
scene.background = WARM; scene.fog = new T.Fog(HAZE, 300, 9600);

/* ---------- materials ---------- */
var TEX = {}, exterior = [], envSky;
async function textures() {
  var d = await load('tex'), max = R.capabilities.getMaxAnisotropy();
  await Promise.all(Object.keys(d).map(async function (k) { var t = new T.Texture(await image(d[k].d, d[k].jpg ? 'image/jpeg' : 'image/webp')); t.colorSpace = T.SRGBColorSpace; if (k !== 'sky') { t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(1 / d[k].s[0], 1 / d[k].s[1]); t.anisotropy = Math.min(8, max); } t.needsUpdate = true; TEX[k] = t; }));
}
/* name: [colour, roughness, metalness, texture, reflection] */
var MATS = {
  wall: ['#e6e0d6', .95, 0], accent: ['#b7a48c', .9, 0], ceil: ['#efe9df', .95, 0], ceil2: ['#efe9df', .95, 0], floor: ['#b59a7c', .42, 0, 'oak'], deck: ['#80604a', .7, 0, 'deck'], tile: ['#cfc7ba', .22, 0, 'tile'], tiled: ['#a89d8e', .28, 0, 'tile'],
  walnut: ['#735540', .48, 0, 'wood'], walnutd: ['#46352a', .5, 0, 'wood'], wood_c: ['#b0906e', .6, 0, 'wood'], panel: ['#cdbfae', .5, 0], plaster: ['#ddd3c5', .9, 0], cream: ['#d8cdbd', .4, 0], marble: ['#e6dfd6', .14, 0, 'marble'], boucle: ['#d9cfc0', 1, 0, 'boucle'], linen: ['#e9e3d8', 1, 0, 'cloth'], taupe: ['#8d7a68', 1, 0, 'cloth'],
  olive: ['#6b6a48', 1, 0, 'cloth'], green: ['#1f4438', .75, 0, 'cloth'], rust: ['#a3522b', 1, 0, 'cloth'], grey: ['#77706a', 1, 0, 'cloth'], charcoal: ['#34322f', .85, 0], sand: ['#bfae93', 1, 0, 'cloth'], rug: ['#cbbfae', 1, 0, 'rug'], rugc: ['#cbbfae', 1, 0, 'rug'], canvas: ['#e8dfd0', 1, 0, 'cloth'], curtain: ['#efe8dc', 1, 0, 'cloth'],
  blackm: ['#1b1a19', .45, .2], blackm_c: ['#1b1a19', .45, .2], brass: ['#d9a75e', .26, 1], brass_c: ['#d9a75e', .26, 1], chrome: ['#dddddd', .1, 1], steel: ['#8f9091', .34, .65], tv: ['#0c0c0d', .12, 0], sinkd: ['#4c4c4c', .35, .5], mirror: ['#e4e8e7', .02, 1], ceramic: ['#efece6', .25, 0], white: ['#ece7de', .55, 0], rattan: ['#a87b4e', .8, 0, 'cloth'], soil: ['#2f241b', 1, 0],
  tw_white: ['#ebe7df', .62, 0], white2: ['#d9d4ca', .7, 0], dark: ['#2f2d2c', .5, 0], dark2: ['#46423f', .6, 0], slab: ['#3a3735', .55, 0], soffit: ['#a5835f', .7, 0, 'wood'], roofl: ['#c9c0b2', .9, 0, 'paving'], grass: ['#5b7038', 1, 0, 'grass'], paving: ['#b3a491', .75, 0, 'paving'], brick: ['#9a6650', .85, 0, 'brick'], road: ['#4a4a4c', .9, 0, 'road'], kerb: ['#b9b4aa', .9, 0], line: ['#e6e2d6', .9, 0],
  bark: ['#5a4636', .9, 0], epoxy: ['#a3a39e', .32, 0], bay1: ['#3c6f60', .4, 0], bay2: ['#9a6a45', .4, 0], rust_c: ['#a3522b', .5, 0], sky1: ['#7fa7ad', .7, 0], sun1: ['#d9a441', .7, 0], rock: ['#8f8678', 1, 0], screen: ['#22282a', .2, 0], car1: ['#16181b', .18, .4], car2: ['#c9c9c6', .2, .3], car3: ['#5b1f1d', .2, .3], carg: ['#0b0e11', .06, .2]
};
var GLOW = { cove: ['#ffd9ae', 3.2], cove_c: ['#ffd9ae', 3.0], spot: ['#ffe6c4', 4.5], lampglow: ['#ffcf96', 3.4], lampglow_c: ['#ffcf96', 3.4], ringglow: ['#ffe0b8', 3.2], ringglow_c: ['#ffe0b8', 3.2], sign: ['#ffeed8', 3], lamp: ['#ffd9a6', 5], head: ['#fff1d2', 4.5], tail: ['#ff3a22', 2.6] };
var CEIL = /^(ceil2?|spot|.*_c)$/;
var LEAF = { leaf: '#4f7034', leaf2: '#64803a', leafp: '#b06f98', leafstem: '#5a6236', bark: '#5a4636' };
/* baked light replaces all diffuse lighting; reflections are dimmed where the bake is dark */
function baked(sh, metal) {
  var c = T.ShaderChunk.lights_fragment_maps.replace(/irradiance \+= getIBLIrradiance\( geometryNormal \);/, '').replace(/iblIrradiance \+= getIBLIrradiance\( geometryNormal \);/, '');
  if (!metal) c = c.replace('radiance += iblRadiance;', '#ifdef USE_LIGHTMAP\n iblRadiance *= clamp( dot( lightMapIrradiance, vec3( .28 ) ), .06, 1. );\n#endif\n radiance += iblRadiance;');
  sh.fragmentShader = sh.fragmentShader.replace('#include <lights_fragment_maps>', c);
}
function surface(name, lm, scale, out) {
  var d = MATS[(out && name === 'white') ? 'tw_white' : name] || ['#ff00ff', .8, 0], col = new T.Color(d[0]);
  if (d[3]) col.multiplyScalar(1 / .62);
  var m = new T.MeshStandardMaterial({ color: col, roughness: d[1], metalness: d[2], map: d[3] ? TEX[d[3]] : null, lightMap: lm, lightMapIntensity: Math.PI * scale, side: T.DoubleSide, dithering: true });
  if (out) { m.envMap = envSky; m.envMapIntensity = .7; }
  m.onBeforeCompile = function (s) { baked(s, d[2] > .6); }; m.customProgramCacheKey = function () { return 'b' + (d[2] > .6); }; return m;
}
/* windows of the tower: a small room is ray-traced behind every pane, so each looks lit and lived in */
var windows = {
  uniforms: { sky: { value: null }, uDim: { value: 1 } },
  vertexShader: '#include <clipping_planes_pars_vertex>\nvarying vec3 P; varying vec3 N; void main(){ vec4 w = modelMatrix*vec4(position,1.); P = w.xyz; N = normal; vec4 mvPosition = viewMatrix*w; gl_Position = projectionMatrix*mvPosition;\n#include <clipping_planes_vertex>\n}',
  fragmentShader: [
    'uniform sampler2D sky; varying vec3 P; varying vec3 N;\n#include <clipping_planes_pars_fragment>',
    'float h(vec2 p){ p = fract(p*vec2(.1031,.1030)); p += dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x); }',
    'vec3 env(vec3 d){ float u = atan(d.z,d.x)/6.28318+.5; float v = asin(clamp(d.y,-.2,1.))/3.14159+.5; vec3 s = textureLod(sky,vec2(u, 1.-(1.-v)*2048./1170.),0.).rgb; return s/(1.-.18*s)*(d.y<0.?.45:1.); }',
    'void main(){\n#include <clipping_planes_fragment>',
    '  vec3 n = normalize(N); vec3 rd = normalize(P-cameraPosition); if (dot(rd,n) > 0.) n = -n;',
    '  vec3 ax = n;',
    '#ifdef CURVED\n  ax = normalize(vec3(P.x < 30. ? -1. : 1., 0., 1.));\n#endif',
    '  ax = normalize(vec3(ax.x,0.,ax.z)+vec3(1e-5)); vec3 t = vec3(ax.z,0.,-ax.x);',
    '  float shop = 0.; vec3 S = vec3(3.7,3.5,4.6); float y0 = 11.4;',
    '#ifdef SHOP\n  shop = 1.; S = vec3(5.4,7.9,7.); y0 = 0.; if (P.y > 8.) { S.y = 3.2; y0 = 8.2; }\n#endif',
    '  vec3 d = vec3(dot(rd,t), rd.y, max(.05,-dot(rd,ax))); vec2 o = vec2(dot(P,t)+400., P.y-y0); vec2 c = floor(o/S.xy); vec2 f = (o/S.xy-c)*S.xy;',
    '  float k1 = h(c+ax.xz*7.), k2 = h(c.yx+3.7+ax.zx*5.), k3 = h(c*1.7+11.);',
    '  vec3 q = vec3((d.x>0.?S.x-f.x:-f.x)/d.x, (d.y>0.?S.y-f.y:-f.y)/d.y, S.z/d.z); float m = min(q.x,min(q.y,q.z)); vec3 p = vec3(f,0.)+d*m; vec3 u = p/S;',
    '  vec3 col; float fall = mix(1.,.55,u.z);',
    '  if (m == q.y) { col = d.y > 0. ? vec3(.95,.80,.60) : vec3(.36,.25,.16); if (d.y > 0.) { vec2 g = fract(p.xz/vec2(1.23,1.5))-.5; col += vec3(5.,3.8,2.4)*smoothstep(.09,.05,length(g*vec2(1.23,1.5))); } }',
    '  else if (m == q.x) col = mix(vec3(.62,.48,.34),vec3(.50,.36,.25),k2);',
    '  else { col = mix(vec3(.80,.64,.46),vec3(.52,.36,.24),k3); vec2 a = abs(u.xy-vec2(.5,.55)); if (shop < .5) { if (a.x < .16+.1*k1 && a.y < .15) col = mix(vec3(.16,.23,.20),vec3(.75,.42,.22),k2); }',
    '         else { vec2 g = fract(vec2(p.x/.9,p.y/.62)); col = mix(vec3(1.05,.78,.50),vec3(.40,.24,.14)+.55*vec3(h(floor(vec2(p.x/.22,p.y/.62))+c),h(floor(vec2(p.x/.22,p.y/.62))+c+9.),.25), step(g.y,.68)*step(p.y,mix(2.9,6.6,step(.5,k1)))); col *= .7+.5*step(.05,g.x); } }',
    '  if (shop < .5 && m != q.y) { float fur = step(p.y,.78+.25*k1)*step(.12,u.z); col = mix(col, mix(vec3(.12,.17,.14),vec3(.62,.52,.42),k3), fur*.85); }',
    '  if (shop > .5) { float s2 = (3.95-f.y)/d.y; if (S.y > 5. && s2 > 0. && s2 < m) { float z = s2*d.z; if (z > 2.2) { col = d.y > 0. ? vec3(1.,.82,.58) : vec3(.42,.32,.24); } } }',
    '  float on = shop > .5 ? 2.6 : (k1 < .20 ? .12 : mix(1.3,3.0,k2)); vec3 tint = mix(vec3(1.,.64,.32),vec3(1.,.78,.52),k3); col *= tint*on*fall*1.25;',
    '  if (shop < .5) { float w = .35+1.1*k3*step(.45,k1); float e = min(f.x,S.x-f.x); if (e < w) { float pl = .72+.28*sin(f.x*34.); col = mix(col, vec3(.95,.74,.50)*pl*(on*.62+.04), .88); } }',
    '  vec3 r = reflect(rd,n); float fr = .05+.95*pow(1.-clamp(dot(-rd,n),0.,1.),5.); col = mix(col*.92+vec3(.012,.018,.02), env(r), clamp(fr*.9+.03,0.,1.));',
    '  gl_FragColor = vec4(col,1.);',
    '  #include <tonemapping_fragment>\n  #include <colorspace_fragment>',
    '}'].join('\n')
};
function glassy(op) { var m = new T.MeshStandardMaterial({ color: '#cfe0db', roughness: .04, metalness: 0, transparent: true, opacity: op, depthWrite: false, side: T.DoubleSide, envMapIntensity: 1.6 }); return m; }
function material(name, ctx) {
  if (GLOW[name]) return new T.MeshBasicMaterial({ color: new T.Color(GLOW[name][0]).multiplyScalar(GLOW[name][1]), side: T.DoubleSide });
  if (name === 'cap' || name === 'cap2') return new T.MeshBasicMaterial({ color: '#16302b' });
  if (/^(win|podwin)c?$/.test(name)) { var u = { sky: { value: TEX.sky } }, df = {}; if (/^pod/.test(name)) df.SHOP = 1; if (/c$/.test(name)) df.CURVED = 1; return new T.ShaderMaterial({ uniforms: u, defines: df, vertexShader: windows.vertexShader, fragmentShader: windows.fragmentShader, side: T.DoubleSide, clipping: true }); }
  if (/^glass/.test(name)) { var g = glassy(name === 'glasst' ? .10 : .13); if (ctx.out) g.envMap = envSky; return g; }
  if (LEAF[name]) return new T.MeshBasicMaterial({ color: new T.Color(LEAF[name]).multiplyScalar(ctx.vs), vertexColors: true, side: T.DoubleSide });
  if (name === 'water' || name === 'pool') { var w = new T.MeshStandardMaterial({ color: name === 'pool' ? '#3d8f98' : '#142c29', roughness: .07, metalness: 0, lightMap: ctx.lm, lightMapIntensity: Math.PI * ctx.scale, envMap: envSky, envMapIntensity: 1.5 }); w.onBeforeCompile = function (s) { baked(s, true); s.uniforms.time = CLOCK; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 wP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nwP = position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 wP; uniform float time;').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nvec3 rp = vec3(sin(wP.x*2.3+time*.9+sin(wP.z*1.7))+.6*sin(wP.x*5.1-wP.z*3.2+time*1.4),0.,sin(wP.z*2.9-time*.8+sin(wP.x*2.1))+.6*sin(wP.z*6.3+wP.x*2.2-time*1.2))*.022; normal = normalize(normal+(viewMatrix*vec4(rp,0.)).xyz);'); }; w.customProgramCacheKey = function () { return 'water'; }; return w; }
  return surface(name, ctx.lm, ctx.scale, ctx.out);
}
var CLOCK = { value: 0 };
function build(head, ctx, group) { head.meshes.forEach(function (m) { var o = new T.Mesh(m.g, material(m.mat, ctx)); o.name = m.mat; o.matrixAutoUpdate = false; if (ctx.cut) { o.material.clippingPlanes = ctx.cut; o.material.clipIntersection = true; } o.z = m.z; if (/^glass/.test(m.mat)) o.renderOrder = 5; else if (ctx.out) o.renderOrder = -20; group.add(o); }); return group; }
function cityMat(name, vs) {
  if (name === 'cbld') return new T.MeshBasicMaterial({ color: new T.Color(vs * 1.45, vs * 1.45, vs * 1.45), map: TEX.city, vertexColors: true });
  if (name === 'landfar') return farLand(vs);
  if (LAND[name]) return new T.MeshBasicMaterial({ color: new T.Color(vs, vs, vs), map: LAND[name], vertexColors: true, side: T.DoubleSide });
  return new T.MeshBasicMaterial({ color: new T.Color(vs, vs, vs), vertexColors: true, side: T.DoubleSide });
}
var LAND = {}, SITE;
function farLand(vs) {       // the real land as far as the hills: satellite colours, and the lake mirroring the evening sky
  var m = new T.MeshBasicMaterial({ color: new T.Color(vs, vs, vs), map: LAND.landfar, vertexColors: true, side: T.DoubleSide }), a = SITE.m, b = SITE.box;
  m.onBeforeCompile = function (p) {
    Object.assign(p.uniforms, { lake: { value: LAND.lake }, sky: { value: TEX.sky }, box0: { value: new T.Vector2(b[0], b[1]) }, box1: { value: new T.Vector2(b[2] - b[0], b[3] - b[1]) }, org: { value: new T.Vector2(SITE.o[0], SITE.o[1]) }, rowE: { value: new T.Vector2(a[0][0], a[0][1]) }, rowN: { value: new T.Vector2(a[1][0], a[1][1]) } });
    p.vertexShader = p.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = (modelMatrix*vec4(position,1.)).xyz;');
    p.fragmentShader = p.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; uniform sampler2D lake, sky; uniform vec2 box0, box1, org, rowE, rowN;\nfloat h2(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }\nfloat wetA = 0.;\nfloat vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }')
      .replace('#include <color_fragment>', '#include <color_fragment>\n{ vec3 ray = vW-cameraPosition; float far = length(ray); vec2 g = vec2(vW.x,-vW.z), q = g-org, en = vec2(dot(rowE,q),dot(rowN,q)), l = (en-box0)/box1;\n float grain = vn(g*.9)*.5+vn(g*.23)*.5-.5; diffuseColor.rgb *= 1.+grain*.55*(1.-smoothstep(120.,1500.,far));\n if (all(greaterThan(l,vec2(0.))) && all(lessThan(l,vec2(1.)))) { float wet = smoothstep(.38,.62,texture2D(lake,l).r); wetA = wet; vec3 d = ray/far; float rip = vn(vec2(g.x*.012,g.y*.05))*.6+vn(g*.11)*.4; vec3 up = normalize(vec3(d.x,abs(d.y)+.12+.16*rip,d.z)); vec3 s = textureLod(sky,vec2(atan(up.z,up.x)/6.28318530718+.5,max(.002,1.-(.5-asin(up.y)/3.14159265359)*2048./1170.)),0.).rgb; s = s/(1.-.18*s); vec3 deep = vec3(.020,.150,.190); diffuseColor.rgb = mix(diffuseColor.rgb, mix(deep,s,mix(.22,.40,smoothstep(.35,.02,abs(d.y)))), wet); } }')
      .replace('#include <fog_fragment>', 'float ff = smoothstep(fogNear,fogFar,vFogDepth)*(1.-.65*wetA); gl_FragColor.rgb = mix(gl_FragColor.rgb,fogColor,ff);');
  };
  return m;
}
async function picture(b64, max) { var t = new T.Texture(shrink(await image(b64, 'image/webp'), Math.min(MAXTEX, max))); t.colorSpace = T.SRGBColorSpace; t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy()); t.needsUpdate = true; return t; }

/* ---------- world ---------- */
var W = { tower: new T.Group(), site: new T.Group(), trees: new T.Group(), city: new T.Group() }, sky, dome, band, homes = {};
Object.keys(W).forEach(function (k) { scene.add(W[k]); });
function makeSky() {
  var mat = new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, depthTest: false, uniforms: { sky: { value: TEX.sky } }, vertexShader: 'varying vec3 D; void main(){ D = position; vec4 p = projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position = p; }',
    fragmentShader: 'uniform sampler2D sky; varying vec3 D; void main(){ vec3 d = normalize(D); float u = atan(d.z,d.x)/6.28318530718+.5; float v = asin(d.y)/3.14159265359+.5; vec3 s = textureLod(sky,vec2(u, max(.002, 1.-(1.-v)*2048./1170.)),0.).rgb; s = s/(1.-.18*s); s = mix(s, vec3(.36,.30,.325), smoothstep(.0,-.02,d.y)); gl_FragColor = vec4(s,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  sky = new T.Mesh(new T.SphereGeometry(1000, 48, 32), mat); sky.frustumCulled = false; sky.renderOrder = -50; scene.add(sky);
  var s = new T.Scene(), c = sky.clone(); s.add(c); var pm = new T.PMREMGenerator(R); envSky = pm.fromScene(s, .004, .1, 5000).texture; pm.dispose();
  /* emerald backdrop that closes in behind the floor plan */
  dome = new T.Mesh(new T.SphereGeometry(1, 32, 24), new T.ShaderMaterial({ side: T.BackSide, depthTest: false, depthWrite: false, blending: T.CustomBlending, uniforms: { a: { value: 0 } }, vertexShader: 'varying vec3 D; void main(){ D = position; gl_Position = projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position*10.,1.); }', fragmentShader: 'uniform float a; varying vec3 D; void main(){ float g = smoothstep(-1.,.4,normalize(D).y); gl_FragColor = vec4(mix(vec3(.0042,.0165,.0142),vec3(.012,.040,.034),g),a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' }));
  dome.frustumCulled = false; dome.renderOrder = -5; dome.visible = false; scene.add(dome);
}
function makeBand() {      // the gold outline that follows the pointer over the tower
  var pts = [[8, 2.6], [18.6, 2.6], [18.6, -1.7], [46, -1.7], [48.2, -5], [53, -6.4], [57.8, -5], [61, -1.6], [66.4, 42.4], [37, 42.5], [17.2, 40], [.4, 15.6], [-1.6, 10], [.9, 4.9]], n = pts.length, p = [], a = [], ix = [], e = [];
  pts.forEach(function (q, i) { var r = pts[(i + 1) % n], b = p.length / 3; [[q, 0], [r, 0], [r, 1], [q, 1]].forEach(function (s) { p.push(s[0][0], s[1], -s[0][1]); a.push(s[1]); }); ix.push(b, b + 1, b + 2, b, b + 2, b + 3); [0, 1].forEach(function (y) { e.push(q[0], y, -q[1], r[0], y, -r[1]); }); });
  var g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('h', new T.Float32BufferAttribute(a, 1)); g.setIndex(ix);
  var m = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: { a: { value: 0 } }, vertexShader: 'attribute float h; varying float H; void main(){ H = h; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'uniform float a; varying float H; void main(){ float e = pow(abs(H*2.-1.),6.); gl_FragColor = vec4(vec3(1.,.74,.40)*1.5, a*(.24+.50*e)); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  band = new T.Group(); band.add(new T.Mesh(g, m)); var lg = new T.BufferGeometry(); lg.setAttribute('position', new T.Float32BufferAttribute(e, 3)); var lm = new T.LineBasicMaterial({ color: '#ffd9a0', transparent: true, opacity: 0 }); band.add(new T.LineSegments(lg, lm)); band.a = m.uniforms.a; band.l = lm; band.want = 0; band.visible = false; band.renderOrder = 6; scene.add(band);
}
async function world(tick) {
  await textures(); tick(); makeSky(); makeBand();
  await Promise.all([
    Promise.all([geo('tower'), lightmap('tower')]).then(function (r) { build(r[0], { out: 1, cut: [CUT, CUTUP], lm: r[1], scale: r[0].meta.scale }, W.tower); grove('tower', 'bark'); grove('tower', 'dark2'); var b = new T.Mesh(raise([[3745, 488, 4375, 488, 4375, 500, 3745, 500], [4], [0, 1, 2, 0, 2, 3]], '#0c2a26', '#0c2a26', 5.56, 7.2), new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide, clippingPlanes: [CUT, CUTUP], clipIntersection: true })); b.renderOrder = -19; W.tower.add(b); tick(); }),
    Promise.all([geo('site'), lightmap('site')]).then(function (r) { build(r[0], { out: 1, cut: [CUTSITE], lm: r[1], scale: r[0].meta.scale }, W.site); tick(); }),
    geo('trees').then(function (r) { build(r, { out: 1, cut: [CUT, CUTUP], vs: r.meta.vs }, W.trees); grove('trees'); tick(); }),
    Promise.all([geo('city'), load('land').then(async function (d) { LAND.land = await picture(d.near, PHONE ? 2048 : 4096); LAND.landfar = await picture(d.far, PHONE ? 2048 : 4096); LAND.lake = await picture(d.lake, 2048); SITE = d; $('#pins').innerHTML = ['dam', 'airport'].map(function (k) { return '<div><b>' + SIGHTS[k][1] + '</b><span>' + d.km[k] + ' km away</span></div>'; }).join(''); })]).then(function (q) { var r = q[0]; r.meshes.forEach(function (m) { var o = new T.Mesh(m.g, cityMat(m.mat, r.meta.vs)); o.renderOrder = -30; o.matrixAutoUpdate = false; W.city.add(o); }); tick(); })
  ]);
}
var OX = { bed2: 25.0, bed1: 25.6, studio: 34.6 };     // where along the garden front each home sits
function home(id) {
  if (homes[id]) return homes[id];
  return homes[id] = Promise.all([geo(id), lightmap(id), geo(id + '_leaf')]).then(function (r) {
    var g = new T.Group(), m = r[0].meta; build(r[0], { lm: r[1], scale: m.scale }, g); build(r[2], { vs: r[2].meta.vs }, g);
    var h = { id: id, g: g, m: m, ceil: g.children.filter(function (o) { return CEIL.test(o.name); }), rooms: m.rooms, env: {} }; m.rooms.forEach(function (q) { h[q.id] = q; }); h.floor = bytes(m.walk.b); h.real = !!m.pos; h.hall = /^w/.test(id); g.visible = false;
    [id, id + '_lm', id + '_leaf'].forEach(function (n) { delete scripts[n]; });      // the packed files are no longer needed
    if (h.hall) { g.children.forEach(function (o) { o.material.polygonOffset = true; o.material.polygonOffsetFactor = 1.5; o.material.polygonOffsetUnits = 4; }); plates(h); } scene.add(g); return h;
  }).catch(function (e) { delete homes[id]; throw e; });
}
/* every floor and every apartment has its own light picture, so only the last few stay in memory */
var RECENT = [];
function wipe(h) { Object.keys(h.env).forEach(function (k) { var e = h.env[k]; if (e.rt && scene.environment !== e) e.rt.dispose(); }); h.env = {}; }
/* the two trees and plain escalators of the outside model's atrium stand on its ground slab, which the shopping floors cut away: kept apart so that they never hang in the air */
var GROVE = new T.Group();
function grove(group, name) {
  W[group].children.slice().forEach(function (o) {
    if (name && o.name !== name) return; var g = o.geometry, p = g.attributes.position, I = g.index.array, a = [], b = [];
    for (var i = 0; i < I.length; i += 3) { var x = p.getX(I[i]), y = p.getY(I[i]), z = p.getZ(I[i]); (x > 30.3 && x < 43.9 && z > -25.3 && z < -18.7 && y > (name === 'dark2' ? -.6 : .3) && y < (name === 'dark2' ? 8.4 : 7) ? b : a).push(I[i], I[i + 1], I[i + 2]); }
    if (!b.length) return; var n = new T.BufferGeometry(); for (var k in g.attributes) n.setAttribute(k, g.attributes[k]); n.setIndex(b); g.setIndex(a);
    var m = new T.Mesh(n, o.material); m.name = o.name; m.matrixAutoUpdate = false; m.renderOrder = o.renderOrder; GROVE.add(m);
  });
  W.tower.add(GROVE);
}
function trim(h) {
  if (!h.real) return; RECENT = RECENT.filter(function (o) { return o !== h; }); RECENT.unshift(h); var rooms = PHONE ? 2 : 6, halls = PHONE ? 1 : 2;
  RECENT = RECENT.filter(function (o) {
    if ((o.hall ? halls-- : rooms--) > 0 || o === S.home || o === STOREY || F && F.big === o) return true;
    delete homes[o.id]; scene.remove(o.g); wipe(o); o.g.traverse(function (m) { if (!m.geometry) return; m.geometry.dispose(); [m.material, m.mat].forEach(function (q) { if (!q) return; if (q.lightMap) q.lightMap.dispose(); if (/plate/.test(m.name) && q.map) q.map.dispose(); q.dispose(); }); }); return false;
  });
}
/* homes built from the sheets stand at their own place and angle; everything about them is kept in their own axes */
function out(h, x, y, z) { return h.g.localToWorld(V(x, y, z)); }
function loc(h, p) { var v = h.g.worldToLocal(p.clone()); return [v.x, v.z]; }
function without(h, n) {        // the storey without one apartment, because its detailed version stands there
  h.g.children.forEach(function (o) { var m = o.mat || (o.mat = o.material), k = n && o.z && o.z.filter(function (q) { return q[0] === n; })[0]; if (!k) { o.material = m; return; }
    o.geometry.clearGroups(); o.geometry.addGroup(0, k[1], 0); o.geometry.addGroup(k[1] + k[2], Infinity, 0); o.material = [m]; });
}
function quad(w, h) { var g = new T.BufferGeometry(); w /= 2; h /= 2; g.setAttribute('position', new T.Float32BufferAttribute([-w, -h, 0, w, -h, 0, w, h, 0, -w, h, 0], 3)); g.setAttribute('uv', new T.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; }
function plates(h) {            // number and live status beside every front door
  h.plates = h.m.doors.map(function (d) { var c = document.createElement('canvas'); c.width = d.shop ? 256 : 176; c.height = d.shop ? 140 : 224; var t = new T.Texture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; var o = new T.Mesh(d.shop ? quad(.62, .34) : quad(.22, .28), new T.MeshBasicMaterial({ map: t })); o.name = 'plate'; o.position.set(d.plate[0] + d.out[0] * .004, d.plate[1], d.plate[2] + d.out[1] * .004); o.rotation.y = Math.atan2(d.out[0], d.out[1]); o.door = d; h.g.add(o); return o; });
}
function paintPlates(h, f) {
  h.plates.forEach(function (o) { var l = window.SOUK_LIVE ? SOUK_LIVE.get(f.id, o.door.n) : null, c = o.material.map.image, x = c.getContext('2d'); if (o.door.shop) { shopSign(x, o.door.n, l); o.material.map.needsUpdate = true; return; } x.fillStyle = '#10312c'; x.fillRect(0, 0, 176, 224); x.textAlign = 'center'; x.fillStyle = '#f6f1e7'; x.font = '600 104px "Cormorant Garamond",Georgia,serif'; x.fillText(o.door.n, 88, 112);
    if (l) { x.fillStyle = STATE[l.st][1]; x.fillRect(0, 150, 176, 74); x.fillStyle = '#fff'; x.font = '700 27px "Nunito Sans",system-ui,sans-serif'; x.fillText(STATE[l.st][0], 88, 197); } o.material.map.needsUpdate = true; });
}
function shopSign(x, n, l) {
  x.fillStyle = '#10312c'; x.fillRect(0, 0, 256, 140); x.textAlign = 'center'; x.fillStyle = '#f6f1e7'; x.font = '600 62px "Cormorant Garamond",Georgia,serif'; x.fillText('Shop ' + n, 128, l ? 66 : 90);
  if (l) { x.fillStyle = STATE[l.st][1]; x.fillRect(0, 92, 256, 48); x.fillStyle = '#fff'; x.font = '700 28px "Nunito Sans",system-ui,sans-serif'; x.fillText(STATE[l.st][0], 128, 126); }
}
function roomEnv(h, id) {        // what glossy surfaces reflect, captured once from the middle of each room
  if (h.id === 'wr') return envSky;      // in the open air the sky itself; a capture there would hold the sun, too bright for it
  if (!h.env[id]) {
    var q = h[id], t = new T.WebGLCubeRenderTarget(256, { type: T.HalfFloatType }), c = new T.CubeCamera(.05, 3000, t), was = { t: W.tower.visible, c: h.ceil[0].visible, d: dome.visible, g: h.g.visible, e: scene.environment };
    h.g.visible = true; W.tower.visible = h.real; if (h.real) shell(h, true); dome.visible = false; band.visible = false; h.ceil.forEach(function (o) { o.visible = true; }); scene.environment = envSky;
    c.position.set(mix(q.cam[0], q.look[0], .45), 1.35, mix(q.cam[2], q.look[2], .45)).applyMatrix4(h.g.matrixWorld); scene.add(c); c.update(R, scene); scene.remove(c);
    var pm = new T.PMREMGenerator(R); var rt = pm.fromCubemap(t.texture); h.env[id] = rt.texture; h.env[id].rt = rt; pm.dispose(); t.dispose();
    W.tower.visible = was.t; dome.visible = was.d; h.g.visible = was.g; scene.environment = was.e; h.ceil.forEach(function (o) { o.visible = was.c; });
  }
  return h.env[id];
}

/* ---------- camera ---------- */
var S = { view: 'load', floor: null, home: null, room: null, busy: false }, orbit = { th: .62, ph: 1.40, r: 92, t: V(31, 17, -10), vth: 0, vph: 0 }, look = { yaw: 0, pitch: 0, vy: 0, vp: 0 }, fly = null, keys = {}, idle = 0, touched = false;
var narrow = function () { return innerWidth / innerHeight < .9; }, small = function () { return innerWidth <= 820; };
function orbitPos(o) { return V(o.t.x + o.r * Math.sin(o.ph) * Math.sin(o.th), o.t.y + o.r * Math.cos(o.ph), o.t.z + o.r * Math.sin(o.ph) * Math.cos(o.th)); }
function lookQuat(from, to) { return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().lookAt(from, to, V(0, 1, 0))); }
function dirQuat(yaw, pitch) { return new T.Quaternion().setFromEuler(new T.Euler(pitch, yaw, 0, 'YXZ')); }
function yawTo(a, b) { return Math.atan2(-(b.x - a.x), -(b.z - a.z)); }
function setLook(q) { var e = new T.Euler().setFromQuaternion(q, 'YXZ'); look.yaw = e.y; look.pitch = e.x; look.vy = look.vp = 0; }
/* fly along a curve. o: points, q (final rotation), fov, time, along = face the direction of travel, at = [[t, fn]] */
function flight(o) {
  if (fly && fly.done) { var d0 = fly.done; fly = null; d0(false); }
  return new Promise(function (done) {
    var P = [cam.position.clone()].concat(o.points).filter(function (p, i, a) { return !i || p.distanceTo(a[i - 1]) > .02; });
    fly = { c: P.length > 1 ? new T.CatmullRomCurve3(P, false, 'centripetal') : null, p: P[P.length - 1], q0: cam.quaternion.clone(), q1: o.q, f0: cam.fov, f1: o.fov, T: CALM ? .35 : o.time, t: 0, along: o.along && P.length > 1, at: (o.at || []).slice(), done: done, ease: o.ease || smooth, step: o.step, walk: !!o.walk, dy: 0, dp: 0 };
  });
}
function stepFly(dt) {
  var f = fly; f.t = Math.min(1, f.t + dt / f.T); var s = f.ease(f.t);
  while (f.at.length && f.t >= f.at[0][0]) f.at.shift()[1]();
  if (f.c) f.c.getPointAt(clamp(s, 0, 1), cam.position); else cam.position.copy(f.p);
  if (f.along) { var a = f.c.getPointAt(clamp(s - .04, 0, .999)), b = f.c.getPointAt(clamp(s + .10, .001, 1)), w = dirQuat(yawTo(a, b), -.03), q = f.q0.clone().slerp(w, smooth(s / .22)); cam.quaternion.copy(q.slerp(f.q1, smooth((s - .62) / .38))); }
  else cam.quaternion.copy(f.q0).slerp(f.q1, s);
  if (f.dy || f.dp) { var e = new T.Euler().setFromQuaternion(cam.quaternion, 'YXZ'); cam.quaternion.copy(dirQuat(e.y + f.dy, clamp(e.x + f.dp, -1.2, 1.2))); }      // the visitor looks around on the way
  cam.fov = mix(f.f0, f.f1, s); cam.updateProjectionMatrix(); if (f.step) f.step(s);
  if (f.t >= 1) { fly = null; f.done(true); }
}
function fit(fov) { return narrow() ? Math.min(92, 2 * Math.atan(Math.tan(fov * Math.PI / 360) * 1.42) * 180 / Math.PI) : fov; }
function towerFov() { return narrow() ? 58 : 40; }
function towerOrbit() { return narrow() ? { th: .34, ph: 1.44, r: 138, t: V(34, 12, -12), vth: 0, vph: 0 } : { th: .30, ph: 1.445, r: 96, t: V(24, 17, -10), vth: 0, vph: 0 }; }
function frameOn(o, P, fov, box) {       // move and zoom the orbit until all the points fill the box
  var c = new T.PerspectiveCamera(fov, innerWidth / innerHeight, .1, 1000), w = innerWidth, H = innerHeight;
  for (var i = 0; i < 14; i++) {
    c.position.copy(orbitPos(o)); c.lookAt(o.t); c.updateMatrixWorld(true); var b = [1e9, 1e9, -1e9, -1e9]; P.forEach(function (p) { var v = p.clone().project(c), x = (v.x + 1) / 2 * w, y = (1 - v.y) / 2 * H; b[0] = Math.min(b[0], x); b[1] = Math.min(b[1], y); b[2] = Math.max(b[2], x); b[3] = Math.max(b[3], y); });
    o.r *= Math.max((b[2] - b[0]) / (box[2] - box[0]), (b[3] - b[1]) / (box[3] - box[1])); var pp = 2 * o.r * Math.tan(c.fov * Math.PI / 360) / H, R0 = V(1, 0, 0).applyQuaternion(c.quaternion), U = V(0, 1, 0).applyQuaternion(c.quaternion);
    o.t.addScaledVector(R0, ((b[0] + b[2]) - (box[0] + box[2])) / 2 * pp).addScaledVector(U, -((b[1] + b[3]) - (box[1] + box[3])) / 2 * pp);
  }
  return o;
}
function planFov() { return narrow() ? 46 : 36; }
function planOrbit(h, th) {       // fit the whole home into the part of the screen the panel leaves free
  var m = h.m, k = small(), P = [];
  [-.3, m.W + .3].forEach(function (x) { [m.bal + .2, -m.D - .3].forEach(function (z) { [-.2, m.H].forEach(function (y) { P.push(out(h, x, y, z)); }); }); });
  return frameOn({ th: (th || 0) + h.g.rotation.y, ph: k ? .30 : .40, r: 14, t: out(h, m.W / 2, .8, -(m.D - m.bal) / 2), vth: 0, vph: 0 }, P, planFov(), k ? [14, 74, innerWidth - 14, innerHeight * .53] : [Math.max(24, innerWidth * .03), 92, innerWidth - 400, innerHeight - 62]);
}
function floorOrbit(F, flat) {      // the same for a whole floor
  var k = small(), P = [], b = F.fit; [b[0], b[2]].forEach(function (x) { [b[1], b[3]].forEach(function (z) { P.push(V(x - 5, F.y, z - 45.6)); }); });
  return frameOn({ th: flat ? 0 : -.30, ph: flat ? .002 : .78, r: 70, t: V((b[0] + b[2]) / 2 - 5, F.y, (b[1] + b[3]) / 2 - 45.6), vth: 0, vph: 0 }, P, planFov(), k ? [8, 76, innerWidth - 8, innerHeight * .50] : [Math.max(24, innerWidth * .03), 96, innerWidth - 400, innerHeight - 84]);
}

/* ---------- screens ---------- */
function view(v) { S.view = v; if (v !== 'room') { keys = {}; PADS.held = null; } if (v !== 'tower') { body.classList.remove('high'); $('#above').textContent = 'View from above'; } body.dataset.view = v; idle = 0; }
function hint(t) { $('#hint').textContent = t; }
function veil(a, ms) { var e = $('#veil'); e.style.transition = 'opacity ' + ms + 'ms'; e.style.opacity = a; }
function outside(on) { ['tower', 'site', 'trees', 'city'].forEach(function (k) { W[k].visible = on; }); sky.visible = on; }
function ceiling(h, on) { h.ceil.forEach(function (o) { o.visible = on; }); h.g.children.forEach(function (o) { if (/^cap2?$/.test(o.name)) o.visible = !on; }); }
function setDome(a) { dome.material.uniforms.a.value = a; dome.visible = a > 0; outside(a < 1); W.tower.visible = a < 1 && (!S.home || S.home.real); if (S.home && S.home.real) shell(S.home, a < 1); }
var STOREY = null;              // the fully built storey, once loaded
function shell(h, on) {         // inside a real apartment: the rest of its storey around it, and the tower above and below
  var y = h.g.position.y; plaza(/^w([12gm]|lg)$/.test(h.id)); GROVE.visible = !/^w(lg|g|m)$/.test(h.id); CUT.constant = /^w([12gm]|lg)$/.test(h.id) ? -1000 : y - (h.m.unit && /^a8/.test(h.id) ? .32 : .06); /* the pools of the penthouses lie lower than the floor */ /* shop floors bring their own view down the atrium: the plain one of the tower would stand in it */ CUTUP.constant = h.id === 'wlg' ? -.9 : -(y + (h.m.H || 2.85) + .04);      /* the outside model's own ground slab would close the atrium over the lower ground */
  if (!STOREY || h.hall) return; var g = STOREY.g; g.visible = on; if (on) { g.scale.y = 1; g.position.set(0, y, 0); g.updateMatrixWorld(true); without(STOREY, h.m.unit); ceiling(STOREY, true); }
}
/* the plaza of the outside model runs on under the building: cut out where the ground floor looks down into the atrium */
var UNDER = [new T.Plane(V(-1, 0, 0), 14.7), new T.Plane(V(1, 0, 0), -60), new T.Plane(V(0, 0, -1), -38), new T.Plane(V(0, 0, 1), 0)];
function plaza(open) { W.site.children.forEach(function (o) { o.material.clippingPlanes = open ? UNDER : [CUTSITE]; }); W.city.children.forEach(function (o) { o.material.clipIntersection = true; o.material.clippingPlanes = open ? UNDER : null; }); }
function unshell() { plaza(false); GROVE.visible = true; CUTUP.constant = -1000; if (STOREY) { STOREY.g.visible = false; without(STOREY, 0); } }
function storey(f) { return home('w' + f.plan).then(function (h) { return STOREY = h; }); }
function ready(f, n) { return full(f) && ((CFG.inside || {})[f.plan] || []).indexOf(n) >= 0; }
function full(f) { return (CFG.full || []).indexOf(f.plan) >= 0; }
var floorBy = function (id) { return CFG.floors.filter(function (f) { return f.id === id; })[0]; };
function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }

function floorList() {
  $('#floors').innerHTML = CFG.floors.map(function (f) { return '<button data-f="' + f.id + '" aria-label="' + esc(f.name + ', ' + f.title) + '"><span>' + esc(f.title) + '<i></i></span><b>' + f.tag + '</b></button>'; }).join('');
  $('#floors').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) openFloor(b.dataset.f); });
  $('#floors').addEventListener('pointerover', function (e) { var b = e.target.closest('button'); if (b && e.pointerType === 'mouse') hover(floorBy(b.dataset.f)); }); $('#floors').addEventListener('pointerleave', function () { hover(null); });
}
function hover(f, x, y) {
  if (f && (S.view !== 'tower' || body.classList.contains('info'))) f = null;
  if (f !== S.hot) { S.hot = f; document.querySelectorAll('#floors button').forEach(function (b) { b.classList.toggle('on', !!f && b.dataset.f === f.id); }); if (f) { mark(f); $('#tip').innerHTML = '<b>' + esc(f.name) + '</b><span>' + esc(f.title) + '</span>' + stockLine(f); } else band.want = 0; canvas.classList.toggle('pick', !!f); }
  var tip = $('#tip'), on = !!f && x !== undefined; tip.classList.toggle('on', on); if (on) tip.style.transform = 'translate(' + Math.min(x + 18, innerWidth - 270) + 'px,' + Math.max(80, y - 26) + 'px)';
}
function mark(f) { band.position.y = f.y0; band.scale.y = f.y1 - f.y0; band.want = 1; }

function openFloor(id) {
  var f = floorBy(id); if (!f || S.busy) return; hover(null); if (f.plan) return floorView(f);
  if (S.view === 'floor') { closeFloor(); S.floor = null; view('tower'); }
  S.floor = f; body.classList.add('info'); mark(f); touched = true;
  $('#panel').className = ''; $('#panel').innerHTML = '<figure><img src="' + f.img + '" alt=""></figure><p class="fl">' + esc(f.name) + '</p><h2>' + esc(f.title) + '</h2><p>' + esc(f.text) + '</p><div class="row">' + (f.walk && (CFG.full || []).indexOf(f.walk) >= 0 ? '<button class="cta" data-a="roof">Walk the rooftop</button>' : '<a class="cta" target="_blank" rel="noopener" href="' + esc(CFG.bookUrl) + '">Book a visit</a>') + '<button class="ghost" data-a="close">Back to tower</button></div><ul>' + f.list.map(function (l) { return '<li class="t">' + esc(l) + '</li>'; }).join('') + '</ul>'; $('#panel').scrollTop = 0;
  var roof = f.id === 'R', y = (f.y0 + f.y1) / 2, o = towerOrbit(); o.t = V(narrow() ? 32 : 38, roof ? 33 : mix(y, 16, .35), -12); o.r = roof ? 74 : 72; o.ph = roof ? .98 : 1.44; o.th = roof ? .30 : .50; if (narrow()) { o.r *= 1.3; o.t.y -= 14; }
  go(o, towerFov(), 2.2);
}
function go(o, fov, time) { orbit = o; var p = orbitPos(o); return flight({ points: [p], q: lookQuat(p, o.t), fov: fov, time: time }); }
function closeInfo() { if (!body.classList.contains('info')) return; body.classList.remove('info'); band.want = 0; S.floor = null; go(towerOrbit(), towerFov(), 2); }

/* ---------- one whole floor, from the architect's sheet ---------- */
var F = null, LIT = 1.9;       // F: the open floor. LIT lifts the drawing so it stays bright after tone mapping
function ground(d, box, y) {     // flat triangles with the drawing on them
  var n = d[0].length / 2, p = new Float32Array(n * 3), u = new Float32Array(n * 2); for (var i = 0; i < n; i++) { var x = d[0][i * 2] / 100, z = d[0][i * 2 + 1] / 100; p[i * 3] = x; p[i * 3 + 1] = y; p[i * 3 + 2] = z; if (box) { u[i * 2] = (x - box[0]) / (box[2] - box[0]); u[i * 2 + 1] = 1 - (z - box[1]) / (box[3] - box[1]); } }
  var g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); if (box) g.setAttribute('uv', new T.BufferAttribute(u, 2)); g.setIndex(d[2]); return g;
}
function raise(d, side, top, y0, y1) {      // walls: the outlines pulled up, shaded by the evening sun
  var p = [], c = [], ix = [], a = 0, s = new T.Color(side), t = new T.Color(top), sg = 0, P = d[0];
  d[1].forEach(function (b) { var i, A = 0; for (i = a; i < b; i++) { var j = i + 1 < b ? i + 1 : a; A += P[i * 2] * P[j * 2 + 1] - P[j * 2] * P[i * 2 + 1]; } if (!sg) sg = A > 0 ? 1 : -1;
    for (i = a; i < b; i++) { j = i + 1 < b ? i + 1 : a; var x0 = P[i * 2] / 100, z0 = P[i * 2 + 1] / 100, x1 = P[j * 2] / 100, z1 = P[j * 2 + 1] / 100, l = Math.hypot(x1 - x0, z1 - z0) || 1, nx = (z1 - z0) / l * sg, nz = -(x1 - x0) / l * sg, k = .34 + .40 * Math.max(0, nx * -.6 + nz * .8) + .10 * Math.abs(nx), o = p.length / 3;
      p.push(x0, y0, z0, x1, y0, z1, x1, y1, z1, x0, y1, z0); [.62, .62, 1, 1].forEach(function (m) { c.push(s.r * k * m, s.g * k * m, s.b * k * m); }); ix.push(o, o + 1, o + 2, o, o + 2, o + 3); }
    a = b; });
  if (top !== null) { var o = p.length / 3; for (var i = 0; i < P.length; i += 2) { p.push(P[i] / 100, y1, P[i + 1] / 100); c.push(t.r, t.g, t.b); } d[2].forEach(function (q) { ix.push(q + o); }); }
  var g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('color', new T.Float32BufferAttribute(c, 3)); g.setIndex(ix); return g;
}
async function makeFloor(f) {
  var big = full(f) ? storey(f).catch(function (e) { console.error(e); return null; }) : null;
  var d = await load('f_' + f.plan), tex = await picture(d.img, PHONE ? 2560 : 4096), g = new T.Group(), up = new T.Group(), lift = new T.Color(LIT, LIT, LIT), info = (CFG.units || {})[f.plan] || {}, deep = f.y0 < 0, H = d.units.length > 60 ? 2.0 : 1.7;      // cut low so the rooms can be seen
  var flat = function (geo, mat, o) { var m = new T.Mesh(geo, mat); m.renderOrder = o || 0; return m; }, basic = function (o) { return new T.MeshBasicMaterial(Object.assign({ side: T.DoubleSide, vertexColors: true, color: lift }, o)); };
  g.add(flat(ground(d.slab, d.box, 0), new T.MeshBasicMaterial({ map: tex, color: lift, side: T.DoubleSide })), flat(raise(d.slab, '#8d8274', null, -.42, -.002), basic()));
  if (d.id === 'g') { g.add(flat(ground(d.hole, null, -3.4), new T.MeshBasicMaterial({ color: '#c3ab8b', side: T.DoubleSide })), flat(raise(d.hole, '#b9a58c', null, -3.4, -.42), basic())); W.site.visible = true; }
  up.add(flat(raise(d.wall, '#e0d3c0', '#fffaf2', .01, H), basic()), flat(raise(d.col, '#5d5a57', '#33322f', .01, H + .05), basic()));
  if (d.low[2].length) up.add(flat(raise(d.low, '#d6ece6', '#ffffff', .01, d.units.length > 60 ? 1.9 : 1.1), basic({ transparent: true, opacity: .26, depthWrite: false }), 6));
  g.add(up); var z = { f: f, d: d, g: g, up: up, tex: tex, H: H, y: f.y0 + (d.id === 'g' ? .22 : .16), units: d.units.map(function (u) { var q = info[u.n], m = { n: u.n, p: u.p, t: u.t, at: u.at, kind: q ? q[0] : 'shop', area: q ? q[1] : u.a, extra: q && q[2] }; return m; }).sort(function (a, b) { return a.n - b.n; }), deep: deep };
  var X = d.slab[0].filter(function (v, i) { return !(i % 2); }), Z = d.slab[0].filter(function (v, i) { return i % 2; }), lo = function (a) { return a.reduce(function (x, y) { return Math.min(x, y); }) / 100; }, hi = function (a) { return a.reduce(function (x, y) { return Math.max(x, y); }) / 100; }; z.fit = d.id === 'g' ? [6, 5, 74, 50] : [lo(X), lo(Z), hi(X), hi(Z)];
  z.hot = flat(new T.BufferGeometry(), new T.MeshBasicMaterial({ color: '#ffb64a', transparent: true, opacity: .42, depthWrite: false, side: T.DoubleSide }), 3); z.sel = flat(new T.BufferGeometry(), new T.MeshBasicMaterial({ color: '#1f8f6a', transparent: true, opacity: .55, depthWrite: false, side: T.DoubleSide }), 2); z.type = flat(new T.BufferGeometry(), new T.MeshBasicMaterial({ color: '#2aa37a', transparent: true, opacity: .36, depthWrite: false, side: T.DoubleSide }), 1);
  z.tint = {}; Object.keys(STATE).forEach(function (k) { z.tint[k] = flat(new T.BufferGeometry(), new T.MeshBasicMaterial({ color: STATE[k][1], transparent: true, opacity: .5, depthWrite: false, side: T.DoubleSide }), 1); });
  [z.hot, z.sel, z.type].concat(Object.keys(z.tint).map(function (k) { return z.tint[k]; })).forEach(function (m) { m.visible = false; m.frustumCulled = false; g.add(m); }); g.position.set(-5, z.y, -45.6);
  if (big && (z.big = await big)) { z.big.g.position.set(0, f.y0 + .13, 0); z.big.g.visible = true; Object.keys(z.tint).forEach(function (k) { z.tint[k].material.opacity = S.flat ? .5 : .3; }); without(z.big, 0); ceiling(z.big, false); z.big.units = z.units; up.visible = false; z.paper = g.children[0]; z.edge = g.children[1]; } return z;
}
function paint(m, units, y) { m.visible = !!units.length; if (!units.length) return; var p = [], ix = []; units.forEach(function (u) { var o = p.length / 3; for (var i = 0; i < u.p.length; i += 2) p.push(u.p[i] / 100, y, u.p[i + 1] / 100); u.t.forEach(function (q) { ix.push(q + o); }); }); m.geometry.dispose(); m.geometry = new T.BufferGeometry(); m.geometry.setAttribute('position', new T.Float32BufferAttribute(p, 3)); m.geometry.setIndex(ix); }
function squash(k) {             // 1 = built in 3D, 0 = flat drawing
  if (!F.big) { F.up.scale.y = Math.max(.004, k); return; } F.up.scale.y = Math.max(.004, k); var on = k > .03; F.big.g.scale.y = Math.max(.01, k); F.big.g.visible = on; F.big.g.updateMatrixWorld(true); Object.keys(F.tint).forEach(function (q) { F.tint[q].material.opacity = on ? .3 : .5; }); F.paper.visible = F.edge.visible = F.up.visible = !on;
}
function dropFloor() { if (!F) return; var o = F; F = null; if (o.big) { o.big.g.visible = false; o.big.g.scale.y = 1; } scene.remove(o.g); o.tex.dispose(); o.g.traverse(function (m) { if (m.geometry) { m.geometry.dispose(); m.material.dispose(); } }); $('#marks').innerHTML = ''; }
var STATE = { free: ['Available', '#21a06b'], ask: ['On demand', '#8b57d9'], hold: ['On hold', '#f0a51e'], sold: ['Sold', '#cf3f3a'], other: ['Ask us', '#8a8a8a'] };
var DIM = function (f) { return f.y0 < 0 ? 1 : .42; };
async function floorView(f, quick) {
  if (S.busy || (S.view === 'floor' && S.floor === f)) return; S.busy = true; body.classList.add('busy'); body.classList.remove('info'); touched = true; if (S.view === 'tower') mark(f); var z;
  try { z = await makeFloor(f); } catch (e) { console.error(e); S.busy = false; body.classList.remove('busy'); band.want = 0; hint('That floor did not load. Check your connection and try again.'); return; }
  body.classList.remove('busy'); var c0 = Math.min(CUT.constant, 41), a0 = dome.material.uniforms.a.value, flat = !!S.flat, old = F; F = null; if (old) { F = old; dropFloor(); } F = z; if (z.big) { z.big.g.visible = true; trim(z.big); } scene.add(z.g); S.floor = f; S.unit = null; S.kind = null; S.st = null; tint(); squash(flat ? 0 : 1); band.want = 0; near(.4);
  orbit = floorOrbit(z, flat); var p = orbitPos(orbit); view('floor'); floorPanel(); marks(); planHint(flat);
  if (quick) { CUT.constant = z.y - .02; setDome(DIM(f)); cam.position.copy(p); cam.fov = planFov(); cam.updateProjectionMatrix(); cam.quaternion.copy(lookQuat(p, orbit.t)); S.busy = false; return; }
  var way = old ? [p] : [cam.position.clone().lerp(p, .5).add(V(0, 9, 0)), p]; S.busy = false;
  return flight({ points: way, q: floorQuat(p), fov: planFov(), time: old ? 1.3 : 2.9, step: function (s) { CUT.constant = mix(c0, z.y - .02, smooth(s * 1.25)); setDome(mix(a0, DIM(f), smooth((s - .35) / .6))); } });
}
function floorQuat(p) { return lookQuat(p, orbit.t); }
function near(n) { cam.near = n; cam.updateProjectionMatrix(); }
function closeFloor(quick) { dropFloor(); near(.6); S.unit = null; if (quick) { CUT.constant = 1000; setDome(0); } else if (!CALM) lift = { a: CUT.constant, b: 41, t: 0, d: dome.material.uniforms.a.value }; else { CUT.constant = 1000; setDome(0); } }
var lift = null;
function toTower() { if (S.busy || S.view !== 'floor') return; closeFloor(); S.floor = null; view('tower'); hint(TOWERHINT); go(towerOrbit(), towerFov(), 2.8); }
function flatten(on) {
  if (!F || S.busy || !!S.flat === on) return; S.flat = on; var o = floorOrbit(F, on), a = F.up.scale.y; orbit = o; var p = orbitPos(o); floorPanel(true); planHint(on);
  flight({ points: [p], q: lookQuat(p, o.t), fov: planFov(), time: 1.5, step: function (s) { if (F) squash(mix(a, on ? 0 : 1, s)); } });
}
function kindName(k) { return k === 'shop' ? 'Shop' : CFG.homes[k].short; }
function size2(n) { return n ? (Math.round(n * 10) / 10).toLocaleString('en') + ' sq ft' : ''; }
/* ---------- live inventory on the plan ---------- */
function LV(u) { return window.SOUK_LIVE && S.floor && u ? SOUK_LIVE.get(S.floor.id, u.n) : null; }
function stocked(f) { var c = window.SOUK_LIVE ? SOUK_LIVE.count(f.id) : null; return c && c.all ? c : null; }
function stockLine(f) { var c = stocked(f); return c ? '<em>' + (c.free ? c.free + ' of ' + c.all + ' available' : 'None available now') + '</em>' : ''; }
function shown(u) { var l = LV(u); return (!S.kind || u.kind === S.kind) && (!S.st || (l && l.st === S.st)); }
function tint() {
  if (!F) return; var on = F.units.length && stocked(S.floor); paint(F.type, !on && S.kind ? F.units.filter(shown) : [], .04);
  Object.keys(STATE).forEach(function (k) { paint(F.tint[k], on ? F.units.filter(function (u) { var l = LV(u); return u !== S.unit && l && l.st === k && shown(u); }) : [], .035); });
}
function pkr(n) { return 'PKR ' + Math.round(n).toLocaleString('en'); }
function crore(n) { return n >= 1e7 ? 'PKR ' + (n / 1e7).toFixed(2) + ' crore' : n >= 1e5 ? 'PKR ' + (n / 1e5).toFixed(1) + ' lakh' : pkr(n); }
function asOf() { var L = window.SOUK_LIVE; if (!L || !L.at) return ''; var t = L.at.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' }); return L.live ? '<p class="live on"><i></i>Live inventory, checked at ' + t + '</p>' : '<p class="live"><i></i>Inventory saved on ' + L.at.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }) + '. <a target="_blank" rel="noopener" href="' + esc(CFG.stock.page) + '">See live status</a></p>'; }
function pill(l) { return '<span class="st ' + l.st + '">' + esc(l.st === 'other' || (l.st === 'hold' && !/^hold$/i.test(l.word)) ? l.word.charAt(0).toUpperCase() + l.word.slice(1).toLowerCase() : STATE[l.st][0]) + '</span>'; }
function payPlan(price) {
  return '<h3>Payment plan</h3><dl class="pay">' + CFG.stock.plan.map(function (p) { var all = price * p[1] / 100; return '<div><dt>' + (p[2] > 1 ? p[2] + ' ' + esc(p[0].toLowerCase()) : esc(p[0])) + '<small>' + p[1] + '%</small></dt><dd>' + pkr(all / p[2]) + (p[2] > 1 ? '<small>each</small>' : '') + '</dd></div>'; }).join('') + '<div class="sum"><dt>Total</dt><dd>' + pkr(price) + '</dd></div></dl>';
}
function kindOn(f, n) { var i = (CFG.units || {})[f.plan]; return i && i[n] ? i[n][0] : 'shop'; }
function similar(u) {       // the closest available units in size, on any floor
  var out = [], a = (LV(u) || {}).area || u.area, pent = !!S.floor.penthouse; SOUK_LIVE.each(function (id, n, l) { var f = floorBy(id); if (f && f.plan && l.st === 'free' && !!f.penthouse === pent && kindOn(f, n) === u.kind) out.push({ f: f, n: n, l: l, d: Math.abs(l.area - a) + (f === S.floor ? 0 : 1) }); });
  out.sort(function (x, y) { return x.d - y.d; }); out = out.slice(0, 3); if (!out.length) return '';
  return '<h3>Available and close in size</h3><div class="near">' + out.map(function (x) { return '<button data-go="' + x.f.id + '|' + x.n + '"><b>' + esc((u.kind === 'shop' ? 'Shop ' : pent ? 'Penthouse ' : 'Apartment ') + x.n) + '</b><span>' + esc(x.f.name + ', ' + size2(x.l.area)) + '</span>' + (x.l.price ? '<em>' + crore(x.l.price) + '</em>' : '') + '</button>'; }).join('') + '</div>';
}
function unitStock(u) {
  var l = LV(u); if (!l) return window.SOUK_LIVE && SOUK_LIVE.size ? '<p class="sm">Not in the live inventory yet. Ask us for its price and status.</p>' : ''; var h = '<div class="price">' + pill(l); if (l.st === 'sold') return h + '</div>' + similar(u);
  h += '<strong>' + (l.price ? crore(l.price) : 'Price on request') + '</strong>' + (l.price ? '<span>' + pkr(l.price) + (l.rate ? ', at ' + pkr(l.rate) + ' per sq ft' : '') + '</span>' : '') + (l.cat ? '<span>Category: ' + esc(l.cat) + '</span>' : '') + '</div>';
  return h + (l.price ? payPlan(l.price) : '') + (l.st === 'hold' ? similar(u) : '');
}
async function jump(id, n) { var f = floorBy(id); if (S.floor !== f) { await floorView(f); } if (S.floor === f) choose(n); }
function restock() { if (S.home && S.home.hall) paintPlates(S.home, S.floor); document.querySelectorAll('#floors button').forEach(function (b) { var c = stocked(floorBy(b.dataset.f)); b.querySelector('i').textContent = c ? c.free + ' available' : ''; }); if (F && S.view === 'floor' && !fly) { if (S.unit && LV(S.unit)) F.sel.material.color.set(STATE[LV(S.unit).st][1]); tint(); floorPanel(true); marks(); } }
function planHint(flat) { hint((flat ? 'Drag to move, scroll to zoom.' : 'Drag to turn, right-drag to move, scroll to zoom.') + (F.units.length ? ' Click a unit for details.' : '')); }
function floorPanel(keep) {
  var f = S.floor, u = S.unit, kinds = [], top = $('#panel').scrollTop; F.units.forEach(function (x) { if (kinds.indexOf(x.kind) < 0) kinds.push(x.kind); }); var n = function (k) { return F.units.filter(function (x) { return x.kind === k; }).length; }, many = function (k) { return k === 'shop' ? 'Shops' : k === 'studio' ? 'Studios' : CFG.homes[k].short; };
  var h = '<div class="lv" role="group" aria-label="Floors">' + CFG.floors.map(function (q) { return '<button data-f="' + q.id + '" aria-label="' + esc(q.name) + '"' + (q === f ? ' aria-current="true"' : '') + '>' + q.tag + '</button>'; }).join('') + '</div><div class="tabs"><button data-a="3d" aria-pressed="' + !S.flat + '">3D</button><button data-a="2d" aria-pressed="' + !!S.flat + '">2D plan</button></div>';
  var li = LV(u), stock = stocked(f);
  if (u) {
    var home = u.kind !== 'shop', name = home ? (f.penthouse ? 'Penthouse ' : 'Apartment ') + u.n : 'Shop ' + u.n;
    h += '<p class="fl">' + esc(f.name) + '</p><h2>' + esc(name) + '</h2><p class="ar">' + esc((home ? (f.penthouse ? 'Two bed, ' : CFG.homes[u.kind].name.replace(' Apartment', '') + ', ') : '') + size2(li && li.area || u.area)) + (u.extra ? ' plus ' + size2(u.extra) + ' terrace' : '') + '</p>' + seen(f, u.n) + unitStock(u) + (!home && F.big ? '<button class="cta" data-a="in">Walk into this shop</button><p class="sm">The shell follows the plan. Shelves and goods only show how it could look.</p>' : '') + (home ? '<button class="cta" data-a="in">Step inside</button><p class="sm">' + (ready(f, u.n) ? 'Opens ' + esc(name.toLowerCase()) + ' with its own layout. Furniture and finishes show our idea of it.' : 'Opens our ' + esc(CFG.homes[u.kind].short.toLowerCase()) + ' show home. The layout of ' + esc(name.toLowerCase()) + ' can differ.') + '</p>' : '') + (li && li.st === 'sold' ? '' : '<a class="' + (home || F.big ? 'ghost' : 'cta') + '" target="_blank" rel="noopener" href="' + esc(CFG.enquireUrl(name + ' (' + (li ? li.code + ', ' : '') + size2(li && li.area || u.area) + ')', f.name)) + '">Ask about ' + esc(name.toLowerCase()) + '</a>') + '<button class="ghost" data-a="none">Show the whole floor</button>' + asOf();
  } else {
    h += '<p class="fl">' + esc(f.name) + '</p><h2>' + esc(f.title) + '</h2>' + (f.text ? '<p>' + esc(f.text) + '</p>' : '') + (F.big ? '<button class="cta" data-a="hall">Walk this floor</button>' : '') + (f.list ? '<ul>' + f.list.map(function (l) { return '<li class="t">' + esc(l) + '</li>'; }).join('') + '</ul>' : '');
    if (stock && kinds.length) h += '<div class="kinds states" role="group" aria-label="Show one status">' + Object.keys(STATE).filter(function (k) { return stock[k]; }).map(function (k) { return '<button data-st="' + k + '" aria-pressed="' + (S.st === k) + '"><i class="' + k + '"></i>' + STATE[k][0] + ' <b>' + stock[k] + '</b></button>'; }).join('') + '</div>';
    if (kinds.length) h += (kinds.length > 1 ? '<div class="kinds" role="group" aria-label="Show one type">' + kinds.sort().map(function (k) { return '<button data-k="' + k + '" aria-pressed="' + (S.kind === k) + '">' + esc(many(k)) + ' <b>' + n(k) + '</b></button>'; }).join('') + '</div>' : '<p class="sm">' + n(kinds[0]) + ' ' + (f.penthouse ? 'penthouses' : kinds[0] === 'shop' ? 'shops' : 'studios') + '. Choose one:</p>') + '<div class="grid">' + F.units.filter(shown).map(function (x) { var l = LV(x), a = l && l.area || x.area; return '<button data-n="' + x.n + '"' + (l ? ' class="' + l.st + '"' : '') + ' aria-label="' + esc(kindName(x.kind) + ' ' + x.n + ', ' + size2(a) + (l ? ', ' + STATE[l.st][0].toLowerCase() : '')) + '"><b>' + x.n + '</b><small>' + Math.round(a) + '</small></button>'; }).join('') + '</div><p class="sm">Small numbers are sq ft.</p>' + (stock ? asOf() : '');
    h += '<button class="ghost" data-a="exit">Back to tower</button>';
  }
  $('#panel').className = 'floor'; $('#panel').innerHTML = h; $('#panel').scrollTop = keep ? top : 0; var on = $('.lv [aria-current]'); if (on) on.parentNode.scrollLeft = on.offsetLeft - on.parentNode.clientWidth / 2;
}
function choose(n) {
  if (!F || S.view !== 'floor') return; var u = F.units.filter(function (x) { return x.n === n; })[0] || null; S.unit = u; tint(); F.sel.material.color.set(LV(u) ? STATE[LV(u).st][1] : '#1f8f6a'); F.sel.material.opacity = F.big ? .5 : LV(u) ? .78 : .55; paint(F.sel, u ? [u] : [], .05); paint(F.hot, [], .06); F.over = null; floorPanel(); marks();
  var o; if (!u) o = floorOrbit(F, !!S.flat); else { var keep = F.fit, b = [1e9, 1e9, -1e9, -1e9]; for (var i = 0; i < u.p.length; i += 2) { b[0] = Math.min(b[0], u.p[i] / 100); b[1] = Math.min(b[1], u.p[i + 1] / 100); b[2] = Math.max(b[2], u.p[i] / 100); b[3] = Math.max(b[3], u.p[i + 1] / 100); } var pad = u.kind === 'shop' ? 7 : 5; F.fit = [b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad]; o = floorOrbit(F, !!S.flat); F.fit = keep; }
  go(o, planFov(), 1.4);
}
function tipStock(l) { return l ? '<em>' + pill(l) + (l.price && l.st !== 'sold' ? ' ' + crore(l.price) : '') + '</em>' : ''; }
function pickUnit(x, y, quiet) {
  if (!F) return null; var r = new T.Raycaster(); r.setFromCamera(new T.Vector2(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2), cam); var p = r.ray.intersectPlane(new T.Plane(V(0, 1, 0), -F.y), V(0, 0, 0)), hit = null;
  if (p) { var X = (p.x + 5) * 100, Z = (p.z + 45.6) * 100; hit = F.units.filter(function (u) { for (var i = 0, q = u.p, n = q.length, j = n - 2, c = false; i < n; j = i, i += 2) if ((q[i + 1] > Z) !== (q[j + 1] > Z) && X < (q[j] - q[i]) * (Z - q[i + 1]) / (q[j + 1] - q[i + 1]) + q[i]) c = !c; return c; })[0] || null; }
  if (!quiet) { if (hit !== F.over) { F.over = hit; paint(F.hot, hit ? [hit] : [], .06); if (hit) $('#tip').innerHTML = '<b>' + esc((hit.kind === 'shop' ? 'Shop ' : S.floor.penthouse ? 'Penthouse ' : 'Apartment ') + hit.n) + '</b><span>' + esc((hit.kind === 'shop' || S.floor.penthouse ? '' : kindName(hit.kind) + ', ') + size2(LV(hit) && LV(hit).area || hit.area)) + '</span>' + tipStock(LV(hit)); canvas.classList.toggle('pick', !!hit); } var t = $('#tip'); t.classList.toggle('on', !!hit); if (hit) t.style.transform = 'translate(' + Math.min(x + 18, innerWidth - 270) + 'px,' + Math.max(80, y - 26) + 'px)'; }
  return hit;
}
function marks() { $('#marks').innerHTML = F ? F.units.map(function (u) { return '<div class="' + u.kind + (LV(u) ? ' ' + LV(u).st : '') + (S.unit === u ? ' on' : '') + (shown(u) ? '' : ' off') + '">' + u.n + '</div>'; }).join('') : ''; }
function placeMarks() {
  var e = $('#marks').children, v = V(0, 0, 0), q = V(0, 0, 0); if (!F || !e.length) return; var px = innerHeight / (2 * Math.tan(cam.fov * Math.PI / 360) * orbit.r), shop = F.units[0].kind === 'shop', show = px * (shop ? 3.1 : 4.6) > 23; $('#marks').style.opacity = show ? 1 : 0; if (!show) return;
  F.units.forEach(function (u, i) { v.set(u.at[0] - 5, F.y + F.up.scale.y * (shop ? .8 : 1.2), u.at[1] - 45.6).project(cam); e[i].style.transform = 'translate(-50%,-50%) translate(' + ((v.x + 1) / 2 * innerWidth).toFixed(1) + 'px,' + ((1 - v.y) / 2 * innerHeight).toFixed(1) + 'px)'; });
}
async function stepInside(u) {
  if (S.busy || !u) return; if (u.kind === 'shop') return F.big ? walkFloor(u) : undefined; S.busy = true; body.classList.add('busy'); var h, f = S.floor; try { var own = ready(f, u.n); if (own) await storey(f); h = await home(own ? 'a' + f.plan + '_' + u.n : u.kind); } catch (e) { S.busy = false; body.classList.remove('busy'); hint('That home did not load. Check your connection and try again.'); return; }
  body.classList.remove('busy'); seat(h, f); view('fly'); var a = V(u.at[0] - 5, F.y, u.at[1] - 45.6), d = V(a.x, F.y + 3.2, a.z + 1.6), v = $('#veil'); v.style.background = '#0a201d';
  await flight({ points: [cam.position.clone().lerp(a, .5).add(V(0, 2, 0)), d], q: lookQuat(d, a), fov: 46, time: 1.5, ease: function (t) { return t * t * (1.6 - .6 * t); }, at: [[.62, function () { veil(1, 380); }]] });
  S.back = f; closeFloor(true); near(.05); S.home = h; trim(h); S.from = u; outside(true); var c = front(h); scene.environment = roomEnv(h, c.id); W.tower.visible = h.real; h.g.visible = true; ceiling(h, false); setDome(1); orbit = planOrbit(h); var p = orbitPos(orbit); cam.position.copy(p).add(V(0, 7, 0)); cam.fov = planFov(); cam.updateProjectionMatrix(); cam.quaternion.copy(lookQuat(p, orbit.t)); veil(0, 600); setTimeout(function () { v.style.background = ''; }, 650); S.busy = false; plan();
}
function seat(h, f) { if (h.real) { h.g.position.set(h.m.pos[0], f.y0 + .13, h.m.pos[1]); h.g.rotation.y = h.m.rot; h.g.scale.y = 1; h.m.unit = h.hall ? 0 : +h.id.split('_')[1]; } else h.g.position.set(OX[h.id], f.y0 + .13, -1.2); h.g.updateMatrixWorld(true); wipe(h); }
/* ---------- the corridors: in from the plan, and through any front door ---------- */
async function walkFloor(u) {          // from the plan down to the first stop, or to one shop and on into it
  if (S.busy || !F || !F.big) return; S.busy = true; var f = S.floor, h = F.big, r = h.rooms[0], o = u && h.m.doors.filter(function (q) { return q.n === u.n; })[0]; if (o) { var s = snap(h, [o.at[0] + o.out[0] * 1.5, o.at[1] + o.out[1] * 1.5]); r = { cam: [s[0], EYE, s[1]], look: [o.at[0], EYE - .05, o.at[1]] }; }
  var v = $('#veil'); view('fly'); v.style.background = '#0a201d'; var a = V(r.cam[0], F.y, r.cam[2]), d = V(a.x, F.y + 3.4, a.z + 1.2);
  await flight({ points: [cam.position.clone().lerp(a, .5).add(V(0, 2, 0)), d], q: lookQuat(d, a), fov: 50, time: 1.5, ease: function (t) { return t * t * (1.6 - .6 * t); }, at: [[.62, function () { veil(1, 380); }]] });
  closeFloor(true); S.from = null; arrive(h, f, V(r.cam[0], EYE, r.cam[2]), V(r.look[0], r.look[1], r.look[2]), o ? null : r); if (o) { await wait(CALM ? 60 : 900); return knock(o); }
}
async function walkRoof(f) {            // a storey without a plan sheet: straight from the tower into it
  if (S.busy) return; S.busy = true; body.classList.add('busy'); var h, v = $('#veil'); try { h = await storey({ plan: f.walk }); } catch (e) { S.busy = false; body.classList.remove('busy'); hint('The rooftop did not load. Check your connection and try again.'); return; }
  body.classList.remove('busy', 'info'); band.want = 0; view('fly'); v.style.background = '#0a201d'; var r = h.rooms[0], a = V(r.cam[0], f.y0 + .13 + EYE, r.cam[2]), d = V(a.x + 1, a.y + 4, a.z + 5);
  await flight({ points: [cam.position.clone().lerp(a, .5).add(V(0, 4, 0)), d], q: lookQuat(d, a), fov: 50, time: 1.9, ease: function (t) { return t * t * (1.6 - .6 * t); }, at: [[.62, function () { veil(1, 380); }]] });
  S.from = null; arrive(h, f, V(r.cam[0], EYE, r.cam[2]), V(r.look[0], r.look[1], r.look[2]), r);
}
function walkHint(h) { if (coached) return ''; coached = true; setTimeout(function () { hint(''); }, 9000); return PHONE || TOUCH ? 'Tap an arrow to walk there, or hold the forward button. Drag to look around.' : 'Click an arrow to walk there, or use the arrow keys. Drag to look around, Space to stop.'; }
var coached = false, TOUCH = matchMedia('(pointer:coarse)').matches;
function arrive(h, f, at, to, r) {      // stand inside h, in its own axes
  seat(h, f); if (S.home && S.home !== h) S.home.g.visible = false; S.home = h; trim(h); S.floor = f; near(.05); if (h.hall) { without(h, 0); paintPlates(h, f); } h.g.visible = true; outside(true); setDome(0); ceiling(h, true);
  var p = out(h, at.x, at.y, at.z); cam.position.copy(p); cam.quaternion.copy(lookQuat(p, out(h, to.x, to.y, to.z))); cam.fov = fit(r ? r.fov || 66 : 66); cam.updateProjectionMatrix(); setLook(cam.quaternion); S.room = r ? r.id : null; view('room'); hint(walkHint(h));
  if (r) { scene.environment = roomEnv(h, r.id); ui(); } else whereAmI(); veil(0, 600); var v = $('#veil'); setTimeout(function () { v.style.background = ''; }, 650); S.busy = false;
}
function doorAt(px, py) {               // the front door under the pointer
  var h = S.home; if (!h || !h.hall) return null; var c = new T.Raycaster(); c.setFromCamera(new T.Vector2(px / innerWidth * 2 - 1, 1 - py / innerHeight * 2), cam); var o = h.g.worldToLocal(c.ray.origin.clone()), d = c.ray.direction, best = null, t = 16;
  h.m.doors.forEach(function (q) { var k = d.x * q.out[0] + d.z * q.out[1]; if (k > -.02) return; var s = ((q.at[0] + q.out[0] * .07 - o.x) * q.out[0] + (q.at[1] + q.out[1] * .07 - o.z) * q.out[1]) / k; if (s < 0 || s > t) return; var y = o.y + d.y * s, a = Math.abs((o.x + d.x * s - q.at[0]) * q.out[1] - (o.z + d.z * s - q.at[1]) * q.out[0]); if (y > 0 && y < 2.3 && a < q.w / 2 + .46) { t = s; best = q; } });
  if (!best) return null; c.far = t - .5; return c.intersectObjects(h.g.children.filter(function (m) { return !/^glass|plate/.test(m.name); }), false).length ? null : best;
}
function doorTip(x, y) {
  var d = doorAt(x, y), t = $('#tip'); canvas.classList.toggle('pick', !!d); t.classList.toggle('on', !!d); if (!d) return; if (t.door !== d) { t.door = d; var l = window.SOUK_LIVE ? SOUK_LIVE.get(S.floor.id, d.n) : null; }
  var k = kindOn(S.floor, d.n), i = CFG.units[S.floor.plan][d.n]; l = window.SOUK_LIVE ? SOUK_LIVE.get(S.floor.id, d.n) : null; t.innerHTML = '<b>' + (d.shop ? 'Shop ' : S.floor.penthouse ? 'Penthouse ' : 'Apartment ') + d.n + '</b><span>' + esc((d.shop || S.floor.penthouse ? '' : kindName(k) + ', ') + size2(l && l.area || i[1])) + '</span>' + tipStock(l) + (d.shop || ready(S.floor, d.n) ? '' : '<span>Inside view coming soon. Click for its details.</span>'); t.style.transform = 'translate(' + Math.min(x + 18, innerWidth - 270) + 'px,' + Math.max(80, y - 26) + 'px)';
}
function unitOf(f, n) { var i = CFG.units[f.plan][n]; return { n: n, kind: i[0], area: i[1], extra: i[2] }; }
async function knock(d) {               // walk up to the door, then stand in the apartment behind it
  if (S.busy || fly) return; $('#tip').classList.remove('on'); endTour(); if (d.shop) return walkIn(d); if (!ready(S.floor, d.n)) { await leave(true); return choose(d.n); } S.busy = true; body.classList.add('busy'); var h = S.home, f = S.floor, g, job = home('a' + S.floor.plan + '_' + d.n), me = loc(h, cam.position), to = snap(h, [d.at[0] + d.out[0] * 1.15, d.at[1] + d.out[1] * 1.15]), P = route(h, snap(h, me), to), L = 0; job.catch(function () {}); P.forEach(function (p, i) { if (i) L += Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]); });
  var went, eye = out(h, to[0], EYE, to[1]); await flight({ points: relax(P).slice(1).map(function (p) { return out(h, p[0], EYE, p[1]); }), q: lookQuat(eye, out(h, d.at[0], EYE - .1, d.at[1])), fov: fit(62), along: L > 2, walk: true, time: clamp(.9 + L * .4, 1, 5), ease: function (t) { return t * t * (3 - 2 * t); } }).then(function (there) { went = there; });
  if (!went) { S.busy = false; body.classList.remove('busy'); return; }      // stopped on the way to the door
  try { g = await job; } catch (e) { S.busy = false; body.classList.remove('busy'); hint('That home did not load. Check your connection and try again.'); return; } body.classList.remove('busy');
  var v = $('#veil'); v.style.background = '#0a201d'; veil(1, 320); await wait(CALM ? 60 : 340); S.from = unitOf(f, d.n); seat(g, f); var e = g.m.entry, r = nearest(g, e), n = g.g.worldToLocal(V(d.at[0] - d.out[0] * 1.1, 0, d.at[1] - d.out[1] * 1.1)), s = snap(g, [n.x, n.z]), way = route(g, s, [r.cam[0], r.cam[2]]), q = way[Math.min(2, way.length - 1)]; if (Math.hypot(q[0] - s[0], q[1] - s[1]) < .8) q = [r.look[0], r.look[2]];
  arrive(g, f, V(s[0], EYE, s[1]), V(q[0], EYE - .12, q[1]), null);
}
async function walkIn(d) {              // into a shop, which is part of the storey itself
  var h = S.home, me = snap(h, loc(h, cam.position)), to = snap(h, [d.at[0] - d.out[0] * .75, d.at[1] - d.out[1] * .75]), P = route(h, me, to), L = 0; P.forEach(function (p, i) { if (i) L += Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]); });
  var eye = out(h, to[0], EYE, to[1]); await flight({ points: relax(P).slice(1).map(function (p) { return out(h, p[0], EYE, p[1]); }), q: lookQuat(eye, out(h, to[0] - d.out[0] * 2, EYE - .16, to[1] - d.out[1] * 2)), fov: fit(74), along: L > 3, walk: true, time: clamp(1 + L * .4, 1.2, 6), ease: function (t) { return t * t * (3 - 2 * t); } }); whereAmI();
}
function shopAt(h, p) {                 // the shop around a point of the storey
  if (!h.m.shops || !h.units) return null; var x = (p[0] + 5) * 100, y = (p[1] + 45.6) * 100;
  return h.units.filter(function (u) { for (var c = false, q = u.p, n = q.length, i = 0, j = n - 2; i < n; j = i, i += 2) if ((q[i + 1] > y) !== (q[j + 1] > y) && x < (q[j] - q[i]) * (y - q[i + 1]) / (q[j + 1] - q[i + 1]) + q[i]) c = !c; return c; })[0] || null;
}
function shopCard(u) {                  // its number, size, status and price, while standing in it
  var b = $('#roomunit'); S.shop = u ? u.n : null; b.hidden = !u; if (!u) return; var l = LV(u); $('#roomname').textContent = 'Shop ' + u.n; $('#roomdims').textContent = size2(l && l.area || u.area);
  b.innerHTML = (l ? pill(l) + (l.st === 'sold' ? '' : '<strong>' + (l.price ? crore(l.price) : 'Price on request') + '</strong>') : '') + '<button data-shop="' + u.n + '">' + (l && l.price && l.st !== 'sold' ? 'Price and payment plan' : 'Shop details') + '</button>';
}
function nearest(h, p) { var b = h.rooms[0], d = 1e9; h.rooms.forEach(function (r) { var e = Math.hypot(r.cam[0] - p[0], r.cam[2] - p[1]); if (e < d) { d = e; b = r; } }); return b; }
async function goOut() {                // from an apartment back to the corridor
  var g = S.home; if (S.busy || !g || !g.real || g.hall) return; S.busy = true; endTour(); var f = S.floor, h = STOREY, d = h.m.doors.filter(function (x) { return x.n === g.m.unit; })[0], v = $('#veil'); if (fly) { var k = fly.done; fly = null; k(false); } v.style.background = '#0a201d'; veil(1, 320); await wait(CALM ? 60 : 340); S.from = null;
  var s = snap(h, [d.at[0] + d.out[0] * 1.2, d.at[1] + d.out[1] * 1.2]), b = [d.out[1], -d.out[0]], far = [1, -1].map(function (k) { for (var i = 0; i < 14 && inside(h, s[0] + b[0] * k * i * .5, s[1] + b[1] * k * i * .5); i++); return i * k; }), m = far[0] >= -far[1] ? far[0] : far[1]; arrive(h, f, V(s[0], EYE, s[1]), V(s[0] + b[0] * m, EYE - .08, s[1] + b[1] * m), null);
}
function front(h) { return h.real ? h.lounge || h.bed || h.rooms[0] : h.id === 'bed2' ? h.bed1 : h.living; }

async function enter(f, unit, room) {
  if (S.busy) return; S.busy = true; body.classList.add('busy'); body.classList.remove('info'); S.floor = f; mark(f); var h;
  try { h = await home(unit); } catch (e) { S.busy = false; body.classList.remove('busy'); band.want = 0; hint('That home did not load. Check your connection and try again.'); return; }
  body.classList.remove('busy'); if (S.view === 'floor') closeFloor(true); S.from = null; seat(h, f);
  var front = unit === 'bed2' ? h.bed1 : h.living, gx = OX[unit] + (unit === 'bed2' ? 2.2 : unit === 'bed1' ? 4.9 : 2.4), y = f.y0 + 1.75, g = h.g.position;
  view('fly'); band.want = 0; near(.05);
  var win = V(gx, y, 4.6), inn = V(gx, g.y + EYE, g.z - .9), stop = V(front.cam[0] + g.x, g.y + EYE, front.cam[2] + g.z), p1 = cam.position.clone().lerp(win, .55); p1.y = mix(cam.position.y, y, .8); p1.z = Math.max(p1.z, 20);
  var straight = lookQuat(V(gx, y, 10), V(gx, y - .05, 0));
  await flight({ points: [p1, V(gx, y, 14), win], q: straight, fov: fit(46), time: 3.6, ease: function (t) { return t * t * (3 - 2 * t) * .35 + t * t * .65; }, at: [[.90, function () { veil(.96, 230); }]] });
  roomEnv(h, front.id); scene.environment = h.env[front.id]; S.home = h; W.tower.visible = false; h.g.visible = true; ceiling(h, true);
  cam.position.copy(inn); cam.quaternion.copy(straight); veil(0, 700);
  if (room) { S.busy = false; await flight({ points: [stop], q: roomQuat(h, front), fov: fit(front.fov), time: 1.2 }); S.room = front.id; ui(); return walkTo(room); }
  /* turn to face the room, then rise out through the ceiling into the floor plan */
  var mid = V(mix(inn.x, stop.x, .6), g.y + EYE, mix(inn.z, stop.z, .55));
  await flight({ points: [mid], q: lookQuat(mid, V(front.look[0] + g.x, g.y + front.look[1], front.look[2] + g.z)), fov: fit(front.fov), time: CALM ? .3 : 2.3, ease: function (t) { return 1 - Math.pow(1 - t, 2.4); } });
  S.busy = false; plan();
}
function roomQuat(h, r) { return lookQuat(out(h, r.cam[0], r.cam[1], r.cam[2]), out(h, r.look[0], r.look[1], r.look[2])); }
function plan() {
  if (S.home.hall) return leave(true); var h = S.home, a0 = dome.material.uniforms.a.value; endTour(); S.room = null; ui(); view('plan'); ceiling(h, false); orbit = planOrbit(h); var p = orbitPos(orbit); hint('Drag to turn the plan. Choose a room to walk in.');
  var up = cam.position.clone(); up.y += 5; up.lerp(p, .25);
  return flight({ points: [up, p], q: lookQuat(p, orbit.t), fov: narrow() ? 46 : 36, time: 2.5, step: function (s) { setDome(clamp(mix(a0, 1, s * 2.2), 0, 1)); } });
}
function about(h, f) {          // what the panel says about a real apartment or the corridors
  if (h.hall) return { name: h.m.shops ? 'Shops and passages' : h.m.doors.length ? 'Common areas' : h.m.title, ar: '', stock: '', line: '' }; var u = unitOf(f, h.m.unit), l = LV(u), sold = l && l.st === 'sold', a = l && l.area || u.area;
  return { name: 'Apartment ' + u.n, ar: CFG.homes[u.kind].name.replace(' Apartment', '') + ', ' + size2(a) + (u.extra ? ' plus ' + size2(u.extra) + ' terrace' : ''), stock: l ? '<div class="price">' + pill(l) + (sold ? '' : '<strong>' + (l.price ? crore(l.price) : 'Price on request') + '</strong>') + '</div>' : '', pay: (l && l.price && !sold ? payPlan(l.price) : '') + (l ? asOf() : ''), line: '' };
}
function ui() {
  var f = S.floor, h = S.home; if (!h) return; sightButtons(); var c = CFG.homes[h.id] || about(h, f), src = function (r) { var p = (window.SOUK_PICS || {})[h.id]; return p && p[r.id] || 'img/r_' + h.id + '_' + r.id + '.jpg'; };
  $('#plan').textContent = h.hall ? f.walk ? 'Back to the tower' : 'Back to the floor plan' : 'Floor plan'; $('#out').hidden = !h.real || h.hall; $('#panel').className = 'home'; $('#panel').innerHTML = (f.homes && f.homes.length > 1 && !S.from ? '<div class="tabs">' + f.homes.map(function (u) { return '<button data-u="' + u + '" aria-pressed="' + (u === h.id) + '">' + esc(CFG.homes[u].short) + '</button>'; }).join('') + '</div>' : '') + '<p class="fl">' + esc(f.name + (h.real ? '' : S.from ? ', ' + (f.penthouse ? 'penthouse ' : 'apartment ') + S.from.n : ', ' + f.title)) + '</p><h2>' + esc(c.name) + '</h2><p class="ar">' + (h.real ? esc(c.ar) : S.from ? 'Unit ' + S.from.n + ' is ' + size2(S.from.area) + '. This show home is about ' + c.area + ' sq ft' : 'About ' + c.area + ' sq ft with balcony') + '</p>' + (h.real ? c.stock : '<p class="ln">' + esc(c.line) + '</p>') + '<div class="row"><a class="cta" target="_blank" rel="noopener" href="' + esc(CFG.enquireUrl(S.from ? (f.penthouse ? 'penthouse ' : 'apartment ') + S.from.n : c.name, f.name)) + '">Ask about this home</a><button class="ghost" data-a="floor">Back to ' + esc(f.name.toLowerCase()) + '</button></div><ul>' +
    h.rooms.map(function (r) { return '<li><button data-r="' + r.id + '"><img src="' + src(r) + '" alt="" loading="lazy"><span><b>' + esc(r.name) + '</b><small>' + esc(r.dims) + '</small></span></button></li>'; }).join('') + '</ul>' + (c.pay || '');
  $('#strip').innerHTML = h.rooms.map(function (r) { return '<button data-r="' + r.id + '"' + (r.id === S.room ? ' class="on" aria-current="true"' : '') + '><img src="' + src(r) + '" alt=""><span>' + esc(r.name) + '</span></button>'; }).join('');
  $('#labels').innerHTML = h.rooms.map(function (r) { return '<div>' + esc(r.name) + '</div>'; }).join('');
  if (S.room) { var r = h[S.room]; $('#roomhome').textContent = c.name + ', ' + f.name; $('#roomname').textContent = r.name; $('#roomdims').textContent = r.dims; shopCard(null); var on = $('#strip .on'); if (on && small()) on.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'smooth' }); }
}
async function swap(unit) {
  if (S.busy || !S.home || unit === S.home.id) return; S.busy = true; body.classList.add('busy'); var h; try { h = await home(unit); } catch (e) { S.busy = false; body.classList.remove('busy'); return; } body.classList.remove('busy');
  var v = $('#veil'); v.style.background = '#0a201d'; veil(1, 260); await wait(280); S.home.g.visible = false; S.home = h; wipe(h); h.g.position.set(OX[unit], S.floor.y0 + .13, -1.2); h.g.updateMatrixWorld(true); setDome(0); scene.environment = roomEnv(h, h.living.id); setDome(1); h.g.visible = true; ceiling(h, false);
  orbit = planOrbit(h); cam.position.copy(orbitPos(orbit)); cam.quaternion.copy(lookQuat(cam.position, orbit.t)); ui(); veil(0, 420); setTimeout(function () { v.style.background = ''; }, 460); S.busy = false;
}
async function leave(up) {
  if (S.busy || !S.home) return; S.busy = true; endTour(); var h = S.home, f = S.floor, v = $('#veil'); view('fly'); v.style.background = '#0a201d'; veil(1, 380); await wait(400);
  h.g.visible = false; if (h.real) unshell(); var ox = h.real ? h.m.pos[0] : OX[h.id]; S.home = null; S.room = null; S.floor = null; setDome(0); outside(true); scene.environment = envSky; S.from = null; near(.6); if (up && f.walk) { S.busy = false; CUT.constant = 1000; cam.position.set(46, 66, 26); cam.fov = 46; cam.quaternion.copy(lookQuat(cam.position, V(38, 33, -12))); view('tower'); openFloor(f.id); await wait(60); veil(0, 700); setTimeout(function () { v.style.background = ''; }, 750); return; } if (up) { S.busy = false; await floorView(f, true); await wait(60); veil(0, 600); setTimeout(function () { v.style.background = ''; }, 650); return; } CUT.constant = 1000; cam.position.set(ox + 6, f.y0 + 3, 26); cam.fov = 46; cam.quaternion.copy(lookQuat(cam.position, V(ox + 3, f.y0 + 2, 0))); veil(0, 700); view('tower'); hint(TOWERHINT); S.busy = false;
  await go(towerOrbit(), towerFov(), 3); v.style.background = '';
}
var wait = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };

/* ---------- walking ---------- */
function inside(h, x, z) { var g = h.m.walk, i = Math.floor((x - g.x) / g.c), j = Math.floor((z - g.z) / g.c), k = j * g.w + i; return i >= 0 && j >= 0 && i < g.w && j < g.h && !!(h.floor[k >> 3] & (128 >> (k & 7))); }
function clear(h, a, b) { var n = Math.ceil(Math.hypot(a[0] - b[0], a[1] - b[1]) / .04); for (var i = 0; i <= n; i++) if (!inside(h, mix(a[0], b[0], i / n), mix(a[1], b[1], i / n))) return false; return true; }
/* ---------- what can be seen from a balcony: build/views.js tested every one of them against the building and the land ---------- */
var SIGHTS = { dam: ['Dam view', 'Dam'], airport: ['Airport view', 'Islamabad International Airport'] };
function sights(h, f) { var v = ((CFG.views || {})[f.id] || {})[h.real || h.hall ? h.m.unit || 0 : -1]; return h.g && (h.real || h.hall) && v || {}; }
function seen(f, n) { var v = ((CFG.views || {})[f.id] || {})[n]; var l = window.SOUK_LIVE ? SOUK_LIVE.get(f.id, n) : null, other = l && l.cat && !/dam/i.test(l.cat);      /* the price list decides which homes are sold as dam view */ return v ? '<p class="seen">' + Object.keys(SIGHTS).filter(function (k) { return v[k] && !(k === 'dam' && other); }).map(function (k) { return '<span>' + SIGHTS[k][0] + '</span>'; }).join('') + '</p>' : ''; }
function eyeFov(deg) { return clamp(2 * Math.atan(Math.tan(deg * Math.PI / 360) / (innerWidth / innerHeight)) * 180 / Math.PI, 10, 46); }
function unsight() { if (!S.sight) return; S.sight = null; body.classList.remove('sight'); sightButtons(); }
function sightButtons() { var v = S.home && S.floor ? sights(S.home, S.floor) : {}; $('#sights').innerHTML = Object.keys(SIGHTS).filter(function (k) { return v[k]; }).map(function (k) { return '<button data-s="' + k + '" aria-pressed="' + (S.sight === k) + '">' + (S.sight === k ? 'Step back' : SIGHTS[k][0]) + '</button>'; }).join(''); }
async function behold(k) {          // out to the rail, turn to the view, then look closer, as the eye does
  var h = S.home, v = h && sights(h, S.floor)[k]; if (!v || S.busy || S.view !== 'room') return; if (touring) endTour();
  if (S.sight === k) { unsight(); return flight({ points: [], q: cam.quaternion.clone(), fov: fit(62), time: 1.1 }); }
  var room = h.rooms.filter(function (r) { return r.id === v[2]; })[0]; S.sight = k; if (room && S.room !== room.id) { S.room = room.id; ui(); scene.environment = roomEnv(h, room.id); } sightButtons(); body.classList.add('sight'); hint('');
  var me = loc(h, cam.position), at = [v[0], v[1]], P = [me].concat(route(h, snap(h, me), snap(h, at)), [at]), L = 0; P.forEach(function (p, i) { if (i) L += Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]); });
  var end = out(h, at[0], EYE, at[1]), pin = V(SITE.pins[k][0], SITE.pins[k][1], SITE.pins[k][2]), q = lookQuat(end, pin);
  if (L > .15) { await flight({ points: relax(P).slice(1).map(function (p) { return out(h, p[0], EYE, p[1]); }), q: q, fov: fit(62), time: clamp(1.1 + L * .42, 1.3, 7), along: L > 1.6, walk: true, ease: function (t) { return t * t * (3 - 2 * t); } }); if (S.sight !== k || S.home !== h) return; await wait(CALM ? 0 : 500); if (S.sight !== k || S.home !== h || fly) return; }
  return flight({ points: [], q: q, fov: eyeFov(22), time: 2.4 });
}
function pins() { var b = $('#pins').children, v = S.sight && S.home && S.view === 'room' ? sights(S.home, S.floor) : {}; ['dam', 'airport'].forEach(function (k, i) { var p = v[k] && V(SITE.pins[k][0], SITE.pins[k][1] + (k === 'dam' ? 0 : 6), SITE.pins[k][2]).project(cam), on = p && p.z < 1 && Math.abs(p.x) < .96 && Math.abs(p.y) < .9; b[i].classList.toggle('on', !!on); if (on) b[i].style.transform = 'translate(' + ((p.x + 1) / 2 * innerWidth).toFixed(1) + 'px,' + ((1 - p.y) / 2 * innerHeight).toFixed(1) + 'px)'; }); }
function snap(h, p) {        // nearest open bit of floor
  if (inside(h, p[0], p[1])) return p; for (var r = .06; r < 3; r += .06) for (var a = 0; a < 24; a++) { var q = [p[0] + r * Math.cos(a * .2618), p[1] + r * Math.sin(a * .2618)]; if (inside(h, q[0], q[1])) return q; } return p;
}
function route(h, from, to) {       // shortest way through the doorways, keeping a little off the walls
  var g = h.m.walk, w = g.w, n = w * g.h, free = function (k) { return h.floor[k >> 3] & (128 >> (k & 7)); }, id = function (p) { return Math.floor((p[1] - g.z) / g.c) * w + Math.floor((p[0] - g.x) / g.c); }, at = function (k) { return [g.x + (k % w + .5) * g.c, g.z + (Math.floor(k / w) + .5) * g.c]; };
  if (!h.edge) { h.edge = new Float32Array(n); for (var k = 0; k < n; k++) { var c = 0; for (var d = 1; d < 5; d++) if (![k - d, k + d, k - d * w, k + d * w].every(function (q) { return q >= 0 && q < n && free(q); })) { c = (5 - d) * .7; break; } h.edge[k] = c; } }
  var A = id(from), B = id(to), D = new Float64Array(n).fill(1e9), seen = new Uint8Array(n), P = new Int32Array(n).fill(-1), Qs = [[A]], N = [[1, 1], [-1, 1], [w, 1], [-w, 1], [w + 1, 1.41], [w - 1, 1.41], [1 - w, 1.41], [-1 - w, 1.41]]; D[A] = 0;
  for (var b = 0; b < Qs.length; b++) for (var q = Qs[b] || [], i = 0; i < q.length; i++) { var u = q[i]; if (seen[u]) continue; seen[u] = 1; if (u === B) { b = 1e9; break; } N.forEach(function (e) { var v = u + e[0]; if (v < 0 || v >= n || seen[v] || !free(v)) return; var c = D[u] + e[1] * (1 + h.edge[v]); if (c < D[v]) { D[v] = c; P[v] = u; var t = Math.floor(c * 2); (Qs[t] = Qs[t] || []).push(v); } }); }
  if (P[B] < 0) return [from, to]; var o = [to]; for (var z = P[B]; z !== A && z >= 0; z = P[z]) o.unshift(at(z)); o.unshift(from); return thin(h, o);
}
function thin(h, P) { var o = [P[0]], i = 0; while (i < P.length - 1) { var j = Math.min(P.length - 1, i + 26); while (j > i + 1 && !clear(h, P[i], P[j])) j--; o.push(P[j]); i = j; } return o; }
function relax(P) { var o = []; P.forEach(function (p, i) { if (i) { var a = P[i - 1], n = Math.floor(Math.hypot(p[0] - a[0], p[1] - a[1]) / .6); for (var k = 1; k <= n; k++) o.push([mix(a[0], p[0], k / (n + 1)), mix(a[1], p[1], k / (n + 1))]); } o.push(p); }); return o; }
async function walkTo(id) {
  var h = S.home, r = h && h[id]; if (!r || S.busy) return; unsight(); var g = h.g.position, end = out(h, r.cam[0], r.cam[1], r.cam[2]), back = V(Math.sin(h.g.rotation.y), 0, Math.cos(h.g.rotation.y)), was = S.view; S.room = id; ui(); view('room'); hint(walkHint(h));
  scene.environment = roomEnv(h, id);
  if (was === 'plan') {
    var a0 = dome.material.uniforms.a.value, over = V(end.x, g.y + 4.6, end.z).addScaledVector(back, .8);
    return flight({ points: [cam.position.clone().lerp(over, .5).add(V(0, 1.2, 0)), over, V(end.x, g.y + 2.6, end.z).addScaledVector(back, .1), end], q: roomQuat(h, r), fov: fit(r.fov), time: 2.7, step: function (s) { setDome(clamp(mix(a0, 0, (s - .35) * 2.4), 0, 1)); }, at: [[.80, function () { ceiling(h, true); setDome(0); }]] });
  }
  setDome(0); ceiling(h, true); var me = loc(h, cam.position), aim = [r.cam[0], r.cam[2]], P = [me].concat(route(h, snap(h, me), snap(h, aim)), [aim]); var L = 0; P.forEach(function (p, i) { if (i) L += Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]); });
  return flight({ points: relax(P).slice(1).map(function (p, i, a) { return out(h, p[0], i === a.length - 1 ? r.cam[1] : EYE, p[1]); }), q: roomQuat(h, r), fov: fit(r.fov), time: clamp(1.1 + L * .42, 1.5, h.hall ? 14 : 7), along: L > 1.6, walk: true, ease: function (t) { return t * t * (3 - 2 * t); } });
}
/* Stop: whatever is walking stands still at once, where it is */
function halt() {
  var on = touring || fly && fly.walk || Object.keys(keys).length; endTour(); keys = {}; PADS.held = null; if (fly && fly.walk) { var d = fly.done; fly = null; setLook(cam.quaternion); if (S.sight) unsight(); d(false); } look.vy = look.vp = 0; if (on) whereAmI(); return !!on;
}
var touring = 0;
function endTour() { touring = 0; $('#tour').textContent = 'Walk me through'; }
async function tour() {
  if (touring) return halt(); if (S.busy || !S.home) return; if (fly && fly.walk) halt();
  var h = S.home, my = touring = Date.now(), i = Math.max(0, h.rooms.findIndex(function (r) { return r.id === S.room; })); $('#tour').textContent = 'Stop the walk';
  for (var n = 0; n < h.rooms.length && touring === my; n++) { i = (i + 1) % h.rooms.length; await walkTo(h.rooms[i].id); if (touring !== my) return; var t0 = performance.now(), y0 = 0; while (touring === my && performance.now() - t0 < 2600) { if (!CALM && !Object.keys(ptr).length) { var y1 = .16 * Math.sin((performance.now() - t0) / 2600 * Math.PI); look.yaw += y1 - y0; y0 = y1; } await wait(16); } }
  if (touring === my) endTour();
}

/* ---------- guidance: an arrow with a name on every way out of here (build/guide.js knows the doorways) ---------- */
var GUIDE = { key: '', list: [], t: 0 }, PADS = { held: null, t: 0, still: 0 };
function within(p, q) { for (var c = false, n = q.length, i = 0, j = n - 2; i < n; j = i, i += 2) if ((q[i + 1] > p[1]) !== (q[j + 1] > p[1]) && p[0] < (q[j] - q[i]) * (p[1] - q[i + 1]) / (q[j + 1] - q[i + 1]) + q[i]) c = !c; return c; }
function ways(h, me) {                // [key, name, small print, x, z, height, what a click does]
  var g = (window.SOUK_GUIDE || {})[h.id], o = [], far = function (x, z) { return Math.hypot(x - me[0], z - me[1]); };
  if (h.hall) {
    var shop = shopAt(h, me), spots = [], lim = small() ? 3 : 5, fl = S.floor;
    h.m.doors.map(function (d) { return { d: d, far: far(d.at[0], d.at[1]) }; }).filter(function (e) { return e.far < 11; }).sort(function (a, b) { return a.far - b.far; }).forEach(function (e) {
      var d = e.d; if (o.length >= lim) return; if (shop && d.n === shop.n) { o.push(['d' + d.n, 'Passage', '', d.at[0], d.at[1], 1.25, function () { strollTo([d.at[0] + d.out[0] * 1.3, d.at[1] + d.out[1] * 1.3]); }]); return; }
      var s = (me[0] - d.at[0]) * d.out[0] + (me[1] - d.at[1]) * d.out[1]; if (shop || s < .5 || s / e.far < .17 || !clear(h, me, snap(h, [d.at[0] + d.out[0] * .7, d.at[1] + d.out[1] * .7]))) return;
      var l = window.SOUK_LIVE ? SOUK_LIVE.get(fl.id, d.n) : null; o.push(['d' + d.n, (d.shop ? 'Shop ' : fl.penthouse ? 'Penthouse ' : 'Apartment ') + d.n, l ? pill(l) : '', d.at[0], d.at[1], 1.3, function () { knock(d); }]);
    });
    if (!shop) { h.rooms.forEach(function (r) { spots.push([r.cam[0], r.cam[2], r.name, r.id]); }); (g ? g.p : []).forEach(function (p) { spots.push(p); }); }
    var took = []; spots.map(function (p) { return { p: p, far: far(p[0], p[1]) + (p[3] ? -2 : 0) }; }).filter(function (e) { return e.far > 1.6 && e.far < 18; }).sort(function (a, b) { return a.far - b.far; }).forEach(function (e) {
      var p = e.p, a = Math.atan2(p[0] - me[0], p[1] - me[1]); if (took.length >= 3 || took.some(function (b) { return Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b))) < .6; }) || !clear(h, me, p)) return; took.push(a);
      var here = h[S.room], same = !p[3] && here && here.name === p[2]; o.push(['p' + p[0] + ',' + p[1], same ? '' : p[2], '', p[0], p[1], .12, function () { if (p[3]) walkTo(p[3]); else strollTo([p[0], p[1]]); }]);
    });
    return o;
  }
  if (!g) { h.rooms.forEach(function (r) { if (r.id !== S.room && clear(h, me, snap(h, [r.cam[0], r.cam[2]]))) o.push([r.id, r.name, '', r.at[0], r.at[1], 1.2, function () { walkTo(r.id); }]); }); return o; }
  var cell = g.c.filter(function (c) { return within(me, c[1]); })[0], id = cell ? cell[0] : null; if (!id) { var b = 1e9; g.d.forEach(function (d) { var e = far(d[0], d[1]); if (e < b) { b = e; id = d[3] === 'out' || b < .35 && d[3] !== 'balcony' ? d[2] : 'balcony'; } }); }
  var door = Math.min.apply(null, g.d.filter(function (d) { return d[3] === id; }).map(function (d) { return far(d[0], d[1]); }));
  g.d.forEach(function (d, i) {
    var to = d[2] === id ? d[3] : d[3] === id ? d[2] : null, e = far(d[0], d[1]); if (!to || e > 14 || id === 'balcony' && e > door && !clear(h, me, snap(h, [d[0], d[1]]))) return; var r = h[to];
    o.push(['d' + i, to === 'out' ? 'Corridor' : r.name, '', d[0], d[1], 1.25, to === 'out' ? goOut : function () { walkTo(to); }]);
  });
  return o;
}
function guides(dt) {
  var box = $('#guides'), h = S.home, on = S.view === 'room' && h && !S.busy && !S.sight && !(fly && fly.walk) && !touring; box.classList.toggle('on', !!on); body.classList.toggle('walking', S.view === 'room' && !!(touring || fly && fly.walk || PADS.held === 'auto')); if (!on) { GUIDE.t = 0; return; }
  var me = loc(h, cam.position); GUIDE.t -= dt; if (GUIDE.t <= 0 || !GUIDE.me || GUIDE.h !== h || Math.hypot(GUIDE.me[0] - me[0], GUIDE.me[1] - me[1]) > .4) {
    GUIDE.t = .3; GUIDE.me = me; GUIDE.h = h; GUIDE.card = $('#room').getBoundingClientRect(); var list = ways(h, me), key = h.id + '|' + list.map(function (w) { return w[0] + w[1] + (w[2] ? 1 : 0); }).join('|'); GUIDE.list = list;
    if (key !== GUIDE.key) { GUIDE.key = key; var old = {}; [].forEach.call(box.children, function (b) { old[b.dataset.k] = b; }); list.forEach(function (w, i) { var k = h.id + w[0], b = old[k], t = '<i></i>' + (w[1] ? '<b>' + esc(w[1]) + w[2] + '</b>' : ''); delete old[k]; if (!b) { b = document.createElement('button'); b.type = 'button'; b.dataset.k = k; b.style.setProperty('--n', (i % 4) * -.35 + 's'); } if (b.innerHTML !== t) b.innerHTML = t; b.className = w[5] < .5 ? 'spot' : ''; b.setAttribute('aria-label', 'Walk to ' + (w[1] || 'this point')); box.appendChild(b); }); Object.keys(old).forEach(function (k) { old[k].remove(); }); }
  }
  /* where each stands on the screen; near ones win the space, and if none is in view the nearest waits at the edge */
  var w = innerWidth, H = innerHeight, k = small(), top = 86, low = H - (k ? 240 : 84), lf = k ? 34 : 40, rt = w - (k ? 34 : 176), used = [], any = false, near = null, at = me, el = box.children, R0 = GUIDE.card, over = function (x, y, W) { return x - W / 2 < R0.left + Math.min(R0.width, k ? 190 : 420) && y > R0.top - 6 ? R0.top - 6 : y; };      // above the room's name, never on it
  GUIDE.list.map(function (g, i) { return { g: g, b: el[i], far: Math.hypot(g[3] - at[0], g[4] - at[1]) }; }).sort(function (a, b) { return a.far - b.far; }).forEach(function (e) {
    if (!e.b) return; var g = e.g, p = out(h, g[3], g[5], g[4]), c = p.clone().applyMatrix4(cam.matrixWorldInverse), ok = c.z < -.25, x = 0, y = 0; if (ok) { p.project(cam); x = (p.x + 1) / 2 * w; y = (1 - p.y) / 2 * H; ok = x > lf && x < rt && y > top - 200; }
    var W = e.b.offsetWidth || 60, tall = e.b.offsetHeight || 60; if (ok) { y = clamp(y, top + tall, low); x = clamp(x, W / 2 + 8, w - W / 2 - 8); y = over(x, y, W); ok = !used.some(function (u) { return Math.abs(u[0] - x) < (u[2] + W) / 2 + 4 && y - tall < u[1] && u[1] - u[3] < y; }); } any = any || ok; if (!near || !near.c) near = near || { e: e, c: c };
    if (ok) { used.push([x, y, W, tall]); put(e.b, x, y, clamp(1.12 - e.far * .03, .78, 1)); e.b.classList.remove('left', 'right'); } e.b.classList.toggle('on', ok);
  });
  if (!any && near) { var side = near.c.x < 0 ? 'left' : 'right', b = near.e.b, wd = b.offsetWidth / 2 + 12; b.classList.remove('left', 'right'); b.classList.add('on', side); var ex = side === 'left' ? wd : (k ? w : w - 130) - wd; put(b, ex, over(ex, H * .46, b.offsetWidth), 1); }
}
function put(b, x, y, s) { b.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px) translate(-50%,-100%) scale(' + s.toFixed(2) + ')'; }
function stroll(px, py) {       // click on the floor to go there
  var dr = doorAt(px, py); if (dr) return knock(dr); var h = S.home, g = h.g.position, ray = new T.Raycaster(); ray.setFromCamera(new T.Vector2(px / innerWidth * 2 - 1, 1 - py / innerHeight * 2), cam); var p = ray.ray.intersectPlane(new T.Plane(V(0, 1, 0), -g.y), V(0, 0, 0)); if (!p) return;
  var hit = ray.intersectObjects(h.g.children.filter(function (o) { return !/^glass/.test(o.name); }), false)[0]; if (hit && hit.distance < p.distanceTo(cam.position) - .5) return;
  if (p.distanceTo(cam.position) > 18) return; var to = loc(h, p), t0 = to, me = loc(h, cam.position); if (!inside(h, to[0], to[1])) { for (var s = .95; s > .1 && !inside(h, to[0], to[1]); s -= .05) to = [mix(me[0], t0[0], s), mix(me[1], t0[1], s)]; }
  strollTo(to);
}
function strollTo(to) {          // to an open spot of the floor
  var h = S.home, me = loc(h, cam.position); to = snap(h, to); var P = route(h, snap(h, me), to), L = 0; P.forEach(function (p, i) { if (i) L += Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]); }); if (L < .3) return;
  return flight({ points: relax(P).slice(1).map(function (p) { return out(h, p[0], EYE, p[1]); }), q: P.length > 2 ? dirQuat(yawTo({ x: P[P.length - 2][0], z: P[P.length - 2][1] }, { x: to[0], z: to[1] }) + h.g.rotation.y, 0) : dirQuat(look.yaw, look.pitch * .5), along: P.length > 2, walk: true, fov: cam.fov, time: .7 + L * .4 }).then(whereAmI);
}
function whereAmI() { var h = S.home; if (!h || S.view !== 'room') return; var b, d = 1e9, me = loc(h, cam.position); h.rooms.forEach(function (r) { var e = Math.min(Math.hypot(r.at[0] - me[0], r.at[1] - me[1]), Math.hypot(r.cam[0] - me[0], r.cam[2] - me[1]) + .4); if (e < d) { d = e; b = r; } }); if (b && b.id !== S.room) { S.room = b.id; ui(); scene.environment = roomEnv(h, b.id); } var u = shopAt(h, me), n = u ? u.n : null; if (n !== (S.shop || null)) { if (!u) ui(); shopCard(u); } }

/* ---------- input ---------- */
var ptr = {}, moved = 0, pinch = 0;
canvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });
function pan(dx, dy) { var k = 2 * orbit.r * Math.tan(cam.fov * Math.PI / 360) / innerHeight, c = Math.cos(orbit.th), s = Math.sin(orbit.th), v = dy / Math.max(.45, Math.cos(orbit.ph)); orbit.t.x += (-dx * c - v * s) * k; orbit.t.z += (dx * s - v * c) * k; bound(); }
canvas.addEventListener('pointerdown', function (e) { canvas.focus({ preventScroll: true }); try { canvas.setPointerCapture(e.pointerId); } catch (x) {} ptr[e.pointerId] = { x: e.clientX, y: e.clientY, b: e.button === 2 || e.button === 1 || e.shiftKey }; moved = Object.keys(ptr).length > 1 ? 99 : 0; pinch = 0; orbit.vth = orbit.vph = look.vy = look.vp = 0; touched = true; idle = 0; canvas.classList.add('drag'); });
canvas.addEventListener('pointermove', function (e) {
  var p = ptr[e.pointerId]; if (!p) { if (e.pointerType === 'mouse' && !fly) { if (S.view === 'tower') pickFloor(e.clientX, e.clientY); else if (S.view === 'floor') pickUnit(e.clientX, e.clientY); else if (S.view === 'room' && S.home.hall) doorTip(e.clientX, e.clientY); } return; }
  var dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; moved += Math.abs(dx) + Math.abs(dy); idle = 0; var ids = Object.keys(ptr);
  if (ids.length > 1) { var a = ptr[ids[0]], b = ptr[ids[1]], d = Math.hypot(a.x - b.x, a.y - b.y); if (pinch && !fly) zoom(pinch / d); pinch = d; if (S.view === 'floor' && !fly) pan(dx / 2, dy / 2); return; }
  if (fly && fly.walk && S.view === 'room' && moved >= 4) { var w = cam.fov / 60 * .0042 * (PHONE ? 1.4 : 1); fly.dy += dx * w; fly.dp = clamp(fly.dp + dy * w, -1.2, 1.2); return; }      // look around while walking
  if (fly || moved < 4) return; if (S.view === 'tower') hover(null); $('#tip').classList.remove('on');
  if (S.view === 'floor' && (S.flat || p.b)) return pan(dx, dy);
  if (S.view === 'room') { var k = cam.fov / 60 * .0042 * (PHONE ? 1.4 : 1); look.vy = dx * k; look.vp = dy * k; look.yaw += look.vy; look.pitch = clamp(look.pitch + look.vp, -1.2, 1.2); }
  else { orbit.vth = -dx * .005; orbit.vph = -dy * .004; orbit.th += orbit.vth; orbit.ph += orbit.vph; bound(); }
});
function up(e) { if (!ptr[e.pointerId]) return; delete ptr[e.pointerId]; pinch = 0; if (!Object.keys(ptr).length) canvas.classList.remove('drag'); if (moved < 7 && e.type === 'pointerup' && S.view === 'room' && halt()) return; if (moved < 7 && e.type === 'pointerup' && !fly) { if (S.view === 'tower') { var f = pickFloor(e.clientX, e.clientY, true); if (f) openFloor(f.id); } else if (S.view === 'room') { if (!S.sight) stroll(e.clientX, e.clientY); } else if (S.view === 'plan') pickRoom(e.clientX, e.clientY); else if (S.view === 'floor') { var u = pickUnit(e.clientX, e.clientY, true); if (u && u !== S.unit) choose(u.n); } } }
canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up); canvas.addEventListener('pointerleave', function () { hover(null); });
canvas.addEventListener('wheel', function (e) { e.preventDefault(); zoom(Math.exp(clamp(e.deltaY, -120, 120) * .0011)); }, { passive: false });
function zoom(k) { idle = 0; if (fly) return; if (S.view === 'room') { cam.fov = clamp(cam.fov * k, S.sight ? 8 : 30, fit(80)); cam.updateProjectionMatrix(); } else { orbit.r *= k; bound(); } }
function bound() {
  if (S.view === 'plan') { var b = planOrbit(S.home).r; orbit.r = clamp(orbit.r, b * .5, b * 1.35); orbit.ph = clamp(orbit.ph, .05, 1.25); }
  else if (S.view === 'floor' && F) { orbit.r = clamp(orbit.r, 11, narrow() ? 190 : 125); if (S.flat) { orbit.ph = .002; orbit.th = 0; orbit.vth = orbit.vph = 0; } else orbit.ph = clamp(orbit.ph, .05, 1.30); orbit.t.x = clamp(orbit.t.x, F.fit[0] - 13, F.fit[2] + 3); orbit.t.z = clamp(orbit.t.z, F.fit[1] - 53, F.fit[3] - 38); }
  else { orbit.r = clamp(orbit.r, 58, 230); orbit.ph = clamp(orbit.ph, .12, 1.50); }
}
var BODY = [[8.2, 4.1], [20.3, 4.1], [20.3, 0], [46.6, 0], [48.6, -3.4], [53, -4.8], [57.4, -3.4], [59.3, 0], [64.6, 40.8], [37.1, 40.8], [18, 38.3], [2.3, 15.3], [.6, 9.8], [2.6, 5.8]];
function pickFloor(x, y, quiet) {       // which wall of the building is under the pointer, and how high up
  if (body.classList.contains('info')) return null; var r = new T.Raycaster(); r.setFromCamera(new T.Vector2(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2), cam); var o = r.ray.origin, d = r.ray.direction, t = 1e9, h = null, hit = false, n = BODY.length, px = o.x, py = -o.z, dx = d.x, dy = -d.z;
  BODY.forEach(function (a, i) { var b = BODY[(i + 1) % n], ex = b[0] - a[0], ey = b[1] - a[1], q = dx * ey - dy * ex; if (Math.abs(q) < 1e-9) return; var s = ((a[0] - px) * ey - (a[1] - py) * ex) / q, u = ((a[0] - px) * dy - (a[1] - py) * dx) / q, z = o.y + d.y * s; if (s > 0 && s < t && u >= 0 && u <= 1 && z > 0 && z < 40) { t = s; h = z; } });
  var s = (36.2 - o.y) / d.y; if (s > 0 && s < t) { var X = px + dx * s, Y = py + dy * s; BODY.forEach(function (a, i) { var b = BODY[(i + 1) % n]; if ((a[1] > Y) !== (b[1] > Y) && X < (b[0] - a[0]) * (Y - a[1]) / (b[1] - a[1]) + a[0]) hit = !hit; }); if (hit) h = 37; }
  var f = h === null ? null : CFG.floors.filter(function (q) { return h >= q.y0 && h < q.y1; })[0] || null; if (!quiet) hover(f, x, y); return f;
}
function pickRoom(x, y) { var h = S.home, g = h.g.position, r = new T.Raycaster(); r.setFromCamera(new T.Vector2(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2), cam); var p = r.ray.intersectPlane(new T.Plane(V(0, 1, 0), -g.y - .5), V(0, 0, 0)); if (!p) return; var b, d = 3.2, w = loc(h, p); h.rooms.forEach(function (q) { var e = Math.hypot(q.at[0] - w[0], q.at[1] - w[1]); if (e < d) { d = e; b = q; } }); if (b) walkTo(b.id); }
var MOVE = { ArrowUp: 'f', KeyW: 'f', ArrowDown: 'b', KeyS: 'b', ArrowLeft: 'tl', ArrowRight: 'tr', KeyA: 'l', KeyD: 'r' };
addEventListener('keydown', function (e) { if (e.key === 'Escape') { if (S.view === 'room') plan(); else if (S.view === 'plan') leave(true); else if (S.view === 'floor') { if (S.unit) choose(null); else toTower(); } else closeInfo(); } if (/INPUT|BUTTON|A/.test(document.activeElement.tagName) && document.activeElement !== canvas && !/^Key/.test(e.code)) return; if (MOVE[e.code] && !e.ctrlKey && !e.metaKey) { if (S.view === 'room') { e.preventDefault(); if (touring || fly && fly.walk) halt(); if (PADS.held) { PADS.held = null; keys = {}; } } keys[MOVE[e.code]] = 1; idle = 0; } else if (e.code === 'Space' && S.view === 'room') { e.preventDefault(); halt(); } });
addEventListener('keyup', function (e) { if (MOVE[e.code]) { delete keys[MOVE[e.code]]; whereAmI(); } }); addEventListener('blur', function () { keys = {}; PADS.held = null; });
$('#panel').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; if (b.dataset.r) walkTo(b.dataset.r); else if (b.dataset.u) swap(b.dataset.u); else if (b.dataset.f) openFloor(b.dataset.f); else if (b.dataset.n) choose(+b.dataset.n); else if (b.dataset.k) { S.kind = S.kind === b.dataset.k ? null : b.dataset.k; tint(); floorPanel(true); marks(); } else if (b.dataset.st) { S.st = S.st === b.dataset.st ? null : b.dataset.st; tint(); floorPanel(true); marks(); } else if (b.dataset.go) { var go2 = b.dataset.go.split('|'); jump(go2[0], +go2[1]); } else if (b.dataset.a === '3d') flatten(false); else if (b.dataset.a === '2d') flatten(true); else if (b.dataset.a === 'in') stepInside(S.unit); else if (b.dataset.a === 'roof') walkRoof(S.floor); else if (b.dataset.a === 'hall') walkFloor(); else if (b.dataset.a === 'none') choose(null); else if (b.dataset.a === 'exit') toTower(); else if (b.dataset.a === 'floor') leave(true); else if (b.dataset.a === 'close') closeInfo(); });
$('#roomunit').addEventListener('click', async function (e) { var b = e.target.closest('button'), n; if (!b || S.busy || fly) return; n = +b.dataset.shop; touring = 0; await leave(true); choose(n); });
$('#strip').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { halt(); walkTo(b.dataset.r); } });
$('#plan').addEventListener('click', function () { plan(); }); $('#out').addEventListener('click', goOut); $('#tour').addEventListener('click', tour); $('#halt').addEventListener('click', halt);
$('#guides').addEventListener('click', function (e) { var b = e.target.closest('button'), i = b ? [].indexOf.call($('#guides').children, b) : -1, g = GUIDE.list[i]; if (!g || S.busy || fly && !fly.walk) return; halt(); $('#tip').classList.remove('on'); g[6](); });
/* the touch pad: hold an arrow to walk or turn. A short tap on forward keeps walking until Stop or a wall */
$('#pad').addEventListener('pointerdown', function (e) { var b = e.target.closest('button'), m = b && b.dataset.m; if (!m) return; e.preventDefault(); try { b.setPointerCapture(e.pointerId); } catch (x) {} var auto = PADS.held === 'auto'; if (m === 'stop' || S.busy) { halt(); return; } if (touring || fly && fly.walk) halt(); if (auto && (m === 'f' || m === 'b')) { halt(); PADS.t = -1e9; if (m === 'f') return; } keys[m] = 1; if (!(auto && m[0] === 't')) PADS.held = 'hold'; PADS.t = performance.now(); idle = 0; });
function padUp(e) { var b = e.target.closest('button'), m = b && b.dataset.m; if (!m || m === 'stop' || !keys[m]) return; if (m === 'f' && PADS.held === 'hold' && e.type === 'pointerup' && performance.now() - PADS.t < 280) { PADS.held = 'auto'; PADS.still = 0; return; } delete keys[m]; if (PADS.held === 'hold' && !Object.keys(keys).length) PADS.held = null; whereAmI(); }
$('#pad').addEventListener('pointerup', padUp); $('#pad').addEventListener('pointercancel', padUp); $('#pad').addEventListener('contextmenu', function (e) { e.preventDefault(); });
$('#pad').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b || e.detail) return; var m = b.dataset.m; if (m === 'stop' || PADS.held === 'auto') return halt(); if (touring || fly && fly.walk) halt(); if (m === 'f') { keys.f = 1; PADS.held = 'auto'; PADS.still = 0; } else if (m[0] === 't') look.yaw += m === 'tl' ? .4 : -.4; });      // from the keyboard
$('#sights').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) behold(b.dataset.s); });
$('#home').addEventListener('click', function () { if (S.home) leave(); else if (S.view === 'floor') toTower(); else closeInfo(); });
$('#above').addEventListener('click', function () { if (S.view !== 'tower' || fly) return; var up = orbit.ph > .7, o = towerOrbit(); touched = true; if (up) { o.ph = .36; o.th = .12; o.r = narrow() ? 190 : 150; o.t = V(33, 12, -14); } body.classList.toggle('high', up); go(o, towerFov(), 2.4); $('#above').textContent = up ? 'View from the road' : 'View from above'; }); $('#book').href = CFG.bookUrl;
document.addEventListener('error', function (e) { if (e.target.tagName === 'IMG') e.target.style.visibility = 'hidden'; }, true);

/* ---------- frame ---------- */
var TOWERHINT = 'Drag to turn the building. Choose a floor to step inside.', last = 0, slow = 0, frames = 0;
function size() {
  var w = innerWidth, h = innerHeight; R.setPixelRatio(DPR); R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
  if (!PHONE && !composer && opt('fx') !== '0') { var t = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: 4 }); composer = new T.EffectComposer(R, t); composer.addPass(new T.RenderPass(scene, cam)); bloom = new T.UnrealBloomPass(new T.Vector2(w, h), .20, .55, 1.15); composer.addPass(bloom); composer.addPass(new T.OutputPass()); }
  if (composer) { composer.setPixelRatio(DPR); composer.setSize(w, h); }
}
addEventListener('resize', function () { size(); if (!fly && S.view === 'plan') orbit = planOrbit(S.home); else if (!fly && S.view === 'floor' && !S.unit) orbit = floorOrbit(F, !!S.flat); else if (!fly && S.view === 'tower' && !touched) { orbit = towerOrbit(); cam.fov = towerFov(); cam.updateProjectionMatrix(); } });
function step(dt) {
  CLOCK.value += dt; idle += dt;
  if (lift) { lift.t = Math.min(1, lift.t + dt / 1.7); CUT.constant = mix(lift.a, lift.b, smooth(lift.t)); setDome(mix(lift.d, 0, smooth(lift.t * 1.6))); if (lift.t >= 1 || F || S.home) { if (!F) CUT.constant = 1000; lift = null; } }
  if (fly) { stepFly(dt); if (!fly) setLook(cam.quaternion); }
  else if (S.view === 'tower' || S.view === 'plan' || S.view === 'floor') {
    var held = Object.keys(ptr).length; if (!held) { orbit.th += orbit.vth; orbit.ph += orbit.vph; var k = Math.pow(.035, dt); orbit.vth *= k; orbit.vph *= k; if (S.view === 'tower' && !CALM && (idle > 5 || !touched) && !S.hot && !body.classList.contains('info')) orbit.th += dt * .022; }
    if (keys.tl || keys.l) orbit.th -= dt * .8; if (keys.tr || keys.r) orbit.th += dt * .8; bound(); cam.position.copy(orbitPos(orbit)); cam.lookAt(orbit.t);
  } else if (S.view === 'room') {
    if (!Object.keys(ptr).length) { look.yaw += look.vy; look.pitch = clamp(look.pitch + look.vp, -1.2, 1.2); var j = Math.pow(.004, dt); look.vy *= j; look.vp *= j; }
    if (keys.tl) look.yaw += dt * 1.3; if (keys.tr) look.yaw -= dt * 1.3; var fwd = (keys.f ? 1 : 0) - (keys.b ? 1 : 0), sd = (keys.r ? 1 : 0) - (keys.l ? 1 : 0);
    if (fwd || sd) { var h = S.home, v = (h.hall ? 2.8 : 1.9) * dt / Math.hypot(fwd, sd), at = loc(h, cam.position), x = at[0], z = at[1], yw = look.yaw - h.g.rotation.y, nx = x + v * (-Math.sin(yw) * fwd + Math.cos(yw) * sd), nz = z + v * (-Math.cos(yw) * fwd - Math.sin(yw) * sd); if (inside(h, nx, nz) || !inside(h, x, z)) { x = nx; z = nz; } else if (inside(h, nx, z)) x = nx; else if (inside(h, x, nz)) z = nz; var gone = Math.hypot(x - at[0], z - at[1]); at = out(h, x, 0, z); cam.position.x = at.x; cam.position.z = at.z; PADS.room = (PADS.room || 0) + dt; if (PADS.room > .4) { PADS.room = 0; whereAmI(); } if (PADS.held === 'auto') { PADS.still = gone < v * .25 ? PADS.still + dt : 0; if (PADS.still > .35) halt(); } }
    cam.quaternion.copy(dirQuat(look.yaw, look.pitch));
  }
  CUTSITE.constant = Math.max(CUT.constant, 6);
  var ex = S.home ? 1.55 : F && F.big && !S.flat ? 1.6 : .84; R.toneMappingExposure += (ex - R.toneMappingExposure) * Math.min(1, dt * 4);
  band.a.value += (band.want - band.a.value) * Math.min(1, dt * 9); band.l.opacity = band.a.value * .9; band.visible = band.a.value > .01 && !S.home;
}
function labels() {
  if (S.view !== 'plan' || !S.home) return; var e = $('#labels').children, v; S.home.rooms.forEach(function (r, i) { if (!e[i]) return; v = out(S.home, r.at[0], /^balcony/.test(r.id) ? .3 : 1.4, r.at[1]).project(cam); e[i].style.transform = 'translate(-50%,-50%) translate(' + ((v.x + 1) / 2 * innerWidth).toFixed(1) + 'px,' + ((1 - v.y) / 2 * innerHeight).toFixed(1) + 'px)'; });
}
function draw() { if (composer) composer.render(); else R.render(scene, cam); labels(); pins(); guides(Math.min(.1, CLOCK.value - (GUIDE.at || 0))); GUIDE.at = CLOCK.value; if (S.view === 'floor') placeMarks(); }
function frame(t) {
  requestAnimationFrame(frame); if (document.hidden) { last = t; return; } var raw = (t - last) / 1000; last = t; step(Math.min(raw, .05)); draw();
  /* lower the resolution on devices that cannot keep up */
  if (raw < .5 && ++frames > 40) { slow = slow * .96 + raw * .04; if (slow > .034 && DPR > .8) { DPR = Math.max(.8, DPR * .8); if (DPR < 1.1 && composer) { composer = null; PHONE = true; } size(); frames = 0; slow = 0; } }
}
async function start() {
  size(); floorList(); hint(TOWERHINT); var n = 0, tick = function () { $('.bar i').style.transform = 'scaleX(' + Math.min(1, ++n / 6) + ')'; };
  try { await world(tick); } catch (e) { console.error(e); return fail(typeof DecompressionStream === 'undefined' ? 'Please update your browser to see the walkthrough.' : 'The building did not load. Check your connection and refresh the page.'); }
  scene.environment = envSky; orbit = towerOrbit(); cam.fov = towerFov(); cam.updateProjectionMatrix();
  var o = Object.assign({}, orbit, { r: orbit.r * 1.3, th: orbit.th - .5, ph: orbit.ph - .18, t: orbit.t }); cam.position.copy(orbitPos(o)); cam.lookAt(o.t); tick(); view('tower');
  if (!opt('shot')) requestAnimationFrame(function (t) { last = t; frame(t); });      // ?shot=1 is driven by the screenshot script
  var f = opt('floor'); if (f && floorBy(f)) { S.busy = false; var F0 = floorBy(f); if (F0.homes && CFG.homes[opt('unit')]) enter(F0, opt('unit'), opt('room')); else if (+opt('apt')) { jump(f, +opt('apt')); } else openFloor(f); } else go(orbit, towerFov(), 4.5);
  if (window.SOUK_LIVE) { SOUK_LIVE.on(restock); restock(); }
  setTimeout(function () { home('bed1').catch(function () {}); }, 4000);
}
window.SOUK_VIEWER = { look: look, behold: behold, halt: halt, get GUIDE() { return GUIDE; }, get turned() { return fly ? fly.dy : 0; }, get touring() { return !!touring; }, guides: guides, ways: ways, get SITE() { return SITE; }, T: T, loc: loc, out: out, walkFloor: walkFloor, walkRoof: walkRoof, knock: knock, goOut: goOut, doorAt: doorAt, get STOREY() { return STOREY; }, choose: choose, flatten: flatten, stepInside: stepInside, toTower: toTower, CUT: CUT, get F() { return F; }, S: S, cam: cam, R: R, scene: scene, W: W, homes: homes, enter: enter, walkTo: walkTo, plan: plan, openFloor: openFloor, clear: clear, inside: inside, route: route, snap: snap, home: home, roomQuat: roomQuat, step: step, draw: draw, setDome: setDome, get flying() { return !!fly; }, get orbit() { return orbit; } };
start();
})();
