// View, tiles, labels, search. World units are metres; view.k = screen pixels per metre.
(() => {
  const W = 28008, H = 17604, TILE = 512, KMAX = 18, BAKED = -2;   // zoom levels up to BAKED ship as pictures
  const PACK = {};                                                       // pre-drawn squares come in bundles, one for each part of the map
  const tileSrc = (z, i, j) => { const n = z < -2 ? `p${-z}` : `p2_${i >> 1}`; return (PACK[n] = PACK[n] || fetch(`packs/${n}.json`).then(r => r.json())).then(o => { const d = o[`${z}_${i}_${j}`]; return d && 'data:image/webp;base64,' + d; }); };
  const $ = id => document.getElementById(id), cv = $('map'), g = cv.getContext('2d');
  const FONT = '"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC","WenQuanYi Zen Hei",system-ui,sans-serif';
  const view = { x: W / 2, y: H / 2, k: .06 }; let vw = 0, vh = 0, dpr = 1, ready = false, dirty = true, anim = null, picked = null, places = [];
  const fitK = () => Math.min(vw / W, vh / H) * 1.02, minK = () => Math.min(fitK(), vw / 9000) * .9;
  const sx = x => (x - view.x) * view.k + vw / 2, sy = y => (y - view.y) * view.k + vh / 2;
  const wx = x => (x - vw / 2) / view.k + view.x, wy = y => (y - vh / 2) / view.k + view.y;
  function clamp() { view.k = Math.max(minK(), Math.min(KMAX, view.k)); const mx = Math.min(W / 2, vw / view.k / 2), my = Math.min(H / 2, vh / view.k / 2); view.x = Math.max(mx, Math.min(W - mx, view.x)); view.y = Math.max(my, Math.min(H - my, view.y)); }
  function resize() { vw = innerWidth; vh = innerHeight; dpr = Math.min(3, window.devicePixelRatio || 1); cv.width = Math.round(vw * dpr); cv.height = Math.round(vh * dpr); clamp(); dirty = true; }
  addEventListener('resize', resize);

  // ---- tiles
  const tiles = new Map(); let tick = 0;
  const maxTiles = () => Math.max(60, Math.ceil(cv.width / TILE + 2) * Math.ceil(cv.height / TILE + 2) * 3);
  const key = (z, i, j) => z + '/' + i + '/' + j;
  function get(z, i, j) { const t = tiles.get(key(z, i, j)); if (t) t.t = ++tick; return t && t.c ? t : null; }
  function make(z, i, j) {
    const K = key(z, i, j); if (tiles.has(K)) return; const t = { t: ++tick, c: null, z }; tiles.set(K, t);
    if (z <= BAKED && !window.__bake) { const im = new Image(); im.onload = () => { t.c = im; dirty = true; }; im.onerror = () => { t.c = draw(z, i, j); dirty = true; }; tileSrc(z, i, j).then(u => { if (u) im.src = u; else im.onerror(); }, () => im.onerror()); }
    else t.c = draw(z, i, j);
    if (tiles.size > maxTiles()) { const old = [...tiles].filter(e => e[1].z > -4).sort((a, b) => a[1].t - b[1].t).slice(0, tiles.size - maxTiles()); for (const [k, v] of old) { if (v.c && v.c.getContext) v.c.width = 0; tiles.delete(k); } }
  }
  function draw(z, i, j) { const c = document.createElement('canvas'); c.width = c.height = TILE; const s = TILE / 2 ** z; Paint.square(c.getContext('2d'), i * s, j * s, s, TILE); return c; }
  window.__tile = draw;
  function drawTiles() {
    const z = Math.max(-5, Math.min(5, Math.ceil(Math.log2(view.k * dpr) - .2))), s = TILE / 2 ** z, want = [];
    g.fillStyle = '#307095'; g.fillRect(0, 0, vw, vh);
    const i0 = Math.max(0, Math.floor(wx(0) / s)), i1 = Math.min(Math.ceil(W / s) - 1, Math.floor(wx(vw) / s)), j0 = Math.max(0, Math.floor(wy(0) / s)), j1 = Math.min(Math.ceil(H / s) - 1, Math.floor(wy(vh) / s));
    const snap = v => Math.round(v * dpr) / dpr;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const x = snap(sx(i * s)), y = snap(sy(j * s)), w = snap(sx((i + 1) * s)) - x, h = snap(sy((j + 1) * s)) - y, t = get(z, i, j);
      const now = performance.now(), al = !t ? 0 : window.__bake || z <= BAKED ? 1 : Math.min(1, (now - (t.born = t.born || now)) / 160 + .05);   // a new square fades in over the coarser one, so no edge shows between them
      if (al >= 1) { g.drawImage(t.c, x, y, w, h); continue; }
      if (t) dirty = true; else want.push([Math.hypot(x + w / 2 - vw / 2, y + h / 2 - vh / 2), i, j]);
      let done = false;                                     // stand-in from a level that is already drawn
      for (let u = 1; u <= 8 && z - u >= -5 && !done; u++) { const q = 2 ** u, p = get(z - u, Math.floor(i / q), Math.floor(j / q)); if (p) { const a = TILE / q; g.drawImage(p.c, (i % q) * a, (j % q) * a, a, a, x, y, w, h); done = true; } }
      if (t) { g.globalAlpha = done ? al : 1; g.drawImage(t.c, x, y, w, h); g.globalAlpha = 1; }
    }
    want.sort((a, b) => a[0] - b[0]); const t0 = performance.now();
    for (const [, i, j] of want) { make(z, i, j); if (z > BAKED && performance.now() - t0 > 24) break; }
    if (want.length) dirty = true; window.__pending = want.length;
  }

  // ---- labels
  const COL = { sea: '#e4f5f7', water: '#e9fafc', land: '#4a3d2c' };
  let taken = [], hits = [];
  const free = (a, b, c, d) => { for (const t of taken) if (a < t[2] && c > t[0] && b < t[3] && d > t[1]) return false; return true; };
  function text(s, x, y, size, o = {}) {
    g.font = `${o.w || 600} ${size}px ${FONT}`; const w = o.sp ? (g.measureText(s).width + s.length * o.sp) : g.measureText(s).width, h = size * 1.2;
    if (!o.rot) { const b = [x - w / 2 - 3, y - h / 2 - 1, x + w / 2 + 3, y + h / 2 + 1]; if (b[2] < 0 || b[0] > vw || b[3] < 0 || b[1] > vh) return false; if (!o.force && !free(...b)) return false; taken.push(b); }
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.globalAlpha = o.op || 1; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; if ('letterSpacing' in g) g.letterSpacing = (o.sp || 0) + 'px';
    if (o.halo !== null) { g.strokeStyle = o.halo || 'rgba(255,250,240,.92)'; g.lineWidth = o.hw || Math.max(3, size * .24); g.strokeText(s, 0, 0); } g.fillStyle = o.c || '#3a2f26'; g.fillText(s, 0, 0); g.restore(); return true;
  }
  const LIFT = { box: 4, moon: 2.6, ring: 5, stone: 2.5, fire: 2 };        // keep the marker off small things you want to see
  const paths = {}; for (const k in ICONS) paths[k] = new Path2D(ICONS[k][1]);
  function pin(ic, x, y, r) {
    const I = ICONS[ic] || ICONS.star; g.save(); g.translate(x, y); g.fillStyle = 'rgba(40,30,20,.28)'; g.beginPath(); g.arc(0, 1.5, r + 1, 0, 7); g.fill(); g.fillStyle = '#fffaf0'; g.beginPath(); g.arc(0, 0, r + 1, 0, 7); g.fill(); g.fillStyle = I[0]; g.beginPath(); g.arc(0, 0, r - .6, 0, 7); g.fill();
    const s = r * 1.3 / 24; g.scale(s, s); g.translate(-12, -12); g.strokeStyle = '#fff'; g.fillStyle = '#fff'; g.lineWidth = 2.1; g.lineCap = g.lineJoin = 'round'; if (I[2]) g.fill(paths[ic]); g.stroke(paths[ic] || paths.star); g.restore();
  }
  function streets() {
    const k = view.k, lim = { hw: .16, main: .85, street: 1.5, rural: 9, lane: 2.3, alley: 2.6, steps: 1.8, path: 1.6, trail: .7, ghost: 1.1 }, x0 = wx(0), y0 = wy(0), x1 = wx(vw), y1 = wy(vh), used = [];
    const rs = World.i_roads.query(x0, y0, x1, y1).filter(r => r.n && k >= (lim[r.c] || 9)); rs.push(...(k > .07 && k < 6 ? World.rv : [])); rs.sort((a, b) => b.w - a.w);
    const zeb = k > 2.4 ? World.i_pts.query(x0, y0, x1, y1).filter(p => p.n.startsWith('zeb') || p.n === 'stopline') : [], cars = k > 2.4 ? World.i_roads.query(x0, y0, x1, y1).filter(r => ['main', 'street', 'hw', 'lane', 'rural'].includes(r.c)) : [];
    const onSeg = (r, X, Y, m) => { const p = r.p; for (let e = 0; e + 3 < p.length; e += 2) { const dx = p[e + 2] - p[e], dy = p[e + 3] - p[e + 1], f = Math.max(0, Math.min(1, ((X - p[e]) * dx + (Y - p[e + 1]) * dy) / (dx * dx + dy * dy || 1))); if (Math.hypot(p[e] + f * dx - X, p[e + 1] + f * dy - Y) < m) return true; } return false; };
    const clear = (r, q) => { const X = wx(q[0]), Y = wy(q[1]), e = 8 / k; return !zeb.some(z => Math.hypot(z.x - X, z.y - Y) < r.w / 2 + 1 && Math.abs((z.x - X) * -Math.sin(z.a) + (z.y - Y) * Math.cos(z.a)) < 1.8 + e) && !cars.some(o => o !== r && o.n !== r.n && !(o.w < r.w * .8 && o.c !== 'hw') && onSeg(o, X, Y, o.w / 2 + e)); };
    for (const r of rs) {
      const size = r.c === 'main' || r.c === 'hw' ? 13 : 12, need = r.n.length * (size + 1.5) + 12, p = r.p; let acc = 0, next = Math.max(30, need * .6), n = p.length;
      for (let i = 0; i + 3 < n; i += 2) {
        const ax = sx(p[i]), ay = sy(p[i + 1]), bx = sx(p[i + 2]), by = sy(p[i + 3]), l = Math.hypot(bx - ax, by - ay);
        while (acc + l >= next) {
          const t = (next - acc) / (l || 1), x = ax + (bx - ax) * t, y = ay + (by - ay) * t; next += 40;
          if (x < 20 || y < 20 || x > vw - 20 || y > vh - 20 || used.some(u => u[2] === r.n && Math.hypot(u[0] - x, u[1] - y) < 420)) continue;
          // the street has to run straight for the length of its name
          const at = s => { let d = s, j = i, q = t * l; d += q; while (d < 0 && j >= 2) { j -= 2; d += Math.hypot(sx(p[j + 2]) - sx(p[j]), sy(p[j + 3]) - sy(p[j + 1])); } if (d < 0) return null; for (; j + 3 < n; j += 2) { const L = Math.hypot(sx(p[j + 2]) - sx(p[j]), sy(p[j + 3]) - sy(p[j + 1])); if (d <= L) { const f = d / (L || 1); return [sx(p[j]) + (sx(p[j + 2]) - sx(p[j])) * f, sy(p[j + 1]) + (sy(p[j + 3]) - sy(p[j + 1])) * f]; } d -= L; } return null; };
          const a = at(-need / 2), b = at(need / 2); if (!a || !b) continue; const D = Math.hypot(b[0] - a[0], b[1] - a[1]); if (D < need * .965) continue;
          const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2; if (Math.hypot(mx - x, my - y) > size * .35) continue;
          if (r.br && r.br.length) { const m = 2 + 7 / k; if ([a, [mx, my], b, [(a[0] + mx) / 2, (a[1] + my) / 2], [(b[0] + mx) / 2, (b[1] + my) / 2]].some(q => r.br.some(c => { const X = wx(q[0]), Y = wy(q[1]); for (let e = 0; e < c.length; e += 2) if (Math.abs(c[e] - X) < m && Math.abs(c[e + 1] - Y) < m) return true; return false; }))) continue; }      // never on a bridge
          if (k > 2.4 && r.c !== 'river' && ![a, [(a[0] * 3 + b[0]) / 4, (a[1] * 3 + b[1]) / 4], [mx, my], [(a[0] + b[0] * 3) / 4, (a[1] + b[1] * 3) / 4], b].every(q => clear(r, q))) continue;
          let rot = Math.atan2(b[1] - a[1], b[0] - a[0]); if (rot > Math.PI / 2) rot -= Math.PI; if (rot < -Math.PI / 2) rot += Math.PI;
          const hw = Math.abs(Math.cos(rot)) * need / 2 + 8, hh = Math.abs(Math.sin(rot)) * need / 2 + 8, bx0 = [x - hw, y - hh, x + hw, y + hh], thin = Math.min(hw, hh) < 22;
          const cells = []; for (let q = -need / 2 + 6; q <= need / 2 - 6; q += 14) cells.push([x + Math.cos(rot) * q - 7, y + Math.sin(rot) * q - 7, x + Math.cos(rot) * q + 7, y + Math.sin(rot) * q + 7]);
          if (!(thin ? free(...bx0) : cells.every(c => free(...c)))) continue;
          for (const c of cells) taken.push(c); used.push([x, y, r.n]);
          text(r.n, (x + mx) / 2, (y + my) / 2, size, { rot: rot || 1e-6, c: r.c === 'river' ? '#e9fafc' : r.c === 'ghost' ? '#6b4696' : '#5c4522', halo: r.c === 'river' ? '#3f86a0' : r.c === 'hw' ? 'rgba(255,232,185,.95)' : 'rgba(255,248,228,.95)', w: 500, hw: 3 });
        }
        acc += l;
      }
    }
  }
  function drawLabels() {
    taken = []; hits = []; const k = view.k, small = vw < 520;
    if (!$('list').hidden || true) { const r = $('top').getBoundingClientRect(); taken.push([r.left, r.top, r.right, r.bottom]); }
    { const r = $('info').getBoundingClientRect(); taken.push([r.left, r.top, r.right, r.bottom]); const z = document.querySelector('.zoom').getBoundingClientRect(); taken.push([z.left, z.top, z.right, z.bottom]); }
    for (const id of ['hp', 'up', 'tp', 'sec']) if (!$(id).hidden) { const r = $(id).getBoundingClientRect(); taken.push([r.left, r.top, r.right, r.bottom]); }
    Transit.under(g, view, sx, sy, vw, vh);
    Heights.over(g, sx, sy, vw, vh, text, places, hits, taken);
    const L = c => World.labels.filter(l => l.c === c);
    if (Transit.on) Transit.paint(g, view, sx, sy, vw, vh, hits, text, taken);
    if (k < .5) for (const l of L('town')) text(l.t, sx(l.x), sy(l.y - 640), small ? 19 : 24, { c: '#1f5a34', w: 700, hw: 6, force: !Transit.on });
    if (k < .5) for (const l of L('place')) text(l.t, sx(l.x), sy(l.y - (l.r || 350)) - (k > .1 ? 12 : 0), small ? 14 : k < .07 ? 16 : 19, { c: '#2b221a', w: 700, hw: 5, force: k > .035 && !Transit.on });
    const lit = [], names = [];
    if (!Transit.on) for (const p of World.pois) {
      if (p.n === '忘归谷' && k > .9) continue;
      const at = p.alone ? .075 : p.lv === 3 ? .11 : p.lv === 2 ? .5 : p.lv === 0 ? 4.2 : 1.15; if (k < at) continue; const x = sx(p.x), y = sy(p.y) - (LIFT[p.i] && k > 2.5 ? Math.min(46, k * LIFT[p.i]) + 30 : 0); if (x < -20 || y < -20 || x > vw + 20 || y > vh + 20) continue; lit.push([p, x, y, at]);
    }
    lit.sort((a, b) => b[0].lv - a[0].lv || (b[0].alone || 0) - (a[0].alone || 0));
    for (const [p, x, y, at] of lit) { const r = p.lv === 3 ? 14 : p.lv === 2 ? 11.5 : p.lv === 0 ? 7.5 : 9.5; if (!free(x - r, y - r, x + r, y + r)) continue; taken.push([x - r - 1, y - r - 1, x + r + 1, y + r + 1]); names.push([p, x, y, r]); hits.push([x, y, Math.max(22, r + 6), p]); }
    for (const [p, x, y, r] of names) pin(p.i, x, y, r);
    for (const [p, x, y, r] of names) { const s = p.lv === 3 ? 15 : p.lv === 2 ? 13.5 : 12.5; text(p.n, x, y + r + s * .72 + 3, s, { c: p.i === 'cafe' ? '#1f6a3c' : '#3a2f26' }) || text(p.n, x, y - r - s * .72 - 3, s, {}); }
    if (k > .07 && k < 1.6) for (const l of L('ham')) { if (k < .3) { g.fillStyle = '#5a4630'; g.beginPath(); g.arc(sx(l.x), sy(l.y), 3.4, 0, 7); g.fill(); g.strokeStyle = '#fffaf0'; g.lineWidth = 1.6; g.stroke(); } text(l.t, sx(l.x), sy(l.y - 95) - 10, small ? 12.5 : 13.5, { hw: 4 }); }
    if (k > .32 && k < 3) for (const l of L('isle')) if (k < 1.15 || !World.pois.some(p => p.n === l.t)) text(l.t, sx(l.x), sy(l.y), 13, { c: '#5a4630', op: .9, sp: 2, hw: 4 });
    if (!Transit.on) Transit.paint(g, view, sx, sy, vw, vh, hits, text, taken);
    if (k > (Transit.on ? 1.3 : .75)) streets();
    if (k > .8 && k < 5) for (const l of L('dist')) text(l.t, sx(l.x), sy(l.y), 17, { c: '#5a4630', op: .78, sp: 5, w: 600, hw: 4 });
    if (!Transit.on && k > .16 && k <= .75) streets();
    if (k > 1.1) for (const l of L('part')) if (k >= (l.z || 4.4) && k < 40) { const x = sx(l.x), y = sy(l.y); if (x > -60 && y > -20 && x < vw + 60 && y < vh + 20) text(l.t, x, y, 11.5, { c: '#57442f', w: 600, hw: 3 }); }
    if (k > .06 && k < 1.6) for (const l of L('water')) text(l.t, sx(l.x), sy(l.y), 13.5, { c: COL.water, halo: '#3f86a0', hw: 3, sp: 2 });
    if (k >= .3 && k < 1.1) for (const l of L('land')) text(l.t, sx(l.x), sy(l.y), 15, { c: COL.land, op: .85, sp: 3, hw: 4 });
    if (k < .3) { for (const l of L('land')) text(l.t, sx(l.x), sy(l.y), small ? 12.5 : 16, { c: COL.land, op: .85, sp: 4, hw: 4 }); for (const l of L('sea')) text(l.t, sx(l.x), sy(l.y), small ? 15 : 21, { c: COL.sea, halo: 'rgba(45,108,145,.8)', hw: 3, sp: 6 }); }
    if (k > 4.5) {                                       // door numbers
      for (const b of World.i_blds.query(wx(0), wy(0), wx(vw), wy(vh))) { if (!b.addr) continue; const d = b.door, p = b.parts[0], x = d ? d[0] + (p.x - d[0]) * .28 : p.x, y = d ? d[1] + (p.y - d[1]) * .28 : p.y; text(b.addr[1] + '', sx(x), sy(y), k > 9 ? 13 : 11.5, { c: '#4a3a2a', w: 600, hw: 3 }); }
    }
    Valley.labels(text, sx, sy, k, vw, vh); Highway.labels(text, sx, sy, k, vw, vh);
    if (picked) { const x = sx(picked.x), y = sy(picked.y); g.strokeStyle = '#fff'; g.lineWidth = 5; g.beginPath(); g.arc(x, y, 19, 0, 7); g.stroke(); g.strokeStyle = '#1f7a43'; g.lineWidth = 2.5; g.beginPath(); g.arc(x, y, 19, 0, 7); g.stroke(); }
  }
  function foot() {
    const opts = [2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000]; let m = opts[0]; for (const o of opts) if (o * view.k <= 110) m = o; $('bar').style.width = Math.max(18, m * view.k) + 'px'; $('barT').textContent = m >= 1000 ? m / 1000 + ' 公里' : m + ' 米';
    let best = null; if (view.k > .3) for (const p of places) { const d = Math.hypot(p.x - view.x, p.y - view.y); if (d < p.R && (!best || d / p.R < best[0])) best = [d / p.R, p.t]; } $('where').textContent = best ? best[1] : ''; $('face').hidden = !(view.k > 1.1 && Math.abs(view.x - Valley.X) < 300 && Math.abs(view.y - Valley.Y) < 230 && !Heights.on && !Under.on && !Transit.on);
  }
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function frame(now) {
    if (ready && anim) { const t = Math.min(1, (now - anim.t0) / anim.d), e = t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2; anim.f(e); if (t === 1) anim = null; clamp(); dirty = true; }
    if (ready && dirty) { dirty = false; g.setTransform(dpr, 0, 0, dpr, 0, 0); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; drawTiles(); const st = !Heights.on && !Under.on && !Transit.on && Valley.storm(g, view.k, sx, sy, vw, vh, still ? 0 : now); Heights.under(g, view, vw, vh); Under.under(g, view, vw, vh); drawLabels(); foot(); if (st && !still) setTimeout(() => { dirty = true; }, 60); }
    requestAnimationFrame(frame);
  }

  // ---- moving
  function fly(x, y, k) {
    k = Math.max(minK(), Math.min(KMAX, k)); const a = { ...view }, dist = Math.hypot(x - a.x, y - a.y), dip = Math.max(0, Math.log2(dist * Math.min(a.k, k) / Math.max(vw, 400))) * .85, l0 = Math.log2(a.k), l1 = Math.log2(k);
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { Object.assign(view, { x, y, k }); clamp(); dirty = true; return; }
    anim = { t0: performance.now(), d: 500 + Math.min(1300, dip * 260 + Math.abs(l1 - l0) * 90), f: e => { view.x = a.x + (x - a.x) * e; view.y = a.y + (y - a.y) * e; view.k = 2 ** (l0 + (l1 - l0) * e - dip * 4 * e * (1 - e)); } };
  }
  function zoomAt(px, py, f) { const x = wx(px), y = wy(py); view.k = Math.max(minK(), Math.min(KMAX, view.k * f)); view.x = x - (px - vw / 2) / view.k; view.y = y - (py - vh / 2) / view.k; clamp(); dirty = true; }
  function zoomSmooth(px, py, f) { const x = wx(px), y = wy(py), k0 = view.k, k1 = Math.max(minK(), Math.min(KMAX, k0 * f)); anim = { t0: performance.now(), d: 220, f: e => { view.k = k0 * (k1 / k0) ** e; view.x = x - (px - vw / 2) / view.k; view.y = y - (py - vh / 2) / view.k; } }; }
  const ptr = new Map(); let moved = 0, pinch = null, vel = [0, 0], lastT = 0;
  cv.addEventListener('pointerdown', e => { cv.setPointerCapture(e.pointerId); ptr.set(e.pointerId, [e.clientX, e.clientY]); anim = null; moved = ptr.size > 1 ? 99 : 0; pinch = null; vel = [0, 0]; cv.classList.add('drag'); $('list').hidden = true; $('menu').setAttribute('aria-expanded', 'false'); });
  cv.addEventListener('pointermove', e => {
    const p = ptr.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; p[0] = e.clientX; p[1] = e.clientY;
    if (ptr.size === 1) { moved += Math.abs(dx) + Math.abs(dy); view.x -= dx / view.k; view.y -= dy / view.k; const n = performance.now(), dt = Math.max(1, n - lastT); lastT = n; vel = [vel[0] * .6 + dx / dt * .4, vel[1] * .6 + dy / dt * .4]; clamp(); dirty = true; }
    else { const [a, b] = [...ptr.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2; if (pinch) { view.x -= (mx - pinch[1]) / view.k; view.y -= (my - pinch[2]) / view.k; zoomAt(mx, my, d / pinch[0]); } pinch = [d, mx, my]; moved = 99; }
  });
  const up = e => {
    if (!ptr.delete(e.pointerId)) return; pinch = null; if (ptr.size) return; cv.classList.remove('drag');
    if (e.type === 'pointerup' && moved < 7) tap(e.clientX, e.clientY);
    else if (performance.now() - lastT < 60 && Math.hypot(...vel) > .25 && moved < 1e9) { const [a, b] = vel, x = view.x, y = view.y, k = view.k; anim = { t0: performance.now(), d: 450, f: t => { const q = 1 - (1 - t) ** 2; view.x = x - a * 170 * q / k; view.y = y - b * 170 * q / k; } }; }
  };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  cv.addEventListener('wheel', e => { e.preventDefault(); anim = null; zoomAt(e.clientX, e.clientY, Math.exp(-Math.max(-120, Math.min(120, e.deltaMode ? e.deltaY * 30 : e.deltaY)) * (e.ctrlKey ? .01 : .0028))); }, { passive: false });
  cv.addEventListener('dblclick', e => zoomSmooth(e.clientX, e.clientY, 2.4));
  cv.addEventListener('keydown', e => { const s = 90 / view.k, m = { ArrowLeft: [-s, 0], ArrowRight: [s, 0], ArrowUp: [0, -s], ArrowDown: [0, s] }[e.key]; if (m) { view.x += m[0]; view.y += m[1]; clamp(); dirty = true; e.preventDefault(); } else if (e.key === '+' || e.key === '=') zoomSmooth(vw / 2, vh / 2, 1.8); else if (e.key === '-') zoomSmooth(vw / 2, vh / 2, 1 / 1.8); });
  $('zin').onclick = () => zoomSmooth(vw / 2, vh / 2, 2); $('zout').onclick = () => zoomSmooth(vw / 2, vh / 2, .5); $('zall').onclick = () => fly(W / 2, H / 2, fitK());

  // ---- what did they tap?
  const KIND = { house: '住家', chalet: '木屋', cabin: '木屋', machiya: '木造长屋', stone: '石砖楼', adobe: '土砖屋', hut: '岛上小屋', cloud: '云端住家', tree_house: '树屋', barn: '谷仓', shed: '小棚', silo: '粮仓', ware: '仓库', station: '车站', tower: '塔楼', chapel: '教堂', temple: '寺院', kiln: '窑', lighthouse: '灯塔', market: '市场', shop: '店铺', flats: '公寓楼', public: '公共建筑', school: '学校', hospital: '医院', greenhouse: '温室', canopy: '站台雨棚', footbridge: '人行天桥', freight: '货运棚', ruin: '旧墙' };
  function inside(b, x, y) { return b.parts.some(p => { const c = Math.cos(p.a), s = Math.sin(p.a), u = (x - p.x) * c + (y - p.y) * s, v = -(x - p.x) * s + (y - p.y) * c; return Math.abs(u) <= p.w / 2 && Math.abs(v) <= p.d / 2; }); }
  function near(x, y) { let b = null; for (const p of places) { const d = Math.hypot(p.x - x, p.y - y); if (d < p.R * 1.15 && (!b || d < b[0])) b = [d, p.t]; } return b ? b[1] : ''; }
  /** the hidden valley has five faces: how much of the truth it shows */
  function face() { const b = $('face'); Valley.STEP.forEach((t, i) => { const q = document.createElement('button'); q.type = 'button'; q.textContent = i; q.setAttribute('aria-label', t); q.onclick = () => { Valley.stage = i; faceSet(); tiles.clear(); dirty = true; }; b.append(q); }); const s = document.createElement('span'); b.append(s); faceSet(); }
  function faceSet() { const b = $('face'); b.querySelectorAll('button').forEach((q, i) => q.setAttribute('aria-pressed', i === Valley.stage)); b.lastChild.textContent = Valley.STEP[Valley.stage]; }
  function card(t, lines, x, y) { const c = $('card'); c.replaceChildren(); const b = document.createElement('b'); b.textContent = t; c.append(b); for (const l of lines) if (l) { const s = document.createElement('span'); s.textContent = l; c.append(s); } const q = document.createElement('button'); q.type = 'button'; q.textContent = '×'; q.setAttribute('aria-label', '关闭'); q.onclick = () => { c.hidden = true; picked = null; dirty = true; }; c.append(q); c.hidden = false; picked = { x, y }; dirty = true; }
  const bCard = b => { const a = b.addr ? `${b.addr[0]} ${b.addr[1]} 号` : ''; card(b.name || a || KIND[b.kind] || '房子', [near(b.x, b.y), b.name ? a : '', b.use || (b.name || a ? KIND[b.kind] || '' : ''), b.who ? '住户：' + b.who.join('、') : ''], b.x, b.y); };
  const pCard = p => { const b = World.i_blds.query(p.x - 1, p.y - 1, p.x + 1, p.y + 1).find(b => b.addr && inside(b, p.x, p.y)); card(p.n, [near(p.x, p.y), p.d, b && b.who ? '住户：' + b.who.join('、') : ''], p.x, p.y); const i = Transit.find(p.n); if (i !== undefined) more(i); };
  const more = i => { const q = document.createElement('p'), a = document.createElement('a'); a.href = '#'; a.textContent = '看班次和换乘'; a.onclick = e => { e.preventDefault(); Transit.stopAt(i); }; q.append(a); $('card').append(Transit.stopChips(i), q); };
  const sCard = h => { card(Transit.nodes()[h.stop][0], [Transit.brief(h.stop)[0].split(' · ')[0]], h.x, h.y); more(h.stop); };
  function tap(px, py) {
    let b = null; for (const h of hits) { const d = Math.hypot(h[0] - px, h[1] - py); if (d < h[2] && (!b || d < b[0])) b = [d, h[3]]; } if (Heights.on && Heights.tap(wx(px), wy(py), view.k, b && b[1])) return; if (Under.on && Under.tap(wx(px), wy(py), view.k, b && b[1])) return; if (Transit.on && Transit.tapLine(px, py, b && b[1])) return; if (b) return b[1].stop !== undefined ? sCard(b[1]) : pCard(b[1]);
    { const v = Highway.tap(wx(px), wy(py), view.k); if (v) return card(v.n, v.l, v.x, v.y); }
    { const v = Valley.tap(wx(px), wy(py), view.k); if (v) { card(v.n, v.l, v.x, v.y); if (v.pic) { const c = v.pic(); c.setAttribute('role', 'img'); c.setAttribute('aria-label', '从正面看的万名碑，刻满看不懂的名字'); $('card').insertBefore(c, $('card').lastChild); } return; } }
    if (view.k > 2.4) { const t = thingAt(wx(px), wy(py)); if (t) return card(t.t[0], [near(t.p.x, t.p.y), t.t[1]], t.p.x, t.p.y); }
    if (view.k > .9) { const x = wx(px), y = wy(py), f = World.i_blds.query(x - 1, y - 1, x + 1, y + 1).find(b => inside(b, x, y)); if (f) return bCard(f); }
    if (view.k < 3) { let b = null; const m = 8 / view.k, X_ = wx(px), Y_ = wy(py), R_ = []; for (const s of World.sea) { if (X_ < s.b[0] - m || X_ > s.b[2] + m || Y_ < s.b[1] - m || Y_ > s.b[3] + m) continue; for (let i = 0; i + 3 < s.p.length; i += 2) { const dx = s.p[i + 2] - s.p[i], dy = s.p[i + 3] - s.p[i + 1], f = Math.max(0, Math.min(1, ((X_ - s.p[i]) * dx + (Y_ - s.p[i + 1]) * dy) / (dx * dx + dy * dy || 1))); if (Math.hypot(s.p[i] + dx * f - X_, s.p[i + 1] + dy * f - Y_) < m) { R_.push(s); break; } } } if (R_.length === 1) { b = R_[0]; return card(b.n, b.k === 'cargo' ? ['货船走的航线（黑色虚线）', ...b.t] : ['渡轮走的航线（白色点线）', '按左上角的「交通」，点这条线看班次'], X_, Y_); } if (R_.length) return card('航线', R_.map(s => s.n + (s.k === 'cargo' ? '（货船）' + s.t[0] : '（渡轮）')), X_, Y_); }
    const land = landAt(wx(px), wy(py)); if (land) return card(land[0], [near(wx(px), wy(py)), land[1]], wx(px), wy(py));
    $('card').hidden = true; picked = null; dirty = true;
  }
  /** the small thing under the finger: a bench, a sign, a car. A finger is about 10 px wide, so tiny things get a little room */
  function thingAt(x, y) {
    let b = null; const m = 7 / view.k; for (const p of World.i_pts.query(x - 1, y - 1, x + 1, y + 1)) { const t = THINGS[p.n]; if (!t) continue; const c = Math.cos(p.a), s = Math.sin(p.a), u = Math.abs((x - p.x) * c + (y - p.y) * s), v = Math.abs(-(x - p.x) * s + (y - p.y) * c), w = t[2] * p.s / 2, h = t[3] * p.s / 2; if (u > w + m || v > h + m) continue; const d = Math.hypot(Math.max(0, u - w), Math.max(0, v - h)) * 50 + w * h; if (!b || d < b.d) b = { d, p, t }; } return b;
  }
  /** a field, or a stretch of named country, under the finger */
  function landAt(x, y) {
    if (view.k > .22) { let f = null; for (const a of World.i_areas.query(x, y, x, y)) if (a.t && a.ps.some(q => { let c = false; const p = q.r[0]; for (let i = 0, j = p.length - 2; i < p.length; j = i, i += 2) if ((p[i + 1] > y) !== (p[j + 1] > y) && x < (p[j] - p[i]) * (y - p[i + 1]) / (p[j + 1] - p[i + 1]) + p[i]) c = !c; return c; })) f = a; if (f) return World.crops[f.t - 1]; }
    if (view.k < .1) return null; let b = null; for (const z of World.zones) { const d = Math.hypot((x - z.x) / z.rx, (y - z.y) / z.ry); if (d < .92 && (!b || d < b[0])) b = [d, z]; } return b ? [b[1].n, b[1].d] : null;
  }

  // ---- search and place list
  let index = [];
  function buildIndex() {
    for (const p of places) index.push({ t: p.t, s: p.big ? '地方' : '村落', go: () => fly(p.x, p.y, Math.min(vw, vh * 1.25) / (p.R * 1.75)) });
    for (const p of World.pois) index.push({ t: p.n, hub: p.hub, k: p.hub ? '垃圾总收集站 焚烧间' : p.n === '余温澡堂' ? '垃圾 热水' : '', s: p.hub ? (p.n[0] === '眠' ? '眠风的垃圾都送到这里' : '初晴的垃圾都送到这里') : near(p.x, p.y), go: () => { fly(p.x, p.y, 3.2); pCard(p); } });
    const seen = new Set(); for (const r of World.roads) if (r.n && r.c !== 'ghost' && !seen.has(r.n + near(r.p[0], r.p[1]))) { seen.add(r.n + near(r.p[0], r.p[1])); const m = (r.p.length >> 2) * 2; index.push({ t: r.n, s: r.c === 'hw' ? '公路' : near(r.p[m], r.p[m + 1]), go: () => fly(r.p[m], r.p[m + 1], r.c === 'hw' ? .25 : 2.4) }); }
    for (const b of World.blds) if (b.who) for (const w of b.who) index.push({ t: w.split(' ')[0], s: b.addr ? `住在${b.addr[0]} ${b.addr[1]} 号` : '住在' + near(b.x, b.y), go: () => { fly(b.x, b.y, 6); bCard(b); } });
  }
  function show(items, heads) { const l = $('list'); l.replaceChildren(); let h = ''; for (const it of items) { if (heads && it.h !== h) { h = it.h; const e = document.createElement('h2'); e.textContent = h; l.append(e); } const b = document.createElement('button'); b.type = 'button'; b.textContent = it.t; if (it.s && !heads) { const s = document.createElement('small'); s.textContent = it.s; b.append(s); } b.onclick = () => { l.hidden = true; $('menu').setAttribute('aria-expanded', 'false'); $('q').blur(); it.go(); }; l.append(b); } if (!items.length) { const p = document.createElement('p'); p.textContent = '没有找到。可以试试地名、街名、店名或人物的名字。'; l.append(p); } l.hidden = false; dirty = true; }
  $('menu').onclick = () => { const l = $('list'); $('card').hidden = true; picked = null; if (!l.hidden) { l.hidden = true; $('menu').setAttribute('aria-expanded', 'false'); dirty = true; return; } $('menu').setAttribute('aria-expanded', 'true'); show(places.map((p, i) => ({ ...index[i], h: p.big ? '小镇和大地方' : '村落' })), true); };
  $('q').oninput = () => { const v = $('q').value.trim(); $('card').hidden = true; picked = null; if (!v) { $('list').hidden = true; dirty = true; return; } show(index.filter(i => i.t.includes(v) || i.k && i.k.includes(v)).sort((a, b) => (b.hub || 0) - (a.hub || 0) || a.t.length - b.t.length).slice(0, 30)); };
  $('q').onkeydown = e => { if (e.key === 'Enter') $('list').querySelector('button')?.click(); if (e.key === 'Escape') { $('list').hidden = true; dirty = true; } };

  // ---- start
  const img = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error(src)); i.src = src; });
  Promise.all([fetch('world.json').then(r => r.json()), fetch('net.json').then(r => r.json()), img('height.png'), img('veg.png'), img('land.jpg'), img('sea.jpg'), img('valley.webp'), img('valley_dusk.webp'), img('valley_light.webp')]).then(([J, net, h, v, l, s, vf, vd, vl]) => {
    Valley.init(vf, vd, vl); face();
    { const c = Ground.init(h, v); Ground.fill(J.cany && J.cany.fl); Wild.init(c.cls, c.VW, c.VH); } Paint.setImages(l, s); World.load(J); BigTree.init(World.bt); Highway.init(J.hwy); Marks.init(J.marks);
    for (const p of World.pois) if (p.i === 'bin') { p.lv = 0; p.set = 1; }
    for (const p of World.pois) p.alone = !p.set && !World.labels.some(l => l.c === 'ham' && Math.hypot(l.x - p.x, l.y - p.y) < 260) && !World.pois.some(q => q !== p && Math.abs(q.x - p.x) < 420 && Math.abs(q.y - p.y) < 420) ? 1 : 0;
    places = World.labels.filter(l => l.c === 'town' || l.c === 'place' || l.c === 'ham').map(l => ({ t: l.t, x: l.x, y: l.y, big: l.c !== 'ham', R: l.c === 'town' ? 900 : l.c === 'place' ? (l.r2 || 450) : 210 })).sort((a, b) => b.big - a.big);
    Heights.init(h, { view, card, inside, near, fly, redraw: () => { dirty = true; } });
    Under.init({ card, inside, redraw: () => { dirty = true; } });
    const ti = places.findIndex(p => p.t === '小叶镇'); places.unshift(...places.splice(ti, 1)); buildIndex();
    Transit.init(net, { fly, k: () => view.k, card: (t, l) => { card(t, l, 0, 0); picked = null; }, stop: i => { const n = Transit.nodes()[i]; sCard({ stop: i, x: n[1], y: n[2] }); }, redraw: () => { dirty = true; }, fit: (x0, y0, x1, y1) => { const w = Math.max(300, x1 - x0), q = Math.max(300, y1 - y0), top = 130, k = Math.min(vw / w, (vh - top - 90) / q) * .84; fly((x0 + x1) / 2, (y0 + y1) / 2 - 20 / k, Math.min(3, k)); }, places: () => [...places.map(p => ({ n: p.t, x: p.x, y: p.y })), ...World.pois.map(p => ({ n: p.n, x: p.x, y: p.y }))] }); $('trClear').onclick = Transit.clear;
    Transit.nodes().forEach((n, i) => { if (!World.pois.some(p => p.n === n[0])) index.push({ t: n[0], s: '站', go: () => { fly(n[1], n[2], 2.6); sCard({ stop: i, x: n[1], y: n[2] }); } }); });
    resize(); view.k = vw / vh < 1 ? vh / H * .8 : fitK(); const m = /at=([\d.]+),([\d.]+),([\d.]+)/.exec(location.hash + location.search); if (m) { view.x = +m[1]; view.y = +m[2]; view.k = +m[3]; } clamp();
    for (let i = 0; i < 2; i++) make(-5, i, 0);
    $('load').hidden = true; ready = true; dirty = true; window.__view = (x, y, k) => { anim = null; Object.assign(view, { x, y, k }); clamp(); dirty = true; };
  }).catch(e => { $('load').firstElementChild.textContent = '地图没有打开成功，请刷新再试一次。'; console.error(e); });
  resize(); requestAnimationFrame(frame);
})();
