/* =====================================================================
   Seventeen Villas · VR mode (vr.js)

   Adds a "VR" button to the 360° tour:
   · VR headset (Meta Quest, Pico, Apple Vision Pro): the tour opens inside
     the headset. Point at a ring and press the trigger (or pinch) to walk.
   · Phone in a VR box (Cardboard style): split-screen view that follows the
     phone's movement. Look at a ring for a moment to walk there.
   · Computer: a split-screen preview of what the VR box shows.
   In VR, look down at your feet for the menu: every scene, guided tour,
   voice guide and exit. The gold 3D cards open the renders and plans.

   Needs: index.html sets window.SVTOUR, then loads this file.
   Headsets and phones only allow VR on a secure address (https://…).
   No other files or libraries are needed.
   ===================================================================== */
(() => {
'use strict';
const T = window.SVTOUR;
if (!T || !T.S || !T.byId || !T.fetchPano) { console.warn('VR mode is off: index.html does not set window.SVTOUR.'); return; }

/* ---------- settings ---------- */
const DIST = 10;        // metres from the viewer to the rings and labels
const PANEL = 4.2;      // metres from the viewer to the menu and gallery
const DWELL = 1600;     // ms of looking at a ring before it is chosen (VR box, or a headset without controllers)
const GUIDE = 20000;    // ms per scene in the guided tour
const SNAP = Math.PI / 6;   // thumbstick turn, 30°
const PXM = 0.0052;     // metres per canvas pixel for rings, labels and 3D cards
const PPM = 400;        // canvas pixels per metre for menu and gallery panels
const BOX_FOV = 80;     // vertical field of view of each eye in a VR box, degrees

const TAU = Math.PI * 2, D2R = Math.PI / 180;
const $ = q => document.querySelector(q);
const lang = () => (T.lang ? T.lang() : 'en');
const VUR = {
  'VR': 'وی آر', 'VR headset / VR box': 'وی آر ہیڈسیٹ / وی آر باکس', 'View in VR headset / VR box': 'وی آر ہیڈسیٹ / وی آر باکس میں دیکھیں',
  'Menu': 'مینو', 'Exit VR': 'وی آر بند کریں', 'Guided tour': 'گائیڈڈ ٹور', 'Voice guide': 'آواز میں رہنمائی', 'Close': 'بند کریں',
  'Choose a place': 'جگہ منتخب کریں', 'Previous': 'پچھلا', 'Next': 'اگلا', 'Loading…': 'لوڈ ہو رہا ہے…', 'Could not load': 'لوڈ نہیں ہو سکا',
  'Preview here': 'یہاں پیش منظر دیکھیں', 'You are here': 'آپ یہاں ہیں',
  'VR button': 'وی آر بٹن', 'View the tour in a VR headset or a phone VR box': 'ٹور کو وی آر ہیڈسیٹ یا فون والے وی آر باکس میں دیکھیں',
  'Turn your phone sideways, then place it in the VR box.': 'فون کو لیٹا (افقی) کریں، پھر وی آر باکس میں رکھیں۔',
  'Look at a ring for a moment to walk there. Look down at your feet for the menu.': 'وہاں جانے کے لیے رنگ کو چند لمحے دیکھیں۔ مینو کے لیے اپنے پاؤں کی طرف دیکھیں۔',
  'Point at a ring and press the trigger, or pinch, to walk there. Look down at your feet for the menu.': 'رنگ کی طرف اشارہ کریں اور ٹریگر دبائیں (یا چٹکی بجائیں) وہاں جانے کے لیے۔ مینو کے لیے اپنے پاؤں کی طرف دیکھیں۔',
  'Rest the dot on a ring to walk there. Drag down to find the menu.': 'وہاں جانے کے لیے نقطہ رنگ پر رکھیں۔ مینو کے لیے نیچے کی طرف گھسیٹیں۔',
  'Drag to look around. The dot in the middle chooses what it rests on.': 'دیکھنے کے لیے گھسیٹیں۔ درمیان والا نقطہ جس چیز پر رکے، وہ کھل جاتی ہے۔',
  'Meta Quest, Pico or Apple Vision Pro: open this page in the headset’s web browser and press the VR button.': 'میٹا کویسٹ، پیکو یا ایپل ویژن پرو: یہ صفحہ ہیڈسیٹ کے ویب براؤزر میں کھولیں اور وی آر بٹن دبائیں۔',
  'Phone VR box: open this page on the phone, press the VR button, then place the phone in the box.': 'فون والا وی آر باکس: یہ صفحہ فون پر کھولیں، وی آر بٹن دبائیں، پھر فون باکس میں رکھیں۔',
  'VR needs a secure web address (https://). Put the tour on your website, then open it from there.': 'وی آر کے لیے محفوظ ویب ایڈریس (https://) ضروری ہے۔ ٹور کو اپنی ویب سائٹ پر رکھیں اور وہیں سے کھولیں۔',
  'Could not start VR': 'وی آر شروع نہیں ہو سکا', 'Motion access was declined': 'موشن کی اجازت نہیں ملی'
};
if (T.UR) for (const k in VUR) if (!(k in T.UR)) T.UR[k] = VUR[k];
const tr = s => (lang() === 'ur' && VUR[s]) || (T.tr ? T.tr(s) : s);
const track = (e, p) => { try { if (T.track) T.track(e, p || {}); } catch (_) {} };
const toast = m => { try { if (T.toast) T.toast(m); else console.log(m); } catch (_) {} };

/* ---------- small 3D maths (column-major 4×4, quaternions [x,y,z,w]) ---------- */
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const mulv = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const nrm = a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const qmul = (a, b) => [a[0] * b[3] + a[3] * b[0] + a[1] * b[2] - a[2] * b[1], a[1] * b[3] + a[3] * b[1] + a[2] * b[0] - a[0] * b[2],
  a[2] * b[3] + a[3] * b[2] + a[0] * b[1] - a[1] * b[0], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
const qrot = (q, v) => { const u = [q[0], q[1], q[2]], uv = cross(u, v), uuv = cross(u, uv);
  return [v[0] + 2 * (q[3] * uv[0] + uuv[0]), v[1] + 2 * (q[3] * uv[1] + uuv[1]), v[2] + 2 * (q[3] * uv[2] + uuv[2])]; };
const wrapA = a => Math.atan2(Math.sin(a), Math.cos(a));
const M = {
  id() { const o = new Float32Array(16); o[0] = o[5] = o[10] = o[15] = 1; return o; },
  mul(a, b) { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; },
  trans(x, y, z) { const o = M.id(); o[12] = x; o[13] = y; o[14] = z; return o; },
  rotOnly(m) { const o = Float32Array.from(m); o[12] = o[13] = o[14] = 0; return o; },
  persp(fy, asp, n, f) { const t = 1 / Math.tan(fy / 2), o = new Float32Array(16); o[0] = t / asp; o[5] = t; o[10] = (f + n) / (n - f); o[11] = -1; o[14] = 2 * f * n / (n - f); return o; },
  // view matrix (world → eye) of a camera turned by quaternion q
  viewQ(q) { const [x, y, z, w] = q, xx = x * x, yy = y * y, zz = z * z, xy = x * y, xz = x * z, yz = y * z, wx = w * x, wy = w * y, wz = w * z;
    return new Float32Array([1 - 2 * (yy + zz), 2 * (xy - wz), 2 * (xz + wy), 0, 2 * (xy + wz), 1 - 2 * (xx + zz), 2 * (yz - wx), 0, 2 * (xz - wy), 2 * (yz + wx), 1 - 2 * (xx + yy), 0, 0, 0, 0, 1]); },
  inv(a) {
    const a00 = a[0], a01 = a[1], a02 = a[2], a03 = a[3], a10 = a[4], a11 = a[5], a12 = a[6], a13 = a[7], a20 = a[8], a21 = a[9], a22 = a[10], a23 = a[11], a30 = a[12], a31 = a[13], a32 = a[14], a33 = a[15];
    const b00 = a00 * a11 - a01 * a10, b01 = a00 * a12 - a02 * a10, b02 = a00 * a13 - a03 * a10, b03 = a01 * a12 - a02 * a11, b04 = a01 * a13 - a03 * a11, b05 = a02 * a13 - a03 * a12,
      b06 = a20 * a31 - a21 * a30, b07 = a20 * a32 - a22 * a30, b08 = a20 * a33 - a23 * a30, b09 = a21 * a32 - a22 * a31, b10 = a21 * a33 - a23 * a31, b11 = a22 * a33 - a23 * a32;
    let det = b00 * b11 - b01 * b10 + b02 * b09 + b03 * b08 - b04 * b07 + b05 * b06; if (!det) return M.id(); det = 1 / det;
    return new Float32Array([
      (a11 * b11 - a12 * b10 + a13 * b09) * det, (a02 * b10 - a01 * b11 - a03 * b09) * det, (a31 * b05 - a32 * b04 + a33 * b03) * det, (a22 * b04 - a21 * b05 - a23 * b03) * det,
      (a12 * b08 - a10 * b11 - a13 * b07) * det, (a00 * b11 - a02 * b08 + a03 * b07) * det, (a32 * b02 - a30 * b05 - a33 * b01) * det, (a20 * b05 - a22 * b02 + a23 * b01) * det,
      (a10 * b10 - a11 * b08 + a13 * b06) * det, (a01 * b08 - a00 * b10 - a03 * b06) * det, (a30 * b04 - a31 * b02 + a33 * b00) * det, (a21 * b02 - a20 * b04 - a23 * b00) * det,
      (a11 * b07 - a10 * b09 - a12 * b06) * det, (a00 * b09 - a01 * b07 + a02 * b06) * det, (a31 * b01 - a30 * b03 - a32 * b00) * det, (a20 * b03 - a21 * b01 + a22 * b00) * det]);
  }
};
// phone motion sensor → camera quaternion (same maths as three.js DeviceOrientationControls)
function devQ(a, b, g, orient) {
  const c1 = Math.cos(b / 2), c2 = Math.cos(a / 2), c3 = Math.cos(-g / 2), s1 = Math.sin(b / 2), s2 = Math.sin(a / 2), s3 = Math.sin(-g / 2);
  let q = [s1 * c2 * c3 + c1 * s2 * s3, c1 * s2 * c3 - s1 * c2 * s3, c1 * c2 * s3 - s1 * s2 * c3, c1 * c2 * c3 + s1 * s2 * s3];
  q = qmul(q, [-Math.SQRT1_2, 0, 0, Math.SQRT1_2]);
  return qmul(q, [0, 0, Math.sin(-orient / 2), Math.cos(-orient / 2)]);
}
const ypQ = (yaw, pitch) => qmul([0, Math.sin(-yaw / 2), 0, Math.cos(-yaw / 2)], [Math.sin(pitch / 2), 0, 0, Math.cos(pitch / 2)]);
const fwdQ = q => qrot(q, [0, 0, -1]);
// heading of the head (0 = straight ahead at start, positive to the right); steady when looking straight down
function yawQ(q) { const f = fwdQ(q), u = qrot(q, [0, 1, 0]), v = sub(f, mulv(u, f[1])); return Math.atan2(v[0], -v[2]); }

/* ---------- WebGL ---------- */
const VS_PANO = 'attribute vec2 p;varying vec2 v;void main(){v=p;gl_Position=vec4(p,0.0,1.0);}';
const FS_PANO = `#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
varying vec2 v;uniform mat4 iVP;uniform sampler2D tex;uniform float off,k;
void main(){vec4 q=iVP*vec4(v,0.0,1.0);vec3 d=normalize(q.xyz/q.w);
float yaw=atan(d.x,-d.z)+off;float pit=asin(clamp(d.y,-1.0,1.0));
vec2 uv=vec2(fract(yaw/6.28318531+0.5),0.5-pit/3.14159265);
gl_FragColor=vec4(texture2D(tex,uv).rgb*k,1.0);}`;
const VS_SPR = 'attribute vec2 p;uniform mat4 VP;uniform vec3 C,R,U;varying vec2 t;void main(){t=vec2(p.x*0.5+0.5,0.5-p.y*0.5);gl_Position=VP*vec4(C+R*p.x+U*p.y,1.0);}';
const FS_SPR = 'precision mediump float;varying vec2 t;uniform sampler2D tex;uniform vec4 c;void main(){gl_FragColor=texture2D(tex,t)*c;}';
let gl = null, cv = null, gl2 = false, maxTex = 4096, PR = null, SP = null, whiteT = null, cursorT = [];
function compile(vs, fs, names) {
  const mk = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; };
  const p = gl.createProgram(); gl.attachShader(p, mk(gl.VERTEX_SHADER, vs)); gl.attachShader(p, mk(gl.FRAGMENT_SHADER, fs));
  gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const o = { p }; names.forEach(n => { o[n] = gl.getUniformLocation(p, n); }); return o;
}
function initGL() {
  if (gl) return true;
  cv = $('#vrCv'); const o = { antialias: true, alpha: false, depth: false, xrCompatible: true };
  gl = cv.getContext('webgl2', o); gl2 = !!gl; if (!gl) gl = cv.getContext('webgl', o) || cv.getContext('experimental-webgl', o);
  if (!gl) return false;
  maxTex = gl.getParameter(gl.MAX_TEXTURE_SIZE) || 4096;
  PR = compile(VS_PANO, FS_PANO, ['iVP', 'tex', 'off', 'k']);
  SP = compile(VS_SPR, FS_SPR, ['VP', 'C', 'R', 'U', 'tex', 'c']);
  const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  const [wc, wx] = cvs(4, 4); wx.fillStyle = '#fff'; wx.fillRect(0, 0, 4, 4); whiteT = texFrom(wc);
  for (let i = 0; i <= 20; i++) cursorT.push(texFrom(cursorCanvas(i / 20)));
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); exitVR(); });
  return true;
}
const isPOT = n => (n & (n - 1)) === 0;
function texFrom(src, opts = {}) {
  const t = gl.createTexture(), w = src.naturalWidth || src.width, h = src.naturalHeight || src.height;
  gl.bindTexture(gl.TEXTURE_2D, t);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, !opts.pano);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src);
  const mip = !opts.pano && (gl2 || (isPOT(w) && isPOT(h)));
  if (mip) gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, opts.pano && (gl2 || isPOT(w)) ? gl.REPEAT : gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  return t;
}
const freeTex = t => { if (t && gl && t !== whiteT && !cursorT.includes(t)) gl.deleteTexture(t); };
function fitImg(img, max) {
  const w = img.naturalWidth || img.width, h = img.naturalHeight || img.height;
  if (w <= max && h <= max) return img;
  const s = max / Math.max(w, h), [c, x] = cvs(Math.floor(w * s), Math.floor(h * s));
  x.drawImage(img, 0, 0, c.width, c.height); return c;
}
const loadImg = src => new Promise((res, rej) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().catch(() => {}) : Promise.resolve()).then(() => res(i)); i.onerror = rej; i.src = src; });

