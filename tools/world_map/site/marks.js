// Buildings that a street passes through or under: the gates of the old town and the petrol stations. Drawn in metres, seen straight from above.
// Pass 0 lies on the ground (lanes, islands, painted arrows), pass 1 is everything with a roof.
const Marks = (() => {
  let M = [], g, k; const H = (a, b) => Ground.hash(a, b, 131), T = Math.PI * 2;
  const init = d => { M = (d || []).map(m => ({ ...m, c: Math.cos(m.a), s: Math.sin(m.a) })); };
  const tone = (h, f) => Sprites.shadeHex(h, f);
  const box = (x, y, w, d, c, r = 0) => { g.fillStyle = c; g.beginPath(); r ? g.roundRect(x - w / 2, y - d / 2, w, d, r) : g.rect(x - w / 2, y - d / 2, w, d); g.fill(); };
  const disc = (x, y, r, c) => { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); };
  const line = (p, c, w, dash) => { g.strokeStyle = c; g.lineWidth = w; g.setLineDash(dash || []); g.beginPath(); for (let i = 0; i < p.length; i += 2) i ? g.lineTo(p[i], p[i + 1]) : g.moveTo(p[i], p[i + 1]); g.stroke(); g.setLineDash([]); };
  const face = (p, c) => { g.fillStyle = c; g.beginPath(); for (let i = 0; i < p.length; i += 2) i ? g.lineTo(p[i], p[i + 1]) : g.moveTo(p[i], p[i + 1]); g.closePath(); g.fill(); };
  let O;                                                  // the frame of the mark in work: light comes from the upper left of the map
  const wx = (x, y) => [x * O.c - y * O.f * O.s, x * O.s + y * O.f * O.c], lit = (nx, ny) => { const n = wx(nx, ny); return 1 + .17 * (n[0] * -.67 + n[1] * -.74); };
  const sh = h => { const x = h * .8, y = h * .95; return [x * O.c + y * O.s, (-x * O.s + y * O.c) * O.f]; };
  const hip = (x, y, w, d, c, eave = .5, tiles = 1) => {            // four slopes, or two when eave is 0
    const lx = w >= d, W = lx ? w : d, D = lx ? d : w, e = eave ? Math.min(W / 2 - .2, D * eave) : 0, P = (u, v) => lx ? [x + u, y + v] : [x + v, y + u], q = (...a) => a.flatMap(z => P(z[0], z[1])), n = (u, v) => lx ? lit(u, v) : lit(v, u);
    face(q([-W / 2, -D / 2], [W / 2, -D / 2], [W / 2 - e, 0], [-W / 2 + e, 0]), tone(c, n(0, -1))); face(q([-W / 2, D / 2], [W / 2, D / 2], [W / 2 - e, 0], [-W / 2 + e, 0]), tone(c, n(0, 1)));
    if (e) { face(q([-W / 2, -D / 2], [-W / 2, D / 2], [-W / 2 + e, 0]), tone(c, n(-1, 0))); face(q([W / 2, -D / 2], [W / 2, D / 2], [W / 2 - e, 0]), tone(c, n(1, 0))); }
    if (k > 3 && tiles) for (let v = .7; v < D / 2; v += .7) { const m = e * (1 - v / (D / 2)); for (const s of [-1, 1]) line(q([-W / 2 + m, v * s], [W / 2 - m, v * s]), 'rgba(40,30,30,.2)', .07); }
    line(q([-W / 2 + e, 0], [W / 2 - e, 0]), tone(c, 1.28), .22); if (e) for (const a of [-1, 1]) for (const b of [-1, 1]) line(q([a * W / 2, b * D / 2], [a * (W / 2 - e), 0]), tone(c, 1.18), .16);
    g.strokeStyle = 'rgba(40,30,34,.65)'; g.lineWidth = .14; g.strokeRect(x - w / 2, y - d / 2, w, d);
  };
  const cone = (x, y, r, c, n = 12) => { for (let i = 0; i < n; i++) { const a = i / n * T, b = (i + 1) / n * T, m = (a + b) / 2; face([x, y, x + Math.cos(a) * r, y + Math.sin(a) * r, x + Math.cos(b) * r, y + Math.sin(b) * r], tone(c, lit(Math.cos(m), Math.sin(m)))); } g.strokeStyle = 'rgba(40,30,34,.6)'; g.lineWidth = .14; g.beginPath(); for (let i = 0; i <= n; i++) g.lineTo(x + Math.cos(i / n * T) * r, y + Math.sin(i / n * T) * r); g.stroke(); disc(x, y, .3, '#e6c36a'); };
  const ST = '#c1b8a5', DK = '#6b5f50', MER = '#d9d1be';
  const flags = (x0, y0, x1, y1) => { if (k < 3) return; for (let y = y0, j = 0; y < y1; y += 1.1, j++) for (let x = x0 - (j % 2) * .8, i = 0; x < x1; x += 1.6, i++) { const a = Math.max(x0, x) + .05, b = Math.min(x1, x + 1.6) - .05; if (b > a) { g.fillStyle = H(i + j * 31, 7) > .5 ? 'rgba(255,250,235,.16)' : 'rgba(80,66,50,.1)'; g.fillRect(a, y + .05, b - a, Math.min(1, y1 - y - .05)); } } };
  const teeth = (x0, y0, x1, y1) => { const L = Math.hypot(x1 - x0, y1 - y0), n = Math.max(2, Math.round((L + .7) / 1.9)), ux = (x1 - x0) / L, uy = (y1 - y0) / L; for (let i = 0; i < n; i++) { const t = (i + .5) / n * L; g.save(); g.translate(x0 + ux * t, y0 + uy * t); g.rotate(Math.atan2(uy, ux)); box(.12, .16, 1.15, .75, 'rgba(48,38,56,.3)'); box(0, 0, 1.15, .72, MER); g.restore(); } };
  function tower(x, y, r, st, col) {                         // round, square or eight-sided, a walk behind the battlements, a roof in the middle
    const n = st === 'q' ? 4 : st === 'o' ? 8 : 28, R = st === 'q' ? r * 1.3 : r, a0 = st === 'q' ? T / 8 : st === 'o' ? T / 16 : 0, P = q => { const o = []; for (let i = 0; i < n; i++) o.push(x + Math.cos(a0 + i / n * T) * q, y + Math.sin(a0 + i / n * T) * q); return o; };
    face(P(R + .3), DK); face(P(R), ST); const m = st === 'r' ? 14 : st === 'o' ? 16 : 16, Q = P(R - .45);
    for (let i = 0; i < m; i++) { let px, py, a; if (st === 'r') { a = i / m * T; px = x + Math.cos(a) * (R - .5); py = y + Math.sin(a) * (R - .5); a += T / 4; } else { const s = Math.floor(i / m * n), f = i / m * n - s + .5 / (m / n), b = (s + 1) % n; px = Q[s * 2] + (Q[b * 2] - Q[s * 2]) * f; py = Q[s * 2 + 1] + (Q[b * 2 + 1] - Q[s * 2 + 1]) * f; a = Math.atan2(Q[b * 2 + 1] - Q[s * 2 + 1], Q[b * 2] - Q[s * 2]); } g.save(); g.translate(px, py); g.rotate(a); box(0, 0, 1, .7, MER); g.restore(); }
    disc(x + sh(1)[0], y + sh(1)[1], r * .68, 'rgba(48,38,56,.28)'); st === 'q' ? hip(x, y, r * 1.3, r * 1.3, col, .5) : cone(x, y, r * .7, col, st === 'o' ? 8 : 16);
  }
  function gate(m) {
    const big = m.big, hw = m.hw, x1 = hw + (big ? 2 : 1.6), y0 = big ? -3.7 : -3, y1 = big ? 5.4 : 3.6, st = m.st, tx = hw + (big ? 4.4 : 2.4), ty = big ? 3.4 : 3, r = big ? 4.3 : 2.9, rf = m.col || '#5f7488', s = sh(big ? 4.4 : 3);
    // the arch throws its shade on the street at both mouths
    for (const [y, e] of [[y0, -1], [y1, 1]]) for (let i = 0; i < 5; i++) { g.fillStyle = `rgba(40,32,44,${.3 - i * .055})`; g.fillRect(-hw, Math.min(y, y + e * (.5 + i * .5)), hw * 2, .5 + i * .5); }
    g.fillStyle = 'rgba(48,38,56,.26)'; g.beginPath(); g.rect(-x1 + s[0], y0 + s[1], x1 * 2, y1 - y0); for (const e of [-1, 1]) { g.moveTo(e * tx + s[0] + r, ty + s[1]); g.arc(e * tx + s[0], ty + s[1], r, 0, T); } g.fill();
    box(0, (y0 + y1) / 2, x1 * 2 + .5, y1 - y0 + .5, DK); box(0, (y0 + y1) / 2, x1 * 2, y1 - y0, ST); flags(-x1, y0, x1, y1);
    // between road and footway stand the piers of the arches; the oak leaves are folded back against them
    for (const e of [-1, 1]) { for (const y of [y0 - .45, y1 + .45]) box(e * m.rw, y, .9, 1.1, tone(ST, .86)); g.fillStyle = '#7a5330'; g.fillRect(e * m.rw - .16, y0 - (big ? 4.4 : 2.6), .32, big ? 3.5 : 2); if (k > 4) for (let i = 0; i < 3; i++) box(e * m.rw, y0 - 1.5 - i * (big ? 1.1 : .55), .5, .14, '#3f3a38'); }
    teeth(-x1 + .3, y1 - .45, x1 - .3, y1 - .45); teeth(-x1 + .3, y0 + .45, x1 - .3, y0 + .45);
    const rw = big ? hw * 1.5 : hw * 1.7, rd = big ? 5 : 3.6, cy = (y0 + y1) / 2, q = sh(1.2); box(q[0], cy + q[1], rw, rd, 'rgba(48,38,56,.3)');
    if (st === 'q') { hip(0, cy, rw, rd, rf, 0); for (const e of [-1, 1]) { const w = rw / 2; for (let i = 0; i < 4; i++) box(e * (w - .1), cy + (i - 1.5) * rd / 4, .7, rd / 4.4 * (1 - Math.abs(i - 1.5) * .16), MER); } }     // stepped gables
    else hip(0, cy, rw, rd, rf, .5);
    if (big) { for (const e of [-1, 1]) for (const d of [-1, 1]) { box(e * rw * .22, cy + d * rd * .27, 1.3, 1, tone(rf, 1.16)); box(e * rw * .22, cy + d * rd * .4, .9, .28, '#f6e3a4'); } }
    for (const e of [-1, 1]) tower(e * tx, ty, r, st, rf);
    if (big && k > 2) for (const e of [-1, 1]) { box(e * (x1 - 1.1), y0 + 1.7, 1.2, 1.2, '#5d5347'); for (let i = 0; i < 4; i++) box(e * (x1 - 1.1) , y0 + 1.25 + i * .3, 1.1, .16, '#8d816e'); }        // stairs down inside the wall
    line([0, cy, 0, cy - 0.01], '#5a4a3c', .3); const u = [cy]; face([0, u[0], 2.2, u[0] - .5, 1.7, u[0] + .1, 2.2, u[0] + .6, 0, u[0] + .35], m.flag || '#b5483c');
  }
  // ---- petrol stations
  const arrow = (x, y, a, s = 1) => { g.save(); g.translate(x, y); g.rotate(a); g.scale(s, s); face([-1.7, -.17, .3, -.17, .3, -.62, 1.7, 0, .3, .62, .3, .17, -1.7, .17], 'rgba(255,252,240,.92)'); g.restore(); };
  function word(t, x, y, size) { if (k * size < 7) return; const w = [x, y]; g.save(); g.translate(...w); g.scale(1, O.f); g.rotate(O.a > 1.6 || O.a < -1.6 ? Math.PI : 0); g.fillStyle = 'rgba(255,252,240,.92)'; g.font = `700 ${size}px sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, 0, 0); g.restore(); }
  function pumpIsland(I) {                                   // a raised kerb, the pumps, bollards at both ends, a bin and a bucket for the windows
    g.save(); g.translate(I.x, I.y); g.rotate(I.a || 0); const L = I.l;
    for (const e of [-1, 1]) { g.strokeStyle = 'rgba(255,252,240,.85)'; g.lineWidth = .14; const n = I.n, w = L / n; for (let i = 0; i < n; i++) g.strokeRect(-L / 2 + i * w + .35, e > 0 ? .95 : -4.05, w - .7, 3.1); }
    box(0, 0, L + 1.6, 1.7, '#8f897c', .85); box(0, 0, L + 1.3, 1.4, '#ece5d3', .7); for (const e of [-1, 1]) { box(e * (L / 2 + .2), 0, .5, 1.3, '#e8b53c', .2); disc(e * (L / 2 - .5), 0, .24, '#e8b53c'); disc(e * (L / 2 - .5), 0, .12, '#5a4a3c'); }
    for (let i = 0; i < I.n; i++) { const x = -L / 2 + (i + .5) * L / I.n; box(x + .12, .14, 1.5, .95, 'rgba(40,34,44,.3)'); box(x, 0, 1.4, .85, I.c || '#c0453a', .12); box(x, 0, 1, .36, '#eaf4f5'); for (const e of [-1, 1]) { box(x + .42, e * .5, .3, .24, '#33302f'); if (k > 5) { g.strokeStyle = '#33302f'; g.lineWidth = .09; g.beginPath(); g.moveTo(x + .4, e * .5); g.quadraticCurveTo(x + 1.3, e * 1.3, x - .25, e * 1.12); g.stroke(); } } if (i < I.n - 1) { box(x + L / I.n / 2 - .3, 0, .5, .5, '#6c7a70', .1); box(x + L / I.n / 2 + .4, 0, .38, .38, '#6fa3b8', .1); } }
    g.restore();
  }
  function fuel0(m) {
    for (const w of m.walk || []) { box(...w, '#d9cfba', .3); if (k > 3) { g.strokeStyle = 'rgba(120,104,78,.35)'; g.lineWidth = .06; g.beginPath(); for (let x = w[0] - w[2] / 2 + 1; x < w[0] + w[2] / 2; x++) { g.moveTo(x, w[1] - w[3] / 2); g.lineTo(x, w[1] + w[3] / 2); } g.stroke(); } }
    for (const b of m.bays || []) { g.save(); g.translate(b.x, b.y); g.rotate(b.a || 0); const W = 3.4; for (let i = 0; i <= b.n; i++) line([i * W - b.n * W / 2, 0, i * W - b.n * W / 2, 5.6], 'rgba(255,252,240,.9)', .14); line([-b.n * W / 2, 5.6, b.n * W / 2, 5.6], 'rgba(255,252,240,.9)', .14); if (b.ev) for (let i = 0; i < b.n; i++) { box(i * W - b.n * W / 2 + W / 2, 2.8, W - .3, 5.3, 'rgba(96,160,110,.38)'); box(i * W - b.n * W / 2 + W / 2, 6.1, .7, .5, '#4f9a6a', .1); } g.restore(); }
    for (const f of m.fill || []) { const [x, y, w, d] = f; g.save(); g.beginPath(); g.rect(x - w / 2, y - d / 2, w, d); g.strokeStyle = '#e8b53c'; g.lineWidth = .2; g.stroke(); g.clip(); for (let u = -w - d; u < w + d; u += 1.5) line([x + u, y - d, x + u + 2 * d, y + d], 'rgba(232,181,60,.6)', .2); g.restore(); for (let i = 0; i < 4; i++) { const lx = x - w / 2 + w * (i + .5) / 4; disc(lx, y, .58, '#6f6a62'); disc(lx, y, .44, ['#c0453a', '#4f9a6a', '#4b7fa8', '#d9a33c'][i]); disc(lx, y, .14, '#33302f'); } }
    for (const i of m.isl) pumpIsland(i);
    for (const a of m.arr || []) arrow(...a);
    if (k > 1.5) for (const l of m.stop || []) line(l, 'rgba(255,252,240,.95)', .35, [.8, .5]);
    for (const t of m.txt || []) word(...t, 1.9);
  }
  function roof(c) {
    const { x, y, w, d, t, col } = c, s = sh(4.6), see = k > 4.2 ? .58 : k > 2.6 ? .8 : 1;       // close up the roof turns to glass, so that the pumps below can be seen
    g.save(); g.translate(x, y); g.rotate(c.a || 0); if (t === 'round') { disc(s[0], s[1], w / 2, 'rgba(48,38,56,.24)'); g.globalAlpha = see; disc(0, 0, w / 2, tone(col, .72)); disc(0, 0, w / 2 - .35, '#f7f0df'); disc(0, 0, w / 2 - 1.1, col); for (let i = 0; i < 12; i++) line([0, 0, Math.cos(i / 12 * T) * (w / 2 - 1.1), Math.sin(i / 12 * T) * (w / 2 - 1.1)], 'rgba(255,255,255,.35)', .1); disc(0, 0, .9, '#f7f0df'); g.restore(); return; }
    box(s[0], s[1], w, d, 'rgba(48,38,56,.24)', .4); g.globalAlpha = see;
    if (t === 'tile') { hip(0, 0, w, d, col, .5); for (const e of [-1, 1]) box(e * (w / 2 - d / 2), 0, .7, .7, tone(col, 1.3)); }
    else if (t === 'gable') { hip(0, 0, w, d, col, 0); if (c.snow) { face([-w / 2, -d / 2, w / 2, -d / 2, w / 2, -d / 2 + 1, -w / 2, -d / 2 + 1.3], '#fbfdff'); face([-w / 2, d / 2, w / 2, d / 2, w / 2, d / 2 - 1.4, -w / 2, d / 2 - 1], '#eef4fa'); } }
    else if (t === 'sail') { const n = Math.round(w / 2.2); for (let i = 0; i < n; i++) { const a = -w / 2 + i * w / n; g.fillStyle = i % 2 ? '#fbf5e6' : col; g.beginPath(); g.moveTo(a, -d / 2); g.lineTo(a + w / n, -d / 2); g.lineTo(a + w / n, d / 2); g.quadraticCurveTo(a + w / n / 2, d / 2 + .9, a, d / 2); g.fill(); } g.fillStyle = 'rgba(255,255,255,.2)'; g.fillRect(-w / 2, -d / 2, w, d * .45); }
    else { box(0, 0, w, d, tone(col, .78), .5); box(0, 0, w - .6, d - .6, col, .4); box(0, 0, w - 1.6, d - 1.6, '#f3ecdc', .25); if (k > 1.6) for (let u = -w / 2 + 3; u < w / 2 - 1; u += 3) line([u, -d / 2 + .8, u, d / 2 - .8], 'rgba(90,80,70,.25)', .09);
      if (t === 'solar') for (let u = -w / 2 + 1.9; u + 1.7 < w / 2 - .8; u += 2.1) for (let v = -d / 2 + 1.5; v + 1.2 < d / 2 - .8; v += 1.6) { g.fillStyle = '#35507e'; g.fillRect(u, v, 1.8, 1.3); line([u + .9, v, u + .9, v + 1.3], 'rgba(170,200,230,.6)', .06); line([u, v + .65, u + 1.8, v + .65], 'rgba(170,200,230,.6)', .06); }
      else for (let u = -w / 4; u <= w / 4 + .1; u += w / 2) box(u, 0, w / 5, d * .22, '#cfe3e6', .2); }
    if (see < 1) { g.globalAlpha = 1; g.strokeStyle = 'rgba(70,56,50,.7)'; g.lineWidth = .16; g.strokeRect(-w / 2, -d / 2, w, d); }
    g.restore();
  }
  // ---- what stood here before the town: one kind of pale green stone, laid without mortar, every plan drawn from a leaf
  const AS = '#c6cebd', AD = '#5f6b5b', AI = '#86b3a4', MO = 'rgba(112,146,84,.55)';
  const leafW = (u, L, W) => { const t = Math.min(1, Math.max(0, (u + L / 2) / L)); return W / 2 * Math.pow(Math.sin(Math.PI * Math.pow(t, .82)), .8); };   // half width along the midrib: broad near the stem, pointed at the tip
  const leafPath = (L, W, n = 48) => { g.beginPath(); for (let i = 0; i <= n; i++) { const u = -L / 2 + L * i / n; g.lineTo(u, -leafW(u, L, W)); } for (let i = n; i >= 0; i--) { const u = -L / 2 + L * i / n; g.lineTo(u, leafW(u, L, W)); } g.closePath(); };
  const stone = (x, y, w, d, a, h, i) => {                // one big block, with its shadow
    const q = sh(h); g.save(); g.translate(x + q[0] * .5, y + q[1] * .5); g.rotate(a); box(0, 0, w, d, 'rgba(38,46,42,.28)', .3); g.restore(); g.save(); g.translate(x, y); g.rotate(a);
    const c = tone(AS, .9 + H(i, 3) * .2); box(0, 0, w, d, AD, .35); box(0, 0, w - .24, d - .24, c, .3); g.fillStyle = 'rgba(255,255,248,.28)'; g.fillRect(-w / 2 + .2, -d / 2 + .16, w - .4, d * .2);
    if (H(i, 9) > .45) { g.fillStyle = MO; g.beginPath(); g.ellipse((H(i, 4) - .5) * w * .6, (H(i, 5) - .5) * d * .6, w * .2, d * .28, 0, 0, 7); g.fill(); } g.restore(); };
  const pillar = (x, y, r, h, i) => {                     // a column that still stands: the shadow tells its height, a leaf is cut into the top
    const q = sh(h); g.strokeStyle = 'rgba(38,46,42,.26)'; g.lineWidth = r * 1.8; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, y); g.lineTo(x + q[0], y + q[1]); g.stroke(); g.lineCap = 'butt';
    disc(x, y, r * 1.28, AD); disc(x, y, r * 1.2, tone(AS, .86)); disc(x, y, r, AD); disc(x, y, r - .12, tone(AS, 1.08)); if (k > 3) { g.save(); g.translate(x, y); g.rotate(i * 1.7); g.scale(r / 6, r / 6); leafPath(9, 6); g.fillStyle = AI; g.fill(); line([-4.5, 0, 4.5, 0], AD, .5); g.restore(); } };
  const base = (x, y, r, i) => { disc(x, y, r * 1.25, 'rgba(70,82,68,.6)'); disc(x, y, r * 1.12, tone(AS, .84 + H(i, 6) * .16)); disc(x, y, r * .72, tone(AS, .72)); if (H(i, 8) > .5) disc(x + .2, y, r * .5, MO); };
  const slabs = (L, W, seed, miss) => {                   // the floor: long stones along the midrib, side stones that run like veins; where one is gone, grass
    g.save(); leafPath(L, W); g.fillStyle = 'rgba(94,108,84,.62)'; g.fill(); g.clip();
    for (const f of [-1, 1]) for (let i = 0; i < L / 2.2 + 8; i++) for (let j = 0; j < W / 5; j++) {
      const h = H(i * 13 + j * 7 + (f > 0 ? 400 : 0) + seed, 2); if (h < miss) continue; const u = -L / 2 - 6 + i * 2.2, v0 = 1.6 + j * 2.7, v1 = v0 + 2.55, k0 = u + v0 * .75, k1 = u + v1 * .75;
      face([k0 + .07, v0 * f, k0 + 2.1, v0 * f, k1 + 2.1, v1 * f, k1 + .07, v1 * f], tone(AS, .86 + h * .2)); }
    for (let i = 0; i < L / 3.4; i++) { const h = H(i + seed, 5); if (h < miss * .6) continue; box(-L / 2 + 1.7 + i * 3.4, 0, 3.25, 2.9, tone(AS, 1 + h * .13), .15); }
    if (k > 1.4) { g.globalAlpha = .8; line([-L / 2, 0, L / 2 - 1, 0], AI, .34); for (let i = 1; i < L / 5; i++) for (const f of [-1, 1]) { if (H(i * 3 + f + seed, 12) < .2) continue; const u = -L / 2 + i * 5; line([u, 0, u + 4, 5.3 * f, u + 9.4, 12.5 * f], AI, .22); } g.globalAlpha = 1; }
    if (k > 4) for (let i = 0; i < L * 1.2; i++) { const u = (H(i, 21 + seed) - .5) * L, v = (H(i, 22 + seed) - .5) * W; g.fillStyle = i % 3 ? MO : 'rgba(232,226,170,.7)'; g.beginPath(); g.arc(u, v, i % 3 ? .34 : .12, 0, 7); g.fill(); }
    g.restore(); };
  const wall = (L, W, gone, w, h, seed) => {              // what is left of the walls, stone by stone; gone(u, side) tells the gaps
    const at = (u, f) => [u, leafW(u, L, W) * f]; let n = seed;
    for (const f of [-1, 1]) { let u = -L / 2 + .8; while (u < L / 2 - .8) { const p = at(u, f), l = 1.7 + H(n++, 1) * 1.1; let e = u, q = p; while (e < L / 2 - .3 && Math.hypot(q[0] - p[0], q[1] - p[1]) < l) { e += .15; q = at(e, f); }
      if (!gone((u + e) / 2, f)) stone((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, l - .06, w + H(n, 2) * .3, Math.atan2(q[1] - p[1], q[0] - p[0]), h * (.5 + H(n, 7) * .6), n); u = e; } } };
  function hall(m, pass) {
    const L = 50, W = 31; if (!pass) { slabs(L, W, 3, .2); if (k > 1) { for (const r of [5.2, 4.1]) { g.strokeStyle = r > 5 ? 'rgba(95,107,91,.7)' : AI; g.lineWidth = r > 5 ? .35 : .24; g.beginPath(); g.arc(-7, 0, r, 0, 7); g.stroke(); } for (let i = 0; i < 24; i++) { const a = i / 24 * T; line([-7 + Math.cos(a) * 4.3, Math.sin(a) * 4.3, -7 + Math.cos(a) * 5, Math.sin(a) * 5], i % 3 ? 'rgba(95,107,91,.6)' : AI, .16); } } return; }
    wall(L, W, (u, f) => u < -L / 2 + 3.2 && u > -L / 2 - 1 || f > 0 && u > -1 && u < 9 || f < 0 && u > -15 && u < -10 || f < 0 && u > 12 && u < 16, 2.1, 2.6, 10);
    for (let i = 0; i < 14; i++) { const a = i / 14 * T + .22; if (i === 4 || i === 9) continue; stone(-7 + Math.cos(a) * 7.4, Math.sin(a) * 7.4, 1.5, 2.1, a, .9, 60 + i); }       // twelve seats round the middle, each cut for somebody of another size
    disc(-7, 0, 1.5, AD); disc(-7, 0, 1.36, tone(AS, 1.1)); disc(-7, 0, .7, AI);
    const up = { '1-1': 9, '2-1': 9.5, '41': 8, '5-1': 10, '51': 10 }; for (let i = 0; i < 7; i++) for (const f of [-1, 1]) { const u = -19 + i * 6, v = Math.min(leafW(u, L, W) - 3.2, 10.6) * f; if (Math.abs(v) < 2.6) continue; up['' + i + f] ? pillar(u, v, 1.05, up['' + i + f], i) : base(u, v, 1.05, i * 2 + f); }
    for (const [x, y, a] of [[3.5, 18.6, .5], [6, 19.7, .42], [8.6, 20.6, .3], [11.4, 21.1, .1]]) { stone(x, y, 2.3, 1.9, a, 1.4, 90 + x * 3 | 0); line([x - .6 * Math.cos(a), y - .8, x - .6 * Math.cos(a), y + .8], 'rgba(95,107,91,.5)', .12); }      // the column that fell outwards
    const q = sh(9); g.save(); g.translate(q[0], q[1]); g.globalAlpha = .28; vault('rgba(38,46,42,1)'); g.restore(); vault();                     // the tip of the hall is still roofed
  }
  function vault(only) {
    const L = 50, W = 31, u0 = 12.5; g.save(); g.beginPath(); g.rect(u0, -20, 20, 40); g.clip(); leafPath(L + 1.6, W + 3.4); g.fillStyle = only || AD; g.fill(); if (!only) { leafPath(L + 1, W + 2.8); g.fillStyle = tone(AS, 1.02); g.fill(); g.save(); leafPath(L + 1, W + 2.8); g.clip(); g.fillStyle = 'rgba(60,72,66,.2)'; g.fillRect(u0, O.f > 0 ? 0 : -20, 20, 20);
      for (let i = 0; i < 7; i++) for (const f of [-1, 1]) { const u = u0 - 7 + i * 3; line([u, 0, u + 3.2, 5 * f, u + 8.4, 12 * f], tone(AS, 1.18), .5); line([u + .35, 0, u + 3.55, 5 * f, u + 8.75, 12 * f], 'rgba(84,98,84,.55)', .16); } for (let i = 0; i < 16; i++) { g.fillStyle = MO; g.beginPath(); g.ellipse(u0 + H(i, 31) * 13, (H(i, 32) - .5) * 20, .8, .45, i, 0, 7); g.fill(); }
      line([u0, 0, 26, 0], tone(AS, 1.22), .9); line([u0, .48, 26, .48], 'rgba(84,98,84,.6)', .16); g.restore(); line([u0, -9.6, u0 + .7, -5, u0 - .3, -1, u0 + .8, 4, u0, 9.6], AD, .5); } g.restore(); }
  function camp(m, pass) {                                // three pools, each a leaf, the water going from one into the next; round huts with grass on the roof
    const P = [[-13, 2, 15, 9.4, .25], [1.5, -.6, 13, 8, -.12], [14.6, 1.6, 11, 6.8, .2]];
    if (!pass) { for (const [x, y, L, W, a] of P) { g.save(); g.translate(x, y); g.rotate(a); leafPath(L + 5, W + 4.6); g.fillStyle = 'rgba(94,108,84,.5)'; g.fill(); leafPath(L + 4.4, W + 4); g.fillStyle = tone(AS, .97); g.fill(); if (k > 2) for (let i = 0; i < 26; i++) { const u = -L / 2 - 2 + (L + 4) * i / 26, w = leafW(u, L + 4.4, W + 4); for (const f of [-1, 1]) line([u, w * f, u * .92, w * f * .7], 'rgba(95,107,91,.5)', .1); }
        leafPath(L + .6, W + .6); g.fillStyle = AD; g.fill(); leafPath(L, W); g.fillStyle = '#6fb9b4'; g.fill(); leafPath(L * .8, W * .7); g.fillStyle = '#86cbc2'; g.fill(); leafPath(L * .55, W * .42); g.fillStyle = '#a3dbcf'; g.fill(); if (k > 1.4) { line([-L / 2, 0, L / 2, 0], 'rgba(235,250,244,.55)', .14); for (let i = 1; i < 5; i++) for (const f of [-1, 1]) line([-L / 2 + i * L / 5.5, 0, -L / 2 + i * L / 5.5 + 1.6, 1.9 * f], 'rgba(235,250,244,.45)', .1); } g.restore(); }
      for (const [x, y, x2, y2] of [[-5.6, 3.6, -4.4, 0], [7.8, -1.2, 9.4, .6], [19.8, 2.8, 26, 7]]) { line([x, y, x2, y2], AD, 1.5); line([x, y, x2, y2], tone(AS, 1), 1.2); line([x, y, x2, y2], '#86cbc2', .6); }
      for (let i = 0; i < 13; i++) { const u = -21 + i * 3.1; box(u, 9.6 + Math.sin(i * .7) * .8, 2.5, 1.7, tone(AS, .88 + H(i, 41) * .18), .4); } return; }
    const hut = (x, y, r, a, i) => { const q = sh(4); disc(x + q[0] * .55, y + q[1] * .55, r, 'rgba(38,46,42,.3)'); disc(x, y, r, AD); disc(x, y, r - .16, tone(AS, .92)); for (let j = 1; j < 6; j++) { const R = (r - .2) * (1 - j * .16); disc(x - .05 * j, y - .06 * j, R, j % 2 ? '#8fae6b' : '#9cba76'); if (k > 3) { g.strokeStyle = 'rgba(70,90,56,.35)'; g.lineWidth = .1; g.beginPath(); g.arc(x - .05 * j, y - .06 * j, R, 0, 7); g.stroke(); } } disc(x - .3, y - .35, r * .17, AD); disc(x - .3, y - .35, r * .12, '#3d4a42'); if (k > 3) for (let j = 0; j < 9; j++) disc(x + Math.cos(j * 2.4 + i) * r * .6, y + Math.sin(j * 2.4 + i) * r * .6, .16, j % 2 ? '#f0e6a0' : '#e8c7d4'); stone(x + Math.cos(a) * (r + .5), y + Math.sin(a) * (r + .5), 1.3, 2.4, a, .5, 200 + i); };
    hut(-17, 15.6, 4.3, -1.4, 1); hut(-6.6, 17.4, 4.9, -1.6, 2); hut(4.6, 16.2, 3.9, -1.8, 3);
    { const q = sh(4); g.save(); g.translate(17, 15.6); g.rotate(-.06); box(q[0] * .6, q[1] * .6, 15, 6.6, 'rgba(38,46,42,.3)', 1.2); box(0, 0, 15, 6.6, AD, 1.2); box(0, 0, 14.7, 6.3, tone(AS, .94), 1.1); box(0, -.1, 13, 4.8, '#8fae6b', 1); box(0, -1.2, 12.4, 2.2, '#a3c07c', .9); for (let i = 0; i < 7; i++) stone(-6.3 + i * 2.1, -3.5, 1, .9, 0, 1.4, 230 + i); g.restore(); }     // the long house with a porch
    stone(-24.6, 3, 1.1, 3.4, .12, 3, 260); if (k > 4) for (let i = 0; i < 5; i++) line([-24.9, 1.9 + i * .5, -24.3, 1.95 + i * .5], AI, .12);
    for (let i = 0; i < 8; i++) { if (i === 3 || i === 6) continue; stone(-20 + i * 6, -7.6 - Math.sin(i * .8) * .8, 1.6, 1, .1 * i, .7, 280 + i); }                                                               // benches along the water
  }
  function pillars(m, pass) {                             // three enormous columns in the wood; one stands, one leans, one lies in pieces
    if (!pass) { for (const [x, y] of [[-9, 0], [0, -3], [9, 1]]) { disc(x, y, 4.1, 'rgba(94,108,84,.5)'); disc(x, y, 3.6, tone(AS, .85)); for (let i = 0; i < 12 && k > 2; i++) line([x + Math.cos(i / 12 * T) * 2.2, y + Math.sin(i / 12 * T) * 2.2, x + Math.cos(i / 12 * T) * 3.6, y + Math.sin(i / 12 * T) * 3.6], 'rgba(95,107,91,.5)', .12); } return; }
    pillar(-9, 0, 2.1, 15, 2); base(9, 1, 2.1, 5);
    { const q = sh(9); g.save(); g.translate(q[0] * .7, q[1] * .7); face([-1.9, -3, 1.9, -3, 3.4, -9.4, .2, -9.8], 'rgba(38,46,42,.28)'); g.restore(); face([-1.95, -2.8, 1.95, -2.8, 3.3, -9.2, .1, -9.7], AD); face([-1.75, -2.9, 1.75, -2.9, 3.1, -9, .35, -9.45], tone(AS, 1)); face([-1.75, -2.9, -.4, -2.9, 1.1, -9.3, .35, -9.45], tone(AS, 1.16)); for (let i = 1; i < 4; i++) line([-1.7 + i * .45, -2.9 - i * 1.6, 1.8 + i * .4, -2.8 - i * 1.55], 'rgba(95,107,91,.55)', .14); }
    for (const [x, y, a, i] of [[13.6, 4.4, .7, 1], [16.6, 6.9, .75, 2], [19.9, 9.4, .6, 3]]) stone(x, y, 3.4, 3.9, a, 3, 300 + i); g.save(); g.translate(24, 12.6); g.rotate(.5); leafPath(6.4, 5); g.fillStyle = AD; g.fill(); leafPath(6, 4.6); g.fillStyle = tone(AS, 1.06); g.fill(); line([-3, 0, 3, 0], AI, .24); for (let i = 1; i < 4; i++) for (const f of [-1, 1]) line([-3 + i * 1.3, 0, -2 + i * 1.3, 1.3 * f], AI, .16); g.restore();
  }
  function draw(ctx, K, X0, Y0, x1, y1, pass) {
    if (K < .16) return; for (const m of M) {
      const r = m.r || 34; if (m.x + r < X0 || m.x - r > x1 || m.y + r < Y0 || m.y - r > y1) continue; if (m.t === 'gate' && !pass) continue;
      g = ctx; k = K; O = m; g.save(); g.translate((m.x - X0) * k, (m.y - Y0) * k); g.rotate(m.a); g.scale(k, k * m.f); g.lineCap = 'butt'; g.lineJoin = 'miter';
      if (m.t === 'gate') gate(m); else if (m.t === 'hall') hall(m, pass); else if (m.t === 'camp') camp(m, pass); else if (m.t === 'pillars') pillars(m, pass); else if (!pass) fuel0(m); else for (const c of m.roof) roof(c); g.restore();
    }
  }
  return { init, draw };
})();
