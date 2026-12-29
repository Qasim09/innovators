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
  return scripts[name] = new Promise(function (ok, no) {
    if (window.SOUK[name]) return ok(window.SOUK[name]);
    var s = document.createElement('script'); s.src = 'data/' + name + '.js'; s.onload = function () { var d = window.SOUK[name]; delete window.SOUK[name]; s.remove(); d ? ok(d) : no(new Error(name)); };
    s.onerror = function () { delete scripts[name]; no(new Error('Could not load ' + name)); }; document.head.appendChild(s);
  });
}
function bytes(b64) { var s = atob(b64), n = s.length, a = new Uint8Array(n); for (var i = 0; i < n; i++) a[i] = s.charCodeAt(i); return a; }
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
function image(b64, type) { return new Promise(function (ok, no) { var im = new Image(); im.onload = function () { ok(im); }; im.onerror = function () { no(new Error('image')); }; im.src = 'data:' + type + ';base64,' + b64; }); }
function shrink(im, max) { var m = Math.max(im.width, im.height); if (m <= max) return im; var c = document.createElement('canvas'); c.width = im.width * max / m; c.height = im.height * max / m; c.getContext('2d').drawImage(im, 0, 0, c.width, c.height); return c; }
async function lightmap(name) {
  var t = new T.Texture(shrink(await image(await load(name + '_lm'), 'image/webp'), Math.min(MAXTEX, PHONE ? 2048 : 4096)));
  t.colorSpace = T.SRGBColorSpace; t.channel = 1; t.generateMipmaps = false; t.minFilter = T.LinearFilter; t.needsUpdate = true; return t;
}

/* ---------- renderer ---------- */
var canvas = $('#gl'), R, scene = new T.Scene(), cam = new T.PerspectiveCamera(45, 1, .05, 4200), MAXTEX = 4096, composer, bloom, DPR = Math.min(devicePixelRatio || 1, PHONE ? 1.75 : 2);
try { R = new T.WebGLRenderer({ canvas: canvas, antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: !!opt('shot') }); } catch (e) { fail('This device cannot show 3D graphics. Please try another browser.'); return; }
MAXTEX = R.capabilities.maxTextureSize; R.toneMapping = T.AgXToneMapping; R.toneMappingExposure = .84; R.info.autoReset = true;
var WARM = new T.Color('#0a201d'), HAZE = new T.Color(.36, .30, .325);
scene.background = WARM; scene.fog = new T.Fog(HAZE, 260, 2300);