/* ---------- drawing the labels, rings and panels (2D canvas → texture) ---------- */
function cvs(w, h) {
  const c = document.createElement('canvas'); c.width = Math.max(2, Math.ceil(w)); c.height = Math.max(2, Math.ceil(h));
  const x = c.getContext('2d'); x.direction = lang() === 'ur' ? 'rtl' : 'ltr'; // keeps numbers in Urdu text in the right order
  return [c, x];
}
const FONT = (wt, px, head) => `${wt} ${px}px ${lang() === 'ur' ? "'Noto Naskh Arabic'," : ''}${head ? 'Outfit,' : ''}Inter,system-ui,sans-serif`;
function rrect(x, l, t, w, h, r) { r = Math.min(r, w / 2, h / 2); x.beginPath(); x.moveTo(l + r, t); x.arcTo(l + w, t, l + w, t + h, r); x.arcTo(l + w, t + h, l, t + h, r); x.arcTo(l, t + h, l, t, r); x.arcTo(l, t, l + w, t, r); x.closePath(); }
function wrapText(x, text, maxW) {
  const out = [];
  String(text).split('\n').forEach(par => { let line = ''; par.split(' ').forEach(w => { const t = line ? line + ' ' + w : w; if (line && x.measureText(t).width > maxW) { out.push(line); line = w; } else line = t; }); out.push(line); });
  return out;
}
function navCanvas(title) {
  const F = 50, pad = 30, rr = 80;
  let [c, x] = cvs(4, 4); x.font = FONT(600, F); const tw = Math.ceil(x.measureText(title).width);
  const pillH = F + 34, gap = 24, W = Math.max(rr * 2 + 64, tw + pad * 2 + 12), H = 4 + pillH + gap + rr * 2 + 44;
  [c, x] = cvs(W, H);
  const pw = tw + pad * 2, px = (W - pw) / 2;
  rrect(x, px, 4, pw, pillH, pillH / 2); x.fillStyle = 'rgba(10,16,20,.84)'; x.fill(); x.lineWidth = 3; x.strokeStyle = 'rgba(95,216,255,.75)'; x.stroke();
  x.font = FONT(600, F); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(title, W / 2, 4 + pillH / 2 + 2);
  const cx = W / 2, cy = 4 + pillH + gap + rr + 10;
  x.beginPath(); x.arc(cx, cy, rr, 0, TAU); x.fillStyle = 'rgba(10,16,20,.5)'; x.fill();
  x.shadowColor = 'rgba(95,216,255,.95)'; x.shadowBlur = 22; x.lineWidth = 9; x.strokeStyle = '#5fd8ff'; x.stroke(); x.shadowBlur = 0;
  x.beginPath(); x.arc(cx, cy, rr - 22, 0, TAU); x.lineWidth = 3; x.strokeStyle = 'rgba(95,216,255,.45)'; x.stroke();
  x.beginPath(); x.moveTo(cx - 28, cy + 12); x.lineTo(cx, cy - 16); x.lineTo(cx + 28, cy + 12); x.lineWidth = 11; x.lineCap = 'round'; x.lineJoin = 'round'; x.strokeStyle = '#fff'; x.stroke();
  return { c, ax: 0.5, ay: cy / H };
}
function labCanvas(text, go) {
  const F = 42, LH = 54, pad = 26, lines = String(text).split('\n'), arrow = go ? '  ›' : '';
  let [c, x] = cvs(4, 4); x.font = FONT(500, F);
  const lw = lines.map((l, i) => x.measureText(l + (i === lines.length - 1 ? arrow : '')).width);
  const tagW = Math.ceil(Math.max(...lw)) + pad * 2 + 10, tagH = lines.length * LH + 26, stem = 70, dot = 12, W = tagW + 8, H = 4 + tagH + stem + dot * 2 + 22;
  [c, x] = cvs(W, H);
  rrect(x, 4, 4, tagW, tagH, 16); x.fillStyle = 'rgba(10,16,20,.84)'; x.fill(); x.lineWidth = 2.5; x.strokeStyle = go ? 'rgba(95,216,255,.65)' : 'rgba(255,255,255,.22)'; x.stroke();
  x.save(); rrect(x, 4, 4, tagW, tagH, 16); x.clip(); x.fillStyle = '#5fd8ff'; x.fillRect(4, 4, 8, tagH); x.restore();
  x.font = FONT(500, F); x.textBaseline = 'middle'; x.textAlign = 'left';
  lines.forEach((l, i) => {
    const last = i === lines.length - 1, y = 4 + 13 + LH * i + LH / 2 + 1, x0 = 4 + 5 + (tagW - 5 - lw[i]) / 2;
    x.fillStyle = '#fff'; x.fillText(l, x0, y);
    if (last && arrow) { x.fillStyle = '#5fd8ff'; x.fillText(arrow, x0 + x.measureText(l).width, y); }
  });
  const cx = W / 2, sy = 4 + tagH, dy = sy + stem + dot;
  const g = x.createLinearGradient(0, sy, 0, dy); g.addColorStop(0, 'rgba(255,255,255,.9)'); g.addColorStop(1, 'rgba(255,255,255,.25)');
  x.fillStyle = g; x.fillRect(cx - 1.5, sy, 3, stem);
  x.shadowColor = 'rgba(255,255,255,.9)'; x.shadowBlur = 14; x.beginPath(); x.arc(cx, dy, dot, 0, TAU); x.fillStyle = '#fff'; x.fill(); x.shadowBlur = 0;
  x.beginPath(); x.arc(cx, dy, dot + 5, 0, TAU); x.lineWidth = 4; x.strokeStyle = 'rgba(255,255,255,.3)'; x.stroke();
  return { c, ax: 0.5, ay: dy / H };
}
function pinCanvas(k, stemPx, img) {
  const P = T.PROJ[k], name = tr(P.n), sub2 = `${tr('3D views')} · ${P.p.length} ${tr(P.p.length > 1 ? 'plans' : 'plan')}`;
  const pad = 14, tw = 150, th = 104;
  let [c, x] = cvs(4, 4); x.font = FONT(600, 46, true); const w1 = x.measureText(name).width; x.font = FONT(500, 32); const w2 = x.measureText(sub2).width;
  const cardW = Math.ceil(pad + tw + 22 + Math.max(w1, w2) + 28), cardH = th + pad * 2, dot = 14, W = cardW + 8, H = 4 + cardH + stemPx + dot * 2 + 24;
  [c, x] = cvs(W, H);
  rrect(x, 4, 4, cardW, cardH, 20); x.fillStyle = 'rgba(16,14,10,.88)'; x.fill(); x.lineWidth = 3; x.strokeStyle = 'rgba(255,207,122,.8)'; x.stroke();
  x.save(); rrect(x, 4 + pad, 4 + pad, tw, th, 12); x.clip();
  if (img) { const s = Math.max(tw / img.width, th / img.height); x.drawImage(img, 4 + pad + (tw - img.width * s) / 2, 4 + pad + (th - img.height * s) / 2, img.width * s, img.height * s); }
  else { x.fillStyle = '#2a241a'; x.fillRect(4 + pad, 4 + pad, tw, th); }
  x.restore();
  const tx = 4 + pad + tw + 22; x.textAlign = 'left'; x.textBaseline = 'middle';
  x.font = FONT(600, 46, true); x.fillStyle = '#fff'; x.fillText(name, tx, 4 + pad + th * 0.36);
  x.font = FONT(500, 32); x.fillStyle = '#ffcf7a'; x.fillText(sub2, tx, 4 + pad + th * 0.76);
  const cx = W / 2, sy = 4 + cardH, dy = sy + stemPx + dot;
  const g = x.createLinearGradient(0, sy, 0, dy); g.addColorStop(0, '#ffcf7a'); g.addColorStop(1, 'rgba(255,207,122,.15)');
  x.fillStyle = g; x.fillRect(cx - 1.5, sy, 3, stemPx);
  x.shadowColor = 'rgba(255,207,122,.95)'; x.shadowBlur = 16; x.beginPath(); x.arc(cx, dy, dot, 0, TAU); x.fillStyle = '#ffcf7a'; x.fill(); x.shadowBlur = 0;
  x.beginPath(); x.arc(cx, dy, dot + 6, 0, TAU); x.lineWidth = 4; x.strokeStyle = 'rgba(255,207,122,.35)'; x.stroke();
  return { c, ax: 0.5, ay: dy / H };
}
function discCanvas(prog) {
  const [c, x] = cvs(300, 300), cx = 150;
  x.beginPath(); x.arc(cx, cx, 128, 0, TAU); x.fillStyle = 'rgba(10,16,20,.8)'; x.fill(); x.lineWidth = 5; x.strokeStyle = 'rgba(95,216,255,.85)'; x.stroke();
  if (prog !== null) {
    x.beginPath(); x.arc(cx, cx, 140, 0, TAU); x.lineWidth = 9; x.strokeStyle = 'rgba(255,207,122,.25)'; x.stroke();
    x.beginPath(); x.arc(cx, cx, 140, -Math.PI / 2, -Math.PI / 2 + TAU * prog); x.strokeStyle = '#ffcf7a'; x.lineCap = 'round'; x.stroke();
  }
  x.lineCap = 'round'; x.lineWidth = 9; x.strokeStyle = '#fff';
  [-26, 0, 26].forEach(d => { x.beginPath(); x.moveTo(cx - 34, cx - 34 + d); x.lineTo(cx + 34, cx - 34 + d); x.stroke(); });
  x.font = FONT(600, 46, true); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(tr('Menu'), cx, cx + 46);
  return c;
}
function cursorCanvas(f) {
  const [c, x] = cvs(128, 128);
  x.beginPath(); x.arc(64, 64, 11, 0, TAU); x.fillStyle = '#fff'; x.fill(); x.lineWidth = 4; x.strokeStyle = 'rgba(0,0,0,.55)'; x.stroke();
  x.beginPath(); x.arc(64, 64, 40, 0, TAU); x.lineWidth = 8; x.strokeStyle = f > 0 ? 'rgba(255,255,255,.35)' : 'rgba(255,255,255,0)'; x.stroke();
  if (f > 0) { x.beginPath(); x.arc(64, 64, 40, -Math.PI / 2, -Math.PI / 2 + TAU * f); x.strokeStyle = '#5fd8ff'; x.lineCap = 'round'; x.stroke(); }
  return c;
}
function boxCanvas(wm, hm, ppm, draw) { const [c, x] = cvs(wm * ppm, hm * ppm); draw(x, c.width, c.height); return c; }
function bgCanvas(wm, hm) {
  return boxCanvas(wm, hm, 110, (x, W, H) => { rrect(x, 2, 2, W - 4, H - 4, 16); x.fillStyle = 'rgba(8,13,16,.9)'; x.fill(); x.lineWidth = 2; x.strokeStyle = 'rgba(255,255,255,.16)'; x.stroke(); });
}
function textCanvas(wm, hm, lines) { // lines: [{t, px, wt, head, col}]
  return boxCanvas(wm, hm, PPM, (x, W, H) => {
    const total = lines.reduce((s, l) => s + l.px * 1.25, 0); let y = (H - total) / 2;
    x.textAlign = 'center'; x.textBaseline = 'middle';
    lines.forEach(l => { x.font = FONT(l.wt || 600, l.px, l.head); x.fillStyle = l.col || '#fff'; x.fillText(l.t, W / 2, y + l.px * 0.625); y += l.px * 1.25; });
  });
}
function btnCanvas(wm, hm, label, style) {
  return boxCanvas(wm, hm, PPM, (x, W, H) => {
    rrect(x, 3, 3, W - 6, H - 6, (H - 6) / 2);
    const st = { on: ['#5fd8ff', '#05232e', '#5fd8ff'], gold: ['rgba(255,207,122,.95)', '#2a1a00', '#ffcf7a'], exit: ['rgba(255,110,110,.16)', '#ffd0d0', 'rgba(255,140,140,.7)'] }[style] || ['rgba(255,255,255,.08)', '#fff', 'rgba(255,255,255,.3)'];
    x.fillStyle = st[0]; x.fill(); x.lineWidth = 3; x.strokeStyle = st[2]; x.stroke();
    let px = Math.round(H * 0.4); x.font = FONT(600, px); while (px > 18 && x.measureText(label).width > W - 40) { px -= 2; x.font = FONT(600, px); }
    x.fillStyle = st[1]; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(label, W / 2, H / 2 + 2);
  });
}
function cellCanvas(wm, hm, s, img, here) {
  return boxCanvas(wm, hm, PPM, (x, W, H) => {
    rrect(x, 3, 3, W - 6, H - 6, 18); x.fillStyle = 'rgba(255,255,255,.06)'; x.fill();
    const ih = Math.round(H * 0.62);
    x.save(); rrect(x, 3, 3, W - 6, H - 6, 18); x.clip();
    if (img) { const sc = Math.max(W / img.width, ih / img.height); x.drawImage(img, (W - img.width * sc) / 2, (ih - img.height * sc) / 2, img.width * sc, img.height * sc); }
    x.restore();
    rrect(x, 3, 3, W - 6, H - 6, 18); x.lineWidth = here ? 7 : 3; x.strokeStyle = here ? '#5fd8ff' : 'rgba(255,255,255,.22)'; x.stroke();
    x.font = FONT(600, 30); const num = String(s.i + 1); const nw = x.measureText(num).width + 22;
    rrect(x, 14, 14, nw, 42, 10); x.fillStyle = 'rgba(0,0,0,.6)'; x.fill(); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(num, 14 + nw / 2, 36);
    x.font = FONT(500, 38); const lines = wrapText(x, tr(s.n), W - 36).slice(0, 2);
    const y0 = ih + (H - ih - lines.length * 46) / 2 + 23;
    lines.forEach((l, i) => { x.fillStyle = '#fff'; x.fillText(l, W / 2, y0 + i * 46); });
  });
}
function noteCanvas(text, maxW, px, col) {
  let [c, x] = cvs(4, 4); x.font = FONT(500, px); const lines = wrapText(x, text, maxW), lh = px * 1.3;
  const W = Math.ceil(Math.max(...lines.map(l => x.measureText(l).width))) + 72, H = Math.ceil(lines.length * lh + 48);
  [c, x] = cvs(W, H);
  rrect(x, 3, 3, W - 6, H - 6, 26); x.fillStyle = 'rgba(10,16,20,.88)'; x.fill(); x.lineWidth = 3; x.strokeStyle = col || 'rgba(95,216,255,.6)'; x.stroke();
  x.font = FONT(500, px); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle';
  lines.forEach((l, i) => x.fillText(l, W / 2, 24 + lh * i + lh / 2));
  return c;
}

