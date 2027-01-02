/* Screenshots for checking and for the room thumbnails.
   node shots.js <outdir> <name:floor:unit:room|plan|tower|info> ...   options: SIZE=1280x760 PHONE=1 URL=... */
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), root = path.join(__dirname, '..');
const sheet = f => ({ 3: '34', 4: '34', 6: '67', 7: '67' })[f] || f.toLowerCase();
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.jpg': 'image/jpeg', '.png': 'image/png' };
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html')); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': mime[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
  const base = process.env.URL || `http://127.0.0.1:${srv.address().port}/index.html`, [w, h] = (process.env.SIZE || '1280x760').split('x').map(Number), [out, ...jobs] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: w, height: h }, hasTouch: !!process.env.PHONE, isMobile: !!process.env.PHONE }); p.on('pageerror', e => console.log('PAGE ERROR', e.message)); p.on('console', m => { if (/error|warn/i.test(m.type()) && !/GPU stall|404|fonts\.g|ERR_/.test(m.text())) console.log(m.type(), m.text().slice(0, 400)); });
  await p.goto(base + '?shot=1' + (process.env.FX ? '' : '&fx=0')); await p.waitForFunction(() => document.body.dataset.view !== 'load' || /not|cannot|update/.test(document.querySelector('#load p').textContent), null, { timeout: 100000 }); await p.addStyleTag({ content: '*{transition:none!important}' + (process.env.BARE ? 'body>*:not(#gl){display:none!important}body::before{display:none}' : '') });
  const settle = () => p.evaluate(async () => { const v = SOUK_VIEWER; for (let i = 0; i < 4000; i++) { v.step(.05); await new Promise(r => setTimeout(r, 0)); if (!v.flying && !v.S.busy) { await new Promise(r => setTimeout(r, 60)); if (!v.flying && !v.S.busy) break; } } v.draw(); });
  const has = async (n) => { try { await p.waitForFunction(n, null, { timeout: 30000 }); } catch (e) { console.log('timeout', n); } };
  for (const j of jobs) {
    const [name, fl, unit, room] = j.split(':'); const t = Date.now(); await settle();
    if (/^@/.test(fl || '')) { const [th, ph, r, x, y, z] = fl.slice(1).split(',').map(Number); await p.evaluate(([th, ph, r, x, y, z]) => { const o = SOUK_VIEWER.orbit; Object.assign(o, { th, ph, r, vth: 0, vph: 0 }); o.t.set(x, y, z); }, [th, ph, r, x, y, z]); await settle(); await p.screenshot({ path: `${out}/${name}.png` }); console.log(name); continue; }
    if (fl === 'top') { await p.evaluate(() => document.querySelector('#above').click()); await settle(); await p.screenshot({ path: `${out}/${name}.png` }); console.log(name); continue; }
    if (fl && (!unit || unit === '2d' || /^u\d/.test(unit))) { await p.evaluate(f => { SOUK_VIEWER.openFloor(f); }, fl); for (let i = 0; i < 200 && await p.evaluate(f => SOUK_VIEWER.S.busy || (!SOUK_VIEWER.F && f !== 'R'), fl); i++) await p.waitForTimeout(50); await settle(); await p.evaluate(u => SOUK_VIEWER.flatten(u === '2d'), unit); await settle(); if (/^u/.test(unit || '')) { await p.evaluate(n => SOUK_VIEWER.choose(n), +unit.slice(1)); await settle(); } await p.evaluate(() => SOUK_VIEWER.draw()); await p.screenshot({ path: `${out}/${name}.png` }); console.log(name); continue; }
    if (/^(a\d+|hall)$/.test(unit || '')) {
      const id = unit === 'hall' ? 'w' + sheet(fl) : 'a' + sheet(fl) + '_' + unit.slice(1);
      if (await p.evaluate(([f, i]) => !SOUK_VIEWER.S.home || SOUK_VIEWER.S.floor.id !== f || SOUK_VIEWER.S.home.id !== i, [fl, id])) {
        if (await p.evaluate(() => !!SOUK_VIEWER.S.home)) { await p.evaluate(() => (document.querySelector('#panel [data-a=floor]') || document.querySelector('#plan')).click()); await p.waitForTimeout(600); await settle(); }
        if (await p.evaluate(f => (!SOUK_VIEWER.F && f !== 'R') || !SOUK_VIEWER.S.floor || SOUK_VIEWER.S.floor.id !== f, fl)) { await p.evaluate(f => { SOUK_VIEWER.openFloor(f); }, fl); await p.waitForTimeout(100); await settle(); }
        await p.evaluate(u => { if (u === 'hall') { if (SOUK_VIEWER.S.floor.walk) SOUK_VIEWER.walkRoof(SOUK_VIEWER.S.floor); else SOUK_VIEWER.walkFloor(); } else { SOUK_VIEWER.choose(+u.slice(1)); } }, unit); await settle(); if (unit !== 'hall') { await p.evaluate(() => { SOUK_VIEWER.stepInside(SOUK_VIEWER.S.unit); }); await settle(); }
      }
    } else if (fl && await p.evaluate(([f, u]) => !SOUK_VIEWER.S.home || SOUK_VIEWER.S.floor.id !== f || SOUK_VIEWER.S.home.id !== u, [fl, unit])) {
      if (await p.evaluate(() => !!SOUK_VIEWER.S.home)) { await p.evaluate(() => document.querySelector('#home').click()); await p.waitForTimeout(500); await settle(); }
      if (!unit) await p.evaluate(f => SOUK_VIEWER.openFloor(f), fl); else { await p.evaluate(([f, u]) => { SOUK_VIEWER.enter(SOUK_CONFIG.floors.find(x => x.id === f), u); }, [fl, unit]); await settle(); }
    }
    await settle(); if (room && room !== 'plan') { await p.evaluate(r => { SOUK_VIEWER.walkTo(r); }, room); await settle(); } else if (room === 'plan' && await p.evaluate(() => SOUK_VIEWER.S.view !== 'plan')) { await p.evaluate(() => { SOUK_VIEWER.plan(); }); await settle(); }
    await p.waitForTimeout(150); await p.evaluate(() => SOUK_VIEWER.draw()); await p.screenshot({ path: `${out}/${name}.${process.env.BARE ? 'jpg' : 'png'}`, ...(process.env.BARE ? { type: 'jpeg', quality: 82 } : {}) }); console.log(name, Date.now() - t, 'ms');
  }
  await b.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
