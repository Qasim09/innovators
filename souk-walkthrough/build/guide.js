/* Where the walking arrows stand: every doorway of every home, from the drawing, and the way points of every storey.
   node guide.js        writes ../data/guide.js and says what it could not place
   homes:    c = rooms [id, outline], d = doorways [x, z, room, room], 'out' is the front door, 'balcony' the open air
   storeys:  p = way points [x, z, name of the nearest stop] along the shortest ways between the stops */
const fs = require('fs'), path = require('path'), zlib = require('zlib'), R = path.join(__dirname, '..'), src = fs.readFileSync(R + '/viewer.js', 'utf8').split('\n');
const grab = n => { const i = src.findIndex(l => l.startsWith('function ' + n + '(')); let j = i; while (!(src[j] === '}' || (j === i && /\}\s*(\/\/.*)?$/.test(src[j]) && src[i].split('{').length === src[i].split('}').length))) j++; return src.slice(i, j + 1).join('\n'); };
const W = new Function(['const mix = (a, b, t) => a + (b - a) * t;', ...['inside', 'clear', 'snap', 'route', 'thin'].map(grab), 'return { inside, clear, snap, route, thin };'].join('\n'))();
const r2 = v => Math.round(v * 100) / 100, dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), OUT = {}; let doors = 0, points = 0, notes = 0;
const note = (...a) => { notes++; console.log(...a); };
function load(id) { const s = fs.readFileSync(`${R}/data/${id}.js`, 'utf8').split('"').find(x => x.length > 5000), b = zlib.gunzipSync(Buffer.from(s, 'base64')), m = JSON.parse(b.subarray(4, 4 + b.readUInt32LE(0))).meta; return { id, m, floor: new Uint8Array(Buffer.from(m.walk.b, 'base64')) }; }
for (const K of ['34', '5', '67', '8']) {
  const L = JSON.parse(fs.readFileSync(`${__dirname}/layout${K}.json`)).units, cells = new Map(JSON.parse(fs.readFileSync(`${__dirname}/rooms${K}.json`)).rooms.map(r => [r.id, r]));
  for (const u of L) {
    const h = load(`a${K}_${u.n}`), c = Math.cos(h.m.rot || 0), s = Math.sin(h.m.rot || 0), lc = (x, z) => { x -= h.m.pos[0]; z -= h.m.pos[1]; return [r2(x * c - z * s), r2(x * s + z * c)]; };
    const name = new Map(u.rooms.map(r => [r.cell, r.id])), has = new Set(h.m.rooms.map(r => r.id)), d = [];
    for (const o of u.open) {
      const mine = o.r.filter(r => name.has(r)).map(r => name.get(r)); let a = o.p[0], b = o.p[o.p.length - 1], to;
      if (o.k === 'entry') to = 'out'; else if ((o.k === 'door' || o.k === 'open') && mine.length === 2) to = mine[1]; else if (o.k === 'win' && o.bal && has.has('balcony')) to = 'balcony'; else continue;
      if (to === 'balcony' && o.p.length === 2) { const l = Math.hypot(b[0] - a[0], b[1] - a[1]); let m = Math.max(2, Math.round(l / .85)); if (!(l / m >= .7 || m > 2)) m = 1; b = [a[0] + (b[0] - a[0]) / m, a[1] + (b[1] - a[1]) / m]; }
      const q = lc((a[0] + b[0]) / 2, -(a[1] + b[1]) / 2); if (!mine.length || d.some(e => dist(e, q) < .5)) continue;
      if (to !== 'out' && dist(W.snap(h, q), q) > .5) { note(h.id, 'no floor in the doorway', mine.join(), to, q.join()); continue; }
      d.push([...q, mine[0], to]); doors++;
    }
    for (const r of h.m.rooms) { const e = r.id, seen = new Set(['x']); let more = [h.m.rooms[0].id]; while (more.length) { const x = more.pop(); if (seen.has(x)) continue; seen.add(x); d.forEach(q => { if (q[2] === x) more.push(q[3]); if (q[3] === x) more.push(q[2]); }); } if (!seen.has(e)) note(h.id, 'no doorway leads to', e); }
    if (!d.some(q => q[3] === 'out')) note(h.id, 'no front door');
    OUT[h.id] = { c: u.rooms.map(r => [r.id, cells.get(r.cell).poly[0].map(p => lc(p[0] - 5, p[1] - 45.6)).flat()]), d };
  }
}
for (const K of ['34', '5', '67', '8', 'g', 'm', '1', '2', 'lg', 'b1', 'b2', 'r']) {
  const h = load('w' + K), at = h.m.rooms.map(r => W.snap(h, [r.cam[0], r.cam[2]])), P = [], add = p => { if (![...at, ...P].some(q => dist(p, q) < 3)) P.push(p.map(r2)); };
  const g = h.m.walk, air = p => { let b = p, v = -1; for (let x = -1.2; x <= 1.2; x += .15) for (let z = -1.2; z <= 1.2; z += .15) { const q = [p[0] + x, p[1] + z]; if (!W.clear(h, p, q)) continue; let k = 0; while (k < 1.5 && [0, 1, 2, 3, 4, 5, 6, 7].every(i => W.inside(h, q[0] + k * Math.cos(i * .785), q[1] + k * Math.sin(i * .785)))) k += .1; k -= Math.hypot(x, z) * .15; if (k > v) { v = k; b = q; } } return b; };
  for (let i = 0; i < at.length; i++) for (let j = i + 1; j < at.length; j++) { const w = W.route(h, at[i], at[j]); w.forEach((p, k) => { if (!k) return; const a = w[k - 1], n = Math.ceil(dist(a, p) / 9); for (let t = 1; t < n; t++) add(air([a[0] + (p[0] - a[0]) * t / n, a[1] + (p[1] - a[1]) * t / n])); if (k < w.length - 1) add(air(p)); }); }
  /* every open spot outside the shops must see a way point within 16 m */
  const U = h.m.shops ? JSON.parse(fs.readFileSync(R + '/data/f_' + K + '.js', 'utf8').match(/\{.*\}/s)[0]).units : [], shop = p => { const x = (p[0] + 5) * 100, y = (p[1] + 45.6) * 100; return U.some(u => { let c = false; const q = u.p, n = q.length; for (let i = 0, j = n - 2; i < n; j = i, i += 2) if ((q[i + 1] > y) !== (q[j + 1] > y) && x < (q[j] - q[i]) * (y - q[i + 1]) / (q[j + 1] - q[i + 1]) + q[i]) c = !c; return c; }); };
  const spots = []; for (let x = g.x; x < g.x + g.w * g.c; x += .9) for (let z = g.z; z < g.z + g.h * g.c; z += .9) if ([[0, 0], [.15, 0], [-.15, 0], [0, .15], [0, -.15]].every(o => W.inside(h, x + o[0], z + o[1])) && !shop([x, z])) spots.push([x, z]);
  const sees = (s, N) => N.filter(q => { const d = dist(s, q); return d < 16 && d > 1 && W.clear(h, s, q); }).length; let blind = spots.filter(s => sees(s, [...at, ...P]) < 1), first = blind.length;
  for (let k = 0; blind.length && k < 30; k++) { let b = null, n = 0; for (const c of spots) { const v = blind.filter(s => dist(s, c) < 16 && W.clear(h, s, c)).length; if (v > n) { n = v; b = c; } } if (!b || n < 2) break; P.push(b.map(r2)); blind = blind.filter(s => !(dist(s, b) < 16 && W.clear(h, s, b))); }
  OUT[h.id] = { p: P.map(p => { let b = 0, d = 1e9; at.forEach((q, i) => { const w = W.route(h, p, q); let l = 0; w.forEach((e, k) => { if (k) l += dist(e, w[k - 1]); }); if (l < d) { d = l; b = i; } }); return [...p, h.m.rooms[b].name]; }) }; points += P.length;
  console.log(h.id, at.length, 'stops,', P.length, 'way points,', spots.length, 'spots,', first, 'saw none before,', blind.length, 'see none now');
}
fs.writeFileSync(R + '/data/guide.js', 'window.SOUK_GUIDE=' + JSON.stringify(OUT) + ';\n'); console.log(Object.keys(OUT).length, 'plans,', doors, 'doorways,', points, 'way points,', notes, 'notes,', fs.statSync(R + '/data/guide.js').size >> 10, 'KB');
