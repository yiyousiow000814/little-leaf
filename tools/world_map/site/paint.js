// Paints one square of the map at any scale. k = canvas pixels per metre; more is drawn as k grows.
  const FLAT = /^(cpad|cway|drop[kw]$|kbay|lbay|cbay|treepit)/;
const Paint = (() => {
  let landImg, seaImg; const LW = 28008, LH = 17604;
  const setImages = (l, s) => { landImg = l; seaImg = s; };
  const hex = Sprites.shadeHex;
  let g, k, X0, Y0, PX = 512;
  const tx = x => (x - X0) * k, ty = y => (y - Y0) * k;
  function poly(p, close) { g.moveTo(tx(p[0]), ty(p[1])); for (let i = 2; i < p.length; i += 2) g.lineTo(tx(p[i]), ty(p[i + 1])); if (close) g.closePath(); }
  /** natural outlines: curve through edge midpoints, so coasts and contours stay round at any zoom */
  function soft(p, close) {
    const n = p.length / 2; if (n < 4) return poly(p, close);
    const mx = i => (p[i * 2] + p[((i + 1) % n) * 2]) / 2, my = i => (p[i * 2 + 1] + p[((i + 1) % n) * 2 + 1]) / 2;
    if (close) { g.moveTo(tx(mx(0)), ty(my(0))); for (let i = 1; i <= n; i++) { const j = i % n; g.quadraticCurveTo(tx(p[j * 2]), ty(p[j * 2 + 1]), tx(mx(j)), ty(my(j))); } g.closePath(); }
    else { g.moveTo(tx(p[0]), ty(p[1])); for (let i = 1; i < n - 1; i++) g.quadraticCurveTo(tx(p[i * 2]), ty(p[i * 2 + 1]), tx(mx(i)), ty(my(i))); g.lineTo(tx(p[n * 2 - 2]), ty(p[n * 2 - 1])); }
  }
  const rings = (ps, s) => { for (const q of ps) for (const r of q.r) s ? soft(r, true) : poly(r, true); };
  function stroke(col, w, dash, cap) { g.strokeStyle = col; g.lineWidth = w; g.setLineDash(dash || []); g.lineCap = cap || 'round'; g.lineJoin = 'round'; g.stroke(); if (dash) g.setLineDash([]); }
  /** colour that thins out from m[0..1] to m[2..3]: river water running into the sea */
  function fade(m, c, a) { const l = g.createLinearGradient(tx(m[0]), ty(m[1]), tx(m[2]), ty(m[3])); for (let i = 0; i <= 8; i++) { const t = i / 8; l.addColorStop(t, `rgba(${c},${(a * (1 - t * t * (3 - 2 * t))).toFixed(3)})`); } return l; }
  /** the same as a plume: rounded fronts that weaken to the sides as well */
  function plume(m, c) { const dx = m[2] - m[0], dy = m[3] - m[1], D = Math.hypot(dx, dy) * k, x = tx(m[0] - dx * .3), y = ty(m[1] - dy * .3), l = g.createRadialGradient(x, y, D * .4, x, y, D * 1.3); for (let i = 0; i <= 10; i++) { const t = i / 10; l.addColorStop(t, `rgba(${c},${(1 - t * t * (3 - 2 * t)).toFixed(3)})`); } return l; }
  const path = (p, s) => { g.beginPath(); s ? soft(p, false) : poly(p, false); };
  const AREA = { grass_p: '#b7c795', stall_a: '#c3c3b9', stall_b: '#cdb196', stall_g: '#b3bf97', stall_k: '#d6c9ac', stall_s: '#c9c4b6', sandp: '#c9bea5', shellway: '#e6d2a6', sunk: '#a99f8c', testtrack: '#8f8f8d', testskid: '#a9b9bf', knoll9: '#c2a873', site: '#d3bd97', pit: '#8a6f52', slab: '#c9c5ba', repair: '#6f6a66', clar: '#7fb4c4', clar2: '#8fae9a', filterbed: '#d9c89a', glasspan: '#bfe0e4', solarfield: '#ddc692', walk: '#ddd0ba', dumpyard: '#b9a78c', dumpfill: '#8a7d6c', capped: '#a7a977', leachpond: '#75683f', leachpond2: '#7c9568', container: '#a9a59c', snowpad: '#eef3f6', parking: '#aeaba5', gravelc: '#e6dfce', raked: '#efeadd', moat: '#6fae9f', canalw: '#6fb3bf', scramble: '#b9b3a8', turfgrass: '#a9cf7c', tarmac: '#cfcac0', ropeyard: '#e0d6be',  damgrass: '#a5bd78', chute: '#d5d0c2', gravelbar: '#cbc4b0', heathturf: '#b3b888', mown: '#cfe79f', ferny: '#a9c787', leafbed: '#c9713f', reedbed: '#c9bd78', reedcut: '#d8c98f', flw_r: '#c9695a', flw_b: '#7f9cc4', flw_y: '#e0c65a', flw_w: '#e8ead2', flw_p: '#a98bbd', bund: '#cdbf95', brine0: '#7fb9bd', brine1: '#9bcac6', brine2: '#bbd6c6', brine3: '#dccfb6', pink1: '#e9c0b6', pink2: '#dda5a7', drypan: '#f5f4ef', saltflat: '#f1f0ea', saltrim: '#e4d9bb', quay: '#c6bfb0', riprap: '#a39c8f', turf: '#86bf6a', run: '#c8674a', pool: '#7cc6dc', sandcourt: '#efdca8', park: '#a5cf87', garden: '#b4d394', jgarden: '#c3cfa0', yard: '#ddd0b2', court: '#ddd6c6', court_d: '#ead9b2', terrace: '#d9ddea', snowlot: '#eaf0f3', sandlot: '#e6d6a4', plaza: '#eadfc8', plaza_d: '#f0dfb6', platform: '#d6d0c4', pier: '#c29a68', deck: '#cda877', mole: '#bdb7a9', step: '#e9e0cb', beach: '#f1dfae', ice: '#cfe9f3', piste: '#fbfdfe', pasture: '#b5d283', meadow: '#b7d487', glade: '#a9c983', track: '#c8674a', cemetery: '#a9bd94', camp: '#cdbf8a', dam: '#cfcabd', quarry: '#b9a383', quarry2: '#a08a6c', hotspring: '#8fd3cf', saltpan: '#e6eef0', cloud: 'rgba(255,255,255,.62)',
    urban: '#dccfae', wheat: '#e6d083', veg: '#acc870', green: '#bfd284', orch: '#b5cf88', flower: '#dcc7dc', paddy: '#93bfa0', paddyw: '#9cc7cf', paddyg: '#8fbf6a', glowpool: '#4fb0b4', fern: '#8fb56c', herb: '#a7c07c', mossbed: '#7fa35c', schoolyard: '#e3cfa6', lawn: '#a9d189', asphalt: '#b9b6b0', vegbed: '#7a5a3f', bean: '#bcae80', palmgrove: '#cfd694', tea: '#7fae5c', farm: '#c6cb8e', fallow: '#c9ae84', oasis: '#d9cf95', date1: '#b9c97c', date2: '#c3cf86', date3: '#d3cb86', terr1: '#b1cb80', terr2: '#cdd08a', terr3: '#a6c992', spot: '#e0c796', vine: '#c8cd8a', teab: '#b7bb7c', shoal: '#c5ebe0', sandbar: '#f3e3b8', shingle: '#c4c2b6', saltcrust: '#eef1ef', copra: '#ecd9b4', nursery: '#b99e74', moss: '#6f9a4c', dye1: '#4e6fb0', dye2: '#cf5f58', dye3: '#e2b34a', dye4: '#5fa08a', water: '#72bcce', gravel: '#cfc7b4', glacier: '#dcebf2', floe: '#eef6f9', snowbridge: '#f7fafb' };
  const ROWS = { wheat: ['#c9ac57', 5, .9], veg: ['#7fa045', 4.2, 1.5], green: ['#9cb85d', 6, .8], flower: ['#b985bd', 4, 1.6], vegbed: ['#7fa045', 1.5, .8], bean: ['#7d9f55', 2.4, 1.25], vine: ['#6d8f43', 4.5, 1.5], orch: ['T1', 9, 3.1], palmgrove: ['T5', 11, 4], fallow: ['#a98c62', 3.4, 1.1], date1: ['#8fae55', 3.4, 1.3], date2: ['#a9b45e', 2.6, .9], date3: ['#c2a552', 3, .9], nursery: ['#6f9a50', 2.2, .9], copra: ['#fffaf0', 1.3, .7], saltpan: ['#c3d3d8', 10, .6] };
  function clipArea(a) { g.save(); g.beginPath(); rings(a.ps); g.clip(); }
  function rows(a, x1, y1) {
    const R = ROWS[a.k]; if (!R) return; const step = R[1], tree = R[0][0] === 'T'; const date = a.k.startsWith('date'), thin = step * k < (tree ? 5 : 3.2); if (thin && !(date && k > .35)) return;
    const c = Math.cos(a.a || 0), s = Math.sin(a.a || 0), cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2, r = Math.hypot(a.b[2] - a.b[0], a.b[3] - a.b[1]) / 2;
    clipArea(a);
    // window of the field that is on this square
    const q = (x, y) => [(x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c], cs = [q(X0, Y0), q(x1, Y0), q(X0, y1), q(x1, y1)];
    const u0 = Math.max(-r, Math.min(...cs.map(v => v[0])) - 9), u1 = Math.min(r, Math.max(...cs.map(v => v[0])) + 9), v0 = Math.max(-r, Math.min(...cs.map(v => v[1])) - 9), v1 = Math.min(r, Math.max(...cs.map(v => v[1])) + 9);
    if (tree) {
      const t = +R[0][1];
      for (let v = Math.ceil(v0 / step) * step; v <= v1; v += step) for (let u = Math.ceil(u0 / step) * step; u <= u1; u += step) { const h = Ground.hash(Math.round(u), Math.round(v), 5); const sp = Sprites.tree(t, R[2] * (.85 + .25 * h) * k, h * 9 | 0); g.drawImage(sp.c, tx(cx + u * c - v * s) - sp.h, ty(cy + u * s + v * c) - sp.h); }
    } else if (!thin) {
      g.beginPath(); for (let v = Math.ceil(v0 / step) * step; v <= v1; v += step) { g.moveTo(tx(cx + u0 * c - v * s), ty(cy + u0 * s + v * c)); g.lineTo(tx(cx + u1 * c - v * s), ty(cy + u1 * s + v * c)); } stroke(R[0], Math.max(.6, R[2] * k), null, 'butt');
      if (k > 3 && a.k !== 'saltpan' && 1) {   // single plants
        const p = a.k === 'wheat' ? 1.1 : 1.8; g.fillStyle = a.k === 'flower' ? '#e9a8cf' : a.k === 'wheat' ? '#f2e2a4' : '#c3dc8c';
        for (let v = Math.ceil(v0 / step) * step; v <= v1; v += step) for (let u = Math.ceil(u0 / p) * p; u <= u1; u += p) { const h = Ground.hash(u * 10 | 0, v * 10 | 0, 6); g.beginPath(); g.arc(tx(cx + u * c - v * s), ty(cy + u * s + v * c), k * (.22 + .22 * h), 0, 7); g.fill(); }
      }
    }
    if (date && k > .35) { const S = 9.5; for (let v = Math.ceil(v0 / S) * S; v <= v1; v += S) for (let u = Math.ceil(u0 / S) * S; u <= u1; u += S) { const h = Ground.hash(Math.round(u), Math.round(v), 5), sp = Sprites.tree(h > .86 ? 1 : 5, (h > .86 ? 2.6 : 3.5) * (.85 + .3 * h) * k, h * 9 | 0); g.drawImage(sp.c, tx(cx + u * c - v * s) - sp.h, ty(cy + u * s + v * c) - sp.h); } }
    g.restore();
  }
  /** a kitchen garden plot: a plank round it, dark earth, and every two or three rows another vegetable */
  const CROP = [['#8cbf62', '#d3e8a4', 1.15, .5], ['#a9505c', '#7fb053', .95, .4], ['#5fa347', '#8ccb68', .6, .32], ['#4b8a40', '#d9412f', 1.25, .48], ['#6b9d46', '#ef9330', 1.9, .72], ['#a5cfae', '#e2f0dc', .55, .2], ['#7a5a2e', '#f3c63a', 1.3, .46], ['#7f9f8a', '#c9dccb', 1.2, .5]];
  function beds(a, x1, y1) {
    const H = Ground.hash, c = Math.cos(a.a || 0), s = Math.sin(a.a || 0), cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2, r = Math.hypot(a.b[2] - a.b[0], a.b[3] - a.b[1]) / 2, S = 1.5, id = Math.round(cx) * 7 + Math.round(cy) * 13;
    if (k * S < 3) return; clipArea(a); g.fillStyle = AREA.vegbed; g.fillRect(tx(a.b[0]), ty(a.b[1]), (a.b[2] - a.b[0]) * k, (a.b[3] - a.b[1]) * k); const X = (u, v) => tx(cx + u * c - v * s), Y = (u, v) => ty(cy + u * s + v * c), n = Math.ceil(r / S);
    for (let i = -n; i <= n; i++) {
      const v = i * S, h = H(id, Math.floor((i + 60) / (2 + id % 2)), 3), t = Math.floor(h * 8) % 8, C = CROP[t], bare = H(id, i, 9) > .93;
      g.beginPath(); g.moveTo(X(-r, v + S * .46), Y(-r, v + S * .46)); g.lineTo(X(r, v + S * .46), Y(r, v + S * .46)); stroke('rgba(52,34,22,.38)', Math.max(.5, k * .3), null, 'butt');
      if (bare) continue;
      if (k < 3.6) { g.beginPath(); g.moveTo(X(-r, v), Y(-r, v)); g.lineTo(X(r, v), Y(r, v)); stroke(t === 1 || t === 6 ? C[t === 6 ? 1 : 0] : C[0], Math.max(.8, k * C[3] * 1.7), null, 'butt'); continue; }
      for (let u = -r + H(i, id, 2) * .5; u < r; u += C[2]) {
        const q = H(u * 10 | 0, id + i, 4), px = X(u, v + (q - .5) * .16), py = Y(u, v + (q - .5) * .16), R = k * C[3] * (.82 + .32 * q); if (px < -20 || py < -20 || px > g.canvas.width + 20 || py > g.canvas.height + 20) continue;
        g.fillStyle = 'rgba(30,22,24,.28)'; g.beginPath(); g.arc(px + k * .12, py + k * .14, R, 0, 7); g.fill(); g.fillStyle = C[0]; g.beginPath(); g.arc(px, py, R, 0, 7); g.fill();
        g.fillStyle = C[1]; if (t === 3) { for (let j = 0; j < 3; j++) { const w = q * 6 + j * 2.1; g.beginPath(); g.arc(px + Math.cos(w) * R * .55, py + Math.sin(w) * R * .55, k * .13, 0, 7); g.fill(); } } else if (t === 4) { if (q > .45) { g.beginPath(); g.arc(px + R * .3, py + R * .2, k * .34, 0, 7); g.fill(); } } else if (t === 6) { g.beginPath(); g.arc(px, py, R, 0, 7); g.fill(); g.fillStyle = C[0]; g.beginPath(); g.arc(px, py, R * .42, 0, 7); g.fill(); } else { g.beginPath(); g.arc(px, py, R * .5, 0, 7); g.fill(); }
      }
    }
    g.restore();
  }
  function pave(a, x1, y1) {                       // paving, planks, tiles
    const wood = a.k === 'pier' || a.k === 'deck', st = wood ? .9 : a.k === 'platform' ? 2 : 2.4; if (k * st < 5) return;
    clipArea(a); const c = Math.cos(a.a || (wood ? .3 : 0)), s = Math.sin(a.a || (wood ? .3 : 0)), cx = a.b[0], cy = a.b[1], r = Math.hypot(a.b[2] - a.b[0], a.b[3] - a.b[1]);
    g.beginPath(); for (let v = -r; v < r; v += st) { g.moveTo(tx(cx - r * c - v * s), ty(cy - r * s + v * c)); g.lineTo(tx(cx + r * c - v * s), ty(cy + r * s + v * c)); if (!wood) { g.moveTo(tx(cx + v * c + r * s), ty(cy + v * s - r * c)); g.lineTo(tx(cx + v * c - r * s), ty(cy + v * s + r * c)); } }
    stroke(wood ? 'rgba(110,70,30,.38)' : 'rgba(120,100,70,.22)', Math.max(.6, k * .07)); g.restore();
  }
  // ---- the way of a house for its car, and the path to its door: the ground, the joints, the edge
  const DRV = { dvg: ['#d6c9aa', '#ddd0b4', '#cbbd9d'], dvb: ['#c79a7c', '#bd8c74', '#c9a489'], dvf: ['#cfc6b2', '#c6bda9', '#d6ccb6'], dvc: ['#c9c6bc', '#c2c1ba', '#d0ccc0'], dvd: ['#aeb0ae', '#b6b3ab', '#a7aaab'], dvs: ['#bcb09b', '#b3a996', '#c3b59d'], dvp: ['#dfe2e2', '#d8dcdd', '#e4e4df'], dve: ['#d2b78a', '#cbb084', '#d8be94'], dvl: ['#b5d192', '#aeca8a', '#bcd49a'] };
  function drive(a, x1, y1) {
    if (k < .7) return; const cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2, h = Ground.hash(cx * 3 | 0, cy * 3 | 0, 51), t = a.k[2], col = DRV[a.k][(h * 3) | 0], E = { g: '#a99b7a', b: '#94705a', f: '#a09680', c: '#a3a096', d: '#8b8e8d', s: '#92866f', p: '#b4babd', e: '#b0966a', l: '#8fb06a' }[t];
    g.beginPath(); rings(a.ps); g.fillStyle = col; g.fill();
    if (k > 3.2 && t !== 'l') {
      clipArea(a); const c = Math.cos(a.a || 0), s = Math.sin(a.a || 0), r = Math.hypot(a.b[2] - a.b[0], a.b[3] - a.b[1]) / 2 + .5, L = (u0, v0, u1, v1) => { g.moveTo(tx(cx + u0 * c - v0 * s), ty(cy + u0 * s + v0 * c)); g.lineTo(tx(cx + u1 * c - v1 * s), ty(cy + u1 * s + v1 * c)); }, H = (i, j, n) => Ground.hash(i + 900 | 0, j + (h * 999 | 0), n);
      if (t === 'g' || t === 'e') { g.restore(); dots(a, x1, y1, t === 'g' ? '#bfb08e' : '#b99a69', .62, .11); dots(a, x1, y1, t === 'g' ? '#e6dcc4' : '#e3cda4', .83, .1); clipArea(a); g.beginPath(); for (const v of [-.78, .78]) L(-r, v, r, v); stroke('rgba(120,98,60,.10)', k * .55, null, 'butt'); }
      else if (t === 'c' || t === 'd') { g.beginPath(); for (let u = -r; u < r; u += 1.5) L(u, -r, u, r); L(-r, 0, r, 0); stroke('rgba(90,88,80,.28)', Math.max(.6, k * .05), null, 'butt'); if (t === 'd') { g.beginPath(); for (let u = -r + .75; u < r; u += 1.5) L(u, -r, u, r); stroke('rgba(255,255,255,.10)', k * .7, null, 'butt'); } }
      else { const q = t === 'b' ? [.24, .5] : t === 's' ? [.34, .42] : t === 'p' ? [.8, 1.1] : [.62, .95]; if (k * q[0] > 2.6) { for (let i = 0, u = -r; u < r; u += q[0], i++) for (let j = 0, v = -r + (i % 2 ? q[1] / 2 : 0); v < r; v += q[1], j++) { const z = H(i, j, 52); if (z < .36) { g.fillStyle = z < .18 ? 'rgba(255,248,230,.20)' : 'rgba(70,52,34,.10)'; g.beginPath(); g.moveTo(tx(cx + u * c - v * s), ty(cy + u * s + v * c)); for (const [m, n] of [[q[0], 0], [q[0], q[1]], [0, q[1]]]) g.lineTo(tx(cx + (u + m) * c - (v + n) * s), ty(cy + (u + m) * s + (v + n) * c)); g.fill(); } } }
        if (k * q[0] > 1.8) { g.beginPath(); for (let i = 0, u = -r; u < r; u += q[0], i++) { L(u, -r, u, r); for (let v = -r + (i % 2 ? q[1] / 2 : 0); v < r; v += q[1]) L(u, v, u + q[0], v); } stroke(t === 'p' ? 'rgba(120,132,140,.30)' : 'rgba(84,66,46,.26)', Math.max(.5, k * .035), null, 'butt'); } }
      g.beginPath(); rings(a.ps); stroke(E, k * .42); g.beginPath(); rings(a.ps); stroke(col, k * .3); if (k > 6) { g.beginPath(); rings(a.ps); stroke('rgba(80,64,44,.28)', k * .3, [k * .04, k * .4], 'butt'); } g.restore();
    } else if (t === 'l' && k > 3) dots(a, x1, y1, '#93bd6f', .9, .16);
    if (t !== 'l') { g.beginPath(); rings(a.ps); stroke(E, Math.max(.5, k * .07)); }
  }
  /** pavement slabs, always square to the map so that neighbouring pieces run on */
  function slabs(a, x1, y1) {
    if (k < 3) return; clipArea(a); const S = 1.2, ax = Math.max(a.b[0], X0 - 2), ay = Math.max(a.b[1], Y0 - 2), bx = Math.min(a.b[2], x1 + 2), by = Math.min(a.b[3], y1 + 2);
    g.beginPath(); for (let y = Math.ceil(ay / S) * S; y < by; y += S) { g.moveTo(tx(ax), ty(y)); g.lineTo(tx(bx), ty(y)); } for (let x = Math.ceil(ax / S) * S; x < bx; x += S) { g.moveTo(tx(x), ty(ay)); g.lineTo(tx(x), ty(by)); }
    stroke('rgba(120,104,78,.2)', Math.max(.5, k * .05), null, 'butt'); g.restore();
  }
  /** a waterfall from above: rock wall on both sides, the smooth lip, the white water, and foam that thins out down the river */
  function falls(list) {
    const H = Ground.hash; for (const f of list) {
      const ca = Math.cos(f.a), sa = Math.sin(f.a), n = f.l.length / 2, big = f.w > 7;
      if (k < .5) { g.beginPath(); poly(f.l); for (let i = n - 1; i >= 0; i--) g.lineTo(tx(f.r[i * 2]), ty(f.r[i * 2 + 1])); g.closePath(); g.fillStyle = '#eef8fa'; g.fill(); continue; }
      for (const [t, b] of f.c) {
        const m = t.length / 2, sh = () => { g.beginPath(); poly(t); for (let i = m - 1; i >= 0; i--) g.lineTo(tx(b[i * 2]), ty(b[i * 2 + 1])); g.closePath(); };
        g.save(); g.translate(ca * k * 1.5 + k * .5, sa * k * 1.5 + k * .7); sh(); g.fillStyle = 'rgba(38,40,52,.3)'; g.fill(); g.restore();
        sh(); const c = g.createLinearGradient(tx(t[0]), ty(t[1]), tx(b[0]), ty(b[1])); c.addColorStop(0, '#a79e8e'); c.addColorStop(.35, '#857d70'); c.addColorStop(1, '#5f5a52'); g.fillStyle = c; g.fill();
        if (k > 1.4) { g.beginPath(); for (let i = 0; i + 1 < m; i++) for (let j = 0; j < 3; j++) { const u = (j + H(i, j, f.x | 0)) / 3, x = t[i * 2] + (t[i * 2 + 2] - t[i * 2]) * u, y = t[i * 2 + 1] + (t[i * 2 + 3] - t[i * 2 + 1]) * u, X = b[i * 2] + (b[i * 2 + 2] - b[i * 2]) * u, Y = b[i * 2 + 1] + (b[i * 2 + 3] - b[i * 2 + 1]) * u, e = .5 + .5 * H(j, i, 7); g.moveTo(tx(x), ty(y)); g.lineTo(tx(x + (X - x) * e), ty(y + (Y - y) * e)); } stroke('rgba(48,44,40,.45)', Math.max(.6, k * .14)); }
        g.beginPath(); poly(t); stroke('#cfc8b4', Math.max(1, k * .42)); g.beginPath(); poly(t); stroke('#8fae63', Math.max(.5, k * .16), [k * 1.3, k * .7], 'butt');
      }
      if (f.f.length > 6) {                                  // foam
        const m = f.f.length / 4, L = f.f.slice(0, m * 2), R = []; for (let i = f.f.length - 2; i >= m * 2; i -= 2) R.push(f.f[i], f.f[i + 1]);
        const c = g.createLinearGradient(tx((L[0] + R[0]) / 2), ty((L[1] + R[1]) / 2), tx((L[m * 2 - 2] + R[m * 2 - 2]) / 2), ty((L[m * 2 - 1] + R[m * 2 - 1]) / 2)); c.addColorStop(0, 'rgba(240,250,252,.85)'); c.addColorStop(.35, 'rgba(226,244,248,.4)'); c.addColorStop(1, 'rgba(226,244,248,0)');
        g.save(); g.beginPath(); poly(f.f, true); g.fillStyle = c; g.fill(); g.clip(); const N = big ? 90 : 26; for (let i = 0; i < N; i++) { const u = Math.pow(H(i, 1, f.y | 0), 1.8) * (m - 1), j = Math.min(m - 2, u | 0), q = u - j, v = H(i, 2, f.y | 0), x = (L[j * 2] + (L[j * 2 + 2] - L[j * 2]) * q) * (1 - v) + (R[j * 2] + (R[j * 2 + 2] - R[j * 2]) * q) * v, y = (L[j * 2 + 1] + (L[j * 2 + 3] - L[j * 2 + 1]) * q) * (1 - v) + (R[j * 2 + 1] + (R[j * 2 + 3] - R[j * 2 + 1]) * q) * v, z = (big ? .75 : .32) * (.4 + .6 * H(i, 3, 5)) * (1 - .6 * u / m); g.beginPath(); g.arc(tx(x), ty(y), z * k, 0, 7); g.fillStyle = `rgba(255,255,255,${(.8 - .55 * u / m).toFixed(2)})`; g.fill(); } g.restore();
      }
      g.save(); g.beginPath(); poly(f.l); for (let i = n - 1; i >= 0; i--) g.lineTo(tx(f.r[i * 2]), ty(f.r[i * 2 + 1])); g.closePath();
      const c = g.createLinearGradient(tx((f.l[0] + f.r[0]) / 2), ty((f.l[1] + f.r[1]) / 2), tx((f.l[n * 2 - 2] + f.r[n * 2 - 2]) / 2), ty((f.l[n * 2 - 1] + f.r[n * 2 - 1]) / 2)); c.addColorStop(0, '#86c6d6'); c.addColorStop(.18, '#d6edf2'); c.addColorStop(1, '#f7fcfd'); g.fillStyle = c; g.fill(); g.clip();
      const N = Math.max(6, Math.round(f.w * (big ? 1.5 : 3))); for (let i = 0; i < N; i++) { const v = (i + .2 + .6 * H(i, 4, f.x | 0)) / N, e0 = .06 + .22 * H(i, 5, 3), e1 = .7 + .34 * H(i, 6, 3), P = e => { const u = Math.min(1, e) * (n - 1), j = Math.min(n - 2, u | 0), q = u - j, w = v + (H(i, 7, 3) - .5) * .02 * e; return [(f.l[j * 2] + (f.l[j * 2 + 2] - f.l[j * 2]) * q) * (1 - w) + (f.r[j * 2] + (f.r[j * 2 + 2] - f.r[j * 2]) * q) * w, (f.l[j * 2 + 1] + (f.l[j * 2 + 3] - f.l[j * 2 + 1]) * q) * (1 - w) + (f.r[j * 2 + 1] + (f.r[j * 2 + 3] - f.r[j * 2 + 1]) * q) * w]; }, A = P(e0), B = P(e1); g.beginPath(); g.moveTo(tx(A[0]), ty(A[1])); g.lineTo(tx(B[0]), ty(B[1])); stroke(i % 3 ? 'rgba(255,255,255,.95)' : 'rgba(134,190,206,.8)', k * (big ? .16 + .3 * H(i, 8, 3) : .08 + .1 * H(i, 8, 3))); }
      g.restore();
      const q = (i, v) => [f.l[i * 2] * (1 - v) + f.r[i * 2] * v, f.l[i * 2 + 1] * (1 - v) + f.r[i * 2 + 1] * v], M = Math.max(9, Math.round(f.w * 2.2)), z0 = big ? 1.5 : .62;      // the water breaks up at the foot: a cloud of foam from bank to bank, spray at both edges
      for (const pass of [0, 1]) for (let i = 0; i <= M; i++) { const v = .02 + .96 * i / M, p = q(n - 1, v), o = (H(i, 11, f.x | 0) - .25) * z0 * 1.6, R = z0 * (.55 + .6 * H(i, 12, f.y | 0)) * (pass ? .62 : 1); g.beginPath(); g.arc(tx(p[0] + ca * o), ty(p[1] + sa * o), R * k, 0, 7); g.fillStyle = pass ? 'rgba(255,255,255,.96)' : 'rgba(214,236,242,.75)'; g.fill(); }
      if (k > 1.4) for (const e of [0, 1]) for (let i = 0; i < n; i++) for (let j = 0; j < 2; j++) { const p = q(i, e ? 1.02 : -.02), R = z0 * (.22 + .2 * H(i, j + e * 2, 13)); g.beginPath(); g.arc(tx(p[0] + ca * j * z0), ty(p[1] + sa * j * z0), R * k, 0, 7); g.fillStyle = 'rgba(248,253,254,.9)'; g.fill(); }
    }
  }
  const LOT = { garden: 1, jgarden: 1, yard: 1, court: 1, court_d: 1, terrace: 1, snowlot: 1, sandlot: 1 };
  const OVER = { travert: 1, scramble: 1,  deck: 1, platform: 1, sandbar: 1, floe: 1, snowbridge: 1, boardwalk: 1, damgrass: 1, jdeck: 1, repair: 1, chute: 1, foam: 1, gravelbar: 1 };      // these lie on the water, not under it
  function raked(a) {                                    // white sand combed in lines, with rings round the stones
    clipArea(a); const [x0, y0, x1, y1] = a.b, S = k > 4 ? .8 : 1.6; g.beginPath(); for (let y = y0 + S; y < y1; y += S) { g.moveTo(tx(x0), ty(y)); g.lineTo(tx(x1), ty(y)); } stroke('rgba(150,140,120,.38)', Math.max(.4, k * .1));
    const n = Math.max(3, Math.round((x1 - x0) * (y1 - y0) / 700)); for (let i = 0; i < n; i++) { const x = x0 + (x1 - x0) * (.12 + .76 * Ground.hash(i, x0 | 0, 61)), y = y0 + (y1 - y0) * (.2 + .6 * Ground.hash(i, y0 | 0, 62)), r = 1.1 + 1.6 * Ground.hash(i, 3, 63); for (let q = 4; q > 0; q--) { g.beginPath(); g.ellipse(tx(x), ty(y), (r + q * .8) * k, (r * .75 + q * .8) * k, 0, 0, 7); g.fillStyle = AREA.raked; g.fill(); stroke('rgba(150,140,120,.5)', Math.max(.4, k * .1)); } g.beginPath(); g.ellipse(tx(x + .3), ty(y + .4), r * k, r * .75 * k, .3, 0, 7); g.fillStyle = 'rgba(40,36,30,.3)'; g.fill(); g.beginPath(); g.ellipse(tx(x), ty(y), r * k, r * .75 * k, .3, 0, 7); g.fillStyle = '#8b887d'; g.fill(); g.beginPath(); g.ellipse(tx(x - r * .2), ty(y - r * .2), r * .55 * k, r * .4 * k, .3, 0, 7); g.fillStyle = '#a7a498'; g.fill(); }
    g.restore();
  }
  function areas(list, x1, y1, late) {
    for (const a of list) {
      if (a.k === 'cloud' || a.k === 'pier' || a.k === 'mole' || a.k === 'quay' || a.k === 'dam' || a.k === 'water') continue;
      if (late !== 2 && OVER[a.k]) continue;
      if (LOT[a.k] && k < .55) continue;
      if (late !== 2 && !!late !== (k > .3 && (a.k === 'plaza' || a.k === 'plaza_d'))) continue;
      const natural = a.k === 'sandbar' || a.k === 'moss' || a.k === 'saltcrust' || a.k === 'water' || a.k === 'glade' || a.k === 'meadow' || a.k === 'hotspring';
      g.beginPath(); rings(a.ps, natural);
      if (a.k === 'urban') { if (k > .2) { g.globalAlpha = .0876; g.fillStyle = AREA.urban; g.fill('evenodd'); g.globalAlpha = 1; } continue; }
      if (a.k === 'sandp') { stroke('#b19d78', Math.max(1, k * .5)); g.fillStyle = AREA.sandp; g.fill(); if (k > 2) dots(a, x1, y1, '#bdb196', 1.3, .4); continue; }
      if (a.k === 'pkisle') { if (k < .6) continue; stroke('#ded3b8', Math.max(1, k * .55)); g.fillStyle = '#9fbd76'; g.fill(); if (k > 3) dots(a, x1, y1, '#8cab64', 1.1, .5); continue; }
      if (a.k === 'tact') { if (k < 2.2) continue; g.fillStyle = '#dfb23c'; g.fill(); if (k > 9) { clipArea(a); g.beginPath(); for (let x = Math.floor(a.b[0] / .15) * .15; x < Math.min(a.b[2], a.b[0] + 60); x += .15) for (let y = Math.max(a.b[1], Y0 - 1); y < Math.min(a.b[3], y1 + 1); y += .15) { const X = tx(x), Y = ty(y); if (X > -9 && X < g.canvas.width + 9) { g.moveTo(X + k * .03, Y); g.arc(X, Y, k * .03, 0, 7); } } g.fillStyle = '#bd9128'; g.fill(); g.restore(); } continue; }
      if (a.k === 'pkwalk') { if (k < .6) continue; stroke('#a99c80', Math.max(.8, k * .2)); fillTex('@' + Pave.at((a.b[0] + a.b[2]) / 2, (a.b[1] + a.b[3]) / 2) + '/3'); g.fill(); continue; }
      if (a.k.startsWith('stall_')) { if (k < .6) continue; g.fillStyle = AREA[a.k]; g.fill('evenodd'); if (k > 5 && a.k !== 'stall_a') { clipArea(a); g.beginPath(); const s = a.k === 'stall_g' ? .5 : .8; for (let x = Math.floor(a.b[0] / s) * s; x < a.b[2]; x += s) { g.moveTo(tx(x), ty(a.b[1])); g.lineTo(tx(x), ty(a.b[3])); } for (let y = Math.floor(a.b[1] / s) * s; y < a.b[3]; y += s) { g.moveTo(tx(a.b[0]), ty(y)); g.lineTo(tx(a.b[2]), ty(y)); } stroke(a.k === 'stall_g' ? 'rgba(226,222,200,.75)' : 'rgba(110,84,56,.16)', k * (a.k === 'stall_g' ? .12 : .06), null, 'butt'); g.restore(); } continue; }
      if (a.k === 'shingle') {                                 // a stony beach: small stones of every size and colour
        stroke('#a9a598', Math.max(.5, k * .2)); g.fillStyle = AREA.shingle; g.fill(); if (k > 1.1) { dots(a, x1, y1, '#aeaa9e', 1.3, .5); if (k > 3) { dots(a, x1, y1, '#d6d2c6', 1.05, .34); dots(a, x1, y1, '#93969a', 1.9, .32); } } continue; }
      if (a.k[0] === 'd' && DRV[a.k]) { drive(a, x1, y1); continue; }
      if (a.k === 'gravelc') { g.fillStyle = AREA.gravelc; g.fill(); stroke('#b9ad92', Math.max(.5, k * .3)); if (k > 1.6) dots(a, x1, y1, '#cbc2ac', 1.5, .5); continue; }
      if (a.k === 'raked') { g.fillStyle = AREA.raked; g.fill(); stroke('#8f8778', Math.max(.5, k * .35)); if (k > 1.6) raked(a); continue; }
      if (a.k === 'jdeck') { if (k < .5) continue; stroke('#5b4a3a', Math.max(1, k * 1.1)); g.fillStyle = '#e9dfcc'; g.fill('evenodd'); continue; }
      if (a.k === 'mist') continue;                                            // drawn last, over trees and paths
      if (a.k === 'clar' || a.k === 'clar2') { stroke('#a49e90', Math.max(1, k * 1.5)); g.fillStyle = AREA[a.k]; g.fill(); if (k > 1) { const x = tx((a.b[0] + a.b[2]) / 2), y = ty((a.b[1] + a.b[3]) / 2), r = (a.b[2] - a.b[0]) / 2 * k; g.beginPath(); g.arc(x, y, r * .86, 0, 7); stroke('rgba(255,255,255,.35)', k * .2); g.beginPath(); g.arc(x, y, r * .5, 0, 7); stroke('rgba(255,255,255,.2)', k * .2); } continue; }
      if (a.k === 'filterbed' || a.k === 'glasspan') { g.fillStyle = AREA[a.k]; g.fill(); stroke('#8f897d', Math.max(.8, k * .7)); if (k > 1.4) { clipArea(a); const c = Math.cos(a.a || 0), s = Math.sin(a.a || 0), cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2; g.beginPath(); for (let i = -9; i < 10; i++) { const u = i * 1.4; g.moveTo(tx(cx - 16 * c - u * s), ty(cy - 16 * s + u * c)); g.lineTo(tx(cx + 16 * c - u * s), ty(cy + 16 * s + u * c)); } stroke(a.k === 'glasspan' ? 'rgba(70,110,120,.5)' : 'rgba(110,150,160,.4)', k * .14); if (a.k === 'filterbed') { g.fillStyle = 'rgba(110,170,190,.35)'; g.fillRect(tx(a.b[0]), ty(a.b[1]), (a.b[2] - a.b[0]) * k, (a.b[3] - a.b[1]) * k); } g.restore(); } continue; }
      if (a.k === 'parking' || a.k === 'testtrack' || a.k === 'repair' || a.k === 'grass_p') { g.fillStyle = AREA[a.k]; g.fill('evenodd'); if (k > .8) stroke(a.k === 'grass_p' ? '#94a673' : a.k === 'repair' ? '#4f4a46' : '#d8d3c8', Math.max(.6, k * .28)); if (a.k === 'grass_p' && k > 2) dots(a, x1, y1, '#8fa968', 1.2, .4); continue; }
      if (a.k === 'site' || a.k === 'pit' || a.k === 'solarfield' || a.k === 'knoll9') { if (a.k === 'knoll9') { g.beginPath(); rings(a.ps, true); } g.fillStyle = AREA[a.k]; g.fill(); if (a.k === 'pit' && k > .8) { g.save(); g.clip(); g.translate(k * .8, k * 1); g.beginPath(); rings(a.ps); stroke('rgba(40,28,18,.45)', k * 2.4); g.restore(); } if (k > .8) { g.beginPath(); rings(a.ps, a.k === 'knoll9'); stroke(a.k === 'pit' ? '#6b533b' : 'rgba(130,104,66,.55)', Math.max(.6, k * .4)); } if (k > 1.4) { dots(a, x1, y1, a.k === 'pit' ? '#6f573f' : '#b89a6c', 2.6, .3); dots(a, x1, y1, a.k === 'pit' ? '#a08762' : '#e6d6b4', 3.3, .34); } continue; }
      if (a.k === 'slab' || a.k === 'sunk') { g.fillStyle = AREA[a.k]; g.fill(); stroke('#8f897d', Math.max(.7, k * .35)); if (k > 1.6) pave(a, x1, y1); if (a.k === 'sunk' && k > .8) { g.save(); clipArea(a); g.translate(k * .8, k * 1); g.beginPath(); rings(a.ps); stroke('rgba(40,34,46,.4)', k * 2); g.restore(); g.restore(); } continue; }
      if (a.k === 'moat' || a.k === 'canalw') continue;                       // drawn together with all other water
      if (a.k === 'scramble') { if (k < .6) continue; g.fillStyle = AREA.scramble; g.fill(); clipArea(a); const cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2, R = (a.b[2] - a.b[0]) / 2; g.translate(tx(cx), ty(cy)); g.scale(k, k); g.fillStyle = '#fbf8f0'; for (let q = 0; q < 6; q++) { g.save(); if (q < 4) { g.rotate(q * 1.5708); for (let i = -6; i <= 6; i++) g.fillRect(R - 5.2, i * 1.35 - .36, 4, .72); } else { g.rotate(q === 4 ? .785 : -.785); for (let i = -13; i <= 13; i++) g.fillRect(i * 1.35 - .36, -2, .72, 4); } g.restore(); } g.restore(); continue; }
      if (a.k === 'turfgrass') { g.beginPath(); rings(a.ps, true); g.globalAlpha = .8; g.fillStyle = AREA.turfgrass; g.fill(); g.globalAlpha = 1; if (k > 1.6) dots(a, x1, y1, '#8fbb66', 1.7, .45); continue; }
      if (a.k === 'damgrass') { g.fillStyle = AREA.damgrass; g.fill(); if (k > .8) dots(a, x1, y1, '#8fac63', 1.8, .3); continue; }
      if (a.k === 'gravelbar') { g.beginPath(); rings(a.ps, true); g.fillStyle = AREA.gravelbar; g.fill(); stroke('rgba(255,255,255,.5)', k * 1); if (k > 1.2) { dots(a, x1, y1, '#a39d8d', 1.3, .34); dots(a, x1, y1, '#e4dfd0', 1.9, .3); } continue; }
      if (a.k === 'chute') { g.fillStyle = AREA.chute; g.fill(); stroke('#8b8576', Math.max(.6, k * .4)); if (k > .7) { clipArea(a); const c = Math.cos(.1), s = Math.sin(.1); g.beginPath(); for (let x = a.b[0]; x < a.b[2]; x += .9) { const n = Ground.hash(x * 7 | 0, 3, 96), y = a.b[1] - 2; g.moveTo(tx(x), ty(y)); g.lineTo(tx(x - s * 30 + n), ty(y + c * 30)); } stroke('rgba(255,255,255,.85)', k * .55); g.beginPath(); for (let x = a.b[0]; x < a.b[2]; x += 1.7) { g.moveTo(tx(x), ty(a.b[1])); g.lineTo(tx(x - s * 30), ty(a.b[1] + 30)); } stroke('rgba(130,190,208,.7)', k * .3); g.restore(); } continue; }
      if (a.k === 'shellway') { g.beginPath(); rings(a.ps, true); g.fillStyle = AREA.shellway; g.fill('evenodd'); if (k > .7) stroke('rgba(150,120,74,.55)', Math.max(.5, k * .16)); if (k > 3) { dots(a, x1, y1, '#fbf3e2', 1.1, .11); dots(a, x1, y1, '#d9a184', 1.7, .1); } continue; }
      if (a.k === 'foam') { g.beginPath(); rings(a.ps, true); g.fillStyle = '#a9d8e2'; g.fill(); g.save(); g.clip(); for (let i = 0; i < 90; i++) { const x = a.b[0] + (a.b[2] - a.b[0]) * Ground.hash(i, 1, 97), v = Ground.hash(i, 2, 97), y = a.b[1] + (a.b[3] - a.b[1]) * v * v, r = k * (2.6 - 1.9 * v) * (.5 + Ground.hash(i, 3, 97)); g.fillStyle = `rgba(255,255,255,${.8 - .45 * v})`; g.beginPath(); g.ellipse(tx(x), ty(y), r * 1.3, r, 0, 0, 7); g.fill(); } g.restore(); g.beginPath(); rings(a.ps, true); stroke('rgba(255,255,255,.35)', k * 2); continue; }
      if (a.k === 'piste') { piste(a, x1, y1); continue; }
      if (a.k === 'boardwalk') { g.save(); g.translate(k * .35, k * .5); g.beginPath(); rings(a.ps); g.fillStyle = 'rgba(40,50,40,.3)'; g.fill(); g.restore(); g.beginPath(); rings(a.ps); g.fillStyle = '#cfab78'; g.fill(); if (k > 5) { clipArea(a); g.beginPath(); for (let y = Math.max(a.b[1], Y0 - 2); y < Math.min(a.b[3], y1 + 2); y += .5) { g.moveTo(tx(a.b[0]), ty(y)); g.lineTo(tx(a.b[2]), ty(y + (a.b[2] - a.b[0]) * .18)); } stroke('rgba(110,75,35,.3)', k * .07); g.restore(); g.beginPath(); rings(a.ps); } stroke('#8a6338', Math.max(.7, k * .22)); continue; }
      if (a.k === 'reedbed' || a.k === 'reedcut') { if (a.k === 'reedbed' && (a.b[2] - a.b[0]) * (a.b[3] - a.b[1]) < 5200) { reedpond(a, x1, y1, k); continue; } g.beginPath(); rings(a.ps, true); g.globalAlpha = a.k === 'reedbed' ? .55 : .8; g.fillStyle = AREA[a.k]; g.fill('evenodd'); g.globalAlpha = 1; if (k > .8) reedy(a, x1, y1); continue; }
      if (a.k === 'leafbed') { g.beginPath(); rings(a.ps, true); g.globalAlpha = .55; g.fillStyle = AREA.leafbed; g.fill(); g.globalAlpha = 1; if (k > 1) for (const [c, m, r] of [['#b5382c', 1.1, .22], ['#e09a3a', 1.6, .24], ['#d4622f', 1.35, .22]]) dots(a, x1, y1, c, m, r); continue; }
      if (a.k.startsWith('flw_')) { g.beginPath(); rings(a.ps, true); for (const [w, al] of [[7, .14], [0, k > 1.5 ? .3 : .55]]) { g.globalAlpha = al; g.fillStyle = AREA[a.k]; if (w) stroke(AREA[a.k], k * w); g.fill(); } g.globalAlpha = 1; if (k > 1) { const c = { flw_r: ['#d5483a', '#e8745c'], flw_b: ['#4f74b5', '#7f9ed2'], flw_y: ['#eec23a', '#f6dd72'], flw_w: ['#ffffff', '#f7efc8'], flw_p: ['#8a62a8', '#b490cc'] }[a.k]; dots(a, x1, y1, c[0], 1.05, .3); dots(a, x1, y1, c[1], 1.5, .32); } continue; }
      if (a.k === 'heathturf' || a.k === 'mown' || a.k === 'ferny') { g.beginPath(); rings(a.ps, true); g.globalAlpha = a.k === 'mown' ? .95 : .7; g.fillStyle = AREA[a.k]; g.fill(); g.globalAlpha = 1; if (k > 1.6 && a.k !== 'mown') dots(a, x1, y1, a.k === 'ferny' ? '#7fa862' : '#9aa26c', 1.6, .24); continue; }
      if (a.k === 'bund') { g.beginPath(); rings(a.ps, true); g.fillStyle = AREA.bund; g.fill(); stroke('#94a868', Math.max(.8, k * 1.6)); if (k > 2) dots(a, x1, y1, '#a9b277', 2.1, .3); continue; }
      if (a.k === 'saltrim') { g.beginPath(); rings(a.ps, true); g.globalAlpha = .4; g.fillStyle = AREA.saltrim; g.fill(); stroke(AREA.saltrim, Math.max(1, k * 12)); g.globalAlpha = 1; continue; }
      if (a.k === 'saltflat') { saltflat(a, x1, y1); continue; }
      if (a.k === 'mirror') { mirror(a); continue; }
      if (a.k === 'reef') { g.save(); for (const [w, c, al] of [[16, '#d6efdf', .16], [7, '#a9d6c4', .2], [0, '#3f8f8c', .22]]) { g.beginPath(); rings(a.ps, true); g.globalAlpha = al; if (w) stroke(c, k * w); g.fillStyle = c; g.fill(); } if (k > .5) { g.beginPath(); rings(a.ps, true); g.clip(); dots(a, x1, y1, '#2f7a80', 6.5, .95); dots(a, x1, y1, '#cfe3bf', 4.6, .55); } g.restore(); g.globalAlpha = 1; continue; }
      if (a.k === 'seagrass') { g.beginPath(); rings(a.ps, true); g.globalAlpha = .3; g.fillStyle = '#4f8f6a'; g.fill(); g.globalAlpha = 1; if (k > 1.6) blades(a, x1, y1); continue; }
      if (a.k === 'tidepool') { if (k < .8) continue; g.beginPath(); rings(a.ps, true); stroke('#9c958a', k * 1.5); g.fillStyle = '#7cc3c8'; g.fill(); g.beginPath(); rings(a.ps, true); stroke('rgba(255,255,255,.5)', k * .18); continue; }
      if (a.k === 'riprap') continue;
      if (a.k.startsWith('fr_')) { orchard(a, x1, y1); continue; }
      if (BRINE[a.k]) { brine(a, x1, y1); continue; }
      if (a.k === 'turn') { if (k < .8) continue; g.beginPath(); rings(a.ps); g.fillStyle = '#f8f1e0'; g.fill(); stroke('#b3a07d', Math.max(1, k * .7)); g.fill(); continue; }
      if (a.k === 'gravel') { g.beginPath(); rings(a.ps, true); g.fillStyle = AREA.gravel; g.globalAlpha = .85; g.fill(); g.globalAlpha = 1; if (k > 1.4) dots(a, x1, y1, '#a8a090', .9, .26); continue; }
      if (a.k === 'snowbridge') { if (k < .5) continue; g.save(); g.translate(k * .35, k * .5); g.beginPath(); rings(a.ps, true); g.fillStyle = 'rgba(92,118,140,.35)'; g.fill(); g.restore(); g.beginPath(); rings(a.ps, true); g.fillStyle = AREA.snowbridge; g.fill(); if (k > 2) dots(a, x1, y1, 'rgba(160,182,204,.55)', 1.7, .14); continue; }
      if (a.k === 'floe') { g.beginPath(); rings(a.ps, true); g.globalAlpha = .82; g.fillStyle = AREA.floe; g.fill(); g.globalAlpha = 1; stroke('rgba(255,255,255,.9)', Math.max(.5, k * .25)); continue; }
      if (a.k === 'glacier') { glacier(a); continue; }
      if (a.k === 'glade') { g.globalAlpha = .55; g.fillStyle = AREA.glade; g.fill('evenodd'); g.globalAlpha = 1; continue; }
      if (a.k === 'travert') { g.beginPath(); rings(a.ps, true); g.save(); g.translate(k * .3, k * .4); stroke('rgba(70,58,62,.22)', k * .9); g.restore(); g.beginPath(); rings(a.ps, true); g.fillStyle = '#eedcc0'; g.fill('evenodd'); stroke('#fbf7ee', Math.max(.6, k * .6)); continue; }
      if (a.k === 'farm' || a.k === 'oasis') { g.fillStyle = AREA[a.k]; g.fill('evenodd'); if (k > .3) stroke('rgba(140,130,80,.5)', Math.max(.5, k * .3)); continue; }
      if (a.k === 'graze' || a.k === 'hayfield' || a.k === 'longgrass' || a.k === 'swath') { g.globalAlpha = a.k === 'graze' ? .4 : a.k === 'swath' ? .5 : .6; g.fillStyle = { graze: '#a9cf74', hayfield: '#cfd58c', longgrass: '#b9c981', swath: '#e2dd9c' }[a.k]; g.fill('evenodd'); g.globalAlpha = 1; if (a.k === 'longgrass' && k > 1.6) dots(a, x1, y1, '#8fa35a', 1.5, .4); else if (a.k === 'graze' && k > 2.4) dots(a, x1, y1, '#8abb6c', 2.2, .34); continue; }
      if (a.k === 'pasture') { const h = Ground.hash(a.b[0] | 0, a.b[1] | 0, 3); g.globalAlpha = .5; g.fillStyle = h < .3 ? '#c4d38a' : h < .6 ? '#a9cd78' : h < .8 ? '#bcd98c' : '#d2d394'; g.fill('evenodd'); g.globalAlpha = 1; if (k > .16) stroke('rgba(104,132,72,.75)', Math.max(.6, k * .5)); continue; }
      if (a.k === 'snowpad') { g.fillStyle = AREA.snowpad; g.fill(); if (k > .5) { g.save(); clipArea(a); g.translate(-k * .5, -k * .6); g.beginPath(); rings(a.ps); stroke('rgba(120,146,170,.34)', k * 1.6); g.restore(); stroke('#c9d2d6', Math.max(.4, k * .35)); } if (k > 2) dots(a, x1, y1, '#d3dde3', 1.6, .22); continue; }
      if (a.k.startsWith('paddy')) { paddy(a, x1, y1); continue; }
      if (a.k === 'glowpool') { glowpool(a, x1, y1); continue; }
      if (a.k === 'fern' || a.k === 'herb' || a.k === 'mossbed') { g.beginPath(); rings(a.ps, true); g.globalAlpha = .6; g.fillStyle = AREA[a.k]; g.fill('evenodd'); g.globalAlpha = 1; if (k > 2) dots(a, x1, y1, a.k === 'herb' ? '#c3b3d6' : '#9cc56c', 1.7, .2); continue; }
      if (a.k === 'teab') { g.fillStyle = k < .1 ? '#7ea45a' : k < .28 ? '#94b069' : AREA.teab; g.fill('evenodd'); if (k > .5) stroke('rgba(130,120,70,.55)', Math.max(.5, k * .35)); continue; }
      if (a.k === 'knoll') continue;
      if (a.k === 'shoal') { g.beginPath(); rings(a.ps, true); g.globalAlpha = .28; g.fillStyle = AREA.shoal; g.fill(); if (k > .3) { stroke(AREA.shoal, k * 9); g.fill(); } g.globalAlpha = 1; continue; }
      if (a.k === 'sandbar') { g.fillStyle = AREA.sandbar; g.fill(); if (k > .4) stroke('rgba(255,255,255,.75)', k * 1.6); continue; }
      if (a.k === 'spot') { if (k > .6) { g.globalAlpha = .4; g.fillStyle = AREA.spot; g.fill(); g.globalAlpha = 1; } continue; }
      if (a.k.startsWith('terr') && a.k !== 'terrace') { g.fillStyle = AREA[a.k]; g.fill('evenodd'); stroke('#8f8560', Math.max(.6, k * .9)); if (k > 1.4) dots(a, x1, y1, a.k === 'terr2' ? '#c2ad5c' : '#86b066', 1.5, .42); continue; }
      if (LOT[a.k]) g.globalAlpha = Math.min(.9, .35 + k * .35); g.fillStyle = AREA[a.k] || '#d8d0b8'; g.fill('evenodd'); g.globalAlpha = 1;
      if (a.k === 'dumpyard' || a.k === 'dumpfill') { const f = a.k === 'dumpfill'; stroke(f ? '#6a5f50' : '#94846a', Math.max(.7, k * .7)); if (k > .5) { dots(a, x1, y1, f ? '#5f564b' : '#9c8b70', f ? 3.1 : 4.4, .5); if (f) { dots(a, x1, y1, '#c9c2b2', 3.7, .3); dots(a, x1, y1, '#4f7f93', 5.3, .22); dots(a, x1, y1, '#a8543f', 6.1, .24); } } }
      else if (a.k === 'capped') { stroke('#8a8a5c', Math.max(.7, k * .6)); if (k > 1) dots(a, x1, y1, '#8fa35e', 2.4, .42); }
      else if (a.k === 'leachpond' || a.k === 'leachpond2') { stroke('#57503a', Math.max(1.2, k * 1.4)); if (k > 1.5) ripples(a.b, x1, y1, a.ps); }
      else if (a.k === 'hotspring') { stroke('#8f8674', Math.max(1, k * 1.2)); if (k > 1.5) ripples(a.b, x1, y1, a.ps); }
      else if (a.k === 'vegbed') { beds(a, x1, y1); g.beginPath(); rings(a.ps); stroke('#5f4630', Math.max(.6, k * .34)); if (k > 3) stroke('#b08a5c', k * .2); }
      else if (ROWS[a.k]) { stroke('#7f9350', Math.max(.5, k * .9)); rows(a, x1, y1); }
      else if (a.k === 'tea') { stroke('#5d8a42', Math.max(.5, k * .8)); if (k > 1.5) dots(a, x1, y1, '#96c270', 1.6, .55); }
      else if (LOT[a.k]) { if (k > 1.4) stroke(a.k === 'garden' ? '#7f9f5c' : a.k === 'jgarden' ? '#8a8f6a' : a.k === 'snowlot' ? '#c3b7a6' : '#b3a37f', Math.max(.6, k * (a.k === 'garden' ? .55 : .3))); if (k > 3) dots(a, x1, y1, a.k === 'garden' ? '#93bd6f' : a.k === 'snowlot' ? '#ffffff' : 'rgba(120,100,70,.28)', 2.3, .32); }
      else if (a.k === 'track') { stroke('#fff4e4', Math.max(.8, k)); g.save(); const cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2; g.translate(tx(cx), ty(cy)); g.rotate(a.a || 0); g.fillStyle = '#84bd68'; g.beginPath(); g.roundRect(-24 * k, -42 * k, 48 * k, 84 * k, 22 * k); g.fill(); g.strokeStyle = 'rgba(255,255,255,.85)'; g.lineWidth = Math.max(.6, k * .5); g.beginPath(); g.moveTo(-24 * k, 0); g.lineTo(24 * k, 0); g.moveTo(8 * k, 0); g.arc(0, 0, 8 * k, 0, 7); g.stroke(); if (k > 1.5) { g.lineWidth = k * .25; for (let i = 1; i < 4; i++) { g.beginPath(); g.roundRect((-24 - i * 1.8) * k, (-42 - i * 1.8) * k, (48 + i * 3.6) * k, (84 + i * 3.6) * k, (22 + i * 1.8) * k); g.stroke(); } } g.restore(); }
      else if (a.k === 'cemetery') { stroke('#7f8f70', Math.max(.6, k * .6)); if (k > 1.2) { clipArea(a); const w = a.b[2] - a.b[0], h = a.b[3] - a.b[1]; for (let i = 0; i < w / 4; i++) for (let j = 0; j < h / 6; j++) { const x = a.b[0] + 2 + i * 4, y = a.b[1] + 3 + j * 6; g.fillStyle = 'rgba(50,50,50,.25)'; g.fillRect(tx(x + .2), ty(y + .2), k * 1.2, k * .8); g.fillStyle = '#d9d7cc'; g.fillRect(tx(x), ty(y), k * 1.2, k * .8); } g.restore(); } }
      else if (a.k === 'turf' || a.k === 'sandcourt') { const c = 'rgba(255,255,255,.88)', w = Math.max(.6, k * .22); stroke(c, w); if (k > 1) { clipArea(a); const cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2; g.translate(tx(cx), ty(cy)); g.rotate(a.a || 0); g.beginPath(); g.moveTo(0, -60 * k); g.lineTo(0, 60 * k); const r = Math.min(a.b[2] - a.b[0], a.b[3] - a.b[1]) * .13 * k; g.moveTo(r, 0); g.arc(0, 0, r, 0, 7); g.strokeStyle = c; g.lineWidth = w; g.stroke(); g.restore(); } }
      else if (a.k === 'run') { stroke('#fff4e4', Math.max(.6, k * .3)); if (k > 2) { g.save(); clipArea(a); for (const m of [2.6, 5.2]) { g.beginPath(); rings(a.ps); stroke('rgba(255,250,240,.75)', k * m + k * .16); g.beginPath(); rings(a.ps); stroke(AREA.run, k * m - k * .16); } g.restore(); g.restore(); } }
      else if (a.k === 'pool') { stroke('#e9e4d6', Math.max(1, k * 1.5)); g.beginPath(); rings(a.ps); g.fillStyle = AREA.pool; g.fill(); if (k > 2) { clipArea(a); const cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2; g.translate(tx(cx), ty(cy)); g.rotate(a.a || 0); for (let i = -2; i < 3; i++) { g.strokeStyle = i % 2 ? 'rgba(215,85,65,.8)' : 'rgba(255,255,255,.9)'; g.lineWidth = k * .16; g.setLineDash([k * .5, k * .3]); g.beginPath(); g.moveTo(-40 * k, i * 2 * k); g.lineTo(40 * k, i * 2 * k); g.stroke(); } g.setLineDash([]); g.restore(); } }
      else if (a.k === 'step') stroke('#a99f88', Math.max(.6, k * .35));
      else if (a.k === 'walk') { if (World.sfm && k > .7) continue; if (k > 1) { stroke('#a99a80', Math.max(.7, k * .22)); g.fill('evenodd'); slabs(a, x1, y1); } }
      else if (a.k === 'plaza' || a.k === 'plaza_d' || a.k === 'platform' || a.k === 'deck' || a.k === 'court') { stroke(a.k === 'deck' ? '#8a6338' : '#b3a285', Math.max(.6, k * .4)); pave(a, x1, y1); }
      else if (a.k === 'ice') { stroke('#8fb9c9', Math.max(.8, k * .7)); if (k > 1.5) { clipArea(a); g.beginPath(); for (let i = 0; i < 26; i++) { const x = a.b[0] + Ground.hash(i, 1, 1) * 50, y = a.b[1] + Ground.hash(i, 2, 1) * 50; g.moveTo(tx(x), ty(y)); g.quadraticCurveTo(tx(x + 8), ty(y + 4), tx(x + 12), ty(y - 5)); } stroke('rgba(255,255,255,.85)', k * .16); g.restore(); } }
      else if (a.k === 'park' || a.k === 'pasture' || a.k === 'meadow') { stroke('rgba(100,140,80,.7)', Math.max(.6, k * .5)); if (k > 2.4) dots(a, x1, y1, '#8abb6c', 2.2, .38); }
      else if (a.k !== 'beach') stroke('rgba(110,95,70,.55)', Math.max(.6, k * .4));
    }
  }
  // orchard sections: [between rows, along the row, crown, ground]
  const FR = { apple: [5.6, 4.6, 1.95, '#b9d188'], pear: [5.2, 3.6, 1.55, '#b4cd86'], plum: [5, 4.2, 1.7, '#bccf8a'], cherry: [7.6, 6.6, 2.9, '#b1cc80'], peach: [6, 5.4, 2.2, '#c6d38c'], apricot: [6.4, 5.6, 2.3, '#c3d289'], persimmon: [8.2, 7.4, 2.9, '#c4cf86'], chestnut: [10.5, 9.6, 4.1, '#abc27a'], young: [4.6, 3.4, .75, '#c6d593'], coco: [8.6, 8.6, 3.5, '#cbd590'], cocoy: [6.2, 6.2, 1.5, '#d5d79a'], grape: [3.1, 1.5, .8, '#c9cd90'] };
  const within = (ps, x, y) => { let o = false; for (const q of ps) for (const r of q.r) { for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) if ((r[i + 1] > y) !== (r[j + 1] > y) && x < (r[j] - r[i]) * (y - r[i + 1]) / (r[j + 1] - r[i + 1]) + r[i]) o = !o; } return o; };
  /** one section of an orchard: mown grass, strips of open soil under the rows, and whole trees only */
  function orchard(a, x1, y1) {
    const f = a.k.slice(3), [S, P, R, bg] = FR[f], c = Math.cos(a.a || 0), s = Math.sin(a.a || 0), cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2, r = Math.hypot(a.b[2] - a.b[0], a.b[3] - a.b[1]) / 2;
    g.beginPath(); rings(a.ps); g.fillStyle = bg; g.fill('evenodd'); if (k > .7) stroke('rgba(120,140,80,.55)', Math.max(.5, k * .35)); if (R * k < .8) { if (k > .1) { clipArea(a); dots(a, x1, y1, f === 'plum' ? '#8f6a70' : f === 'persimmon' ? '#b48f4a' : '#6f9a58', 9, 2.6); g.restore(); } return; }
    const q = (x, y) => [(x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c], cs = [q(X0, Y0), q(x1, Y0), q(X0, y1), q(x1, y1)], u0 = Math.max(-r, Math.min(...cs.map(v => v[0])) - 9), u1 = Math.min(r, Math.max(...cs.map(v => v[0])) + 9), v0 = Math.max(-r, Math.min(...cs.map(v => v[1])) - 9), v1 = Math.min(r, Math.max(...cs.map(v => v[1])) + 9), age = .88 + .2 * Ground.hash(a.b[0] | 0, a.b[1] | 0, 94), T = [];
    const W = (u, v) => [cx + u * c - v * s, cy + u * s + v * c], Rr = R * age, ok = (x, y, m) => within(a.ps, x + m, y) && within(a.ps, x - m, y) && within(a.ps, x, y + m) && within(a.ps, x, y - m);
    for (let v = Math.ceil(v0 / S) * S; v <= v1; v += S) for (let u = Math.ceil(u0 / P) * P; u <= u1; u += P) { const [x, y] = W(u, v); if (ok(x, y, Rr * .95)) T.push([x, y, Ground.hash(Math.round(u * 3), Math.round(v * 3), 95), u, v]); }
    if (k > 1) { g.beginPath(); for (const t of T) { const [ax, ay] = W(t[3] - P / 2, t[4]), [bx, by] = W(t[3] + P / 2, t[4]); g.moveTo(tx(ax), ty(ay)); g.lineTo(tx(bx), ty(by)); } stroke(f === 'coco' || f === 'cocoy' ? 'rgba(206,190,130,.55)' : 'rgba(176,156,104,.42)', k * Math.min(1.5, R)); }
    if (f === 'grape') {
      g.save(); g.translate(k * .35, k * .5); g.beginPath(); for (const t of T) { const [ax, ay] = W(t[3] - P / 2, t[4]), [bx, by] = W(t[3] + P / 2, t[4]); g.moveTo(tx(ax), ty(ay)); g.lineTo(tx(bx), ty(by)); } stroke('rgba(40,48,40,.28)', k * 1.2); g.restore();
      for (const t of T) { const x = tx(t[0]), y = ty(t[1]); g.fillStyle = t[2] > .5 ? '#7fa048' : '#6d8f43'; g.beginPath(); g.arc(x, y, k * (.62 + .2 * t[2]), 0, 7); g.fill(); }
      if (k > 2) { g.beginPath(); for (const t of T) { const [ax, ay] = W(t[3] - P / 2, t[4]), [bx, by] = W(t[3] + P / 2, t[4]); g.moveTo(tx(ax), ty(ay)); g.lineTo(tx(bx), ty(by)); } stroke('#8f7048', Math.max(.6, k * .12)); g.fillStyle = '#5b3f78'; for (const t of T) if (t[2] < .6) for (let i = 0; i < 4; i++) { g.beginPath(); g.arc(tx(t[0] + (i % 2) * .22 + .3), ty(t[1] + (i >> 1) * .2 + .2), k * .13, 0, 7); g.fill(); } } return;
    }
    T.sort((p, z) => p[1] - z[1]);
    for (const t of T) { const m = Rr * (.86 + .26 * t[2]) * k; if (t[2] > .985) continue; const sp = f === 'coco' || f === 'cocoy' ? Sprites.tree(5, m, t[2] * 9 | 0) : Sprites.fruit(f, m, t[2] * 6 | 0); g.drawImage(sp.c, tx(t[0]) - sp.h, ty(t[1]) - sp.h); if (f === 'young' && k > 4) { g.fillStyle = '#8b6a4b'; g.fillRect(tx(t[0] + .5), ty(t[1] - .9), k * .12, k * 1); } }
  }
  const BRINE = { brine0: 1, brine1: 1, brine2: 1, brine3: 2, pink1: 3, pink2: 3, drypan: 4, saltpan: 4 };
  /** a salt pond: still water that changes colour as it gets saltier, with a white line of salt along the edge */
  function brine(a, x1, y1) {
    const v = BRINE[a.k], w = a.b[2] - a.b[0], h = a.b[3] - a.b[1]; g.beginPath(); rings(a.ps); g.fillStyle = AREA[a.k]; g.fill(); if (k < .3) return;
    g.save(); g.clip(); const gr = g.createLinearGradient(tx(a.b[0]), ty(a.b[1]), tx(a.b[2]), ty(a.b[3])); gr.addColorStop(0, 'rgba(255,255,255,.38)'); gr.addColorStop(.5, 'rgba(255,255,255,.04)'); gr.addColorStop(1, v > 2 ? 'rgba(160,110,110,.16)' : 'rgba(40,110,120,.20)'); if (v < 4) { g.fillStyle = gr; g.fillRect(tx(a.b[0]), ty(a.b[1]), w * k, h * k); }
    if (v > 1) { g.beginPath(); rings(a.ps); stroke('rgba(255,255,255,.55)', k * (v > 2 ? 2.6 : 1.6)); }
    if (v < 4 && k > .9) { const n = Math.min(26, w * h / 90 | 0) + 3; g.beginPath(); for (let i = 0; i < n; i++) { const u = a.b[0] + w * Ground.hash(i, a.b[0] | 0, 71), q = a.b[1] + h * Ground.hash(i, a.b[1] | 0, 72), l = 1.5 + 3.4 * Ground.hash(i, 7, 73); g.moveTo(tx(u - l), ty(q)); g.quadraticCurveTo(tx(u), ty(q - l * .18), tx(u + l), ty(q)); } stroke('rgba(255,255,255,.45)', Math.max(.6, k * .16)); }
    if (v > 2 && k > 2.2) dots(a, x1, y1, v === 4 ? 'rgba(150,170,180,.42)' : 'rgba(255,255,255,.75)', v === 4 ? 1.2 : 1.7, v === 4 ? .14 : .2);
    g.restore(); g.beginPath(); rings(a.ps); stroke('#8f7f58', Math.max(.6, k * .5));
  }
  const crust = (x, y) => { const c = Math.floor(x), r = Math.floor(y); return [c + .12 + .76 * Ground.hash(c, r, 81), r + .12 + .76 * Ground.hash(c, r, 82)]; };
  /** groomed snow: a soft edge into the forest, fine combed lines, a little blue in the hollows */
  function piste(a, x1, y1) {
    g.beginPath(); rings(a.ps, true); for (const [w, al] of [[9, .25], [4.5, .45]]) stroke(`rgba(246,250,253,${al})`, k * w); g.fillStyle = '#f9fcfe'; g.fill('evenodd'); if (k < .8) return;
    g.save(); g.clip('evenodd'); for (let i = 0; i < 40; i++) { const x = a.b[0] + (a.b[2] - a.b[0]) * Ground.hash(i, 5, 98), y = a.b[1] + (a.b[3] - a.b[1]) * Ground.hash(i, 6, 98), r = (9 + 20 * Ground.hash(i, 7, 98)) * k, q = g.createRadialGradient(tx(x), ty(y), 0, tx(x), ty(y), r); q.addColorStop(0, 'rgba(196,214,232,.30)'); q.addColorStop(1, 'rgba(196,214,232,0)'); g.fillStyle = q; g.fillRect(tx(x) - r, ty(y) - r, 2 * r, 2 * r); }
    g.beginPath(); rings(a.ps, true); stroke('rgba(178,200,222,.45)', k * 2.4); g.restore();
  }
  // the small reed beds of the water works: a wet basin with a bank, open water between the clumps and reeds all over it
  function reedpond(a, x1, y1, k) {
    g.beginPath(); rings(a.ps, true); g.fillStyle = '#8f9a5c'; g.fill('evenodd'); if (k > .5) { g.lineJoin = 'round'; stroke('#7d7a4c', Math.max(.8, k * 1.5)); stroke('#a7ab6e', Math.max(.4, k * .7)); }
    if (k < .8) return;
    clipArea(a); const S = 1.15, yA = Math.floor(Math.max(a.b[1], Y0 - 3) / S), yB = Math.min(a.b[3], y1 + 3), xA = Math.floor(Math.max(a.b[0], X0 - 3) / S), xB = Math.min(a.b[2], x1 + 3);
    const wet = (x, y) => Ground.vnoise((x * .8 + y * .6) / 6 + 31, (y * .8 - x * .6) / 6 + 7) + .4 * Ground.vnoise((x * .3 - y * .95) / 2.3, (x * .95 + y * .3) / 2.3 + 5) < -.2;
    g.beginPath(); for (let y = yA; y * S < yB; y++) for (let x = xA; x * S < xB; x++) if (wet(x * S, y * S)) { const u = tx(x * S), v = ty(y * S), r = k * (1 + Ground.hash(x, y, 12) * .35); g.moveTo(u + r, v); g.arc(u, v, r, 0, 7); } g.fillStyle = '#7fb0ab'; g.fill();
    for (const m of [0, 1, 2]) { g.beginPath(); for (let y = yA; y * S < yB; y++) for (let x = xA; x * S < xB; x++) { const n = Ground.hash(x, y, 99); if ((n * 3 | 0) !== m || (wet(x * S, y * S) && n < .9)) continue; const u = tx((x + n) * S), v = ty((y + Ground.hash(y, x, 99)) * S), l = k * (.9 + n * .7), b = Math.sin(x * S * .05 + y * S * .03) * .35 + .2; g.moveTo(u, v); g.lineTo(u + l * b, v - l); g.moveTo(u + k * .3, v); g.lineTo(u + k * .3 + l * (b + .22), v - l * .8); } g.lineCap = 'round'; stroke(['#5f6f38', '#b3a85f', '#7c8c45'][m], Math.max(.5, k * .13)); }
    if (k > 2.5) { g.beginPath(); for (let y = yA; y * S < yB; y++) for (let x = xA; x * S < xB; x++) { const n = Ground.hash(x, y, 99); if (n > .3 || wet(x * S, y * S)) continue; const l = k * (.9 + n * .7), b = Math.sin(x * S * .05 + y * S * .03) * .35 + .2, u = tx((x + n) * S) + l * b, v = ty((y + Ground.hash(y, x, 99)) * S) - l; g.moveTo(u, v); g.lineTo(u + k * .05, v + k * .32); } stroke('#7a5433', Math.max(.8, k * .2)); }
    g.lineCap = 'butt'; g.restore();
  }
  function reedy(a, x1, y1) { clipArea(a); const cut = a.k === 'reedcut', S = cut ? 1.5 : 1.15; for (const m of [0, 1, 2]) { g.beginPath(); for (let y = Math.floor(Math.max(a.b[1], Y0 - 2) / S); y * S < Math.min(a.b[3], y1 + 3); y++) for (let x = Math.floor(Math.max(a.b[0], X0 - 2) / S); x * S < Math.min(a.b[2], x1 + 2); x++) { const n = Ground.hash(x, y, 99); if ((n * 3 | 0) !== m || Ground.vnoise((x * .8 + y * .6) * S / 19, (y * .8 - x * .6) * S / 19) + .45 * Ground.vnoise((x * .3 - y * .95) * S / 6.3 + 9, (x * .95 + y * .3) * S / 6.3) < (cut ? .05 : (a.b[2] - a.b[0]) * (a.b[3] - a.b[1]) < 30000 ? -.25 : .1)) continue; const u = tx((x + n) * S), v = ty((y + Ground.hash(y, x, 99)) * S), l = k * (cut ? .3 : 1.2 + n * .8), b = Math.sin(x * S * .05 + y * S * .03) * .35 + .3; g.moveTo(u, v); g.lineTo(u + l * b, v - l); } stroke(cut ? ['#b59f60', '#a48e52', '#c9b478'][m] : ['#8f8f4a', '#a89b55', '#74833f'][m], Math.max(.6, k * .16)); }
    if (!cut && k > 2) { g.fillStyle = '#d9c49a'; for (let y = Math.floor(Math.max(a.b[1], Y0 - 2) / 2.3); y * 2.3 < Math.min(a.b[3], y1 + 3); y++) for (let x = Math.floor(Math.max(a.b[0], X0 - 2) / 2.3); x * 2.3 < Math.min(a.b[2], x1 + 2); x++) { const n = Ground.hash(x, y, 100); if (n > .5 || Ground.vnoise(x * 2.3 / 17, y * 2.3 / 17) < .16) continue; g.beginPath(); g.ellipse(tx((x + n) * 2.3 + .4), ty((y + n) * 2.3 - 1.5), k * .13, k * .34, .4, 0, 7); g.fill(); } } g.restore(); }
  /** a natural salt flat: thin white crust, split into plates by the sun */
  function saltflat(a, x1, y1) {
    g.beginPath(); rings(a.ps, true); g.fillStyle = AREA.saltflat; g.fill(); g.save(); g.clip();
    g.beginPath(); rings(a.ps, true); stroke('rgba(214,196,150,.35)', k * 26); g.beginPath(); rings(a.ps, true); stroke('rgba(214,190,150,.35)', k * 11);
    for (let i = 0; i < 26; i++) { const x = a.b[0] + (a.b[2] - a.b[0]) * Ground.hash(i, 1, 83), y = a.b[1] + (a.b[3] - a.b[1]) * Ground.hash(i, 2, 83), r = 14 + 34 * Ground.hash(i, 3, 83), q = g.createRadialGradient(tx(x), ty(y), 0, tx(x), ty(y), r * k); const c = i % 3 === 0 ? '226,190,180' : i % 3 === 1 ? '255,255,255' : '206,214,214'; q.addColorStop(0, `rgba(${c},.42)`); q.addColorStop(1, `rgba(${c},0)`); g.fillStyle = q; g.fillRect(tx(x - r), ty(y - r), 2 * r * k, 2 * r * k); }
    for (const [S, m, al, w] of [[19, .3, .2, .4], [5.2, 1.1, .5, .2], [1.5, 6, .3, .06]]) {
      if (k < m) continue; const ax = Math.max(a.b[0], X0) / S - 1 | 0, ay = Math.max(a.b[1], Y0) / S - 1 | 0, bx = Math.min(a.b[2], x1) / S + 1, by = Math.min(a.b[3], y1) / S + 1; g.beginPath();
      for (let r = ay; r < by; r++) for (let c = ax; c < bx; c++) { const o = r & 1 ? .5 : 0, P = (i, j) => { const v = Ground.hash(i, j, S * 10 | 0), u = Ground.hash(j, i, S * 7 | 0); return [(i + (j & 1 ? .5 : 0) + .62 * (v - .5)) * S, (j + .62 * (u - .5)) * S]; }, p = P(c, r), q = P(c + 1, r), z = P(c + (r & 1 ? 1 : 0), r + 1); if (Ground.hash(c, r, 84) < .86) { g.moveTo(tx(p[0]), ty(p[1])); g.lineTo(tx(q[0]), ty(q[1])); } if (Ground.hash(c, r, 85) < .62) { g.moveTo(tx(p[0]), ty(p[1])); g.lineTo(tx(z[0]), ty(z[1])); } }
      stroke(`rgba(168,158,140,${al})`, Math.max(.5, k * w)); if (S < 6 && k > 2) { g.save(); g.translate(-k * .12, -k * .16); stroke('rgba(255,255,255,.8)', k * w * .8); g.restore(); }
    }
    g.restore(); g.beginPath(); rings(a.ps, true); stroke('rgba(255,255,255,.6)', Math.max(.8, k * 1.4));
  }
  /** a hand of rain water on the salt: it shows the sky */
  function mirror(a) {
    for (const [w, al] of [[13, .22], [7, .3], [2.5, .4]]) { g.beginPath(); rings(a.ps, true); stroke(`rgba(178,212,222,${al})`, k * w); }
    g.beginPath(); rings(a.ps, true); const gr = g.createLinearGradient(tx(a.b[0]), ty(a.b[1]), tx(a.b[2]), ty(a.b[3])); gr.addColorStop(0, '#cfe7ee'); gr.addColorStop(.45, '#a9d2e2'); gr.addColorStop(.75, '#c3dfe9'); gr.addColorStop(1, '#93c3d8'); g.fillStyle = gr; g.fill(); g.save(); g.clip();
    for (let i = 0; i < 9; i++) { const w = a.b[2] - a.b[0], h = a.b[3] - a.b[1], x = a.b[0] + w * Ground.hash(i, a.b[0] | 0, 86), y = a.b[1] + h * Ground.hash(i, a.b[1] | 0, 87), r = w * (.07 + .09 * Ground.hash(i, 3, 88)); for (let j = 0; j < 4; j++) { g.beginPath(); g.ellipse(tx(x + (j - 1.5) * r * .8), ty(y + (j & 1 ? -r * .12 : r * .1)), r * k * .8, r * k * .34, 0, 0, 7); g.fillStyle = 'rgba(255,255,255,.30)'; g.fill(); } }
    g.restore(); g.beginPath(); rings(a.ps, true); stroke('rgba(255,255,255,.75)', Math.max(.6, k * .5));
  }
  function blades(a, x1, y1) { g.save(); g.beginPath(); rings(a.ps, true); g.clip(); g.beginPath(); for (let y = a.b[1]; y < a.b[3]; y += 1.5) for (let x = a.b[0]; x < a.b[2]; x += 1.5) { const n = Ground.hash(x * 3 | 0, y * 3 | 0, 89); if (n > .6) continue; const u = tx(x + n * 2), v = ty(y + n), l = k * (.7 + n); g.moveTo(u, v); g.quadraticCurveTo(u + l * .5, v - l * .3, u + l, v - l * (.1 + n)); } stroke('rgba(56,110,76,.5)', Math.max(.6, k * .2)); g.restore(); }
  /** a flooded rice field inside its earth bund: young shoots in water, and the sky between them */
  function paddy(a, x1, y1) {
    const wet = a.k === 'paddyw', tall = a.k === 'paddyg';
    if (a.n === '收过的稻田') { cutfield(a); return; }
    g.beginPath(); rings(a.ps); g.fillStyle = k < .35 ? (wet ? '#a3c9c4' : tall ? '#93bf74' : '#98c2a0') : '#8dc0c9'; g.fill('evenodd'); if (k < .35) { stroke('#7f9a5c', .6); return; }
    clipArea(a); const w = a.b[2] - a.b[0], h = a.b[3] - a.b[1], c = Math.cos(a.a || 0), s = Math.sin(a.a || 0), cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2, r = Math.hypot(w, h) / 2;
    const gr = g.createLinearGradient(tx(a.b[0]), ty(a.b[1]), tx(a.b[2]), ty(a.b[3])); gr.addColorStop(0, 'rgba(236,247,246,.62)'); gr.addColorStop(.45, 'rgba(150,200,212,.10)'); gr.addColorStop(1, 'rgba(70,130,140,.34)'); g.fillStyle = gr; g.fillRect(tx(a.b[0]), ty(a.b[1]), w * k, h * k);
    g.beginPath(); for (let i = 0; i < 5; i++) { const u = a.b[0] + w * Ground.hash(i, a.b[0] | 0, 51), v = a.b[1] + h * Ground.hash(i, a.b[1] | 0, 52), l = Math.min(w, h) * (.18 + .2 * Ground.hash(i, 3, 53)); g.moveTo(tx(u - l), ty(v)); g.quadraticCurveTo(tx(u), ty(v - l * .22), tx(u + l), ty(v)); } stroke('rgba(255,255,255,.5)', Math.max(.7, k * .28));
    if (!wet || k > 2.2) {
      const S = tall ? 1.15 : 1.5, P = tall ? .7 : 1.05, col = tall ? ['#6ba84e', '#83bb5c'] : wet ? ['#8fbb6c', '#a9cb7c'] : ['#5f9f56', '#7ab45f'];
      const q = (x, y) => [(x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c], cs = [q(X0, Y0), q(x1, Y0), q(X0, y1), q(x1, y1)], u0 = Math.max(-r, Math.min(...cs.map(v => v[0])) - 2), u1 = Math.min(r, Math.max(...cs.map(v => v[0])) + 2), v0 = Math.max(-r, Math.min(...cs.map(v => v[1])) - 2), v1 = Math.min(r, Math.max(...cs.map(v => v[1])) + 2);
      if (k < 2.2) { const T = tall ? 2.4 : 3.2; g.beginPath(); for (let v = Math.ceil(v0 / T) * T; v <= v1; v += T) { g.moveTo(tx(cx + u0 * c - v * s), ty(cy + u0 * s + v * c)); g.lineTo(tx(cx + u1 * c - v * s), ty(cy + u1 * s + v * c)); } stroke(col[0], T * k * (tall ? .62 : .4), null, 'butt'); }
      else for (const m of [0, 1]) { g.beginPath(); for (let v = Math.ceil(v0 / S) * S; v <= v1; v += S) for (let u = Math.ceil(u0 / P) * P; u <= u1; u += P) { const n = Ground.hash(Math.round(u * 9), Math.round(v * 9), 54); if ((n > .5) !== !!m || (wet && n > .8)) continue; const x = tx(cx + (u + n * .2) * c - v * s), y = ty(cy + (u + n * .2) * s + v * c), l = k * (tall ? .42 : .3); g.moveTo(x, y); g.lineTo(x - l * .6, y - l); g.moveTo(x, y); g.lineTo(x, y - l * 1.2); g.moveTo(x, y); g.lineTo(x + l * .6, y - l); } stroke(col[m], Math.max(.7, k * (tall ? .2 : .13)), null, 'round'); }
    }
    g.restore(); g.beginPath(); rings(a.ps); stroke('#7b6a45', Math.max(.8, k * 1.25)); g.beginPath(); rings(a.ps); stroke('#a3bd6c', Math.max(.5, k * .8)); if (k > 3) { g.beginPath(); rings(a.ps); stroke('#c3d487', k * .2, [k * .5, k * .9], 'butt'); }
  }
  /** a rice field after the harvest: dry, golden, rows of stubble */
  function cutfield(a) {
    g.beginPath(); rings(a.ps); g.fillStyle = '#e3c983'; g.fill('evenodd'); if (k < .35) { stroke('#a08f58', .6); return; }
    clipArea(a); const w = a.b[2] - a.b[0], h = a.b[3] - a.b[1], c = Math.cos(a.a || 0), s = Math.sin(a.a || 0), cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2, r = Math.hypot(w, h) / 2, T = k < 1.6 ? 2.4 : 1.2;
    g.beginPath(); for (let v = -r; v <= r; v += T) { g.moveTo(tx(cx - r * c - v * s), ty(cy - r * s + v * c)); g.lineTo(tx(cx + r * c - v * s), ty(cy + r * s + v * c)); } stroke('rgba(158,122,58,.42)', Math.max(.5, k * .34), k > 2 ? [k * .3, k * .35] : null, 'butt');
    g.restore(); g.beginPath(); rings(a.ps); stroke('#7b6a45', Math.max(.8, k * 1.25)); g.beginPath(); rings(a.ps); stroke('#a3bd6c', Math.max(.5, k * .8)); if (k > 3) { g.beginPath(); rings(a.ps); stroke('#c3d487', k * .2, [k * .5, k * .9], 'butt'); }
  }
  /** the pool that shines at night: pale shallows, deep middle, lights drifting in the water */
  function glowpool(a, x1, y1) {
    const L = (World.bt || {}).lv || []; if (L.length) { terraces(a, L, World.bt.dam); return; }
    const edge = () => { g.beginPath(); rings(a.ps, true); }, cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2, R = Math.max(a.b[2] - a.b[0], a.b[3] - a.b[1]) / 2;
    edge(); stroke('rgba(150,240,215,.16)', k * 9); edge(); stroke('rgba(108,98,66,.7)', Math.max(1, k * 1.5)); edge(); const gr = g.createRadialGradient(tx(cx), ty(cy), 0, tx(cx), ty(cy), R * k); gr.addColorStop(0, '#2f8f9c'); gr.addColorStop(.55, '#45aab0'); gr.addColorStop(1, '#7fd0c4'); g.fillStyle = gr; g.fill('evenodd');
    g.save(); edge(); g.clip(); edge(); stroke('rgba(203,226,178,.42)', k * 11); edge(); stroke('rgba(222,226,176,.5)', k * 5); edge(); stroke('rgba(240,250,232,.6)', Math.max(.7, k * .7));
    for (let i = 0; i < 46; i++) { const x = a.b[0] + (a.b[2] - a.b[0]) * Ground.hash(i, 1, 61), y = a.b[1] + (a.b[3] - a.b[1]) * Ground.hash(i, 2, 61), q = (.3 + .9 * Ground.hash(i, 3, 61)) * k; if (k < .8 && i > 14) break; const b = g.createRadialGradient(tx(x), ty(y), 0, tx(x), ty(y), q * 3.4); b.addColorStop(0, 'rgba(232,255,226,.85)'); b.addColorStop(.25, 'rgba(170,255,226,.42)'); b.addColorStop(1, 'rgba(150,255,226,0)'); g.fillStyle = b; g.beginPath(); g.arc(tx(x), ty(y), q * 3.4, 0, 7); g.fill(); }
    if (k > 2) { g.beginPath(); for (let i = 0; i < 9; i++) { const x = a.b[0] + (a.b[2] - a.b[0]) * Ground.hash(i, 5, 62), y = a.b[1] + (a.b[3] - a.b[1]) * Ground.hash(i, 6, 62), q = 1.2 + 2.2 * Ground.hash(i, 7, 62); g.moveTo(tx(x + q), ty(y)); g.ellipse(tx(x), ty(y), q * k, q * .7 * k, 0, 0, 7); } stroke('rgba(236,255,248,.35)', k * .12); }
    g.restore();
  }
  /** seven level waters, each held by a root that has grown across; the lowest shines least, over every root runs a thin fall */
  function terraces(a, L, D) {
    const edge = () => { g.beginPath(); rings(a.ps, true); }, C = ['#7fbfb0', '#6cbab2', '#5ab3b3', '#4eadb2', '#43a5b0', '#3b9cab', '#3493a4'], Z = [...new Set(L.map(q => q.z))].sort((p, q) => p - q);
    edge(); stroke('rgba(150,240,215,.16)', k * 9); edge(); stroke('rgba(108,98,66,.7)', Math.max(1, k * 1.5)); edge(); g.fillStyle = C[3]; g.fill('evenodd'); g.save(); edge(); g.clip();
    for (const q of L) { g.beginPath(); rings(q.ps); const c = C[Z.indexOf(q.z)]; g.fillStyle = c; g.fill(); stroke(c, k * .5); }
    for (const q of L) { g.save(); g.beginPath(); rings(q.ps); g.clip(); g.beginPath(); rings(q.ps); stroke('rgba(203,240,214,.3)', k * 7); g.beginPath(); rings(q.ps); stroke('rgba(222,246,214,.32)', k * 3); g.restore(); }
    for (let i = 0; i < 90; i++) { if (k < .8 && i > 24) break; const x = a.b[0] + (a.b[2] - a.b[0]) * Ground.hash(i, 1, 61), y = a.b[1] + (a.b[3] - a.b[1]) * Ground.hash(i, 2, 61), q = (.25 + .7 * Ground.hash(i, 3, 61)) * k * (.55 + .45 * Math.min(1, (x - a.b[0]) / 60)), b = g.createRadialGradient(tx(x), ty(y), 0, tx(x), ty(y), q * 3.4); b.addColorStop(0, 'rgba(232,255,226,.85)'); b.addColorStop(.25, 'rgba(170,255,226,.42)'); b.addColorStop(1, 'rgba(150,255,226,0)'); g.fillStyle = b; g.beginPath(); g.arc(tx(x), ty(y), q * 3.4, 0, 7); g.fill(); }
    g.restore(); edge(); stroke('rgba(226,240,206,.55)', Math.max(.6, k * .5)); if (k < .4) return;
    g.save(); g.lineCap = g.lineJoin = 'round'; const T = (d, c, w, o) => { g.save(); g.translate((o || 0) * k, (o || 0) * k); g.beginPath(); soft(d); g.lineWidth = w * k; g.strokeStyle = c; g.stroke(); g.restore(); };
    for (const d of D) { T(d, 'rgba(20,60,62,.3)', 2.1, .5); T(d, '#5f4a30', 2.1); T(d, '#94805f', 1.75); T(d, '#ab9670', .7, -.3); if (k > 1.6) { let n = 0; along(d, 2.1, (x, y, dx, dy) => { const h = Ground.hash(x * 7 | 0, y * 7 | 0, 5); n++; if (h < .45) { g.fillStyle = h < .2 ? 'rgba(126,158,84,.9)' : 'rgba(104,140,78,.85)'; g.beginPath(); g.ellipse(tx(x), ty(y), (.5 + h) * k, .42 * k, Math.atan2(dy, dx), 0, 7); g.fill(); } else if (h > .72) { g.beginPath(); for (const o of [-.35, 0, .35]) { g.moveTo(tx(x - dy * 1.1 + dx * o), ty(y + dx * 1.1 + dy * o)); g.lineTo(tx(x + dy * 1.5 + dx * o), ty(y - dx * 1.5 + dy * o)); } stroke('rgba(240,255,248,.8)', k * .16); } }); } }
    g.restore();
  }
  /** channels: grassy banks, then earth, then water, so every branch opens cleanly into the next */
  const CW = { canal: 3.2, ditch: 1.25, drain: 1.7, notch: .7, rill: 1.7, stream: 3 };
  /** All standing and running water on land is one surface. First every bank, then every bed in one colour, so nothing shows where two waters meet. */
  function water(wat, ar, lines_, x1, y1, fades, land) {
    const walled = ar.filter(a => a.k === 'moat' || a.k === 'canalw').flatMap(a => a.ps.map(q => ({ r: q.r, b: q.b, c: a.k === 'moat' ? '#6fb3b5' : '#72bcce' })));
    const small = ar.filter(a => a.k === 'water').flatMap(a => a.ps.map(q => ({ r: q.r, b: q.b, m: a.m, s: a.s }))), L = lines_.filter(l => CW[l.k]), one = (w, c, a, lw) => { g.beginPath(); rings(w, true); stroke(c, lw); }; if (!wat.length && !small.length && !L.length && !walled.length && !fades.length) return;
    const each = (f, m) => { if (!L.length || k < .12) return; for (const t in CW) { if (k < m[t]) continue; const q = L.filter(l => l.k === t); if (!q.length) continue; g.beginPath(); for (const l of q) l.p.length > 8 ? soft(l.p, false) : poly(l.p, false); f(CW[t], t); } }, M = { canal: 0, stream: 0, drain: .3, rill: .3, ditch: .4, notch: 1.4 };
    const bank = (list, lw, al) => { for (const t of [0, 1, 2]) { const q = list.filter(w => (w.s || 0) === t); if (q.length) { g.beginPath(); rings(q, true); stroke(`rgba(${BANK[t]},${al})`, lw); } } };
    const off = f => { g.save(); g.beginPath(); g.rect(-9, -9, (x1 - X0) * k + 18, (y1 - Y0) * k + 18); rings(land, true); g.clip('evenodd'); f(); g.restore(); };      // only where the coast is open
    if (k > .5 && L.length) { g.save(); g.beginPath(); rings(land, true); rings(ar.filter(a => /^brine/.test(a.k)).flatMap(a => a.ps.map(q => ({ r: q.r, b: q.b }))), true); g.clip('evenodd'); each((w, t) => stroke('#8fae5f', (w + 2.2) * k), { canal: 0, stream: 0, drain: 0, rill: 0, ditch: 0, notch: 9e9 }); each(w => stroke('#8a7550', (w + .8) * k), M); g.restore(); }      // a bank ends where the salt pond or the sea begins
    if (fades.length) { g.save(); g.beginPath(); rings(land, true); g.clip(); } if (k > .9) bank(wat, k * 4.4, .16); if (k > 2) bank(small, k * 2.2, .15); if (fades.length) g.restore();
    if (k > .5) for (const f of fades) { const m = f.m; g.save(); g.beginPath(); rings(f.w || f.ps, true); g.clip(); g.beginPath(); rings(land, true); const mx = m[2] - m[0], my = m[3] - m[1], ml = Math.hypot(mx, my) * k, qx = tx(m[0] - mx * .8), qy = ty(m[1] - my * .8), rg = g.createRadialGradient(qx, qy, ml * .8, qx, qy, ml * 1.35); for (let i = 0; i <= 8; i++) { const t = i / 8; rg.addColorStop(t, `rgba(${f.c ? '141,135,122' : BANK[0]},${((f.c ? 1 : .55) * (1 - t * t * (3 - 2 * t))).toFixed(3)})`); } stroke(rg, k * (f.c ? 2.2 : 1.5)); g.restore(); }
    if (fades.length) { g.save(); g.beginPath(); rings(land, true); g.clip(); } bank(wat, Math.max(1, k * 1.5), .55); bank(small, Math.max(.6, k * .75), .6); if (fades.length) g.restore();      // no bank where there is no ground
    each((w, t) => stroke('#72bcce', Math.max(t === 'canal' || t === 'stream' ? 1.1 : .6, w * k)), M);
    if (k > 1.2) flow(L, x1, y1);
    g.fillStyle = '#72bcce'; for (const q of [wat, small]) for (const w of q) { g.beginPath(); rings([w], true); g.fill('evenodd'); }
    for (const c of ['#72bcce', '#6fb3b5']) { const q = walled.filter(w => w.c === c); if (q.length) { g.beginPath(); rings(q); g.fillStyle = c; g.fill(); } }
    if (fades.length) off(() => { for (const f of fades) { g.fillStyle = plume(f.m, '114,188,206'); g.beginPath(); if (f.c) rings(f.ps, true); else { const m = f.m, R = Math.hypot(m[2] - m[0], m[3] - m[1]) * 1.31 * k; g.arc(tx(m[0] * 1.3 - m[2] * .3), ty(m[1] * 1.3 - m[3] * .3), R, 0, 7); } g.fill(); } });      // in the open sea it thins out to all sides, no cut edge
    if (k > 1.5) { for (const w of wat) ripples(w.b, x1, y1, [w]); for (const a of small) ripples(a.b, x1, y1, [a]); for (const a of walled) ripples(a.b, x1, y1, [a]); }
    if (k > 1.6) for (const l of L) { if (l.k === 'notch') continue; const h = CW[l.k] / 2 + .55; g.beginPath(); along(l.p, 1.5, (x, y, dx, dy) => { if (x < X0 - 3 || y < Y0 - 3 || x > x1 + 3 || y > y1 + 3) return; const n = Ground.hash(x * 7 | 0, y * 7 | 0, 57), sd = n > .5 ? 1 : -1; if (n > .32 && n < .62) return; const a = x - dy * h * sd, b = y + dx * h * sd, m = .35 + .45 * n; for (const u of [-.3, 0, .3]) { g.moveTo(tx(a + u * .4), ty(b)); g.lineTo(tx(a + u), ty(b - m)); } }); stroke('#6f9448', Math.max(.6, k * .12)); }
  }
  /** short soft lines that lie along the current, never in a regular beat */
  function flow(L, x1, y1) {
    g.beginPath(); for (const l of L) { const w = CW[l.k]; if (l.k === 'notch' || (l.k === 'ditch' && k < 2)) continue; along(l.p, w > 2 ? 4.3 : 6.1, (x, y, dx, dy) => { if (x < X0 - 5 || y < Y0 - 5 || x > x1 + 5 || y > y1 + 5) return; const n = Ground.hash(x * 5 | 0, y * 5 | 0, 58), m = Ground.hash(x * 5 | 0, y * 5 | 0, 59); if (n > .6) return; const o = (m - .5) * w * .62, q = .5 + 1.5 * m, a = x - dy * o, b = y + dx * o; g.moveTo(tx(a - dx * q), ty(b - dy * q)); g.quadraticCurveTo(tx(a - dy * .16), ty(b + dx * .16), tx(a + dx * q), ty(b + dy * q)); }); }
    stroke('rgba(255,255,255,.42)', Math.max(.6, k * .12));
  }
  let surf, sandc = null;
  const BANK = ['92,96,70', '150,172,190', '150,116,72'];      // grass and earth, ice, sand
  /** the end of a glacier: a tongue of old ice with cracks across it */
  function glacier(a) {
    const cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2; g.save(); g.translate(k * 1.6, k * 2.2); g.beginPath(); rings(a.ps, true); g.fillStyle = 'rgba(70,96,124,.35)'; g.fill(); g.restore();
    g.beginPath(); rings(a.ps, true); const l = g.createLinearGradient(tx(a.b[0]), ty(a.b[1]), tx(a.b[2]), ty(a.b[3])); l.addColorStop(0, '#f3f9fb'); l.addColorStop(.6, '#cfe4ee'); l.addColorStop(1, '#a9cfe0'); g.fillStyle = l; g.fill(); stroke('#8fb6ca', Math.max(.7, k * .6)); if (k < .8) return;
    g.save(); g.beginPath(); rings(a.ps, true); g.clip(); g.beginPath(); const R = Math.max(a.b[2] - a.b[0], a.b[3] - a.b[1]) * .6; for (let i = 0; i < 17; i++) { const u = a.a || 0, d = (i / 16 - .5) * 2 * R, x = cx + Math.cos(u) * d, y = cy + Math.sin(u) * d, w = R * (.25 + .4 * Ground.hash(i, 1, 71)), q = (Ground.hash(i, 2, 71) - .5) * R * .7; g.moveTo(tx(x - Math.sin(u) * (q - w)), ty(y + Math.cos(u) * (q - w))); g.quadraticCurveTo(tx(x - Math.sin(u) * q + Math.cos(u) * 5), ty(y + Math.cos(u) * q + Math.sin(u) * 5), tx(x - Math.sin(u) * (q + w)), ty(y + Math.cos(u) * (q + w))); } stroke('rgba(96,150,182,.75)', k * .5); g.restore();
  }
  /** thin roots that reach down into the pool */
  function rootlets(list) { for (const l of list) { if (l.k !== 'rootlet' || k < .6) continue; const p = l.p, n = p.length / 2; for (const [c, f, o] of [['rgba(35,34,30,.25)', 1.1, .7], ['#5c442f', 1, 0], ['#8a6a49', .72, 0], ['rgba(203,166,120,.7)', .16, -.12]]) for (let i = 0; i + 1 < n; i++) { const w = (2.6 * (1 - i / n) + .3) * Math.min(1, .35 + i / 4); g.beginPath(); g.moveTo(tx(p[i * 2] + o), ty(p[i * 2 + 1] + o)); g.lineTo(tx(p[i * 2 + 2] + o), ty(p[i * 2 + 3] + o)); stroke(c, w * f * k); } } }
  function dots(a, x1, y1, col, step, r) {
    clipArea(a); g.fillStyle = col; const ax = Math.max(a.b[0], X0 - 2), ay = Math.max(a.b[1], Y0 - 2), bx = Math.min(a.b[2], x1 + 2), by = Math.min(a.b[3], y1 + 2);
    for (let y = Math.floor(ay / step); y * step < by; y++) for (let x = Math.floor(ax / step); x * step < bx; x++) { const h = Ground.hash(x, y, 8); if (h > .7) continue; if (k > 4.5 && r > .29) { g.beginPath(); for (let j = 0; j < 5; j++) { const u = Ground.hash(x * 7 + j, y, 41), v = Ground.hash(x, y * 7 + j, 42), q = r * k * (.16 + .26 * Ground.hash(x + j, y + j, 43)), X = tx((x + Ground.hash(x, y, 10)) * step + (u - .5) * r * 3), Y = ty((y + h) * step + (v - .5) * r * 3); g.moveTo(X + q, Y); g.ellipse(X, Y, q, q * (.6 + .35 * u), u * 3, 0, 6.3); } g.fill(); continue; } g.beginPath(); g.arc(tx((x + Ground.hash(x, y, 10)) * step), ty((y + h) * step), r * k * (.6 + h), 0, 7); g.fill(); }
    g.restore();
  }
  /** dressed stone: a darker face to the water, a pale coping, then paving */
  // a walk along the sea: a wall with a coping on the water side only, a low kerb on the land side, a stone ramp down to the sand at each end
  /** the rock face of a sea cliff, seen from above: dark foot, lit ledges, cracks across, turf hanging over the top */
  function cliffFace(cl, line, x0, y0, x1, y1) {
    if (!cl.length) return;
    g.save(); g.lineJoin = 'round'; g.lineCap = 'round';
    for (const [w, c] of [[25, 'rgba(96,110,64,.20)'], [21, 'rgba(120,112,92,.55)'], [18, '#a79c88'], [13.5, '#938877'], [8.5, '#80766a'], [4, '#696157']]) { g.beginPath(); cl.forEach(line); stroke(c, k * w); }
    if (k > .3) {                                            // the rim is ragged: spurs of rock run up into the turf
      const each = (S, f) => { for (const c of cl) { let acc = 0; for (let i = 2; i < c.p.length; i += 2) { const ax = c.p[i - 2], ay = c.p[i - 1], L = Math.hypot(c.p[i] - ax, c.p[i + 1] - ay); if (L < .01) continue; const ux = (c.p[i] - ax) / L, uy = (c.p[i + 1] - ay) / L; for (; acc < L; acc += S) { const x = ax + ux * acc, y = ay + uy * acc; if (x > x0 - 20 && x < x1 + 20 && y > y0 - 20 && y < y1 + 20) f(x, y, ux, uy, Ground.hash(Math.round(x * 2), Math.round(y * 2), 41), Ground.hash(Math.round(x * 2), Math.round(y * 2), 42)); } acc -= L; } } };
      for (const [col, o, q] of [['rgba(120,112,92,.5)', 9.2, 1], ['#a79c88', 7.2, 1], ['#938877', 4.6, .8]]) { g.beginPath(); each(4.2, (x, y, u, v, h, h2) => { for (const s of [1, -1]) { const n = o + h * 4.2 * q, r = (1.3 + h2 * 3) * q, X = tx(x - v * s * n), Y = ty(y + u * s * n); g.moveTo(X + r * k * 1.5, Y); g.ellipse(X, Y, r * k * 1.5, r * k, Math.atan2(v, u) + (h2 - .5), 0, 7); } }); g.fillStyle = col; g.fill(); }
    }
    if (k > .7) {
      const S = 3.2; g.beginPath(); const lit = [], rocks = [];
      for (const c of cl) { let acc = 0; for (let i = 2; i < c.p.length; i += 2) {
        const ax = c.p[i - 2], ay = c.p[i - 1], bx = c.p[i], by = c.p[i + 1], L = Math.hypot(bx - ax, by - ay); if (L < .01) continue; const ux = (bx - ax) / L, uy = (by - ay) / L;
        for (; acc < L; acc += S) { const x = ax + ux * acc, y = ay + uy * acc; if (x < x0 - 14 || x > x1 + 14 || y < y0 - 14 || y > y1 + 14) continue;
          const h = Ground.hash(Math.round(x * 3), Math.round(y * 3), 31), h2 = Ground.hash(Math.round(x * 3), Math.round(y * 3), 32), n0 = 1 + h * 3, n1 = n0 + 3 + h2 * 5;
          for (const s of [1, -1]) { const nx = -uy * s, ny = ux * s, sk = (h2 - .5) * 2.4; g.moveTo(tx(x + nx * n0), ty(y + ny * n0)); g.lineTo(tx(x + nx * (n0 + n1) / 2 + ux * sk), ty(y + ny * (n0 + n1) / 2 + uy * sk)); g.lineTo(tx(x + nx * n1), ty(y + ny * n1)); if (h > .45) lit.push([x + nx * (4.5 + h2 * 4), y + ny * (4.5 + h2 * 4), ux, uy, 1.2 + h * 2]); if (h2 > .72) rocks.push([x + nx * 1.4, y + ny * 1.4, .7 + h * 1.1]); } }
        acc -= L; } }
      stroke('rgba(66,58,50,.34)', Math.max(.6, k * .28)); g.beginPath(); for (const [x, y, u, v, l] of lit) { g.moveTo(tx(x - u * l), ty(y - v * l)); g.lineTo(tx(x + u * l), ty(y + v * l)); } stroke('rgba(222,212,190,.55)', Math.max(.6, k * .5));
      g.beginPath(); for (const [x, y, r] of rocks) { g.moveTo(tx(x) + r * k, ty(y)); g.ellipse(tx(x), ty(y), r * k, r * k * .8, x, 0, 7); } g.fillStyle = '#8d8375'; g.fill(); stroke('rgba(60,54,48,.4)', Math.max(.5, k * .15));
    }
    g.restore();
  }
  function shoreWalk(a, x1, y1) {
    const line = q => { g.beginPath(); for (let i = 0; i < q.length; i += 2) i ? g.lineTo(tx(q[i]), ty(q[i + 1])) : g.moveTo(tx(q[0]), ty(q[1])); }, W = (c, w, d) => { g.strokeStyle = c; g.lineWidth = w; g.lineCap = 'round'; g.lineJoin = 'round'; g.setLineDash(d || []); g.stroke(); g.setLineDash([]); };
    g.save(); g.translate(k * .9, k * 1.1); for (const q of a.wl) { line(q); W('rgba(20,50,70,.26)', k * 2.2); } g.restore();
    for (const [x, y, t] of a.rp || []) {                                                        // the ramp
      g.save(); g.translate(tx(x), ty(y)); g.rotate(t); const L = 8.6 * k, w = 2.72 * k; g.beginPath(); g.moveTo(-1.4 * k, -w); g.lineTo(L - 2.2 * k, -w); g.quadraticCurveTo(L, -w, L, -w * .2); g.lineTo(L, w * .2); g.quadraticCurveTo(L, w, L - 2.2 * k, w); g.lineTo(-1.4 * k, w); g.closePath();
      const f = g.createLinearGradient(0, 0, L + k, 0); f.addColorStop(0, '#c9c1b0'); f.addColorStop(.72, '#d3c8ad'); f.addColorStop(1, 'rgba(226,212,172,0)'); g.fillStyle = f; g.fill();
      if (k > 1.5) { g.beginPath(); for (let i = 3.2; i < 7.6; i += .72) { const h = w * .97; g.moveTo(i * k, -h); g.lineTo(i * k, h); } g.strokeStyle = 'rgba(120,108,88,.38)'; g.lineWidth = Math.max(.5, k * .1); g.stroke(); } g.restore(); }
    g.beginPath(); rings(a.ps); g.fillStyle = AREA.quay; g.fill('evenodd'); pave(a, x1, y1); g.beginPath(); rings(a.ps); stroke('#aea590', Math.max(.5, k * .16));
    for (const q of a.wl) { line(q); W('#6f695c', Math.max(1.2, k * 1.05)); line(q); W('#d9d3c4', Math.max(.6, k * .62)); if (k > 2.4) { line(q); g.lineCap = 'butt'; g.strokeStyle = 'rgba(110,100,84,.6)'; g.lineWidth = k * .62; g.setLineDash([k * .1, k * 1.6]); g.stroke(); g.setLineDash([]); } }
  }
  function quay(a, x1, y1) { if (a.wl) return shoreWalk(a, x1, y1); g.save(); g.translate(k * 1.2, k * 1.5); g.beginPath(); rings(a.ps); g.fillStyle = 'rgba(20,50,70,.28)'; g.fill(); g.restore(); g.beginPath(); rings(a.ps); stroke('#7b7466', Math.max(1, k * 1.7)); g.beginPath(); rings(a.ps); g.fillStyle = AREA.quay; g.fill('evenodd'); pave(a, x1, y1); g.save(); g.beginPath(); rings(a.ps); g.clip(); stroke('#dcd6c8', Math.max(.8, k * 1.9)); if (k > 2.4) { g.beginPath(); rings(a.ps); stroke('rgba(110,100,84,.55)', k * 1.9, [k * .12, k * 1.7], 'butt'); } g.restore(); g.beginPath(); rings(a.ps); stroke('#8d8576', Math.max(.6, k * .22)); }
  // ---- piers and small quays: one deck, boards that follow every arm, piles, stone courses, floats
  const DK = [['#cfa36c', '#a97b45', '#7a5630'], ['#b9af9b', '#938a78', '#6b6457'], ['#8f7053', '#6b513a', '#453425'], ['#bb7f58', '#93593a', '#66402a'], ['#b8b1a2', '#8f887a', '#6a6458'], ['#c9c6bc', '#a09c91', '#77736a'], ['#d2c680', '#a79a55', '#7a7040'], ['#c2cbcb', '#7f8c90', '#4f5b60'], ['#efe3c8', '#cdbd99', '#a08f6c'], ['#b8b4a8', '#918d82', '#6f6b62'], ['#bfc6c6', '#7f8a8d', '#525c60']];
  // piers, moles and dams: joined ones look like one structure
  function piers(ar, x1, y1) {
    const size = a => { if (a.pz === undefined) { let v = 0; const r = a.ps[0].r[0]; const n = r.length; if (typeof r[0] === 'number') for (let i = 0; i < n; i += 2) { const j = (i + 2) % n; v += r[i] * r[j + 1] - r[j] * r[i + 1]; } else for (let i = 0; i < n; i++) { const q = r[(i + 1) % n]; v += r[i][0] * q[1] - q[0] * r[i][1]; } a.pz = Math.abs(v / 2); } return a.pz; };
    const P = ar.filter(a => !a.dk && (a.k === 'pier' || a.k === 'mole' || a.k === 'dam')).sort((a, b) => size(a) - size(b) || a.b[0] - b.b[0]); if (!P.length) return;
    const D = ar.filter(d => d.k === 'deck' || d.k === 'quay'), hit = (a, d) => a.b[0] < d.b[2] && a.b[2] > d.b[0] && a.b[1] < d.b[3] && a.b[3] > d.b[1];
    const keep = a => { g.save(); if (a.k === 'dam') return; for (const d of D) if (hit(a, d)) { g.beginPath(); g.rect(-60, -60, g.canvas.width + 120, g.canvas.height + 120); rings(d.ps); g.clip('evenodd'); } };
    for (const a of P) { keep(a); g.translate(k * 1.1, k * 1.3); g.beginPath(); rings(a.ps); g.fillStyle = 'rgba(20,50,70,.25)'; g.fill(); g.restore(); }
    for (const a of P) { keep(a); g.beginPath(); rings(a.ps); stroke(a.k === 'pier' ? '#7f5a30' : '#77705f', Math.max(1, k * .5)); g.restore(); }
    for (const a of P) { keep(a); g.beginPath(); rings(a.ps); g.fillStyle = AREA[a.k]; g.fill('evenodd'); if (a.k !== 'dam') pave(a, x1, y1); g.restore(); }
  }
  function dock(a, x1, y1) {
    const [m, v, arms] = a.dk, [c0, c1, c2] = DK[m], wood = m < 4 || m === 6 || m === 10, solid = m === 4 || m === 5 || m === 8, H = Ground.hash;
    const hi = solid ? 1.5 : 1; g.save(); g.translate(k * 1.1 * hi, k * 1.3 * hi); g.beginPath(); rings(a.ps); g.fillStyle = 'rgba(20,50,70,.25)'; g.fill('evenodd'); g.restore();
    if (k > 1.6) { const q = a.dk[3], r = m === 7 ? .36 : m === 10 ? .32 : m === 6 ? .16 : .27;                    // piles stand under both edges and show a little; foam where they enter the water
      for (const [dx, dy, e, c] of [[0, 0, .34, 'rgba(255,255,255,.34)'], [.2, .26, 0, 'rgba(20,40,56,.4)'], [0, 0, 0, c2], [-.05, -.05, -r * .5, c1]]) { g.beginPath(); for (let i = 0; i < q.length; i += 2) { const x = tx(q[i] + dx), y = ty(q[i + 1] + dy); g.moveTo(x + (r + e) * k, y); g.arc(x, y, (r + e) * k, 0, 7); } g.fillStyle = c; g.fill(); } }
    if (solid) { g.beginPath(); rings(a.ps); stroke('rgba(255,255,255,.4)', Math.max(1, k * 1.5)); g.beginPath(); rings(a.ps); stroke('#56604f', Math.max(1, k * .8)); }
    g.beginPath(); rings(a.ps); g.fillStyle = c0; g.fill('evenodd');
    g.save(); g.beginPath(); rings(a.ps, true); g.clip('evenodd');
    for (let z = arms.length - 1; z >= 0; z--) {
      const q = arms[z], w = q[0] / 2, P = []; for (let i = 1; i + 1 < q.length; i += 2) P.push([q[i], q[i + 1]]);
      for (let i = 0; i + 1 < P.length; i++) {
        const [ax, ay] = P[i], [bx, by] = P[i + 1], L = Math.hypot(bx - ax, by - ay) || 1, ux = (bx - ax) / L, uy = (by - ay) / L, cut = (j, sgn) => { const o = P[j]; if (!o) return [0, 0]; const t = Math.hypot(...o.map((e, h) => e - P[sgn < 0 ? i : i + 1][h])) || 1, e = sgn < 0 ? [(P[i][0] - o[0]) / t, (P[i][1] - o[1]) / t] : [(o[0] - P[i + 1][0]) / t, (o[1] - P[i + 1][1]) / t], cr = ux * e[1] - uy * e[0], d = 1 + ux * e[0] + uy * e[1], f = d > .2 ? cr / d : 0; return [f, 1]; };
        const s0 = cut(i - 1, -1)[0], s1 = cut(i + 2, 1)[0], pt = (u, vv) => [tx(ax + ux * u - uy * vv), ty(ay + uy * u + ux * vv)], quad = (u0, u1, v0, v1) => { g.moveTo(...pt(u0, v0)); g.lineTo(...pt(u1, v0)); g.lineTo(...pt(u1, v1)); g.lineTo(...pt(u0, v1)); g.closePath(); };
        g.save(); g.beginPath(); { const A = pt(s0 * -w * -1 * -1, -w), B = pt(s0 * w * -1 * -1, w); g.moveTo(...pt(i ? s0 * -w : -1, -w - .1)); g.lineTo(...pt(i + 2 < P.length ? L - s1 * -w : L + 1, -w - .1)); g.lineTo(...pt(i + 2 < P.length ? L - s1 * w : L + 1, w + .1)); g.lineTo(...pt(i ? s0 * w : -1, w + .1)); g.closePath(); } g.clip(); g.beginPath(); quad(-w - 1, L + w + 1, -w - .2, w + .2); g.fillStyle = c0; g.fill();
        if (wood) {
          const b = m === 6 ? .16 : m === 10 ? .5 : .3, st = k * b < 1.7 ? (k * .9 < 2 ? 0 : .9) : b; if (st) {
            if (st === b) for (const [sh, th] of [['rgba(255,240,205,.16)', .26], ['rgba(60,36,14,.13)', .72]]) { g.beginPath(); for (let u = -w - 1; u < L + w + 1; u += b) { const h = H(Math.round(u / b), v + z * 7 + i, 41); if (sh[5] === '2' ? h < th : h > th) quad(u, u + b, -w, w); } g.fillStyle = sh; g.fill(); }
            g.beginPath(); for (let u = -Math.ceil((w + 1) / st) * st; u < L + w + 1; u += st) { g.moveTo(...pt(u, -w)); g.lineTo(...pt(u, w)); } stroke(m === 10 ? 'rgba(60,72,78,.32)' : 'rgba(70,42,16,.34)', Math.max(.5, k * .035), null, 'butt');
            if (k > 13 && m !== 6) { g.beginPath(); for (let u = 0; u < L; u += b) for (const s of [-1, 1]) { const o = pt(u + b / 2, s * (w - .42)); g.moveTo(o[0] + k * .025, o[1]); g.arc(o[0], o[1], k * .025, 0, 7); } g.fillStyle = 'rgba(50,36,24,.6)'; g.fill(); } }
        } else if (m === 7) { const n = Math.max(1, Math.round(L / 6)); g.beginPath(); for (let j = 1; j < n; j++) { g.moveTo(...pt(L * j / n, -w)); g.lineTo(...pt(L * j / n, w)); } stroke('#3f4a4f', Math.max(1, k * .22), null, 'butt'); if (k > 4) { g.beginPath(); for (let u = 0; u < L; u += .6) { g.moveTo(...pt(u, -w)); g.lineTo(...pt(u, w)); } stroke('rgba(60,76,82,.18)', k * .05, null, 'butt'); } }
        else if (m === 9) { for (let j = 0; j < 14; j++) { g.beginPath(); quad(L * j / 14, L * (j + .5) / 14, -w, w); g.fillStyle = 'rgba(80,78,66,.14)'; g.fill(); } const o = pt(L * .45, 0), e = pt(L, 0), gr = g.createLinearGradient(o[0], o[1], e[0], e[1]); gr.addColorStop(0, 'rgba(96,170,178,0)'); gr.addColorStop(1, 'rgba(96,170,178,.85)'); g.beginPath(); quad(0, L + 1, -w, w); g.fillStyle = gr; g.fill(); }
        else {                                                             // stone and concrete: courses with broken joints
          const sv = m === 5 ? 4 : m === 8 ? .9 : 1.05, su = m === 5 ? 5 : m === 8 ? 1.5 : 1.9; if (k * sv > 4) {
            if (m !== 5) for (let r = 0, y = -w; y < w; y += sv, r++) for (let u = -w - 1 - (r % 2) * su / 2, j = 0; u < L + w; u += su, j++) { const h = H(j, r + z * 9, 57 + v); if (h > .3 && h < .72) continue; g.beginPath(); quad(u, u + su, y, y + sv); g.fillStyle = h > .5 ? 'rgba(255,250,235,.17)' : 'rgba(70,62,50,.11)'; g.fill(); }
            g.beginPath(); for (let r = 0, y = -w; y < w; y += sv, r++) { g.moveTo(...pt(-w - 1, y)); g.lineTo(...pt(L + w + 1, y)); for (let u = -w - 1 - (m === 5 ? 0 : (r % 2) * su / 2); u < L + w; u += su) { g.moveTo(...pt(u, y)); g.lineTo(...pt(u, y + sv)); } } stroke(m === 8 ? 'rgba(150,126,84,.4)' : 'rgba(84,76,62,.34)', Math.max(.5, k * .05), null, 'butt'); }
        }
        g.restore();
      }
    }
    const eg = solid ? Math.max(1, k * 1.3) : Math.max(.8, k * .5); g.beginPath(); rings(a.ps); stroke(solid ? c0 : c1, eg); if (solid && k > 2.4) { g.beginPath(); rings(a.ps); stroke('rgba(255,252,240,.35)', k * 1.3); g.beginPath(); rings(a.ps); stroke('rgba(84,76,62,.5)', k * 1.3, [k * .06, k * 1.4], 'butt'); if (m === 5) { g.beginPath(); rings(a.ps); stroke('#e6b93c', k * .2, [k * 1.2, k * .8], 'butt'); } }
    g.restore(); g.beginPath(); rings(a.ps); stroke(c2, Math.max(.7, k * .12));
    if (m === 5 && k > 3) { g.beginPath(); rings(a.ps); stroke('rgba(38,36,36,.85)', k * .34, [k * .34, k * 3.4], 'round'); }
    if (a.gt) for (const q of a.gt) {                              // a way comes on here: no kerb, only the joint between the two pavings
      const ln = () => { g.beginPath(); for (let i = 0; i < q.length; i += 2) g[i ? 'lineTo' : 'moveTo'](tx(q[i]), ty(q[i + 1])); };
      ln(); stroke(c0, k * (solid ? 1.62 : .56), null, 'butt'); if (k > 2.4) { ln(); stroke('rgba(84,76,62,.4)', Math.max(.6, k * .07), null, 'butt'); }
    }
  }
  /** loose rocks that break the waves */
  function riprap(a, x1, y1) { g.beginPath(); rings(a.ps, true); g.save(); g.globalAlpha = .35; stroke('#e9f7f8', k * 5); g.restore(); if (k < .9) { g.fillStyle = AREA.riprap; g.fill(); return; } g.save(); g.fillStyle = 'rgba(70,110,122,.38)'; g.fill(); g.clip(); const S = 2.5; for (let y = Math.floor(Math.max(a.b[1], Y0 - 3) / S); y * S < Math.min(a.b[3], y1 + 3); y++) for (let x = Math.floor(Math.max(a.b[0], X0 - 3) / S); x * S < Math.min(a.b[2], x1 + 3); x++) { const n = Ground.hash(x, y, 91), m = Ground.hash(x, y, 92), r = k * (1.05 + .75 * n), u = tx((x + m * .7) * S), v = ty((y + n * .7) * S); g.fillStyle = 'rgba(30,36,44,.3)'; stone(u + r * .2, v + r * .24, r, n, m); g.fillStyle = ['#a59e92', '#b7b0a3', '#928b80', '#c2bbad'][(m * 4) | 0]; stone(u, v, r, n, m); } g.restore(); }
  function stone(u, v, r, n, m) { g.beginPath(); for (let i = 0; i < 6; i++) { const t = i * 1.047 + m * 3, q = r * (.78 + .3 * ((n * 7 + i * .37) % 1)); i ? g.lineTo(u + Math.cos(t) * q, v + Math.sin(t) * q * .85) : g.moveTo(u + Math.cos(t) * q, v + Math.sin(t) * q * .85); } g.closePath(); g.fill(); }
  function ripples(b, x1, y1, ps) {
    g.save(); g.beginPath(); rings(ps, true); g.clip(); g.beginPath(); const S = k > 5 ? 5 : 11, ax = Math.max(b[0], X0 - S), ay = Math.max(b[1], Y0 - S), bx = Math.min(b[2], x1 + S), by = Math.min(b[3], y1 + S);
    for (let y = Math.floor(ay / S); y * S < by; y++) for (let x = Math.floor(ax / S); x * S < bx; x++) { const h = Ground.hash(x, y, 12); if (h > .45) continue; const px = (x + h) * S, py = (y + Ground.hash(x, y, 13)) * S, l = S * .32; g.moveTo(tx(px), ty(py)); g.quadraticCurveTo(tx(px + l * .5), ty(py - l * .28), tx(px + l), ty(py)); }
    stroke('rgba(255,255,255,.42)', Math.max(.7, k * .14)); g.restore();
  }
  // ---- roads
  const RS = { hw: ['#8a5a2b', '#f6bf5b', 1.6, .02], ramp: ['#8a5a2b', '#f6bf5b', 1.2, .2], main: ['#8f7d60', '#ffe3a0', 1.4, .045], street: ['#a18d6c', '#fbf4e2', 1.1, .3], rural: ['#8e7a5c', '#fffaf0', 1.1, .045], lane: ['#a18d6c', '#fbf4e2', .8, .42], ped: ['#a5795a', '#e6bf9c', .9, .42], alley: ['#a88460', '#e7c9a2', .6, .7], path: ['#b08d63', '#e3c596', .5, .8], steps: ['#9a8f7a', '#efe7d6', .7, .5], trail: ['#b39468', '#cfb283', .3, .10], track: ['#a6936c', '#e8dcb8', .7, .14] };
  const ORDER = ['trail', 'track', 'path', 'ped', 'alley', 'lane', 'steps', 'rural', 'street', 'ramp', 'main', 'hw'];
  const minW = { hw: 2.3, main: 1.5, rural: 1.0, street: 1 };
  const rw = r => Math.max(r.w * k, k < .5 ? (minW[r.c] || .7) * Math.min(1, .55 + k) * (k < .12 ? .9 : 1) : .7);
  /** a bank or a cutting beside the rails: full width in the middle, running out to the width of the track at both ends */
  function bankend(b, w, w0, col, fr, fz, off = 0) {
    const p = [b[0], b[1]], s = [0]; let d = 0; for (let i = 2; i < b.length; i += 2) { const x = b[i - 2], y = b[i - 1], h = Math.hypot(b[i] - x, b[i + 1] - y), m = Math.max(1, Math.ceil(h / 5)); for (let j = 1; j <= m; j++) { p.push(x + (b[i] - x) * j / m, y + (b[i + 1] - y) * j / m); s.push(d + h * j / m); } d += h; }
    const T = Math.min(26, d * .4) || 1, L = [], R = [];
    for (let i = 0; i < p.length; i += 2) { const a = Math.max(0, i - 2), z = Math.min(p.length - 2, i + 2), dx = p[z] - p[a], dy = p[z + 1] - p[a + 1], l = Math.hypot(dx, dy) || 1, q = Math.min(1, fr === 1 ? 1 : s[i / 2] / (fr ? Math.min(T, 9) : T), fz === 1 ? 1 : (d - s[i / 2]) / (fz ? Math.min(T, 9) : T)), h = (w0 + (w - w0) * q * q * (3 - 2 * q)) / 2, z9 = off * q; L.push([tx(p[i] - dy / l * h + z9 * .57), ty(p[i + 1] + dx / l * h + z9 * .82)]); R.unshift([tx(p[i] + dy / l * h + z9 * .57), ty(p[i + 1] - dx / l * h + z9 * .82)]); }
    g.beginPath(); L.concat(R).forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fillStyle = col; g.fill();
  }
  /** earth beside the rails in thin layers, nothing at the foot and full at the top, darker away from the sun: no lines, no edge */
  function softbank(b, w, w0, col, al, e0, e1, off) { const n = Math.max(4, Math.min(12, Math.round(1.3 * k))), a = 1 - Math.pow(1 - al, 1 / n); for (let j = 0; j < n; j++) bankend(b, w + (w0 + .6 - w) * j / n, w0, `rgba(${col},${a})`, e0, e1, off); }
  /** the shadow of a deck falls to its side only, never onto the road that runs on from its end */
  function shade(b, ox, oy) {                              // near its ends the deck comes down to the ground, and so its shadow comes in to it
    const p = [b[0], b[1]], s = [0], o = []; let d = 0;
    for (let i = 2; i < b.length; i += 2) { const x = b[i - 2], y = b[i - 1], h = Math.hypot(b[i] - x, b[i + 1] - y), m = Math.max(1, Math.ceil(h / 14)); for (let j = 1; j <= m; j++) { p.push(x + (b[i] - x) * j / m, y + (b[i + 1] - y) * j / m); s.push(d + h * j / m); } d += h; }
    const T = Math.min(80, d * .42) || 1;
    for (let i = 0; i < p.length; i += 2) { const a = Math.max(0, i - 2), z = Math.min(p.length - 2, i + 2), dx = p[z] - p[a], dy = p[z + 1] - p[a + 1], l = Math.hypot(dx, dy) || 1, q = Math.min(1, s[i / 2] / T, (d - s[i / 2]) / T), n = (-dy * ox + dx * oy) / l * q * q * (3 - 2 * q); o.push(p[i] - dy / l * n, p[i + 1] + dx / l * n); }
    return o;
  }
  function castdeck(b, ox, oy, w, c) {                      // the shadow of a deck: as wide as the deck, square to it at both ends, so that no corner of it falls on the road before the bridge
    const o = shade(b, 0, 0), q = shade(b, ox, oy), n = o.length, L = [], R = [];
    for (let i = 0; i < n; i += 2) { const a = Math.max(0, i - 2), z = Math.min(n - 2, i + 2), dx = o[z] - o[a], dy = o[z + 1] - o[a + 1], l = Math.hypot(dx, dy) || 1, h = w / 2 / k; L.push(tx(q[i] - dy / l * h), ty(q[i + 1] + dx / l * h)); R.push(tx(q[i] + dy / l * h), ty(q[i + 1] - dx / l * h)); }
    g.beginPath(); for (let i = 0; i < n; i += 2) i ? g.lineTo(L[i], L[i + 1]) : g.moveTo(L[i], L[i + 1]); for (let i = n - 2; i >= 0; i -= 2) g.lineTo(R[i], R[i + 1]); g.closePath(); g.fillStyle = c; g.fill();
  }
  function overpass(list) {                                  // the road goes over the rails: deck with parapets, and its shadow
    if (k < .3) return;
    const dk = k > 1.2 ? list.filter(r => r.od && r.od.length) : [];
    if (dk.length) {
      const O = () => { g.beginPath(); for (const r of dk) for (const q of r.od) for (const c of q.r) poly(c, true); };
      g.save(); g.beginPath(); g.rect(-9, -9, PX + 18, PX + 18); for (const r of dk) for (const q of r.od) for (const c of q.r) poly(c, true); g.clip('evenodd'); for (const r of dk) for (const b of r.ov) castdeck(b, 2.2, 2.6, rw(r) + k * 3, 'rgba(38,40,58,.28)'); g.restore();
      O(); g.fillStyle = '#d4d3cb'; g.fill(); g.save(); O(); g.clip(); surface(); g.restore();
      for (const r of dk) for (const l of r.op) { g.save(); g.translate(k * .3, k * .36); g.beginPath(); poly(l, false); stroke('rgba(40,36,48,.25)', k * .8, null, 'butt'); g.restore(); g.beginPath(); poly(l, false); stroke('#6b5a48', k * .95, null, 'butt'); g.beginPath(); poly(l, false); stroke('#ddd3bf', k * .5, null, 'butt'); if (k > 5) { g.beginPath(); poly(l, false); stroke('rgba(90,76,60,.5)', k * .5, [k * .06, k * 1.44], 'butt'); } }
    }
    for (const r of list) if (!dk.includes(r)) for (const b of r.ov) { const w = rw(r); if (!CARS[r.c] && k >= .7) { castdeck(b, 1.9, 2.2, w + k * .9, 'rgba(38,40,58,.24)'); footdecks([[b, { w: r.w, c: 'path' }]]); continue; } castdeck(b, 2.4, 2.8, w + k * 2, 'rgba(38,40,58,.26)'); bridge(b, w, r); if (r.c === 'hw' && k > 1) { path(b, true); stroke('#fff7df', k * .18, [k * 4, k * 4], 'butt'); } }
  }
  // ---- one joined surface: the material is fixed to the ground, not to each road, so it can never lie on itself
  const TEX = {};
  /** a square of ground, 12 m wide, that repeats without a seam */
  function texture(kind, k) {
    const key = kind + k.toFixed(3); if (TEX[key]) return TEX[key]; const S = 12, n = Math.max(24, Math.min(1100, Math.round(S * k))), q = n / S, c = document.createElement('canvas'); c.width = c.height = n; const t = c.getContext('2d'), H = Ground.hash;
    const wrap = (x, y, r, f) => { for (const a of x < r ? [0, S] : x > S - r ? [0, -S] : [0]) for (const b of y < r ? [0, S] : y > S - r ? [0, -S] : [0]) f(x + a, y + b); };
    if (kind[0] === '~') Pave.tile(t, q, JSON.parse(kind.slice(1)));
    else if (kind[0] === '@') { const [z, f] = kind.slice(1).split('/'); Pave.tile(t, q, PAVE.r[z].s[f]); }
    else if (kind[0] === 'a') {                                          // asphalt: fine grit
      t.fillStyle = kind.slice(1); t.fillRect(0, 0, n, n); if (q > 5) for (let i = 0; i < 620; i++) { const x = H(i, 1, 201) * S, y = H(i, 2, 201) * S, r = .035 + .05 * H(i, 3, 201); t.fillStyle = i % 3 ? 'rgba(60,66,66,.13)' : 'rgba(255,255,250,.3)'; wrap(x, y, r, (u, v) => { t.beginPath(); t.arc(u * q, v * q, Math.max(.5, r * q), 0, 7); t.fill(); }); }
    } else if (kind === 'cob') {                                    // setts in staggered courses
      t.fillStyle = q > 4 ? '#e3d8c0' : '#f4ecd8'; t.fillRect(0, 0, n, n); if (q > 4) { const h = .6, C = ['#f8f1df', '#f5edd9', '#faf4e5', '#f1e8d2']; for (let j = 0; j < S / h; j++) for (let i = 0; i < 15; i++) { const w = .8, x = (i + (j % 2) * .5) * w, y = j * h, a = H(i, j, 202), b = H(i, j, 203); t.fillStyle = C[a * 4 | 0]; for (const o of x + w > S ? [0, -S] : [0]) { t.beginPath(); t.roundRect((x + o + .045 + a * .03) * q, (y + .045 + b * .03) * q, (w - .12) * q, (h - .12) * q, .13 * q); t.fill(); } } }
    } else if (kind === 'brick') {                                  // paths for people: brick laid in pairs, turned by turns
      t.fillStyle = q > 5 ? '#d2ab7e' : '#e6c69c'; t.fillRect(0, 0, n, n); if (q > 5) { const C = ['#e8caa1', '#e4c398', '#ebcfa9', '#dfbb8e']; for (let j = 0; j < 20; j++) for (let i = 0; i < 20; i++) for (let m = 0; m < 2; m++) { t.fillStyle = C[H(i, j, 204 + m) * 4 | 0]; const x = i * .6, y = j * .6, g_ = .03; (i + j) % 2 ? t.fillRect((x + g_) * q, (y + m * .3 + g_) * q, (.6 - 2 * g_) * q, (.3 - 2 * g_) * q) : t.fillRect((x + m * .3 + g_) * q, (y + g_) * q, (.3 - 2 * g_) * q, (.6 - 2 * g_) * q); } }
    } else {                                                        // pavement: slabs of one metre in two tones, as in the game
      t.fillStyle = '#e9dec5'; t.fillRect(0, 0, n, n); if (q > 3) { for (let j = 0; j < 12; j++) for (let i = 0; i < 12; i++) { t.fillStyle = (i + j) % 2 ? '#ebe0c8' : '#e6d9bf'; t.fillRect(i * q, j * q, q + 1, q + 1); } t.strokeStyle = 'rgba(190,172,138,.6)'; t.lineWidth = Math.max(.6, q * .035); t.beginPath(); for (let i = 0; i <= 12; i++) { t.moveTo(i * q, 0); t.lineTo(i * q, n); t.moveTo(0, i * q); t.lineTo(n, i * q); } t.stroke(); }
    }
    return TEX[key] = { c, n };
  }
  function fillTex(kind) { const T = texture(kind, k), p = g.createPattern(T.c, 'repeat'), s = 12 * k / T.n; p.setTransform(new DOMMatrix([s, 0, 0, s, -((X0 % 12) * k), -((Y0 % 12) * k)])); g.fillStyle = p; }
  const mats = () => { const t = Math.max(0, Math.min(1, (k - 1.6) / 2)); return t <= 0 ? { 5: '#f6bf5b', 4: '#ffe3a0', 3: '#f3efe2', 2: '#fbf4e2' } : { 5: '#c2c4bb', 4: '#cbccc2', 3: '#d3d3c8', 2: '#fbf4e2' }; };
  function surface(under) {
    const m = 2, q = i => i.query(X0 - m, Y0 - m, X0 + PX / k + m, Y0 + PX / k + m), M = q(World.i_sfm), L = q(World.i_sfl), F = q(World.i_sff), C = mats();
    const P = ps => { g.beginPath(); for (const p of ps) for (const r of p.r) poly(r, true); }, lines = (t, col, w, dash) => { const a = L.filter(l => l.t === t); if (!a.length) return; g.beginPath(); for (const l of a) poly(l.p, false); stroke(col, w, dash, dash || t === 'bo' || t === 'mo' || t === 'fl' ? 'butt' : 'round'); };
    const byZ = l => { const o = new Map(); for (const p of l) o.has(p.z) ? o.get(p.z).push(p) : o.set(p.z, [p]); return o; }, lay = (z, f) => { if (k > 2.2) fillTex('@' + z + '/' + f); else { g.fillStyle = Pave.mean(PAVE.r[z].s[f][3]); } g.fill(); };
    const K = q(World.i_sfw); if (K.length) { P(K); if (F.length) { P(F); stroke('#a98a62', Math.max(1, k * .22)); P(K); } stroke('#a99c80', Math.max(1, k * .24)); for (const [z, ps] of byZ(K)) { P(ps); lay(z, 3); } }
    if (F.length) { if (!K.length) { P(F); stroke('#a98a62', Math.max(1, k * .22)); } for (const [z, ps] of byZ(F)) { P(ps); lay(z, 4); } }
    if (k > 2.2) for (const j of q(World.i_sfs)) { const G = g.createLinearGradient(tx(j.x), ty(j.y), tx(j.x + j.dx * 7), ty(j.y + j.dy * 7)), col = Pave.mean(PAVE.r[j.z].s[4][3]); g.save(); g.beginPath(); poly(j.p, true); g.clip(); const n = /^#/.test(col) ? [1, 3, 5].map(i => parseInt(col.slice(i, i + 2), 16)).join() : (col.match(/[\d.]+/g) || [200, 180, 150]).slice(0, 3).join(); G.addColorStop(0, `rgba(${n},1)`); G.addColorStop(1, `rgba(${n},0)`); g.fillStyle = G; g.fill(); g.restore(); }
    if (k > 1.2) for (const j of q(World.i_tj)) {                 // a path runs into a trail or a field track: one outline round both, and one colour fades into the other
      const n = j.c === 'trail' ? '207,178,131' : '232,220,184', G = g.createRadialGradient(tx(j.x), ty(j.y), j.a * k, tx(j.x), ty(j.y), j.w * k); G.addColorStop(0, `rgba(${n},1)`); G.addColorStop(1, `rgba(${n},0)`);
      g.beginPath(); for (const l of j.l) poly(l, false); stroke(j.c === 'trail' ? '#b39468' : '#a6936c', Math.max(1, k * .24)); g.beginPath(); for (const r of j.g) poly(r, true); g.fillStyle = G; g.fill('evenodd');
    }
    if (k > 1.6 && World.i_yj) for (const j of q(World.i_yj)) {     // the end of a track runs out into the ground of the yard
      const c = AREA[j.k] || '#d8d0b8', n = [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)).join(), R = j.w / 2 + .45, d = Math.max(.6, Math.min(3.6, j.s * .75)), u = j.f ? Math.max(0, j.s - 2.6) : 0, v = j.f ? j.s + j.w * .3 : d, X = z => tx(j.x + (j.ex - j.x) / j.s * z), Z = z => ty(j.y + (j.ey - j.y) / j.s * z), G = g.createLinearGradient(X(u), Z(u), X(v), Z(v));
      g.save(); g.beginPath(); for (const q of j.r) for (const r of q.r) poly(r, true); g.clip('evenodd'); for (const [t, v] of [[0, 0], [.3, .2], [.7, .8], [1, 1]]) G.addColorStop(t, `rgba(${n},${v})`); g.beginPath(); poly(j.l, false); stroke(G, R * 2 * k); g.restore();
    }
    lines('ed', '#8f8168', Math.max(1.2, k * .34)); lines('pa', 'rgba(40,44,56,.3)', Math.max(2, k * 1.5));
    for (const c of [1, 2, 3, 4, 5]) for (const [z, ps] of byZ(M.filter(p => p.m === c))) {      // lane, street, town asphalt, main road, highway; each in the material of its region
      P(ps); if (k < 1.6 || c === 5) { if (k > 1.6) fillTex('a' + C[c]); else g.fillStyle = C[c] || C[2]; g.fill(); } else lay(z, c === 1 ? 2 : c === 2 ? 1 : c === 3 && PAVE.r[z].s[1][0] === '柏油' ? 1 : 0);
    }
    if (k >= 1.6 && World.i_own) for (const o of q(World.i_own)) { P([o]); if (k > 2.2) fillTex('~' + JSON.stringify(o.s)); else g.fillStyle = Pave.mean(o.s[3]); g.fill(); }      // a street with paving of its own
    if (k >= 1.6) for (const z of World.sfb || []) {              // two towns, one road: their asphalts run into each other
      if (z.b[2] < X0 || z.b[0] > X0 + PX / k || z.b[3] < Y0 || z.b[1] > Y0 + PX / k) continue;
      const G = g.createLinearGradient(tx(z.x), ty(z.y), tx(z.x + z.dx * 16), ty(z.y + z.dy * 16)), n = [1, 3, 5].map(i => parseInt(z.c.slice(i, i + 2), 16)).join(); G.addColorStop(0, `rgba(${n},.5)`); G.addColorStop(1, `rgba(${n},0)`); g.beginPath(); poly(z.p, true); g.fillStyle = G; g.fill();
    }
    if (k > 1 && k <= 2.2) lines('bo', '#d2cab7', k * 1.1);
    if (k > 2.2) { lines('ed', '#d9cfb6', Math.max(1, k * .2)); if (k > 6) lines('ed', 'rgba(140,124,94,.6)', k * .2, [k * .05, k * .95]); lines('bo', '#8d8472', k * 1.16); lines('bo', '#d2cab7', k * 1.04, [k * .4, k * .05]); if (k > 4) lines('bo', '#8d8472', k * .05); lines('fl', '#9c9483', k * .5); lines('fl', '#ddd7c8', k * .42, k > 5 ? [k * .95, k * .05] : undefined); lines('mo', '#a39a86', k * .5); lines('mo', '#c9c1ae', k * .42, [k * .56, k * .04]); }
    if (k > 1.3) { const w = Math.max(.7, k * .14), c = k > 1.6 ? 'rgba(255,253,244,.95)' : 'rgba(190,150,80,.75)'; lines('m', c, w, [k * 2.4, k * 2.4]); lines('h', c, w * 1.1, [k * 4, k * 4]); lines('e', c, w); if (k > 2.2) lines('r', c, w, [k * 1.6, k * 2.6]); }
    lines('pa', '#5b4a3a', Math.max(1.6, k * .7)); lines('pa', '#d9ceb8', Math.max(.8, k * .4));
  }
  const CARS = { hw: 1, ramp: 1, main: 1, street: 1, rural: 1, lane: 1 };
  function roads(list) {
    if (k > .5) for (const r of list) for (const b of r.oa) {       // the bank under a ramp: nothing at the foot, broad and high at the bridge
      const e = r.ov.length ? r.ov.flatMap(o => [[o[0], o[1]], [o[o.length - 2], o[o.length - 1]]]) : r.oa.filter(o => o !== b).flatMap(o => [[o[0], o[1]], [o[o.length - 2], o[o.length - 1]]]), far = (x, y) => Math.min(...e.map(q => Math.hypot(q[0] - x, q[1] - y))), N = b.length, up = !e.length || far(b[N - 2], b[N - 1]) < far(b[0], b[1]), Q = up ? b : (() => { const o = []; for (let j = N - 2; j >= 0; j -= 2) o.push(b[j], b[j + 1]); return o; })();
      const S = []; along(Q, 1.4, (x, y, dx, dy) => S.push([x, y, -dy, dx])); if (S.length < 3) continue; const n = S.length - 1, band = (a0, a1, c) => { g.beginPath(); S.forEach((q, j) => { const w = a0 + (a1 - a0) * Math.pow(j / n, .8); g.lineTo(tx(q[0] + q[2] * w), ty(q[1] + q[3] * w)); }); for (let j = n; j >= 0; j--) { const q = S[j], w = a0 + (a1 - a0) * Math.pow(j / n, .8); g.lineTo(tx(q[0] - q[2] * w), ty(q[1] - q[3] * w)); } g.closePath(); g.fillStyle = c; g.fill(); };
      const h = r.w / 2, foot = !CARS[r.c], W = foot ? 3.1 : 4; const N9 = Math.max(4, Math.min(12, Math.round(1.4 * k))), soft = (c, al, z) => { const a = 1 - Math.pow(1 - al, 1 / N9); g.save(); g.translate(k * .57 * z, k * .82 * z); for (let j = 0; j < N9; j++) band(h + .1, h + .3 + (W + .5) * (1 - j / N9), `rgba(${c},${a})`); g.restore(); };
      soft('176,190,134', .85, 0); soft('62,72,40', .36, 1); soft('236,240,196', .3, -.9);      // no lines on the slope: only light and shade
      const q = S[n], w = h + W - .3; g.beginPath(); g.moveTo(tx(q[0] + q[2] * w), ty(q[1] + q[3] * w)); g.lineTo(tx(q[0] - q[2] * w), ty(q[1] - q[3] * w)); stroke('#6f6a5e', Math.max(1, k * 1.1), null, 'butt'); g.beginPath(); g.moveTo(tx(q[0] + q[2] * w), ty(q[1] + q[3] * w)); g.lineTo(tx(q[0] - q[2] * w), ty(q[1] - q[3] * w)); stroke('#cfc7b4', Math.max(.6, k * .75), null, 'butt');       // the stone wall that ends the bank
      if (foot) (r._ramp = r._ramp || []).push(S);
    }
    const by = {}; for (const r of list) (by[r.c] = by[r.c] || []).push(r);
    for (const r of list) if (r.tn.length && k > RS[r.c]?.[3]) for (const t of r.tn) { path(t, true); stroke('rgba(120,90,50,.55)', rw(r), [6, 5], 'butt'); }
    const one = k > .7 && World.sfm, vis = ORDER.filter(c => by[c] && k >= RS[c][3] && !(one && (CARS[c] || c === 'path' || c === 'ped' || c === 'alley')));
    const noT = r => r.tn.length ? null : r.p;
    const jk = k > .7 ? World.i_jk.query(X0 - 2, Y0 - 2, X0 + PX / k + 2, Y0 + PX / k + 2) : [];
    for (const pass of [0, 1]) for (const c of vis) {
      const [cas, fil, cw] = RS[c]; if (!pass && !cas) continue;
      if (c === 'trail' && k < 1.2) { if (pass) { g.beginPath(); for (const r of by[c]) soft2(r.p); stroke('#7a5a3a', Math.max(1, k * 1.1), [2, 3.4], 'butt'); } continue; }
      const S = new Map(), J = jk.filter(j => j.c === c), cl = Math.max(1.1, Math.min(cw * k * .5, 3.2)) * 1.3;
      for (const r of by[c]) { const w = (c === 'trail' ? Math.max(1.4, r.w * k * .85) : rw(r)).toFixed(2); if (!S.has(w)) S.set(w, []); S.get(w).push(r); }
      if (J.length) { g.beginPath(); for (const j of J) rings(j.ps); if (!pass) stroke(cas, cl); }
      for (const [w, rs] of S) {
        const W = pass ? +w : +w + cl, col = pass ? fil : cas;
        g.beginPath(); for (const r of rs) if (c === 'trail' && r.br.some(b => b.t && b.t !== 7)) for (const p of r.pc || (r.pc = split(r))) poly(p); else soft2(way(r)); stroke(col, W, null, 'butt');
        g.beginPath(); for (const r of rs) { const p = r.p, n = p.length, e = r.e || [-1, -1]; if (e[0] < 0) { g.moveTo(tx(p[0]) + W / 2, ty(p[1])); g.arc(tx(p[0]), ty(p[1]), W / 2, 0, 7); } if (e[1] < 0) { g.moveTo(tx(p[n - 2]) + W / 2, ty(p[n - 1])); g.arc(tx(p[n - 2]), ty(p[n - 1]), W / 2, 0, 7); } } g.fillStyle = col; g.fill();
      }
      if (pass && J.length) { g.beginPath(); for (const j of J) rings(j.ps); g.fillStyle = fil; g.fill('evenodd'); stroke(fil, Math.max(.7, k * .22)); }
      if (pass && k > 1.8) detail(by[c]);
    }
    if (one) { for (const r of list) if (CARS[r.c]) r.br.forEach((b, i) => { const L = Math.hypot(b[b.length - 2] - b[0], b[b.length - 1] - b[1]); if ((r.pr || [])[i] || L >= 88) bridge(b, rw(r), r, (r.pr || [])[i]); }); surface(); }
    if (k > .3) stonepath(list);
    else if (k > .3) for (const r of list) if (r.tp && RS[r.c] && k >= RS[r.c][3]) for (const t of r.tp) taper(t[0], t[1], r, t[2]);
    if (k > .8 && by.ghost) for (const r of by.ghost) { path(r.p); stroke('rgba(122,85,160,.75)', Math.max(1.5, k * .4), [Math.max(1, k * .5), Math.max(6, k * 1.6)]); }
    if (k > 1.1) for (const r of list) if (!CARS[r.c]) for (const t of r.st) { const h = (r.c === 'trail' ? Math.max(1.5, r.w * .85) : Math.max(r.w, 1.6)) / 2; if (!t.sm) { t.sm = 1; t.cv = curve(t); } const t0 = t; g.beginPath(); g.save(); poly(t0.cv); const T = r.c === 'trail'; stroke(T ? '#a98a5c' : '#b9ab8c', h * 2 * k + 1.4, null, 'butt'); g.beginPath(); poly(t0.cv); stroke(T ? '#cfae7c' : '#e6dcc4', h * 2 * k, null, 'butt'); g.beginPath(); along(t0.cv, T ? 2.1 : k > 3 ? .8 : 1.4, (x, y, dx, dy) => { g.moveTo(tx(x - dy * h), ty(y + dx * h)); g.lineTo(tx(x + dy * h), ty(y - dx * h)); }); stroke(T ? '#7a5636' : 'rgba(112,92,62,.62)', Math.max(.6, k * (T ? .3 : .14)), null, 'butt'); g.restore(); }   // on a mountain trail the steps are logs, so that nobody takes them for a zebra crossing; steep bits are steps
    if (k > .8) for (const r of list) if (r._ramp) {                 // the way up to a foot bridge: a paved ramp with ribs, a handrail on both sides
      const h = Math.max(1.3, r.w / 2); for (const S of r._ramp) { const n = S.length - 1, line = (o, c, w) => { g.beginPath(); S.forEach(q => g.lineTo(tx(q[0] + q[2] * o), ty(q[1] + q[3] * o))); stroke(c, w, null, 'butt'); }; line(0, '#8f8672', (h * 2 + .3) * k); line(0, '#ddd3bc', h * 2 * k);
        if (k > 1.6) { g.beginPath(); S.forEach((q, j) => { if (j % (k > 4 ? 1 : 2)) return; g.moveTo(tx(q[0] + q[2] * h), ty(q[1] + q[3] * h)); g.lineTo(tx(q[0] - q[2] * h), ty(q[1] - q[3] * h)); }); stroke('rgba(110,98,74,.5)', k * .1, null, 'butt'); }
        for (const e of [-1, 1]) { line(e * (h + .05), '#4f5a56', Math.max(.8, k * .16)); if (k > 3) { g.fillStyle = '#39423f'; S.forEach((q, j) => { if (j % 2) return; g.beginPath(); g.arc(tx(q[0] + q[2] * h * e), ty(q[1] + q[3] * h * e), k * .13, 0, 7); g.fill(); }); } }
        if (k > 3) for (let j = 4; j < n; j += 8) { const q = S[j], p = S[j - 1], a = Math.atan2(q[1] - p[1], q[0] - p[0]); g.save(); g.translate(tx(q[0]), ty(q[1])); g.rotate(a); g.beginPath(); g.moveTo(-.5 * k, -.45 * k); g.lineTo(.1 * k, 0); g.lineTo(-.5 * k, .45 * k); stroke('rgba(255,252,240,.95)', k * .16); g.restore(); } } r._ramp = null; }
    const foot = []; for (const r of list) if (r.br.length && k > .16 && !(one && CARS[r.c]) && RS[r.c] && k >= RS[r.c][3]) r.br.forEach((b, i) => b.t ? crossing(b, r) : CARS[r.c] || r.n === '红栏桥' || k < .7 ? r.c !== 'trail' && bridge(b, rw(r), r, (r.pr || [])[i]) : foot.push([b, r])); footdecks(foot);
  }
  /** the paths of 精灵森林: trodden earth with river stones, no slabs */
  const MUD = new Set(['月光小径', '苔径', '萤火小径', '沿池小路', '苔石小径']);
  function stonepath(list) {
    const L = list.filter(r => MUD.has(r.n) && !CARS[r.c]); if (!L.length) return; g.save(); g.lineCap = 'round';
    for (const [c, f] of [['#7d8054', .5], ['#9a9468', 0], ['rgba(178,170,124,.55)', -1.4]]) { g.beginPath(); for (const r of L) soft2(r.p); g.lineWidth = Math.max(1, (L[0].w + f) * k); g.strokeStyle = c; g.stroke(); }
    if (k > 1.8) for (const r of L) along(r.p, .62, (x, y, dx, dy) => { if (x < X0 - 5 || y < Y0 - 5 || (x - X0) * k > PX + 40 || (y - Y0) * k > PX + 40) return; const u = x * 13 | 0, v = y * 13 | 0;
      for (let i = 0; i < 3; i++) { const h = Ground.hash(u, v, 11 + i), o = (Ground.hash(u, v, 31 + i) - .5) * (r.w - .5), q = .13 + .3 * h * h, e = (Ground.hash(u, v, 51 + i) - .5) * .5, X = tx(x - dy * o + dx * e), Y = ty(y + dx * o + dy * e), A = h * 6; if (h < .3 || k < 3 && q < .2) continue;
        g.fillStyle = 'rgba(58,56,36,.35)'; g.beginPath(); g.ellipse(X + k * .05, Y + k * .07, q * 1.12 * k, q * .82 * k, A, 0, 7); g.fill(); g.fillStyle = ['#b4b6a0', '#9aa088', '#c4bfa6'][(h * 97 | 0) % 3]; g.beginPath(); g.ellipse(X, Y, q * k, q * .72 * k, A, 0, 7); g.fill(); } });
    g.restore();
  }
  /** where a highway turns into a street: width and colour change little by little */
  function taper(p, w0, r, c0) {
    const hex = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), mix = (a, b, t) => 'rgb(' + hex(a).map((v, i) => Math.round(v + (hex(b)[i] - v) * t)) + ')', A = RS[c0 || 'hw'], B = RS[r.c], q = [];
    let n = 0; along(p, 1.5, (x, y, dx, dy) => { q.push([x, y, dx, dy]); n++; }); if (n < 4) return;
    q.unshift([p[0], p[1], q[0][2], q[0][3]]);
    for (const pass of [0, 1]) for (let i = 0; i + 1 < q.length; i++) { const t = i / (q.length - 2), e = t * t * (3 - 2 * t), a = q[i], b = q[i + 1], w = (w0 + (r.w - w0) * e) * k, cw = Math.max(1.1, Math.min((pass ? 0 : A[2] + (B[2] - A[2]) * e) * k * .5, 3.2)) * 1.3; g.beginPath(); const e0 = i ? .3 : pass ? .6 : 0, e1 = i + 2 < q.length ? .3 : pass ? .6 : 0; g.moveTo(tx(a[0] - a[2] * e0), ty(a[1] - a[3] * e0)); g.lineTo(tx(b[0] + b[2] * e1), ty(b[1] + b[3] * e1)); stroke(mix(pass ? A[1] : A[0], pass ? B[1] : B[0], e), pass ? w : w + cw, null, 'butt'); }
  }
  /** the line of a road, cut back where it ends flush with another */
  function way(r) {
    if (!r.e || !(r.e[0] > 0 || r.e[1] > 0)) return r.p; if (r.cp) return r.cp;
    const cut = (p, d) => { p = Array.from(p); while (p.length > 4) { const l = Math.hypot(p[2] - p[0], p[3] - p[1]); if (l > d) { p[0] += (p[2] - p[0]) * d / l; p[1] += (p[3] - p[1]) * d / l; break; } d -= l; p.splice(0, 2); } return p; }, rev = p => { const o = []; for (let i = p.length - 2; i >= 0; i -= 2) o.push(p[i], p[i + 1]); return o; };
    let p = r.p; if (r.e[0] > 0) p = cut(p, r.e[0]); if (r.e[1] > 0) p = rev(cut(rev(p), r.e[1])); return r.cp = p;
  }
  /** a trail in pieces, without the stretches where it lies on a bridge or on stepping stones */
  const split = r => { const q = curve(r.p), o = []; let c = []; const hid = (x, y) => r.br.some(b => { if (!b.t || b.t === 7) return false; const A = [b[0], b[1]], Z = [b[b.length - 2], b[b.length - 1]], dx = Z[0] - A[0], dy = Z[1] - A[1], l = Math.hypot(dx, dy) || 1, u = ((x - A[0]) * dx + (y - A[1]) * dy) / l, v = Math.abs((x - A[0]) * dy - (y - A[1]) * dx) / l; const e = b.t === 1 ? 1.3 : .15; return u > e && u < l - e && v < 3; }); along([q[0], q[1], ...q.slice(2)], .5, (x, y) => { if (hid(x, y)) { if (c.length > 2) o.push(c); c = []; } else c.push(x, y); }); if (c.length > 2) o.push(c); return o; };
  /** the points of the curve that soft() draws */
  const curve = p => { const n = p.length / 2; if (n < 5) return p; const o = [p[0], p[1]]; let x = p[0], y = p[1]; for (let i = 1; i < n - 1; i++) { const e = i === n - 2, X = e ? p[n * 2 - 2] : (p[i * 2] + p[i * 2 + 2]) / 2, Y = e ? p[n * 2 - 1] : (p[i * 2 + 1] + p[i * 2 + 3]) / 2; for (const t of [.25, .5, .75, 1]) o.push((1 - t) * (1 - t) * x + 2 * t * (1 - t) * p[i * 2] + t * t * X, (1 - t) * (1 - t) * y + 2 * t * (1 - t) * p[i * 2 + 1] + t * t * Y); x = X; y = Y; } return o; };
  const soft2 = p => p.length > 8 ? soft(p, false) : poly(p, false);
  const at = (b, t) => { const n = b.length / 2 - 1, u = Math.max(0, Math.min(n - 1e-6, t * n)), i = Math.floor(u), f = u - i; return [b[i * 2] + (b[i * 2 + 2] - b[i * 2]) * f, b[i * 2 + 1] + (b[i * 2 + 3] - b[i * 2 + 1]) * f]; };
  /** the many ways over a stream: 1 stepping stones 2 plank 3 timber bridge 4 boardwalk 5 living roots 6 rope bridge 7 ford 8 red bridge 9 stone slab */
  function crossing(b, r) {
    const A = at(b, 0), Z = at(b, 1), L = Math.hypot(Z[0] - A[0], Z[1] - A[1]) || 1, a = Math.atan2(Z[1] - A[1], Z[0] - A[0]), S = Ground.hash(A[0] | 0, A[1] | 0, 81), t = b.t; if (k < .9) { if (k < .3) return; path(b); stroke({ 1: '#a9a294', 5: '#6b5638', 7: '#cdbf9c', 8: '#c0453a', 9: '#b9b2a4' }[t] || '#9a7247', Math.max(1.6, k * 2.2), null, 'butt'); return; }
    g.save(); g.translate(tx(A[0]), ty(A[1])); g.rotate(a); g.scale(k, k); const H = Ground.hash, W = r.c === 'track' ? 1.7 : r.c === 'lane' ? 2.1 : r.c === 'trail' || r.c === 'path' && t !== 4 ? Math.max(1.1, r.w * .5) : t === 4 ? .85 : 1.1, box = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(x, y, w, h); }, el = (x, y, u, v, c, q) => { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, u, v, q || 0, 0, 7); g.fill(); };
    if (t === 6 && L > 40) Canyon.rope(g, L, k);
    else if (t === 1) for (let x = .7, i = 0; x < L; x += 1.02 + .25 * H(i, 1, S * 99 | 0), i++) { const y = (H(i, 2, S * 99 | 0) - .5) * .5, u = .44 + .13 * H(i, 3, 5); el(x + .1, y + .16, u, u * .8, 'rgba(30,60,72,.4)', i); el(x, y, u, u * .8, i % 2 ? '#aaa396' : '#bab3a5', i); el(x - .08, y - .08, u * .55, u * .4, '#cfc9bc', i); }
    else if (t === 2) { const m = Math.max(2, Math.round(W * 2 / .47)); box(.2, -W + .35, L, W * 2, 'rgba(30,50,60,.3)'); for (let i = 0; i < m; i++) box(-.3, -W + i * W * 2 / m, L + .6, W * 2 / m - .06, i % 2 ? '#94693f' : '#a87d4f'); box(.1, -W, .28, W * 2, '#6e4c2e'); box(L - .4, -W, .28, W * 2, '#6e4c2e'); }
    else if (t === 7) { g.globalAlpha = .75; el(L / 2, 0, L * .62, W * 1.5, '#cfc3a4'); g.globalAlpha = 1; for (let i = 0; i < 26; i++) el(L * H(i, 1, 82), (H(i, 2, 82) - .5) * W * 2.6, .16 + .2 * H(i, 3, 82), .15 + .12 * H(i, 4, 82), i % 3 ? '#a9a08c' : '#ddd3ba'); for (const y of [-.75, .75]) box(0, y - .2, L, .4, 'rgba(114,170,186,.5)'); }
    else if (t === 9) { box(.3, -W + .5, L, W * 2, 'rgba(30,50,60,.3)'); const n = Math.max(2, Math.round(L / 1.5)); for (let i = 0; i < n; i++) box(i * L / n, -W, L / n - .07, W * 2, i % 2 ? '#c2baab' : '#b3ab9b'); box(0, -W - .3, L, .34, '#928a7b'); box(0, W - .04, L, .34, '#928a7b'); }
    else if (t === 5) {
      const n = L > 24 ? 2 : 0; for (let i = 1; i <= n; i++) { const x = L * i / (n + 1); el(x + .8, .9, 4.6, 3.4, 'rgba(30,60,72,.3)'); el(x, 0, 4.5, 3.3, '#8d9a6a'); el(x - .4, -.4, 3.4, 2.3, '#a4b57a'); for (let j = 0; j < 5; j++) el(x + Math.cos(j * 1.26 + i) * 3.6, Math.sin(j * 1.26 + i) * 2.7, .7 + .3 * H(i, j, 83), .55, j % 2 ? '#9a9486' : '#b1ab9d'); }
      g.lineCap = 'round'; const arc = (o, m, c, w) => { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); for (let i = 0; i <= 40; i++) { const u = i / 40, x = -2 + (L + 4) * u, y = o * (1 + .9 * Math.pow(Math.abs(u - .5) * 2, 3)) + m * Math.sin(u * L * .33 + o * 3); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); };
      g.save(); g.translate(.6, .9); arc(0, .2, 'rgba(28,46,48,.35)', 3); g.restore(); arc(-.5, .25, '#57432d', 1.25); arc(.5, -.25, '#6a5135', 1.25); arc(0, .35, '#7f6443', 1); for (const s of [-1, 1]) { arc(s * 1.55, .2 * s, '#4c3a27', .5); arc(s * 1.75, -.25 * s, '#836a48', .28); } g.strokeStyle = '#5f4a31'; g.lineWidth = .13; g.beginPath(); for (let x = .8; x < L; x += 1.15) { const q = (H(x * 9 | 0, 1, 84) - .5) * .9; g.moveTo(x, -1.6); g.quadraticCurveTo(x + q, 0, x - q, 1.6); } g.stroke(); for (let i = 0; i < L * 1.6; i++) { const x = L * H(i, 1, 85), s = i % 2 ? 1 : -1; el(x, s * (1.5 + .5 * H(i, 2, 85)), .24, .16, i % 5 ? '#86b45a' : '#cfe39a', i); }
    } else {
      const c = t === 8 ? ['#8e2f28', '#d8584a', '#c0453a'] : t === 6 ? ['#5d4630', '#b08a5a', '#8a6a45'] : t === 4 ? ['#6f5130', '#cba877', '#a98552'] : S > .5 ? ['#60462c', '#bd9560', '#8f6b41'] : ['#565047', '#a8967a', '#7d6d55'];
      box(.45, -W + .6, L, W * 2, 'rgba(28,46,52,.32)'); if (t === 4 || L > 12) for (let x = 2; x < L; x += t === 4 ? 3 : 5) { el(x, -W - .1, .2, .2, '#4b3a28'); el(x, W + .1, .2, .2, '#4b3a28'); }
      box(0, -W, L, W * 2, c[1]); g.strokeStyle = t === 8 ? 'rgba(120,40,34,.55)' : 'rgba(80,54,28,.5)'; g.lineWidth = .07; g.beginPath(); for (let x = .4; x < L; x += t === 6 ? .62 : .42) { g.moveTo(x, -W); g.lineTo(x, W); } g.stroke();
      if (t !== 4) for (const s of [-1, 1]) { box(-.3, s * W - .11, L + .6, .22, c[0]); const n = Math.max(2, Math.round(L / 2.6)); for (let i = 0; i <= n; i++) { el(L * i / n, s * W, .24, .24, c[2]); if (t === 8) el(L * i / n, s * W, .11, .11, '#f0c987'); } }
    }
    g.restore();
  }
  /** where a ship or ferry passes under a bridge the piers stand wide apart; round bumpers with a red and a green lamp show the way through */
  const navNear = (x, y, m = 33) => (World.nav || []).some(n => Math.abs(n[0] - x) < m && Math.abs(n[1] - y) < m && Math.hypot(n[0] - x, n[1] - y) < m);
  function navspans(x0, y0, x1, y1) {
    if (k < .5) return;
    for (const n of World.nav || []) {
      if (n[0] < x0 - 70 || n[0] > x1 + 70 || n[1] < y0 - 70 || n[1] > y1 + 70) continue; const c = Math.cos(n[2]), s = Math.sin(n[2]), h = n[3] + 6.5;
      for (const e of [-1, 1]) for (const f of [-1, 1]) {
        const x = tx(n[0] + c * 33 * e - s * h * f), y = ty(n[1] + s * 33 * e + c * h * f), disc = (r, col, dx = 0, dy = 0) => { g.fillStyle = col; g.beginPath(); g.arc(x + dx * k, y + dy * k, r * k, 0, 7); g.fill(); };
        disc(5, 'rgba(255,255,255,.34)'); disc(3.6, 'rgba(20,50,70,.28)', 1.1, 1.5); disc(3.6, '#7f8486'); disc(2.9, '#c9c6ba');
        if (k > 1.2) { g.strokeStyle = '#3f4548'; g.lineWidth = .5 * k; g.setLineDash([.7 * k, .7 * k]); g.beginPath(); g.arc(x, y, 3.45 * k, 0, 7); g.stroke(); g.setLineDash([]); }
        const lamp = e * f > 0 ? '#d8402f' : '#2f9e5c'; disc(1.5, '#f7f4ea'); disc(1, lamp); if (k > 2) disc(.35, 'rgba(255,255,255,.85)', -.3, -.3);
      }
      const q = (o, w, col) => { g.strokeStyle = col; g.lineWidth = w * k; g.beginPath(); g.moveTo(tx(n[0] - s * o - c * 1.6), ty(n[1] + c * o - s * 1.6)); g.lineTo(tx(n[0] - s * o + c * 1.6), ty(n[1] + c * o + s * 1.6)); g.stroke(); };
      for (const f of [-1, 1]) { q(f * (n[3] + .5), 1.3, '#fbf8ee'); q(f * (n[3] + .5), .7, '#e0a53a'); }      // the mark on the deck's edge right over the deep channel
    }
  }
  /** boards of a level crossing: five points along the track, then the outline of the slab */
  function xboards(L) {
    if (k < 1) return;
    for (const rail of [0, 1]) for (const l of L) { if (l.k !== 'xbd') continue; const c = l.p.slice(0, 10), o = l.p.slice(10), n = c.length;
      g.save(); g.beginPath(); poly(o, true); if (!rail) { g.fillStyle = '#8b7a62'; g.fill(); } g.clip();
      if (!rail && k > 2.2) for (let i = 0, v = -1.8; v < 1.95; v += .45, i++) { if (Math.abs(Math.abs(v) - .72) < .12) continue; g.beginPath(); offset(c, v); stroke(i % 2 ? '#b39b78' : '#a68e6c', .39 * k, null, 'butt'); }
      if (!rail && k > 5) { const dx = c[n - 2] - c[0], dy = c[n - 1] - c[1], D = Math.hypot(dx, dy) || 1; g.beginPath(); for (let i = 0; i < 9; i++) for (const s of [-1.8, -1.35, -.45, 0, .45, 1.35, 1.8]) { const u = (i + (Math.round(s * 20) % 3) * .33) * 2.4, x = c[0] + dx / D * u - dy / D * s, y = c[1] + dy / D * u + dx / D * s; g.moveTo(tx(x + dy / D * .2), ty(y - dx / D * .2)); g.lineTo(tx(x - dy / D * .2), ty(y + dx / D * .2)); } stroke('rgba(70,52,34,.5)', Math.max(.5, k * .05), null, 'butt'); }
      if (rail) for (const s of [-.72, .72]) { g.beginPath(); offset(c, s); stroke('#6d6154', Math.max(1.4, k * .34), null, 'butt'); g.beginPath(); offset(c, s); stroke('#4d4a48', Math.max(1, k * .17), null, 'butt'); }
      g.restore(); if (!rail) { g.beginPath(); poly(o, true); stroke('rgba(74,58,42,.75)', Math.max(.8, k * .1), null, 'butt'); } }
  }
  /** wooden decks for people: all shades, then all rails, then all planks, so that two decks that meet become one */
  function footdecks(F) {
    const hw = r => Math.min(r.w, r.c === 'trail' ? 2.2 : 3.4) / 2 + .15;
    for (const [b, r] of F) castdeck(b, .9, 1, (hw(r) * 2 + .5) * k, 'rgba(38,40,50,.22)');
    for (const [b, r] of F) { g.beginPath(); poly(b); stroke('#5f4630', (hw(r) * 2 + .56) * k, null, 'butt'); }
    if (k > 2.4) for (const [b, r] of F) { const h = hw(r) + .3; g.fillStyle = '#4d3826'; along(b, 2.4, (x, y, dx, dy) => { for (const s of [-1, 1]) { g.save(); g.translate(tx(x - dy * h * s), ty(y + dx * h * s)); g.rotate(Math.atan2(dy, dx)); g.fillRect(-.17 * k, -.17 * k, .34 * k, .34 * k); g.restore(); } }); }
    for (const [b, r] of F) { g.beginPath(); poly(b); stroke('#c69c69', hw(r) * 2 * k, null, 'butt'); }
    if (k > 2.4) for (const [b, r] of F) { const h = hw(r); g.beginPath(); along(b, k > 5 ? .46 : .92, (x, y, dx, dy) => { g.moveTo(tx(x - dy * h), ty(y + dx * h)); g.lineTo(tx(x + dy * h), ty(y - dx * h)); }); stroke('rgba(92,62,36,.42)', Math.max(.5, k * .055), null, 'butt'); }
  }
  function bridge(b, w, r, high) {
    if (high && high !== 3) {                                  // 3: over 红岩峡谷, whose picture has the shadow; over the sea or a deep hollow: a shadow set off to the side, and piers
      const o = (high === 2 ? 4.6 : 3.4) * k; castdeck(b, o / k, o * 1.15 / k, w + k * 1.4, 'rgba(38,40,58,.24)');
      if (k > .3) along(b, high === 2 ? 44 : 26, (x, y, dx, dy) => { if (high === 2 && navNear(x, y)) return; const h = (w / k / 2 + 3.2) * k; g.save(); g.translate(tx(x), ty(y)); g.rotate(Math.atan2(dy, dx)); if (high === 2) { g.fillStyle = 'rgba(255,255,255,.38)'; g.beginPath(); g.ellipse(0, 0, 4.6 * k, h + 1.4 * k, 0, 0, 7); g.fill(); } g.fillStyle = '#877f72'; g.beginPath(); g.roundRect(-2.4 * k, -h, 4.8 * k, h * 2, 2.2 * k); g.fill(); g.fillStyle = '#c9c1ae'; g.beginPath(); g.roundRect(-1.7 * k, -h + .7 * k, 3.4 * k, h * 2 - 1.4 * k, 1.6 * k); g.fill(); g.restore(); });
    }
    g.beginPath(); poly(b); const red = r.n === '红栏桥'; stroke(red ? '#7d241b' : '#5b4a3a', w + Math.max(3.6, k * 2.6), null, 'butt'); g.beginPath(); poly(b); stroke(red ? '#d8402f' : r.k ? '#cda877' : '#e9dfcc', w + Math.max(1.6, k * 1.5), null, 'butt'); g.beginPath(); poly(b); stroke(CARS[r.c] && World.sfm && k > .7 ? mats()[r.c === 'hw' || r.c === 'ramp' ? 5 : r.c === 'main' ? 4 : 3] : RS[r.c][1], w, null, 'butt'); }
  function along(p, step, f) { let d = step / 2; for (let i = 0; i + 3 < p.length; i += 2) { const dx = p[i + 2] - p[i], dy = p[i + 3] - p[i + 1], l = Math.hypot(dx, dy); if (!l) continue; while (d <= l) { f(p[i] + dx * d / l, p[i + 1] + dy * d / l, dx / l, dy / l); d += step; } d -= l; } }
  function detail(list) {
    for (const r of list) {
      if (r.c === 'hw') { g.beginPath(); soft2(r.p); stroke('#fff7df', k * .18, [k * 4, k * 4], 'butt'); if (r.w > 11 || k > 3) { for (const o of [-1, 1]) { g.beginPath(); offset(r.p, o * (r.w / 2 - .7)); stroke('rgba(255,250,230,.9)', k * .14, null, 'butt'); } } }
      else if (r.c === 'main') { if (r.w >= 11) for (const o of [-1, 1]) { g.beginPath(); offset(r.p, o * (r.w / 2 - 2.2)); stroke('rgba(150,120,70,.45)', k * .16, null, 'butt'); } g.beginPath(); soft2(r.p); stroke('rgba(190,150,80,.75)', k * .13, [k * 2.6, k * 2.6], 'butt'); }
      else if (r.c === 'steps' && k > 2.2) { g.beginPath(); along(r.p, .9, (x, y, dx, dy) => { const h = r.w / 2; g.moveTo(tx(x - dy * h), ty(y + dx * h)); g.lineTo(tx(x + dy * h), ty(y - dx * h)); }); stroke('rgba(120,105,80,.6)', k * .1, null, 'butt'); }
      else if ((r.c === 'ped' || r.c === 'alley' || r.c === 'path') && k > 2.6 && !r.k) {     // people only: courses of brick, a row of stones on either edge
        const h = r.w / 2, st = k > 5 ? .62 : 1.24; g.beginPath(); let n = 0; along(r.p, st, (x, y, dx, dy) => { n++; if (x < X0 - 5 || y < Y0 - 5 || (x - X0) * k > PX + 40 || (y - Y0) * k > PX + 40) return; g.moveTo(tx(x - dy * h), ty(y + dx * h)); g.lineTo(tx(x + dy * h), ty(y - dx * h)); if (k > 5) for (let v = -h + (n % 2 ? .3 : .75); v < h; v += .9) { g.moveTo(tx(x - dy * v), ty(y + dx * v)); g.lineTo(tx(x - dy * v + dx * st), ty(y + dx * v + dy * st)); } }); stroke('rgba(142,92,56,.3)', Math.max(.5, k * .06), null, 'butt');
      }
      else if ((r.c === 'street' || r.c === 'lane') && k > 5 && !r.town) {   // cobbles
        g.fillStyle = r.k ? 'rgba(110,70,30,.4)' : 'rgba(130,108,72,.22)';
        if (r.k) { g.beginPath(); along(r.p, .8, (x, y, dx, dy) => { const h = r.w / 2; g.moveTo(tx(x - dy * h), ty(y + dx * h)); g.lineTo(tx(x + dy * h), ty(y - dx * h)); }); stroke('rgba(110,70,30,.4)', k * .08, null, 'butt'); }
        else along(r.p, .75, (x, y, dx, dy) => { if (x < X0 - 5 || y < Y0 - 5 || (x - X0) * k > 540 || (y - Y0) * k > 540) return; const h = Ground.hash(x * 9 | 0, y * 9 | 0, 3); for (let v = -r.w / 2 + .5; v < r.w / 2 - .2; v += .9) { g.beginPath(); g.ellipse(tx(x - dy * (v + h * .3)), ty(y + dx * (v + h * .3)), k * .26, k * .2, Math.atan2(dy, dx), 0, 7); g.fill(); } });
      }
    }
  }
  function offset(p, o) { for (let i = 0; i < p.length; i += 2) { const a = Math.max(0, i - 2), b = Math.min(p.length - 2, i + 2), dx = p[b] - p[a], dy = p[b + 1] - p[a + 1], l = Math.hypot(dx, dy) || 1, x = tx(p[i] - dy / l * o), y = ty(p[i + 1] + dx / l * o); i ? g.lineTo(x, y) : g.moveTo(x, y); } }
  /** the road dives under the railway: the walls grow higher towards the middle, their shade falls on the road */
  function dips(list) {
    if (k < .45) return;
    for (const r of list) for (const u of r.un) {
      const Q = []; let L = 0; along(u.p, 2, (x, y, dx, dy) => Q.push([x, y, dx, dy])); const n = Q.length - 1; if (n < 4) continue; const deep = i => { const t = i / n, z = Math.min(1, t / u.a, (1 - t) / u.b); return Math.max(0, z * z * (3 - 2 * z)); };
      const at = (q, o) => [tx(q[0] - q[3] * o), ty(q[1] + q[2] * o)], strip = (i, a, b, c, d) => { const A = at(Q[i], a), B = at(Q[i], b), C = at(Q[i + 1], d), D = at(Q[i + 1], c); g.beginPath(); g.moveTo(A[0], A[1]); g.lineTo(B[0], B[1]); g.lineTo(C[0], C[1]); g.lineTo(D[0], D[1]); g.closePath(); g.fill(); };
      const h = u.w / 2;
      for (let i = 0; i < n; i++) { const e = deep(i), f = deep(i + 1), m = (e + f) / 2; if (m < .01) continue; g.fillStyle = `rgba(38,42,56,${(.26 * m).toFixed(3)})`; strip(i, -h, h, -h, h); g.fillStyle = `rgba(30,34,48,${(.34 * m).toFixed(3)})`; strip(i, -h, -h + 3.2 * e, -h, -h + 3.2 * f); for (const s of [-1, 1]) { g.fillStyle = s < 0 ? '#8d887c' : '#b9b3a4'; strip(i, s * h, s * (h - 1.1 * e), s * h, s * (h - 1.1 * f)); } }
      for (const s of [-1, 1]) for (const [w, c] of [[.95, '#7d786c'], [.6, '#ddd8ca']]) { g.beginPath(); Q.forEach((q, i) => { if (deep(i) < .012) return; const p = at(q, s * (h + .25)); g.lineTo(p[0], p[1]); }); stroke(c, Math.max(.7, k * w), null, 'butt'); }
      if (k > 2) for (const s of [-1, 1]) { g.beginPath(); Q.forEach((q, i) => { if (deep(i) < .05) return; const p = at(q, s * (h + .7)); g.moveTo(p[0] + k * .16, p[1]); g.arc(p[0], p[1], k * .16, 0, 7); }); g.fillStyle = '#55606a'; g.fill(); }
    }
  }
  // points: one bed, sleepers that grow longer until both tracks have their own, two blades, a crossing nose, check rails and a point machine
  function points() {
    if (k < 1.4) return; for (const t of World.i_tu.query(X0 - 4, Y0 - 4, X0 + PX / k + 4, Y0 + PX / k + 4)) {
      if (t.u) continue; const P = t.p, Q = t.q, n = P.length / 2, h = t.h, N = (a, i) => { const j = Math.min(n - 1, i + 1), l = Math.max(0, i - 1), dx = a[j * 2] - a[l * 2], dy = a[j * 2 + 1] - a[l * 2 + 1], L = Math.hypot(dx, dy) || 1; return [-dy / L, dx / L, dx / L, dy / L]; };
      const off = (a, i, o) => { const v = N(a, i); return [a[i * 2] + v[0] * o, a[i * 2 + 1] + v[1] * o]; }, line = (a, o, i0, i1) => { for (let i = i0; i <= i1; i++) { const v = off(a, i, o); i === i0 ? g.moveTo(tx(v[0]), ty(v[1])) : g.lineTo(tx(v[0]), ty(v[1])); } };
      let nose = n - 1; for (let i = 0; i < n; i++) if (Math.hypot(P[i * 2] - Q[i * 2], P[i * 2 + 1] - Q[i * 2 + 1]) > 1.44) { nose = i; break; }
      g.beginPath(); { const e = N(P, 0), u = off(P, 0, -h * 1.9), w = off(Q, 0, h * 1.9); g.moveTo(tx(w[0] - e[2] * .5), ty(w[1] - e[3] * .5)); g.lineTo(tx(u[0] - e[2] * .5), ty(u[1] - e[3] * .5)); } for (let i = 0; i < n; i++) { const v = off(P, i, -h * 1.9); g.lineTo(tx(v[0]), ty(v[1])); } for (let i = n - 1; i >= 0; i--) { const v = off(Q, i, h * 1.9); g.lineTo(tx(v[0]), ty(v[1])); } g.closePath(); g.fillStyle = '#b9ad9c'; g.fill();
      const st = k > 3 ? .75 : 1.5; g.beginPath(); for (let s = 0; s < n - 1; s += st) { const i = Math.floor(s), f = s - i, m = (a, o) => { const u = off(a, i, o), v = off(a, i + 1, o); return [u[0] + (v[0] - u[0]) * f, u[1] + (v[1] - u[1]) * f]; }, a = m(P, -h * 1.3), b = m(Q, h * 1.3); g.moveTo(tx(a[0]), ty(a[1])); g.lineTo(tx(b[0]), ty(b[1])); } stroke('#6f513b', k * .3, null, 'butt');
      const R = '#4f4b4c', w = Math.max(1, k * .16); g.beginPath(); line(P, -h * .72, 0, n - 1); line(Q, h * .72, 0, n - 1); line(P, h * .72, nose + 1, n - 1); line(Q, -h * .72, nose + 1, n - 1); stroke(R, w, null, 'butt');
      const b1 = Math.min(6, nose - 1); g.beginPath(); line(P, h * .72, b1, Math.max(b1, nose - 1)); line(Q, -h * .72, b1, Math.max(b1, nose - 1)); stroke(R, w, null, 'butt');
      if (k > 2.4) { g.beginPath(); line(P, h * .66, 1, b1); line(Q, -h * .66, 1, b1); stroke('#8d9096', Math.max(.8, k * .11), null, 'butt');                       // the blades, bright from the wheels
        const c = off(P, nose, h * .72), v = N(P, nose); g.beginPath(); g.moveTo(tx(c[0] - v[2] * 1.1), ty(c[1] - v[3] * 1.1)); g.lineTo(tx(c[0] + v[2] * 1.5 + v[0] * h * .16), ty(c[1] + v[3] * 1.5 + v[1] * h * .16)); g.lineTo(tx(c[0] + v[2] * 1.5 - v[0] * h * .1), ty(c[1] + v[3] * 1.5 - v[1] * h * .1)); g.closePath(); g.fillStyle = '#6c6a6e'; g.fill();
        g.beginPath(); line(P, -h * .5, Math.max(0, nose - 2), Math.min(n - 1, nose + 2)); line(Q, h * .5, Math.max(0, nose - 2), Math.min(n - 1, nose + 2)); stroke('#6c6a6e', Math.max(.8, k * .1), null, 'butt');
        const z = off(P, 1, -h * 2.05), d = off(P, 1, h * .7), u = N(P, 1); g.beginPath(); g.moveTo(tx(z[0]), ty(z[1])); g.lineTo(tx(d[0]), ty(d[1])); stroke('#57565c', Math.max(.7, k * .09), null, 'butt'); g.save(); g.translate(tx(z[0]), ty(z[1])); g.rotate(Math.atan2(u[3], u[2])); g.fillStyle = 'rgba(48,38,56,.25)'; g.fillRect(-.55 * k, -.2 * k, 1.4 * k, .7 * k); g.fillStyle = '#d2b04a'; g.fillRect(-.65 * k, -.3 * k, 1.3 * k, .6 * k); g.fillStyle = '#8b7434'; g.fillRect(-.65 * k, -.3 * k, .3 * k, .6 * k); g.restore(); }
    }
  }
  function rails(list) {
    const sub = (p, tn) => { if (!tn.length) return [p]; const o = []; let c = []; const inT = (x, y) => tn.some(t => { for (let i = 0; i + 3 < t.length; i += 2) { const dx = t[i + 2] - t[i], dy = t[i + 3] - t[i + 1], v = ((x - t[i]) * dx + (y - t[i + 1]) * dy) / (dx * dx + dy * dy || 1), u = Math.max(0, Math.min(1, v)); if (i === 0 && v < 0 || i + 5 > t.length && v > 1) continue; if (Math.hypot(x - t[i] - dx * u, y - t[i + 1] - dy * u) < .8) return true; } return false; });
      let hid = null; along(p, 1, (x, y) => { if (inT(x, y)) { if (c.length) { c.push(x, y); if (c.length > 2) o.push(c); } c = []; hid = [x, y]; } else { if (!c.length && hid) c.push(...hid); hid = null; c.push(x, y); } }); if (c.length > 2) o.push(c); return o; };
    list = list.filter(r => !(r.p.length < 7 && r.p[0] < 5)); for (const pass of [0, 1, 2, 3]) { if (pass === 3) points(); for (const r of list) {              // first all banks and cuttings, then bridges, then tracks, so that no siding covers its neighbour
      if (r.s && k < .7) continue; const open = r._o || (r._o = sub(r.p, (r.tn || []).concat(r.sh || []))), w = Math.max(k * 3.6, k < .3 ? 2.2 : 2.8), thin = k < 1.4;
      if (!pass) r.tn.forEach((t, i) => { path(t, true); stroke((r.tk || [])[i] ? 'rgba(28,78,112,.8)' : 'rgba(70,62,58,.55)', Math.max(1.4, w * .45), [5, 5], 'butt'); });
      if (!pass && k > .5) { const meets = (x, y) => [r.tn, r.br].map(a => (a || []).some(t => { const n = t.length; return (Math.hypot(t[0] - x, t[1] - y) < 5 && Math.hypot(t[n - 2] - x, t[n - 1] - y) > 5 || Math.hypot(t[n - 2] - x, t[n - 1] - y) < 5 && Math.hypot(t[0] - x, t[1] - y) > 5) && !(t._me); })).reduce((v, z, i) => v || (z ? i + 1 : 0), 0);      // 1: a tunnel mouth, the full width stays; 2: a bridge, the bank comes in quickly to its head
        const G = (q, m) => q.map(v => Math.min(255, Math.round(v * m))).join(','); for (const [bi, b] of (r.bk || []).entries()) { const gc = (r.bc || [])[bi] || [190, 203, 146]; b._me = 1; const e0 = meets(b[0], b[1]), e1 = meets(b[b.length - 2], b[b.length - 1]); b._me = 0; softbank(b, 10.8, 3.6, G(gc, .94), .85, e0, e1, 0); softbank(b, 10, 3.6, G(gc, .38), .3, e0, e1, 1.1); softbank(b, 10, 3.6, G(gc, 1.24), .3, e0, e1, -1.1); }
        for (const [bi, b] of (r.cu || []).entries()) { const gc = (r.cc || [])[bi] || [190, 203, 146]; b._me = 1; const e0 = meets(b[0], b[1]), e1 = meets(b[b.length - 2], b[b.length - 1]); b._me = 0; softbank(b, 11, 3.8, G(gc, .75), .3, e0, e1, 0); softbank(b, 11, 3.8, G(gc, .34), .26, e0, e1, -1.2); softbank(b, 11, 3.8, G(gc, 1.28), .24, e0, e1, 1.2); } }
      if (pass === 1) r.br.forEach((b, i) => { if (k < .12) return; const q = (r.bh || [])[i] || [8, 0], hgt = q[0], sea = q[1] === 2, o = Math.min(26, hgt) * .42 * k, L = sea ? 34 : 17, long = b.length > 6;
        castdeck(b, o / k, o * 1.15 / k, w + k * 1.6, 'rgba(38,40,58,.24)');                                   // the higher the deck, the farther its shadow falls
        if (long && k > .3) { if (sea) { along(b, L, (x, y) => { if (navNear(x, y)) return; g.fillStyle = 'rgba(255,255,255,.35)'; g.beginPath(); g.arc(tx(x), ty(y), k * 5.4, 0, 7); g.fill(); g.fillStyle = '#8f887a'; g.beginPath(); g.arc(tx(x), ty(y), k * 3.9, 0, 7); g.fill(); g.fillStyle = '#c9c1ae'; g.beginPath(); g.arc(tx(x), ty(y), k * 3.1, 0, 7); g.fill(); }); }
          else { g.beginPath(); along(b, L, (x, y, dx, dy) => { g.moveTo(tx(x - dy * 3.9), ty(y + dx * 3.9)); g.lineTo(tx(x + dy * 3.9), ty(y - dx * 3.9)); }); stroke('#7a7164', Math.max(1.6, k * 3.4), null, 'butt'); g.beginPath(); along(b, L, (x, y, dx, dy) => { g.moveTo(tx(x - dy * 3.5), ty(y + dx * 3.5)); g.lineTo(tx(x + dy * 3.5), ty(y - dx * 3.5)); }); stroke('#cbbfa6', Math.max(1, k * 2.4), null, 'butt'); } }
        path(b, true); stroke('#6b5c4a', w + Math.max(2.2, k * 2.3), null, 'butt'); path(b, true); stroke('#d9ceb8', w + Math.max(1, k * 1.5), null, 'butt'); });
      if (pass === 2) for (const p of open) {
        if (thin) { path(p, true); stroke('#4a4340', w, null, 'butt'); path(p, true); stroke('#f4efe4', Math.max(.8, w - 1.5), [Math.max(4, k * 9), Math.max(4, k * 9)], 'butt'); }
        else {
          path(p, true); stroke('#b9ad9c', k * 3.8, null, 'butt');
          g.beginPath(); along(p, k > 3 ? .75 : 1.5, (x, y, dx, dy) => { if ((x - X0) * k < -20 || (y - Y0) * k < -20 || (x - X0) * k > 540 || (y - Y0) * k > 540) return; g.moveTo(tx(x - dy * 1.3), ty(y + dx * 1.3)); g.lineTo(tx(x + dy * 1.3), ty(y - dx * 1.3)); }); stroke('#7a5a42', k * .3, null, 'butt');
          for (const o of [-.72, .72]) { g.beginPath(); offset(p, o); stroke('#4f4b4c', Math.max(1, k * .16), null, 'butt'); }
        }
      }
      if (pass === 3 && k > .5) for (const t of r.tn) for (const e of [0, t.length - 2]) {      // tracks that go in side by side share one wide front
        if (inTunnel(r, t[e], t[e + 1])) continue; const f = front(r, t, e); if (!f) continue; g.save(); g.translate(tx(f.x), ty(f.y)); g.rotate(f.a); const h = f.h;
        g.fillStyle = 'rgba(40,36,48,.22)'; g.fillRect(-1.1 * k, (-h - 1.8) * k, 4.2 * k, (h * 2 + 4.6) * k); g.fillStyle = '#8f877a'; g.fillRect(-1.5 * k, (-h - 2.2) * k, 4 * k, (h * 2 + 4.4) * k); g.fillStyle = '#a59c8d'; g.fillRect(-1.5 * k, (-h - 2.2) * k, 4 * k, .5 * k); g.fillStyle = '#3a3434'; g.fillRect(-1.5 * k, -h * k, 1.8 * k, h * 2 * k); g.restore(); }
    } }
  }
  // ---- buildings
  const corner = p => { const c = Math.cos(p.a), s = Math.sin(p.a), w = p.w / 2, d = p.d / 2; return [[-w, -d], [w, -d], [w, d], [-w, d]].map(([u, v]) => [p.x + u * c - v * s, p.y + u * s + v * c]); };
  const quad = (q, dx, dy) => { for (let i = 0; i < q.length; i++) { const x = tx(q[i][0] + (dx || 0)), y = ty(q[i][1] + (dy || 0)); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.closePath(); };
  const lit = (nx, ny) => 1 + .15 * (-.67 * nx - .74 * ny) - .03;
  const mid = (a, b, t = .5) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  function tiles(face, dir, n, col) {               // lines across one roof face; face = [ridge a, ridge b, eave b, eave a]
    g.beginPath(); for (let i = 1; i < n; i++) { const a = mid(face[0], face[3], i / n), b = mid(face[1], face[2], i / n); g.moveTo(tx(a[0]), ty(a[1])); g.lineTo(tx(b[0]), ty(b[1])); } stroke(col, Math.max(.5, k * .07), null, 'butt');
    if (k > 7) { const L = Math.hypot(face[0][0] - face[1][0], face[0][1] - face[1][1]), m = Math.floor(L / .6); g.beginPath(); for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const t = (j + (i % 2) * .5) / m, a = mid(mid(face[0], face[1], t), mid(face[3], face[2], t), i / n), b = mid(mid(face[0], face[1], t), mid(face[3], face[2], t), (i + 1) / n); g.moveTo(tx(a[0]), ty(a[1])); g.lineTo(tx(b[0]), ty(b[1])); } stroke(col, k * .045, null, 'butt'); }
  }
  // ---- roofs that grow into one another: every slope is a plane, and at each spot the highest one shows. That gives true ridges, valleys and gables.
  const cut = (P, a, b, c) => { const O = []; for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length], u = a * p[0] + b * p[1] + c, v = a * q[0] + b * q[1] + c; if (u >= 0) O.push(p); if ((u > 0 && v < 0) || (u < 0 && v > 0)) { const t = u / (u - v); O.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]); } } return O; };
  const size = P => { let s = 0; for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length]; s += p[0] * q[1] - q[0] * p[1]; } return s / 2; };
  const sides = C => { const s = size(C) > 0 ? 1 : -1; return C.map((p, i) => { const q = C[(i + 1) % C.length], a = -(q[1] - p[1]) * s, b = (q[0] - p[0]) * s, L = Math.hypot(a, b) || 1; return [a / L, b / L, -(a * p[0] + b * p[1]) / L]; }); };   // inside is >= 0
  const PITCH = { gable: 1, hip: 1, thatch: 1 };
  function joined(b) {
    if (b._r !== undefined) return b._r; b._r = null; const all = b.parts.filter(p => PITCH[p.roof]); if (all.length < 2) return null;
    const loc = (p, x, y) => { const c = Math.cos(p.a), s = Math.sin(p.a), u = x - p.x, v = y - p.y; return [u * c + v * s, -u * s + v * c]; };
    const own = (p, q, m) => { const [u, v] = loc(q, p[0], p[1]); return Math.abs(u) <= q.w / 2 + m && Math.abs(v) <= q.d / 2 + m; };
    const P = [], top = []; for (const p of all) (all.some(q => q !== p && q.w * q.d > p.w * p.d * 1.6 && corner(p).every(c => own(c, q, -.25))) ? top : P).push(p); if (P.length < 2) return null;
    const box = P.map(p => { const t = p.w >= p.d ? p.a : p.a + Math.PI / 2; return { x: p.x, y: p.y, L: Math.max(p.w, p.d) / 2, H: Math.min(p.w, p.d) / 2, c: Math.cos(t), s: Math.sin(t), e0: 0, e1: 0, hip: p.roof !== 'gable', p }; });
    let touch = 0; box.forEach((B, i) => P.forEach((q, j) => { if (i === j) return; const cross = Math.abs(Math.cos(q.w >= q.d ? q.a : q.a + Math.PI / 2) * B.s - Math.sin(q.w >= q.d ? q.a : q.a + Math.PI / 2) * B.c) > .4;
      for (const e of [-1, 1]) { const at = t => [B.x + B.c * t * e, B.y + B.s * t * e]; if (!own(at(B.L + .3), q, .4)) continue; touch = 1; if (!cross) continue; let r = 0; while (r < B.H && own(at(B.L + r + .4), q, 0)) r += .2; B[e < 0 ? 'e0' : 'e1'] = Math.max(B[e < 0 ? 'e0' : 'e1'], r + .01); } let C = corner(q); for (const [a, b, c] of sides(corner(P[i]))) { C = cut(C, a, b, c + .15); if (C.length < 3) break; } if (C.length > 2 && Math.abs(size(C)) > .3) touch = 1; }));
    if (!touch) return null;
    const F = []; box.forEach((B, i) => {
      const W = (u, v) => [B.x + B.c * u - B.s * v, B.y + B.s * u + B.c * v], a = -B.L - B.e0, z = B.L + B.e1, H = B.H, h0 = B.hip && !B.e0 ? Math.min(H * .85, B.L * .92) : 0, h1 = B.hip && !B.e1 ? Math.min(H * .85, B.L * .92) : 0;
      const add = (poly, nx, ny, k0, k1) => { const n = [nx * B.c - ny * B.s, nx * B.s + ny * B.c], m = (k0 - k1); F.push({ i, poly, n, a: -n[0] * k1, b: -n[1] * k1, c: 0, col: B.p.col, th: B.p.roof === 'thatch' }); const f = F[F.length - 1], o = poly[0]; f.c = m * 0 - (f.a * o[0] + f.b * o[1]); };   // height is 0 along the eave poly[0]-poly[1]
      add([W(a, -H), W(z, -H), W(z - h1, 0), W(a + h0, 0)], 0, -1, 0, 1); add([W(z, H), W(a, H), W(a + h0, 0), W(z - h1, 0)], 0, 1, 0, 1);
      if (h0) add([W(a, H), W(a, -H), W(a + h0, 0)], -1, 0, 0, H / h0); if (h1) add([W(z, -H), W(z, H), W(z - h1, 0)], 1, 0, 0, H / h1);
      B.lines = [[W(a + h0, 0), W(z - h1, 0)]]; if (h0) B.lines.push([W(a + h0, 0), W(a, H)], [W(a + h0, 0), W(a, -H)]); if (h1) B.lines.push([W(z - h1, 0), W(z, H)], [W(z - h1, 0), W(z, -H)]);
    });
    const over = (f, G) => { const q = G.i < f.i ? 1e-4 : -1e-4; return cut(G.poly, G.a - f.a, G.b - f.b, G.c - f.c + q); };
    const out = [], ridge = []; for (const f of F) {
      let S = [f.poly]; const holes = [];
      for (const G of F) if (G.i !== f.i) { const C = over(f, G); if (C.length > 2 && Math.abs(size(C)) > .01) holes.push(sides(C)); }
      for (const E of holes) { const N = []; for (let s of S) { for (const [a, b, c] of E) { const o = cut(s, -a, -b, -c); if (o.length > 2 && Math.abs(size(o)) > .004) N.push(o); s = cut(s, a, b, c); if (s.length < 3) break; } } S = N; }
      const o = f.poly[0], q = f.poly[1], L = Math.hypot(q[0] - o[0], q[1] - o[1]), t = [(q[0] - o[0]) / L, (q[1] - o[1]) / L], g_ = Math.hypot(f.a, f.b), D = P[f.i], depth = f.poly.length === 4 ? box[f.i].H : box[f.i].H / g_;
      const rows = []; for (let r = .55; r < depth; r += .55) { let T = [[-L, 2 * L]]; const x = o[0] - f.n[0] * r, y = o[1] - f.n[1] * r; for (const s of S) { let lo = -L, hi = 2 * L; for (const [a, b, c] of sides(s)) { const u = a * t[0] + b * t[1], v = a * x + b * y + c; if (Math.abs(u) < 1e-9) { if (v < 0) hi = lo; } else if (u > 0) lo = Math.max(lo, -v / u); else hi = Math.min(hi, -v / u); } if (hi - lo > .05) rows.push([x + t[0] * lo, y + t[1] * lo, x + t[0] * hi, y + t[1] * hi, r / .55 | 0]); } }
      out.push({ S, n: f.n, col: f.col, th: f.th, rows, t, o });
    }
    const hgt = (f, x, y) => f.a * x + f.b * y + f.c, inp = (poly, x, y) => sides(poly).every(e => e[0] * x + e[1] * y + e[2] > -.02);
    box.forEach((B, i) => { const R = Math.min(...[1]); for (const [p, q] of B.lines) { const L = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.max(2, Math.ceil(L / .3)); let st = null; for (let j = 0; j <= n; j++) { const x = p[0] + (q[0] - p[0]) * j / n, y = p[1] + (q[1] - p[1]) * j / n; let me = 0, ot = -1; for (const f of F) if (inp(f.poly, x, y)) { const h = hgt(f, x, y); if (f.i === i) me = Math.max(me, h); else ot = Math.max(ot, h); } const v = me >= ot - .03; if (v && !st) st = [x, y]; if (st && (!v || j === n)) { ridge.push([st, [x, y], B.p.col]); st = null; } } } });
    return b._r = { out, ridge, set: new Set(P), P, box };
  }
  // ---- what a pitched roof is covered with, seen from near: straw, snow, turf or mossy shingles
  const SNOWC = new Set(['#f7f9fa', '#dfe8ee', '#ecdfd6', '#f1f5f7', '#e6edf1', '#eef3f6', '#f7fafc']), TURFC = new Set(['#93b85c', '#a3c272', '#8fae5a', '#8fa35f', '#9aad66', '#869a58']), MOSSC = new Set(['#7f8f4f']);
  const cover = (roof, col) => roof === 'thatch' ? 'straw' : SNOWC.has(col) ? 'snow' : TURFC.has(col) ? 'turf' : MOSSC.has(col) ? 'moss' : null;
  function skin(kind, S, nx, ny, id, col) {           // S = polygons of one slope, n = the way down
    const ux = -ny, uy = nx; let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9; for (const s of S) for (const p of s) { const u = p[0] * ux + p[1] * uy, v = p[0] * nx + p[1] * ny; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); }
    if (!(u1 > u0)) return; const W = u1 - u0, H = v1 - v0, X = (u, v) => tx((u0 + u) * ux + (v0 + v) * nx), Y = (u, v) => ty((u0 + u) * uy + (v0 + v) * ny), R = (a, z) => Ground.hash(id * 3 + (nx > .1 ? 1 : 0) + (ny > .1 ? 2 : 0), a, z);
    g.save(); g.beginPath(); for (const s of S) { s.forEach((p, i) => i ? g.lineTo(tx(p[0]), ty(p[1])) : g.moveTo(tx(p[0]), ty(p[1]))); g.closePath(); } g.clip();
    const blob = (u, v, r, f) => { g.fillStyle = f; g.beginPath(); g.arc(X(u, v), Y(u, v), r * k, 0, 7); g.fill(); };
    if (kind === 'straw') {
      const step = .95, n = Math.ceil(H / step), wave = (u, j) => .04 * Math.sin(u * 1.7 + j * 2.1) + .03 * Math.sin(u * 5.3 + j);
      g.fillStyle = 'rgba(255,238,196,.10)'; g.fillRect(0, 0, 1e5, 1e5); for (let i = 0; i < W * H / 9; i++) { const u = R(i, 1) * W, v = R(i, 2) * H; g.fillStyle = R(i, 3) > .5 ? 'rgba(255,232,170,.13)' : 'rgba(84,60,28,.08)'; g.beginPath(); quadL([[u - .9, v - .7], [u + .8, v - .8], [u + .9, v + .8], [u - .8, v + .7]]); g.fill(); }
      if (k > 5) { g.beginPath(); const m = k > 9 ? .13 : .26; for (let j = 0; j < n; j++) for (let u = (j % 2) * m / 2; u < W; u += m) { const h = R((u * 100 | 0) + j * 97, 4), a = H - j * step - h * .25, d = .3 + .62 * h; g.moveTo(X(u, a), Y(u, a)); g.lineTo(X(u + .1 * (h - .5), a - d), Y(u + .1 * (h - .5), a - d)); } stroke('rgba(104,74,30,.26)', Math.max(.4, k * .03), null, 'butt'); }
      for (let j = 1; j < n; j++) { const pts = []; for (let u = 0; u <= W + .3; u += .6) pts.push([u, H - j * step + wave(u, j)]); g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(X(...p), Y(...p)) : g.moveTo(X(...p), Y(...p))); stroke('rgba(92,64,26,.20)', Math.max(.5, k * .13), null, 'butt'); }
      g.beginPath(); g.moveTo(X(0, H - .12), Y(0, H - .12)); g.lineTo(X(W, H - .12), Y(W, H - .12)); stroke('rgba(255,236,180,.35)', k * .16, null, 'butt');
    } else if (kind === 'snow') {
      for (let i = 0; i < 1 + W * H / 16; i++) { const u = R(i, 1) * W, v = R(i, 2) * H, l = 1.4 + 2 * R(i, 3); g.beginPath(); g.moveTo(X(u - l, v), Y(u - l, v)); g.quadraticCurveTo(X(u, v - .3), Y(u, v - .3), X(u + l, v + .1), Y(u + l, v + .1)); stroke(i % 3 ? 'rgba(255,255,255,.38)' : 'rgba(150,176,200,.14)', k * (.3 + .4 * R(i, 4))); }
      if (k > 4) { g.beginPath(); for (let i = 0; i < W * H / 11; i++) { const u = R(i, 5) * W, v = R(i, 6) * H, l = .5 + 1.4 * R(i, 7); g.moveTo(X(u, v), Y(u, v)); g.quadraticCurveTo(X(u + l / 2, v + .22), Y(u + l / 2, v + .22), X(u + l, v), Y(u + l, v)); } stroke('rgba(136,164,190,.38)', Math.max(.5, k * .06)); }
      g.beginPath(); for (let u = 0; u <= W + .5; u += .5) { const v = H - .34 + .1 * Math.sin(u * 1.9 + id); u ? g.lineTo(X(u, v), Y(u, v)) : g.moveTo(X(u, v), Y(u, v)); } stroke('rgba(140,166,190,.55)', Math.max(.6, k * .1)); g.beginPath(); g.moveTo(X(0, H - .1), Y(0, H - .1)); g.lineTo(X(W, H - .1), Y(W, H - .1)); stroke('#ffffff', k * .3, null, 'butt');
    } else if (kind === 'turf') {
      for (let i = 0; i < W * H / 1.6; i++) blob(R(i, 1) * W, R(i, 2) * H, .3 + .5 * R(i, 3), ['rgba(118,146,74,.5)', 'rgba(170,190,112,.45)', 'rgba(98,126,66,.4)'][i % 3]);
      if (k > 5) { g.beginPath(); for (let i = 0; i < W * H * 1.3; i++) { const u = R(i, 4) * W, v = R(i, 5) * H; for (const e of [-.14, 0, .14]) { g.moveTo(X(u, v), Y(u, v)); g.lineTo(X(u + e, v - .28), Y(u + e, v - .28)); } } stroke('rgba(74,100,46,.55)', Math.max(.4, k * .04)); for (let i = 0; i < W * H / 7; i++) blob(R(i, 6) * W, R(i, 7) * H, .09, ['#fff6d8', '#f0c64a', '#e59ab0'][i % 3]); }
      g.beginPath(); g.moveTo(X(0, H - .1), Y(0, H - .1)); g.lineTo(X(W, H - .1), Y(W, H - .1)); stroke('#8a6f4a', k * .2, null, 'butt');
    } else for (let i = 0; i < W * H / 1.2; i++) { const v = H * (1 - R(i, 2) * R(i, 8)); blob(R(i, 1) * W, v, .2 + .42 * R(i, 3), ['rgba(104,132,62,.55)', 'rgba(150,170,88,.5)', 'rgba(92,86,52,.3)', 'rgba(126,152,74,.5)'][i % 4]); }
    g.restore();
    function quadL(q) { q.forEach((p, i) => i ? g.lineTo(X(...p), Y(...p)) : g.moveTo(X(...p), Y(...p))); g.closePath(); }
  }
  // ---- flat tops of the newest city: the colour says what lies on it
  const TOPS = { '#e9ecee': 'panel', '#b9c2c9': 'alu', '#7f8a94': 'stone', '#bfe0ea': 'glass', '#8fb07a': 'green' };
  function cityTop(p, b, what, st) {                  // a house of several parts is drawn in layers, so that its parts share one rim
    if (st === undefined) { const A = b.parts.filter(q => q.roof === 'flat' && q.col === p.col); if (A[0] === p) for (let s = 0; s < 4; s++) for (const q of A) cityTop(q, b, what, s); return; }
    const cs = Math.cos(p.a), sn = Math.sin(p.a), W = p.w / 2, D = p.d / 2, M = (u, v) => [p.x + u * cs - v * sn, p.y + u * sn + v * cs], Q = (u0, v0, u1, v1) => [M(u0, v0), M(u1, v0), M(u1, v1), M(u0, v1)], R = (a, z) => Ground.hash(b.id, a, z);
    const fill = (q, f, x, y) => { g.fillStyle = f; g.beginPath(); quad(q, x, y); g.fill(); }, seg = (a, z) => { g.moveTo(tx(a[0]), ty(a[1])); g.lineTo(tx(z[0]), ty(z[1])); };
    // a rim of glass wall seen from straight above, then the parapet
    if (st === 0) { g.beginPath(); quad(Q(-W, -D, W, D)); stroke('#54707e', 2 * (k > 2.2 ? Math.max(.6, Math.min(1.4, k * .1)) : .6)); return; }
    if (st === 1) { fill(Q(-W, -D, W, D), '#8fc4d8'); const gr = g.createLinearGradient(tx(M(-W, -D)[0]), ty(M(-W, -D)[1]), tx(M(W, D)[0]), ty(M(W, D)[1])); gr.addColorStop(0, 'rgba(255,255,255,.75)'); gr.addColorStop(.35, 'rgba(255,255,255,.1)'); gr.addColorStop(.6, 'rgba(255,255,255,.55)'); gr.addColorStop(1, 'rgba(40,80,110,.25)'); fill(Q(-W, -D, W, D), gr); return; }
    const e = .42, w = W - e, d = D - e; if (st === 2) { fill(Q(-w, -d, w, d), what === 'stone' ? '#e3e6e8' : '#f8faf9'); return; } const a = w - .34, c = d - .34, cell = (n, L) => Math.max(1, Math.round(L / n));
    if (what === 'panel') { fill(Q(-a, -c, a, c), '#dfe4e6'); g.beginPath(); for (let i = 1, n = cell(2.4, 2 * a); i < n; i++) seg(M(-a + 2 * a * i / n, -c), M(-a + 2 * a * i / n, c)); for (let i = 1, n = cell(2.4, 2 * c); i < n; i++) seg(M(-a, -c + 2 * c * i / n), M(a, -c + 2 * c * i / n)); stroke('rgba(150,164,172,.7)', Math.max(.4, k * .06), null, 'butt'); }
    if (what === 'alu') { fill(Q(-a, -c, a, c), '#b9c2c9'); g.beginPath(); const lo = a > c, L = lo ? c : a; for (let v = -L + .7; v < L; v += .7) lo ? seg(M(-a, v), M(a, v)) : seg(M(v, -c), M(v, c)); stroke('rgba(110,124,134,.45)', Math.max(.4, k * .07), null, 'butt'); fill(lo ? Q(-a, -c, a, -c * .55) : Q(-a, -c, -a * .55, c), 'rgba(255,255,255,.22)'); }
    if (what === 'stone') {
      fill(Q(-a, -c, a, c), '#8a949d'); if (k > 3) { g.beginPath(); for (let v = -c + 1.2; v < c; v += 1.2) seg(M(-a, v), M(a, v)); for (let u = -a + 1.2; u < a; u += 1.2) seg(M(u, -c), M(u, c)); stroke('rgba(60,70,80,.28)', Math.max(.4, k * .04), null, 'butt'); }
      const s = R(1, 9) > .5 ? 1 : -1, u0 = Math.min(s * a * .94, s * a * .3), u1 = Math.max(s * a * .94, s * a * .3), T = [u0, -c * .92, u1, c * .3]; const own = !b.gear && b.parts.length < 2; if (k > 2 && own) fill(Q(...T), '#a98a68'); if (k > 4 && own) { g.beginPath(); for (let v = T[1] + .3; v < T[3]; v += .3) seg(M(u0, v), M(u1, v)); stroke('rgba(90,60,34,.35)', k * .04, null, 'butt'); }
      if (b.parts.length < 2) { g.beginPath(); quad(Q(-a + .2, -c + .2, a - .2, c - .2)); } else g.beginPath(); stroke(['#ffd98a', '#9fe3ee', '#f3a7c6'][b.id % 3], Math.max(.7, k * .12));
    }
    if (what === 'glass') {
      fill(Q(-a, -c, a, c), '#9fd0e2'); const n = cell(1.7, 2 * a), m = cell(1.7, 2 * c); for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const h = R(i * 31 + j, 5); if (h < .55) fill(Q(-a + 2 * a * i / n, -c + 2 * c * j / m, -a + 2 * a * (i + 1) / n, -c + 2 * c * (j + 1) / m), h < .2 ? 'rgba(255,255,255,.5)' : h < .4 ? 'rgba(60,120,150,.22)' : 'rgba(255,236,190,.35)'); }
      g.beginPath(); for (let i = 1; i < n; i++) seg(M(-a + 2 * a * i / n, -c), M(-a + 2 * a * i / n, c)); for (let j = 1; j < m; j++) seg(M(-a, -c + 2 * c * j / m), M(a, -c + 2 * c * j / m)); stroke('rgba(255,255,255,.85)', Math.max(.5, k * .09), null, 'butt'); g.beginPath(); seg(M(-a, 0), M(a, 0)); stroke('#f7fbfc', Math.max(.8, k * .22), null, 'butt');
      const z = .6 * Math.min(a, c), q = Q(-a + .5, c - .5 - z, -a + .5 + z, c - .5); fill(q, 'rgba(40,50,64,.3)', .3, .45); fill(q, '#eef1f2');
    }
    if (what === 'green') {
      fill(Q(-a, -c, a, c), '#d8cfb8'); const b0 = Q(-a + .5, -c + .5, a - .5, c - .5); fill(b0, '#93b478'); g.save(); g.beginPath(); quad(b0); g.clip(); for (let i = 0; i < a * c * 1.5; i++) { const q = M((R(i, 1) * 2 - 1) * a, (R(i, 2) * 2 - 1) * c); g.fillStyle = ['rgba(122,158,92,.6)', 'rgba(176,196,120,.55)', 'rgba(196,140,120,.35)'][i % 3]; g.beginPath(); g.arc(tx(q[0]), ty(q[1]), k * (.35 + .5 * R(i, 3)), 0, 7); g.fill(); }
      const v = (R(1, 4) - .5) * c * .6; fill(Q(-a, v - .5, a, v + .5), '#d8cfb8'); fill(Q(-.5, -c, .5, c), '#d8cfb8'); g.restore();
      for (let i = 0; i < 3 + a * c / 26; i++) { const u = (R(i, 6) * 2 - 1) * (a - 1.5), y = (R(i, 7) * 2 - 1) * (c - 1.5); if (Math.abs(u) < 1.2 || Math.abs(y - v) < 1.2) continue; const q = M(u, y), r = .55 + .5 * R(i, 8); g.fillStyle = 'rgba(40,48,40,.3)'; g.beginPath(); g.arc(tx(q[0] + .25), ty(q[1] + .35), r * k, 0, 7); g.fill(); g.fillStyle = ['#5f9350', '#74a45c', '#4f8560'][i % 3]; g.beginPath(); g.arc(tx(q[0]), ty(q[1]), r * k, 0, 7); g.fill(); }
    }
  }
  function joinedRoof(b, J) {
    const edge = k > 2.2 ? Math.max(.6, Math.min(1.6, k * .12)) : .6; for (const p of J.P) { g.beginPath(); quad(corner(p)); stroke('#5d4a3c', edge * 2); }
    for (const f of J.out) { const c = hex(f.col, lit(f.n[0], f.n[1])); g.fillStyle = c; g.beginPath(); for (const s of f.S) { s.forEach((p, i) => i ? g.lineTo(tx(p[0]), ty(p[1])) : g.moveTo(tx(p[0]), ty(p[1]))); g.closePath(); } g.fill(); stroke(c, .5); }
    for (const f of J.out) { f.cv = cover(f.th ? 'thatch' : '', f.col); if (f.cv && k > 2.6) skin(f.cv, f.S, f.n[0], f.n[1], b.id, f.col); }
    if (k > 2.6) { const step = k > 5 ? 1 : 2; for (const th of [false, true]) { g.beginPath(); for (const f of J.out) if (f.th === th && !(k > 2.6 && f.cv && f.cv !== 'moss')) for (const r of f.rows) if (r[4] % step === 0) { g.moveTo(tx(r[0]), ty(r[1])); g.lineTo(tx(r[2]), ty(r[3])); } stroke(th ? 'rgba(110,75,30,.35)' : 'rgba(70,40,30,.24)', Math.max(.5, k * .07), null, 'butt'); }
      if (k > 7) { g.beginPath(); for (const f of J.out) if (!f.cv || f.cv === 'moss') for (const r of f.rows) { const L = Math.hypot(r[2] - r[0], r[3] - r[1]), s0 = (r[0] - f.o[0]) * f.t[0] + (r[1] - f.o[1]) * f.t[1], off = (r[4] % 2) * .3; for (let q = Math.ceil((s0 - off) / .6) * .6 + off; q < s0 + L; q += .6) { const x = r[0] + f.t[0] * (q - s0), y = r[1] + f.t[1] * (q - s0); g.moveTo(tx(x), ty(y)); g.lineTo(tx(x + f.n[0] * .55), ty(y + f.n[1] * .55)); } } stroke('rgba(70,40,30,.24)', k * .045, null, 'butt'); } }
    for (const [p, q, col] of J.ridge) { g.beginPath(); g.moveTo(tx(p[0]), ty(p[1])); g.lineTo(tx(q[0]), ty(q[1])); stroke(hex(col, 1.18), Math.max(.6, k * .16)); }
  }
  // two lines that meet below the ground have no portal there: the end of one tunnel lies inside the tunnel of the other line
  let _fr = null;
  function front(r, t, e) {
    if (!_fr) { _fr = new Map(); const L = [];
      for (const q of World.rails) for (const u of q.tn || []) for (const z of [0, u.length - 2]) { if (inTunnel(q, u[z], u[z + 1])) continue; const j = z ? z - 2 : 2; L.push({ x: u[z], y: u[z + 1], a: Math.atan2(u[j + 1] - u[z + 1], u[j] - u[z]) }); }
      for (const c of L) { if (c.d) continue; const G = L.filter(o => !o.d && Math.hypot(o.x - c.x, o.y - c.y) < 6 && Math.cos(o.a - c.a) > .8); G.forEach(o => o.d = 1); const ax = G.reduce((s, o) => s + Math.cos(o.a), 0), ay = G.reduce((s, o) => s + Math.sin(o.a), 0), a = Math.atan2(ay, ax), v = G.map(o => -o.x * Math.sin(a) + o.y * Math.cos(a)), u = G.map(o => o.x * Math.cos(a) + o.y * Math.sin(a)), lo = Math.min(...v), hi = Math.max(...v), m = (lo + hi) / 2, n = Math.min(...u); _fr.set(c.x + ',' + c.y, { x: n * Math.cos(a) - m * Math.sin(a), y: n * Math.sin(a) + m * Math.cos(a), a, h: 2.4 + (hi - lo) / 2 }); }
    }
    return _fr.get(t[e] + ',' + t[e + 1]);
  }
  const _inT = new Map();
  function inTunnel(r, x, y) {
    const key = x + ',' + y; if (_inT.has(key)) return _inT.get(key); let hit = false;
    for (const o of World.rails) { if (o === r || hit) continue; for (const t of o.tn || []) { const n = t.length; if (Math.min(Math.hypot(t[0] - x, t[1] - y), Math.hypot(t[n - 2] - x, t[n - 1] - y)) < 5) continue;
      for (let i = 0; i < n - 2; i += 2) { const dx = t[i + 2] - t[i], dy = t[i + 3] - t[i + 1], u = Math.max(0, Math.min(1, ((x - t[i]) * dx + (y - t[i + 1]) * dy) / (dx * dx + dy * dy || 1))); if (Math.hypot(t[i] + dx * u - x, t[i + 1] + dy * u - y) < 2.5) { hit = true; break; } } if (hit) break; } }
    _inT.set(key, hit); return hit;
  }
  function roof(p, b, i) {
    const c = corner(p), col = p.col, edge = k > 2.2 ? Math.max(.6, Math.min(1.6, k * .12)) : .6, line = '#5d4a3c';
    const cs = Math.cos(p.a), sn = Math.sin(p.a);
    if (p.roof === 'grassroof') { g.fillStyle = col; g.beginPath(); quad(c); g.fill(); stroke('#6f8a4c', Math.max(1, k * .8)); if (k > 2) { g.fillStyle = '#a9c77c'; for (let i = 0; i < p.w * p.d / 9; i++) { const u = (Ground.hash(i, 3, 41) - .5) * p.w * .9, v = (Ground.hash(i, 5, 41) - .5) * p.d * .9; g.beginPath(); g.arc(tx(p.x + u * cs - v * sn), ty(p.y + u * sn + v * cs), k * .35, 0, 7); g.fill(); } } return; }
    if (p.roof === 'rafters') { g.fillStyle = '#d9cbb0'; g.beginPath(); quad(c); g.fill(); stroke(line, edge); if (k > .9) { const W = (u, v) => [tx(p.x + u * cs - v * sn), ty(p.y + u * sn + v * cs)], n = Math.max(3, Math.round(p.w / 1.4)); g.beginPath(); for (let i = 0; i <= n; i++) { const u = -p.w / 2 + p.w * i / n; g.moveTo(...W(u, -p.d / 2 - .3)); g.lineTo(...W(u, p.d / 2 + .3)); } stroke(hex(col, .82), Math.max(.6, k * .24), null, 'butt'); g.beginPath(); for (const v of [-p.d / 4, 0, p.d / 4]) { g.moveTo(...W(-p.w / 2, v)); g.lineTo(...W(p.w / 2, v)); } stroke(hex(col, 1.05), Math.max(.7, k * .3), null, 'butt'); } return; }
    if (p.roof === 'dome' || p.roof === 'cone' || p.roof === 'round') {
      const x = tx(p.x), y = ty(p.y), r = p.w / 2 * k;
      if (p.roof === 'cone') { const n = 10; for (let j = 0; j < n; j++) { const a = j / n * 6.2832, m = a + Math.PI / n; g.fillStyle = hex(col, lit(Math.cos(m), Math.sin(m)) + .12 * (Math.cos(m) * -.67 + Math.sin(m) * -.74)); g.beginPath(); g.moveTo(x, y); g.arc(x, y, r, a, a + 6.2832 / n + .02); g.fill(); } if (k > 3) { g.beginPath(); for (let q = .25; q < 1; q += .25) { g.moveTo(x + r * q, y); g.arc(x, y, r * q, 0, 7); } stroke('rgba(60,45,40,.25)', k * .07); } }
      else { const gr = g.createRadialGradient(x - r * .35, y - r * .4, r * .05, x, y, r); gr.addColorStop(0, hex(col, 1.28)); gr.addColorStop(.55, hex(col, 1)); gr.addColorStop(1, hex(col, .72)); g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); if (k > 3) { g.beginPath(); for (let j = 0; j < 8; j++) { g.moveTo(x, y); g.lineTo(x + Math.cos(j * .785) * r, y + Math.sin(j * .785) * r); } stroke('rgba(60,45,60,.18)', k * .08); } }
      g.beginPath(); g.arc(x, y, r, 0, 7); stroke(line, edge); g.fillStyle = '#f6e7b8'; g.beginPath(); g.arc(x, y, Math.max(.7, k * .45), 0, 7); g.fill(); return;
    }
    if (p.roof === 'flat' && (b.kind === 'canopy' || b.kind === 'footbridge')) { g.fillStyle = col; g.beginPath(); quad(c); g.fill(); stroke(line, edge); if (k > 2) { const v = p.w > p.d, L = Math.max(p.w, p.d); g.beginPath(); for (let t = 2 / L; t < 1; t += (b.kind === 'canopy' ? 3 : .7) / L) { const a = v ? mid(c[0], c[1], t) : mid(c[0], c[3], t), q = v ? mid(c[3], c[2], t) : mid(c[1], c[2], t); g.moveTo(tx(a[0]), ty(a[1])); g.lineTo(tx(q[0]), ty(q[1])); } stroke('rgba(60,70,80,.35)', k * .12); } return; }
    if (p.roof === 'gassho') {                          // very steep thatch: two long faces, cross poles on the ridge
      const v = p.d >= p.w, L = (v ? p.d : p.w) / 2, W = (v ? p.w : p.d) / 2, t = v ? p.a + Math.PI / 2 : p.a, C = Math.cos(t), S = Math.sin(t), P = (u, w) => [p.x + C * u - S * w, p.y + S * u + C * w], q4 = (a, b, c1, d) => [P(...a), P(...b), P(...c1), P(...d)];
      for (const s of [-1, 1]) { const l = (-S * s) * -.67 + (C * s) * -.74; g.fillStyle = hex(col, 1 + l * .34); g.beginPath(); quad(q4([-L, 0], [L, 0], [L, s * W], [-L, s * W])); g.fill();
        if (k > 2) { g.beginPath(); for (let i = 1; i < 7; i++) { const a = P(-L, s * W * i / 7), b = P(L, s * W * i / 7); g.moveTo(tx(a[0]), ty(a[1])); g.lineTo(tx(b[0]), ty(b[1])); } stroke('rgba(80,60,25,.30)', k * .1); }
        const n = 9, hh = (a, z) => Ground.hash(a, b.id, z), m0 = l > 0 ? .8 : .62, edgeLine = (f, lo) => { g.beginPath(); for (let i = 0; i <= n; i++) { const a = P(-L + 2 * L * i / n, s * W * (lo + .16 * hh(i, s + 7))); i ? g.lineTo(tx(a[0]), ty(a[1])) : g.moveTo(tx(a[0]), ty(a[1])); } for (const u of [L, -L]) { const a = P(u, s * W); g.lineTo(tx(a[0]), ty(a[1])); } g.fillStyle = f; g.fill(); };
        edgeLine('rgba(112,128,62,.26)', m0); edgeLine('rgba(96,116,54,.26)', m0 + .1);      // moss creeps up from the eaves, more on the shady side
        if (hh(3, s + 21) < .3) { const u0 = -L + 2 * L * (.1 + .5 * hh(4, s)), u1 = u0 + 2 * L * (.2 + .15 * hh(5, s)); g.fillStyle = 'rgba(222,196,128,.55)'; g.beginPath(); quad(q4([u0, s * W * .08], [u1, s * W * .08], [u1, s * W], [u0, s * W])); g.fill(); } }      // a stretch thatched anew
      g.beginPath(); quad(c); stroke('#5d4a2c', edge); const a = P(-L, 0), z = P(L, 0); g.beginPath(); g.moveTo(tx(a[0]), ty(a[1])); g.lineTo(tx(z[0]), ty(z[1])); stroke('#6b5226', Math.max(1, k * .8), null, 'butt'); if (k > 2.4) { g.beginPath(); for (let u = -L + 1; u < L; u += 2.4) { const m = P(u, -.95), o = P(u, .95); g.moveTo(tx(m[0]), ty(m[1])); g.lineTo(tx(o[0]), ty(o[1])); } stroke('#3f3018', k * .16); } return;
    }
    if (p.roof === 'flat' && k > .8 && TOPS[col] && (b.kind === 'tower_b' || b.kind === 'shop_b' || b.kind === 'house')) { cityTop(p, b, TOPS[col]); return; }
    if (p.roof === 'flat') {
      g.fillStyle = col; g.beginPath(); quad(c); g.fill(); stroke(line, edge);
      if (k > 1.6) { const q = corner({ ...p, w: p.w - 1.1, d: p.d - 1.1 }); g.fillStyle = hex(col, .92); g.beginPath(); quad(q); g.fill(); g.beginPath(); quad(q); stroke(hex(col, .72), Math.max(.5, k * .12)); }
      if (k > 3 && i === 0 && !b.plain && (!b.gear || b.kind === 'ware')) { const h = Ground.hash(b.id, 1, 1), px = (Ground.hash(b.id, 3, 1) > .5 ? 1 : -1) * p.w * (.26 + .06 * h), py = (Ground.hash(b.id, 2, 1) > .5 ? 1 : -1) * p.d * (.24 + .06 * h); const t = (w, d, u, v, f) => { g.fillStyle = f; g.beginPath(); quad(corner({ x: p.x + u * cs - v * sn, y: p.y + u * sn + v * cs, w, d, a: p.a })); g.fill(); }; if (b.kind === 'ware') { for (let j = -1; j < 2; j++) t(p.w * .2, p.d * .3, j * p.w * .28, 0, '#c3d6dc'); } else { t(2.6, 2.2, px + .25, py + .3, 'rgba(60,45,30,.25)'); t(2.6, 2.2, px, py, hex(col, 1.08)); if (h > .45) { t(2.6, 1.7, -px, -py, ['#a3475a', '#3f8a92', '#c98f3a'][b.id % 3]); t(1.9, 1.1, -px, -py, '#f0dfb6'); } } }
      return;
    }
    if (p.roof === 'glass') {
      // a glasshouse: beds and plants show through the panes, one gable per 5 to 6 m of width, some vents stand open
      g.fillStyle = col; g.beginPath(); quad(c); g.fill();
      const lw = p.w >= p.d, GL = (lw ? p.w : p.d) / 2, GW = (lw ? p.d : p.w) / 2, G = (u, v) => { const e = lw ? u : -v, f = lw ? v : u; return [p.x + e * cs - f * sn, p.y + e * sn + f * cs]; };
      const box = (u0, u1, v0, v1) => [G(u0, v0), G(u1, v0), G(u1, v1), G(u0, v1)], gh = (a, z) => Ground.hash(b.id * 7 + i, a, z), n = Math.max(1, Math.round(2 * GW / 5.6)), sw = 2 * GW / n;
      if (k > 2.2 && (b.kind === 'greenhouse' || b.kind === 'glasshouse')) {
        const crops = ['#6f9f58', '#86ad5e', '#5d9066', '#97b46a'], bloom = ['#d9705f', '#e8c25a', '#dc8fb0', '#f2ead4', '#8f7fc0'];
        for (let m = 0; m < n; m++) for (const e of [-1, 1]) {      // two beds under each gable, a path between them
          const v0 = -GW + sw * (m + .5) + e * sw * .27, bw = sw * .15;
          for (let u = -GL + .8, z = 0; u < GL - 1.2; z++) {
            const u1 = Math.min(GL - .8, u + 4.5 + 4 * gh(z, m * 3 + e)), t = gh(z + 40, m * 3 + e), f = crops[Math.floor(t * 4)], fl = t * 40 % 1 < .4 ? bloom[Math.floor(t * 400 % 5)] : null;
            g.fillStyle = '#a98f6c'; g.beginPath(); quad(box(u, u1 - .5, v0 - bw, v0 + bw)); g.fill();
            if (t > .08) {
              const st = k > 5 ? .8 : 1.5, R = bw * (k > 5 ? .62 : .95);
              g.fillStyle = f; g.beginPath();
              for (let a = u + .5; a < u1 - .8; a += st) for (const w of k > 5 ? [-.5, .5] : [0]) { const q = G(a + .16 * gh(a * 10 | 0, z), v0 + w * bw), r = R * (.8 + .35 * gh(z, a * 10 | 0)); g.moveTo(tx(q[0]) + r * k, ty(q[1])); g.arc(tx(q[0]), ty(q[1]), r * k, 0, 7); }
              g.fill();
              if (fl && k > 5) { g.fillStyle = fl; g.beginPath(); for (let a = u + .5; a < u1 - .8; a += st) for (const w of [-.5, .5]) { const q = G(a + .1, v0 + w * bw + .06); g.moveTo(tx(q[0]) + .13 * k, ty(q[1])); g.arc(tx(q[0]), ty(q[1]), .13 * k, 0, 7); } g.fill(); }
            }
            u = u1;
          }
        }
        g.globalAlpha = .4; g.fillStyle = '#dcecea'; g.beginPath(); quad(c); g.fill(); g.globalAlpha = 1;      // the glass over them
      }
      if (k > 1) {
        for (let m = 0; m < n; m++) { const v0 = -GW + sw * m; g.fillStyle = 'rgba(255,255,255,.2)'; g.beginPath(); quad(box(-GL, GL, v0, v0 + sw / 2)); g.fill(); g.fillStyle = 'rgba(70,110,120,.1)'; g.beginPath(); quad(box(-GL, GL, v0 + sw / 2, v0 + sw)); g.fill(); }
        g.beginPath(); for (let u = -GL + 2.2; u < GL - .6; u += 2.2) { const a = G(u, -GW), q = G(u, GW); g.moveTo(tx(a[0]), ty(a[1])); g.lineTo(tx(q[0]), ty(q[1])); } stroke('rgba(255,255,255,.75)', Math.max(.5, k * .08));
        g.beginPath(); for (let m = 1; m < n; m++) { const a = G(-GL, -GW + sw * m), q = G(GL, -GW + sw * m); g.moveTo(tx(a[0]), ty(a[1])); g.lineTo(tx(q[0]), ty(q[1])); } if (n > 1) stroke('#8fb0b2', Math.max(.6, k * .22));
        g.beginPath(); for (let m = 0; m < n; m++) { const v = -GW + sw * (m + .5), a = G(-GL, v), q = G(GL, v); g.moveTo(tx(a[0]), ty(a[1])); g.lineTo(tx(q[0]), ty(q[1])); } stroke('#f7fcfb', Math.max(.8, k * .2));
        if (k > 3) for (let m = 0; m < n; m++) for (let u = -GL + 2.2, z = 0; u < GL - 2.4; u += 2.2, z++) if (gh(z + 90, m) < .22) { const v = -GW + sw * (m + .5) + .1, q = box(u + .15, u + 2.05, v, v + sw * .2); g.fillStyle = 'rgba(40,70,78,.28)'; g.beginPath(); quad(q, .12, .22); g.fill(); g.fillStyle = '#eef7f6'; g.beginPath(); quad(q); g.fill(); g.beginPath(); quad(q); stroke('#7fa3a8', Math.max(.4, k * .06)); }
      }
      g.beginPath(); quad(c); stroke('#7fa3a8', edge); return;
    }
    const long = p.w >= p.d, q = long ? c : [c[1], c[2], c[3], c[0]], half = Math.min(p.w, p.d) / 2, len = Math.max(p.w, p.d), hipped = p.roof === 'hip' || p.roof === 'thatch', inset = hipped ? Math.min(.46, half * .85 / len) : 0;
    const m1 = mid(q[0], q[3]), m2 = mid(q[1], q[2]), r1 = mid(m1, m2, inset), r2 = mid(m1, m2, 1 - inset);
    const nx = (q[0][0] - q[3][0]) / (half * 2), ny = (q[0][1] - q[3][1]) / (half * 2), ux = (q[1][0] - q[0][0]) / len, uy = (q[1][1] - q[0][1]) / len;
    const soft4 = hipped && b.kind === 'cloud', arcs = () => { const R = Math.min(p.w, p.d) * .3; g.beginPath(); for (let i = 0; i < 4; i++) { const a = c[i], z = c[(i + 1) % 4], o = c[(i + 2) % 4], h = Math.min(.5, R / Math.hypot(z[0] - a[0], z[1] - a[1])), h2 = Math.min(.5, R / Math.hypot(o[0] - z[0], o[1] - z[1])), s = mid(a, z, 1 - h), e = mid(z, o, h2); i ? g.lineTo(tx(s[0]), ty(s[1])) : g.moveTo(tx(s[0]), ty(s[1])); g.quadraticCurveTo(tx(z[0]), ty(z[1]), tx(e[0]), ty(e[1])); } g.closePath(); }; if (soft4) { g.save(); arcs(); g.clip(); }
    const F = [[[r1, r2, q[1], q[0]], nx, ny], [[r2, r1, q[3], q[2]], -nx, -ny]]; if (hipped) F.push([[r1, r1, q[0], q[3]], -ux, -uy], [[r2, r2, q[2], q[1]], ux, uy]);
    const n = Math.max(2, Math.round(half / (k > 5 ? .55 : .95)));
    for (const [f, a, d] of F) { g.fillStyle = hex(col, lit(a, d)); g.beginPath(); quad(f); g.fill(); if (k > 2.6) { const cv = cover(p.roof, col); if (cv) skin(cv, [f], a, d, b.id, col); if (!cv || cv === 'moss') tiles(f, 0, n, 'rgba(70,40,30,.24)'); } }
    if (k > 1.2) { g.beginPath(); g.moveTo(tx(r1[0]), ty(r1[1])); g.lineTo(tx(r2[0]), ty(r2[1])); if (hipped) for (const [a, e] of [[r1, q[0]], [r1, q[3]], [r2, q[1]], [r2, q[2]]]) { g.moveTo(tx(a[0]), ty(a[1])); g.lineTo(tx(e[0]), ty(e[1])); } stroke(hex(col, 1.18), Math.max(.6, k * .16)); }
    if (soft4) { g.restore(); arcs(); stroke(line, edge); return; }
    g.beginPath(); quad(c); stroke(line, edge);
  }
  // ---- what stands on a roof. Every house draws its own lot: windows in the slope, dormers, chimneys, panels, moss, mended tiles; the kind of house decides what is likely.
  const SMALL = new Set(['house', 'stone', 'cabin', 'chalet', 'cloud', 'shop', 'shop_b', 'flats', 'public', 'machiya', 'hut', 'adobe']);
  const rise = (p, x, y) => {                          // height of one pitched part above its eaves at a place, or -1 beside it
    const t = p.w >= p.d ? p.a : p.a + Math.PI / 2, c = Math.cos(t), s = Math.sin(t), u = (x - p.x) * c + (y - p.y) * s, v = -(x - p.x) * s + (y - p.y) * c, L = Math.max(p.w, p.d) / 2, H = Math.min(p.w, p.d) / 2;
    if (Math.abs(u) > L || Math.abs(v) > H) return -1; const e = p.roof === 'gable' ? 9e9 : (L - Math.abs(u)) * H / Math.max(.1, Math.min(H * .85, L * .92)); return Math.min(H - Math.abs(v), e);
  };
  // big halls: daylight strips in both slopes, vents along the ridge, sheets put in later, a gutter line
  const HALL = new Set(['ware', 'factory', 'freight', 'barn', 'market', 'school', 'hospital', 'station', 'canopy']);
  function hallTop(b) {
    if (!HALL.has(b.kind) || k < 2) return; const S = b.parts.filter(p => p.roof === 'gable' || p.roof === 'hip');
    S.forEach((p, i) => {
      if (p.w * p.d < 200) return; const t = p.w >= p.d ? p.a : p.a + Math.PI / 2, cs = Math.cos(t), sn = Math.sin(t), L = Math.max(p.w, p.d) / 2, H = Math.min(p.w, p.d) / 2, R = (a, z) => Ground.hash(b.id * 5 + i, a, z);
      const at = (u, v) => [p.x + u * cs - v * sn, p.y + u * sn + v * cs], Q = (u0, u1, v0, v1) => [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)];
      const free = P => P.every(q => { const h = rise(p, q[0], q[1]); return h > 0 && b.parts.every(o => o === p || (PITCH[o.roof] ? rise(o, q[0], q[1]) < h - .1 : !inPart(o, q))); });
      const fill = (P, c, x, y) => { g.fillStyle = c; g.beginPath(); quad(P, x, y); g.fill(); };
      const barn = b.kind === 'barn', soft = b.kind === 'school' || b.kind === 'hospital' || b.kind === 'station', step = (soft ? 7.5 : barn ? 8.5 : 6) + 2.5 * R(1, 1), n = Math.floor((2 * L - 3) / step), off = -(n - 1) * step / 2;
      for (let j = 0; j < 2 + L / 7; j++) { const u = (R(j, 2) * 2 - 1) * (L - 3), e = R(j, 3) > .5 ? 1 : -1, w = 1 + 1.6 * R(j, 4), v = H * (.12 + .4 * R(j, 5)), P = Q(u - w / 2, u + w / 2, e * v, e * (v + H * .3)); if (free(P)) fill(P, R(j, 6) > .5 ? 'rgba(255,240,220,.13)' : 'rgba(40,28,26,.1)'); }
      for (let j = 0; j < n; j++) for (const e of [-1, 1]) {
        const u = off + j * step; if (soft) {                                     // framed roof windows, some pairs left out
          if (R(j, 8 + e) < .35) continue; const P = Q(u - .6, u + .6, e * H * .38, e * (H * .38 + 1.5)), I = Q(u - .47, u + .47, e * (H * .38 + .13), e * (H * .38 + 1.37)); if (free(P)) { fill(P, 'rgba(50,40,40,.35)', .08, .14); fill(P, '#ece7da'); fill(I, '#86b4cc'); fill(Q(u - .4, u - .05, e * (H * .38 + .2), e * (H * .38 + 1.2)), 'rgba(255,255,255,.4)'); } }
        else { const w = barn ? .5 : .62, P = Q(u - w, u + w, e * H * .2, e * H * .84); if (free(P)) { fill(P, 'rgba(214,232,232,.62)'); fill(Q(u - w, u - w + .22, e * H * .2, e * H * .84), 'rgba(255,255,255,.4)'); if (k > 4) { g.beginPath(); for (let f = .36; f < .8; f += .16) { const a = at(u - w, e * H * f), z = at(u + w, e * H * f); g.moveTo(tx(a[0]), ty(a[1])); g.lineTo(tx(z[0]), ty(z[1])); } stroke('rgba(90,120,126,.4)', Math.max(.5, k * .06)); } } }
      }
      const ridge = p.roof === 'gable' ? L : L - H * .85;                          // turning vents, or on a barn one long ridge vent
      if (barn) { const P = Q(-ridge * .7, ridge * .7, -.42, .42); if (free(Q(-ridge * .7, ridge * .7, -.2, .2))) { fill(P, 'rgba(50,36,34,.3)', .14, .24); fill(P, hex(p.col, .82)); g.beginPath(); quad(P); stroke('rgba(60,40,36,.55)', Math.max(.5, k * .07)); } }
      else for (let j = 0; j <= n; j += 2) { const u = off + (j - .5) * step, q = at(u, 0); if (Math.abs(u) > ridge - 1 || !b.parts.every(o => o === p || !inPart(o, q))) continue; const x = tx(q[0]), y = ty(q[1]), r = .46 * k; g.fillStyle = 'rgba(40,34,40,.3)'; g.beginPath(); g.arc(x + r * .45, y + r * .7, r, 0, 7); g.fill(); g.fillStyle = '#c9ced0'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); stroke('#7d8589', Math.max(.5, k * .07)); if (k > 5) { g.beginPath(); for (let a = 0; a < 6.2; a += .785) { g.moveTo(x, y); g.lineTo(x + r * .85 * Math.cos(a), y + r * .85 * Math.sin(a)); } stroke('#9aa3a7', Math.max(.4, k * .05)); g.fillStyle = '#eef0f0'; g.beginPath(); g.arc(x, y, r * .3, 0, 7); g.fill(); } }
    });
  }
  const inPart = (o, q) => { const c = Math.cos(o.a), s = Math.sin(o.a), x = q[0] - o.x, y = q[1] - o.y; return Math.abs(x * c + y * s) < o.w / 2 && Math.abs(-x * s + y * c) < o.d / 2; };
  function roofTop(b) {
    if (!SMALL.has(b.kind) || b.plain) return; const S = b.parts.filter(p => PITCH[p.roof]); if (!S.length) return;
    let n = 0; const id = b.id, R = () => Ground.hash(id, ++n, 77), pick = a => a[Math.min(a.length - 1, a.length * R() | 0)], used = [];
    const main = S.reduce((a, p) => p.w * p.d > a.w * a.d ? p : a), kind = b.kind;
    const frame = p => { const t = p.w >= p.d ? p.a : p.a + Math.PI / 2, c = Math.cos(t), s = Math.sin(t); return { p, L: Math.max(p.w, p.d) / 2, H: Math.min(p.w, p.d) / 2, t, at: (u, v) => [p.x + u * c - v * s, p.y + u * s + v * c], n: v => [-s * v, c * v] }; };
    const fill = (P, c) => { g.fillStyle = c; g.beginPath(); P.forEach((q, i) => i ? g.lineTo(tx(q[0]), ty(q[1])) : g.moveTo(tx(q[0]), ty(q[1]))); g.closePath(); g.fill(); };
    const line = (P, c, w) => { g.beginPath(); P.forEach((q, i) => i ? g.lineTo(tx(q[0]), ty(q[1])) : g.moveTo(tx(q[0]), ty(q[1]))); stroke(c, Math.max(.5, k * w), null, 'butt'); };
    const rect = (F, u, v, a, d) => [F.at(u - a / 2, v - d / 2), F.at(u + a / 2, v - d / 2), F.at(u + a / 2, v + d / 2), F.at(u - a / 2, v + d / 2)];
    const move = (P, x, y) => P.map(q => [q[0] + x, q[1] + y]);
    // a free place on one slope: the whole footprint must lie on this slope and nothing else may be near
    const spot = (F, a, d, v0, v1, side) => { for (let i = 0; i < 9; i++) { const sd = side || (R() > .5 ? 1 : -1), u = (R() * 2 - 1) * (F.L - a / 2 - .5), v = sd * (v0 + R() * Math.max(0, v1 - v0)); if (F.L < a / 2 + .5) return null; if (Math.abs(v) - d / 2 < .15 && v0 > .3 || Math.abs(v) + d / 2 > F.H - .1) continue;
      const Q = rect(F, u, v, a + .3, d + .1); if (!Q.every(q => { const h = rise(F.p, q[0], q[1]); return h > 0 && S.every(o => o === F.p || rise(o, q[0], q[1]) < h - .1); })) continue; const c = F.at(u, v), r = Math.hypot(a, d) / 2; if (used.some(o => Math.hypot(o[0] - c[0], o[1] - c[1]) < o[2] + r * .85)) continue; used.push([c[0], c[1], r]); return [u, v, sd]; } return null; };
    const fr = S.map(frame), M = frame(main), any = () => pick(fr);
    const skylight = (F, a, d, bars) => { const q = spot(F, a, d, F.H * .3, F.H * .72); if (!q) return; const [u, v, sd] = q, P = rect(F, u, v, a, d);
      fill(rect(F, u, v, a + .34, d + .34), 'rgba(58,44,40,.55)'); fill(P, '#f7f3e8'); const m = .1, A = [[u - a / 2 + m, v - sd * (d / 2 - m)], [u + a / 2 - m, v - sd * (d / 2 - m)], [u + a / 2 - m, v + sd * (d / 2 - m)], [u - a / 2 + m, v + sd * (d / 2 - m)]], G = A.map(e => F.at(e[0], e[1]));
      const p0 = F.at(u, v - sd * d / 2), p1 = F.at(u, v + sd * d / 2), gr = g.createLinearGradient(tx(p0[0]), ty(p0[1]), tx(p1[0]), ty(p1[1])); gr.addColorStop(0, '#4f86a6'); gr.addColorStop(.6, '#8fc3dc'); gr.addColorStop(1, '#d3ecf5'); fill(G, gr);
      const X = f => u - a / 2 + m + (a - 2 * m) * f, Y = f => v - sd * (d / 2 - m) + sd * (d - 2 * m) * f; fill([F.at(X(.08), Y(.62)), F.at(X(.5), Y(.06)), F.at(X(.72), Y(.06)), F.at(X(.08), Y(.92))], 'rgba(255,255,255,.55)'); fill([F.at(X(.6), Y(.94)), F.at(X(.94), Y(.48)), F.at(X(.94), Y(.62)), F.at(X(.72), Y(.94))], 'rgba(255,255,255,.4)');
      for (let i = 1; i < bars; i++) line([F.at(X(i / bars), Y(0)), F.at(X(i / bars), Y(1))], '#f7f3e8', .07); if (d > 1.1) line([F.at(X(0), Y(.5)), F.at(X(1), Y(.5))], '#f7f3e8', .07); line([F.at(u - a / 2, v + sd * d / 2), F.at(u + a / 2, v + sd * d / 2)], 'rgba(70,50,44,.7)', .09); };
    const dormer = (F, a, u, sd) => { const d = Math.min(F.H * .74, 2.6), v1 = F.H - .25, v0 = v1 - d, r = a / 2, Q = [[u - r, sd * v1], [u + r, sd * v1], [u + r, sd * (v0 + r * .5)], [u - r, sd * (v0 + r * .5)]].map(e => F.at(e[0], e[1])); if (Math.abs(u) + r > F.L - .4 || d < 1.3) return 0;
      const c = F.at(u, sd * (v0 + v1) / 2); if (used.some(o => Math.hypot(o[0] - c[0], o[1] - c[1]) < o[2] + r + .3) || !Q.every(q => { const h = rise(F.p, q[0], q[1]); return h > 0 && S.every(o => o === F.p || rise(o, q[0], q[1]) < h - .1); })) return 0; used.push([c[0], c[1], Math.max(r, d / 2)]);
      const E = (x, y) => F.at(u + x, sd * y), col = main.col, nr = F.n(1), ax = [F.at(1, 0)[0] - F.p.x, F.at(1, 0)[1] - F.p.y]; fill(move([E(-r, v1), E(r, v1), E(r, v0 + r), E(0, v0), E(-r, v0 + r)], .4, .48), 'rgba(40,28,40,.32)');
      fill([E(0, v0), E(0, v1), E(r + .12, v1), E(r + .12, v0 + r)], hex(col, lit(ax[0], ax[1]) * 1.04)); fill([E(0, v0), E(0, v1), E(-r - .12, v1), E(-r - .12, v0 + r)], hex(col, lit(-ax[0], -ax[1]) * 1.04)); line([E(0, v0), E(0, v1 + .06)], hex(col, 1.28), .14); line([E(-r - .12, v1), E(r + .12, v1)], '#f7f1e2', .2); if (k > 5) { line([E(-r * .6, v1 + .16), E(r * .6, v1 + .16)], '#7fb4cc', .16); for (let i = 1; i < 4; i++) for (const e of [-1, 1]) line([E(0, v0 + d * i / 4), E(e * (r + .1), Math.max(v0 + d * i / 4, v0 + r))], 'rgba(70,40,30,.22)', .045); } return 1; };
    const box = (F, u, v, a, d, c, h) => { const P = rect(F, u, v, a, d); fill(move(P, h * .45, h * .55), 'rgba(40,28,40,.32)'); fill(P, c); };
    const chimney = (F, t) => { const w = t === 'stone' ? 1.5 : t === 'twin' ? 1.9 : t === 'pipe' ? .5 : .95, d = t === 'stone' ? 1.2 : t === 'pipe' ? .5 : .85, q = spot(F, w, d, .05, F.H * .4); if (!q) return null; const [u, v] = q, c = F.at(u, v), dot = (x, y, r, f) => { g.fillStyle = f; g.beginPath(); g.arc(tx(x), ty(y), r * k, 0, 7); g.fill(); };
      if (t === 'pipe') { dot(c[0] + .45, c[1] + .55, .26, 'rgba(40,28,40,.32)'); dot(c[0], c[1], .3, '#8e979c'); dot(c[0], c[1], .17, '#3b4043'); return c; }
      const col = t === 'stone' ? '#a39a8b' : t === 'white' ? '#cdbfa6' : pick(['#a4604a', '#8f5a48', '#b57a58']); fill(rect(F, u, v, w + .3, d + .3), 'rgba(60,44,40,.45)'); box(F, u, v, w, d, col, 1.5); line([...rect(F, u, v, w - .14, d - .14), rect(F, u, v, w - .14, d - .14)[0]], hex(col, 1.22), .09);
      const pots = t === 'twin' ? [-.5, .5] : [0]; for (const e of pots) { const z = F.at(u + e, v); if (t === 'stone') fill(rect(F, u, v, .8, .5), '#3a302e'); else { dot(z[0], z[1], .27, '#c98662'); dot(z[0], z[1], .16, '#33292a'); } } return c; };
    const smoke = c => { for (let i = 0; i < 4; i++) { g.fillStyle = `rgba(250,248,242,${.34 - i * .07})`; g.beginPath(); g.arc(tx(c[0] + .5 + i * .85), ty(c[1] - .45 - i * .62), k * (.32 + i * .2), 0, 7); g.fill(); } };
    const mend = (F, c, m) => { for (let i = 0; i < m; i++) { const q = spot(F, .9 + R() * 1.6, .55, .2, F.H * .85); if (q) { fill(rect(F, q[0], q[1], .9 + R() * 1.2, .55), c); used.pop(); } } };
    const moss = F => { const sd = R() > .5 ? 1 : -1, u0 = (R() - .5) * F.L; for (let i = 0; i < 9; i++) { const u = u0 + (R() - .5) * 2.6, v = sd * (F.H - .2 - R() * R() * 1.6), q = F.at(u, v), h = rise(F.p, q[0], q[1]); if (h < .1 || S.some(o => o !== F.p && rise(o, q[0], q[1]) > h)) continue; g.fillStyle = ['rgba(110,142,76,.6)', 'rgba(136,164,92,.6)'][i % 2]; g.beginPath(); g.arc(tx(q[0]), ty(q[1]), k * (.16 + .24 * R()), 0, 7); g.fill(); } };
    const solar = F => { const c = 2 + (R() * 3 | 0), r = F.H > 3.6 && R() > .5 ? 2 : 1, a = c * 1.05, d = r * 1.65, sd = F.n(1)[1] > 0 ? 1 : -1, q = spot(F, a, d, F.H * .35, F.H * .65, sd); if (!q) return; box(F, q[0], q[1], a + .12, d + .12, '#c9d3d8', .25); fill(rect(F, q[0], q[1], a, d), '#2f5488'); for (let i = 1; i < c; i++) line([F.at(q[0] - a / 2 + i * 1.05, q[1] - d / 2), F.at(q[0] - a / 2 + i * 1.05, q[1] + d / 2)], '#c4d4e4', .06); if (r > 1) line([F.at(q[0] - a / 2, q[1]), F.at(q[0] + a / 2, q[1])], '#c4d4e4', .06); fill([F.at(q[0] - a / 2, q[1] - d / 2), F.at(q[0] - a / 2 + .8, q[1] - d / 2), F.at(q[0] - a / 2, q[1] + d / 2)], 'rgba(255,255,255,.16)'); };
    const terrace = F => { const q = spot(F, 2.6, Math.min(1.9, F.H * .55), F.H * .5, F.H * .62); if (!q) return; const d = Math.min(1.9, F.H * .55); fill(rect(F, q[0], q[1], 2.6, d), 'rgba(50,34,34,.55)'); fill(rect(F, q[0], q[1] + q[2] * .1, 2.4, d - .25), '#c9a473'); for (let i = 1; i < 6; i++) line([F.at(q[0] - 1.2 + i * .4, q[1] - d / 2 + .15), F.at(q[0] - 1.2 + i * .4, q[1] + d / 2 - .1)], 'rgba(110,76,44,.4)', .04); line([F.at(q[0] - 1.25, q[1] + q[2] * d / 2), F.at(q[0] + 1.25, q[1] + q[2] * d / 2)], '#fbf6ea', .12); const c = F.at(q[0] - .5, q[1]); g.fillStyle = pick(['#d9694f', '#4f8f8a', '#d9a23c']); g.beginPath(); g.arc(tx(c[0]), ty(c[1]), k * .42, 0, 7); g.fill(); };
    const ridgeBand = (F, c, w) => { const n = 24; let st = null; for (let i = 0; i <= n; i++) { const u = -F.L + (F.p.roof === 'gable' ? 0 : Math.min(F.H * .85, F.L * .9)) * (1 - 2 * i / n) + 2 * F.L * i / n, q = F.at(u, 0), ok = S.every(o => o === F.p || rise(o, q[0], q[1]) < F.H - .02); if (ok && !st) st = u; if (st !== null && (!ok || i === n)) { line([F.at(st, 0), F.at(u, 0)], c, w); st = null; } } };
    const vane = F => { const q = F.at((R() > .5 ? 1 : -1) * F.L * .5, 0); used.push([q[0], q[1], .6]); line([[q[0] - .7, q[1] + .2], [q[0] + .7, q[1] - .2]], '#3f3a36', .1); line([[q[0] - .2, q[1] - .5], [q[0] + .2, q[1] + .5]], '#3f3a36', .06); fill([[q[0] + .95, q[1] - .28], [q[0] + .5, q[1] - .42], [q[0] + .6, q[1] + .1]], '#c9963a'); };
    const vent = F => { const w = 1.8 + R() * 1.4, u = (R() - .5) * F.L, q = F.at(u, 0); used.push([q[0], q[1], w / 2]); box(F, u, 0, w, 1.3, hex(F.p.col, .86), .8); fill(rect(F, u, -.33, w, .66), hex(F.p.col, 1.16)); line([F.at(u - w / 2, 0), F.at(u + w / 2, 0)], hex(F.p.col, 1.4), .12); };
    const deck = F => { const q = spot(F, 2.7, 1.9, F.H * .4, F.H * .55); if (!q) return; box(F, q[0], q[1], 2.7, 1.9, '#b98f5f', .9); for (let i = 1; i < 7; i++) line([F.at(q[0] - 1.35 + i * .39, q[1] - .95), F.at(q[0] - 1.35 + i * .39, q[1] + .95)], 'rgba(90,60,34,.45)', .05); for (const e of [-.45, .3]) { line([F.at(q[0] - 1.2, q[1] + e), F.at(q[0] + 1.2, q[1] + e)], '#6b4d30', .06); for (let i = 0; i < 3; i++) if (R() > .3) fill(rect(F, q[0] - .8 + i * .75, q[1] + e + .12, .55, .28), pick(['#ffffff', '#e8a0a8', '#9cc3dc', '#f0d58a'])); } };
    if (k > 4) { if (R() < .3) mend(any(), 'rgba(255,240,215,.2)', 2 + R() * 4 | 0); if (R() < .3) mend(any(), 'rgba(60,34,30,.16)', 2 + R() * 4 | 0); }
    if (kind === 'machiya') { ridgeBand(M, hex(main.col, .72), .34); ridgeBand(M, hex(main.col, 1.3), .12); const r = R(); if (r < .2) vent(M); else if (r < .36) deck(M); else if (r < .5) skylight(M, 1, 1.3, 2); else if (r < .58) solar(M); else if (r < .64) chimney(M, 'pipe'); if (k > 4 && R() < .14) moss(M); return; }
    if (main.roof === 'thatch') { ridgeBand(M, '#8a6a34', .7); if (k > 4) for (let u = -M.L * .7; u < M.L * .7; u += 1.1) line([M.at(u, -.55), M.at(u + .25, .55)], '#5d431f', .11); if (R() < .5) { const c = chimney(M, pick(['stone', 'pipe'])); if (c && R() < .5) smoke(c); } if (R() < .4) moss(M); return; }
    if (kind === 'cloud') { if (R() < .55) skylight(any(), 1.3 + R(), 1.4, 3); if (R() < .4) vane(M); if (R() < .3) chimney(M, 'white'); if (R() < .3) solar(M); if (R() < .25) terrace(M); return; }
    const wood = kind === 'cabin' || kind === 'chalet' || kind === 'hut';
    if (R() < (wood ? .22 : .36) && M.H > 2.6) { const m = M.L > 6 && R() < .6 ? 2 : 1, a = 1.7 + R() * .7, sd = R() > .5 ? 1 : -1; for (let i = 0; i < m; i++) dormer(M, a, m === 1 ? (R() - .5) * M.L : (i ? 1 : -1) * M.L * .42, sd); if (M.L > 7 && R() < .3) dormer(M, a, 0, -sd); }
    const t = R(), c = t < .1 ? null : chimney(R() < .7 ? M : any(), wood ? pick(['stone', 'pipe', 'stone', 'brick']) : kind === 'stone' ? pick(['stone', 'twin', 'white', 'brick']) : pick(['brick', 'brick', 'twin', 'white', 'pipe'])); if (c && k > 3.4 && R() < .16) smoke(c); if (R() < .12) chimney(any(), pick(['pipe', 'brick']));
    const w = R(); if (w < .2) skylight(any(), .95, 1.35, 2); else if (w < .32) { skylight(M, .85, 1.2, 1); skylight(M, .85, 1.2, 1); if (R() < .4) skylight(M, .85, 1.2, 1); } else if (w < .38) skylight(M, 2.3, 1.3, 4); else if (w < .47) solar(M); else if (w < .53) terrace(M);
    if (k > 4) { if (R() < .13) moss(any()); if (R() < .07) vane(M); if (R() < .2) { const q = spot(M, .5, .5, .4, M.H * .5); if (q) { const z = M.at(q[0], q[1]); g.fillStyle = 'rgba(40,28,40,.3)'; g.beginPath(); g.arc(tx(z[0] + .2), ty(z[1] + .24), k * .16, 0, 7); g.fill(); g.fillStyle = '#c9cfd2'; g.beginPath(); g.arc(tx(z[0]), ty(z[1]), k * .16, 0, 7); g.fill(); } } }
  }
  // layers from the lowest to the highest: faces with a shadow of their own height, lines, dots
  function big(b) {
    const path = (P, o = 0) => { g.beginPath(); P.forEach((p, i) => i ? g.lineTo(tx(p[0] + o), ty(p[1] + o)) : g.moveTo(tx(p[0] + o), ty(p[1] + o))); };
    for (const l of b.big) {
      if (l.min && k < l.min) continue;
      if (l.t === '面') { if (l.h) { path(l.poly, Math.min(5, .11 * l.h)); g.closePath(); g.fillStyle = 'rgba(38,52,74,.28)'; g.fill(); } path(l.poly); g.closePath(); g.fillStyle = l.fill; g.fill(); if (l.line && k > .5) { g.strokeStyle = l.line; g.lineWidth = Math.max(.6, (l.lw || .15) * k); g.stroke(); } }
      else if (l.t === '线') { if (k < .5 && l.lw < .5) continue; path(l.pts); g.strokeStyle = l.line; g.lineWidth = Math.max(.4, l.lw * k); g.stroke(); }
      else for (const p of l.at) { if (p[2] * k < .35) continue; g.beginPath(); g.arc(tx(p[0]), ty(p[1]), p[2] * k, 0, 7); g.fillStyle = l.fill; g.fill(); if (l.line) { g.strokeStyle = l.line; g.lineWidth = Math.max(.4, .12 * k); g.stroke(); } }
    }
  }
  function cityTiers(g, tx, ty, k, b) {
    const path = (P, x = 0, y = 0) => { P.forEach((p, i) => i ? g.lineTo(tx(p[0] + x), ty(p[1] + y)) : g.moveTo(tx(p[0] + x), ty(p[1] + y))); g.closePath(); };
    const T = [...b.tiers].sort((a, c) => a.z1 - c.z1), zt = Math.max(...T.map(t => t.z1)), h = (a, z) => { const v = Math.sin(b.id * 12.9898 + a * 78.233 + z * 37.7) * 43758.5453; return v - Math.floor(v); };
    const shp = (t, x, y) => { g.beginPath(); path(t.poly, x, y); if (t.hole) path(t.hole, x, y); };
    const inset = (P, d) => { let s = 0; P.forEach((p, i) => { const q = P[(i + 1) % P.length]; s += p[0] * q[1] - q[0] * p[1]; }); const o = s > 0 ? 1 : -1, n = P.length; return P.map((p, i) => { const a = P[(i + n - 1) % n], c = P[(i + 1) % n], u = [p[0] - a[0], p[1] - a[1]], v = [c[0] - p[0], c[1] - p[1]], lu = Math.hypot(...u) || 1, lv = Math.hypot(...v) || 1, m = [-u[1] / lu * o, u[0] / lu * o], w = [-v[1] / lv * o, v[0] / lv * o], q = Math.max(.35, 1 + m[0] * w[0] + m[1] * w[1]); return [p[0] + (m[0] + w[0]) / q * d, p[1] + (m[1] + w[1]) / q * d]; }); };
    const TOP = { 屋顶花园: '#8fb07a', 空中花园: '#8fb07a', 屋顶菜园: '#9aad66', 草坡: '#a3c07f', 广告架改的菜园: '#9aad66', 海景露台: '#c39a6c', 晒台: '#c9a77c', 木平台: '#b98e62', 看塔的长椅: '#c39a6c', 屋顶酒吧: '#a9805a', 露天小舞台: '#b98e62', 玻璃冠: '#bfe0ea', 玻璃斜顶: '#bfe0ea', 锯齿天窗: '#cfdde2', 金色檐口: '#dcb867', 拱顶: '#d9b26a', 游戏场: '#e07a62' };
    for (const t of T) {
      const top = t.z1 > zt - .5, dz = t.z1 - Math.max(0, t.z0), sh = Math.min(5, .11 * dz);
      if (t.z0 > .5) { g.save(); const lo = T.filter(q => q !== t && q.z1 <= t.z0 + .6); g.beginPath(); lo.forEach(q => path(q.poly)); g.clip('nonzero'); shp(t, sh, sh); g.fillStyle = 'rgba(38,52,74,.30)'; g.fill('evenodd'); g.restore(); }
      shp(t); g.fillStyle = b.外墙; g.fill('evenodd'); g.strokeStyle = '#54707e'; g.lineWidth = Math.max(.6, Math.min(1.4, k * .1)); g.stroke();
      if (t.hole) { g.beginPath(); path(t.hole); g.fillStyle = '#9cc07c'; g.fill(); g.strokeStyle = 'rgba(40,55,70,.45)'; g.lineWidth = Math.max(.7, k * .25); g.stroke(); }
      const I = inset(t.poly, .45), J = inset(t.poly, .85), H = t.hole && inset(t.hole, -.45);
      g.beginPath(); path(I); if (H) path(H); g.fillStyle = '#f8faf9'; g.fill('evenodd');
      g.beginPath(); path(J); if (t.hole) path(inset(t.hole, -.85)); g.fillStyle = top ? TOP[b.顶] || ['#dfe4e6', '#b9c2c9', '#c9cfd3'][b.id % 3] : ['#d5d9db', '#a9b1b7', '#c3b79f'][b.id % 3]; g.fill('evenodd');
      if (!top && k > 1.5) for (let i = 0; i < 9; i++) { const a = J[Math.floor(h(i, 1) * J.length)], c = J[(J.indexOf(a) + 1) % J.length], s = h(i, 2); g.beginPath(); g.arc(tx(a[0] + (c[0] - a[0]) * s), ty(a[1] + (c[1] - a[1]) * s), (.35 + .4 * h(i, 3)) * k, 0, 7); g.fillStyle = ['#7ba35c', '#93b86d', '#6b9350'][i % 3]; g.fill(); }
      if (top && k > 1.2 && !t.hole) {
        let cx = 0, cy = 0; t.poly.forEach(p => { cx += p[0]; cy += p[1]; }); cx /= t.poly.length; cy /= t.poly.length; const xs = t.poly.map(p => p[0]), ys = t.poly.map(p => p[1]), [W, D] = t.rect ? [t.rect[2], t.rect[3]] : [Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)], m = Math.min(W, D); if (t.rect) { cx = t.rect[0]; cy = t.rect[1]; } else { cx = (Math.max(...xs) + Math.min(...xs)) / 2; cy = (Math.max(...ys) + Math.min(...ys)) / 2; } if (m < 1.5) continue;
        const R = (x, y, w, d, f) => { g.fillStyle = f; g.fillRect(tx(x - w / 2), ty(y - d / 2), w * k, d * k); }, O = (x, y, r, f, l) => { g.beginPath(); g.arc(tx(x), ty(y), r * k, 0, 7); if (f) { g.fillStyle = f; g.fill(); } if (l) { g.strokeStyle = l; g.lineWidth = Math.max(.7, .3 * k); g.stroke(); } };
        g.save(); g.beginPath(); path(J); g.clip(); const K = b.顶;
        if (/花园|菜园|草坡/.test(K)) for (let i = 0; i < W * D / 22; i++) O(cx + (h(i, 4) - .5) * W * .85, cy + (h(i, 5) - .5) * D * .85, .5 + h(i, 6) * .7, ['#6b9350', '#7ba35c', '#a8c884'][i % 3]);
        else if (K === '直升机坪') { O(cx, cy, m * .3, '#8a949d', '#fff'); O(cx, cy, m * .17, null, '#fff'); }
        else if (K === '泳池' || K === '露天澡堂') { R(cx, cy, Math.min(W * .7, 13), Math.min(D * .45, 7.4), '#c39a6c'); R(cx, cy, Math.min(W * .55, 11), Math.min(D * .3, 5.4), K === '泳池' ? '#58c4dc' : '#9fd6cf'); }
        else if (K === '水塔') { const r = Math.min(1.7, m * .42); O(cx + .5, cy + .5, r + .1, 'rgba(38,52,74,.35)'); O(cx, cy, r, '#a9764a', '#5b4636'); O(cx, cy, r * .12, '#5b4636'); }
        else if (K === '太阳能板') for (let i = -2; i < 3; i++) R(cx, cy + i * D * .15, W * .66, D * .09, '#3f5f86');
        else if (K === '锯齿天窗') for (let i = 0; i < 5; i++) { R(cx, cy + (i - 2) * D * .16, W * .74, D * .05, '#7fb7cf'); R(cx, cy + (i - 2) * D * .16 + D * .06, W * .74, D * .05, '#fff'); }
        else if (K === '冷却塔') { const L = Math.max(W, D), n = Math.max(1, Math.min(3, Math.floor((L - .6) / 3.1))), r = Math.min(1.3, m * .4); for (let i = 0; i < n; i++) { const o = (i - (n - 1) / 2) * 3.1; O(cx + (W >= D ? o : 0), cy + (W >= D ? 0 : o), r, '#eef1f2', '#6b7680'); } }
        else if (K === '尖塔') { R(cx, cy, m * .55, m * .55, '#eef1f2'); R(cx, cy, m * .3, m * .3, '#cfd6da'); O(cx, cy, .7, '#6b7680'); }
        else if (K === '白色圆环') { O(cx, cy, m * .3, null, '#fff'); O(cx, cy, m * .2, null, '#fff'); }
        else if (K === '游戏场') { O(cx, cy, m * .22, null, '#fff'); g.strokeStyle = '#fff'; g.lineWidth = Math.max(.7, .2 * k); g.beginPath(); g.moveTo(tx(cx), ty(cy - D * .45)); g.lineTo(tx(cx), ty(cy + D * .45)); g.stroke(); }
        else if (K === '玻璃冠' || K === '玻璃斜顶') { g.strokeStyle = 'rgba(255,255,255,.85)'; g.lineWidth = Math.max(.5, k * .1); for (let i = -4; i < 5; i++) { g.beginPath(); g.moveTo(tx(cx + i * W / 9), ty(cy - D)); g.lineTo(tx(cx + i * W / 9), ty(cy + D)); g.moveTo(tx(cx - W), ty(cy + i * D / 9)); g.lineTo(tx(cx + W), ty(cy + i * D / 9)); g.stroke(); } }
        else if (/露台|晒台|平台|长椅|酒吧|舞台$|遮阳棚|晒衣架/.test(K)) for (let i = 0; i < 4; i++) O(cx + (h(i, 7) - .5) * W * .6, cy + (h(i, 8) - .5) * D * .6, Math.min(1.2, m * .22), ['#e0735c', '#f6ead2', '#5fa9a4', '#f0c04a'][i], 'rgba(255,255,255,.7)');
        else { R(cx + .4, cy + .4, m * .4, m * .26, 'rgba(38,52,74,.3)'); R(cx, cy, m * .4, m * .26, '#eef1f2'); R(cx + m * .27, cy + m * .1, m * .12, m * .2, '#8a949d'); }
        g.restore();
      }
    }
  }
  // one shadow for all steps of a tower: each step swept from its foot to its top
  function tierShadow(B) {
    const area = q => { let z = 0; for (let i = 0; i < q.length; i++) { const u = q[i], v = q[(i + 1) % q.length]; z += u[0] * v[1] - v[0] * u[1]; } return z; }, put = q => { if (area(q) < 0) q = q.slice().reverse(); q.forEach((p, i) => i ? g.lineTo(tx(p[0]), ty(p[1])) : g.moveTo(tx(p[0]), ty(p[1]))); g.closePath(); }, o = z => z <= 0 ? 0 : .9 + z * .23;
    g.fillStyle = 'rgba(48,38,56,.30)'; g.beginPath();
    for (const b of B) for (const t of b.tier.tiers) { const a = o(t.z0 < 3.5 ? 0 : t.z0), e = o(t.z1), P = t.poly.map(p => [p[0] + a, p[1] + a * 1.1]), Q = t.poly.map(p => [p[0] + e, p[1] + e * 1.1]); put(P); put(Q); P.forEach((p, i) => { const j = (i + 1) % P.length; put([p, P[j], Q[j], Q[i]]); }); }
    g.fill('nonzero');
  }
  // the big things of the streets seen from above: what stands, what hangs, the ropes
  const HIGH = /过街的石拱|雪檐$|引水的木槽|棕榈枝棚|老藤$|章鱼|大鱼|船头门的船|船头门的桅|沉船的桅|扣子$|挂鱼的绳/;                       // hangs over the street: painted after the things that stand there
  const tint = (c, f) => { const v = parseInt(c.slice(1), 16), q = i => Math.max(0, Math.min(255, Math.round((v >> i & 255) * f))); return `rgb(${q(16)},${q(8)},${q(0)})`; };
  const PANE = ['#e8573f', '#f0a03c', '#f6d265', '#3fa9b8', '#2b6fc8', '#e07a94', '#fff0c8'];                  // the coloured panes of the mouth
  function shell(P, c, e, x, y, m, face, line, disc) {
    const T = Math.PI * 2, kind = e[0], edge = tint(c, .62), rib = tint(c, .8);
    if (kind === 'tower') {                                       // tall snail: rings that narrow to the tip
      disc(x, y, m / 2, tint(c, .84), edge); for (const [r, f] of [[.44, .94], [.34, .88], [.31, .97], [.22, .9], [.19, 1], [.11, .92], [.08, 1.02]]) disc(x - m * (.5 - r) * .06, y - m * (.5 - r) * .06, m * r, tint(c, f));
      if (k > 4) for (let i = 0; i < 22; i++) { const a = i / 22 * T; line([[x + Math.cos(a) * m * .1, y + Math.sin(a) * m * .1], [x + Math.cos(a + .18) * m * .47, y + Math.sin(a + .18) * m * .47]], rib, .05); }
      const S = []; for (let i = 0; i <= 80; i++) { const t = i / 80, a = t * T * 3.2, r = m * .46 * (1 - t) + .06; S.push([x + Math.cos(a) * r, y + Math.sin(a) * r]); } line(S, tint(c, .66), .13); disc(x, y, .2, '#fffdf6', edge); return;
    }
    const ferry = kind === 'hall6';
    if (ferry || kind === 's' || kind === 't') {                    // sea snail: the coil lies flat, each turn is .46 of the one before
      const sc = ferry ? 1 : e[7], rt = e[6], A = e[3], fx = Math.cos(A), fz = Math.sin(A), cx = ferry ? 5874.4 : e[1], cy = ferry ? 15784.1 : e[2];
      const at = (t, v) => { const q = Math.pow(.46, t), fl = 1 + .17 * Math.exp(-t * 16), r = (2.85 * q + v * 2.75 * q * fl * 1.02) * sc, a = ferry ? -.58 + t * T : (rt ? 0 : Math.PI) + (rt ? -1 : 1) * t * T, u = r * Math.cos(a), w = r * Math.sin(a); return ferry ? [cx + u, cy + w] : [cx + fz * u + fx * w, cy - fx * u + fz * w]; };
      const N = k > 6 ? 56 : 30, E = 2.3, V = [[-1, -.5, .86], [-.5, .1, .96], [.1, .55, 1.02], [.55, .84, .95], [.84, 1, .84]];
      for (let i = 0; i < N; i++) { const t = i / N * E, u = (i + 1.12) / N * E; for (const [a, b, f] of V) face([at(t, a), at(u, a), at(u, b), at(t, b)], tint(c, f * (i % 2 ? 1 : .975)));
        if (k > 3) line([at(t, -.6), at(t, .98)], tint(c, .84), .05 * Math.pow(.6, t)); }
      const S = []; for (let i = 0; i <= 90; i++) S.push(at(i / 90 * E, 1)); line(S, edge, .1);
      const M = [at(0, .02), at(0, 1)]; line(M, '#5b4632', .3); for (let i = 0; i < 6; i++) { const q = j => [M[0][0] + (M[1][0] - M[0][0]) * j, M[0][1] + (M[1][1] - M[0][1]) * j]; line([q(i / 6 + .02), q((i + 1) / 6 - .02)], PANE[(i * 3 + (e[8] || 0)) % 7], .2); }
      return;
    }
    const A = e[3], fx = Math.cos(A), fz = Math.sin(A), w = e[4] / 2 * 1.03, h = e[5] / 2 * 1.03, L = (u, v) => [e[1] + fz * u * w + fx * v * h, e[2] - fx * u * w + fz * v * h], lim = kind === 'l', ax = lim ? .08 : -.34, n = lim ? 22 : kind === 'hall' ? 34 : 18;
    const rim = (a, r) => L(Math.cos(a) * r, Math.sin(a) * r + ax * (1 - r)), ring = r => Array.from({ length: 48 }, (_, i) => rim(i / 48 * T, r));       // apex a little behind the middle
    face(ring(1), tint(c, .84)); for (const [r, f] of [[.93, .92], [.78, .98], [.55, 1.02], [.3, 1.04]]) face(ring(r), tint(c, f));
    if (lim) for (const r of [.82, .6, .38]) { const Q = ring(r); line([...Q, Q[0]], tint(c, .87), .07); }
    for (let i = 0; i < n; i++) { const a = (i + .5) / n * T; line([rim(a, .1), rim(a, .985)], tint(c, .8), lim ? .07 : .1); if (k > 5) line([rim(a + .5 / n * T, .16), rim(a + .5 / n * T, .95)], tint(c, 1.08), lim ? .06 : .13); }
    if (k > 3) { const g0 = kind === 'hall' ? .62 : .5, z = kind === 'hall' ? 13 : 8; for (let i = 0; i < z; i++) { const a = T / 4 - g0 + i / z * 2 * g0, b = a + 2 * g0 / z * .86; line([rim(a, .985), rim((a + b) / 2, .985), rim(b, .985)], PANE[(i * 3 + (e[8] || 0)) % 7], .2); } }
    face(ring(1), null, edge); { const q = L(0, ax); disc(q[0], q[1], lim ? .3 : .22, tint(c, 1.06), rib); }
  }
  function deco(L) {
    const face = (P, f, w) => { g.beginPath(); P.forEach((p, i) => i ? g.lineTo(tx(p[0]), ty(p[1])) : g.moveTo(tx(p[0]), ty(p[1]))); g.closePath(); if (f) { g.fillStyle = f; g.fill(); } if (w) { g.strokeStyle = w; g.lineWidth = Math.max(.6, .1 * k); g.stroke(); } }, disc = (x, y, r, f, w) => { g.beginPath(); g.arc(tx(x), ty(y), Math.max(.3, r * k), 0, 7); if (f) { g.fillStyle = f; g.fill(); } if (w) { g.strokeStyle = w; g.lineWidth = Math.max(.5, .1 * k); g.stroke(); } };
    const line = (P, c, w) => { g.beginPath(); P.forEach((p, i) => i ? g.lineTo(tx(p[0]), ty(p[1])) : g.moveTo(tx(p[0]), ty(p[1]))); g.strokeStyle = c; g.lineWidth = Math.max(.5, w * k); g.stroke(); };
    for (const d of L) if (d[0] === 'b') { line(d[1].map(p => [p[0] + 1.6, p[1] + 1.8]), 'rgba(48,38,56,.25)', d[4]); line(d[1], '#5f7a86', d[4]); line(d[1], '#eef3f4', d[4] - .5); line(d[1], '#bfe0ea', d[4] * .55); }
    if (k < 2) return;
    for (const d of L) if (d[0] === 'l') {
      const [a, b] = d[1], n = Math.hypot(b[0] - a[0], b[1] - a[1]), at = t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], u = [-(b[1] - a[1]) / n, (b[0] - a[0]) / n];
      if (/五线谱/.test(d[2])) { for (let i = -2; i < 3; i++) line([a, b].map(p => [p[0] + u[0] * i * .28, p[1] + u[1] * i * .28]), '#4a4038', .05); for (let i = 1; i < 9; i++) { const p = at(i / 9), s = ((i * 7 + (n * 10 | 0)) % 5 - 2) * .28; disc(p[0] + u[0] * s, p[1] + u[1] * s, .24, ['#3c4450', '#c65f4a', '#3c4450'][i % 3]); } continue; }
      line([a, b], 'rgba(60,46,40,.75)', .07);
      if (/面具/.test(d[2])) for (let i = 1, m = n / 2.2 | 0; i <= m; i++) { const p = at(i / (m + 1)); disc(p[0] + .25, p[1] + .3, .4, 'rgba(48,38,56,.25)'); disc(p[0], p[1], .4, ['#d79a55', '#8fa968', '#c9704f', '#e6cf9c'][(i + (a[0] | 0)) % 4], '#6b4a34'); }
      if (/扣子/.test(d[2])) { line([a, b], '#c9402f', .09); for (let i = 1, m = n / 1.5 | 0; i <= m; i++) { const p = at(i / (m + 1)), r = .34 + .1 * (i % 3), c = ['#fff0d8', '#ffb8a6', '#cfe0e2', '#e9d3ee'][(i + (a[1] | 0)) % 4]; disc(p[0] + .3, p[1] + .35, r, 'rgba(48,38,56,.25)'); disc(p[0], p[1], r, c, '#a98a6a'); if (k > 6) for (const [u, v] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) disc(p[0] + u * .1, p[1] + v * .1, .045, '#a4603f'); } }
      if (/灯笼/.test(d[2])) for (let i = 1, m = n / 1.7 | 0; i <= m; i++) { const p = at(i / (m + 1)); disc(p[0], p[1], .34, ['#f3b45c', '#f7dd9a', '#e9836a'][i % 3], '#8a5a34'); }
    }
    for (const d of L.filter(d => d[0] === 'p').sort((a, b) => a[3] - b[3])) {
      const P = d[1], n = d[2], c = d[4], xs = P.map(p => p[0]), ys = P.map(p => p[1]), x = (Math.min(...xs) + Math.max(...xs)) / 2, y = (Math.min(...ys) + Math.max(...ys)) / 2, w = Math.max(...xs) - Math.min(...xs), h = Math.max(...ys) - Math.min(...ys), m = Math.min(w, h), ax = Math.hypot(P[1][0] - P[0][0], P[1][1] - P[0][1]), ay = Math.hypot(P[2][0] - P[1][0], P[2][1] - P[1][1]), I = (u, v) => [P[0][0] + (P[1][0] - P[0][0]) * u + (P[3][0] - P[0][0]) * v, P[0][1] + (P[1][1] - P[0][1]) * u + (P[3][1] - P[0][1]) * v], cell = (a, b, e, f, F, W) => face([I(a, b), I(e, b), I(e, f), I(a, f)], F, W), s = Math.min(1.6, .25 + d[3] * .1);
      if (n === '扇贝候船厅' || /^(旧桥的弯背桁架|一格一格的斜屋顶|大殿的草屋顶|绕着往上的木坡|尖顶草屋|塌掉的屋顶|屋顶上的草|堆上来的沙|压着屋顶的|新补的瓦|旧桥桩|过街的石拱|雪檐|两家之间|石渠的|石阶边|引水的|雾网|砖拱屋顶|各家搬来|门前晾的网|晒网的木架|小潮灯塔|晒藤条)/.test(n) || /^(石水渠|渠上的石板|老井|香料席子|老藤|棕榈枝棚|撑老藤的木柱|站前雨棚|木板水车|三角门头)$|尖顶门面|石门框/.test(n)) ; else if (n === '集会堂的蓝顶') disc(x + 1.2, y + 1.4, m / 2, 'rgba(48,38,56,.24)'); else if (d[5] && d[5][0] === 'tower') disc(x + s, y + s * 1.1, m / 2, 'rgba(48,38,56,.24)'); else if (/钟楼|红白灯塔/.test(n)) disc(x + s, y + s * 1.1, m / 2, 'rgba(48,38,56,.24)'); else if (/布做的大鱼|章鱼的头/.test(n)) { g.beginPath(); P.forEach((p, i) => { const e = P[(i + 1) % 4], q = [(p[0] + e[0]) / 2 + s, (p[1] + e[1]) / 2 + s * 1.1], f = [e[0] + s, e[1] + s * 1.1], h = [(e[0] + P[(i + 2) % 4][0]) / 2 + s, (e[1] + P[(i + 2) % 4][1]) / 2 + s * 1.1]; if (!i) g.moveTo(tx(q[0]), ty(q[1])); g.quadraticCurveTo(tx(f[0]), ty(f[1]), tx(h[0]), ty(h[1])); }); g.fillStyle = 'rgba(48,38,56,.24)'; g.fill(); }
      else if (/灯泡|耳机|舞台/.test(n)) disc(x + s, y + s * 1.1, /耳机/.test(n) ? 0 : m / 2, 'rgba(48,38,56,.24)'); else face(P.map(p => [p[0] + s, p[1] + s * 1.1]), 'rgba(48,38,56,.24)');
      const blob = (F, st) => { g.beginPath(); P.forEach((p, i) => { const e = P[(i + 1) % 4], h = P[(i + 2) % 4]; if (!i) g.moveTo(tx((p[0] + e[0]) / 2), ty((p[1] + e[1]) / 2)); g.quadraticCurveTo(tx(e[0]), ty(e[1]), tx((e[0] + h[0]) / 2), ty((e[1] + h[1]) / 2)); }); g.fillStyle = F; g.fill(); if (st) { g.strokeStyle = st; g.lineWidth = Math.max(.6, .1 * k); g.stroke(); } };
      if (d[5]) { shell(P, c, d[5], x, y, m, face, line, disc); continue; }
      if (n === '并排的山墙屋顶' || n === '两头扬起的长屋顶') {      // two slopes and a pale ridge; the long roof of the towers is narrow in the middle, its ends rise
        const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), up = n[0] === '两', e = up ? .16 : 0, M = [[0, 0], [.5, e], [1, 0]], lo = M.map(q => A(q[0], q[1])), hi = M.map(q => A(q[0], 1 - q[1])), side = (Q, f) => face(Q, tint(c, f));
        side([...lo, A(1, .5), A(0, .5)], 1.12); side([...hi, A(1, .5), A(0, .5)], .86);
        if (k > 3) for (let i = 1, N = Math.max(6, Math.round(Math.max(ax, ay) / 1.1)); i < N; i++) line([A(i / N, e * (1 - Math.abs(i / N * 2 - 1)) + .03), A(i / N, 1 - e * (1 - Math.abs(i / N * 2 - 1)) - .03)], 'rgba(34,40,66,.22)', .06);
        line([A(0, .5), A(1, .5)], '#f4efe4', up ? .3 : .4); face([...lo, ...hi.slice().reverse()], null, 'rgba(40,42,62,.7)'); if (up) for (const u of [.02, .98]) { const q = A(u, .5); disc(q[0], q[1], .28, '#fbfaf6'); } continue;
      }
      if (/^圆滑的铜顶/.test(n)) {                               // smooth copper, light in the middle and darker to the eaves, a seam now and then
        const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), F = [.8, .9, 1, 1.07, 1.12, 1.08, 1, .92, .84, .74], l = Math.max(ax, ay); F.forEach((f, i) => face([A(0, i / 10), A(1, i / 10), A(1, (i + 1.04) / 10), A(0, (i + 1.04) / 10)], tint(c, f)));
        if (k > 3) for (let i = 1, N = Math.max(4, Math.round(l / 1.5)); i < N; i++) line([A(i / N, 0), A(i / N, 1)], 'rgba(62,104,92,.28)', .07); face(P, null, 'rgba(70,96,88,.75)');
        if (/小气窗/.test(n)) for (let i = 1, N = Math.max(4, Math.round(l / 2.6)); i < N; i++) { const q = A(i / N, .5), o = .5 / l, z = .55 / Math.min(ax, ay); face([A(i / N - o, .5 - z), A(i / N + o, .5 - z), A(i / N + o, .5 + z), A(i / N - o, .5 + z)], '#f3ead6', '#7f9f95'); if (i % 3 === 1) disc(q[0] + .6, q[1] - .7, 1, 'rgba(255,255,255,.35)'); }
        continue;
      }
      if (n === '旧桥的弯背桁架') {                              // the old main span: a red rib on each long side, green iron, glass between
        const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), l = Math.max(ax, ay), N = 14, F = i => .8 + .3 * Math.sin((i + .5) / N * Math.PI);
        face(P, '#3f8a78'); for (let i = 0; i < N; i++) for (let j = 0; j < 4; j++) face([A((i + .1) / N, .13 + j * .185 + .012), A((i + .9) / N, .13 + j * .185 + .012), A((i + .9) / N, .13 + (j + 1) * .185 - .012), A((i + .1) / N, .13 + (j + 1) * .185 - .012)], tint('#c6e4e6', F(i) * (j === 1 ? 1.03 : j === 3 ? .9 : .97)));
        for (const v of [.06, .94]) { for (let i = 0; i < N; i++) face([A(i / N, v - .06), A((i + 1) / N, v - .06), A((i + 1) / N, v + .06), A(i / N, v + .06)], tint(c, F(i))); if (k > 2) for (let i = 0; i < N; i++) line([A(i / N, v - .05), A((i + 1) / N, v + .05)], 'rgba(90,30,24,.45)', .14); line([A(0, v), A(1, v)], tint(c, 1.18), .3); }
        face(P, null, '#7d3a30'); continue;
      }
      if (n === '一格一格的斜屋顶') {                            // saw teeth: red slope, a strip of glass to the north, again and again
        const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), l = Math.max(ax, ay), N = Math.max(2, Math.round(l / 4.6)); for (let i = 0; i < N; i++) { const q = (a, b, f) => face([A((i + a) / N, 0), A((i + b) / N, 0), A((i + b) / N, 1), A((i + a) / N, 1)], f); q(0, .24, '#bfe0e4'); q(.24, .62, tint(c, 1.1)); q(.62, 1, tint(c, .92)); line([A((i + .24) / N, 0), A((i + .24) / N, 1)], '#fff3e6', .16); line([A(i / N, 0), A(i / N, 1)], 'rgba(60,30,34,.5)', .16); if (k > 4) for (let j = 1; j < 6; j++) line([A(i / N, j / 6), A((i + .24) / N, j / 6)], '#3f8a78', .08); }
        face(P, null, '#7d3a30'); continue;
      }
      if (n === '大殿的草屋顶' || n === '大殿中间的老树') {
        const R = f => P.map(q => [x + (q[0] - x) * f, y + (q[1] - y) * f]); if (n === '大殿中间的老树') { face(P, '#5f8f42', '#4d7538'); for (let i = 0; i < 26; i++) { const a = i * 2.4, r = Math.sqrt((i + .5) / 26) * .84; disc(x + Math.cos(a) * r * w / 2 - .3, y + Math.sin(a) * r * h / 2 - .4, m * .11, ['#7fb056', '#8fc062', '#6f9f4c'][i % 3]); } continue; }
        face(P.map(q => [q[0] + 1, q[1] + 1.4]), 'rgba(48,38,56,.26)'); face(P, '#b98d63', '#8a6242'); face(R(.965), tint(c, .88)); face(R(.92), tint(c, 1)); face(R(.84), tint(c, 1.07));
        if (k > 2) for (let i = 0; i < 90; i++) { const a = i * 2.4, r = .77 + .19 * Ground.hash(i, d[3], 91); disc(x + Math.cos(a) * r * w / 2, y + Math.sin(a) * r * h / 2, .22, ['#7fa350', '#fffdf2', '#b7d184', '#ffe08a', '#7fa350', '#f3bccb'][i % 6]); } continue;
      }
      if (n === '绕着往上的木坡') {                              // an open tower of wood, the ramp winds up under narrow grass eaves
        disc(x + 1.6, y + 2, m / 2, 'rgba(48,38,56,.28)'); disc(x, y, m / 2, '#8a6242', '#6b4a34'); const S = r0 => { const q = []; for (let i = 0; i <= 150; i++) { const t = i / 150, a = t * 37.7, r = m / 2 * (r0 - .62 * t); q.push([x + Math.cos(a) * r, y + Math.sin(a) * r]); } return q; }; line(S(.94), '#d3ad80', .5); line(S(1), '#93b85c', .2); for (let i = 0; i < 8; i++) { const a = i * .7854; disc(x + Math.cos(a) * m * .46, y + Math.sin(a) * m * .46, .2, '#5a4032'); } disc(x, y, m * .15, '#6b4a34'); disc(x, y, m * .11, '#e0c398'); continue;
      }
      if (n === '尖顶草屋') {                                    // thick straw that runs up to one point, the tip leans a little to its own side
        const N = 28, e = Ground.hash(x * 7 | 0, y * 7 | 0, 92) * 6.28, X = x + Math.cos(e) * m * .05, Y = y + Math.sin(e) * m * .05, O = f => Array.from({ length: N }, (_, i) => { const a = (i + .5) / N * 6.2832, C = Math.cos(a), S = Math.sin(a), r = Math.pow(Math.pow(Math.abs(C), 3.4) + Math.pow(Math.abs(S), 3.4), -1 / 3.4) * .5, q = I(.5 + C * r, .5 + S * r); return [X + (q[0] - X) * f, Y + (q[1] - Y) * f]; }), Q = O(1.03);
        face(Q.map(q => [q[0] + .9, q[1] + 1.1]), 'rgba(48,38,56,.24)'); for (const [f, z] of [[1, 1.12], [.72, 1], [.46, .88], [.26, .72]]) { const D = O(f * 1.03); D.forEach((q, i) => { const u = D[(i + 1) % N], a = Math.atan2((q[1] + u[1]) / 2 - Y, (q[0] + u[0]) / 2 - X); face([q, u, [X, Y]], tint(c, z * (1 - .2 * Math.cos(a - .8)))); }); }
        if (k > 3) for (let i = 0; i < N * 2; i++) { const a = Q[i >> 1], b = Q[((i >> 1) + 1) % N], q = i & 1 ? [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2] : a; line([[X + (q[0] - X) * .3, Y + (q[1] - Y) * .3], q], 'rgba(70,48,40,.2)', .06); } face(Q, null, 'rgba(74,54,48,.8)');
        const w1 = e + 1.2; for (let i = 0; i < 2; i++) { const a = w1 + i * 2.5, u = [X + Math.cos(a) * m * .29, Y + Math.sin(a) * m * .29]; disc(u[0], u[1], m * .062, tint(c, .7)); disc(u[0] + Math.cos(a) * m * .025, u[1] + Math.sin(a) * m * .025, m * .035, '#ffe0a0'); } disc(X, Y, m * .05, '#4f3f3c'); disc(X, Y, m * .022, '#ffb45c'); continue;
      }
      if (n === '八面的尖瓦顶') { P.forEach((p, i) => { const q = P[(i + 1) % P.length], a = Math.atan2((p[1] + q[1]) / 2 - y, (p[0] + q[0]) / 2 - x); face([p, q, [x, y]], tint(c, 1 - .2 * Math.cos(a - .8))); }); for (const r of [.72, .44]) for (let i = 0; i < P.length; i++) { const f = z => [x + (z[0] - x) * r, y + (z[1] - y) * r]; line([f(P[i]), f(P[(i + 1) % P.length])], 'rgba(34,40,66,.3)', .12); } P.forEach(p => line([p, [x, y]], '#e9e4d8', .16)); disc(x, y, .5, '#e0b04a'); continue; }
      if (n === '晾布的高架') {                                 // four posts, long cloths hanging between them, a small roof on top: one looks down between the cloths
        line([P[0], P[1], P[2], P[3], P[0]], c, .26); const C = ['#e2603f', '#f0a23c', '#3f6fa8', '#c93f45', '#5d8f63'], j = Math.abs(Math.round(x * 3 + y)) % 5; for (let i = 0; i < 4; i++) { const v = .14 + i * .24; line([I(.07, v), I(.93, v)], C[(i + j) % 5], .42); line([I(.07, v + .05), I(.93, v + .05)], 'rgba(255,248,230,.45)', .08); }
        face([I(.26, .26), I(.74, .26), I(.74, .5), I(.26, .5)], '#7383a2'); face([I(.26, .5), I(.74, .5), I(.74, .74), I(.26, .74)], '#56678a'); line([I(.26, .5), I(.74, .5)], '#f4efe4', .16); P.forEach(q => disc(q[0], q[1], .24, '#5a3a2e')); continue;
      }
      if (/布做的大鱼/.test(n)) {                                  // seen from above: body, tail, two fins, stripes
        const L = ax > ay, A = (t, v) => L ? I(t, v) : I(v, t), pl = (q, F) => { g.beginPath(); q.forEach((z, i) => i ? g.lineTo(tx(z[0]), ty(z[1])) : g.moveTo(tx(z[0]), ty(z[1]))); g.closePath(); g.fillStyle = F; g.fill(); g.strokeStyle = 'rgba(50,44,52,.55)'; g.lineWidth = Math.max(.5, .07 * k); g.stroke(); };
        const B = []; for (let i = 0; i <= 12; i++) { const t = i / 12; B.push(A(.02 + t * .74, .5 - .42 * Math.sin(Math.PI * Math.pow(t, .7)))); } for (let i = 12; i >= 0; i--) { const t = i / 12; B.push(A(.02 + t * .74, .5 + .42 * Math.sin(Math.PI * Math.pow(t, .7)))); }
        pl([A(.72, .5), A(1, .06), A(.92, .5), A(1, .94)], '#f3e9d6'); pl([A(.3, .1), A(.46, -.16), A(.5, .16)], '#f3e9d6'); pl([A(.3, .9), A(.46, 1.16), A(.5, .84)], '#f3e9d6'); pl(B, c);
        for (const t of [.3, .42, .54]) line([A(t, .22), A(t + .04, .5), A(t, .78)], 'rgba(255,250,236,.75)', .16); for (const v of [.34, .66]) { const e = A(.12, v); disc(e[0], e[1], .16, '#fffaf0'); disc(e[0], e[1], .08, '#2b2f36'); }
      }
      else if (/章鱼的头/.test(n)) { blob(c, '#8a3a28'); if (k > 4) for (let i = 1; i < 6; i++) { line([I(i / 6, .12), I(i / 6, .88)], 'rgba(226,205,150,.6)', .06); line([I(.12, i / 6), I(.88, i / 6)], 'rgba(226,205,150,.6)', .06); } for (const v of [.33, .67]) { const e = I(1.0 - .82, v); disc(e[0], e[1], .42, '#fffaf0', '#8a3a28'); disc(e[0], e[1], .2, '#2b2f36'); } }
      else if (/章鱼/.test(n)) { const a = ax < ay ? [I(.5, .04), I(.5, .96)] : [I(.04, .5), I(.96, .5)]; g.lineCap = 'round'; line(a, '#8a3a28', Math.min(ax, ay) * .62); line(a, c, Math.min(ax, ay) * .5); if (/举起/.test(n)) for (const t of [.2, .5, .8]) { const e = [a[0][0] + (a[1][0] - a[0][0]) * t + .7, a[0][1] + (a[1][1] - a[0][1]) * t + .2]; disc(e[0], e[1], .36, ['#a9d8d4', '#f3e9cf', '#9cc3df'][t * 3 | 0], '#6f8f94'); } g.lineCap = 'butt'; }
      else if (n === '鱼市场的船帆屋顶') { const C = ['#f2e8d2', '#d9694a', '#f7f0de', '#5f93ab', '#efe2c4', '#e9b44c', '#f6eddb', '#7fae9a']; face(P, c, '#7a5638'); for (let i = 0; i < 8; i++) { cell(i / 8, 0, (i + 1) / 8, 1, C[i], 'rgba(90,64,44,.55)'); cell(i / 8, 0, (i + 1) / 8, .22, 'rgba(48,38,56,.13)'); cell(i / 8, .78, (i + 1) / 8, 1, 'rgba(48,38,56,.2)'); } line([I(0, .5), I(1, .5)], 'rgba(255,252,240,.8)', .28); }
      else if (n === '红白灯塔') { for (const [r, F] of [[.5, '#d6473a'], [.42, '#fbf6ea'], [.33, '#d6473a'], [.25, '#fbf6ea']]) disc(x, y, m * r, F, '#8a3a30'); disc(x, y, m * .15, '#ffe9a3', '#4a4038'); disc(x, y, m * .06, '#fffdf0'); }
      else if (n === '扇贝候船厅') {                                // the scallop: ribs run out from the hinge
        const h = P.reduce((a, b) => b[1] > a[1] ? b : a), A = P[1], B = P[0], R = Array.from({ length: 10 }, (_, i) => { const t = i / 9, o = Math.sin(t * Math.PI) * 1.5 + (i % 2 ? .25 : -.1), e = [B[1] - A[1], A[0] - B[0]], m = Math.hypot(...e); return [A[0] + (B[0] - A[0]) * t + e[0] / m * o, A[1] + (B[1] - A[1]) * t + e[1] / m * o]; });
        const O = [h, ...R]; face(O.map(p => [p[0] + s, p[1] + s * 1.1]), 'rgba(48,38,56,.24)'); face(O, c, '#a8452f'); for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(tx(h[0]), ty(h[1])); g.lineTo(tx(R[i][0]), ty(R[i][1])); g.lineTo(tx(R[i + 1][0]), ty(R[i + 1][1])); g.closePath(); g.fillStyle = i % 2 ? '#ffd9c4' : '#ee7a5e'; g.fill(); } for (const r of R) line([h, r], 'rgba(168,69,47,.55)', .1); face(O, null, '#a8452f'); disc(h[0], h[1], .8, '#fff0d8', '#a8452f');
      }
      else if (n === '海螺钟楼') { disc(x, y, m / 2, '#f7e3cc', '#a9704f'); const Q = []; for (let i = 0; i <= 90; i++) { const t = i / 90, a = t * Math.PI * 5.2, r = m * .47 * (1 - t) + .1; Q.push([x + Math.cos(a) * r, y + Math.sin(a) * r]); } line(Q, '#e58f7c', .62); line(Q, '#b9604a', .1); disc(x, y, .45, '#fffaf0', '#a9704f'); }
      else if (/扣子$/.test(n)) { face(P, c, '#a98a6a'); }
      else if (/船身/.test(n)) { face(P, c, '#4f3423'); const q = P.map(p => [x + (p[0] - x) * .74, y + (p[1] - y) * .74]); face(q, '#b98a5c', '#5a3d28'); if (k > 4) for (let i = 1; i < 6; i++) { const u = q[0], v = q[(q.length / 2) | 0], t = i / 6, z = [u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t], o = [-(v[1] - u[1]), v[0] - u[0]], e = Math.hypot(...o); line([[z[0] - o[0] / e * 1.3, z[1] - o[1] / e * 1.3], [z[0] + o[0] / e * 1.3, z[1] + o[1] / e * 1.3]], 'rgba(90,61,40,.7)', .1); } }
      else if (/帆$/.test(n)) { const L = ax > ay, A = (t, v) => L ? I(t, v) : I(v, t); for (let i = 0; i < 6; i++) { const u = [A(i / 6, .15), A((i + 1) / 6, .15), A((i + 1) / 6, .85), A(i / 6, .85)]; face(u, i % 2 ? '#d9694a' : '#f7f0de', 'rgba(90,64,44,.4)'); } line([A(0, .5), A(1, .5)], '#7a5638', .16); }
      else if (n === '站前雨棚') { face(P, '#c9654c', '#7a3527'); if (k > 3) for (let i = 1; i < 12; i++) line([I(0, i / 12), I(1, i / 12)], 'rgba(255,225,205,.4)', .07); }
      else if (n === '车站的尖顶门面') { cell(0, 0, 1, .5, '#cf6249', '#7a3527'); cell(0, .5, 1, 1, '#a94a36', '#7a3527'); if (k > 3) for (let i = 1; i < 9; i++) line([I(i / 9, 0), I(i / 9, 1)], 'rgba(90,30,20,.22)', .06); line([I(0, .5), I(1, .5)], '#efb39a', .22); line([I(0, 0), I(0, 1)], '#f3e6d0', .5); }
      else if (n === '小钟塔') { face(P, '#f3ecdd', '#6d7a80'); const q = P.map(p => [x + (p[0] - x) * .86, y + (p[1] - y) * .86]), F = ['#5b8fb8', '#3f6f97', '#365f83', '#4f83ad']; for (let i = 0; i < 4; i++) face([q[i], q[(i + 1) % 4], [x, y]], F[i], 'rgba(40,60,80,.5)'); disc(x, y, .26, '#f0c456', '#8a6a24'); }
      else if (n === '三角门头') { cell(0, 0, .5, 1, '#f4eee0', '#8d8674'); cell(.5, 0, 1, 1, '#ddd5c3', '#8d8674'); line([I(.5, 0), I(.5, 1)], '#fffdf5', .16); if (k > 4) for (let i = 0; i < 6; i++) { const e = I(.06 + i * .176, 1.0); disc(e[0], e[1], .3, '#fbf7ec', '#8d8674'); } }
      else if (n === '小圆顶') { disc(x, y, m * .5, '#efe9db', '#8d8674'); disc(x, y, m * .4, '#8fa3aa', '#66777d'); disc(x - .4, y - .45, m * .2, 'rgba(255,255,255,.35)'); disc(x, y, .3, '#f0c456', '#8a6a24'); }
      else if (n === '过街的石拱') {                          // from wall to wall over the lane; the wide ones carry a room with a tiled roof
        const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), l = Math.max(ax, ay), w = Math.min(ax, ay); const sh = f => '#' + [1, 3, 5].map(i => Math.min(255, Math.round(parseInt(c.slice(i, i + 2), 16) * f)).toString(16).padStart(2, '0')).join('');
        face(P.map(q => [q[0] + 1, q[1] + 1.15]), 'rgba(48,38,56,.24)');
        if (w < 2) { face(P, c, '#5f574a'); if (k > 4) { const m2 = Math.round(l / .55); for (let i = 1; i < m2; i++) line([A(i / m2, 0), A(i / m2, 1)], 'rgba(70,62,50,.4)', .05); } for (const v of [.08, .92]) line([A(0, v), A(1, v)], '#c9bfac', .14); }
        else { face([A(0, 0), A(1, 0), A(1, .5), A(0, .5)], sh(1.1)); face([A(0, .5), A(1, .5), A(1, 1), A(0, 1)], sh(.84)); if (k > 3) for (let i = 1; i < 8; i++) line([A(0, i / 8), A(1, i / 8)], 'rgba(60,40,28,.26)', .06); line([A(0, .5), A(1, .5)], sh(1.3), .18); face(P, null, '#54443a'); }
      }
      else if (/雪檐$/.test(n)) {                               // a covered walk: thick snow on a sloping wooden roof, the brown edge of the boards shows along the street
        const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), l = Math.max(ax, ay), w = Math.min(ax, ay), j = /接起来/.test(n);
        face(P.map(q => [q[0] + .55, q[1] + .65]), 'rgba(58,62,96,.3)'); face(P, '#96694a', '#6b4a33'); const e = .24 / w, o = .16 / l; face([A(o, e), A(1 - o, e), A(1 - o, 1 - e), A(o, 1 - e)], j ? '#e6ebf0' : c); if (k > 4) { line([A(o, .5), A(1 - o, .5)], 'rgba(120,136,166,.45)', .12); for (let i = 1, m2 = Math.max(1, Math.round(l / 2.4)); i < m2; i++) for (const v of [0, 1]) { const q = A(i / m2, v); disc(q[0], q[1], .09, '#5f4530'); } }
      }
      else if (n === '石阶边的矮墙') { const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), l = Math.max(ax, ay); face(P.map(q => [q[0] + .2, q[1] + .25]), 'rgba(48,38,56,.22)'); face(P, '#b3a994', '#776e5e'); if (k > 5) for (let i = 1, m2 = Math.round(l / .8); i < m2; i++) line([A(i / m2, 0), A(i / m2, 1)], 'rgba(80,70,56,.45)', .05); }
      else if (n === '药草畦') { const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), l = Math.max(ax, ay), sd = Math.abs(Math.round(x * 5 + y * 3)); face(P, '#8f8672', '#6c6454'); const a = .14 / Math.min(ax, ay), b = .14 / l; face([A(b, a), A(1 - b, a), A(1 - b, 1 - a), A(b, 1 - a)], '#7d6248'); const cs = [['#7f9a5c', '#94ab70'], ['#8fa38c', '#a9b8a2'], ['#6d8a52', '#a98bc0'], ['#8aa05a', '#e3d27a']][sd % 4]; for (let i = 0; i < 24; i++) { const q = A(.1 + (i % 8) * .115, .22 + (i >> 3) * .28); disc(q[0] + ((i * 7 + sd) % 5 - 2) * .03, q[1], .2, cs[(i + sd) % 3 ? 0 : 1]); } }
      else if (n === '老井') { disc(x + .3, y + .35, m * .55, 'rgba(48,38,56,.24)'); disc(x, y, m * .5, '#aaa08c', '#6c6454'); disc(x, y, m * .33, '#33424a', '#6c6454'); line([[x - m * .62, y], [x + m * .62, y]], '#6d4f35', .16); }
      else if (n === '引水的木槽') { const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), l = Math.max(ax, ay); face(P.map(q => [q[0] + 1.6, q[1] + 1.8]), 'rgba(48,38,56,.2)'); face(P, c, '#5a4029'); face([A(.003, .24), A(.997, .24), A(.997, .76), A(.003, .76)], '#83bdc9'); for (let i = 0, m2 = Math.round(l / 4); i <= m2; i++) line([A(i / m2, -.25), A(i / m2, 1.25)], '#6b4c31', .16); }
      else if (n === '泉水石槽') { face(P, '#a09d8e', '#6d6a5e'); face([I(.14, .14), I(.86, .14), I(.86, .86), I(.14, .86)], '#7fb9c6', '#6d6a5e'); }
      else if (n === '石渠的石边') { face(P, null); g.save(); g.lineJoin = 'round'; line([...P, P[0]], '#7d7a6d', .75); line([...P, P[0]], '#aba898', .5); g.restore(); }
      else if (n === '石渠的坎') { face(P, '#a5a293', '#6f6c60'); const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u); line([A(.12, 1.3), A(.88, 1.3)], 'rgba(255,255,255,.75)', .3); }
      else if (n === '雾网') { const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u); face(P.map(q => [q[0] + .8, q[1] + .9]), 'rgba(58,62,96,.14)'); face(P, '#a7a39b', '#7a766e'); line([A(0, .5), A(1, .5)], '#f3efe4', .26); line([A(0, .5), A(1, .5)], '#8a8578', .08); for (const u of [0, .5, 1]) { const q = A(u, .5); disc(q[0], q[1], .16, '#6d4f35'); } }
      else if (/^砖拱屋顶/.test(n)) {                            // brick barrels side by side, bright on the crown, dark in the valleys
        const N = +n.slice(4) || 1, F = [.78, .92, 1.03, 1.11, 1.14, 1.08, .99, .87, .75], sh = f => '#' + [1, 3, 5].map(i => Math.min(255, Math.round(parseInt(c.slice(i, i + 2), 16) * f)).toString(16).padStart(2, '0')).join('');
        for (let j = 0; j < N; j++) for (let i = 0; i < 9; i++) cell((j + i / 9) / N, 0, (j + (i + 1.06) / 9) / N, 1, sh(F[i]));
        if (k > 6) { const m2 = Math.max(6, Math.round(ay / .55)); for (let i = 1; i < m2; i++) line([I(0, i / m2), I(1, i / m2)], 'rgba(92,44,26,.17)', .05); }
        for (const v of [0, 1]) line([I(0, v), I(1, v)], '#ecd9b6', .3); for (let j = 1; j < N; j++) line([I(j / N, .01), I(j / N, .99)], '#7d4a34', .14); for (const u of [0, 1]) line([I(u, 0), I(u, 1)], '#7d4a34', .14);
      }
      else if (n === '长窑') {                                 // one long kiln climbing the slope: fire mouth at one end, chimney at the other, a wooden roof over the upper half
        const F = [.62, .84, 1.02, 1.12, 1.04, .86, .64], sh = f => '#' + [1, 3, 5].map(i => Math.min(255, Math.round(parseInt(c.slice(i, i + 2), 16) * f)).toString(16).padStart(2, '0')).join(''), A = (u, v) => I(u, v);
        for (let i = 0; i < 7; i++) cell(0, i / 7, 1, (i + 1.06) / 7, sh(F[i])); if (k > 4) for (let i = 1; i < 70; i++) line([A(i / 70, 0), A(i / 70, 1)], 'rgba(80,36,20,.2)', .05); for (let i = 1; i < 5; i++) line([A(i / 5, 0), A(i / 5, 1)], '#7a3b27', .22);
        for (let i = 0; i < 9; i++) for (const v of [.1, .9]) { const e = A(.07 + i * .105, v); disc(e[0], e[1], .16, '#2e1c16'); }
        face([A(0, .3), A(.014, .3), A(.014, .7), A(0, .7)], '#2a1812'); face([A(.52, -.32), A(.955, -.32), A(.955, 1.32), A(.52, 1.32)].map(q => [q[0] + .7, q[1] + .8]), 'rgba(48,38,56,.24)');
        cell(.52, -.32, .955, .5, '#a88660', '#5f452e'); cell(.52, .5, .955, 1.32, '#8d6d4b', '#5f452e'); if (k > 3) for (let i = 1; i < 24; i++) line([A(.52 + .435 * i / 24, -.32), A(.52 + .435 * i / 24, 1.32)], 'rgba(70,48,30,.32)', .06); line([A(.52, .5), A(.955, .5)], '#c8a77d', .2);
        const e = A(.978, .5); disc(e[0] + 1, e[1] + 1.1, .75, 'rgba(48,38,56,.26)'); disc(e[0], e[1], .75, '#b4664a', '#6b3524'); disc(e[0], e[1], .4, '#2a1812');
      }
      else if (n === '陶窑的砖烟囱') { face(P, c, '#5f2e20'); const q = P.map(p => [x + (p[0] - x) * .5, y + (p[1] - y) * .5]); face(q, '#2a1812'); }
      else if (/晾碗的木架|晒藤条的架子/.test(n)) {
        const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), l = Math.max(ax, ay), sd = Math.abs(Math.round(x * 7 + y * 3)); face(P, 'rgba(120,90,58,.55)', '#6a4c31');
        if (/碗/.test(n)) { face(P, '#a07c55', '#6a4c31'); const m2 = Math.max(3, Math.round(l / .36)); for (let i = 0; i < m2; i++) { if ((sd + i * 5) % 6 === 0) continue; const e = A((i + .5) / m2, .5); disc(e[0], e[1], .15, ['#d8b893', '#c98f66', '#e3cba8', '#b8744f'][(sd + i) % 4], 'rgba(90,54,34,.7)'); if (k > 8) disc(e[0], e[1], .08, 'rgba(90,54,34,.35)'); } }
        else for (let i = 0; i < 7; i++) line([A(.03 + (sd + i) % 3 * .02, (i + .5) / 7), A(.97 - (sd + i * 2) % 4 * .02, (i + .5) / 7)], ['#d9bd86', '#c4a267', '#e6d1a2'][(i + sd) % 3], .06);
      }
      else if (n === '各家搬来的桌子') { const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), sd = Math.abs(Math.round(x * 3 + y)); for (const v of [-.2, 1.2]) line([A(.06, v), A(.94, v)], '#7c5a3a', .3); for (let i = 0; i < 3; i++) { const w0 = [0, .36, .68, 1]; face([A(w0[i], i === 1 ? .06 : 0), A(w0[i + 1] - .015, i === 1 ? .06 : 0), A(w0[i + 1] - .015, i === 2 ? .92 : 1), A(w0[i], i === 2 ? .92 : 1)], ['#b08a5c', '#c49d6c', '#9a744c'][(i + sd) % 3], '#5f452e'); } for (let i = 0; i < 6; i++) { const e = A(.1 + i * .16, .32 + (i * 3 % 4) * .12); disc(e[0], e[1], .13, ['#f4ead4', '#d9734a', '#7fa968', '#f0c96a'][(i + sd) % 4], 'rgba(90,60,40,.5)'); } }
      else if (n === '透气的上层屋顶') { const sh = f => '#' + [1, 3, 5].map(i => Math.min(255, Math.round(parseInt(c.slice(i, i + 2), 16) * f)).toString(16).padStart(2, '0')).join(''), L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), a = A(.32, .5), b = A(.68, .5); face([A(0, 0), A(1, 0), b, a], sh(1.1), '#6d6250'); face([A(1, 0), A(1, 1), b], sh(.9), '#6d6250'); face([A(1, 1), A(0, 1), a, b], sh(.8), '#6d6250'); face([A(0, 1), A(0, 0), a], sh(1.02), '#6d6250'); line([a, b], sh(1.25), .16); }
      else if (n === '鱼市场的瓦顶') { const sh = f => '#' + [1, 3, 5].map(i => Math.min(255, Math.round(parseInt(c.slice(i, i + 2), 16) * f)).toString(16).padStart(2, '0')).join(''), L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), a = A(.22, .5), b = A(.78, .5); face([A(0, 0), A(1, 0), b, a], sh(1.12), '#6b4029'); face([A(1, 0), A(1, 1), b], sh(.92), '#6b4029'); face([A(1, 1), A(0, 1), a, b], sh(.8), '#6b4029'); face([A(0, 1), A(0, 0), a], sh(1.03), '#6b4029'); if (k > 3) for (let i = 1; i < 9; i++) { const t = i / 9 * .5; line([A(t * .44, t), A(1 - t * .44, t)], 'rgba(90,46,26,.28)', .07); line([A(t * .44, 1 - t), A(1 - t * .44, 1 - t)], 'rgba(90,46,26,.28)', .07); } line([a, b], '#dba57e', .34); }
      else if (n === '小潮灯塔的绿顶') { disc(x + s, y + s * 1.1, m * .4, 'rgba(48,38,56,.2)'); disc(x, y, m * .47, '#fbf8ef', '#a9a596'); disc(x, y, m * .36, '#efeadc', '#b9b4a4'); disc(x, y, m * .27, c, '#2f5c49'); disc(x - m * .05, y - m * .06, m * .16, '#6aa78c'); disc(x, y, m * .045, '#f4e3a8', '#7a6a3a'); }
      else if (n === '歪在沙上的小船') {                         // pulled up on the sand, lying on one side; the outline is the hull
        face(P, '#e9dfc8', '#5a4632'); let far = 0, best = [0, 0]; P.forEach((p, i) => P.forEach((q, j) => { const e = Math.hypot(p[0] - q[0], p[1] - q[1]); if (e > far) { far = e; best = [i, j]; } })); const a = P[best[0]], b = P[best[1]], q = P.map(p => [x + (p[0] - x) * .74, y + (p[1] - y) * .74]); face(P, c, '#4a3a2c'); face(q, '#c9a877', '#7c5a3a'); const z = t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], u = [-(b[1] - a[1]) / far, (b[0] - a[0]) / far]; for (const t of [.34, .52, .7]) line([[z(t)[0] - u[0] * .5, z(t)[1] - u[1] * .5], [z(t)[0] + u[0] * .5, z(t)[1] + u[1] * .5]], '#8d6a45', .2);
      }
      else if (/门前晾的网|晒网的木架/.test(n)) { const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), l = Math.max(ax, ay); face(P, 'rgba(96,126,124,.42)'); if (k > 4) { const m2 = Math.round(l / .45); for (let i = 0; i <= m2; i++) line([A(i / m2, 0), A(Math.min(1, (i + 1) / m2), 1)], 'rgba(62,92,92,.6)', .035); } line([A(0, .5), A(1, .5)], '#7a5a3a', .12); for (const e of [A(0, .5), A(1, .5)]) disc(e[0], e[1], .13, '#5f4329'); for (const t of [.2, .47, .81]) { const e = A(t, .85); disc(e[0], e[1], .13, '#d9743f', 'rgba(110,50,24,.7)'); } }
      else if (n === '石水渠') { face(P, '#cdb78e'); face([I(0, .16), I(1, .16), I(1, .84), I(0, .84)], c); if (k > 6) line([I(.1, .4), I(.8, .44)], 'rgba(235,250,250,.6)', .04); }
      else if (n === '渠上的石板') { face(P, c, 'rgba(120,96,62,.55)'); }
      else if (n === '老井') {                                  // an old stepped well: worn stone rim, narrow ledges going down, dark water, one flight of steps
        const Q = (f, a = 0, b = 0) => P.map(p => [x + a + (p[0] - x) * f, y + b + (p[1] - y) * f]);
        face(Q(1), '#dcc79e', '#a58a5c'); if (k > 4) for (let i = 0; i < 22; i++) { const t = i / 22 * 6.283 + (i % 3) * .05; line([[x + Math.cos(t) * w * .435, y + Math.sin(t) * h * .435], [x + Math.cos(t) * w * .49, y + Math.sin(t) * h * .49]], 'rgba(120,94,58,.5)', .06); }
        [['.86', '#c4aa7c'], ['.79', '#b0946a'], ['.72', '#9c825c'], ['.65', '#88714f']].forEach(([f, F]) => face(Q(+f), F, 'rgba(84,64,40,.55)')); face(Q(.57), '#2f6f80', '#54452f'); face(Q(.44, .35, .4), 'rgba(120,190,196,.35)');
        g.save(); g.beginPath(); Q(.86).forEach((p, i) => i ? g.lineTo(tx(p[0]), ty(p[1])) : g.moveTo(tx(p[0]), ty(p[1]))); g.closePath(); g.clip(); g.beginPath(); g.rect(tx(x - w), ty(y - h), w * 2 * k, h * 2 * k); g.moveTo(tx(x + w * .09) + w * .43 * k, ty(y + h * .1)); g.arc(tx(x + w * .09), ty(y + h * .1), w * .43 * k, 0, 7, true); g.fillStyle = 'rgba(48,34,40,.3)'; g.fill(); g.restore();
        for (let i = 0; i < 6; i++) { const r0 = .43 - i * .026, r1 = r0 - .026, a = 1.9; const z = (r, o) => [x + Math.cos(a) * w * r - Math.sin(a) * o, y + Math.sin(a) * h * r + Math.cos(a) * o]; face([z(r0, -.75), z(r0, .75), z(r1, .75), z(r1, -.75)], i % 2 ? '#d2bb90' : '#e0cca4', 'rgba(110,84,50,.6)'); }
      }
      else if (n === '小井') { disc(x, y, m * .5, '#d8c49c', '#9a8056'); disc(x, y, m * .33, '#2f5566', '#6b5638'); for (const u of [-1, 1]) disc(x + u * m * .52, y, .1, '#6e4f33'); line([[x - m * .52, y], [x + m * .52, y]], '#7a5638', .16); line([[x - .04, y], [x - .04, y + .22]], '#d9c08a', .07); disc(x, y + .3, .14, '#a86c42', '#5f4028'); }
      else if (n === '旧石水槽') { face(P, c, '#857350'); const q = P.map(p => [x + (p[0] - x) * .86, y + (p[1] - y) * .86]), A = ax > ay ? [I(.05, .22), I(.95, .22), I(.95, .78), I(.05, .78)] : [I(.22, .05), I(.78, .05), I(.78, .95), I(.22, .95)]; void q; face(A, '#7fb9c2', '#6b5b3f'); }
      else if (n === '香料席子') {                              // a straw mat with baskets of spice, now and then a sack
        const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), sd = Math.abs(Math.round(x * 7 + y * 13)), C = ['#d9772e', '#c23b26', '#e4b23a', '#8a4a2a', '#b7a13c', '#7d8a45', '#d8c49a']; face(P, c, 'rgba(110,80,44,.55)');
        if (k > 5) for (let i = 1; i < 6; i++) line([A(.02, i / 6), A(.98, i / 6)], 'rgba(120,88,48,.28)', .04);
        const N = 3 + sd % 3; for (let i = 0; i < N; i++) { const e = A((i + .6 + (sd * (i + 3) % 5) * .06) / (N + .2), .34 + ((sd >> i) % 4) * .1), r = .24 + (sd * (i + 2) % 4) * .035; disc(e[0] + .08, e[1] + .1, r, 'rgba(48,38,56,.25)'); disc(e[0], e[1], r, '#a77f4c', '#6e4f2c'); disc(e[0], e[1], r * .76, C[(sd + i * 3) % 7]); }
        if (sd % 3 === 0) { const e = A(.9, .72); disc(e[0], e[1], .26, '#d7c6a2', '#8f7a54'); }
      }
      else if (n === '棕榈枝棚') {                              // palm branches laid over light poles: one looks through at the lane
        const L = ax > ay, A = (u, v) => L ? I(u, v) : I(v, u), l = Math.max(ax, ay), sd = Math.abs(Math.round(x * 3 + y * 5));
        face(P, 'rgba(150,116,66,.2)'); const N = Math.max(8, Math.round(l / .42)); for (let i = 0; i < N; i++) { const j = (sd * (i + 3)) % 7; if (j === 0) continue; const t = (i + .5) / N; line([A(t, -.02 + j * .006), A(t + (j - 3) * .003, 1.02 - j * .008)], ['#b08d55', '#9c7a45', '#c2a067'][(i + sd) % 3], .2); }
        for (const v of [.06, .5, .94]) line([A(0, v), A(1, v)], '#76542f', .14); if (sd % 3 === 1) face([A(.32, .1), A(.58, .06), A(.6, .5), A(.34, .54)], 'rgba(214,188,140,.92)', 'rgba(130,100,60,.7)');
        for (const u of [.02, .98]) for (const v of [.06, .94]) { const e = A(u, v); disc(e[0], e[1], .11, '#5f4226'); }
      }
      else if (n === '集会堂的蓝顶') { disc(x, y, m * .56, '#e6dbc2', '#a8977a'); disc(x, y, m * .5, c, '#3f737c'); disc(x - m * .07, y - m * .08, m * .36, '#74b0b6'); disc(x - m * .12, y - m * .14, m * .18, '#9acbcc'); if (k > 4) for (let i = 0; i < 12; i++) line([[x, y], [x + Math.cos(i * .5236) * m * .49, y + Math.sin(i * .5236) * m * .49]], 'rgba(50,96,106,.35)', .05); disc(x, y, .2, '#d9b45c', '#7a5a28'); }
      else if (n === '图书馆的石门框') { face(P, c, '#8d8064'); line([I(0, .5), I(1, .5)], 'rgba(120,104,76,.6)', .08); }
      else if (n === '木板水车') { for (let i = 0; i < 9; i++) cell(-.12, (i + .12) / 9, 1.12, (i + .62) / 9, i % 2 ? '#a9855a' : '#94714a', '#5a4028'); line([I(.12, 0), I(.12, 1)], '#6b4a2e', .16); line([I(.88, 0), I(.88, 1)], '#6b4a2e', .16); line([I(-.3, .5), I(1.6, .5)], '#5a4028', .3); }
      else if (n === '撑老藤的木柱') disc(x, y, .17, c, '#4a3220');
      else if (n === '老藤') {                                  // one old vine: leaves close together, some tiles look through
        const T = P.map(p => [p[0], p[1]]), IN = (a, b) => { let r = false; for (let i = 0, j = T.length - 1; i < T.length; j = i++) if ((T[i][1] > b) !== (T[j][1] > b) && a < (T[j][0] - T[i][0]) * (b - T[i][1]) / (T[j][1] - T[i][1]) + T[i][0]) r = !r; return r; }, C = ['#588f40', '#6a9f4b', '#4c7f39', '#7cab55'], Z = [];
        for (let a = Math.min(...xs); a < Math.max(...xs); a += .42) for (let b = Math.min(...ys); b < Math.max(...ys); b += .42) { const q = Ground.hash(Math.round(a * 10), Math.round(b * 10), 7), r = Ground.hash(Math.round(a * 10), Math.round(b * 10), 8), e = [a + (q - .5) * .4, b + (r - .5) * .4]; if (q < .86 && IN(e[0], e[1])) Z.push([e[0], e[1], .27 + r * .16, q * 40 | 0]); }
        for (const z of Z) disc(z[0] + .5, z[1] + .55, z[2], 'rgba(48,38,56,.16)'); for (const z of Z) disc(z[0], z[1], z[2], C[z[3] % 4], k > 7 ? 'rgba(44,76,32,.45)' : null);
      }
      else if (/绳网/.test(n)) { face(P, 'rgba(185,154,106,.35)', '#7a5638'); for (let i = 1; i < 6; i++) { line([I(i / 6, 0), I(i / 6, 1)], '#a5824f', .08); line([I(0, i / 6), I(1, i / 6)], '#a5824f', .08); } }
      else if (/滑梯/.test(n)) { face(P, c, '#8f6420'); cell(.02, .2, .98, .8, '#f6d88e'); }
      else if (n === '大灯泡') { disc(x, y, m / 2, c, '#c9973f'); disc(x, y, m * .3, '#fff6d2'); disc(x, y, m * .13, '#d8a94e', '#8a6a34'); }
      else if (n === '四等星的小舞台') { disc(x, y, m / 2, '#cdbf9f', '#8a7a5c'); disc(x, y, m * .38, c, '#a99a78'); }
      else if (n === '大耳机') { line(Array.from({ length: 13 }, (_, i) => [x - w * .42 + w * .84 * i / 12, y - h * .12 - Math.sin(i / 12 * Math.PI) * h * .1]), '#2b313b', .9); line(Array.from({ length: 13 }, (_, i) => [x - w * .42 + w * .84 * i / 12, y - h * .12 - Math.sin(i / 12 * Math.PI) * h * .1]), '#6b7686', .4); for (const q of [-1, 1]) { g.beginPath(); g.ellipse(tx(x + q * w * .42), ty(y), w * .075 * k, h * .46 * k, 0, 0, 7); g.fillStyle = c; g.fill(); g.strokeStyle = '#1f242c'; g.lineWidth = Math.max(.6, .12 * k); g.stroke(); g.beginPath(); g.ellipse(tx(x + q * w * .455), ty(y), w * .028 * k, h * .36 * k, 0, 0, 7); g.fillStyle = '#e08a5a'; g.fill(); } }
      else if (n === '月亮灯') { g.beginPath(); g.ellipse(tx(x), ty(y), w / 2 * k, h / 2 * k, 0, 0, 7); g.fillStyle = c; g.fill(); g.strokeStyle = '#c9a65c'; g.lineWidth = Math.max(.6, .1 * k); g.stroke(); g.beginPath(); g.ellipse(tx(x - w * .1), ty(y - h * .1), w * .2 * k, h * .3 * k, 0, 0, 7); g.fillStyle = '#fffaf0'; g.fill(); }
      else if (n === '面具小摊' || n === '小吃车' || n === '花车') { face(P, c, '#6b4a34'); for (let i = 0; i < 5; i += 2) cell(i / 5, 0, (i + 1) / 5, 1, '#fbf3e0'); if (n === '花车') for (let i = 0; i < 6; i++) { const p = I(.12 + .15 * i, 1); disc(p[0], p[1], .22, ['#e9788a', '#f2c14e', '#b98ad0'][i % 3]); } }
      else if (n === '旅馆门廊') { face(P, c, '#7d2f2c'); cell(.08, .08, .92, .92, null, '#dcb867'); disc(x, y, d[3] > 4 && y > 10273 && y < 10274 ? 1.15 : .3, '#dcb867', '#8f6f34'); }
      else if (n === '三只叠起来的大皮箱') { face(P, '#8a5636', '#54341f'); cell(.06, .08, .9, .88, '#b5774a', '#54341f'); cell(.18, .2, .8, .74, '#d09a66', '#54341f'); cell(.3, .2, .36, .74, '#54341f'); cell(.62, .2, .68, .74, '#54341f'); }
      else if (n === '矮戏台') { face(P, '#c49a6c', '#6b4a34'); const west = w < h; cell(0, 0, 1, .12, c); cell(0, .88, 1, 1, c); disc(x, y, .55, '#e6cf9c', '#6b4a34'); void west; }
      else if (n === '面具墙') { face(P, c, '#5a3d28'); for (let i = 0; i < 7; i++) disc(x - w * .15, y - h * .42 + h * .14 * i, i === 3 ? .55 : .34, ['#d79a55', '#8fa968', '#c9704f'][i % 3], '#5a3d28'); }
      else if (n === '街边钢琴') { face(P, c, '#1c1a19'); const q = I(.5, .85); disc(x, y, .28, '#e0a25a'); void q; }
      else if (n === '一排五个挂钟') for (let i = 0; i < 5; i++) disc(x, y - h * .42 + h * .21 * i, .4, '#fbf6ea', '#a77d33');
      else if (n === '大唱片') { face(P, c, '#15171c'); cell(.4, 0, .6, 1, '#e08a5a'); }
      else if (n === '大收音机') { face(P, c, '#8a4a2c'); cell(.12, .1, .88, .45, '#f4e6cb', '#8a4a2c'); cell(.12, .55, .88, .9, '#c86a42'); }
      else if (n === '大风扇') { face(P, c, '#4c7780'); disc(x, y, m * .42, null, '#eef6f7'); disc(x, y, m * .14, '#eef6f7'); }
      else face(P, c, 'rgba(60,40,30,.6)');
    }
    for (const d of L) if (d[0] === 'o') for (const p of d[1]) { disc(p[0] + .5, p[1] + .55, .16, 'rgba(48,38,56,.3)'); disc(p[0], p[1], .17, '#9a6c42', '#5a3d28'); }
  }
  function buildings(list) {
    if (list.some(b => b.tier || b.deco)) {
      const B = list.filter(b => b.tier), E = list.filter(b => b.deco); buildings(list.filter(b => !b.tier).map(b => b.deco ? Object.assign(Object.create(Object.getPrototypeOf(b)), b, { deco: null }) : b));
      if (k < .35) { for (const b of B) for (const t of b.tier.tiers) { g.beginPath(); t.poly.forEach((p, i) => i ? g.lineTo(tx(p[0]), ty(p[1])) : g.moveTo(tx(p[0]), ty(p[1]))); g.closePath(); g.fillStyle = t.z1 > 40 ? '#eef2f3' : '#dfe3e3'; g.fill(); } return; }
      tierShadow(B); if (k > 3) for (const b of B) if (b.door) steps(b, 0); for (const b of B) cityTiers(g, tx, ty, k, b.tier); if (k > 3) for (const b of B) if (b.dr && b.dr[1] === 3) steps(b, 1); for (const b of E) deco(b.deco.filter(d => !HIGH.test(d[2]))); return;
    }
    if (list.some(b => b.big)) { const B = list.filter(b => b.big); buildings(list.filter(b => !b.big)); if (k > 3) for (const b of B) if (b.door) steps(b, 0); B.sort((p, q) => p.big.length - q.big.length).forEach(big); return; }
    if (k < .35) {      // far away: solid blocks
      for (const b of list) { if (b.kind === 'shed') continue; g.fillStyle = hex(b.parts[0].col, .86); g.beginPath(); quad(corner(b.parts[0])); g.fill(); } return;
    }
    g.fillStyle = 'rgba(48,38,56,.30)'; g.beginPath();
    for (const b of list) for (const p of b.parts) { const h = b.kind === 'shed' ? .7 : b.kind === 'tower' && p !== b.parts[0] ? 1.6 : .9 + b.h * .75; if (p.roof === 'dome' || p.roof === 'cone' || p.roof === 'round') { g.moveTo(tx(p.x + h) + p.w / 2 * k, ty(p.y + h * 1.1)); g.arc(tx(p.x + h), ty(p.y + h * 1.1), p.w / 2 * k, 0, 7); const r = p.w / 2 / 1.4866, u = r * 1.1, q = [[p.x - u, p.y + r], [p.x + u, p.y - r], [p.x + u + h, p.y - r + h * 1.1], [p.x - u + h, p.y + r + h * 1.1]]; quad(q); } else { const c = corner(p), area = q => { let z = 0; for (let i = 0; i < q.length; i++) { const u = q[i], v = q[(i + 1) % q.length]; z += u[0] * v[1] - v[0] * u[1]; } return z; }; if (area(c) < 0) c.reverse(); quad(c, h, h * 1.1);
      for (let i = 0; i < 4; i++) { const u = c[i], v = c[(i + 1) % 4], q = [u, v, [v[0] + h, v[1] + h * 1.1], [u[0] + h, u[1] + h * 1.1]]; if (area(q) < 0) q.reverse(); quad(q); } } }        // the shadow hangs together with the foot of the wall, also of a tower
    g.fill('nonzero');
    if (k > 3) for (const b of list) if (b.door) steps(b, 0);
    for (const b of list) { const J = k > .8 && b.parts.length > 1 ? joined(b) : null; if (J) { for (const p of b.parts) if (p.roof === 'flat') roof(p, b, 1); joinedRoof(b, J); b.parts.forEach((p, i) => { if (!J.set.has(p) && p.roof !== 'flat') roof(p, b, 1); }); } else b.parts.forEach((p, i) => roof(p, b, i));  if (k > 2.6) { hallTop(b); roofTop(b); } }
    if (k > 3) for (const b of list) if (b.dr && b.dr[1] === 3) steps(b, 1);
  }
  // ---- the way in: the door in the wall, and in front of it a mat, one slab, two steps, or, where the wall stands on the pavement, a step let into the wall
  const STEP = { machiya: ['#a3a097', '#bdbab0', 1.7], stone: ['#b7ad98', '#d3cab6', 1.8], adobe: ['#cda878', '#e2c497', 1.6], cabin: ['#8d6a47', '#b08a5e', 1.7], chalet: ['#8d6a47', '#b08a5e', 1.8], hut: ['#9a8a6c', '#bcae8d', 1.4], shop_b: ['#a9a69e', '#c9c6bd', 2.2], house: ['#b3a78f', '#d6cbb4', 1.7] }, DOOR = ['#7a4a32', '#3f6f5a', '#4a6284', '#8a5a2b', '#6b3d3f'], MAT = ['#8b6b4a', '#6d7460', '#7d4f45', '#5e6470'];
  function steps(b, late) {
    if (!b.dr) return; const [a, t] = b.dr; if ((t === 3) !== !!late) return; const x = tx(b.door[0]), y = ty(b.door[1]); if (x < -40 || y < -40 || x > PX + 40 || y > PX + 40) return; const [dk, lt, w] = STEP[b.kind] || STEP.house, h = w / 2, R = (c, x0, y0, x1, y1) => { g.fillStyle = c; g.fillRect(x0 * k, y0 * k, (x1 - x0) * k, (y1 - y0) * k); }, dr = DOOR[b.id % 5];
    g.save(); g.translate(x, y); g.rotate(a);
    if (t === 4) {
      R('rgba(48,38,56,.24)', .1, -1.5, 3, 1.95); R(dk, 0, -1.7, 2.75, 1.7); R(lt, 0, -1.7, 2.66, 1.7); R(dk, 0, -1.55, 2.3, 1.55); R(lt, 0, -1.55, 2.2, 1.55); R(MAT[(b.id >> 2) % 4], 1.72, -.8, 2.12, .8);
      R('rgba(38,32,46,.35)', .1, -1.25, 1.95, 1.7); R(dr, -.1, -1.45, 1.62, 1.45); R('rgba(255,255,255,.16)', -.1, -1.45, 1.62, 0); R('rgba(0,0,0,.28)', 1.5, -1.45, 1.62, 1.45); R('rgba(255,240,210,.5)', -.1, -.04, 1.5, .04); for (const v of [-1.36, 1.2]) R('#efe6d2', 1.46, v, 1.64, v + .16);
    } else if (t === 7) {
      R('rgba(48,38,56,.26)', .1, -1.55, 1.3, 1.9); R(dr, -.1, -1.65, 1, 1.65); for (let v = -1.65; v < 1.5; v += .66) R('rgba(255,248,230,.55)', -.1, v, 1, v + .33); R('rgba(0,0,0,.22)', .9, -1.65, 1, 1.65); R(lt, 1.02, -.75, 1.3, .75);
    } else if (t === 5) {
      R('rgba(48,38,56,.24)', .1, -2, 2.8, 2.5); for (const [d, v] of [[2.5, 2.2], [1.9, 2.05], [1.3, 1.9]]) { R(dk, 0, -v, d, v); R(lt, 0, -v, d - .12, v); } R('rgba(30,24,28,.5)', -.16, -1.3, .1, 1.3); R(dr, -.1, -1.15, .12, 1.15); R('rgba(255,240,210,.6)', -.1, -.05, .12, .05); for (const v of [-2.15, 1.85]) R('#8f8672', .1, v, 2.4, v + .3);
    } else if (t === 6) {
      R('rgba(120,116,108,.9)', 0, -1.8, 1.5, 1.8); R('#c4c0b5', 0, -1.7, 1.42, 1.7); if (k > 5) for (let v = -1.5; v < 1.6; v += .5) R('rgba(90,86,80,.28)', .1, v, 1.3, v + .07); R('rgba(30,24,28,.55)', -.2, -1.62, .1, 1.62); R('#8f9ba0', -.14, -1.5, .14, 1.5); R('rgba(255,255,255,.4)', -.02, -1.5, .03, 1.5); for (const v of [-1.72, 1.56]) R('#e2b43c', .14, v, .34, v + .16);
    } else if (t === 3) { R('rgba(30,24,28,.55)', -.55, -h * .72, .04, h * .72); R(dr, -.55, -h * .62, -.32, h * .62); R(lt, -.3, -h * .66, .04, h * .66); if (k > 6) R('rgba(60,48,40,.35)', -.3, -h * .66, -.24, h * .66); }
    else {
      if (t === 2) { R('rgba(48,38,56,.24)', .1, -h - .02, 1.5, h + .28); R(dk, 0, -h - .18, 1.36, h + .18); R(lt, 0, -h - .18, 1.26, h + .18); R(dk, 0, -h, .86, h); R(lt, 0, -h, .76, h); if (k > 8) { R('rgba(255,255,255,.35)', 1.2, -h - .18, 1.26, h + .18); R('rgba(255,255,255,.35)', .7, -h, .76, h); } }
      else if (t === 1) { R('rgba(48,38,56,.22)', .1, -h + .1, .98, h + .22); R(dk, 0, -h, .86, h); R(lt, 0, -h, .76, h); if (k > 8) R('rgba(255,255,255,.35)', .7, -h, .76, h); }
      const m = t ? .14 : .2, mw = h * (t ? .6 : .66), c = MAT[(b.id >> 2) % 4]; if (t !== 2 || b.id % 3) { R(c, m, -mw, m + .46, mw); if (k > 7) { g.strokeStyle = 'rgba(255,244,220,.45)'; g.lineWidth = Math.max(.6, k * .04); g.strokeRect((m + .07) * k, (-mw + .07) * k, .32 * k, (mw * 2 - .14) * k); } }
      R('rgba(30,24,28,.5)', -.14, -h * .66, .06, h * .66); R(dr, -.1, -h * .58, .06, h * .58);
    }
    g.restore();
  }
  // ---- walls, cables, ferries
  function hedges(list) {
    const h = list.filter(l => l.k === 'tea'); if (!h.length || k < .1) return;
    if (k < .28) { g.beginPath(); h.forEach((l, i) => { if (Math.round(l.p[0] + l.p[1] * 3) % 5 < 2) poly(l.p, false); }); stroke('rgba(88,132,62,.8)', 1); return; }
    const all = () => { g.beginPath(); for (const l of h) poly(l.p, false); };
    if (k > 1) { g.save(); g.translate(k * .45, k * .55); all(); stroke('rgba(50,52,34,.30)', k * 2.7); g.restore(); }
    all(); stroke('#5f8a43', Math.max(.7, k * 2.7)); if (k > .7) { g.save(); g.translate(-k * .2, -k * .25); all(); stroke('#7fae58', k * 1.7); g.restore(); }
    if (k > 1.6) for (const l of h) along(l.p, k > 4 ? .75 : 1.5, (x, y) => { const q = Ground.hash(x * 7 | 0, y * 7 | 0, 17), u = Ground.hash(x * 7 | 0, y * 7 | 0, 18); g.fillStyle = q > .5 ? '#9cc870' : '#6c9a4c'; g.beginPath(); g.arc(tx(x + (q - .5) * 1.8), ty(y + (u - .5) * 1.8), k * (.2 + .2 * u), 0, 7); g.fill(); });
  }
  // tram rails lie in the street, a track for each direction; drawn after the road so that they can be seen
  // a steep lane between two flights of steps: the middle stays a paved slope for the few cars that live there, the walks on both sides climb in treads, a rope on posts along one of them, a gutter along the other
  function stairs(list) {
    if (k < 2) return; for (const l of list) if (l.k === 'stairs') { const p = l.p;
      for (const s of [-1, 1]) { g.beginPath(); along(p, .55, (x, y, dx, dy) => { g.moveTo(tx(x - dy * 2.2 * s), ty(y + dx * 2.2 * s)); g.lineTo(tx(x - dy * 3.95 * s), ty(y + dx * 3.95 * s)); }); stroke('rgba(96,88,104,.55)', Math.max(.5, k * .1), null, 'butt'); }
      g.beginPath(); offset(p, 2.25); stroke('#8d9a9e', k * .22, null, 'butt'); if (k > 3) { g.beginPath(); offset(p, -2.3); stroke('#c9ab7c', Math.max(.7, k * .08), null, 'butt'); along(p, 2.6, (x, y, dx, dy) => { g.fillStyle = '#7a5538'; g.beginPath(); g.arc(tx(x + dy * 2.3), ty(y - dx * 2.3), k * .13, 0, 7); g.fill(); }); }
    }
  }
  function trams(list) {
    if (k < .3) return; for (const l of list) if (l.k === 'tram' || l.k === 'tram1') for (const c of l.k === 'tram' ? [-2.15, 2.15] : [0]) {
      if (k <= 1.3) { g.beginPath(); offset(l.p, c); stroke('rgba(84,92,94,.55)', Math.max(.7, k * .9), null, 'butt'); continue; }
      g.beginPath(); offset(l.p, c); stroke('rgba(108,104,98,.26)', k * 2.3, null, 'butt');
      for (const o of [-.72, .72]) { g.beginPath(); offset(l.p, c + o); stroke('rgba(52,50,54,.6)', Math.max(1, k * .27), null, 'butt'); g.beginPath(); offset(l.p, c + o); stroke('#c9cfd1', Math.max(.6, k * .1), null, 'butt'); }
    }
  }
  function lines(list, top) {
    for (const l of list) {
      const p = l.p, t = l.k; if (t === 'damcrest' ? top !== 2 : top !== (t === 'hv' || t === 'ug' || t === 'scaffold' || t === 'cable' || t === 'bridge' || t === 'skyb' || t === 'rope' || t === 'lift' || t === 'power')) continue;
      if (t === 'wall' || t === 'adobewall') { if (k < .12) continue; const w = Math.max(1.6, k * (t === 'wall' ? 4.6 : 3.4)), c = t === 'wall' ? '#b3ab9b' : '#d3ab74'; path(p); g.save(); g.translate(k * 1.6, k * 1.8); path(p); stroke('rgba(48,38,56,.28)', w, null, 'butt'); g.restore(); path(p); stroke('#6b5f50', w + Math.max(1, k * .5), null, 'butt'); path(p); stroke(c, w, null, 'butt'); if (k > 1.6) for (const o of [-1, 1]) { g.beginPath(); offset(p, o * (t === 'wall' ? 1.75 : 1.2)); stroke(hex(c, 1.14), k * .7, [k * .9, k * .7], 'butt'); } }
      else if (t === 'tea' || CW[t] || t === 'rootlet') continue;
      else if (t === 'whitewall' || t === 'stonewall') { if (k < .35) continue; const st = t === 'stonewall', w = st ? 2.6 : .62; g.save(); g.translate(k * (st ? .8 : .3), k * (st ? 1 : .36)); path(p); stroke('rgba(48,38,56,.28)', k * w, null, 'butt'); g.restore(); path(p); stroke(st ? '#8d877b' : '#f4f0e4', Math.max(1, k * w), null, 'butt'); if (!st) { path(p); stroke('#5a5f66', Math.max(.6, k * .42), null, 'butt'); } if (k > 1.8) { path(p); stroke(st ? 'rgba(60,54,46,.4)' : '#7d8288', k * (st ? w : .42), st ? [k * .16, k * 1.3] : [k * .14, k * .5], 'butt'); } }
      else if (t === 'tram' || t === 'tram1') continue;
      else if (t === 'wall2') { if (k < .5) continue; path(p); stroke('#5f452e', k * 1.1); if (k > 1.5) { g.fillStyle = '#9a7550'; along(p, .8, (x, y) => { g.beginPath(); g.arc(tx(x), ty(y), k * .36, 0, 7); g.fill(); }); } }
      else if (t === 'oysterwall') { if (k < .8) continue; g.save(); g.translate(k * .3, k * .36); path(p); stroke('rgba(48,38,56,.26)', k * .5, null, 'butt'); g.restore(); path(p); stroke('#8f8a86', Math.max(1.2, k * .52), null, 'round'); path(p); stroke('#e9e4dc', Math.max(.7, k * .4), null, 'round'); if (k > 4) { path(p); stroke('#a9a4a8', k * .34, [k * .1, k * .16], 'butt'); path(p); stroke('#f7f3ec', k * .14, [k * .12, k * .14], 'butt'); } }
      else if (t === 'mudwall' && l.n === '匣钵墙') {            // a low wall of worn-out saggars: round clay boxes piled up, no two rows alike
        if (k < .8) continue; g.save(); g.translate(k * .22, k * .27); path(p); stroke('rgba(48,38,56,.24)', k * .5, null, 'butt'); g.restore(); path(p); stroke('#8a5a42', Math.max(1.1, k * .44), null, 'butt');
        if (k > 4) { let j = 0; for (let i = 0; i + 3 < p.length; i += 2) { const a = [p[i], p[i + 1]], b = [p[i + 2], p[i + 3]], n = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.max(1, Math.round(n / .42)); for (let q = 0; q < m; q++, j++) { const h = Ground.hash(j, Math.round(a[0]), 5), X = a[0] + (b[0] - a[0]) * (q + .5) / m, Y = a[1] + (b[1] - a[1]) * (q + .5) / m; g.beginPath(); g.arc(tx(X), ty(Y), k * (.19 + h * .05), 0, 7); g.fillStyle = ['#b98866', '#a9775a', '#c79a76', '#8f5f48'][h * 4 | 0]; g.fill(); if (k > 9) { g.strokeStyle = 'rgba(84,48,32,.7)'; g.lineWidth = k * .035; g.stroke(); g.beginPath(); g.arc(tx(X), ty(Y), k * .1, 0, 7); g.stroke(); } } } }
      }
      else if (t === 'lowwall' || t === 'mudwall') { if (k < .8) continue; const lw = t === 'lowwall', w = lw ? .27 : .36, c = lw ? '#bdb5a5' : '#dcb988'; g.save(); g.translate(k * .22, k * .27); path(p); stroke('rgba(48,38,56,.24)', k * w * 1.1, null, 'butt'); g.restore(); path(p); stroke(lw ? '#7d705a' : '#94754c', Math.max(1.1, k * (w + .09)), null, 'square'); path(p); stroke(c, Math.max(.6, k * w), null, 'square'); if (k > 9) { path(p); stroke(hex(c, 1.1), k * w * .55, [k * .62, k * .05], 'butt'); } }
      else if (t === 'hedge') { if (k < 1.2) continue; g.save(); g.translate(k * .24, k * .3); path(p); stroke('rgba(44,52,34,.26)', k * .66); g.restore(); path(p); stroke('#56803f', k * .66); g.save(); g.translate(-k * .05, -k * .06); path(p); stroke('#79a854', k * .44); g.restore(); if (k > 5) along(p, .42, (x, y) => { const q = Ground.hash(x * 9 | 0, y * 9 | 0, 23), u = Ground.hash(x * 9 | 0, y * 9 | 0, 24); g.fillStyle = q > .5 ? '#93c069' : '#66954a'; g.beginPath(); g.arc(tx(x + (q - .5) * .34), ty(y + (u - .5) * .34), k * (.06 + .07 * u), 0, 7); g.fill(); }); }
      else if (t === 'narrow') { if (k < .5) continue; if (k > 1.6) { g.beginPath(); path(p); stroke('#8b6a4b', k * 1.5, [k * .22, k * .55], 'butt'); } path(p); stroke('#5f574e', Math.max(.8, k * .85), null, 'butt'); path(p); stroke('#d6cdb6', Math.max(.4, k * .62), null, 'butt'); if (k > 1.6) { path(p); stroke('#8b6a4b', k * .62, [k * .22, k * .55], 'butt'); } }
      else if (t === 'salttrack') { if (k < .4) continue; path(p, true); stroke('rgba(196,178,140,.55)', k * 3.2); if (k > 1.2) for (const o of [-.8, .8]) { g.beginPath(); offset(p, o); stroke('rgba(150,130,96,.5)', k * .4); } }
      else if (t === 'rope2') { if (k < .4) continue; path(p); stroke('#4f4238', Math.max(.8, k * .22)); }
      else if (t === 'leachditch') { if (k < .6) continue; path(p, true); stroke('#6a5c42', k * 1.9); path(p, true); stroke('#75683f', k * 1.1); }
      else if (t === 'coppergut') {                            // a copper trough on low posts, hot water in it
        if (k < .9) continue; g.save(); g.translate(k * .2, k * .28); path(p); stroke('rgba(48,38,56,.24)', k * .62, null, 'butt'); g.restore(); path(p); stroke('#9a5f38', Math.max(1, k * .62), null, 'butt'); path(p); stroke('#d08050', Math.max(.8, k * .5), null, 'butt'); path(p); stroke('#a5e6de', Math.max(.5, k * .3), null, 'butt');
      }
      else if (t === 'windnet') { if (k < .5) continue; g.save(); g.translate(k * 1.2, k * 1.4); path(p); stroke('rgba(48,38,56,.26)', k * 1.4, null, 'butt'); g.restore(); path(p); stroke('#7f8f86', Math.max(1, k * .8), [k * .5, k * .22], 'butt'); if (k > 1.4) { g.fillStyle = '#4f5a56'; along(p, 8, (x, y) => { g.beginPath(); g.arc(tx(x), ty(y), k * .4, 0, 7); g.fill(); }); } }
      else if (t === 'cargo') { path(p, true); stroke(k < .12 ? 'rgba(24,58,82,.34)' : k < .3 ? 'rgba(24,58,82,.55)' : 'rgba(24,58,82,.75)', k < .12 ? 1.1 : k < .3 ? 1.6 : 2.2, k < .3 ? [7, 5] : [12, 8], 'butt'); }
      else if (t === 'fence') { if (k < 1) continue; path(p); stroke('#a08a66', Math.max(.8, k * .22)); if (k > 2.5) { g.fillStyle = '#7a6243'; along(p, 2, (x, y) => { g.beginPath(); g.arc(tx(x), ty(y), k * .2, 0, 7); g.fill(); }); } }
      else if (t === 'brook') { if (k < .09 || k > .75) continue; path(p, true); stroke('#72bcce', Math.max(k < .2 ? .8 : 1.1, k * 2.4), null, 'butt'); }
      else if (t === 'ferry') { path(p, true); stroke('rgba(244,251,251,.9)', k < .3 ? 1.8 : 2.4, k < .3 ? [1, 6] : [2, 9]); }
      else if (t === 'cable') { if (k < .05) continue; path(p); stroke('rgba(255,255,255,.75)', 3.4); path(p); stroke('#463b52', 1.3); if (k > .1) along(p, k > .6 ? 130 : 420, (x, y, dx, dy) => { const s = Math.max(3, 2.6 * k); g.save(); g.translate(tx(x), ty(y)); g.rotate(Math.atan2(dy, dx)); g.fillStyle = 'rgba(48,38,56,.25)'; g.fillRect(-s + s * .8, -s * .6 + s * .9, s * 2, s * 1.2); g.fillStyle = '#c0453a'; g.fillRect(-s, -s * .6, s * 2, s * 1.2); if (k > 1) { g.fillStyle = '#e8f1f3'; g.fillRect(-s * .7, -s * .35, s * 1.4, s * .7); } g.restore(); }); }
      else if (t === 'lift') { if (k < .4) continue; const tow = l.n === 'tow', w = tow ? 0 : 2.1; for (const o of tow ? [0] : [-w, w]) { g.beginPath(); offset(p, o); stroke('#463b52', Math.max(.6, k * .13)); }
        along(p, tow ? 30 : 48, (x, y, dx, dy) => { g.save(); g.translate(tx(x), ty(y)); g.rotate(Math.atan2(dy, dx)); g.fillStyle = 'rgba(48,38,56,.25)'; g.fillRect(k * .5, -k * 2.2, k * .9, k * 5.6); g.fillStyle = '#7d8b94'; g.fillRect(-k * .4, -k * (tow ? .8 : 2.7), k * .8, k * (tow ? 1.6 : 5.4)); g.fillStyle = '#4c5a64'; g.beginPath(); g.arc(0, 0, k * .7, 0, 7); g.fill(); g.restore(); });
        if (k > .9) for (const sd of tow ? [0] : [-1, 1]) along(p, tow ? 9 : 15, (x, y, dx, dy) => { const a = Math.atan2(dy, dx), u = x - Math.sin(a) * w * sd + Math.cos(a) * 5 * sd, v = y + Math.cos(a) * w * sd + Math.sin(a) * 5 * sd; g.save(); g.translate(tx(u), ty(v)); g.rotate(a); g.fillStyle = 'rgba(48,38,56,.28)'; g.fillRect(k * .5, -k * .3, k * .7, k * 1.8); g.fillStyle = tow ? '#4c5a64' : '#c8433a'; g.fillRect(-k * .35, -k * (tow ? .35 : .9), k * .7, k * (tow ? .7 : 1.8)); g.restore(); }); 
        for (const e of [0, 1]) {                  // both ends: a platform, the great wheel, a roof over it
          const n = p.length, x = e ? p[n - 2] : p[0], y = e ? p[n - 1] : p[1], x2 = e ? p[n - 4] : p[2], y2 = e ? p[n - 3] : p[3], f = tow ? .62 : 1; g.save(); g.translate(tx(x), ty(y)); g.rotate(Math.atan2(y - y2, x - x2)); g.scale(k * f, k * f); const B = (a, b, c, d, col) => { g.fillStyle = col; g.fillRect(a, b, c, d); };
          B(-6.4, -4.6, 14.6, 10.2, 'rgba(48,38,56,.2)'); B(-7.5, -5, 14.2, 10, '#8d7a62'); B(-7.3, -4.8, 13.8, 9.6, '#c9ad84'); if (k > 1.6) { g.fillStyle = 'rgba(96,70,44,.35)'; for (let i = 0; i < 17; i++) g.fillRect(-7.3 + i * .82, -4.8, .1, 9.6); }
          for (const s of [-1, 1]) for (let i = 0; i < 4; i++) B(-6.9 + i * 1.5, s * 4.1 - .12, .9, .24, '#4c5a64');
          g.strokeStyle = '#463b52'; g.lineWidth = .16; g.beginPath(); g.arc(0, 0, 2.1, -Math.PI / 2, Math.PI / 2); g.stroke(); g.fillStyle = '#e2b04a'; g.beginPath(); g.arc(0, 0, 2, 0, 7); g.fill(); g.fillStyle = '#c9ad84'; g.beginPath(); g.arc(0, 0, 1.6, 0, 7); g.fill(); g.strokeStyle = '#e2b04a'; g.lineWidth = .22; g.beginPath(); for (let i = 0; i < 3; i++) { const a = i * 1.047; g.moveTo(-1.8 * Math.cos(a), -1.8 * Math.sin(a)); g.lineTo(1.8 * Math.cos(a), 1.8 * Math.sin(a)); } g.stroke(); g.fillStyle = '#4c5a64'; g.beginPath(); g.arc(0, 0, .55, 0, 7); g.fill();
          B(1.3, -3.7, 5.2, 7.6, 'rgba(48,38,56,.25)'); B(.9, -4.1, 5.2, 4.1, '#b9483a'); B(.9, 0, 5.2, 4.1, '#9c3a30'); if (k > 1.6) { g.fillStyle = 'rgba(60,24,22,.28)'; for (let i = 1; i < 6; i++) { g.fillRect(.9, -4.1 + i * .7, 5.2, .08); g.fillRect(.9, i * .7, 5.2, .08); } } B(.9, -.12, 5.2, .24, '#e28a72'); B(.9, -4.1, 5.2, .7, '#f7fafc'); B(.9, 3.6, 5.2, .5, '#eef4f8'); g.restore(); } }
      else if (t === 'skitrack') { if (k < 1.1) continue; for (const o of [-.28, .28]) { g.beginPath(); offset(p, o); stroke('rgba(150,176,206,.55)', Math.max(.5, k * .12)); } }
      else if (t === 'safenet') { if (k < .9) continue; path(p); stroke('#e0793a', Math.max(.8, k * .3)); if (k > 2) along(p, 3, (x, y) => { g.fillStyle = '#5a4a40'; g.beginPath(); g.arc(tx(x), ty(y), k * .2, 0, 7); g.fill(); }); }
      else if (t === 'pipe') { if (k < .4) continue; g.save(); g.translate(k * .6, k * .8); path(p); stroke('rgba(48,38,56,.28)', k * 2, null, 'butt'); g.restore(); path(p); stroke('#56707e', k * 2, null, 'butt'); path(p); stroke('#86a3b0', k * 1.3, null, 'butt'); if (k > 1.5) { path(p); stroke('#56707e', k * 2.2, [k * .4, k * 5], 'butt'); } }
      else if (t === 'cwall') { if (k < .3) continue; g.beginPath(); offset(p, 1.5); stroke('rgba(24,60,70,.26)', k * 2.2, null, 'butt'); path(p); stroke('#8d877a', Math.max(.8, k * 1.5), null, 'round'); path(p); stroke('#c9c2b2', k * .9, null, 'round'); if (k > 2.4) { g.beginPath(); along(p, 1.3, (x, y, dx, dy) => { g.moveTo(tx(x - dy * .5), ty(y + dx * .5)); g.lineTo(tx(x + dy * .5), ty(y - dx * .5)); }); stroke('rgba(70,62,54,.4)', k * .09); } }
      else if (t === 'damcrest') { if (k < .25) continue; path(p); stroke('#8b8576', k * 7.2, null, 'butt'); path(p); stroke('#d5cfc0', k * 6.6, null, 'butt'); path(p); stroke('#f3ecda', k * 4.4, null, 'butt'); if (k > 1.6) for (const o of [-2.9, 2.9]) { g.beginPath(); offset(p, o); stroke('#7d7668', Math.max(.6, k * .22)); g.beginPath(); offset(p, o); stroke('#5a5448', k * .4, [k * .3, k * 2], 'butt'); } }
      else if (t === 'hv') {                                                  // steel towers at the corners of the line, three wires that hang between them
        if (k < .05) continue; const q = []; for (let i = 0; i < p.length; i += 2) { const a = Math.max(0, i - 2), b = Math.min(p.length - 2, i + 2), t0 = Math.atan2(p[b + 1] - p[a + 1], p[b] - p[a]); q.push([p[i], p[i + 1], t0]); }
        if (k < .25) { path(p); stroke('rgba(96,84,110,.6)', 1); continue; }
        if (k > .5) { path(p); g.save(); g.translate(k * 5, k * 6); stroke('rgba(48,38,56,.13)', Math.max(.5, k * .2)); g.restore(); }
        for (const o of [-4.2, 0, 4.2]) { g.beginPath(); q.forEach(([x, y, a], i) => { const u = tx(x - Math.sin(a) * o), v = ty(y + Math.cos(a) * o); i ? g.lineTo(u, v) : g.moveTo(u, v); }); stroke('rgba(70,62,84,.62)', Math.max(.5, k * .1)); }
        for (const [x, y, a] of q) { if (x < X0 - 14 || y < Y0 - 14 || x > X0 + PX / k + 14 || y > Y0 + PX / k + 14) continue; g.save(); g.translate(tx(x), ty(y)); g.rotate(a); g.scale(k, k); g.fillStyle = 'rgba(48,38,56,.2)'; g.fillRect(1.5, -1.6, 4.4, 6); g.strokeStyle = '#6f7a82'; g.lineWidth = .3; g.strokeRect(-2, -2, 4, 4); g.beginPath(); g.moveTo(-2, -2); g.lineTo(2, 2); g.moveTo(2, -2); g.lineTo(-2, 2); g.stroke(); g.fillStyle = '#5d6870'; g.fillRect(-.35, -4.8, .7, 9.6); g.fillRect(-.35, -3, .7, .5); for (const o of [-4.2, 0, 4.2]) { g.fillStyle = '#a4552f'; g.fillRect(-.5, o - .25, 1, .5); } g.restore(); }
      }
      else if (t === 'ug') { if (k < .5) continue; path(p); g.fillStyle = 'rgba(110,96,130,.10)'; g.fill(); path(p); stroke('rgba(110,86,130,.75)', Math.max(.8, k * .3), [k * 1.6, k * 1.1], 'butt'); }
      else if (t === 'scaffold') { if (k < 1) continue; path(p); stroke('rgba(217,179,124,.75)', k * 1.1, null, 'butt'); g.beginPath(); offset(p, .5); stroke('#8d979c', Math.max(.6, k * .12)); g.beginPath(); offset(p, -.5); stroke('#8d979c', Math.max(.6, k * .12)); along(p, 2, (x, y) => { g.fillStyle = '#5f676b'; g.beginPath(); g.arc(tx(x), ty(y), k * .14, 0, 7); g.fill(); }); }
      else if (t === 'upipe' || t === 'seacable') { if (k < .5) continue; path(p, true); stroke(t === 'upipe' ? 'rgba(62,120,150,.5)' : 'rgba(30,60,84,.4)', Math.max(.8, k * .5), [k * 2.4, k * 1.8], 'butt'); }
      else if (t === 'hoard') { if (k < .8) continue; path(p); g.save(); g.translate(k * .4, k * .5); stroke('rgba(48,38,56,.25)', k * .5); g.restore(); path(p); stroke('#e9e4d6', Math.max(1, k * .4), null, 'butt'); path(p); stroke('#3f8a6b', Math.max(1, k * .4), [k * 2, k * 2], 'butt'); }
      else if (t === 'string') { if (k < 1.5) continue; path(p); stroke('#e9e4d6', Math.max(.5, k * .06)); }
      else if (t === 'swale') { if (k < .9) continue; path(p, true); stroke(l.vg || '#a9b377', k * 1.15, null, 'butt'); path(p, true); stroke(l.sn ? '#b9c6d4' : l.vg ? '#b39a6c' : '#7f8f5a', k * .6, null, 'butt'); if (k > 3) { path(p, true); stroke('rgba(110,150,150,.55)', k * .2, null, 'butt'); } if (k > 2.5) for (const e of [0, 1]) { const n = p.length, i = e ? n - 2 : 0, j = e ? n - 4 : 2, a = Math.atan2(p[j + 1] - p[i + 1], p[j] - p[i]); g.save(); g.translate(tx(p[i]), ty(p[i + 1])); g.rotate(a); g.scale(k, k); g.fillStyle = '#b8b0a0'; g.fillRect(-.25, -.85, .5, 1.7); g.fillStyle = '#4a4f4c'; g.fillRect(.02, -.26, .24, .52); g.restore(); } }
      else if (t === 'power') { if (k < .5) continue; for (const o of [-1.1, 0, 1.1]) { g.beginPath(); offset(p, o); stroke('rgba(70,62,76,.6)', Math.max(.4, k * .07)); } along(p, 60, (x, y, dx, dy) => { g.save(); g.translate(tx(x), ty(y)); g.rotate(Math.atan2(dy, dx)); g.fillStyle = 'rgba(48,38,56,.25)'; g.fillRect(k * .4, -k * 1.2, k * .4, k * 4); g.fillStyle = '#7a5a40'; g.fillRect(-k * .18, -k * 1.8, k * .36, k * 3.6); g.beginPath(); g.arc(0, 0, k * .42, 0, 7); g.fill(); g.restore(); }); }
      else if (t === 'moorl') { if (k < 2.4) continue; path(p); stroke('rgba(40,34,28,.3)', k * .1); path(p); stroke('#e6d3a6', Math.max(.6, k * .07)); }
      else if (t === 'skyb') {                                                    // a glazed walk high over the roofs, from tower wall to tower wall
        if (k < .25) continue; const w = 3.1; g.save(); g.translate(k * 4.6, k * 6.4); path(p); stroke('rgba(40,40,70,.2)', k * w, null, 'butt'); g.restore();
        path(p); stroke('#7d7f9c', Math.max(1, k * w), null, 'butt'); path(p); stroke('#e9ecf6', k * (w - .5), null, 'butt'); path(p); stroke('#a9cbe0', k * 1.5, null, 'butt');
        if (k > 1.5) { path(p); stroke('rgba(255,255,255,.75)', k * 1.5, [k * .16, k * 2.6], 'butt'); g.save(); g.translate(-k * .3, 0); path(p); stroke('rgba(255,255,255,.5)', k * .22, null, 'butt'); g.restore(); path(p); stroke('#8a8cab', k * (w + .7), [k * .7, k * 1e4], 'butt'); g.save(); path(p.slice().reverse()); stroke('#8a8cab', k * (w + .7), [k * .7, k * 1e4], 'butt'); g.restore(); }
      }
      else if (t === 'rope' || t === 'bridge') { if (k < .6) continue; const w = t === 'rope' ? 1.3 : 2.6; path(p); stroke('#6b4f35', k * w); path(p); stroke(t === 'rope' ? '#d2ae78' : '#dfe3f0', k * (w - .45), k > 2 ? [k * .55, k * .22] : null, 'butt'); }
    }
  }
  /** the one entry point: draw the square (x0,y0)-(x0+size) into a px-by-px canvas */
  function square(ctx, x0, y0, size, px) {
    g = ctx; PX = px; k = px / size; X0 = x0; Y0 = y0; const x1 = x0 + size, y1 = y0 + size, m = 14; g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
    const pic = im => { const s = im.width / LW, a = Math.max(0, x0), b = Math.max(0, y0), c = Math.min(LW, x1), d = Math.min(LH, y1); if (c > a && d > b) g.drawImage(im, a * s, b * s, (c - a) * s, (d - b) * s, tx(a), ty(b), (c - a) * k, (d - b) * k); };
    g.fillStyle = '#307095'; g.fillRect(0, 0, px, px); pic(seaImg);
    const fr = f => Math.max(f.q[2] * 2.1, f.q[2] + 26), fades = World.fades.filter(f => { const r = fr(f) + 30; return f.b[0] < x1 && f.b[2] > x0 && f.b[1] < y1 && f.b[3] > y0 || f.q[0] - r < x1 && f.q[0] + r > x0 && f.q[1] - r < y1 && f.q[1] + r > y0; });
    const land = World.i_land.query(x0 - 30, y0 - 30, x1 + 30, y1 + 30);
    if (k > 1.5) { g.beginPath(); const S = k > 5 ? 7 : 15; for (let y = Math.floor(y0 / S); y * S < y1; y++) for (let x = Math.floor(x0 / S); x * S < x1; x++) { const h = Ground.hash(x, y, 14); if (h > .3) continue; const a = (x + h) * S, b = (y + Ground.hash(x, y, 15)) * S, l = S * .4; g.moveTo(tx(a), ty(b)); g.quadraticCurveTo(tx(a + l / 2), ty(b - l * .25), tx(a + l), ty(b)); } stroke('rgba(255,255,255,.30)', Math.max(.7, k * .16)); }
    if (land.length) {
      if (k > .08) {
        const foam = () => { g.beginPath(); rings(land, true); stroke('rgba(255,255,255,.28)', Math.max(3, k * 20)); stroke('rgba(255,255,255,.45)', Math.max(1.6, k * 7)); };
        if (!fades.length) foam();
        else {                                   // the surf dies away on both sides of a river mouth
          const main = g; if (!surf) surf = document.createElement('canvas'); surf.width = surf.height = px; g = surf.getContext('2d'); foam(); g.globalCompositeOperation = 'destination-out';
          for (const f of fades) for (const [u, v, w] of [[f.q[0], f.q[1], fr(f)], [f.m[0], f.m[1], f.q[2] + 22]]) { const r = w * k, x = tx(u), y = ty(v), c = g.createRadialGradient(x, y, r * .36, x, y, r); for (let i = 0; i <= 6; i++) { const t = i / 6; c.addColorStop(t, `rgba(0,0,0,${(1 - t * t * (3 - 2 * t)).toFixed(3)})`); } g.fillStyle = c; g.fillRect(x - r, y - r, r * 2, r * 2); }
          g = main; g.drawImage(surf, 0, 0);
        }
      }
      g.save(); g.beginPath(); rings(land, true); g.clip(); pic(landImg); g.drawImage(Ground.relief(x0, y0, size), 0, 0, px, px);
      if (k > .3) {
        const beach = () => { g.beginPath(); rings(land, true); for (let i = 0; i < 13; i++) stroke('rgba(244,228,184,.101)', k * (15 - i * .85)); };
        const cl = (World.cliff || []).filter(c => c.b[0] < x1 + 40 && c.b[2] > x0 - 40 && c.b[1] < y1 + 40 && c.b[3] > y0 - 40), line = c => { g.moveTo(tx(c.p[0]), ty(c.p[1])); for (let i = 2; i < c.p.length; i += 2) g.lineTo(tx(c.p[i]), ty(c.p[i + 1])); };
        const cliffCut = () => { if (!cl.length) return; g.save(); g.globalCompositeOperation = 'destination-out'; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); cl.forEach(line); stroke('#000', k * 36); g.restore(); };
        if (!fades.length && !cl.length) beach();
        else {                                   // the sand thins out where the banks of a stream take over
          const main = g; if (!sandc) sandc = document.createElement('canvas'); sandc.width = sandc.height = px; g = sandc.getContext('2d'); beach(); cliffCut(); g.globalCompositeOperation = 'destination-out';
          for (const f of fades) { const m = f.m, r = Math.hypot(m[2] - m[0], m[3] - m[1]) * k * 1.75, x = tx(m[0] - (m[2] - m[0]) * .8), y = ty(m[1] - (m[3] - m[1]) * .8), c = g.createRadialGradient(x, y, r * .5, x, y, r); for (let i = 0; i <= 6; i++) { const t = i / 6; c.addColorStop(t, `rgba(0,0,0,${(1 - t * t * (3 - 2 * t)).toFixed(3)})`); } g.fillStyle = c; g.fillRect(x - r, y - r, r * 2, r * 2); }
          g = main; g.drawImage(sandc, 0, 0);
        }
        cliffFace(cl, line, x0, y0, x1, y1);
      }
      g.restore();
    }
    if (k > .16) {
      const c = World.i_cont.query(x0, y0, x1, y1), all = k > .8;
      for (const major of [false, true]) { if (!major && !all) continue; g.beginPath(); for (const l of c) if ((l.z % 50 === 0) === major) soft(l.p, false); stroke(major ? 'rgba(110,80,45,.34)' : 'rgba(110,80,45,.20)', major ? 1.2 : .8); }
    }
    Wild.draw(g, k, x0, y0, x1, y1); Canyon.draw(g, k, X0, Y0, x1, y1);
    const wat = World.i_water.query(x0 - 5, y0 - 5, x1 + 5, y1 + 5), ar = World.i_areas.query(x0 - m, y0 - m, x1 + m, y1 + m), lq = World.i_lines.query(x0, y0, x1, y1);
    areas(ar, x1, y1); water(wat, ar, lq, x1, y1, fades, land); areas(ar.filter(a => OVER[a.k] || (a.k === 'tact' || a.k === 'pkwalk') && ar.some(d => d.k === 'deck' && (a.b[0] + a.b[2]) / 2 > d.b[0] && (a.b[0] + a.b[2]) / 2 < d.b[2] && (a.b[1] + a.b[3]) / 2 > d.b[1] && (a.b[1] + a.b[3]) / 2 < d.b[3])), x1, y1, 2); hedges(lq); lines(lq, false); rootlets(lq); falls(World.i_falls.query(x0 - 40, y0 - 40, x1 + 40, y1 + 40));
    BigTree.ground(g, k, x0, y0, x1, y1); if (k > .3) for (const a of ar) if (a.k === 'glowpool') glowpool(a, x1, y1);      // the strands go over the pool high up: the pool stays in sight
    const tr = []; if (k > .05) Ground.trees(x0 - m, y0 - m, x1 + m, y1 + m, tr);
    if (k < .7) for (let i = 0; i < tr.length; i += 5) tinyTree(tr, i);
    const rds = World.i_roads.query(x0 - m, y0 - m, x1 + m, y1 + m); for (const a of ar) if (a.k === 'riprap') riprap(a, x1, y1); for (const a of ar) if (a.k === 'quay') quay(a, x1, y1); roads(rds); areas(ar, x1, y1, true);
    for (const a of ar) if (a.dk) dock(a, x1, y1); piers(ar, x1, y1);
    if (lq.some(l => l.k === 'damcrest')) lines(lq, 2);
    dips(rds); stairs(World.i_lines.query(x0 - 6, y0 - 6, x1 + 6, y1 + 6)); trams(World.i_lines.query(x0 - 6, y0 - 6, x1 + 6, y1 + 6));
    rails(World.i_rails.query(x0 - m, y0 - m, x1 + m, y1 + m)); xboards(World.i_lines.query(x0 - 6, y0 - 6, x1 + 6, y1 + 6)); overpass(rds); Highway.draw(g, k, X0, Y0, x1, y1); navspans(x0, y0, x1, y1); Marks.draw(g, k, X0, Y0, x1, y1, 0);
    if (k > .05) buildings(World.i_blds.query(x0 - 2, y0 - 2, x1 + 2, y1 + 2));
    const ps = k > .45 ? World.i_pts.query(x0 - m, y0 - m, x1 + m, y1 + m) : [];
    for (const p of ps) if (FLAT.test(p.n)) Sprites.object(g, p.n, p.x, p.y, p.a, p.s, k, X0, Y0);
    for (const p of ps) if (!Sprites.isTree(p.n) && !FLAT.test(p.n)) Sprites.object(g, p.n, p.x, p.y, p.a, p.s, k, X0, Y0);
    Marks.draw(g, k, X0, Y0, x1, y1, 1);
    if (k >= .7) {
      const all = []; for (let i = 0; i < tr.length; i += 5) all.push([tr[i + 1], tr[i], tr[i + 2], tr[i + 3], tr[i + 4]]);
      all.sort((a, b) => a[0] - b[0]); for (const t of all) { const s = Sprites.tree(t[2], t[3] * k, t[4]); g.drawImage(s.c, tx(t[1]) - s.h, ty(t[0]) - s.h); }
    }
    for (const p of ps) if (Sprites.isTree(p.n)) Sprites.object(g, p.n, p.x, p.y, p.a, p.s, k, X0, Y0);
    if (k > 2) for (const b of World.i_blds.query(x0 - 2, y0 - 2, x1 + 2, y1 + 2)) if (b.deco) deco(b.deco.filter(d => HIGH.test(d[2])));
    lines(World.i_lines.query(x0, y0, x1, y1), true); Valley.draw(g, k, X0, Y0, x1, y1); mists(ar);
    BigTree.crown(g, k, x0, y0, x1, y1, px);
    if (k > .2) for (const a of World.i_areas.query(x0 - 160, y0 - 160, x1 + 160, y1 + 160)) if (a.k === 'cloud') { const c = cloudPic(a); g.save(); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.drawImage(c.n, tx(c.x), ty(c.y), c.w * k, c.h * k); g.restore(); }
  }
  /** a bank of cloud, painted once and small, so that it runs through all tiles without a seam */
  const cloudPics = new Map();
  function cloudPic(a) {
    const key = a.b.join(); let c = cloudPics.get(key); if (c) return c;
    const bw = a.b[2] - a.b[0], bh = a.b[3] - a.b[1], w = Math.min(bw, bh), m = w * .8 + 26, x = a.b[0] - m, y = a.b[1] - m, W = bw + 2 * m, H = bh + 2 * m, q = Math.min(1.2, 460 / Math.max(W, H)), n = document.createElement('canvas'), far = 6000;
    n.width = Math.ceil(W * q); n.height = Math.ceil(H * q); const o = n.getContext('2d');
    for (const [col, b, dx, dy] of [['rgba(84,94,134,.2)', w * .42, 16, 20], ['rgba(255,255,255,.62)', w * .5, 0, 0]]) {
      o.shadowColor = col; o.shadowBlur = b * q; o.shadowOffsetX = far + dx * q; o.shadowOffsetY = dy * q; o.fillStyle = '#fff'; o.beginPath();
      for (const p of a.ps) for (const r of p.r) { for (let i = 0; i < r.length; i += 2) { const u = (r[i] - x) * q - far, v = (r[i + 1] - y) * q; i ? o.lineTo(u, v) : o.moveTo(u, v); } o.closePath(); }
      o.fill();
    }
    c = { n, x, y, w: n.width / q, h: n.height / q }; cloudPics.set(key, c); return c;
  }
  /** mist that hides what is inside: thick in the middle, torn at the edge, the same at every zoom */
  function mists(ar) {
    for (const a of ar) { if (a.k !== 'mist' || a.b[2] - a.b[0] > 900) continue; const cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2, R = Math.max(a.b[2] - a.b[0], a.b[3] - a.b[1]) / 2, sd = cx | 0; g.save();
      for (let i = 0; i < 46; i++) { const t = i * 2.39996, q = Math.sqrt((i + .5) / 46) * .86, x = cx + (a.b[2] - a.b[0]) / 2 * q * Math.cos(t), y = cy + (a.b[3] - a.b[1]) / 2 * q * Math.sin(t), r = R * (.2 + .2 * Ground.hash(i, sd, 61)) * (1.1 - q * .35), al = q < .5 ? .5 : .34, l = g.createRadialGradient(tx(x), ty(y), 0, tx(x), ty(y), r * k); l.addColorStop(0, `rgba(238,241,247,${al})`); l.addColorStop(.55, `rgba(232,237,245,${al * .62})`); l.addColorStop(1, 'rgba(232,237,245,0)'); g.fillStyle = l; g.fillRect(tx(x - r), ty(y - r), 2 * r * k, 2 * r * k); }
      if (R > 420) { g.lineCap = 'round'; for (let i = 0; i < 260; i++) { const q = Math.sqrt((i + .5) / 260) * 1.04, t = i * 2.39996, x = cx + (a.b[2] - a.b[0]) / 2 * q * Math.cos(t), y = cy + (a.b[3] - a.b[1]) / 2 * q * Math.sin(t), L = 60 + 120 * Ground.hash(i, sd, 62), w = -.42 + .5 * Math.sin(t); g.beginPath(); g.moveTo(tx(x - L), ty(y - L * w)); g.quadraticCurveTo(tx(x), ty(y - L * .3), tx(x + L), ty(y + L * w * .6)); g.lineWidth = Math.max(.6, (3 + 9 * Ground.hash(i, sd, 63)) * k); g.strokeStyle = i % 3 ? 'rgba(255,255,255,.34)' : 'rgba(176,192,216,.26)'; g.stroke(); } }
      g.restore(); }
  }
  const TT = [null, '#6b9552', '#46704d', '#ecafc1', '#3f6d4d', '#529c5d', '#84a159', '#cf9450', '#8cba58', '#b7ca78', '#c96a45', '#b23a30', '#dfb04a'];
  function tinyTree(t, i) { const r = Math.max(.62, t[i + 3] * k), x = tx(t[i]), y = ty(t[i + 1]); if (r > 1.2) { g.fillStyle = 'rgba(40,48,40,.28)'; g.fillRect(x - r * .5, y - r * .4, r * 1.9, r * 1.9); } g.fillStyle = TT[t[i + 2]]; if (r < 1.3) g.fillRect(x - r, y - r, r * 2, r * 2); else { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } }
  return { square, setImages, corner };
})();