/* ---------- materials ---------- */
var TEX = {}, exterior = [], envSky;
async function textures() {
  var d = await load('tex'), max = R.capabilities.getMaxAnisotropy();
  await Promise.all(Object.keys(d).map(async function (k) { var t = new T.Texture(await image(d[k].d, d[k].jpg ? 'image/jpeg' : 'image/webp')); t.colorSpace = T.SRGBColorSpace; if (k !== 'sky') { t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(1 / d[k].s[0], 1 / d[k].s[1]); t.anisotropy = Math.min(8, max); } t.needsUpdate = true; TEX[k] = t; }));
}
/* name: [colour, roughness, metalness, texture, reflection] */
var MATS = {
  wall: ['#e6e0d6', .95, 0, 'plaster'], accent: ['#b7a48c', .9, 0, 'plaster'], ceil: ['#efe9df', .95, 0], ceil2: ['#efe9df', .95, 0], floor: ['#b59a7c', .42, 0, 'oak'], deck: ['#80604a', .7, 0, 'deck'], tile: ['#cfc7ba', .22, 0, 'tile'], tiled: ['#a89d8e', .28, 0, 'tile'],
  walnut: ['#735540', .48, 0, 'wood'], walnutd: ['#46352a', .5, 0, 'wood'], wood_c: ['#b0906e', .6, 0, 'wood'], panel: ['#cdbfae', .5, 0, 'cloth'], plaster: ['#ddd3c5', .9, 0, 'plaster'], cream: ['#d8cdbd', .4, 0], marble: ['#e6dfd6', .14, 0, 'marble'], boucle: ['#d9cfc0', 1, 0, 'boucle'], linen: ['#e9e3d8', 1, 0, 'cloth'], taupe: ['#8d7a68', 1, 0, 'cloth'],
  olive: ['#6b6a48', 1, 0, 'cloth'], green: ['#1f4438', .75, 0, 'cloth'], rust: ['#a3522b', 1, 0, 'cloth'], grey: ['#77706a', 1, 0, 'cloth'], charcoal: ['#34322f', .85, 0], sand: ['#bfae93', 1, 0, 'cloth'], rug: ['#cbbfae', 1, 0, 'rug'], rugc: ['#cbbfae', 1, 0, 'rug'], canvas: ['#e8dfd0', 1, 0, 'cloth'], curtain: ['#efe8dc', 1, 0, 'cloth'],
  blackm: ['#1b1a19', .45, .2], blackm_c: ['#1b1a19', .45, .2], brass: ['#d9a75e', .26, 1], brass_c: ['#d9a75e', .26, 1], chrome: ['#dddddd', .1, 1], steel: ['#8f9091', .34, .65], tv: ['#0c0c0d', .12, 0], sinkd: ['#4c4c4c', .35, .5], mirror: ['#e4e8e7', .02, 1], ceramic: ['#efece6', .25, 0], white: ['#ece7de', .55, 0], rattan: ['#a87b4e', .8, 0, 'cloth'], soil: ['#2f241b', 1, 0],
  tw_white: ['#ebe7df', .62, 0], white2: ['#d9d4ca', .7, 0], dark: ['#2f2d2c', .5, 0], dark2: ['#46423f', .6, 0], slab: ['#3a3735', .55, 0], soffit: ['#a5835f', .7, 0, 'wood'], roofl: ['#c9c0b2', .9, 0, 'paving'], grass: ['#5b7038', 1, 0, 'grass'], paving: ['#b3a491', .75, 0, 'paving'], brick: ['#9a6650', .85, 0, 'brick'], road: ['#4a4a4c', .9, 0, 'road'], kerb: ['#b9b4aa', .9, 0], line: ['#e6e2d6', .9, 0],
  rock: ['#8f8678', 1, 0], screen: ['#22282a', .2, 0], car1: ['#16181b', .18, .4], car2: ['#c9c9c6', .2, .3], car3: ['#5b1f1d', .2, .3], carg: ['#0b0e11', .06, .2]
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
  vertexShader: 'varying vec3 P; varying vec3 N; void main(){ vec4 w = modelMatrix*vec4(position,1.); P = w.xyz; N = normal; gl_Position = projectionMatrix*viewMatrix*w; }',
  fragmentShader: [
    'uniform sampler2D sky; varying vec3 P; varying vec3 N;',
    'float h(vec2 p){ p = fract(p*vec2(.1031,.1030)); p += dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x); }',
    'vec3 env(vec3 d){ float u = atan(d.z,d.x)/6.28318+.5; float v = asin(clamp(d.y,-.2,1.))/3.14159+.5; vec3 s = texture2D(sky, vec2(u, 1.-(1.-v)*2048./1170.)).rgb; return s/(1.-.18*s)*(d.y<0.?.45:1.); }',
    'void main(){',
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
  if (/^(win|podwin)c?$/.test(name)) { var u = { sky: { value: TEX.sky } }, df = {}; if (/^pod/.test(name)) df.SHOP = 1; if (/c$/.test(name)) df.CURVED = 1; return new T.ShaderMaterial({ uniforms: u, defines: df, vertexShader: windows.vertexShader, fragmentShader: windows.fragmentShader, side: T.DoubleSide }); }
  if (/^glass/.test(name)) { var g = glassy(name === 'glasst' ? .10 : .13); if (ctx.out) g.envMap = envSky; return g; }
  if (LEAF[name]) return new T.MeshBasicMaterial({ color: new T.Color(LEAF[name]).multiplyScalar(ctx.vs), vertexColors: true, side: T.DoubleSide });
  if (name === 'water' || name === 'pool') { var w = new T.MeshStandardMaterial({ color: name === 'pool' ? '#3d8f98' : '#142c29', roughness: .07, metalness: 0, lightMap: ctx.lm, lightMapIntensity: Math.PI * ctx.scale, envMap: envSky, envMapIntensity: 1.5 }); w.onBeforeCompile = function (s) { baked(s, true); s.uniforms.time = CLOCK; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 wP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nwP = position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 wP; uniform float time;').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nvec3 rp = vec3(sin(wP.x*2.3+time*.9+sin(wP.z*1.7))+.6*sin(wP.x*5.1-wP.z*3.2+time*1.4),0.,sin(wP.z*2.9-time*.8+sin(wP.x*2.1))+.6*sin(wP.z*6.3+wP.x*2.2-time*1.2))*.022; normal = normalize(normal+(viewMatrix*vec4(rp,0.)).xyz);'); }; w.customProgramCacheKey = function () { return 'water'; }; return w; }
  return surface(name, ctx.lm, ctx.scale, ctx.out);
}
var CLOCK = { value: 0 };
function build(head, ctx, group) { head.meshes.forEach(function (m) { var o = new T.Mesh(m.g, material(m.mat, ctx)); o.name = m.mat; o.matrixAutoUpdate = false; if (/^glass/.test(m.mat)) o.renderOrder = 5; else if (ctx.out) o.renderOrder = -20; group.add(o); }); return group; }
function cityMat(name, vs) {
  if (name === 'cbld') return new T.MeshBasicMaterial({ color: new T.Color(vs * 1.45, vs * 1.45, vs * 1.45), map: TEX.city, vertexColors: true });
  return new T.MeshBasicMaterial({ color: new T.Color(vs, vs, vs), vertexColors: true, side: T.DoubleSide });
}

