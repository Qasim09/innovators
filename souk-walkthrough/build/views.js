/* Which balconies really see the dam and the airport. For every apartment: stand on its balcony at eye height, put a coloured ball in the direction of the view and count how much of it
   the building leaves visible. (That the land between leaves both in view from floor 3 upwards is checked by land.py.)   node views.js <floors…>   prints JSON for config.js views */
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), root = path.join(__dirname, '..');
(async () => {
  const srv = http.createServer((q, r) => fs.readFile(path.join(root, q.url.split('?')[0]), (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': /css$/.test(q.url) ? 'text/css' : /html/.test(q.url) ? 'text/html' : 'application/octet-stream' }); r.end(d); })).listen(0);
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), res = {};
  for (const f of process.argv.slice(2)) {
    const p = await b.newPage({ viewport: { width: 320, height: 200 } }); p.on('pageerror', e => console.error('ERR', e.message)); await p.goto(`http://127.0.0.1:${srv.address().port}/index.html?shot=1&fx=0&floor=${f}`); await p.waitForFunction(() => document.body.dataset.view !== 'load', null, { timeout: 100000 });
    res[f] = await p.evaluate(async (fl) => {
      const v = SOUK_VIEWER, T = v.T, C = SOUK_CONFIG, sleep = t => new Promise(r => setTimeout(r, t)), settle = async () => { for (let i = 0; i < 3000; i++) { v.step(.05); await sleep(0); if (!v.flying && !v.S.busy) { await sleep(40); if (!v.flying && !v.S.busy) break; } } };
      const f = C.floors.find(x => x.id === fl), L = C.inside[f.plan] || [0], out = {}; let U = []; await settle(); if (f.walk) { v.walkRoof(f); await settle(); } else { for (let i = 0; i < 300 && !v.F; i++) { v.step(.05); await sleep(20); } await settle(); U = v.F.units.map(u => [u.n, u.p]); v.choose(L[0]); await settle(); v.stepInside(v.S.unit); await settle(); }
      let h = v.S.home; const first = h; ['city', 'trees', 'site'].forEach(k => { v.W[k].visible = false; }); const rt = new T.WebGLRenderTarget(96, 60), cam = new T.PerspectiveCamera(13, 1.6, .05, 400), buf = new Uint8Array(96 * 60 * 4), ball = new T.Mesh(new T.SphereGeometry(8, 24, 16), new T.MeshBasicMaterial({ color: '#ff00ff', fog: false, toneMapped: false })); v.scene.add(ball);
      const count = (eye, pin) => { const d = pin.clone().sub(eye).normalize(); cam.position.copy(eye); cam.up.set(0, 1, 0); cam.lookAt(pin); cam.updateMatrixWorld(); ball.position.copy(eye).addScaledVector(d, 120); ball.updateMatrixWorld(); v.R.setRenderTarget(rt); v.R.render(v.scene, cam); v.R.readRenderTargetPixels(rt, 0, 0, 96, 60, buf); v.R.setRenderTarget(null); let n = 0; for (let i = 0; i < buf.length; i += 4) if (buf[i] > 200 && buf[i + 1] < 60 && buf[i + 2] > 200) n++; return n; };
      const vis = v.scene.children.map(o => o.visible); v.scene.children.forEach(o => { o.visible = o === ball; }); const wide = (eye, pin) => { ball.scale.setScalar(7); cam.fov = 17; cam.updateProjectionMatrix(); const n = count(eye, pin) / 5760; ball.scale.setScalar(1); cam.fov = 13; cam.updateProjectionMatrix(); return n; };
      const full = count(new T.Vector3(0, 20, 0), new T.Vector3(0, 20, 500)); v.scene.children.forEach((o, i) => { o.visible = vis[i]; }); ball.visible = true;
      const through = (e, pin, own) => { const k = Math.hypot(pin.x - e.x, pin.z - e.z), dx = (pin.x - e.x) / k, dz = (pin.z - e.z) / k; let len = 0;      // more than a balcony's depth of another home, in plan: does the line of sight run through another home?
        for (let s = .5; s < 95; s += .25) { const X = (e.x + dx * s + 5) * 100, Y = (e.z + dz * s + 45.6) * 100; for (const [n, p] of U) { if (n === own) continue; let i = false; for (let a = 0, b = p.length - 2; a < p.length; b = a, a += 2) if ((p[a + 1] > Y) !== (p[b + 1] > Y) && X < (p[b] - p[a]) * (Y - p[a + 1]) / (p[b + 1] - p[a + 1]) + p[a]) i = !i; if (i) { if ((len += .25) > 2.4) return true; break; } } } return false; };
      const glass = g => g.traverse(o => { if (/^glass/.test(o.name)) o.visible = false; }); glass(v.scene);
      for (const n of L) {
        if (n && n !== first.m.unit) { const prev = h; h = await v.home('a' + f.plan + '_' + n); prev.g.visible = false; h.g.position.set(h.m.pos[0], f.y0 + .13, h.m.pos[1]); h.g.rotation.y = h.m.rot; h.g.visible = true; h.g.updateMatrixWorld(true); glass(h.g); }
        let B = h.rooms.filter(r => n ? /^(balcony|terrace|pool|deck)/.test(r.id) : true); const o = {}; if (!B.length) B = h.rooms.filter(r => /^(bed|lounge)/.test(r.id));      // no balcony: from the window
        for (const k of ['dam', 'airport']) { const pin = new T.Vector3(...v.SITE.pins[k]); let best = null;
          for (const r of B) { const c = [[r.cam[0], r.cam[2]], r.at]; for (let a = 0; a < 8; a++) for (const q of n && !/^(balcony|terrace|pool|deck)/.test(r.id) ? [1, 1.8, 2.6] : [.7, 1.4]) c.push([r.at[0] + q * Math.cos(a * .785), r.at[1] + q * Math.sin(a * .785)]);
            for (const q of c) { if (!v.inside(h, q[0], q[1])) continue; const e = v.out(h, q[0], 1.5, q[1]); if (through(e, pin, n) || count(e, pin) / full < .8) continue; const s = wide(e, pin) - (n ? .04 : 0) * Math.hypot(q[0] - r.cam[0], q[1] - r.cam[2]); if (!best || s > best[0]) best = [s, q[0], q[1], r.id]; } }
          if (best && best[0] > .3) o[k] = [+best[1].toFixed(2), +best[2].toFixed(2), best[3]]; }
        if (o.dam || o.airport) out[n] = o; }
      return out; }, f);
    console.error(f, 'dam', Object.keys(res[f]).filter(n => res[f][n].dam).join(' '), '| airport', Object.keys(res[f]).filter(n => res[f][n].airport).join(' ')); await p.close();
  }
  console.log(JSON.stringify(res)); await b.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
