// The ancient tree: shade, roots, hanging trunks and a crown almost three kilometres wide. The crown turns clear as you zoom in.
const BigTree = (() => {
  let T = null, box, roots, limbs, clumps; const H = (i, j) => Ground.hash(i, j, 77), cache = new Map(), layer = document.createElement('canvas');
  const reach = a => { const n = T.out.length / 2, f = ((a / 6.28318) % 1 + 1) % 1 * n, i = Math.floor(f) % n, j = (i + 1) % n, u = f - Math.floor(f), d = q => Math.hypot(T.out[q * 2] - T.x, T.out[q * 2 + 1] - T.y); return d(i) * (1 - u) + d(j) * u; };
  function arm(x, y, a, len, w0, w1, seed, wig) { const p = [], n = Math.ceil(len / 14); for (let i = 0; i <= n; i++) { const t = i / n; p.push([x, y, w0 + (w1 - w0) * Math.pow(t, .6)]); a += (H(seed, i >> 1) - .5) * wig; x += Math.cos(a) * len / n; y += Math.sin(a) * len / n; } return p; }
  function outline(p) { const L = [], R = []; for (let i = 0; i < p.length; i++) { const a = p[Math.max(0, i - 1)], b = p[Math.min(p.length - 1, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / d, ny = (b[0] - a[0]) / d, w = p[i][2] / 2; L.push([p[i][0] + nx * w, p[i][1] + ny * w]); R.push([p[i][0] - nx * w, p[i][1] - ny * w]); } return L.concat(R.reverse()); }
  /** no root ends in a flat cut: near the trunk it runs on into it, farther out it thins out on the root it belongs to */
  function joined(p) {
    const a = p[0], d = Math.hypot(a[0] - T.x, a[1] - T.y), o = []; if (d < 85) return p;
    if (d < 235) { for (let q = 70; q < d - 9; q += 18) o.push([T.x + (a[0] - T.x) * q / d, T.y + (a[1] - T.y) * q / d, a[2]]); return o.concat(p); }
    const b = p[1], l = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, L = a[2] * .9; for (const [t, w] of [[1, .12], [.85, .45], [.6, .72], [.3, .92]]) o.push([a[0] + (a[0] - b[0]) / l * L * t, a[1] + (a[1] - b[1]) / l * L * t, a[2] * w]); return o.concat(p);
  }
  const bb = p => { let b = [1e9, 1e9, -1e9, -1e9]; for (const q of p) { b[0] = Math.min(b[0], q[0]); b[1] = Math.min(b[1], q[1]); b[2] = Math.max(b[2], q[0]); b[3] = Math.max(b[3], q[1]); } return b; };
  function init(bt) {
    if (!bt) return; T = { x: bt.x, y: bt.y, out: bt.out, gaps: bt.gaps, pill: bt.pill }; box = [1e9, 1e9, -1e9, -1e9];
    for (let i = 0; i < T.out.length; i += 2) { box[0] = Math.min(box[0], T.out[i] - 140); box[1] = Math.min(box[1], T.out[i + 1] - 140); box[2] = Math.max(box[2], T.out[i] + 200); box[3] = Math.max(box[3], T.out[i + 1] + 200); }
    roots = []; limbs = [];
    for (let i = 0; i < 15; i++) {
      const a = i / 15 * 6.2832 + H(i, 1) * .25, L = 300 + 330 * H(i, 2), m = arm(T.x + Math.cos(a) * 22, T.y + Math.sin(a) * 22, a, L, 30 - 8 * H(i, 3), 1.2, i + 20, .34); roots.push(m);
      for (let j = 0; j < 4; j++) { const q = m[Math.floor(m.length * (.22 + .16 * j))]; roots.push(arm(q[0], q[1], a + (j % 2 ? .75 : -.75) + (H(i, j + 9) - .5) * .4, 90 + 130 * H(i, j + 5), q[2] * .55, .7, i * 9 + j + 60, .4)); }
    }
    for (let i = 0; i < 17; i++) {
      const a = i / 17 * 6.2832 + H(i, 31) * .2, L = reach(a) * (.72 + .2 * H(i, 32)), m = arm(T.x + Math.cos(a) * 30, T.y + Math.sin(a) * 30, a, L, 34, 3, i + 300, .16); limbs.push(m);
      for (let j = 0; j < 6; j++) { const q = m[Math.floor(m.length * (.24 + .12 * j))]; limbs.push(arm(q[0], q[1], a + (j % 2 ? .7 : -.7) + (H(i, j + 40) - .5) * .3, 190 + 220 * H(i, j + 50), q[2] * .5, 1, i * 9 + j + 400, .22)); }
    }
    if (bt.rt) { T.tu = (bt.tu || []).map(p => ({ p, b: bb(p) })); roots = bt.rt.map(joined).map(p => ({ p, o: outline(p), b: bb(p).map((v, i) => v + (i < 2 ? -30 : 30)) })); limbs = limbs.map(p => ({ p, o: outline(p), b: bb(p) })); } else roots = [...roots.filter((_, i) => i % 5 && !(bt.skip || []).includes(i)), ...roots.filter((_, i) => i % 5 === 0)].map(p => ({ p, o: outline(p), b: bb(p) })); if (!bt.rt) limbs = limbs.map(p => ({ p, o: outline(p), b: bb(p) }));
    clumps = []; const N = 84;                       // the crown is made of boughs, every bough of leaf clumps; inner boughs lie on top
    for (let i = N - 1; i >= 0; i--) {
      const f = Math.sqrt((i + .5) / N), a = i * 2.39996, R = reach(a) * .925 * f, bx = T.x + Math.cos(a) * R, by = T.y + Math.sin(a) * R, br = 128 + 88 * H(i, 61) - 14 * f, n = 46;
      for (let j = n - 1; j >= 0; j--) { const q = Math.sqrt((j + .4) / n), c = j * 2.39996 + i, x = bx + Math.cos(c) * q * br, y = by + Math.sin(c) * q * br; if (T.gaps.some(v => Math.hypot(v[0] - x, v[1] - y) < v[2])) continue; const lit = 1.03 - .10 * f + .24 * (1 - q) - .20 * ((x - bx) + (y - by)) / br * .7 + (H(i, j + 70) - .5) * .09; clumps.push({ x, y, r: 21 + 15 * H(i, j + 170), s: Math.max(0, Math.min(9, Math.round((lit - .72) * 15))), v: j % 4 }); }
    }
  }
  const hits = (b, x0, y0, x1, y1) => b[0] <= x1 && b[2] >= x0 && b[1] <= y1 && b[3] >= y0;
  function sprite(r, s, v) {
    const q = r < 8 ? Math.max(1, Math.round(r)) : Math.min(120, Math.round(r / 4) * 4), key = q * 64 + s * 4 + v; let c = cache.get(key); if (c) return c;
    if (cache.size > 900) cache.clear(); const w = Math.ceil(q * 2.7), n = document.createElement('canvas'); n.width = n.height = w; const g = n.getContext('2d'); g.translate(w / 2, w / 2); const L = .74 + s * .058, col = f => Sprites.shadeHex(['#649a4c', '#6fa34c', '#5d934b', '#7aa950'][v], L * f);
    g.fillStyle = col(.78); g.beginPath(); for (let i = 0; i < 13; i++) { const a = i / 13 * 6.2832, d = q * (.86 + .2 * H(i, v + 90)); g.moveTo(0, 0); g.arc(Math.cos(a) * d * .72, Math.sin(a) * d * .72, q * .34, 0, 7); } g.fill();
    g.fillStyle = col(1); g.beginPath(); g.arc(-q * .08, -q * .1, q * .78, 0, 7); g.fill();
    if (q > 3) for (let i = 0; i < (q > 26 ? 60 : 16); i++) { const a = i * 2.4 + v, d = q * .9 * Math.sqrt(H(i, v + 5)), x = Math.cos(a) * d, y = Math.sin(a) * d; g.fillStyle = col(1.04 - .2 * (x + y) / q + .1 * (H(i, v + 8) - .5)); g.beginPath(); if (q > 26) g.ellipse(x, y, q * .15, q * .085, a * 3, 0, 7); else g.arc(x, y, q * .2, 0, 7); g.fill(); }
    c = { n, w }; cache.set(key, c); return c;
  }
  const clear = k => k <= .34 ? .97 : k < .75 ? .97 - (k - .34) / .41 * .57 : k < 1.2 ? .40 - (k - .75) / .45 * .20 : k < 3 ? .20 - (k - 1.2) / 1.8 * .10 : .10;
  function poly(g, o, k, X, Y, dx, dy) { g.beginPath(); o.forEach((q, i) => i ? g.lineTo((q[0] - X + (dx || 0)) * k, (q[1] - Y + (dy || 0)) * k) : g.moveTo((q[0] - X + (dx || 0)) * k, (q[1] - Y + (dy || 0)) * k)); g.closePath(); }
  function wood(g, list, k, X, Y, x1, y1, sh) {
    const l = list.filter(r => hits(r.b, X - 30, Y - 30, x1 + 30, y1 + 30));
    if (sh) for (const r of l) { poly(g, r.o, k, X, Y, 3, 4); g.fillStyle = 'rgba(35,34,30,.26)'; g.fill(); }
    for (const r of l) { poly(g, r.o, k, X, Y); g.fillStyle = '#8a6a49'; g.fill(); g.strokeStyle = '#5c442f'; g.lineWidth = Math.max(.6, Math.min(2, k * .5)); g.stroke(); }
    if (k > .4) for (const r of l) for (const [o, c, w] of [[-.22, 'rgba(203,166,120,.75)', .16], [.2, 'rgba(70,48,32,.45)', .08], [.02, 'rgba(70,48,32,.35)', .05]]) { g.strokeStyle = c; g.lineCap = 'round'; for (let i = 0; i + 1 < r.p.length; i++) { const a = r.p[i], b = r.p[i + 1], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / d, ny = (b[0] - a[0]) / d; if (a[2] * k < 3) break; g.lineWidth = a[2] * w * k; g.beginPath(); g.moveTo((a[0] + nx * a[2] * o - X) * k, (a[1] + ny * a[2] * o - Y) * k); g.lineTo((b[0] + nx * b[2] * o - X) * k, (b[1] + ny * b[2] * o - Y) * k); g.stroke(); } }
  }
  /** shade and roots, under paths and houses */
  function ground(g, k, X, Y, x1, y1) {
    if (!T || !hits(box, X, Y, x1, y1)) return; const path = (dx, dy) => { g.beginPath(); for (let i = 0; i < T.out.length; i += 2) { const x = (T.out[i] + dx - X) * k, y = (T.out[i + 1] + dy - Y) * k; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.closePath(); };
    g.save(); g.lineJoin = 'round'; if (k < .75) { path(70, 95); g.fillStyle = 'rgba(18,36,44,.34)'; g.fill(); } for (const f of [.99, .975, .96, .945, .93, .915, .9, .885, .87, .855, .84, .825]) { g.beginPath(); for (let i = 0; i < T.out.length; i += 2) g.lineTo((T.x + (T.out[i] - T.x) * f - X) * k, (T.y + (T.out[i + 1] - T.y) * f - Y) * k); g.closePath(); g.fillStyle = 'rgba(24,52,44,.0175)'; g.fill(); }
    if (k > .3) wood(g, roots, k, X, Y, x1, y1, true); g.restore();
  }
  function trunk(g, k0, X0, Y0) {
    const u = T.tu ? 1.85 : 1, k = k0 * u, X = T.x - (T.x - X0) / u, Y = T.y - (T.y - Y0) / u;      // the new trunk is 1.85 times as wide
    const n = 90, ring = (R, amp, dx, dy) => { g.beginPath(); for (let i = 0; i <= n; i++) { const a = i / n * 6.2832, r = R * (1 + amp * (.6 * Math.sin(a * 15 + .8) + .4 * Math.sin(a * 7 + 2) + .3 * Math.sin(a * 31))); g.lineTo((T.x + dx + Math.cos(a) * r - X) * k, (T.y + dy + Math.sin(a) * r - Y) * k); } g.closePath(); };
    ring(56, .06, 6, 8); g.fillStyle = 'rgba(35,34,30,.35)'; g.fill();
    for (const [R, c, amp] of [[54, '#6d5138', .075], [48, '#83623f', .06], [40, '#96734c', .055], [30, '#a88459', .05]]) { ring(R, amp, 0, 0); g.fillStyle = c; g.fill(); }
    if (k > .4) { g.lineCap = 'round'; for (let i = 0; i < 130; i++) { const a = i / 130 * 6.2832, r0 = 27 + 9 * H(i, 501), r1 = 44 + 9 * H(i, 502); g.strokeStyle = i % 3 ? 'rgba(70,48,32,.5)' : 'rgba(214,180,132,.6)'; g.lineWidth = Math.max(.6, k * (.4 + .6 * H(i, 503))); g.beginPath(); g.moveTo((T.x + Math.cos(a) * r0 - X) * k, (T.y + Math.sin(a) * r0 - Y) * k); g.quadraticCurveTo((T.x + Math.cos(a + .06) * (r0 + r1) / 2 - X) * k, (T.y + Math.sin(a + .06) * (r0 + r1) / 2 - Y) * k, (T.x + Math.cos(a) * r1 - X) * k, (T.y + Math.sin(a) * r1 - Y) * k); g.stroke(); }
      for (let i = 0; i < 60; i++) { const a = H(i, 511) * 6.2832, r = 24 + 26 * H(i, 512), q = 1 + 2.6 * H(i, 513); g.fillStyle = ['rgba(112,150,82,.75)', 'rgba(140,172,96,.7)', 'rgba(92,130,78,.75)'][i % 3]; g.beginPath(); g.arc((T.x + Math.cos(a) * r - X) * k, (T.y + Math.sin(a) * r - Y) * k, q * k, 0, 7); g.fill(); }
      for (let i = 0; i < 9; i++) { const R = 26 - i * 2.7; ring(R, .05, 0, 0); g.strokeStyle = 'rgba(84,58,38,.38)'; g.lineWidth = Math.max(.6, k * .35); g.stroke(); }
      if (k > 1.2 && !T.tu) for (let i = 0; i < 64; i++) { const a = i / 64 * 6.2832 * 1.35 + .7, r = 60 - i * .17; g.save(); g.translate((T.x + Math.cos(a) * r - X) * k, (T.y + Math.sin(a) * r - Y) * k); g.rotate(a); g.fillStyle = 'rgba(40,30,24,.3)'; g.fillRect(-1.5 * k, -.4 * k, 4.2 * k, 2.2 * k); g.fillStyle = i % 2 ? '#d2ae78' : '#c6a069'; g.fillRect(-2.1 * k, -1 * k, 4.2 * k, 1.9 * k); g.restore(); } }
  }
  /** trunks and crown, over everything else */
  function crown(g, k, X, Y, x1, y1, px) {
    if (!T || !hits(box, X, Y, x1, y1)) return; g.save(); g.lineJoin = 'round';
    if (k > .5) for (const t of T.tu || []) {                 // the root is whole, the path goes through below it
      if (!hits(t.b, X - 8, Y - 8, x1 + 8, y1 + 8)) continue; const L = () => { g.beginPath(); t.p.forEach((q, i) => i ? g.lineTo((q[0] - X) * k, (q[1] - Y) * k) : g.moveTo((q[0] - X) * k, (q[1] - Y) * k)); };
      g.save(); g.beginPath(); poly(g, outline(t.p.map(q => [q[0], q[1], 7])), k, X, Y); g.clip(); wood(g, roots, k, X, Y, x1, y1, false); g.restore();
      g.save(); g.lineCap = 'butt'; g.setLineDash([2.2 * k, 1.8 * k]); L(); g.lineWidth = Math.max(1, 1.5 * k); g.strokeStyle = 'rgba(240,222,180,.6)'; g.stroke(); g.restore();
      for (const [a, b] of [[t.p[0], t.p[1]], [t.p[t.p.length - 1], t.p[t.p.length - 2]]]) { const d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / d * 2.9, ny = (b[0] - a[0]) / d * 2.9; g.beginPath(); g.moveTo((a[0] + nx - X) * k, (a[1] + ny - Y) * k); g.lineTo((a[0] - nx - X) * k, (a[1] - ny - Y) * k); g.lineCap = 'round'; g.lineWidth = Math.max(1, .9 * k); g.strokeStyle = '#4a3524'; g.stroke(); }
    }
    if (k > .25) {
      // roots that hang from the boughs. Only a few reach the ground; the others end in the air: a small end with a few hair roots, nothing on the ground
      if (k > 1) for (const [x, y, r, on] of T.pill) {
        if (on || x + 8 < X || x - 8 > x1 || y + 8 < Y || y - 8 > y1) continue; const s = x | 0, px = (x - X) * k, py = (y - Y) * k; g.lineCap = 'round';
        for (let i = 0; i < 5; i++) { const a = H(i, s) * 1.2 + i * 1.2566, d = r * (1.3 + .9 * H(i + 9, s)); g.beginPath(); g.moveTo(px, py); g.quadraticCurveTo(px + Math.cos(a) * d * .6 * k, py + Math.sin(a) * d * .6 * k, px + Math.cos(a + .5) * d * k, py + Math.sin(a + .5) * d * k); g.strokeStyle = 'rgba(148,118,80,.75)'; g.lineWidth = Math.max(.5, k * .13); g.stroke(); }
        const c = g.createRadialGradient(px - r * .3 * k, py - r * .3 * k, 0, px, py, r * k); c.addColorStop(0, '#b8956a'); c.addColorStop(.7, '#8a6a48'); c.addColorStop(1, '#6a4f37'); g.fillStyle = c; g.beginPath(); g.ellipse(px, py, r * .9 * k, r * .75 * k, H(3, s) * 3, 0, 7); g.fill(); if (k > 2.5) { g.fillStyle = 'rgba(140,172,96,.8)'; g.beginPath(); g.arc(px + r * .3 * k, py + r * .2 * k, r * .22 * k, 0, 7); g.fill(); }
      }
      // those on the ground hold the boughs up. Each is a bundle of its own stems, with feet, moss and ferns; never a sawn-off disc
      for (const [x, y, r, on] of T.pill) {
        if (on === 0) continue;
        const m = r * 5; if (x + m < X || x - m > x1 || y + m < Y || y - m > y1) continue; const s = x | 0, h = i => H(i, s), at = (a, d) => [(x + Math.cos(a) * d - X) * k, (y + Math.sin(a) * d - Y) * k], dot = (a, d, q, c, o) => { const p = at(a, d); g.fillStyle = c; g.beginPath(); g.ellipse(p[0] + (o || 0) * k, p[1] + (o || 0) * k * 1.2, q * k, q * k * (.82 + .3 * h(9)), a, 0, 7); g.fill(); };
        const N = 5 + Math.floor(h(1) * 5), F = 6 + Math.floor(h(2) * 5), t0 = h(3) * 6.28;
        g.lineCap = g.lineJoin = 'round';                                              // feet: roots that wander off over the ground and thin out
        for (const sh of [1, 0]) for (let i = 0; i < F; i++) {
          let a = t0 + (i + .7 * h(i + 20)) / F * 6.2832, d = r * .6, q = at(a, d), w = r * (.42 + .2 * h(i + 40)); const n = 5 + Math.floor(h(i + 30) * 4), o = sh ? 1.3 * k : 0, c = i % 2 ? '#846545' : '#7a5c3f'; let px = x + Math.cos(a) * d, py = y + Math.sin(a) * d;
          for (let j = 0; j < n; j++) { a += (H(i * 11 + j, s + 3) - .5) * .95; const L = r * (.34 + .1 * h(j + 50)), nx = px + Math.cos(a) * L, ny = py + Math.sin(a) * L; g.beginPath(); g.moveTo((px - X) * k + o, (py - Y) * k + o * 1.2); g.lineTo((nx - X) * k + o, (ny - Y) * k + o * 1.2); g.lineWidth = Math.max(.7, w * (1 - j / n * .8) * k); g.strokeStyle = sh ? 'rgba(35,34,30,.2)' : c; g.stroke(); if (!sh && k > 1.5) { g.lineWidth = Math.max(.5, w * .16 * (1 - j / n) * k); g.strokeStyle = 'rgba(206,170,124,.5)'; g.stroke(); } px = nx; py = ny; }
        }
        dot(0, 0, r * 1.12, 'rgba(35,34,30,.3)', 1.6); dot(0, 0, r * 1.1, '#6a4f37');
        for (let i = 0; i < N; i++) { const a = t0 + i / N * 6.2832 + h(i + 60) * .5, d = r * (.5 + .2 * h(i + 70)), q = r * (.36 + .2 * h(i + 80)); dot(a, d, q, '#5a432f', .35); dot(a, d, q * .92, ['#94724c', '#8a6a48', '#a07c54'][i % 3]); if (k > 1.2) { const p = at(a, d); g.strokeStyle = 'rgba(206,170,124,.7)'; g.lineWidth = Math.max(.6, k * .22); g.beginPath(); g.arc(p[0], p[1], q * .62 * k, 3.3, 5); g.stroke(); g.strokeStyle = 'rgba(66,46,32,.55)'; g.beginPath(); g.arc(p[0], p[1], q * .7 * k, .3, 1.9); g.stroke(); } }
        dot(t0, r * .1, r * .42, '#a98459'); if (k > .8) for (let i = 0; i < 9 + h(4) * 8; i++) dot(h(i + 100) * 6.28, r * (.3 + 1.2 * h(i + 120)), r * (.08 + .13 * h(i + 140)), ['rgba(112,150,82,.85)', 'rgba(140,172,96,.8)', 'rgba(84,124,72,.85)'][i % 3]);
        if (k > 1.5 && h(5) > .45) { const a = h(6) * 6.28, p = at(a, r * 1.5); g.strokeStyle = '#7fae5c'; g.lineWidth = .35 * k; for (let i = 0; i < 9; i++) { const b = i / 9 * 6.28 + h(7); g.beginPath(); g.moveTo(p[0], p[1]); g.quadraticCurveTo(p[0] + Math.cos(b) * k * 1.4, p[1] + Math.sin(b) * k * 1.4, p[0] + Math.cos(b + .3) * k * 2.2, p[1] + Math.sin(b + .3) * k * 2.2); g.stroke(); } }
      }
      if (T.x + 130 > X && T.x - 130 < x1 && T.y + 130 > Y && T.y - 130 < y1) trunk(g, k, X, Y);
    }
    const A = clear(k); layer.width = layer.height = px; const c = layer.getContext('2d'); c.beginPath(); for (let i = 0; i < T.out.length; i += 2) c.lineTo((T.x + (T.out[i] - T.x) * .9 - X) * k, (T.y + (T.out[i + 1] - T.y) * .9 - Y) * k); c.closePath(); if (k < .75) { c.fillStyle = '#2f5b3c'; c.fill(); }
    wood(c, limbs, k, X, Y, x1, y1, false);
    for (const q of clumps) { if (q.x + 48 < X || q.x - 48 > x1 || q.y + 48 < Y || q.y - 48 > y1) continue; const r = q.r * 1.12 * k, s = sprite(r, q.s, q.v), w = r * 2.7; c.drawImage(s.n, (q.x - X) * k - w / 2, (q.y - Y) * k - w / 2, w, w); }
    if (k > .3) { c.globalCompositeOperation = 'destination-out'; const f = Math.min(1, (k - .3) / .5), R = 95, gr = c.createRadialGradient((T.x - X) * k, (T.y - Y) * k, 0, (T.x - X) * k, (T.y - Y) * k, R * k); gr.addColorStop(0, `rgba(0,0,0,${f})`); gr.addColorStop(.6, `rgba(0,0,0,${f * .9})`); gr.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = gr; c.fillRect((T.x - R - X) * k, (T.y - R - Y) * k, R * 2 * k, R * 2 * k); }
    g.globalAlpha = A; g.drawImage(layer, 0, 0); g.restore();
  }
  return { init, ground, crown };
})();