/* ---------- state ---------- */
let mode = null;            // 'xr' headset · 'box' phone VR box · 'preview' computer
let xr = null, xrRef = null, raf = 0;
let scene = null, panoT = null, off = 0, arrive = null;
let world = [], panel = null, disc = null, notes = [];
let head = { q: [0, 0, 0, 1], yaw: 0, known: false };
let fade = { v: 0, from: 0, to: 0, t0: 0, dur: 1, res: null };
let busy = false, loadSince = 0, loadNote = null, errUntil = 0;
let dw = { it: null, t0: 0, lock: null }, gazeF = 0;
let guide = { on: false, t0: 0, lastF: -1 }, voiceOn = false;
let ori = null, drag = { yaw: 0, pitch: 0 }, gyroWait = 0, wakeLock = null;
let pads = new WeakMap(), rayDraw = [], usePointers = false;
const projImg = {}, thumbImg = {};

/* ---------- items in the scene ---------- */
// world item: {yaw, pitch (pano angles) | wy (fixed heading), w, h, ax, ay, tex, hit, act, hov}
function itemFrom(o, extra) { return Object.assign({ w: o.c.width * PXM, h: o.c.height * PXM, ax: o.ax, ay: o.ay, tex: texFrom(o.c), hov: 0, hit: true }, extra); }
function freeItems(list) { (list || []).forEach(it => freeTex(it.tex)); }
function buildWorld() {
  freeItems(world); world = [];
  const s = scene;
  s.h.forEach(([y, p, t, title]) => { if (T.byId[t]) world.push(itemFrom(navCanvas(tr(title || T.byId[t].n)), { yaw: y, pitch: p, nav: true, act: () => goScene(t) })); });
  s.l.forEach(([text, y, p, t]) => world.push(itemFrom(labCanvas(tr(text), !!(t && T.byId[t])), { yaw: y, pitch: p, hit: !!(t && T.byId[t]), nav: true, act: t && T.byId[t] ? () => goScene(t) : null })));
  (s.m || []).forEach(([k, y, p, side, stem]) => { if (T.PROJ && T.PROJ[k]) world.push(itemFrom(pinCanvas(k, Math.round((stem || 40) * 1.6), projImg[k]), { yaw: y, pitch: p, act: () => openGallery(k) })); });
}
function wGeom(it) {
  const wy = it.wy !== undefined ? it.wy : it.yaw - off, p = it.pitch, cp = Math.cos(p), sp = Math.sin(p), sy = Math.sin(wy), cy = Math.cos(wy);
  const d = [cp * sy, sp, -cp * cy], R = [cy, 0, sy], U = [-sy * sp, cp, cy * sp];
  const s = 1 + 0.1 * it.hov, w = it.w * s, h = it.h * s, P = mulv(d, it.dist || DIST);
  const C = sub(sub(P, mulv(R, w * (it.ax - 0.5))), mulv(U, h * (0.5 - it.ay)));
  return { C, Rv: mulv(R, w / 2), Uv: mulv(U, h / 2) };
}
function pGeom(it) {
  const s = 1 + 0.06 * it.hov, C = add(add(mulv(panel.F, PANEL), mulv(panel.R, it.x)), [0, it.y, 0]);
  return { C, Rv: mulv(panel.R, it.w * s / 2), Uv: [0, it.h * s / 2, 0] };
}
const geom = it => (it.x !== undefined ? pGeom(it) : wGeom(it));
function hitQuad(O, D, g) {
  const N = cross(g.Rv, g.Uv), den = dot(D, N); if (Math.abs(den) < 1e-9) return null;
  const t = dot(sub(g.C, O), N) / den; if (t <= 0) return null;
  const q = sub(add(O, mulv(D, t)), g.C), x = dot(q, g.Rv) / dot(g.Rv, g.Rv), y = dot(q, g.Uv) / dot(g.Uv, g.Uv);
  return Math.abs(x) <= 1 && Math.abs(y) <= 1 ? { t, d: x * x + y * y } : null;
}
function pick(O, D) {
  const list = panel ? panel.items : (scene && fade.v > 0.5 ? world.concat(disc ? [disc] : []) : []);
  let best = null, bd = 1e9, bt = 0;
  for (const it of list) { if (!it.hit) continue; const h = hitQuad(O, D, geom(it)); if (h && h.d < bd) { best = it; bd = h.d; bt = h.t; } }
  return best ? { it: best, t: bt } : null;
}
function activate(it) {
  if (!it || !it.act) return;
  if (guide.on && it.nav) { guide.on = false; refreshDisc(); }
  hideIntro(); it.act();
}