/* ---------- world ---------- */
var W = { tower: new T.Group(), site: new T.Group(), trees: new T.Group(), city: new T.Group() }, sky, dome, band, homes = {};
Object.keys(W).forEach(function (k) { scene.add(W[k]); });
function makeSky() {
  var mat = new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, depthTest: false, uniforms: { sky: { value: TEX.sky } }, vertexShader: 'varying vec3 D; void main(){ D = position; vec4 p = projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position = p; }',
    fragmentShader: 'uniform sampler2D sky; varying vec3 D; void main(){ vec3 d = normalize(D); float u = atan(d.z,d.x)/6.28318530718+.5; float v = asin(d.y)/3.14159265359+.5; vec3 s = texture2D(sky, vec2(u, max(.002, 1.-(1.-v)*2048./1170.))).rgb; s = s/(1.-.18*s); s = mix(s, vec3(.36,.30,.325), smoothstep(.0,-.02,d.y)); gl_FragColor = vec4(s,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  sky = new T.Mesh(new T.SphereGeometry(1000, 48, 32), mat); sky.frustumCulled = false; sky.renderOrder = -50; scene.add(sky);
  var s = new T.Scene(), c = sky.clone(); s.add(c); var pm = new T.PMREMGenerator(R); envSky = pm.fromScene(s, .004, .1, 5000).texture; pm.dispose();
  /* emerald backdrop that closes in behind the floor plan */
  dome = new T.Mesh(new T.SphereGeometry(1, 32, 24), new T.ShaderMaterial({ side: T.BackSide, depthTest: false, depthWrite: false, blending: T.CustomBlending, uniforms: { a: { value: 0 } }, vertexShader: 'varying vec3 D; void main(){ D = position; gl_Position = projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position*10.,1.); }', fragmentShader: 'uniform float a; varying vec3 D; void main(){ float g = smoothstep(-1.,.4,normalize(D).y); gl_FragColor = vec4(mix(vec3(.0042,.0165,.0142),vec3(.012,.040,.034),g),a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' }));
  dome.frustumCulled = false; dome.renderOrder = -5; dome.visible = false; scene.add(dome);
}
function makeBand() {      // the gold outline that follows the pointer over the tower
  var o = 1.7, C = 9, L = 60, D = 33, k = o * .42, pts = [[C - k, -o], [L - C + k, -o], [L + o, C - k], [L + o, D + o], [-o, D + o], [-o, C - k]], n = 6, p = [], a = [], ix = [], e = [];
  pts.forEach(function (q, i) { var r = pts[(i + 1) % n], b = p.length / 3; [[q, 0], [r, 0], [r, 1], [q, 1]].forEach(function (s) { p.push(s[0][0], s[1], -s[0][1]); a.push(s[1]); }); ix.push(b, b + 1, b + 2, b, b + 2, b + 3); [0, 1].forEach(function (y) { e.push(q[0], y, -q[1], r[0], y, -r[1]); }); });
  var g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('h', new T.Float32BufferAttribute(a, 1)); g.setIndex(ix);
  var m = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: { a: { value: 0 } }, vertexShader: 'attribute float h; varying float H; void main(){ H = h; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'uniform float a; varying float H; void main(){ float e = pow(abs(H*2.-1.),6.); gl_FragColor = vec4(vec3(1.,.74,.40)*1.5, a*(.24+.50*e)); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  band = new T.Group(); band.add(new T.Mesh(g, m)); var lg = new T.BufferGeometry(); lg.setAttribute('position', new T.Float32BufferAttribute(e, 3)); var lm = new T.LineBasicMaterial({ color: '#ffd9a0', transparent: true, opacity: 0 }); band.add(new T.LineSegments(lg, lm)); band.a = m.uniforms.a; band.l = lm; band.want = 0; band.visible = false; band.renderOrder = 6; scene.add(band);
}
async function world(tick) {
  await textures(); tick(); makeSky(); makeBand();
  await Promise.all([
    Promise.all([geo('tower'), lightmap('tower')]).then(function (r) { build(r[0], { out: 1, lm: r[1], scale: r[0].meta.scale }, W.tower); tick(); }),
    Promise.all([geo('site'), lightmap('site')]).then(function (r) { build(r[0], { out: 1, lm: r[1], scale: r[0].meta.scale }, W.site); tick(); }),
    geo('trees').then(function (r) { build(r, { out: 1, vs: r.meta.vs }, W.trees); tick(); }),
    geo('city').then(function (r) { r.meshes.forEach(function (m) { var o = new T.Mesh(m.g, cityMat(m.mat, r.meta.vs)); o.renderOrder = -30; o.matrixAutoUpdate = false; W.city.add(o); }); tick(); })
  ]);
}
var OX = { bed2: 25.0, bed1: 25.6, studio: 34.6 };     // where along the garden front each home sits
function home(id) {
  if (homes[id]) return homes[id];
  return homes[id] = Promise.all([geo(id), lightmap(id), geo(id + '_leaf')]).then(function (r) {
    var g = new T.Group(), m = r[0].meta; build(r[0], { lm: r[1], scale: m.scale }, g); build(r[2], { vs: r[2].meta.vs }, g);
    var h = { id: id, g: g, m: m, ceil: g.children.filter(function (o) { return CEIL.test(o.name); }), rooms: m.rooms, env: {} }; m.rooms.forEach(function (q) { h[q.id] = q; }); h.floor = bytes(m.walk.b); g.visible = false; scene.add(g); return h;
  }).catch(function (e) { delete homes[id]; throw e; });
}
function roomEnv(h, id) {        // what glossy surfaces reflect, captured once from the middle of each room
  if (!h.env[id]) {
    var q = h[id], t = new T.WebGLCubeRenderTarget(256, { type: T.HalfFloatType }), c = new T.CubeCamera(.05, 3000, t), was = { t: W.tower.visible, c: h.ceil[0].visible, d: dome.visible, g: h.g.visible, e: scene.environment };
    h.g.visible = true; W.tower.visible = false; dome.visible = false; band.visible = false; h.ceil.forEach(function (o) { o.visible = true; }); scene.environment = envSky;
    c.position.set(mix(q.cam[0], q.look[0], .45), 1.35, mix(q.cam[2], q.look[2], .45)).add(h.g.position); scene.add(c); c.update(R, scene); scene.remove(c);
    var pm = new T.PMREMGenerator(R); h.env[id] = pm.fromCubemap(t.texture).texture; pm.dispose(); t.dispose();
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
    fly = { c: P.length > 1 ? new T.CatmullRomCurve3(P, false, 'centripetal') : null, p: P[P.length - 1], q0: cam.quaternion.clone(), q1: o.q, f0: cam.fov, f1: o.fov, T: CALM ? .35 : o.time, t: 0, along: o.along && P.length > 1, at: (o.at || []).slice(), done: done, ease: o.ease || smooth, step: o.step };
  });
}
function stepFly(dt) {
  var f = fly; f.t = Math.min(1, f.t + dt / f.T); var s = f.ease(f.t);
  while (f.at.length && f.t >= f.at[0][0]) f.at.shift()[1]();
  if (f.c) f.c.getPointAt(clamp(s, 0, 1), cam.position); else cam.position.copy(f.p);
  if (f.along) { var a = f.c.getPointAt(clamp(s - .04, 0, .999)), b = f.c.getPointAt(clamp(s + .10, .001, 1)), w = dirQuat(yawTo(a, b), -.03), q = f.q0.clone().slerp(w, smooth(s / .22)); cam.quaternion.copy(q.slerp(f.q1, smooth((s - .62) / .38))); }
  else cam.quaternion.copy(f.q0).slerp(f.q1, s);
  cam.fov = mix(f.f0, f.f1, s); cam.updateProjectionMatrix(); if (f.step) f.step(s);
  if (f.t >= 1) { fly = null; f.done(true); }
}
function fit(fov) { return narrow() ? Math.min(92, 2 * Math.atan(Math.tan(fov * Math.PI / 360) * 1.42) * 180 / Math.PI) : fov; }
function towerFov() { return narrow() ? 58 : 40; }
function towerOrbit() { return { th: .66, ph: 1.485, r: narrow() ? 112 : 94, t: V(narrow() ? 34 : 34, narrow() ? 15 : 19, -10), vth: 0, vph: 0 }; }
function planOrbit(h, th) {       // fit the whole home into the part of the screen the panel leaves free
  var g = h.g.position, m = h.m, k = small(), o = { th: th || 0, ph: k ? .30 : .40, r: 14, t: V(g.x + m.W / 2, g.y + .8, g.z - (m.D - m.bal) / 2), vth: 0, vph: 0 }, c = new T.PerspectiveCamera(narrow() ? 46 : 36, innerWidth / innerHeight, .1, 100), P = [];
  [-.3, m.W + .3].forEach(function (x) { [m.bal + .2, -m.D - .3].forEach(function (z) { [-.2, m.H].forEach(function (y) { P.push(V(g.x + x, g.y + y, g.z + z)); }); }); });
  var w = innerWidth, H = innerHeight, box = k ? [14, 74, w - 14, H * .53] : [Math.max(24, w * .03), 92, w - 400, H - 62];
  for (var i = 0; i < 14; i++) {
    c.position.copy(orbitPos(o)); c.lookAt(o.t); c.updateMatrixWorld(true); var b = [1e9, 1e9, -1e9, -1e9]; P.forEach(function (p) { var v = p.clone().project(c), x = (v.x + 1) / 2 * w, y = (1 - v.y) / 2 * H; b[0] = Math.min(b[0], x); b[1] = Math.min(b[1], y); b[2] = Math.max(b[2], x); b[3] = Math.max(b[3], y); });
    o.r *= Math.max((b[2] - b[0]) / (box[2] - box[0]), (b[3] - b[1]) / (box[3] - box[1])); var pp = 2 * o.r * Math.tan(c.fov * Math.PI / 360) / H, R0 = V(1, 0, 0).applyQuaternion(c.quaternion), U = V(0, 1, 0).applyQuaternion(c.quaternion);
    o.t.addScaledVector(R0, ((b[0] + b[2]) - (box[0] + box[2])) / 2 * pp).addScaledVector(U, -((b[1] + b[3]) - (box[1] + box[3])) / 2 * pp);
  }
  return o;
}

