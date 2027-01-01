/* Live inventory. Reads the same published Google Sheet as thesoukpk.com/inventory and hands each unit's status and price to the viewer.
   If the sheet cannot be reached, the copy saved in data/stock.js is used and the page says when it was saved. */
window.SOUK_LIVE = (function () {
  'use strict';
  var C = (window.SOUK_CONFIG || {}).stock || {}, units = {}, seen = '', fns = [], api = { live: false, at: null, size: 0 };

  function rows(text) {
    var out = [], row = [], v = '', q = false;
    for (var i = 0; i < text.length; i++) {
      var c = text[i];
      if (q) { if (c === '"' && text[i + 1] === '"') { v += '"'; i++; } else if (c === '"') q = false; else v += c; }
      else if (c === '"') q = true; else if (c === ',') { row.push(v.trim()); v = ''; }
      else if (c === '\n' || c === '\r') { if (v || row.length) { row.push(v.trim()); out.push(row); row = []; v = ''; } }
      else v += c;
    }
    if (v || row.length) { row.push(v.trim()); out.push(row); }
    return out;
  }
  function num(s) { var n = parseFloat(String(s || '').replace(/[^0-9.]/g, '')); return n > 0 ? n : 0; }
  function key(s) { var m = /^(G|M|[1-8])(?!\d)[^\d]*(\d+)$/.exec(String(s).toUpperCase().replace(/\s/g, '')); return m ? m[1] + '|' + +m[2] : ''; }      // "G-01" or "3F-12" to floor and number
  function state(s) {
    s = s.toLowerCase(); return !s || s === 'available' ? 'free' : /demand/.test(s) ? 'ask' : /sold/.test(s) ? 'sold' : /hold|reserv|book|token/.test(s) ? 'hold' : 'other';      // an empty status means available, as on the inventory page
  }
  function read(text) {
    var r = rows(text), h = (r.shift() || []).map(function (x) { return x.replace(/^\uFEFF/, '').replace(/[^a-z0-9#]/gi, '').toLowerCase(); }), got = {}, n = 0;
    var col = function (names) { for (var i = 0; i < names.length; i++) { var k = h.indexOf(names[i]); if (k >= 0) return k; } return -1; };
    var U = col(['unit#', 'unit']), S = col(['status']), R = col(['rate']), P = col(['totalprice']), A = col(['finalareasft', 'appcirculationsft']), D = [col(['disc1']), col(['disc2'])];
    if (U < 0 || S < 0 || P < 0) return 0;
    r.forEach(function (x) { var k = key(x[U] || ''); if (!k) return; n++; got[k] = { code: x[U], word: x[S] || 'Available', st: state(x[S] || ''), price: num(x[P]), rate: num(x[R]), area: num(x[A]), cat: D.map(function (i) { return x[i] || ''; }).filter(function (c) { return c && c !== '-'; }).join(', ').replace(/damview/i, 'Dam View') }; });
    if (n) { units = got; api.size = n; } return n;
  }
  function tell() { fns.forEach(function (f) { f(); }); }
  function check() {
    if (!C.csv || document.hidden) return Promise.resolve(false);
    var stop = window.AbortController ? new AbortController() : null, t = setTimeout(function () { if (stop) stop.abort(); }, 15000);
    return fetch(C.csv, { cache: 'no-store', signal: stop ? stop.signal : undefined }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); }).then(function (s) {
      clearTimeout(t); var was = api.live; api.live = true;
      if (s !== seen) { if (!read(s)) { api.live = was; throw new Error('No units in the sheet'); } seen = s; }
      api.at = new Date(); tell(); return true;
    }).catch(function () { clearTimeout(t); if (api.live) { api.live = false; tell(); } return false; });
  }
  api.get = function (floor, n) { return units[floor + '|' + n] || null; };
  api.count = function (floor) { var c = { free: 0, ask: 0, hold: 0, sold: 0, other: 0, all: 0 }; Object.keys(units).forEach(function (k) { if (!floor || k.split('|')[0] === floor) { c[units[k].st]++; c.all++; } }); return c; };
  api.each = function (f) { Object.keys(units).forEach(function (k) { var p = k.split('|'); f(p[0], +p[1], units[k]); }); };
  api.on = function (f) { fns.push(f); }; api.check = check;
  var saved = window.SOUK_STOCK; if (saved && read(saved.csv)) api.at = new Date(saved.at);
  check(); setInterval(check, Math.max(30, C.every || 60) * 1000); document.addEventListener('visibilitychange', function () { if (!document.hidden) check(); });
  return api;
})();