/* ---------- moving between scenes ---------- */
function fadeTo(to, dur) {
  return new Promise(r => {
    if (fade.res) fade.res();
    fade = { v: fade.v, from: fade.v, to, t0: performance.now(), dur: Math.max(1, dur), res: r };
    if (!dur) { fade.v = to; fade.res = null; r(); }
  });
}
async function goScene(id, how = {}) {
  const s = T.byId[id]; if (!s || busy || !mode) return;
  if (scene && s.id === scene.id && !how.force) { closePanel(); return; }
  busy = true; loadSince = performance.now(); errUntil = 0;
  try {
    const url = await T.fetchPano(id);
    const img = await loadImg(url);
    if (!mode) return;
    if (scene) await fadeTo(0, 230);
    if (!mode) return;
    closePanel();
    freeTex(panoT); panoT = texFrom(fitImg(img, mode === 'xr' ? maxTex : Math.min(maxTex, 4096)), { pano: true });
    scene = s; arrive = how.yaw !== undefined ? how.yaw : (s.y || 0);
    buildWorld(); dw = { it: null, t0: 0, lock: null };
    showTitle(s);
    fadeTo(1, 420);
    if (guide.on) guide.t0 = performance.now();
    narrate(s.id); track('vr_scene', { scene: s.id });
    const next = [...new Set([...s.h.map(h => h[2]), ...s.l.filter(l => l[3]).map(l => l[3])])].filter(n => T.byId[n]);
    next.reduce((p, n) => p.then(() => T.fetchPano(n).catch(() => {})), Promise.resolve());
  } catch (e) {
    errUntil = performance.now() + 2500; console.warn('VR: could not load', id, e);
  } finally { busy = false; loadSince = 0; }
}
function stepScene(d) { const i = scene ? (scene.i !== undefined ? scene.i : T.S.indexOf(scene)) : -1; goScene(T.S[(i + d + T.S.length) % T.S.length].id); }

/* ---------- voice guide ---------- */
function narrate(id) {
  if (!voiceOn || !('speechSynthesis' in window)) return;
  try {
    speechSynthesis.cancel();
    const N = T.NARR || {}, vs = speechSynthesis.getVoices(), urV = vs.find(v => /^ur/i.test(v.lang)), useUr = lang() === 'ur' && urV;
    const u = new SpeechSynthesisUtterance(((useUr ? N.ur : N.en) || {})[id] || tr(T.byId[id].n));
    if (useUr) { u.voice = urV; u.lang = urV.lang; } else { const en = vs.find(v => /^en-(GB|IN|PK)/i.test(v.lang)) || vs.find(v => /^en/i.test(v.lang)); if (en) u.voice = en; u.lang = en ? en.lang : 'en-GB'; }
    u.rate = 0.98; speechSynthesis.speak(u);
  } catch (_) {}
}

