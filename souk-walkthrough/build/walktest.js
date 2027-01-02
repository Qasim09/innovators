/* Walks between every pair of rooms in every home and checks the visitor never leaves the open floor. node walktest.js [1-22 ... | hall | 67/1 ... | 67/hall | r/hall]: without numbers the show homes */
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 320, height: 240 } }); let bad = 0; p.on('pageerror', e => { bad++; console.log('PAGE ERROR', e.message); });
  await p.goto('file://' + path.join(__dirname, '..', 'index.html') + '?shot=1&fx=0'); await p.waitForFunction(() => document.body.dataset.view === 'tower', null, { timeout: 90000 }); console.log('opens from disk: ok');
  const list = process.argv.slice(2).map(a => { const [q, s] = a.includes('/') ? a.split('/') : ['34', a]; return [/^\d\d/.test(q) ? q[0] : q.toUpperCase(), s === 'hall' ? 'w' + q : 'a' + q + '_' + s]; });
  for (const [f, u] of list.length ? list : [['5', 'studio'], ['6', 'bed1'], ['8', 'bed2']]) {
    const r = await p.evaluate(async ([f, u]) => {
      const v = SOUK_VIEWER, idle = async () => { for (let i = 0; i < 9000; i++) { v.step(.05); if (i % 8 === 0) await new Promise(r => setTimeout(r, 0)); if (!v.flying && !v.S.busy) { await new Promise(r => setTimeout(r, 30)); if (!v.flying && !v.S.busy) return; } } };
      await idle(); if (v.S.home) { document.querySelector('#home').click(); await new Promise(r => setTimeout(r, 600)); await idle(); }
      if (/^(a\d|w)/.test(u)) { v.openFloor(f); await new Promise(r => setTimeout(r, 50)); await idle(); if (u === 'wr') v.walkRoof(v.S.floor); else if (u[0] === 'w') v.walkFloor(); else { const n = +u.split('_')[1]; v.choose(n); await idle(); v.stepInside(v.S.unit); } } else v.enter(SOUK_CONFIG.floors.find(x => x.id === f), u); await new Promise(r => setTimeout(r, 50)); await idle(); const h = v.S.home, ids = h.rooms.map(r => r.id), out = []; let n = 0;
      for (const a of ids) for (const c of ids) if (a !== c) { v.walkTo(a); await idle(); v.walkTo(c); let off = 0, worst = 0; for (let i = 0; i < 2000 && v.flying; i++) { v.step(.05); const [x, z] = v.loc(h, v.cam.position); if (!v.inside(h, x, z)) { const s = v.snap(h, [x, z]); worst = Math.max(worst, Math.hypot(s[0] - x, s[1] - z)); off++; } } n++; const w = v.loc(h, v.cam.position), e = Math.hypot(w[0] - h[c].cam[0], w[1] - h[c].cam[2]); if (worst > .10 || e > .05 || v.S.view !== 'room') out.push(a + '>' + c + ' strays ' + worst.toFixed(2) + ' ends ' + e.toFixed(2)); }
      return n + ' walks, ' + (out.length ? 'PROBLEMS ' + out.join('; ') : 'all stay on open floor');
    }, [f, u]); console.log(u, r); if (/PROBLEMS/.test(r)) bad++;
  }
  await b.close(); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