/* ---------- screens ---------- */
function view(v) { S.view = v; body.dataset.view = v; idle = 0; }
function hint(t) { $('#hint').textContent = t; }
function veil(a, ms) { var e = $('#veil'); e.style.transition = 'opacity ' + ms + 'ms'; e.style.opacity = a; }
function outside(on) { ['tower', 'site', 'trees', 'city'].forEach(function (k) { W[k].visible = on; }); sky.visible = on; }
function ceiling(h, on) { h.ceil.forEach(function (o) { o.visible = on; }); h.g.children.forEach(function (o) { if (/^cap2?$/.test(o.name)) o.visible = !on; }); }
function setDome(a) { dome.material.uniforms.a.value = a; dome.visible = a > 0; outside(a < 1); W.tower.visible = a < 1 && !S.home; }
var floorBy = function (id) { return CFG.floors.filter(function (f) { return f.id === id; })[0]; };
function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }

function floorList() {
  $('#floors').innerHTML = CFG.floors.map(function (f) { return '<button data-f="' + f.id + '" aria-label="' + esc(f.name + ', ' + f.title) + '"><span>' + esc(f.title) + '</span><b>' + f.tag + '</b></button>'; }).join('');
  $('#floors').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) openFloor(b.dataset.f); });
  $('#floors').addEventListener('pointerover', function (e) { var b = e.target.closest('button'); if (b && e.pointerType === 'mouse') hover(floorBy(b.dataset.f)); }); $('#floors').addEventListener('pointerleave', function () { hover(null); });
}
function hover(f, x, y) {
  if (f && (S.view !== 'tower' || body.classList.contains('info'))) f = null;
  if (f !== S.hot) { S.hot = f; document.querySelectorAll('#floors button').forEach(function (b) { b.classList.toggle('on', !!f && b.dataset.f === f.id); }); if (f) { mark(f); $('#tip').innerHTML = '<b>' + esc(f.name) + '</b><span>' + esc(f.title) + (f.homes ? ', step inside' : '') + '</span>'; } else band.want = 0; canvas.classList.toggle('pick', !!f); }
  var tip = $('#tip'), on = !!f && x !== undefined; tip.classList.toggle('on', on); if (on) tip.style.transform = 'translate(' + Math.min(x + 18, innerWidth - 270) + 'px,' + Math.max(80, y - 26) + 'px)';
}
function mark(f) { band.position.y = f.y0; band.scale.y = f.y1 - f.y0; band.want = 1; }

function openFloor(id) {
  var f = floorBy(id); if (!f || S.busy) return; hover(null);
  if (f.homes) return enter(f, opt('unit') && f.homes.indexOf(opt('unit')) >= 0 ? opt('unit') : f.homes[0]);
  S.floor = f; body.classList.add('info'); mark(f); touched = true;
  $('#panel').className = ''; $('#panel').innerHTML = '<figure><img src="' + f.img + '" alt=""></figure><p class="fl">' + esc(f.name) + '</p><h2>' + esc(f.title) + '</h2><p>' + esc(f.text) + '</p><div class="row"><a class="cta" target="_blank" rel="noopener" href="' + esc(CFG.bookUrl) + '">Book a visit</a><button class="ghost" data-a="close">Back to tower</button></div><ul>' + f.list.map(function (l) { return '<li class="t">' + esc(l) + '</li>'; }).join('') + '</ul>'; $('#panel').scrollTop = 0;
  var roof = f.id === 'R', y = (f.y0 + f.y1) / 2, o = towerOrbit(); o.t = V(narrow() ? 32 : 38, roof ? 33 : mix(y, 16, .35), -12); o.r = roof ? 74 : 72; o.ph = roof ? .98 : 1.44; o.th = roof ? .30 : .50; if (narrow()) { o.r *= 1.3; o.t.y -= 14; }
  go(o, towerFov(), 2.2);
}
function go(o, fov, time) { orbit = o; var p = orbitPos(o); return flight({ points: [p], q: lookQuat(p, o.t), fov: fov, time: time }); }
function closeInfo() { if (!body.classList.contains('info')) return; body.classList.remove('info'); band.want = 0; S.floor = null; go(towerOrbit(), towerFov(), 2); }

