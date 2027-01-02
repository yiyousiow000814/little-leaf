// Underground mode: water, sewage, rain water, electricity, telephone and railway tunnels, from the works to every house.
const Under = (() => {
  const $ = id => document.getElementById(id), KEYS = ['w', 's', 'r', 'e', 't'], CELL = 400;
  const K = {
    w: { n: '饮水', c: '#1f7fd0', rank: -1, off: w => -Math.max(1, w / 2 - 1.3), d: '自来水管' }, s: { n: '污水', c: '#8a5a2b', rank: 0, off: () => 0, d: '污水管' }, r: { n: '雨水', c: '#1d9a94', rank: 1, off: w => Math.max(1, w / 2 - 1.3), d: '雨水管' },
    e: { n: '电线', c: '#d9822b', rank: 2, off: w => w / 2 + .9, d: '地下电缆' }, t: { n: '电话线', c: '#8650b8', rank: 3, off: w => w / 2 + 1.5, d: '电话线' }, m: { n: '火车隧道', c: '#5d6670', rank: 0 },
  };
  let X, D = null, wait = null, on = false; const show = { w: 1, s: 1, r: 1, e: 1, t: 1, m: 1 };
  const dec = a => { const o = new Float32Array(a.length); let x = 0, y = 0; for (let i = 0; i < a.length; i += 2) { x += a[i]; y += a[i + 1]; o[i] = x / 10; o[i + 1] = y / 10; } return o; };
  function init(deps) {
    X = deps; $('ug').onclick = () => set(!on); $('uX').onclick = () => set(false);
    for (const k in K) { const b = document.createElement('button'), i = document.createElement('i'); b.type = 'button'; i.style.background = K[k].c; b.append(i, K[k].n); b.setAttribute('aria-pressed', 'true'); b.onclick = () => { show[k] = !show[k]; b.setAttribute('aria-pressed', !!show[k]); X.redraw(); }; $('uKeys').append(b); }
  }
  function set(v) { on = v; $('ug').setAttribute('aria-pressed', on); $('up').hidden = !on; if (on) { if (Heights.on) Heights.set(false); if (Transit.on) Transit.set(false); load(); } $('card').hidden = true; X.redraw(); }
  const load = () => wait || (wait = fetch('under.json').then(r => r.json()).then(j => {
    const E = j.e.map(([p, w, f, r, A, B, x, sw], i) => {
      p = dec(p); let n = p.length / 2; const S = [0], M = new Float32Array(p.length); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
      for (let q = 0; q < n; q++) { const u = p[q * 2], v = p[q * 2 + 1]; if (q) S.push(S[q - 1] + Math.hypot(u - p[q * 2 - 2], v - p[q * 2 - 1])); x0 = Math.min(x0, u); y0 = Math.min(y0, v); x1 = Math.max(x1, u); y1 = Math.max(y1, v); }
      for (let q = 0; q < n; q++) {                        // the side of the road at every corner, so that a pipe keeps its distance round the bend
        const d = (a, b) => { const X = p[b * 2] - p[a * 2], Y = p[b * 2 + 1] - p[a * 2 + 1], l = Math.hypot(X, Y) || 1; return [X / l, Y / l]; }, u = d(Math.max(0, q - 1), Math.max(1, q)), v = d(Math.min(n - 2, q), Math.min(n - 1, q + 1)); let X = -(u[1] + v[1]), Y = u[0] + v[0]; const l = Math.hypot(X, Y) || 1, c = Math.max(.6, (-X * u[1] + Y * u[0]) / l); M[q * 2] = X / l / c; M[q * 2 + 1] = Y / l / c;
      }
      if (r.e) r.t = r.e; return { i, p, w, f, r, x, sw: sw || 0, A, B, S, M, L: S[n - 1], b: [x0, y0, x1, y1] };
    });
    const J = {}; for (const q of KEYS) { J[q] = new Map(); for (const e of E) if (e.r[q]) for (const [n, z] of [[e.A, 0], [e.B, 1]]) J[q].has(n) ? J[q].get(n).push([e, z]) : J[q].set(n, [[e, z]]); }
    const G = new Map(), put = (o, b) => { for (let u = Math.floor((b[0] - 6) / CELL); u <= Math.floor((b[2] + 6) / CELL); u++) for (let v = Math.floor((b[1] - 6) / CELL); v <= Math.floor((b[3] + 6) / CELL); v++) { const q = u + ',' + v; if (!G.has(q)) G.set(q, { e: [], h: [], o: [] }); G.get(q)[o[0]].push(o[1]); } };
    E.forEach(e => put(['e', e], e.b)); const byB = new Map(); j.h.forEach(h => { const o = { x: h[0] / 10, y: h[1] / 10, e: E[h[2]], t: h[3] / 10, f: h[4], b: h[5] }; byB.set(o.b, o); put(['h', o], [o.x, o.y, o.x, o.y]); });
    j.o.forEach(h => { const o = { x: h[0], y: h[1], f: h[2], b: h[3], r: h[4] }; byB.has(o.b) ? byB.get(o.b).r = o.r : byB.set(o.b, o); put(['o', o], [o.x, o.y, o.x, o.y]); });
    D = { J, z: j.z || [], q: j.q, n: j.n, why: j.why, E, G, byB, p: j.p, rp: j.rp || [], t: j.t.map(([p, z, n, t]) => ({ p: dec(p), z: z.map(v => v / 10), n, t })), l: j.l.map(([k, p]) => ({ k, p: dec(p) })) }; X.redraw(); return D;
  }));
  const NEED = [7, 0, 0, 0, 4, 0, 0, 4, 0, 4, 0, 7, 7, 4, 7, 7, 0, 5, 4, 0, 0, 5];   // what a building without a pipe makes for itself: 1 water, 2 sewage, 4 light
  function near(b) { const s = new Set(), h = [], o = []; for (let u = Math.floor(b[0] / CELL); u <= Math.floor(b[2] / CELL); u++) for (let v = Math.floor(b[1] / CELL); v <= Math.floor(b[3] / CELL); v++) { const c = D.G.get(u + ',' + v); if (!c) continue; c.e.forEach(e => s.add(e)); h.push(...c.h); o.push(...c.o); } return { e: [...s], h, o }; }
  /** how far a pipe lies from the middle of its road: true metres when near, a few pixels apart from afar */
  const offs = (q, w, k) => { const a = K[q].off(w), m = K[q].rank * (k < .1 ? 2.2 : k < .25 ? 2.6 : 3.1) / k; return Math.abs(a) > Math.abs(m) ? a : m; };
  const cross = (a, b) => a[0] * b[1] - a[1] * b[0];
  /** the line of a pipe as it comes out of a crossing: a point on it, and the way it goes */
  function ray(e, z, q, k) { const p = e.p, n = p.length / 2, i = z ? n - 1 : 0; let j = i, d = 0; const st = z ? -1 : 1; while (j + st >= 0 && j + st < n && d < 5) { d += Math.abs(e.S[j + st] - e.S[j]); j += st; } const X = p[j * 2] - p[i * 2], Y = p[j * 2 + 1] - p[i * 2 + 1], l = Math.hypot(X, Y) || 1, o = offs(q, e.w, k) * st, t = [X / l, Y / l]; return { e, z, t, o, p: [p[i * 2] - t[1] * o, p[i * 2 + 1] + t[0] * o] }; }
  const meet = (a, b) => { const c = cross(a.t, b.t); if (Math.abs(c) < .3) return null; const s = cross([b.p[0] - a.p[0], b.p[1] - a.p[1]], b.t) / c; return [a.p[0] + a.t[0] * s, a.p[1] + a.t[1] * s]; };
  /** how the pipes of one kind meet at a crossing: two run through, the others end square on them */
  let jk = 0, jc = new Map();
  function joint(q, n, k) {
    if (k !== jk) { jk = k; jc = new Map(); } const key = q + n; let o = jc.get(key); if (o) return o; jc.set(key, o = new Map()); let L = D.J[q].get(n); if (k < TRUNK) L = L.filter(([e]) => e.r[q][6] & 1); if (L.length < 2) return o;
    const R = L.map(([e, z]) => ray(e, z, q, k)), set = (r, p) => o.set(r.e.i * 2 + r.z, p); let best = null;
    for (let i = 0; i < R.length; i++) for (let j = 0; j < i; j++) { const c = -(R[i].t[0] * R[j].t[0] + R[i].t[1] * R[j].t[1]); if (c < .78) continue; const v = c * 9 + Math.min(R[i].e.w, R[j].e.w) + (R[i].o * R[j].o <= 0 ? 4 : 0); if (!best || v > best[0]) best = [v, R[i], R[j]]; }
    if (best) {
      const [, a, b] = best, same = a.o * b.o <= 0, P = same ? [(a.p[0] + b.p[0]) / 2, (a.p[1] + b.p[1]) / 2] : a.e.w >= b.e.w ? a.p : b.p, l = Math.hypot(a.t[0] - b.t[0], a.t[1] - b.t[1]), m = { p: P, t: [(a.t[0] - b.t[0]) / l, (a.t[1] - b.t[1]) / l] }; set(a, P); set(b, P);
      for (const r of R) if (r !== a && r !== b) set(r, { on: [a.e, b.e], g: meet(r, m) || P });
    } else if (R.length === 2) { const P = meet(R[0], R[1]) || [(R[0].p[0] + R[1].p[0]) / 2, (R[0].p[1] + R[1].p[1]) / 2]; set(R[0], P); set(R[1], P); }
    else { const a = R.reduce((x, y) => y.e.w > x.e.w ? y : x); let far = a.p, fd = 0; for (const r of R) if (r !== a) { const P = meet(r, a) || a.p, d = (P[0] - a.p[0]) * a.t[0] + (P[1] - a.p[1]) * a.t[1]; if (d < fd) { fd = d; far = P; } set(r, { on: [a.e], g: P }); } set(a, far); }
    return o;
  }
  /** where a side pipe meets the pipe that runs through: where its own line crosses it, or else the nearest point of it */
  function onto(E, P, z, q, k) {
    const a = z ? P[P.length - 1] : P[0], b = z ? P[P.length - 2] : P[1], X = b[0] - a[0], Y = b[1] - a[1], l = Math.hypot(X, Y) || 1, t = [X / l, Y / l]; let best = null, near = null;
    for (const m of E.on) { const M = base(m, q, k, 1); for (let i = 0; i + 1 < M.length; i++) {
      const u = M[i], v = M[i + 1], x = v[0] - u[0], y = v[1] - u[1], L = x * x + y * y || 1e-9, c = t[0] * y - t[1] * x, f = Math.max(0, Math.min(1, ((E.g[0] - u[0]) * x + (E.g[1] - u[1]) * y) / L)), d = Math.hypot(u[0] + x * f - E.g[0], u[1] + y * f - E.g[1]);
      if (!near || d < near[0]) near = [d, [u[0] + x * f, u[1] + y * f]];
      if (Math.abs(c) / Math.sqrt(L) > .25) { const s = ((u[0] - a[0]) * y - (u[1] - a[1]) * x) / c, w = ((u[0] - a[0]) * t[1] - (u[1] - a[1]) * t[0]) / c; if (w > -.001 && w < 1.001 && (!best || Math.abs(s) < best[0])) best = [Math.abs(s), [a[0] + t[0] * s, a[1] + t[1] * s]]; }
    } }
    const w = Math.abs(offs(q, 7, k)) * 5 + 12; return best && best[0] < w ? best[1] : near[1];
  }
  /** the line of pipe q along one piece of road */
  function base(e, q, k, first) {
    if (e.pk !== k) { e.pk = k; e.pc = {}; e.p0 = {}; } const mem = first ? e.p0 : e.pc; if (mem[q]) return mem[q];
    const { p, S, M, L } = e, o = offs(q, e.w, k), n = S.length, r = e.r[q], cut = [(r[7] || 0) / 10, L - (r[8] || 0) / 10]; let P = [];
    const put = s => { let i = 0; while (i < n - 2 && S[i + 1] < s) i++; const f = (s - S[i]) / (S[i + 1] - S[i] || 1), g = a => a[i * 2] * (1 - f) + a[i * 2 + 2] * f, h = a => a[i * 2 + 1] * (1 - f) + a[i * 2 + 3] * f; P.push([g(p) + g(M) * o, h(p) + h(M) * o, s]); };
    put(cut[0]); for (const s of S) if (s > cut[0] + .3 && s < cut[1] - .3) put(s); put(cut[1]);
    const ends = [joint(q, e.A, k).get(e.i * 2), joint(q, e.B, k).get(e.i * 2 + 1)];
    for (const z of [0, 1]) {
      if (P.length < 2) P.push([P[0][0] + 1e-3, P[0][1], P[0][2]]);
      let E = ends[z]; if (!E || (z ? r[8] : r[7])) continue; if (E.on) { if (first) continue; E = onto(E, P, z, q, k); } if (P.length < 2) P.push([P[0][0] + 1e-3, P[0][1], P[0][2]]); if (z) P.reverse();
      // go on, or stop short, until the pipe that is met
      const dx = P[1][0] - P[0][0], dy = P[1][1] - P[0][1], l = Math.hypot(dx, dy) || 1, along = ((E[0] - P[0][0]) * dx + (E[1] - P[0][1]) * dy) / l, side = Math.abs((E[0] - P[0][0]) * dy - (E[1] - P[0][1]) * dx) / l, back = Math.max(along, 0) + (side > .4 ? side * 1.7 : 0);
      if (back > .05) { let d = 0, i = 0; while (i + 1 < P.length) { const w = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]); if (d + w > back) { const f = (back - d) / w; P = [[P[i][0] + (P[i + 1][0] - P[i][0]) * f, P[i][1] + (P[i + 1][1] - P[i][1]) * f, P[i][2] + (P[i + 1][2] - P[i][2]) * f], ...P.slice(i + 1)]; break; } d += w; i++; } if (i + 1 >= P.length) P = [P[P.length - 1]]; if (Math.hypot(P[0][0] - E[0], P[0][1] - E[1]) > .05) P.unshift([E[0], E[1], P[0][2]]); else P[0] = [E[0], E[1], P[0][2]]; } else { if (side < .4 && P.length > 1) P[0] = [E[0], E[1], P[0][2]]; else P.unshift([E[0], E[1], P[0][2]]); }
      if (z) P.reverse();
    }
    // no hooks: where the inside of a bend folds back on itself the fold is cut off
    for (let t = 0; t < 8; t++) { let hit = 0; for (let i = 1; i + 1 < P.length; i++) { const a = [P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]], b = [P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]], u = Math.hypot(a[0], a[1]), v = Math.hypot(b[0], b[1]); if (u < .02 || v < .02 || (a[0] * b[0] + a[1] * b[1]) / (u * v) < -.17) { P.splice(i, 1); hit = 1; i--; } } if (!hit) break; }
    if (P.length < 2) P.push(P[0]); return mem[q] = P;
  }
  /** no spur and no fold at a joint: a corner sharper than a right angle beside a short piece is taken out, the two ends stay where they are */
  function clean(P) {
    P = P.slice(); for (const z of [0, 1]) { if (z) P.reverse(); let cut = 0; for (let t = 0; t < 3; t++) { let hit = 0; for (let i = 1; i < 3 && i + 1 < P.length; i++) { const a = [P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]], b = [P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]], u = Math.hypot(a[0], a[1]), v = Math.hypot(b[0], b[1]), c = (a[0] * b[0] + a[1] * b[1]) / (u * v || 1); if (u < .05 || v < .05 || c < .1 && Math.min(u, v) < 4 && cut + Math.min(u, v) < 6) { cut += Math.min(u, v); P.splice(i, 1); hit = 1; break; } } if (!hit) break; } if (z) P.reverse(); } return P;
  }
  /** the same, with the ends brought to the lines that they meet as those are really drawn */
  function path(e, q, k) {
    const had = e.fk === k && e.pf && e.pf[q]; if (had) return had; let P = base(e, q, k); if (!e.pf || e.fk !== k) { e.pf = {}; e.fk = k; }
    for (const z of [0, 1]) {
      if (z ? e.r[q][8] : e.r[q][7]) continue; const n = z ? e.B : e.A, o = joint(q, n, k), me = o.get(e.i * 2 + z); if (!me) continue;
      const ms = (me.on || D.J[q].get(n).map(x => x[0])).filter(m => m !== e && (k >= TRUNK || m.r[q][6] & 1)), a = z ? P[P.length - 1] : P[0]; let b = null;
      for (const m of ms) { const M = base(m, q, k); for (let i = 0; i + 1 < M.length; i++) { const u = M[i], x = M[i + 1][0] - u[0], y = M[i + 1][1] - u[1], f = Math.max(0, Math.min(1, ((a[0] - u[0]) * x + (a[1] - u[1]) * y) / (x * x + y * y || 1e-9))), d = Math.hypot(u[0] + x * f - a[0], u[1] + y * f - a[1]); if (!b || d < b[0]) b = [d, u[0] + x * f, u[1] + y * f]; } }
      if (b && b[0] > .02) { P = P.slice(); if (P.length === 2 && Math.hypot(P[0][0] - P[1][0], P[0][1] - P[1][1]) < .01) P = [[b[1], b[2], a[2]], [b[1], b[2], a[2]]]; else z ? P.push([b[1], b[2], a[2]]) : P.unshift([b[1], b[2], a[2]]); }
    }
    return e.pf[q] = clean(P);
  }
  function at(e, q, s, k) { const P = path(e, q, k); let i = 0; while (i < P.length - 2 && P[i + 1][2] < s) i++; const a = P[i], b = P[i + 1], f = Math.max(0, Math.min(1, (s - a[2]) / (b[2] - a[2] || 1))); return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; }
  /** from afar only the trunks, whole from the works to the town; nearer, whole streets; the branches into the houses last. A line is never drawn half */
  const TRUNK = .25, HOUSE = .7;
  const size = (q, d, k) => { const m = q === 'e' ? (d > 1 ? .5 : .28) : q === 't' ? .22 : d / 1000 * (q === 'r' ? .9 : 1.1), lo = k < .1 ? 1.5 : k < TRUNK ? 1.7 : k < .5 ? (d < 100 && q !== 'e' && q !== 't' ? 1 : 1.5) : 1.8; return Math.max(lo, m * k); };
  /** what a pipe looks like where it really ends: a hydrant, a manhole, a small box on a post */
  function cap(g, q, x, y, a, k) {
    const m = Math.max(3.2, .5 * k); g.save(); g.translate(x, y); g.lineWidth = 1.5; g.strokeStyle = K[q].c; g.fillStyle = '#fffaf0';
    if (q === 'w') { g.rotate(a); g.fillStyle = '#d2503c'; g.strokeStyle = '#fffaf0'; g.beginPath(); g.arc(0, 0, m, 0, 7); g.fill(); g.stroke(); g.beginPath(); g.moveTo(0, -m * 1.5); g.lineTo(0, m * 1.5); g.strokeStyle = '#d2503c'; g.lineWidth = m * .55; g.stroke(); }
    else if (q === 's' || q === 'r') { g.beginPath(); g.arc(0, 0, m * 1.1, 0, 7); g.fill(); g.stroke(); g.beginPath(); g.moveTo(-m * .6, 0); g.lineTo(m * .6, 0); g.moveTo(0, -m * .6); g.lineTo(0, m * .6); g.stroke(); }
    else { g.rotate(a); g.beginPath(); g.rect(-m * .8, -m * .8, m * 1.6, m * 1.6); g.fill(); g.stroke(); g.fillStyle = K[q].c; g.fillRect(-m * .3, -m * .3, m * .6, m * .6); }
    g.restore();
  }
  /** open ditches along a country road: one on each side, and at both ends the short pipe that takes the water to the pipe or the ditch that comes next */
  function ditches(g, L, line, k, sx, sy) {
    const W = Math.max(1.6, .7 * k), T = Math.max(1.4, .3 * k), all = []; for (const e of L) {
      const n = e.S.length, h = Math.max(e.w / 2 + .95, k < .5 ? 0 : 0), run = sg => { const P = []; for (let i = 0; i < n; i++) P.push([e.p[i * 2] + e.M[i * 2] * h * sg, e.p[i * 2 + 1] + e.M[i * 2 + 1] * h * sg]); return P; };
      for (const [bit, sg] of [[1, -1], [2, 1]]) if (e.sw & bit) all.push([run(sg), e]);
      if (k > .7) for (const z of [0, 1]) { const nd = z ? e.B : e.A, on = D.J.r.get(nd) || [], q = z ? n - 1 : 0, c = [e.p[q * 2], e.p[q * 2 + 1]], open = on.some(([m, y]) => m !== e && m.sw && m.w === e.w && Math.abs(m.p[y ? m.p.length - 2 : 0] - c[0]) < 1); if (open && on.length === 2) continue;
        let to = c; const o = on.find(([m]) => m !== e && !(m.sw & 4)); if (o) { const P = path(o[0], 'r', k); to = o[1] ? P[P.length - 1] : P[0]; }
        for (const [bit, sg] of [[1, -1], [2, 1]]) if (e.sw & bit) { const a = [c[0] + e.M[q * 2] * h * sg, c[1] + e.M[q * 2 + 1] * h * sg]; line([a, to]); g.lineWidth = T; g.strokeStyle = K.r.c; g.setLineDash([Math.max(3, .8 * k), Math.max(2, .5 * k)]); g.stroke(); g.setLineDash([]); if (k > 2) { g.fillStyle = K.r.c; g.fillRect(sx(a[0]) - .5 * k, sy(a[1]) - .5 * k, k, k); } } }
    }
    for (const [P] of all) { line(P); g.lineWidth = W; g.strokeStyle = K.r.c; g.stroke(); } if (k > 1.2) for (const [P] of all) { line(P); g.lineWidth = W * .45; g.strokeStyle = '#c9efe9'; g.stroke(); }
    if (k > 1.3) for (const [P, e] of all) { if (e.L < 14) continue; const i = Math.max(0, (P.length >> 1) - 1), a = P[i], b = P[i + 1], d = e.r.r[1] ? -1 : 1, t = Math.atan2((b[1] - a[1]) * d, (b[0] - a[0]) * d), z = Math.max(4, .8 * k); g.save(); g.translate(sx((a[0] + b[0]) / 2), sy((a[1] + b[1]) / 2)); g.rotate(t); g.beginPath(); g.moveTo(z, 0); g.lineTo(-z * .7, z * .8); g.lineTo(-z * .7, -z * .8); g.closePath(); g.fillStyle = '#fffaf0'; g.fill(); g.lineWidth = 1.2; g.strokeStyle = K.r.c; g.stroke(); g.restore(); }
  }
  function under(g, view, vw, vh) {
    if (!on) return; const k = view.k, x0 = view.x - vw / 2 / k, y0 = view.y - vh / 2 / k, sx = x => (x - x0) * k, sy = y => (y - y0) * k; g.fillStyle = 'rgba(240,231,212,.8)'; g.fillRect(0, 0, vw, vh); if (!D) return;
    const box = [x0 - 30, y0 - 30, x0 + vw / k + 30, y0 + vh / k + 30], N = near(box); g.lineCap = g.lineJoin = 'round';
    const line = P => { g.beginPath(); g.moveTo(sx(P[0][0]), sy(P[0][1])); for (let i = 1; i + 1 < P.length; i++) { const a = P[i - 1], b = P[i], c = P[i + 1], r = Math.min(4, Math.hypot(b[0] - a[0], b[1] - a[1]) * .5, Math.hypot(c[0] - b[0], c[1] - b[1]) * .5) * k; if (r < .8) { g.lineTo(sx(b[0]), sy(b[1])); continue; } const u = Math.hypot(b[0] - a[0], b[1] - a[1]), v = Math.hypot(c[0] - b[0], c[1] - b[1]), q = r / k; g.lineTo(sx(b[0] - (b[0] - a[0]) / u * q), sy(b[1] - (b[1] - a[1]) / u * q)); g.quadraticCurveTo(sx(b[0]), sy(b[1]), sx(b[0] + (c[0] - b[0]) / v * q), sy(b[1] + (c[1] - b[1]) / v * q)); } const z = P[P.length - 1]; g.lineTo(sx(z[0]), sy(z[1])); };
    if (show.m) for (const t of D.t) { g.beginPath(); for (let i = 0; i < t.p.length; i += 2) i ? g.lineTo(sx(t.p[i]), sy(t.p[i + 1])) : g.moveTo(sx(t.p[i]), sy(t.p[i + 1])); g.lineCap = 'butt'; g.lineWidth = Math.max(4, 11 * k); g.strokeStyle = 'rgba(93,102,112,.5)'; g.stroke(); g.lineWidth = Math.max(2, 9 * k); g.strokeStyle = '#c9cdd0'; g.stroke(); g.lineWidth = Math.max(1, 1.5 * k); g.strokeStyle = '#5d6670'; g.setLineDash([Math.max(3, 2 * k), Math.max(3, 2 * k)]); g.stroke(); g.setLineDash([]); g.lineCap = 'round'; }
    for (const l of D.l) if (l.k !== 'upipe' ? show.e : show.w) { if (l.k === 'upipe' && k < TRUNK) { } g.beginPath(); for (let i = 0; i < l.p.length; i += 2) i ? g.lineTo(sx(l.p[i]), sy(l.p[i + 1])) : g.moveTo(sx(l.p[i]), sy(l.p[i + 1])); g.lineWidth = l.k === 'hv' ? 1.8 : Math.max(1.8, .5 * k); g.strokeStyle = l.k === 'upipe' ? K.w.c : K.e.c; if (l.k !== 'upipe') g.setLineDash(l.k === 'hv' ? [5, 4] : [8, 5]); g.stroke(); g.setLineDash([]); if (l.k === 'hv' && k > .12) { g.fillStyle = K.e.c; for (let i = 0; i < l.p.length; i += 2) g.fillRect(sx(l.p[i]) - 2.4, sy(l.p[i + 1]) - 2.4, 4.8, 4.8); } }
    const V = N.e.filter(e => e.b[2] > box[0] && e.b[0] < box[2] && e.b[3] > box[1] && e.b[1] < box[3]);
    if (k > HOUSE) for (const h of N.h) { if (h.x < box[0] || h.x > box[2] || h.y < box[1] || h.y > box[3]) continue;                        // the branches into the houses
      const u = at(h.e, h.e.r.s ? 's' : h.e.r.w ? 'w' : h.e.r.e ? 'e' : 'r', h.t, k), dx = u[0] - h.x, dy = u[1] - h.y, l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l; [['w', 1, -.8], ['s', 2, 0], ['e', 4, .8], ['t', 4, 1.3]].forEach(([q, bit, o]) => { if (!show[q] || !(h.f & bit) || !h.e.r[q]) return; const a = at(h.e, q, h.t + (o * (nx * (h.e.p[2] - h.e.p[0]) + ny * (h.e.p[3] - h.e.p[1])) > 0 ? .5 : -.5) * Math.abs(o), k), X0 = h.x + nx * o, Y0 = h.y + ny * o; g.beginPath(); g.moveTo(sx(a[0]), sy(a[1])); g.lineTo(sx(X0), sy(Y0)); g.lineWidth = Math.max(.9, (q === 's' ? .16 : .1) * k); g.strokeStyle = K[q].c; g.stroke(); if (k > 2.5) { g.fillStyle = K[q].c; const m = q === 's' ? .3 : .22; q === 's' ? (g.beginPath(), g.arc(sx(X0), sy(Y0), m * k, 0, 7), g.fill()) : g.fillRect(sx(X0) - m * k, sy(Y0) - m * k, 2 * m * k, 2 * m * k); } }); }
    for (const q of ['s', 'r', 'w', 't', 'e']) { if (!show[q]) continue; const lines = [], ditch = [];
      if (k < TRUNK) {                          // from afar the small pipes are drawn too, thinner, so that no line seems to stop where a town begins
        g.beginPath(); for (const e of V) { const r = e.r[q]; if (!r || r[6] & 1) continue; const p = e.p, n = p.length, o = offs(q, e.w, k), X = p[n - 2] - p[0], Y = p[n - 1] - p[1], l = Math.hypot(X, Y) || 1, u = -Y / l * o, v = X / l * o, step = k < .1 ? Math.max(2, n - 2) : 2; g.moveTo(sx(p[0] + u), sy(p[1] + v)); for (let i = step; i < n; i += step) g.lineTo(sx(p[i] + u), sy(p[i + 1] + v)); if ((n - 2) % step) g.lineTo(sx(p[n - 2] + u), sy(p[n - 1] + v)); }
        g.lineWidth = k < .1 ? .8 : 1; g.globalAlpha = .6; g.strokeStyle = K[q].c; g.stroke(); g.globalAlpha = 1;
      }
      if (k < TRUNK && q === 'r') continue; for (const e of V) { const r = e.r[q]; if (!r || k < TRUNK && !(r[6] & 1)) continue; if (q === 'r' && e.sw & 4) { ditch.push(e); continue; } if (q === 'r' && e.sw) ditch.push(e); lines.push([path(e, q, k), size(q, r[0], k), e, r]); }
      if (q === 'r') ditches(g, ditch, line, k, sx, sy);
      if (k > .5) for (const [P, w] of lines) { line(P); g.lineWidth = w + 2.2; g.strokeStyle = 'rgba(255,252,243,.9)'; g.stroke(); }
      for (const [P, w] of lines) { line(P); g.lineWidth = w; g.strokeStyle = K[q].c; g.stroke(); }
      if (k > 1.3 && 'wsr'.includes(q)) for (const [, w, e, r] of lines) { if (e.L < 16) continue; const s = e.L / 2, a = at(e, q, s - .5, k), b = at(e, q, s + .5, k), d = (q === 'w') === !!r[1] ? 1 : -1, t = Math.atan2((b[1] - a[1]) * d, (b[0] - a[0]) * d), z = Math.max(4, w * .9); g.save(); g.translate(sx((a[0] + b[0]) / 2), sy((a[1] + b[1]) / 2)); g.rotate(t); g.beginPath(); g.moveTo(z, 0); g.lineTo(-z * .7, z * .8); g.lineTo(-z * .7, -z * .8); g.closePath(); g.fillStyle = '#fffaf0'; g.fill(); g.lineWidth = 1.2; g.strokeStyle = K[q].c; g.stroke(); g.restore(); }
      if (k > 1.6 && 'sr'.includes(q)) for (const [P] of lines) for (const p of [P[0], P[P.length - 1]]) { g.beginPath(); g.arc(sx(p[0]), sy(p[1]), Math.max(2.6, .55 * k), 0, 7); g.fillStyle = '#fffaf0'; g.fill(); g.lineWidth = 1.6; g.strokeStyle = K[q].c; g.stroke(); }
      if (k > .9) for (const [P, , , r] of lines) for (const [bit, i, j] of [[2, 0, 1], [4, P.length - 1, P.length - 2]]) if (r[6] & bit) cap(g, q, sx(P[i][0]), sy(P[i][1]), Math.atan2(P[i][1] - P[j][1], P[i][0] - P[j][0]), k);
      if (k > 3.2 && q !== 't' && q !== 'e') for (const [, , e, r] of lines) { if (e.L < 40) continue; const s = e.L * (r[1] ? .27 : .73), a = at(e, q, s, k); tag(g, r[0] + ' 毫米', sx(a[0]), sy(a[1]), K[q].c); }
    }
    for (const [q, x, y, n] of D.z) { if (!show[q]) continue; const u = sx(x), v = sy(y), m = k < .07 ? 4 : k < .2 ? 6 : 8.5; if (u < -20 || v < -20 || u > vw + 20 || v > vh + 20) continue; g.beginPath(); q === 'e' ? g.roundRect(u - m, v - m, 2 * m, 2 * m, 2) : g.arc(u, v, m, 0, 7); g.fillStyle = K[q].c; g.fill(); g.lineWidth = 1.5; g.strokeStyle = '#fffaf0'; g.stroke(); if (k >= .07) { g.fillStyle = '#fffaf0'; g.font = `700 ${k < .2 ? 9 : 11}px system-ui,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(q === 'w' ? '水' : q === 's' ? '污' : '电', u, v + .5); } }
    if (show.r && k > .5) for (const [x, y, u, v, sea] of D.q) { const X0 = sx(u / 10), Y0 = sy(v / 10); if (sea === 2) { const m = Math.max(5, 2.2 * k); g.beginPath(); g.ellipse(X0, Y0, m * 1.3, m, 0, 0, 7); g.fillStyle = '#bfe6e2'; g.fill(); g.lineWidth = 1.6; g.strokeStyle = K.r.c; g.stroke(); continue; } if (X0 < -30 || Y0 < -30 || X0 > vw + 30 || Y0 > vh + 30) continue; const m = Math.max(5, .9 * k); g.save(); g.translate(X0, Y0); g.rotate(Math.atan2(v - y, u - x)); g.fillStyle = K.r.c; g.beginPath(); g.moveTo(-m * .5, -m * .5); g.lineTo(m * .5, -m); g.lineTo(m * .5, m); g.lineTo(-m * .5, m * .5); g.closePath(); g.fill(); g.lineWidth = 1.5; g.strokeStyle = '#fffaf0'; g.stroke(); g.restore(); }
    if (show.s && k > .14) for (const [x, y] of D.p) { const u = sx(x), v = sy(y); if (u < -20 || v < -20 || u > vw + 20 || v > vh + 20) continue; g.beginPath(); g.arc(u, v, k > 1 ? 9 : 5, 0, 7); g.fillStyle = K.s.c; g.fill(); g.lineWidth = 1.6; g.strokeStyle = '#fffaf0'; g.stroke(); if (k > 1) { g.fillStyle = '#fffaf0'; g.font = '700 11px system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('泵', u, v + .5); } }
    if (show.r && k > .14) for (const [x, y] of D.rp) { const u = sx(x), v = sy(y); if (u < -20 || v < -20 || u > vw + 20 || v > vh + 20) continue; g.beginPath(); g.arc(u, v, k > 1 ? 9 : 5, 0, 7); g.fillStyle = K.r.c; g.fill(); g.lineWidth = 1.6; g.strokeStyle = '#fffaf0'; g.stroke(); if (k > 1) { g.fillStyle = '#fffaf0'; g.font = '700 11px system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('泵', u, v + .5); } }
    if (k > 1.1) for (const o of N.o) { if (o.x < box[0] || o.x > box[2] || o.y < box[1] || o.y > box[3]) continue; const m = [], nd = NEED[o.r] ?? 7, f = o.f | ~nd; if (!(f & 1) && show.w) m.push(['井', K.w.c]); if (!(f & 2) && show.s) m.push(['池', K.s.c]); if (!(f & 4) && show.e) m.push(['灯', K.e.c]); m.forEach(([t, c], i) => { const u = sx(o.x) + (i - (m.length - 1) / 2) * 16, v = sy(o.y); g.beginPath(); g.arc(u, v, 7.4, 0, 7); g.fillStyle = '#fffaf0'; g.fill(); g.lineWidth = 1.3; g.strokeStyle = c; g.stroke(); if (k > 1.6) { g.fillStyle = c; g.font = '600 10px system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, u, v + .5); } }); }
  }
  function tag(g, t, x, y, c) { g.font = '600 11px system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; const w = g.measureText(t).width + 8; g.fillStyle = 'rgba(255,250,240,.94)'; g.beginPath(); g.roundRect(x - w / 2, y - 8, w, 16, 4); g.fill(); g.fillStyle = c; g.fillText(t, x, y + .5); }
  const f1 = v => (v / 10).toFixed(1) + ' 米', who = (q, r) => q === 'w' ? `从${D.n[r[3]]}来` : q === 's' ? `流到${D.n[r[3]]}` : q === 'r' ? (D.n[r[3]] === '渗水塘' ? '流进低处的渗水塘，慢慢渗进地里' : `流进附近的${D.n[r[3]]}`) : `从${D.n[r[3]]}来`;
  function describe(q, e) { if (q === 'r' && e.sw) { const v = e.r.r; return [e.sw & 4 ? '路边的明沟，宽约 1 米，深约半米' : '路边是明沟，这里的地往上走，所以沟下面另埋一条管', '到路口就进涵洞，从路下穿过，接到下一段', D.n[v[3]] === '渗水塘' ? '最后流进低处的渗水塘，慢慢渗进地里' : `最后流进附近的${D.n[v[3]]}`]; } const r = e.r[q], lo = Math.min(r[4], r[5]), hi = Math.max(r[4], r[5]); return [q === 'e' ? (r[0] > 1 ? '一万伏的电缆，外面套着管子' : '接到各家的低压电缆，外面套着管子') : q === 't' ? '和电缆走同一条沟，隔开半米' : `内径 ${r[0]} 毫米`, e.f === 1 ? '过桥的这一段挂在桥肚子里' : q === 't' ? '埋深 0.6 米' : lo === hi ? `埋深 ${f1(lo)}` : `埋深从 ${f1(lo)} 到 ${f1(hi)}，越往下游越深`, who(q === 't' ? 'e' : q, r), q === 'r' ? '收路边水沟和格栅的雨水' : q === 't' ? '' : r[2] ? `这一段供 ${r[2]} 户`.replace('供', q === 's' ? '收' : '供') : q === 's' ? '这里是最高的一点，水往两头流' : '接通两头的备用管，一边坏了，水和电从另一边来']; }
  function tap(x, y, k, hit) {
    if (!on || !D) return false; const b = World.i_blds.query(x - 1, y - 1, x + 1, y + 1).find(b => X.inside(b, x, y)); if (b && k > .7) { const h = D.byB.get(b.id), t = b.name || (b.addr ? `${b.addr[0]} ${b.addr[1]} 号` : '房子'); if (h) { const r = h.e ? h.e.r : {}; X.card(t, h.r === 20 ? [D.why[20]] : [h.f & 1 && r.w ? `喝的水从${D.n[r.w[3]]}来，管子从街上接进厨房` : h.r && !h.f ? D.why[h.r] : '喝的水从井里打，或者接雨水', h.f & 2 && r.s ? `用过的水流到${D.n[r.s[3]]}` : h.r && !h.f ? '' : '用过的水进屋后的三格池，每季抽一次', h.f & 4 && r.e ? `电从${D.n[r.e[3]]}来，电话线走同一条沟` : h.r && !h.f ? '' : h.r ? D.why[h.r] : '没有接电线，晚上点油灯或用小块太阳能板'].filter(Boolean), b.x, b.y); return true; } }
    const m = Math.max(1.2, 9 / k); let best = null; for (const e of near([x - m - 8, y - m - 8, x + m + 8, y + m + 8]).e) { if (x < e.b[0] - m - 9 || x > e.b[2] + m + 9 || y < e.b[1] - m - 9 || y > e.b[3] + m + 9) continue; for (const q of KEYS) { if (!show[q] || !e.r[q]) continue; const P = path(e, q, k); for (let i = 0; i + 1 < P.length; i++) { const dx = P[i + 1][0] - P[i][0], dy = P[i + 1][1] - P[i][1], t = Math.max(0, Math.min(1, ((x - P[i][0]) * dx + (y - P[i][1]) * dy) / (dx * dx + dy * dy || 1))), d = Math.hypot(P[i][0] + dx * t - x, P[i][1] + dy * t - y); if (d < m && (!best || d < best[0])) best = [d, e, q]; } } }
    for (const [a, c, d] of D.p) if (show.s && Math.hypot(a - x, c - y) < m * 1.4) { X.card('污水泵站', ['地底下的管子到这里太深了，用水泵提上来，再继续往下流', `提高 ${(d / 10 + 3).toFixed(0)} 米左右`], a, c); return true; }
    for (const [a, c, d] of D.rp) if (show.r && Math.hypot(a - x, c - y) < m * 1.4) { X.card('雨水泵站', ['这里的街比四周低，雨水自己流不出去，下大雨时用水泵提上来', `提高 ${(d / 10).toFixed(0)} 米左右`], a, c); return true; }
    if (best) { X.card(K[best[2]].d, describe(best[2], best[1]), x, y); section(best[1], x, y, best[2]); return true; }
    if (show.m) for (const t of D.t) for (let i = 0; i + 3 < t.p.length; i += 2) { const dx = t.p[i + 2] - t.p[i], dy = t.p[i + 3] - t.p[i + 1], u = Math.max(0, Math.min(1, ((x - t.p[i]) * dx + (y - t.p[i + 1]) * dy) / (dx * dx + dy * dy || 1))); if (Math.hypot(t.p[i] + dx * u - x, t.p[i + 1] + dy * u - y) < Math.max(5, m)) { const z = t.z[Math.min(t.z.length - 1, Math.round((i / 2 + u) / (t.p.length / 2 - 1) * (t.z.length - 1)))], gr = Heights.at(x, y); X.card(t.n + (t.t === '7' ? '的水下隧道' : '的隧道'), [`轨面在地面下 ${(gr - z).toFixed(1)} 米`, '隧道顶比轨面高 6.3 米，水管和电缆从上面过'], x, y); return true; } }
    return hit ? false : ($('card').hidden = true, X.redraw(), true);
  }
  /** the street cut across where it was tapped: everything on it is read from the map */
  function section(e, x, y, pick) {
    const p = e.p; let s = 0, bd = 1e9; for (let i = 0; i + 3 < p.length; i += 2) { const dx = p[i + 2] - p[i], dy = p[i + 3] - p[i + 1], f = Math.max(0, Math.min(1, ((x - p[i]) * dx + (y - p[i + 1]) * dy) / (dx * dx + dy * dy || 1))), d = Math.hypot(p[i] + dx * f - x, p[i + 1] + dy * f - y); if (d < bd) { bd = d; s = e.S[i / 2] + f * (e.S[i / 2 + 1] - e.S[i / 2]); } }
    let i = 0; while (i < e.S.length - 2 && e.S[i + 1] < s) i++; const f = (s - e.S[i]) / (e.S[i + 1] - e.S[i] || 1), cx = p[i * 2] * (1 - f) + p[i * 2 + 2] * f, cy = p[i * 2 + 1] * (1 - f) + p[i * 2 + 3] * f, dx = p[i * 2 + 2] - p[i * 2], dy = p[i * 2 + 3] - p[i * 2 + 1], l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l, H = Math.max(6.5, e.w / 2 + 4.6), sv = Cut.survey(cx, cy, nx, ny, H, X.inside), br = e.f === 1;
    const zs = sv.R.filter(r => r.t === 'road' || r.t === 'side' || r.t === 'path'), z = zs.length ? zs[0].z : PAVE.r.reduce((b, r, i) => Math.hypot(r.x - cx, r.y - cy) < r.r && b === 19 ? i : b, 19), q = s / (e.L || 1), info = {}, TH = { w: .02, s: .06, r: .07 };
    for (const k of KEYS) { const r = e.r[k]; if (!r) continue; const d = k === 't' ? .6 : k === 'e' ? .8 : (r[4] + (r[5] - r[4]) * q) / 10; info[k] = { u: K[k].off(e.w), d: br ? .95 : d, out: k === 'e' ? .24 : k === 't' ? .08 : r[0] / 1000 + 2 * TH[k], hv: k === 'e' && r[0] > 1, txt: (k === 'e' ? (r[0] > 1 ? '一万伏，四孔套管' : '低压，两孔套管') : k === 't' ? '小套管' : `内径 ${r[0]} 毫米，${k === 'w' ? '铸铁' : k === 's' ? '陶管' : '水泥管'}`) + (br ? '，挂在桥下' : ` · 深 ${d.toFixed(1)} 米`) }; }
    const N = near([cx - 40, cy - 40, cx + 40, cy + 40]), hs = [-1, 1].map(d => N.h.filter(h => h.e === e && Math.abs(h.t - s) < 14 && ((h.x - cx) * nx + (h.y - cy) * ny) * d > 0).sort((a, b) => Math.abs(a.t - s) - Math.abs(b.t - s))[0]).map((h, i) => h && { side: i ? 1 : -1, f: h.f }).filter(Boolean);
    const gz = Heights.at(cx, cy), wet = World.i_water.query(cx - 60, cy - 60, cx + 60, cy + 60).length, gw = Math.max(1.3, Math.min(wet ? 2.2 : 99, gz > 40 && !wet ? 99 : gz * .75)), deep = Math.max(2.6, ...KEYS.map(k => info[k] ? info[k].d + info[k].out / 2 + .7 : 0)), end = s < 10 || e.L - s < 10, fl = e.r.w ? e.r.w[6] : 0, R = PAVE.r[z], road = sv.R.filter(r => r.t === 'road').reduce((a, r) => a + r.b - r.a, 0), side = sv.R.filter(r => r.t === 'side');
    const st = World.i_roads.query(cx - 6, cy - 6, cx + 6, cy + 6).find(r => r.n), T = D.t.find(t => { for (let i = 0; i < t.p.length; i += 2) if (Math.hypot(t.p[i] - cx, t.p[i + 1] - cy) < 14) return true; return false; });
    const notes = [road ? `路面实宽 ${road.toFixed(1)} 米${side.length ? `，人行道${side.length > 1 ? '两边' : '一边'}有，最宽 ${Math.max(...side.map(r => r.b - r.a)).toFixed(1)} 米` : '，这一段没有人行道'}` : '这一段不在马路下，走的是步道或空地', side.length && road && Cut.KERB[z][0] ? `路缘石高 ${Cut.KERB[z][0]} 厘米` : '', br ? '桥上不能挖，管子和电缆挂在桥肚子下面，套保温层' : '管子四周填细沙，上面铺一条颜色警示带，挖到带子就要停手', !br && info.w ? '水管埋在路的一边，和污水管隔开，漏了也不会混' : '', hs.length ? '左右伸出去的细管接进房子，进屋处有水表和检查口' : '', info.e && info.e.hv && !br ? '这条是一万伏的干线，先到街角的变压器箱降压，再接进屋' : '', end && info.s && !br ? '这里靠近路口，污水管上有检查井，人可以爬下去清' : '', T ? `下面还有${T.n}的隧道` : ''].filter(Boolean);
    Cut.show($('card'), { sv, z, e, K, KEYS, pick, info, hs, H, man: end, hyd: s < 10 && fl & 2 || e.L - s < 10 && fl & 4, gw, deep, bridge: br ? Math.max(2, Math.min(4, gz || 3)) : 0, title: road || side.length || zs.length ? `${st ? st.n : R.n}的路面下` : `${st ? st.n : R.n}旁边的空地下`, notes });
  }
  return { init, under, tap, set, load, path, offs, get D() { return D; }, get on() { return on; } };
})();