/* ---------- floating notes: scene title, loading, first-time help ---------- */
const headPitch = () => Math.asin(Math.max(-1, Math.min(1, fwdQ(head.q)[1])));
function note(c, o) {
  const it = Object.assign({ w: c.width * PXM * 0.42, h: c.height * PXM * 0.42, ax: 0.5, ay: 0.5, tex: texFrom(c), hov: 0, hit: false, dist: PANEL, a: 1 }, o);
  if (it.follow) { it.dp = it.pitch || 0; it.wy = head.yaw; it.pitch = Math.max(-1.35, Math.min(1.35, headPitch() + it.dp)); }
  notes.push(it); return it;
}
function dropNote(it) { if (!it) return; freeTex(it.tex); notes = notes.filter(n => n !== it); }
function showTitle(s) {
  notes.filter(n => n.kind === 'title').forEach(dropNote);
  const G = T.GROUPS || {}, idx = (s.i !== undefined ? s.i : T.S.indexOf(s)) + 1;
  const c = textCanvas(4.2, 0.66, [{ t: `${tr(G[s.g] || s.g)} · ${idx}/${T.S.length}`, px: 40, wt: 500, col: '#b6f0ff' }, { t: tr(s.n), px: 86, head: true }]);
  note(c, { kind: 'title', follow: true, pitch: 0.2, until: performance.now() + 3800, w: 4.2 * 0.8, h: 0.66 * 0.8 });
}
let intro = null;
function showIntro() {
  const txt = mode === 'xr' && usePointers ? 'Point at a ring and press the trigger, or pinch, to walk there. Look down at your feet for the menu.'
    : mode === 'preview' ? 'Rest the dot on a ring to walk there. Drag down to find the menu.'
      : mode === 'xr' ? 'Point at a ring and press the trigger, or pinch, to walk there. Look down at your feet for the menu.'
        : 'Look at a ring for a moment to walk there. Look down at your feet for the menu.';
  intro = note(noteCanvas(tr(txt), 980, 46), { kind: 'intro', wy: head.yaw, pitch: Math.max(-1.2, Math.min(1.2, headPitch() - 0.24)), until: performance.now() + 9000 });
}
function hideIntro() { if (intro) { intro.until = Math.min(intro.until, performance.now() + 400); intro = null; } }
function refreshDisc() {
  const f = guide.on ? Math.min(1, (performance.now() - guide.t0) / GUIDE) : null;
  const key = f === null ? -1 : Math.round(f * 60);
  if (disc && key === guide.lastF) return;
  guide.lastF = key;
  const c = discCanvas(f);
  if (!disc) disc = { w: 3.2, h: 3.2, ax: 0.5, ay: 0.5, pitch: -Math.PI / 2 + 1e-4, wy: 0, hov: 0, hit: true, act: () => openMenu(), tex: texFrom(c) };
  else { freeTex(disc.tex); disc.tex = texFrom(c); }
}

/* ---------- panels: menu and 3D gallery ---------- */
function newPanel(kind, extra) {
  const y = panel ? panel.yaw : head.yaw; // a panel that is rebuilt (new tab, next picture) stays where it was
  closePanel();
  panel = Object.assign({ kind, items: [] }, extra); facePanel(y);
  hideIntro(); return panel;
}
function facePanel(y) { panel.yaw = y; panel.F = [Math.sin(y), 0, -Math.cos(y)]; panel.R = [Math.cos(y), 0, Math.sin(y)]; }
function closePanel() { if (!panel) return; freeItems(panel.items); panel = null; }
const pItem = (x, y, w, h, c, o) => Object.assign({ x, y, w, h, tex: texFrom(c), hov: 0, hit: false }, o);
function groupsOf() { const g = []; T.S.forEach(s => { if (!g.includes(s.g)) g.push(s.g); }); return g; }
function openMenu(tab) {
  const p = newPanel('menu', { tab: tab || (scene ? scene.g : T.S[0].g) });
  const it = p.items, G = T.GROUPS || {}, groups = groupsOf(), list = T.S.filter(s => s.g === p.tab);
  const cols = Math.max(3, Math.ceil(list.length / 3)), cw = Math.min(1.0, 3.3 / cols - 0.08), chh = cw * 0.74, rows = Math.ceil(list.length / cols);
  const gridTop = 0.84, top = 1.82, by = gridTop - rows * (chh + 0.08) - 0.26, H = top - (by - 0.36);
  it.push(pItem(0, top - H / 2, 3.75, H, bgCanvas(3.75, H)));
  it.push(pItem(0, 1.55, 3.4, 0.4, textCanvas(3.4, 0.4, [{ t: tr('Choose a place'), px: 64, head: true }])));
  const tw = Math.min(1.7, 3.4 / groups.length - 0.1);
  groups.forEach((g, i) => it.push(pItem((i - (groups.length - 1) / 2) * (tw + 0.1), 1.12, tw, 0.32, btnCanvas(tw, 0.32, tr(G[g] || g), g === p.tab ? 'on' : ''), { hit: g !== p.tab, act: () => openMenu(g) })));
  list.forEach((s, i) => {
    const c = i % cols, r = Math.floor(i / cols), x = (c - (cols - 1) / 2) * (cw + 0.08), y = gridTop - chh / 2 - r * (chh + 0.08);
    const here = scene && scene.id === s.id;
    it.push(pItem(x, y, cw, chh, cellCanvas(cw, chh, s, thumbImg[s.id], here), { hit: true, nav: !here, act: () => (here ? closePanel() : goScene(s.id)) }));
  });
  const bw = 0.8, gap = 0.08;
  const btns = [
    [guide.on ? '❚❚ ' + tr('Guided tour') : '▶ ' + tr('Guided tour'), guide.on ? 'on' : '', () => { guide.on = !guide.on; guide.t0 = performance.now(); refreshDisc(); if (guide.on) { closePanel(); stepScene(1); } else openMenu(p.tab); }],
    [(voiceOn ? '🔊 ' : '🔈 ') + tr('Voice guide'), voiceOn ? 'on' : '', () => { voiceOn = !voiceOn; if (voiceOn) { if (scene) narrate(scene.id); } else if ('speechSynthesis' in window) speechSynthesis.cancel(); openMenu(p.tab); }],
    [tr('Close'), '', () => closePanel()],
    [tr('Exit VR'), 'exit', () => exitVR()]];
  btns.forEach(([label, st, act], i) => it.push(pItem((i - 1.5) * (bw + gap), by, bw, 0.3, btnCanvas(bw, 0.3, label, st), { hit: true, act })));
}
function openGallery(k, tab = 'r', i = 0) {
  const P = T.PROJ[k]; if (!P) return;
  const list = P[tab] || [], p = newPanel('gal', { k, tab, i: Math.max(0, Math.min(list.length - 1, i)) }), it = p.items;
  const H = 3.95;
  it.push(pItem(0, 1.85 - H / 2, 3.95, H, bgCanvas(3.95, H)));
  it.push(pItem(0, 1.5, 3.6, 0.5, textCanvas(3.6, 0.5, [{ t: `${tr(P.k)} · ${tr('Seventeen')}`, px: 34, wt: 500, col: '#ffcf7a' }, { t: tr(P.n), px: 72, head: true }])));
  [['r', '3D views', P.r.length], ['p', '2D plans', P.p.length]].forEach(([t, n, c], j) => {
    if (!c) return; it.push(pItem((j - 0.5) * 1.3, 1.0, 1.2, 0.3, btnCanvas(1.2, 0.3, `${tr(n)} · ${c}`, t === tab ? 'gold' : ''), { hit: t !== tab, act: () => openGallery(k, t, 0) }));
  });
  const [f, cap] = list[p.i] || [];
  const imgItem = pItem(0, -0.25, 1.6, 0.3, textCanvas(1.6, 0.3, [{ t: tr('Loading…'), px: 48, wt: 500, col: '#a9b6bc' }]));
  it.push(imgItem);
  it.push(pItem(0, -1.5, 3.4, 0.22, textCanvas(3.4, 0.22, [{ t: `${cap || ''} · ${p.i + 1}/${list.length}`, px: 44, wt: 500, col: '#cfd8dc' }])));
  const nav = [['‹ ' + tr('Previous'), p.i > 0, () => openGallery(k, tab, p.i - 1)], ['' + tr('Next') + ' ›', p.i < list.length - 1, () => openGallery(k, tab, p.i + 1)], [tr('Close'), true, () => closePanel()]];
  nav.forEach(([label, ok, act], j) => { if (ok) it.push(pItem((j - 1) * 1.02, -1.84, 0.94, 0.3, btnCanvas(0.94, 0.3, label, j === 2 ? '' : 'gold'), { hit: true, act })); });
  if (f) loadImg(`media/${f}.jpg`).then(img => {
    if (panel !== p || !mode) return;
    const mw = 3.6, mh = 2.05, a = img.naturalWidth / img.naturalHeight, w = Math.min(mw, mh * a), h = w / a;
    freeTex(imgItem.tex); Object.assign(imgItem, { tex: texFrom(fitImg(img, Math.min(maxTex, 2048))), w, h });
  }).catch(() => { if (panel === p) { freeTex(imgItem.tex); imgItem.tex = texFrom(textCanvas(1.6, 0.3, [{ t: tr('Could not load'), px: 48, wt: 500, col: '#ff9d9d' }])); } });
  track('vr_gallery', { project: k, tab });
}