async function enter(f, unit, room) {
  if (S.busy) return; S.busy = true; body.classList.add('busy'); body.classList.remove('info'); S.floor = f; mark(f); var h;
  try { h = await home(unit); } catch (e) { S.busy = false; body.classList.remove('busy'); band.want = 0; hint('That home did not load. Check your connection and try again.'); return; }
  body.classList.remove('busy'); h.g.position.set(OX[unit], f.y0 + .13, 1.2 * -1); h.g.updateMatrixWorld(true); h.env = {};
  var front = unit === 'bed2' ? h.bed1 : h.living, gx = OX[unit] + (unit === 'bed2' ? 2.2 : unit === 'bed1' ? 4.9 : 2.4), y = f.y0 + 1.75, g = h.g.position;
  view('fly'); band.want = 0;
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
function roomQuat(h, r) { var g = h.g.position; return lookQuat(V(r.cam[0] + g.x, r.cam[1] + g.y, r.cam[2] + g.z), V(r.look[0] + g.x, r.look[1] + g.y, r.look[2] + g.z)); }
function plan() {
  var h = S.home, a0 = dome.material.uniforms.a.value; touring = 0; S.room = null; ui(); view('plan'); ceiling(h, false); orbit = planOrbit(h); var p = orbitPos(orbit); hint('Drag to turn the plan. Choose a room to walk in.');
  var up = cam.position.clone(); up.y += 5; up.lerp(p, .25);
  return flight({ points: [up, p], q: lookQuat(p, orbit.t), fov: narrow() ? 46 : 36, time: 2.5, step: function (s) { setDome(clamp(mix(a0, 1, s * 2.2), 0, 1)); } });
}
function ui() {
  var f = S.floor, h = S.home; if (!h) return; var c = CFG.homes[h.id], src = function (r) { return 'img/r_' + h.id + '_' + r.id + '.jpg'; };
  $('#panel').className = 'home'; $('#panel').innerHTML = (f.homes.length > 1 ? '<div class="tabs">' + f.homes.map(function (u) { return '<button data-u="' + u + '" aria-pressed="' + (u === h.id) + '">' + esc(CFG.homes[u].short) + '</button>'; }).join('') + '</div>' : '') + '<p class="fl">' + esc(f.name + ', ' + f.title) + '</p><h2>' + esc(c.name) + '</h2><p class="ar">About ' + c.area + ' sq ft with balcony' + (f.count && f.count[h.id] ? '. ' + f.count[h.id] + ' on this floor' : '') + '</p><p class="ln">' + esc(c.line) + '</p><div class="row"><a class="cta" target="_blank" rel="noopener" href="' + esc(CFG.enquireUrl(c.name, f.name)) + '">Ask about this home</a><button class="ghost" data-a="tower">Back to tower</button></div><ul>' +
    h.rooms.map(function (r) { return '<li><button data-r="' + r.id + '"><img src="' + src(r) + '" alt="" loading="lazy"><span><b>' + esc(r.name) + '</b><small>' + esc(r.dims) + '</small></span></button></li>'; }).join('') + '</ul>';
  $('#strip').innerHTML = h.rooms.map(function (r) { return '<button data-r="' + r.id + '"' + (r.id === S.room ? ' class="on" aria-current="true"' : '') + '><img src="' + src(r) + '" alt=""><span>' + esc(r.name) + '</span></button>'; }).join('');
  $('#labels').innerHTML = h.rooms.map(function (r) { return '<div>' + esc(r.name) + '</div>'; }).join('');
  if (S.room) { var r = h[S.room]; $('#roomhome').textContent = c.name + ', ' + f.name; $('#roomname').textContent = r.name; $('#roomdims').textContent = r.dims; var on = $('#strip .on'); if (on && small()) on.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'smooth' }); }
}
async function swap(unit) {
  if (S.busy || !S.home || unit === S.home.id) return; S.busy = true; body.classList.add('busy'); var h; try { h = await home(unit); } catch (e) { S.busy = false; body.classList.remove('busy'); return; } body.classList.remove('busy');
  var v = $('#veil'); v.style.background = '#0a201d'; veil(1, 260); await wait(280); S.home.g.visible = false; S.home = h; h.env = {}; h.g.position.set(OX[unit], S.floor.y0 + .13, -1.2); h.g.updateMatrixWorld(true); setDome(0); scene.environment = roomEnv(h, h.living.id); setDome(1); h.g.visible = true; ceiling(h, false);
  orbit = planOrbit(h); cam.position.copy(orbitPos(orbit)); cam.quaternion.copy(lookQuat(cam.position, orbit.t)); ui(); veil(0, 420); setTimeout(function () { v.style.background = ''; }, 460); S.busy = false;
}
async function leave() {
  if (S.busy || !S.home) return; S.busy = true; touring = 0; var h = S.home, f = S.floor, v = $('#veil'); view('fly'); v.style.background = '#0a201d'; veil(1, 380); await wait(400);
  h.g.visible = false; S.home = null; S.room = null; S.floor = null; setDome(0); outside(true); scene.environment = envSky; cam.position.set(OX[h.id] + 6, f.y0 + 3, 26); cam.fov = 46; cam.quaternion.copy(lookQuat(cam.position, V(OX[h.id] + 3, f.y0 + 2, 0))); veil(0, 700); view('tower'); hint(TOWERHINT); S.busy = false;
  await go(towerOrbit(), towerFov(), 3); v.style.background = '';
}
var wait = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };

