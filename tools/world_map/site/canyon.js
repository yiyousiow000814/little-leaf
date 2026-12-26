/* 红岩峡谷: a gorge seen from above. The rock layers come from the height model (canyon.py): a pale worn edge, red walls with cracks,
   a ledge with some green, a second wall, the scree, and the dry river bed. The farther down, the more haze. */
const Canyon = (() => {
  let D = null;
  const dec = a => { const o = new Float32Array(a.length); let x = 0, y = 0; for (let i = 0; i < a.length; i += 2) { x += a[i]; y += a[i + 1]; o[i] = x / 10; o[i + 1] = y / 10; } return o; };
  const poly = l => l.map(p => p.map(dec));
  function load(C) { if (!C) return; D = { b: C.b, cy: C.cy, y: C.y.map(poly), sh: poly(C.sh), ds: poly(C.ds), cr: C.cr.map(c => [dec(c[0]), c[1]]), gr: poly(C.gr), lg: poly(C.lg), tg: poly(C.tg), md: poly(C.md), m2: poly(C.m2 || []), r2: poly(C.r2 || []), to: poly(C.to || []), bed: poly(C.bed), st: dec(C.st) }; }
  // rim, wall .. ledge .. wall .. scree .. floor
  const COL = ['#eda67c', '#cf7150', '#b85a42', '#a24b3d', '#c0684b', '#94443b', '#833d39', '#93564a', '#a4745a', '#b0906a', '#b8a272'];
  function draw(g, k, X0, Y0, x1, y1) {
    if (!D || D.b[0] > x1 || D.b[2] < X0 || D.b[1] > y1 || D.b[3] < Y0) return;
    const tx = x => (x - X0) * k, ty = y => (y - Y0) * k, H = Ground.hash;
    const path = (ps, dx = 0, dy = 0) => { g.beginPath(); for (const p of ps) for (const r of p) { for (let i = 0; i < r.length; i += 2) i ? g.lineTo(tx(r[i] + dx), ty(r[i + 1] + dy)) : g.moveTo(tx(r[i] + dx), ty(r[i + 1] + dy)); g.closePath(); } };
    const line = (c, w) => { g.strokeStyle = c; g.lineWidth = w; g.lineJoin = g.lineCap = 'round'; g.stroke(); };
    g.save();
    const soft = (ps, c, a, w) => { path(ps); g.fillStyle = `rgba(${c},${a})`; g.fill('evenodd'); if (k > .25) for (const m of [1, .55, .25]) line(`rgba(${c},${a * .22})`, k * w * m); };   // a patch whose edge fades out
    soft(D.gr, '233,158,108', .34, 9); soft(D.r2, '236,146,98', .42, 4.5);                                  // bare sandstone round the rim, running out into the sand
    if (k > 1) { const s = 3.6; path(D.gr); g.save(); g.clip('evenodd'); for (let i = Math.floor(Math.max(D.b[0], X0) / s) - 1; i * s < Math.min(D.b[2], x1) + s; i++) for (let j = Math.floor(Math.max(D.b[1], Y0) / s) - 1; j * s < Math.min(D.b[3], y1) + s; j++) { const h = H(i, j, 91); if (h > .55) continue; const x = tx((i + H(i, j, 92)) * s), y = ty((j + H(i, j, 93)) * s), r = k * (.4 + 1.2 * H(i, j, 94)); g.beginPath(); g.ellipse(x, y, r, r * .6, h * 9, 0, 7); g.fillStyle = h < .1 ? 'rgba(150,152,84,.35)' : h < .32 ? 'rgba(250,190,146,.38)' : 'rgba(190,104,70,.22)'; g.fill(); } g.restore(); }
    D.y.forEach((L, i) => {                                  // each layer lies a little deeper and catches the light on the side of the sun
      path(L); g.fillStyle = COL[i]; g.fill('evenodd');
      if (k > .5) line(i === 0 ? 'rgba(120,62,38,.75)' : 'rgba(92,38,26,.30)', i === 0 ? Math.max(.8, k * .28) : Math.max(.5, k * .16));
      if (i === 0 && k > .5) { g.save(); path(L); g.clip('evenodd'); path(L, .55, .6); line('rgba(255,226,190,.55)', k * .5); g.restore(); }
    });
    soft(D.md, '170,164,98', .62, 7); soft(D.m2, '156,164,88', .40, 4);
    { const G = (r, a) => { const q = g.createLinearGradient(tx(13990), 0, tx(15350), 0); q.addColorStop(0, `rgba(${r},0)`); q.addColorStop(.07, `rgba(${r},${a})`); q.addColorStop(.86, `rgba(${r},${a})`); q.addColorStop(.985, `rgba(${r},0)`); return q; }; path(D.bed); g.fillStyle = G('206,184,138', .55); g.fill('evenodd');  }   // in the west the wash fans out and is lost in the sand
    { const S = D.st, n = S.length / 2, W0 = i => Math.min(1, (i + .3) / 14) * Math.min(1, (n - 1 - i + .15) / 34) * (1 + .22 * Math.sin(i * .9) + .12 * Math.sin(i * 2.3)), rib = (w, m, c) => { const A = [], B = []; for (let i = 0; i < n; i++) { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), dx = S[b * 2] - S[a * 2], dy = S[b * 2 + 1] - S[a * 2 + 1], L = Math.hypot(dx, dy) || 1, h = Math.max(m / k, w * W0(i)) / 2; A.push([S[i * 2] - dy / L * h, S[i * 2 + 1] + dx / L * h]); B.push([S[i * 2] + dy / L * h, S[i * 2 + 1] - dx / L * h]); } g.beginPath(); A.concat(B.reverse()).forEach((p, i) => i ? g.lineTo(tx(p[0]), ty(p[1])) : g.moveTo(tx(p[0]), ty(p[1]))); g.closePath(); g.fillStyle = c; g.fill(); };
      rib(4.4, 0, 'rgba(150,132,96,.35)'); rib(2.5, .5, '#7a9a92'); rib(1.8, .4, '#79bcc2'); }                              // it seeps out of the rock in the east and runs dry in the sand of the west
    if (k > 1.2) {                                           // stones and tufts on the floor
      path(D.y[9]); g.save(); g.clip('evenodd');
      const s = 5.5, bx0 = Math.max(D.b[0], X0 - 6), bx1 = Math.min(D.b[2], x1 + 6), by0 = Math.max(D.b[1], Y0 - 6), by1 = Math.min(D.b[3], y1 + 6);
      for (let i = Math.floor(bx0 / s); i <= bx1 / s; i++) for (let j = Math.floor(by0 / s); j <= by1 / s; j++) {
        const h = H(i, j, 71); if (h > .62) continue; const x = tx((i + H(i, j, 72)) * s), y = ty((j + H(i, j, 73)) * s), r = k * (.25 + .8 * H(i, j, 74) ** 2);
        g.beginPath(); if (h < .2) { g.arc(x, y, r * 1.5, 0, 7); g.fillStyle = 'rgba(112,134,74,.75)'; } else { g.ellipse(x + r * .4, y + r * .5, r * 1.1, r * .8, 0, 0, 7); g.fillStyle = 'rgba(84,48,34,.35)'; g.fill(); g.beginPath(); g.ellipse(x, y, r, r * .75, h * 9, 0, 7); g.fillStyle = h < .4 ? '#b06e50' : '#c98f6c'; } g.fill();
      }
      g.restore();
    }
    path(D.lg); g.fillStyle = 'rgba(222,142,102,.75)'; g.fill('evenodd');
    path(D.tg); g.fillStyle = '#e9a87e'; g.fill('evenodd'); if (k > .5) { line('rgba(150,72,48,.55)', Math.max(.5, k * .3)); g.save(); path(D.tg); g.clip('evenodd'); path(D.tg, .5, .55); line('rgba(255,222,186,.7)', k * .8); g.restore(); }   // flat tops
    soft(D.to, '205,170,112', .42, 5);
    if (k > 1) { const s = 3.4; g.save(); path(D.tg); g.clip('evenodd'); for (let i = Math.floor(Math.max(D.b[0], X0) / s) - 1; i * s < Math.min(D.b[2], x1) + s; i++) for (let j = Math.floor(Math.max(D.b[1], Y0) / s) - 1; j * s < Math.min(D.b[3], y1) + s; j++) { const h = H(i, j, 61); if (h > .6) continue; const x = tx((i + H(i, j, 62)) * s), y = ty((j + H(i, j, 63)) * s), r = k * (.3 + 1.1 * H(i, j, 64)); g.beginPath(); if (h < .07) { g.arc(x, y, r * .55, 0, 7); g.fillStyle = 'rgba(134,146,78,.75)'; } else { g.ellipse(x, y, r * 1.3, r * .7, h * 9, 0, 7); g.fillStyle = h < .34 ? 'rgba(248,196,154,.45)' : 'rgba(206,122,84,.26)'; } g.fill(); } g.restore(); }
    if (k > .7) for (const c of D.cr) {                      // joints in the rock run straight down the wall
      const p = c[0]; if (p[0] < X0 - 12 || p[0] > x1 + 12 || p[1] < Y0 - 12 || p[1] > y1 + 12) continue; const n = p.length / 2;
      for (let i = 0; i < n - 1; i++) { g.beginPath(); g.moveTo(tx(p[2 * i]), ty(p[2 * i + 1])); g.lineTo(tx(p[2 * i + 2]), ty(p[2 * i + 3])); line(`rgba(70,26,20,${.62 - .4 * i / n})`, k * (.34 + .3 * c[1]) * (1 - .75 * i / n)); }
    }
    path(D.sh); g.fillStyle = 'rgba(52,30,64,.34)'; g.fill('evenodd'); path(D.ds); g.fillStyle = 'rgba(52,30,64,.30)'; g.fill('evenodd');
    g.save(); path(D.y[5]); g.clip('evenodd'); g.fillStyle = 'rgba(120,112,140,.07)'; g.fill('evenodd'); path(D.y[9]); g.fill('evenodd'); g.restore();
    if (k > 1.4) for (const p of D.gr) for (const r of [p[0]]) for (let i = 0; i < r.length; i += 2) {    // bushes and creepers hang over the edge
      const x = r[i], y = r[i + 1]; if (x < X0 - 4 || x > x1 + 4 || y < Y0 - 4 || y > y1 + 4 || H(x * 3 | 0, y * 3 | 0, 81) > .12) continue;
      const q = .4 + .8 * H(x * 3 | 0, y * 3 | 0, 82); g.beginPath(); g.arc(tx(x + .35), ty(y + .45), k * q, 0, 7); g.fillStyle = 'rgba(46,36,34,.25)'; g.fill();
      for (let j = 0; j < 4; j++) { const a = j * 1.7 + x, d = q * .45; g.beginPath(); g.arc(tx(x + Math.cos(a) * d), ty(y + Math.sin(a) * d), k * q * .62, 0, 7); g.fillStyle = ['#7f8a48', '#8f9850', '#9fa65a', '#b0b468'][j]; g.fill(); }
    }
    g.restore();
  }
  /** the rope bridge, drawn from one end to the other: x runs along it, L metres long. It has no shadow of its own here; that one lies far below */
  function rope(g, L, k) {
    const H = Ground.hash, box = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(x, y, w, h); }, disc = (x, y, r, c) => { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }, ln = (P, c, w) => { g.strokeStyle = c; g.lineWidth = w; g.lineCap = g.lineJoin = 'round'; g.beginPath(); P.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke(); };
    const sway = x => .22 * Math.sin(x / L * 3.1416) * Math.sin(x / 9), wide = x => 1.02 + .3 * Math.pow(Math.abs(x / L * 2 - 1), 4), E = [];
    for (const e of [0, 1]) {                                // a floor of planks at either end, two posts, ropes down to the anchor stones
      const s = e ? 1 : -1, x0 = e ? L : 0; box(e ? L - 1.4 : -2.2, -2, 3.6, 4.2, 'rgba(60,34,24,.3)'); box(e ? L - 1.6 : -2, -2, 3.6, 4, '#8a6238'); for (let i = 0; i < 9; i++) box((e ? L - 1.6 : -2) + .05, -1.95 + i * .44, 3.5, .38, i % 2 ? '#b98a55' : '#a87a48');
      for (const f of [-1, 1]) E.push([x0 + s * .7, f * 1.75, x0 + s * 6.4, f * 3.3]);
    }
    const st = k > 5 ? .34 : .68; for (let x = .6, i = 0; x < L - .5; x += st, i++) { const w = 1.05 + .1 * H(i, 3, 7), y = sway(x) + .06 * (H(i, 4, 7) - .5); box(x, y - w, st - (k > 5 ? .05 : .1), w * 2, ['#a4774a', '#b98957', '#96693f', '#c2965f', '#ab7d4d'][H(i, 5, 7) * 5 | 0]); if (k > 14) { box(x, y - w, .03, w * 2, 'rgba(66,40,22,.45)'); disc(x + st / 2, y - w + .12, .03, '#4b3322'); disc(x + st / 2, y + w - .12, .03, '#4b3322'); } }
    for (const f of [-1, 1]) {
      const R = [], Q = []; for (let i = 0; i <= 60; i++) { const x = -.7 + (L + 1.4) * i / 60; R.push([x, sway(x) + f * (wide(x) + .1)]); Q.push([x, sway(x) + f * (wide(x) + .42)]); }
      ln(R, '#7a5a38', .16);
      if (k > 3.2) { g.strokeStyle = 'rgba(214,180,124,.9)'; g.lineWidth = .05; g.beginPath(); for (let x = .4; x < L; x += 1.3) { g.moveTo(x, sway(x) + f * (wide(x) + .1)); g.lineTo(x + .65, sway(x) + f * (wide(x) + .42)); g.lineTo(x + 1.3, sway(x) + f * (wide(x) + .1)); } g.stroke(); }
      ln(Q, '#8d6a42', .17); ln(Q, '#dcbc84', .1);
      if (k > 2) for (let x = 2.5, i = 0; x < L - 2; x += 3.1 + 1.2 * H(i, f + 2, 8), i++) { const y = sway(x) + f * (wide(x) + .5); disc(x + .06, y + .07, .16, 'rgba(60,34,24,.35)'); disc(x, y, .15, '#e07b34'); disc(x - .04, y - .05, .06, '#ffd08a'); }
    }
    for (const [x, y, ax, ay] of E) {
      ln([[x, y], [ax, ay]], '#7a5a38', .2); ln([[x, y], [ax, ay]], '#dcbc84', .12);
      g.fillStyle = 'rgba(60,34,24,.35)'; g.beginPath(); g.ellipse(ax + .25, ay + .3, .85, .65, 0, 0, 7); g.fill(); g.fillStyle = '#a65a40'; g.beginPath(); g.ellipse(ax, ay, .8, .6, .3, 0, 7); g.fill(); g.fillStyle = '#c67a58'; g.beginPath(); g.ellipse(ax - .12, ay - .12, .52, .36, .3, 0, 7); g.fill();
      disc(x + .28, y + .34, .4, 'rgba(60,34,24,.35)'); disc(x, y, .36, '#5e3f26'); disc(x, y, .3, '#dcbc84'); disc(x, y, .2, '#8a5d36');
    }
    if (k > 3) {                                             // beside the far end: a stone with a striped blanket, and a small dish of salt
      g.save(); g.translate(L + 5.2, -5.6); g.rotate(.5); g.fillStyle = 'rgba(60,34,24,.35)'; g.beginPath(); g.ellipse(.35, .4, 1.7, 1.15, 0, 0, 7); g.fill(); g.fillStyle = '#a65a40'; g.beginPath(); g.ellipse(0, 0, 1.6, 1.1, 0, 0, 7); g.fill(); g.fillStyle = '#c67a58'; g.beginPath(); g.ellipse(-.1, -.12, 1.25, .8, 0, 0, 7); g.fill();
      box(-1.05, -.55, 1.25, 1.1, '#f0dfc0'); for (let i = 0; i < 4; i++) box(-1.05, -.45 + i * .27, 1.25, .1, i % 2 ? '#d9824a' : '#b5483c'); disc(.75, 0, .2, '#8f9fa6'); disc(.75, 0, .15, '#ffffff'); g.restore();
    }
  }
  return { load, draw, rope, on: () => !!D };
})();