/* ---------- every frame ---------- */
function update(now, rays) {
  if (arrive !== null && head.known) { off = arrive - head.yaw; arrive = null; }
  if (fade.v !== fade.to || fade.res) {
    const f = Math.min(1, (now - fade.t0) / fade.dur); fade.v = fade.from + (fade.to - fade.from) * f;
    if (f >= 1 && fade.res) { const r = fade.res; fade.res = null; r(); }
  }
  if (disc) { disc.wy += wrapA(head.yaw - disc.wy) * 0.08; }
  // an open panel comes back in front of you if you turn far away from it
  if (panel) {
    const d = wrapA(head.yaw - panel.yaw);
    if (Math.abs(d) > 1.1) panel.rc = true;
    if (panel.rc) { facePanel(panel.yaw + d * 0.08); if (Math.abs(d) < 0.03) panel.rc = false; }
  }
  if (guide.on) {
    refreshDisc();
    if (!busy && !panel && now - guide.t0 > GUIDE) { guide.t0 = now; stepScene(1); }
  }
  // loading / error note that follows the gaze
  const want = (busy && loadSince && now - loadSince > 300) ? 'load' : (now < errUntil ? 'err' : '');
  if ((loadNote ? loadNote.kind : '') !== want) {
    dropNote(loadNote); loadNote = null;
    if (want) loadNote = note(noteCanvas(tr(want === 'load' ? 'Loading…' : 'Could not load'), 700, 44, want === 'err' ? 'rgba(255,140,140,.8)' : null), { kind: want, follow: true, pitch: -0.12 });
  }
  const hp = headPitch();
  notes.forEach(n => { if (n.follow) { n.wy += wrapA(head.yaw - n.wy) * 0.12; n.pitch += (Math.max(-1.35, Math.min(1.35, hp + n.dp)) - n.pitch) * 0.12; } n.a = n.until ? Math.max(0, Math.min(1, (n.until - now) / 500)) : 1; });
  notes.filter(n => n.until && now > n.until).forEach(n => { if (n === intro) intro = null; dropNote(n); });
  // what each pointer / the gaze is resting on
  rayDraw = []; let gazeHit = null, hovered = new Set();
  for (const r of rays) {
    const h = pick(r.O, r.D); if (h) hovered.add(h.it);
    if (r.kind === 'gaze') gazeHit = h ? h.it : null;
    r.hit = h; rayDraw.push(r);
  }
  const all = panel ? panel.items : world.concat(disc ? [disc] : []);
  all.forEach(it => { const t = hovered.has(it) ? 1 : 0; it.hov += (t - it.hov) * 0.25; });
  // look-to-choose
  gazeF = 0;
  if (gazeHit !== dw.it) { dw.it = gazeHit; dw.t0 = now; if (gazeHit !== dw.lock) dw.lock = null; }
  if (!gazeHit) dw.lock = null;
  else if (dw.lock !== gazeHit && !busy) {
    gazeF = (now - dw.t0) / DWELL;
    if (gazeF >= 1) { gazeF = 0; dw.lock = gazeHit; activate(gazeHit); }
  }
}
function drawItem(VP, it, a, b) {
  const g = geom(it);
  gl.uniform3fv(SP.C, g.C); gl.uniform3fv(SP.R, g.Rv); gl.uniform3fv(SP.U, g.Uv);
  gl.uniform4f(SP.c, a * b, a * b, a * b, a); gl.bindTexture(gl.TEXTURE_2D, it.tex); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
}
function drawEye(P, Vr, Vh) {
  if (panoT) {
    gl.disable(gl.BLEND); gl.useProgram(PR.p);
    gl.uniformMatrix4fv(PR.iVP, false, M.inv(M.mul(P, Vr)));
    gl.uniform1f(PR.off, off); gl.uniform1f(PR.k, fade.v * (panel ? 0.32 : 1));
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, panoT); gl.uniform1i(PR.tex, 0);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }
  gl.enable(gl.BLEND); gl.useProgram(SP.p); gl.uniform1i(SP.tex, 0);
  const VP = M.mul(P, Vh); gl.uniformMatrix4fv(SP.VP, false, VP);
  const a = Math.max(0, Math.min(1, fade.v * 1.4 - 0.4));
  if (!panel) { if (disc && scene) drawItem(VP, disc, a * (0.75 + 0.25 * disc.hov), 1 + 0.2 * disc.hov); world.forEach(it => drawItem(VP, it, a, 1 + 0.25 * it.hov)); }
  else panel.items.forEach(it => drawItem(VP, it, 1, it.hit ? 1 + 0.3 * it.hov : 1));
  notes.forEach(n => { if (n.a > 0) drawItem(VP, n, n.a, 1); });
  // pointer beams and the look-to-choose dot
  rayDraw.forEach(r => {
    const len = r.hit ? r.hit.t : (panel ? PANEL : DIST) * 0.9, end = add(r.O, mulv(r.D, len * 0.985));
    if (r.kind === 'pointer') {
      const mid = mulv(add(r.O, end), 0.5), U = mulv(sub(end, r.O), 0.5), Rv = mulv(nrm(cross(U, mid)), 0.0035);
      gl.uniform3fv(SP.C, mid); gl.uniform3fv(SP.R, Rv); gl.uniform3fv(SP.U, U);
      gl.uniform4f(SP.c, 0.37 * 0.7, 0.85 * 0.7, 1 * 0.7, 0.7); gl.bindTexture(gl.TEXTURE_2D, whiteT); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    }
    const d = nrm(end), cs = Math.hypot(...end) * (r.kind === 'gaze' ? 0.07 : 0.03), yw = Math.atan2(d[0], -d[2]), pt = Math.asin(Math.max(-1, Math.min(1, d[1])));
    const cy = Math.cos(yw), sy = Math.sin(yw), sp = Math.sin(pt), cp = Math.cos(pt);
    gl.uniform3fv(SP.C, end); gl.uniform3fv(SP.R, [cy * cs / 2, 0, sy * cs / 2]); gl.uniform3fv(SP.U, [-sy * sp * cs / 2, cp * cs / 2, cy * sp * cs / 2]);
    gl.uniform4f(SP.c, 1, 1, 1, 1); gl.bindTexture(gl.TEXTURE_2D, cursorT[r.kind === 'gaze' ? Math.round(Math.min(1, gazeF) * 20) : 0]); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  });
}

/* ---------- headset (WebXR) ---------- */
async function startXR() {
  if (!initGL()) { toast(tr('Could not start VR')); return; }
  let s;
  try { s = await navigator.xr.requestSession('immersive-vr', { optionalFeatures: ['local-floor', 'hand-tracking'] }); }
  catch (e) { toast(tr('Could not start VR') + ': ' + (e && e.message || e)); return; }
  xr = s; mode = 'xr';
  try {
    try { if (gl.makeXRCompatible) await gl.makeXRCompatible(); } catch (_) {}
    s.updateRenderState({ baseLayer: new XRWebGLLayer(s, gl, { antialias: true, depth: false }), depthNear: 0.05, depthFar: 200 });
    xrRef = await s.requestReferenceSpace('local');
    s.addEventListener('end', () => { xr = null; cleanup(); });
    s.addEventListener('select', e => {
      try {
        const rp = e.frame.getPose(e.inputSource.targetRaySpace, xrRef); if (!rp) return;
        const r = rayFromPose(rp); const h = pick(r.O, r.D); if (h) activate(h.it);
      } catch (_) {}
    });
    await enterCommon();
    s.requestAnimationFrame(frameXR);
  } catch (e) { toast(tr('Could not start VR') + ': ' + (e && e.message || e)); try { s.end(); } catch (_) { cleanup(); } }
}
let headPos = [0, 0, 0];
function rayFromPose(rp, kind) {
  const p = rp.transform.position, o = rp.transform.orientation, q = [o.x, o.y, o.z, o.w];
  return { O: sub([p.x, p.y, p.z], headPos), D: nrm(fwdQ(q)), kind: kind || 'pointer' };
}
function frameXR(t, fr) {
  if (!xr || mode !== 'xr') return;
  xr.requestAnimationFrame(frameXR);
  const pose = fr.getViewerPose(xrRef); if (!pose) return;
  const layer = xr.renderState.baseLayer, tp = pose.transform.position, to = pose.transform.orientation;
  headPos = [tp.x, tp.y, tp.z]; head.q = [to.x, to.y, to.z, to.w]; head.yaw = yawQ(head.q); head.known = true;
  const rays = []; let pointers = 0;
  for (const src of xr.inputSources) {
    if (src.targetRayMode === 'tracked-pointer') {
      pointers++;
      const rp = fr.getPose(src.targetRaySpace, xrRef); if (rp) rays.push(rayFromPose(rp, 'pointer'));
      const gp = src.gamepad; if (gp) padInput(src, gp);
    } else if (src.targetRayMode === 'gaze') {
      const rp = fr.getPose(src.targetRaySpace, xrRef); if (rp) rays.push(rayFromPose(rp, 'gaze'));
    }
  }
  usePointers = pointers > 0;
  if (!pointers && !rays.some(r => r.kind === 'gaze')) rays.push({ O: [0, 0, 0], D: fwdQ(head.q), kind: 'gaze' });
  const now = performance.now();
  if (!intro && !introShown) { introShown = true; showIntro(); }
  update(now, rays);
  gl.bindFramebuffer(gl.FRAMEBUFFER, layer.framebuffer);
  gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
  const toHead = M.trans(tp.x, tp.y, tp.z);
  for (const v of pose.views) {
    const vp = layer.getViewport(v); if (!vp) continue;
    gl.viewport(vp.x, vp.y, vp.width, vp.height);
    const V = v.transform.inverse.matrix;
    drawEye(v.projectionMatrix, M.rotOnly(V), M.mul(V, toHead));
  }
}
// controller buttons: A/B/X/Y opens the menu, thumbstick turns
function padInput(src, gp) {
  const prev = pads.get(src) || { menu: false, turn: 0 };
  const menu = !!((gp.buttons[4] && gp.buttons[4].pressed) || (gp.buttons[5] && gp.buttons[5].pressed));
  if (menu && !prev.menu) { panel ? closePanel() : openMenu(); }
  const ax = gp.axes.length >= 4 ? gp.axes[2] : (gp.axes[0] || 0);
  let turn = prev.turn;
  if (Math.abs(ax) > 0.7 && !turn && !panel) { turn = Math.sign(ax); off = wrapA(off + turn * SNAP); }
  else if (Math.abs(ax) < 0.3) turn = 0;
  pads.set(src, { menu, turn });
}