/* ---------- walking ---------- */
function inside(h, x, z) { var g = h.m.walk, i = Math.floor((x - g.x) / g.c), j = Math.floor((z - g.z) / g.c), k = j * g.w + i; return i >= 0 && j >= 0 && i < g.w && j < g.h && !!(h.floor[k >> 3] & (128 >> (k & 7))); }
function clear(h, a, b) { var n = Math.ceil(Math.hypot(a[0] - b[0], a[1] - b[1]) / .04); for (var i = 0; i <= n; i++) if (!inside(h, mix(a[0], b[0], i / n), mix(a[1], b[1], i / n))) return false; return true; }
function snap(h, p) {        // nearest open bit of floor
  if (inside(h, p[0], p[1])) return p; for (var r = .06; r < 3; r += .06) for (var a = 0; a < 24; a++) { var q = [p[0] + r * Math.cos(a * .2618), p[1] + r * Math.sin(a * .2618)]; if (inside(h, q[0], q[1])) return q; } return p;
}
function route(h, from, to) {       // shortest way through the doorways, keeping a little off the walls
  var g = h.m.walk, w = g.w, n = w * g.h, free = function (k) { return h.floor[k >> 3] & (128 >> (k & 7)); }, id = function (p) { return Math.floor((p[1] - g.z) / g.c) * w + Math.floor((p[0] - g.x) / g.c); }, at = function (k) { return [g.x + (k % w + .5) * g.c, g.z + (Math.floor(k / w) + .5) * g.c]; };
  if (!h.edge) { h.edge = new Float32Array(n); for (var k = 0; k < n; k++) { var c = 0; for (var d = 1; d < 5; d++) if (![k - d, k + d, k - d * w, k + d * w].every(function (q) { return q >= 0 && q < n && free(q); })) { c = (5 - d) * .7; break; } h.edge[k] = c; } }
  var A = id(from), B = id(to), D = new Float32Array(n).fill(1e9), P = new Int32Array(n).fill(-1), Qs = [[A]], N = [[1, 1], [-1, 1], [w, 1], [-w, 1], [w + 1, 1.41], [w - 1, 1.41], [1 - w, 1.41], [-1 - w, 1.41]]; D[A] = 0;
  for (var b = 0; b < Qs.length; b++) for (var q = Qs[b] || [], i = 0; i < q.length; i++) { var u = q[i]; if (Math.floor(D[u] * 2) < b) continue; if (u === B) { b = 1e9; break; } N.forEach(function (e) { var v = u + e[0]; if (v < 0 || v >= n || !free(v)) return; var c = D[u] + e[1] * (1 + h.edge[v]); if (c < D[v]) { D[v] = c; P[v] = u; var t = Math.floor(c * 2); (Qs[t] = Qs[t] || []).push(v); } }); }
  if (P[B] < 0) return [from, to]; var o = [to]; for (var z = P[B]; z !== A && z >= 0; z = P[z]) o.unshift(at(z)); o.unshift(from); return thin(h, o);
}
function thin(h, P) { var o = [P[0]], i = 0; while (i < P.length - 1) { var j = Math.min(P.length - 1, i + 26); while (j > i + 1 && !clear(h, P[i], P[j])) j--; o.push(P[j]); i = j; } return o; }
function relax(P) { var o = []; P.forEach(function (p, i) { if (i) { var a = P[i - 1], n = Math.floor(Math.hypot(p[0] - a[0], p[1] - a[1]) / .6); for (var k = 1; k <= n; k++) o.push([mix(a[0], p[0], k / (n + 1)), mix(a[1], p[1], k / (n + 1))]); } o.push(p); }); return o; }
async function walkTo(id) {
  var h = S.home, r = h && h[id]; if (!r || S.busy) return; var g = h.g.position, end = V(r.cam[0] + g.x, r.cam[1] + g.y, r.cam[2] + g.z), was = S.view; S.room = id; ui(); view('room'); hint(PHONE ? '' : 'Drag to look around. Click the floor or use the arrow keys to walk.');
  scene.environment = roomEnv(h, id);
  if (was === 'plan') {
    var a0 = dome.material.uniforms.a.value, over = V(end.x, g.y + 4.6, end.z + .8);
    return flight({ points: [cam.position.clone().lerp(over, .5).add(V(0, 1.2, 0)), over, V(end.x, g.y + 2.6, end.z + .1), end], q: roomQuat(h, r), fov: fit(r.fov), time: 2.7, step: function (s) { setDome(clamp(mix(a0, 0, (s - .35) * 2.4), 0, 1)); }, at: [[.80, function () { ceiling(h, true); setDome(0); }]] });
  }
  setDome(0); ceiling(h, true); var me = [cam.position.x - g.x, cam.position.z - g.z], aim = [r.cam[0], r.cam[2]], P = [me].concat(route(h, snap(h, me), snap(h, aim)), [aim]); var L = 0; P.forEach(function (p, i) { if (i) L += Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]); });
  return flight({ points: relax(P).slice(1).map(function (p, i, a) { return V(p[0] + g.x, i === a.length - 1 ? end.y : g.y + EYE, p[1] + g.z); }), q: roomQuat(h, r), fov: fit(r.fov), time: clamp(1.1 + L * .42, 1.5, 7), along: L > 1.6, ease: function (t) { return t * t * (3 - 2 * t); } });
}
var touring = 0;
async function tour() {
  if (touring) { touring = 0; $('#tour').textContent = 'Walk me through'; return; }
  var h = S.home, my = touring = Date.now(), i = Math.max(0, h.rooms.findIndex(function (r) { return r.id === S.room; })); $('#tour').textContent = 'Stop the walk';
  for (var n = 0; n < h.rooms.length && touring === my; n++) { i = (i + 1) % h.rooms.length; await walkTo(h.rooms[i].id); if (touring !== my) break; var t0 = performance.now(), y0 = look.yaw; while (touring === my && performance.now() - t0 < 2600) { if (!CALM) look.yaw = y0 + .16 * Math.sin((performance.now() - t0) / 2600 * Math.PI); await wait(16); } }
  if (touring === my) touring = 0; $('#tour').textContent = 'Walk me through';
}
function stroll(px, py) {       // click on the floor to go there
  var h = S.home, g = h.g.position, ray = new T.Raycaster(); ray.setFromCamera(new T.Vector2(px / innerWidth * 2 - 1, 1 - py / innerHeight * 2), cam); var p = ray.ray.intersectPlane(new T.Plane(V(0, 1, 0), -g.y), V(0, 0, 0)); if (!p) return;
  var hit = ray.intersectObjects(h.g.children.filter(function (o) { return !/^glass/.test(o.name); }), false)[0]; if (hit && hit.distance < p.distanceTo(cam.position) - .5) return;
  var to = [p.x - g.x, p.z - g.z], me = [cam.position.x - g.x, cam.position.z - g.z]; if (!inside(h, to[0], to[1])) { for (var s = .95; s > .1 && !inside(h, to[0], to[1]); s -= .05) to = [mix(me[0], p.x - g.x, s), mix(me[1], p.z - g.z, s)]; }
  to = snap(h, to); var P = route(h, snap(h, me), to), L = 0; P.forEach(function (p, i) { if (i) L += Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]); }); if (L < .3) return;
  flight({ points: relax(P).slice(1).map(function (p) { return V(p[0] + g.x, g.y + EYE, p[1] + g.z); }), q: P.length > 2 ? dirQuat(yawTo({ x: P[P.length - 2][0], z: P[P.length - 2][1] }, { x: to[0], z: to[1] }), 0) : dirQuat(look.yaw, look.pitch * .5), along: P.length > 2, fov: cam.fov, time: .7 + L * .4 }).then(whereAmI);
}
function whereAmI() { var h = S.home; if (!h || S.view !== 'room') return; var g = h.g.position, b, d = 1e9, me = [cam.position.x - g.x, cam.position.z - g.z]; h.rooms.forEach(function (r) { var e = Math.min(Math.hypot(r.at[0] - me[0], r.at[1] - me[1]), Math.hypot(r.cam[0] - me[0], r.cam[2] - me[1]) + .4); if (e < d) { d = e; b = r; } }); if (b && b.id !== S.room) { S.room = b.id; ui(); scene.environment = roomEnv(h, b.id); } }

