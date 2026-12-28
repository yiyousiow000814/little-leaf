# js184: the shell houses of 贝壳岛 from above (cockle, limpet, sea snail), the ferry hall and the bell tower
import sys
p=sys.argv[1]
def ed(f,L):
    s=open(p+'/'+f,encoding='utf8').read()
    for a,b in L: assert s.count(a)==1,(f,a[:60],s.count(a));s=s.replace(a,b)
    open(p+'/'+f,'w',encoding='utf8').write(s)
ed('paint.js',[
("      if (n === '扇贝候船厅') ; else if","      if (n === '扇贝候船厅') ; else if (d[5] && d[5][0] === 'tower') disc(x + s, y + s * 1.1, m / 2, 'rgba(48,38,56,.24)'); else if"),
("      if (/布做的大鱼/.test(n)) {  ","""      if (d[5]) { shell(P, c, d[5], x, y, m, face, line, disc); continue; }
      if (/布做的大鱼/.test(n)) {  """),
("  function deco(L) {","""  const tint = (c, f) => { const v = parseInt(c.slice(1), 16), q = i => Math.max(0, Math.min(255, Math.round((v >> i & 255) * f))); return `rgb(${q(16)},${q(8)},${q(0)})`; };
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
  function deco(L) {"""),
])
print('js184 ok')