/* ---------- phone VR box and computer preview ---------- */
const screenAngle = () => ((screen.orientation && screen.orientation.angle) || window.orientation || 0) * D2R;
function onOri(e) { if (e.alpha === null || e.alpha === undefined) return; ori = [e.alpha * D2R, e.beta * D2R, e.gamma * D2R]; }
function boxQ() { return mode === 'box' && ori ? devQ(ori[0], ori[1], ori[2], screenAngle()) : ypQ(drag.yaw, drag.pitch); }
async function startBox(preview) {
  // these two must run straight from the tap
  const ov = $('#vrOv');
  if (!preview) {
    try { const fs = ov.requestFullscreen || ov.webkitRequestFullscreen; if (fs) { const r = fs.call(ov); if (r && r.then) r.then(() => screen.orientation && screen.orientation.lock && screen.orientation.lock('landscape').catch(() => {})).catch(() => {}); } } catch (_) {}
  }
  let perm = Promise.resolve('granted');
  if (!preview && window.DeviceOrientationEvent && typeof DeviceOrientationEvent.requestPermission === 'function') perm = DeviceOrientationEvent.requestPermission().catch(() => 'denied');
  if (!initGL()) { toast(tr('Could not start VR')); return; }
  mode = preview ? 'preview' : 'box';
  ov.classList.add('on'); ov.classList.toggle('box', !preview); ov.classList.toggle('preview', !!preview);
  document.body.classList.add('vr-on');
  $('#vrHint').textContent = preview ? tr('Drag to look around. The dot in the middle chooses what it rests on.') : '';
  if (!preview) {
    if ((await perm) !== 'granted') toast(tr('Motion access was declined'));
    addEventListener('deviceorientation', onOri);
    gyroWait = performance.now();
    try { if (navigator.wakeLock) wakeLock = await navigator.wakeLock.request('screen'); } catch (_) {}
  }
  fitCanvas();
  await enterCommon();
  if (mode) raf = requestAnimationFrame(frameBox);
}
function fitCanvas() {
  if (!cv) return;
  const dpr = Math.min(window.devicePixelRatio || 1, 2), w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr);
  if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
}
let introShown = false;
function frameBox(now) {
  if (mode !== 'box' && mode !== 'preview') return;
  raf = requestAnimationFrame(frameBox);
  fitCanvas();
  if (mode === 'box' && !ori && gyroWait && performance.now() - gyroWait > 1500) { gyroWait = 0; $('#vrHint').textContent = tr('Drag to look around. The dot in the middle chooses what it rests on.'); }
  // on a phone, wait for the first motion-sensor reading so the start view doesn't jump
  head.q = boxQ(); head.yaw = yawQ(head.q); head.known = mode === 'preview' || !!ori || !gyroWait;
  if (!introShown && head.known) { introShown = true; showIntro(); }
  update(performance.now(), [{ O: [0, 0, 0], D: fwdQ(head.q), kind: 'gaze' }]);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
  const W = cv.width, H = cv.height, hw = Math.floor(W / 2), P = M.persp(BOX_FOV * D2R, hw / H, 0.05, 200), V = M.viewQ(head.q);
  gl.viewport(0, 0, hw, H); drawEye(P, V, V);
  gl.viewport(hw, 0, W - hw, H); drawEye(P, V, V);
}
// drag to look (computer, or a phone without a motion sensor); a tap chooses what the dot rests on
let pd = null;
function onDown(e) { pd = { x: e.clientX, y: e.clientY, yaw: drag.yaw, pitch: drag.pitch, moved: false }; try { e.target.setPointerCapture(e.pointerId); } catch (_) {} }
function onMove(e) {
  if (!pd) return; const dx = e.clientX - pd.x, dy = e.clientY - pd.y;
  if (Math.hypot(dx, dy) > 6) pd.moved = true;
  if (mode === 'preview' || !ori) { const k = (BOX_FOV * D2R) / (cv.clientHeight || 600); drag.yaw = pd.yaw - dx * k; drag.pitch = Math.max(-1.55, Math.min(1.55, pd.pitch + dy * k)); }
}
function onUp() { if (pd && !pd.moved) { const h = pick([0, 0, 0], fwdQ(head.q)); if (h) activate(h.it); } pd = null; }

/* ---------- entering and leaving ---------- */
async function enterCommon() {
  const was = T.cur && T.cur(), wasPlaying = T.playing && T.playing();
  try { if (T.stopPlay) T.stopPlay(); } catch (_) {}
  try { const v = T.viewer && T.viewer(); if (v) v.stopAutoRotate(); } catch (_) {}
  try { if ('speechSynthesis' in window) speechSynthesis.cancel(); } catch (_) {}
  voiceOn = !!(T.voiceOn && T.voiceOn()); guide = { on: !!wasPlaying, t0: performance.now(), lastF: -1 };
  introShown = false; off = 0; fade.v = 0; scene = null;
  const fonts = document.fonts ? Promise.all(['500 40px Inter', '600 40px Inter', '600 40px Outfit', lang() === 'ur' ? '500 40px "Noto Naskh Arabic"' : ''].filter(Boolean).map(f => document.fonts.load(f).catch(() => {}))) : Promise.resolve();
  const projs = Promise.all(Object.keys(T.PROJ || {}).map(k => projImg[k] ? 0 : loadImg(`media/${T.PROJ[k].r[0][0]}-t.jpg`).then(i => { projImg[k] = i; }).catch(() => {})));
  await Promise.race([Promise.all([fonts, projs]), new Promise(r => setTimeout(r, 2500))]);
  T.S.forEach(s => { if (!thumbImg[s.id]) loadImg(`thumbs/${s.f}.jpg`).then(i => { thumbImg[s.id] = i; }).catch(() => {}); });
  refreshDisc();
  const hash = location.hash.slice(1), start = was ? was.id : (T.byId[hash] ? hash : T.S[0].id);
  let yaw;
  try { const v = T.viewer && T.viewer(); if (v && was) yaw = v.getYaw() * D2R; } catch (_) {}
  track('vr_enter', { mode });
  await goScene(start, { yaw, force: true });
}
function exitVR() {
  if (mode === 'xr' && xr) { try { xr.end(); } catch (_) { cleanup(); } return; }
  cleanup();
}
function cleanup() {
  if (!mode) return;
  const last = scene, m = mode;
  mode = null; cancelAnimationFrame(raf); raf = 0;
  removeEventListener('deviceorientation', onOri); ori = null;
  const ov = $('#vrOv'); ov.classList.remove('on', 'box', 'preview'); document.body.classList.remove('vr-on');
  try { if (document.fullscreenElement || document.webkitFullscreenElement) (document.exitFullscreen || document.webkitExitFullscreen).call(document); } catch (_) {}
  try { if (screen.orientation && screen.orientation.unlock) screen.orientation.unlock(); } catch (_) {}
  try { if (wakeLock) wakeLock.release(); } catch (_) {} wakeLock = null;
  try { if ('speechSynthesis' in window) speechSynthesis.cancel(); } catch (_) {}
  closePanel(); freeItems(world); world = []; notes.forEach(n => freeTex(n.tex)); notes = []; intro = null; loadNote = null;
  freeTex(panoT); panoT = null; scene = null; guide.on = false;
  if (disc) { freeTex(disc.tex); disc = null; }
  // bring the normal tour to the place the visitor reached in VR
  try {
    const v = T.viewer && T.viewer(), c = T.cur && T.cur();
    if (v && last && (!c || c.id !== last.id)) T.go(last.id);
    if (v && T.rotOn && T.rotOn()) v.startAutoRotate(-2);
  } catch (_) {}
  track('vr_exit', { mode: m, scene: last ? last.id : '' });
}