/* ---------- input ---------- */
var ptr = {}, moved = 0, pinch = 0;
canvas.addEventListener('pointerdown', function (e) { canvas.focus({ preventScroll: true }); try { canvas.setPointerCapture(e.pointerId); } catch (x) {} ptr[e.pointerId] = { x: e.clientX, y: e.clientY }; moved = Object.keys(ptr).length > 1 ? 99 : 0; pinch = 0; orbit.vth = orbit.vph = look.vy = look.vp = 0; touched = true; idle = 0; if (touring) { touring = 0; } canvas.classList.add('drag'); });
canvas.addEventListener('pointermove', function (e) {
  var p = ptr[e.pointerId]; if (!p) { if (e.pointerType === 'mouse' && S.view === 'tower' && !fly) pickFloor(e.clientX, e.clientY); return; }
  var dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; moved += Math.abs(dx) + Math.abs(dy); idle = 0; var ids = Object.keys(ptr);
  if (ids.length > 1) { var a = ptr[ids[0]], b = ptr[ids[1]], d = Math.hypot(a.x - b.x, a.y - b.y); if (pinch) zoom(pinch / d); pinch = d; return; }
  if (fly || moved < 4) return; if (S.view === 'tower') hover(null);
  if (S.view === 'room') { var k = cam.fov / 60 * .0042 * (PHONE ? 1.4 : 1); look.vy = dx * k; look.vp = dy * k; look.yaw += look.vy; look.pitch = clamp(look.pitch + look.vp, -1.2, 1.2); }
  else { orbit.vth = -dx * .005; orbit.vph = -dy * .004; orbit.th += orbit.vth; orbit.ph += orbit.vph; bound(); }
});
function up(e) { if (!ptr[e.pointerId]) return; delete ptr[e.pointerId]; pinch = 0; if (!Object.keys(ptr).length) canvas.classList.remove('drag'); if (moved < 7 && e.type === 'pointerup' && !fly) { if (S.view === 'tower') { var f = pickFloor(e.clientX, e.clientY, true); if (f) openFloor(f.id); } else if (S.view === 'room') stroll(e.clientX, e.clientY); else if (S.view === 'plan') pickRoom(e.clientX, e.clientY); } }
canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up); canvas.addEventListener('pointerleave', function () { hover(null); });
canvas.addEventListener('wheel', function (e) { e.preventDefault(); zoom(Math.exp(clamp(e.deltaY, -120, 120) * .0011)); }, { passive: false });
function zoom(k) { idle = 0; if (fly) return; if (S.view === 'room') { cam.fov = clamp(cam.fov * k, 30, fit(80)); cam.updateProjectionMatrix(); } else { orbit.r *= k; bound(); } }
function bound() { if (S.view === 'plan') { var b = planOrbit(S.home).r; orbit.r = clamp(orbit.r, b * .5, b * 1.35); orbit.ph = clamp(orbit.ph, .05, 1.25); } else { orbit.r = clamp(orbit.r, 58, 150); orbit.ph = clamp(orbit.ph, .55, 1.52); } }
function pickFloor(x, y, quiet) {
  if (body.classList.contains('info')) return null; var r = new T.Raycaster(); r.setFromCamera(new T.Vector2(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2), cam); var o = r.ray.origin, d = r.ray.direction, t0 = 0, t1 = 1e9, lo = [-1, 0, -34], hi = [61, 40, 1];
  [0, 1, 2].forEach(function (i) { var c = 'xyz'[i], a = (lo[i] - o[c]) / d[c], b = (hi[i] - o[c]) / d[c]; t0 = Math.max(t0, Math.min(a, b)); t1 = Math.min(t1, Math.max(a, b)); });
  var f = null; if (t0 < t1) { var h = o.y + d.y * t0; f = CFG.floors.filter(function (q) { return h >= q.y0 && h < q.y1; })[0] || null; } if (!quiet) hover(f, x, y); return f;
}
function pickRoom(x, y) { var h = S.home, g = h.g.position, r = new T.Raycaster(); r.setFromCamera(new T.Vector2(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2), cam); var p = r.ray.intersectPlane(new T.Plane(V(0, 1, 0), -g.y - .5), V(0, 0, 0)); if (!p) return; var b, d = 3.2; h.rooms.forEach(function (q) { var e = Math.hypot(q.at[0] + g.x - p.x, q.at[1] + g.z - p.z); if (e < d) { d = e; b = q; } }); if (b) walkTo(b.id); }
var MOVE = { ArrowUp: 'f', KeyW: 'f', ArrowDown: 'b', KeyS: 'b', ArrowLeft: 'tl', ArrowRight: 'tr', KeyA: 'l', KeyD: 'r' };
addEventListener('keydown', function (e) { if (e.key === 'Escape') { if (S.view === 'room') plan(); else if (S.view === 'plan') leave(); else closeInfo(); } if (/INPUT|BUTTON|A/.test(document.activeElement.tagName) && document.activeElement !== canvas && !/^Key/.test(e.code)) return; if (MOVE[e.code] && !e.ctrlKey && !e.metaKey) { keys[MOVE[e.code]] = 1; idle = 0; touring = 0; if (S.view === 'room') e.preventDefault(); } });
addEventListener('keyup', function (e) { if (MOVE[e.code]) { delete keys[MOVE[e.code]]; whereAmI(); } }); addEventListener('blur', function () { keys = {}; });
$('#panel').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; if (b.dataset.r) walkTo(b.dataset.r); else if (b.dataset.u) swap(b.dataset.u); else if (b.dataset.a === 'tower') leave(); else if (b.dataset.a === 'close') closeInfo(); });
$('#strip').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { touring = 0; walkTo(b.dataset.r); } });
$('#plan').addEventListener('click', function () { plan(); }); $('#tour').addEventListener('click', tour);
$('#home').addEventListener('click', function () { if (S.home) leave(); else closeInfo(); }); $('#book').href = CFG.bookUrl;
document.addEventListener('error', function (e) { if (e.target.tagName === 'IMG') e.target.style.visibility = 'hidden'; }, true);

