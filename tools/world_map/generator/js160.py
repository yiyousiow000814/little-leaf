# where a farm track or a path comes into a yard, its colour and its edge run out into the ground of the yard
import sys
D=sys.argv[1]+'/';p=open(D+'paint.js').read();w=open(D+'world.js').read()
if 'i_yj' not in w:
    a="W.i_tj = new Index(W.tj);";assert w.count(a)==1
    w=w.replace(a,a+"""
    {                                                              // ends of tracks and paths inside a yard: how far they reach in, and what the ground there is
      const Y = W.areas.filter(a => a.k === 'yard' || a.k === 'court' || a.k === 'court_d' || a.k === 'sandlot' || a.k === 'snowlot' || a.k === 'gravelc'), iy = new Index(Y), F = W.roads.filter(r => (r.c === 'track' || r.c === 'trail' || r.c === 'path' || r.c === 'alley') && r.p.length > 3), iF = new Index(F);
      const inr = (r, x, y) => { let c = false; for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) if ((r[i + 1] > y) !== (r[j + 1] > y) && x < (r[j] - r[i]) * (y - r[i + 1]) / (r[j + 1] - r[i + 1]) + r[i]) c = !c; return c; }, inp = (a, x, y) => a.ps.some(q => inr(q.r[0], x, y) && !q.r.slice(1).some(h => inr(h, x, y)));
      const near = (r, x, y) => { let m = 1e9; for (let i = 0; i < r.p.length - 2; i += 2) { const ax = r.p[i], ay = r.p[i + 1], dx = r.p[i + 2] - ax, dy = r.p[i + 3] - ay, t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1))); m = Math.min(m, Math.hypot(ax + dx * t - x, ay + dy * t - y)); } return m; };
      const YK = new Set(['yard', 'court', 'court_d', 'sandlot', 'snowlot', 'gravelc']); W.yj = []; for (const r of F) for (const e of [0, 1]) {
        const n = r.p.length / 2, at = i => e ? [r.p[(n - 1 - i) * 2], r.p[(n - 1 - i) * 2 + 1]] : [r.p[i * 2], r.p[i * 2 + 1]], [x, y] = at(0), a = iy.query(x, y, x, y).filter(a => inp(a, x, y)).sort((p, q) => (YK.has(p.k) ? 1 : 0) - (YK.has(q.k) ? 1 : 0) || Y.indexOf(p) - Y.indexOf(q)).pop(); if (!a) continue;
        if (iF.query(x - 2, y - 2, x + 2, y + 2).some(o => o !== r && near(o, x, y) < 1.2)) continue;
        const l = [x, y]; let s = 0, out = null; for (let i = 0; i < n - 1 && !out && s < 9; i++) { const A = at(i), B = at(i + 1), L = Math.hypot(B[0] - A[0], B[1] - A[1]); for (let u = .2; u < L + .2; u += .2) { const v = Math.min(1, u / L), X = A[0] + (B[0] - A[0]) * v, Y1 = A[1] + (B[1] - A[1]) * v; l.push(X, Y1); if (!inp(a, X, Y1)) { out = [X, Y1]; s += u; break; } if (s + u > 9) { out = [X, Y1]; s += u; break; } } if (!out) s += L; }
        if (!out || s < 1) continue; W.yj.push({ k: YK.has(a.k) ? a.k : 'farm', f: !YK.has(a.k), r: a.ps, x: out[0], y: out[1], ex: x, ey: y, s, w: r.w, l, b: bbox(l).map((v, i) => v + (i < 2 ? -3 : 3)) });
      } W.i_yj = new Index(W.yj);
    }""");open(D+'world.js','w').write(w)
if 'i_yj' not in p:
    a="    lines('ed', '#8f8168', Math.max(1.2, k * .34)); lines('pa', 'rgba(40,44,56,.3)', Math.max(2, k * 1.5));";assert p.count(a)==1
    p=p.replace(a,"""    if (k > 1.6 && World.i_yj) for (const j of q(World.i_yj)) {     // the end of a track runs out into the ground of the yard
      const c = AREA[j.k] || '#d8d0b8', n = [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)).join(), R = j.w / 2 + .45, d = Math.max(.6, Math.min(3.6, j.s * .75)), u = j.f ? Math.max(0, j.s - 2.6) : 0, v = j.f ? j.s + j.w * .3 : d, X = z => tx(j.x + (j.ex - j.x) / j.s * z), Z = z => ty(j.y + (j.ey - j.y) / j.s * z), G = g.createLinearGradient(X(u), Z(u), X(v), Z(v));
      g.save(); g.beginPath(); for (const q of j.r) for (const r of q.r) poly(r, true); g.clip('evenodd'); for (const [t, v] of [[0, 0], [.3, .2], [.7, .8], [1, 1]]) G.addColorStop(t, `rgba(${n},${v})`); g.beginPath(); poly(j.l, false); stroke(G, R * 2 * k); g.restore();
    }
"""+a);open(D+'paint.js','w').write(p)
f=D+'sprites.js';s=open(f).read()
if 'fgate:' not in s:
    a="    gatepost: [";assert s.count(a)==1
    s=s.replace(a,"""    fgate: [1.2, g => { box(g, .3, .35, 4.2, .3, sh); for (const x of [-2.05, 2.05]) { box(g, x + .15, .2, .36, .36, sh); } for (const y of [-.07, .07]) box(g, 0, y, 3.9, .1, y < 0 ? '#c9a06b' : '#94683d'); for (let i = 0; i < 4; i++) box(g, -1.5 + i, 0, .14, .28, '#7d5733'); for (const x of [-2.05, 2.05]) { box(g, x, 0, .34, .34, '#6b4a2d'); box(g, x, 0, .2, .2, '#8d6640'); } }],
    fgate_o: [1.2, g => { for (const x of [-2.05, 2.05]) box(g, x + .15, .2, .36, .36, sh); g.save(); g.translate(-2.05, 0); g.rotate(-1.22); box(g, 2.1, -.3, 3.9, .3, sh); for (const y of [-.07, .07]) box(g, 2.05, y, 3.9, .1, y < 0 ? '#c9a06b' : '#94683d'); for (let i = 0; i < 4; i++) box(g, .5 + i, 0, .14, .28, '#7d5733'); g.restore(); for (const x of [-2.05, 2.05]) { box(g, x, 0, .34, .34, '#6b4a2d'); box(g, x, 0, .2, .2, '#8d6640'); } }],
"""+a);open(f,'w').write(s)
# the sill across the mouth of a yard is a flush row of flat stones, not a little wall
f=D+'paint.js';p=open(f).read()
a="lines('mo', '#a99c82', k * .95); lines('mo', '#ece2ca', k * .72, [k * .8, k * .08]);"
if a in p:
    p=p.replace(a,"lines('mo', '#a39a86', k * .5); lines('mo', '#c9c1ae', k * .42, [k * .56, k * .04]);").replace("dash || t === 'bo' ? 'butt' : 'round'","dash || t === 'bo' || t === 'mo' ? 'butt' : 'round'");open(f,'w').write(p)