/* ---------- buttons and the help dialog on the page ---------- */
const ICON = '<svg viewBox="0 0 24 24"><path d="M3 9a3 3 0 0 1 3-3h12a3 3 0 0 1 3 3v5a3 3 0 0 1-3 3h-3.2l-1.6-2.2a1.5 1.5 0 0 0-2.4 0L9.2 17H6a3 3 0 0 1-3-3z"/><circle cx="8" cy="11.5" r="1.6"/><circle cx="16" cy="11.5" r="1.6"/></svg>';
const UA = navigator.userAgent;
const isHeadset = /OculusBrowser|Quest|Pico|Wolvic/i.test(UA);
const isPhone = !isHeadset && (/Android.+Mobile|iPhone|iPod/i.test(UA) || (matchMedia('(pointer:coarse)').matches && Math.min(screen.width, screen.height) < 560));
let xrOK = false;
if (navigator.xr && navigator.xr.isSessionSupported) navigator.xr.isSessionSupported('immersive-vr').then(v => { xrOK = !!v; }).catch(() => {});

function onVR() {
  if (mode) return;
  if (isPhone) return startBox(false);
  if (xrOK) return startXR();
  openDlg();
}
function openDlg() {
  $('#vrDlgS').hidden = !!window.isSecureContext;
  $('#vrDlg').classList.remove('gone'); $('#vrPrev').focus();
}
function closeDlg() { $('#vrDlg').classList.add('gone'); }
function inject() {
  const st = document.createElement('style');
  st.textContent = `
#vrOv{position:fixed;inset:0;z-index:60;background:#000;display:none;touch-action:none;user-select:none;-webkit-user-select:none}
#vrOv.on{display:block}
#vrCv{position:absolute;inset:0;width:100%;height:100%;display:block}
#vrMid{position:absolute;left:50%;top:0;bottom:0;width:2px;margin-left:-1px;background:rgba(255,255,255,.28);pointer-events:none}
#vrX{position:absolute;left:50%;top:max(8px,env(safe-area-inset-top));transform:translateX(-50%);height:40px;padding:0 16px;border-radius:999px;border:1px solid rgba(255,255,255,.28);background:rgba(10,16,20,.72);color:#fff;font:600 14px Inter,system-ui,sans-serif;z-index:2;cursor:pointer}
#vrHint{position:absolute;left:50%;bottom:max(12px,env(safe-area-inset-bottom));transform:translateX(-50%);max-width:min(560px,90%);padding:8px 14px;border-radius:12px;background:rgba(10,16,20,.72);color:#dfe8eb;font:500 13px Inter,system-ui,sans-serif;text-align:center;pointer-events:none}
#vrHint:empty{display:none}
#vrRot{position:absolute;inset:0;display:none;place-items:center;text-align:center;padding:24px;background:rgba(5,9,11,.9);color:#fff;font:500 17px/1.45 Inter,system-ui,sans-serif;z-index:3}
#vrRot svg{width:72px;height:72px;margin:0 auto 14px;display:block;fill:none;stroke:#5fd8ff;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
@media (orientation:portrait){#vrOv.box #vrRot{display:grid}}
.go-btn.vr-go{display:flex;align-items:center;justify-content:center;gap:8px;margin:10px auto 0;min-width:200px;height:46px;font-size:15px}
.go-btn.vr-go svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linejoin:round}
#vrDlg .card{text-align:left}#vrDlg h2{font-size:28px;margin-bottom:12px}#vrDlg p{margin:0 0 12px}
#vrDlg .warn{color:#ffcf7a}#vrDlg .row{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px}#vrDlg .row .go-btn{min-width:0;flex:1}
body.vr-on #app{visibility:hidden}
@media (max-height:560px){#splash{overflow-y:auto;place-items:start center}#splash .card{margin:auto 0;padding:16px 24px}#splash .brand{width:min(170px,50%);margin-bottom:8px}#splash .card p{margin-bottom:12px}#splash .hints{margin-top:12px}}`;
  document.head.appendChild(st);
  document.body.insertAdjacentHTML('beforeend', `
<div id="vrOv" aria-label="VR view"><canvas id="vrCv"></canvas><div id="vrMid"></div>
  <button id="vrX" type="button">✕ <span data-tr="Exit VR">${tr('Exit VR')}</span></button><div id="vrHint"></div>
  <div id="vrRot"><div><svg viewBox="0 0 24 24"><rect x="6" y="2" width="12" height="20" rx="2"/><path d="M2 14a10 10 0 0 0 7 7M22 10a10 10 0 0 0-7-7"/><path d="M9 21l0-3M9 21l-3 0M15 3l0 3M15 3l3 0"/></svg><span data-tr="Turn your phone sideways, then place it in the VR box.">${tr('Turn your phone sideways, then place it in the VR box.')}</span></div></div>
</div>
<div id="vrDlg" class="scrim gone" role="dialog" aria-modal="true" aria-labelledby="vrDlgT"><div class="card glass">
  <h2 id="vrDlgT" data-tr="VR headset / VR box">${tr('VR headset / VR box')}</h2>
  <p data-tr="Meta Quest, Pico or Apple Vision Pro: open this page in the headset’s web browser and press the VR button.">${tr('Meta Quest, Pico or Apple Vision Pro: open this page in the headset’s web browser and press the VR button.')}</p>
  <p data-tr="Phone VR box: open this page on the phone, press the VR button, then place the phone in the box.">${tr('Phone VR box: open this page on the phone, press the VR button, then place the phone in the box.')}</p>
  <p class="warn" id="vrDlgS" data-tr="VR needs a secure web address (https://). Put the tour on your website, then open it from there.">${tr('VR needs a secure web address (https://). Put the tour on your website, then open it from there.')}</p>
  <div class="row"><button class="go-btn" id="vrPrev" type="button" data-tr="Preview here">${tr('Preview here')}</button><button class="go-btn ghost" id="vrDX" type="button" data-tr="Close">${tr('Close')}</button></div>
</div></div>`);
  // toolbar button, next to fullscreen
  const tools = $('#tools');
  if (tools) {
    const b = document.createElement('button'); b.className = 'ib'; b.id = 'bVR'; b.type = 'button';
    b.title = tr('VR headset / VR box'); b.setAttribute('aria-label', tr('VR headset / VR box')); b.innerHTML = ICON;
    tools.insertBefore(b, $('#bFull') || null); b.onclick = onVR;
    // keep its tooltip in the chosen language
    try { new MutationObserver(() => { b.title = tr('VR headset / VR box'); b.setAttribute('aria-label', b.title); }).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] }); } catch (_) {}
  }
  // button on the start screen
  const enter = $('#enter');
  if (enter) {
    enter.insertAdjacentHTML('afterend', `<button class="go-btn ghost vr-go" id="vrGo" type="button">${ICON}<span data-tr="View in VR headset / VR box">${tr('View in VR headset / VR box')}</span></button>`);
    $('#vrGo').onclick = () => { const e = $('#enter'); if (e && !e.disabled) e.click(); onVR(); };
  }
  const dl = $('#help dl');
  if (dl) dl.insertAdjacentHTML('beforeend', `<dt data-tr="VR button">${tr('VR button')}</dt><dd data-tr="View the tour in a VR headset or a phone VR box">${tr('View the tour in a VR headset or a phone VR box')}</dd>`);
  $('#vrX').onclick = exitVR;
  $('#vrPrev').onclick = () => { closeDlg(); startBox(true); };
  $('#vrDX').onclick = closeDlg;
  $('#vrDlg').addEventListener('click', e => { if (e.target.id === 'vrDlg') closeDlg(); });
  const c = $('#vrCv');
  c.addEventListener('pointerdown', onDown); c.addEventListener('pointermove', onMove); c.addEventListener('pointerup', onUp); c.addEventListener('pointercancel', () => { pd = null; });
  // keys: Esc leaves VR; the tour's own shortcuts are paused while in VR
  addEventListener('keydown', e => {
    if (!$('#vrDlg').classList.contains('gone')) { if (e.key === 'Escape') { closeDlg(); e.stopPropagation(); } return; }
    if (!mode) return;
    e.stopPropagation(); e.preventDefault();
    if (e.key === 'Escape') exitVR();
  }, true);
  // leaving fullscreen on a phone (back button) leaves VR
  const fsc = () => { if (mode === 'box' && !(document.fullscreenElement || document.webkitFullscreenElement) && fsWas) exitVR(); fsWas = !!(document.fullscreenElement || document.webkitFullscreenElement); };
  let fsWas = false; document.addEventListener('fullscreenchange', fsc); document.addEventListener('webkitfullscreenchange', fsc);
  addEventListener('resize', fitCanvas);
}
inject();
// for testing in a browser console: SVVR.state()
window.SVVR = { enter: onVR, preview: () => startBox(true), exit: exitVR, look: (yawDeg, pitchDeg) => { drag.yaw = yawDeg * D2R; drag.pitch = pitchDeg * D2R; },
  panelItems: () => (panel ? { yaw: panel.yaw * 180 / Math.PI, items: panel.items.map(it => ({ x: it.x, y: it.y, w: it.w, h: it.h, hit: !!it.hit })) } : null),
  items: () => world.map(it => ({ yaw: +(it.yaw * 180 / Math.PI).toFixed(1), pitch: +(it.pitch * 180 / Math.PI).toFixed(1), nav: !!it.nav, hit: !!it.hit })),
  state: () => ({ mode, scene: scene && scene.id, panel: panel && panel.kind, busy, off, headYaw: head.yaw, headPitch: headPitch(), guide: guide.on, voice: voiceOn, items: world.length }) };
})();