/* ---------- frame ---------- */
var TOWERHINT = 'Drag to turn the building. Choose a floor to step inside.', last = 0, slow = 0, frames = 0;
function size() {
  var w = innerWidth, h = innerHeight; R.setPixelRatio(DPR); R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
  if (!PHONE && !composer && opt('fx') !== '0') { var t = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: 4 }); composer = new T.EffectComposer(R, t); composer.addPass(new T.RenderPass(scene, cam)); bloom = new T.UnrealBloomPass(new T.Vector2(w, h), .20, .55, 1.15); composer.addPass(bloom); composer.addPass(new T.OutputPass()); }
  if (composer) { composer.setPixelRatio(DPR); composer.setSize(w, h); }
}
addEventListener('resize', function () { size(); if (!fly && S.view === 'plan') orbit = planOrbit(S.home); else if (!fly && S.view === 'tower' && !touched) { orbit = towerOrbit(); cam.fov = towerFov(); cam.updateProjectionMatrix(); } });
function step(dt) {
  CLOCK.value += dt; idle += dt;
  if (fly) { stepFly(dt); if (!fly) setLook(cam.quaternion); }
  else if (S.view === 'tower' || S.view === 'plan') {
    var held = Object.keys(ptr).length; if (!held) { orbit.th += orbit.vth; orbit.ph += orbit.vph; var k = Math.pow(.035, dt); orbit.vth *= k; orbit.vph *= k; if (S.view === 'tower' && !CALM && (idle > 5 || !touched) && !S.hot && !body.classList.contains('info')) orbit.th += dt * .022; }
    if (keys.tl || keys.l) orbit.th -= dt * .8; if (keys.tr || keys.r) orbit.th += dt * .8; bound(); cam.position.copy(orbitPos(orbit)); cam.lookAt(orbit.t);
  } else if (S.view === 'room') {
    if (!Object.keys(ptr).length) { look.yaw += look.vy; look.pitch = clamp(look.pitch + look.vp, -1.2, 1.2); var j = Math.pow(.004, dt); look.vy *= j; look.vp *= j; }
    if (keys.tl) look.yaw += dt * 1.3; if (keys.tr) look.yaw -= dt * 1.3; var fwd = (keys.f ? 1 : 0) - (keys.b ? 1 : 0), sd = (keys.r ? 1 : 0) - (keys.l ? 1 : 0);
    if (fwd || sd) { var h = S.home, g = h.g.position, v = 1.9 * dt / Math.hypot(fwd, sd), x = cam.position.x - g.x, z = cam.position.z - g.z, nx = x + v * (-Math.sin(look.yaw) * fwd + Math.cos(look.yaw) * sd), nz = z + v * (-Math.cos(look.yaw) * fwd - Math.sin(look.yaw) * sd); if (inside(h, nx, nz) || !inside(h, x, z)) { x = nx; z = nz; } else if (inside(h, nx, z)) x = nx; else if (inside(h, x, nz)) z = nz; cam.position.x = x + g.x; cam.position.z = z + g.z; }
    cam.quaternion.copy(dirQuat(look.yaw, look.pitch));
  }
  var ex = S.home ? 1.55 : .84; R.toneMappingExposure += (ex - R.toneMappingExposure) * Math.min(1, dt * 4);
  band.a.value += (band.want - band.a.value) * Math.min(1, dt * 9); band.l.opacity = band.a.value * .9; band.visible = band.a.value > .01 && !S.home;
}
function labels() {
  if (S.view !== 'plan' || !S.home) return; var e = $('#labels').children, g = S.home.g.position, v = V(0, 0, 0); S.home.rooms.forEach(function (r, i) { if (!e[i]) return; v.set(r.at[0] + g.x, g.y + (r.id === 'balcony' ? .3 : 1.4), r.at[1] + g.z).project(cam); e[i].style.transform = 'translate(-50%,-50%) translate(' + ((v.x + 1) / 2 * innerWidth).toFixed(1) + 'px,' + ((1 - v.y) / 2 * innerHeight).toFixed(1) + 'px)'; });
}
function draw() { if (composer) composer.render(); else R.render(scene, cam); labels(); }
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
  var f = opt('floor'); if (f && floorBy(f)) { S.busy = false; var F = floorBy(f); if (F.homes) enter(F, opt('unit') || F.homes[0], opt('room')); else openFloor(f); } else go(orbit, towerFov(), 4.5);
  setTimeout(function () { home('bed1').catch(function () {}); }, 4000);
}
window.SOUK_VIEWER = { S: S, cam: cam, R: R, scene: scene, W: W, homes: homes, enter: enter, walkTo: walkTo, plan: plan, openFloor: openFloor, clear: clear, inside: inside, route: route, snap: snap, home: home, roomQuat: roomQuat, step: step, draw: draw, setDome: setDome, get flying() { return !!fly; }, get orbit() { return orbit; } };
start();
})();
