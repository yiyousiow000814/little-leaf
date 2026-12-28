# js191: five places of 眠风岛: the old bridge over the rails, saw-tooth roofs, turf and pointed straw roofs, the open hall, the ramp tower, cut fields, straw stacks, white pools, copper troughs, low lamps
import sys
p=sys.argv[1]
def ed(f,L):
    s=open(p+'/'+f,encoding='utf8').read()
    for a,b in L: assert s.count(a)==1,(f,a[:60],s.count(a));s=s.replace(a,b)
    open(p+'/'+f,'w',encoding='utf8').write(s)
ed('paint.js',[('OVER = { ','OVER = { travert: 1, '),("TURFC = new Set(['#8fa35f',","TURFC = new Set(['#93b85c', '#a3c272', '#8fae5a', '#8fa35f',"),
("/^(塌掉的屋顶|","/^(旧桥的弯背桁架|一格一格的斜屋顶|大殿的草屋顶|绕着往上的木坡|尖顶草屋|塌掉的屋顶|"),
("const wet = a.k === 'paddyw', tall = a.k === 'paddyg';","const wet = a.k === 'paddyw', tall = a.k === 'paddyg';\n    if (a.n === '收过的稻田') { cutfield(a); return; }"),
("  /** the pool that shines at night:","""  /** a rice field after the harvest: dry, golden, rows of stubble */
  function cutfield(a) {
    g.beginPath(); rings(a.ps); g.fillStyle = '#e3c983'; g.fill('evenodd'); if (k < .35) { stroke('#a08f58', .6); return; }
    clipArea(a); const w = a.b[2] - a.b[0], h = a.b[3] - a.b[1], c = Math.cos(a.a || 0), s = Math.sin(a.a || 0), cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2, r = Math.hypot(w, h) / 2, T = k < 1.6 ? 2.4 : 1.2;
    g.beginPath(); for (let v = -r; v <= r; v += T) { g.moveTo(tx(cx - r * c - v * s), ty(cy - r * s + v * c)); g.lineTo(tx(cx + r * c - v * s), ty(cy + r * s + v * c)); } stroke('rgba(158,122,58,.42)', Math.max(.5, k * .34), k > 2 ? [k * .3, k * .35] : null, 'butt');
    g.restore(); g.beginPath(); rings(a.ps); stroke('#7b6a45', Math.max(.8, k * 1.25)); g.beginPath(); rings(a.ps); stroke('#a3bd6c', Math.max(.5, k * .8)); if (k > 3) { g.beginPath(); rings(a.ps); stroke('#c3d487', k * .2, [k * .5, k * .9], 'butt'); }
  }
  /** the pool that shines at night:"""),
("      if (a.k === 'farm' || a.k === 'oasis') {","      if (a.k === 'travert') { g.beginPath(); rings(a.ps, true); g.save(); g.translate(k * .3, k * .4); stroke('rgba(70,58,62,.22)', k * .9); g.restore(); g.beginPath(); rings(a.ps, true); g.fillStyle = '#eedcc0'; g.fill('evenodd'); stroke('#fbf7ee', Math.max(.6, k * .6)); continue; }\n      if (a.k === 'farm' || a.k === 'oasis') {"),
("      else if (t === 'windnet') {","""      else if (t === 'coppergut') {                            // a copper trough on low posts, hot water in it
        if (k < .9) continue; g.save(); g.translate(k * .2, k * .28); path(p); stroke('rgba(48,38,56,.24)', k * .62, null, 'butt'); g.restore(); path(p); stroke('#9a5f38', Math.max(1, k * .62), null, 'butt'); path(p); stroke('#d08050', Math.max(.8, k * .5), null, 'butt'); path(p); stroke('#a5e6de', Math.max(.5, k * .3), null, 'butt');
      }
      else if (t === 'windnet') {"""),
("      if (n === '八面的尖瓦顶') {","""      if (n === '旧桥的弯背桁架') {                              // the old main span: a red rib on each long side, green iron, glass between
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
      if (n === '八面的尖瓦顶') {""")])
ed('sprites.js',[("    hay: [1, g =>","""    strawstack: [.8, g => { circ(g, .5, .65, 1.5, sh); circ(g, 0, 0, 1.5, '#cda348'); circ(g, -.06, -.08, 1.25, '#e2be58'); circ(g, -.12, -.16, .8, '#f0d27a'); g.strokeStyle = 'rgba(138,100,40,.5)'; g.lineWidth = .07; for (let i = 0; i < 14; i++) { const a = i * .449; g.beginPath(); g.moveTo(Math.cos(a) * .3, Math.sin(a) * .3); g.lineTo(Math.cos(a) * 1.45, Math.sin(a) * 1.45); g.stroke(); } circ(g, -.12, -.16, .2, '#a87c34'); }],
    springpool: [1.1, g => { circ(g, .03, .13, 1, 'rgba(150,116,92,.5)'); circ(g, 0, 0, 1, '#f3e6cf'); circ(g, 0, -.03, .9, '#fbf7ee'); circ(g, 0, -.04, .8, '#9ed9d6'); circ(g, .02, .03, .68, '#b4e6e0'); }],
    lowlamp: [2, g => { circ(g, 0, 0, 1.3, 'rgba(255,220,140,.22)'); circ(g, .1, .14, .3, sh); circ(g, 0, 0, .28, '#8a6242'); circ(g, 0, 0, .15, '#ffe2a0'); }],
    hay: [1, g =>""")])
print('js191 ok')
