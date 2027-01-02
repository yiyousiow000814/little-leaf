# js187: 旧城区 (arches, low walls, herb beds), 森林小镇 (trough, stone race), 云端城市 (rounded slate roofs, bent trees, steps, fog nets), 雪山村庄 (snow eaves)
import sys
p=sys.argv[1]
def ed(f,L):
    s=open(p+'/'+f,encoding='utf8').read()
    for a,b in L: assert s.count(a)==1,(f,a[:60],s.count(a));s=s.replace(a,b)
    open(p+'/'+f,'w',encoding='utf8').write(s)
SH="const sh = f => '#' + [1, 3, 5].map(i => Math.min(255, Math.round(parseInt(c.slice(i, i + 2), 16) * f)).toString(16).padStart(2, '0')).join('')"
ed('paint.js',[
("const HIGH = /棕榈枝棚|","const HIGH = /过街的石拱|雪檐$|引水的木槽|棕榈枝棚|"),
("      if (n === '扇贝候船厅' || /^(砖拱屋顶|","      if (n === '扇贝候船厅' || /^(过街的石拱|雪檐|两家之间|石渠的|石阶边|引水的|雾网|砖拱屋顶|"),
("      else if (/^砖拱屋顶/.test(n)) {","""      else if (n === '过街的石拱') {                          // from wall to wall over the lane; the wide ones carry a room with a tiled roof
        const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), l = Math.max(ax, ay), w = Math.min(ax, ay); """+SH+""";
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
      else if (/^砖拱屋顶/.test(n)) {"""),
("  function trams(list) {","""  // a steep lane between two flights of steps: the middle stays a paved slope for the few cars that live there, the walks on both sides climb in treads, a rope on posts along one of them, a gutter along the other
  function stairs(list) {
    if (k < 2) return; for (const l of list) if (l.k === 'stairs') { const p = l.p;
      for (const s of [-1, 1]) { g.beginPath(); along(p, .55, (x, y, dx, dy) => { g.moveTo(tx(x - dy * 2.2 * s), ty(y + dx * 2.2 * s)); g.lineTo(tx(x - dy * 3.95 * s), ty(y + dx * 3.95 * s)); }); stroke('rgba(96,88,104,.55)', Math.max(.5, k * .1), null, 'butt'); }
      g.beginPath(); offset(p, 2.25); stroke('#8d9a9e', k * .22, null, 'butt'); if (k > 3) { g.beginPath(); offset(p, -2.3); stroke('#c9ab7c', Math.max(.7, k * .08), null, 'butt'); along(p, 2.6, (x, y, dx, dy) => { g.fillStyle = '#7a5538'; g.beginPath(); g.arc(tx(x + dy * 2.3), ty(y - dx * 2.3), k * .13, 0, 7); g.fill(); }); }
    }
  }
  function trams(list) {"""),
("    dips(rds); trams(","    dips(rds); stairs(World.i_lines.query(x0 - 6, y0 - 6, x1 + 6, y1 + 6)); trams("),
("    const F = [[[r1, r2, q[1], q[0]], nx, ny],","""    const soft4 = hipped && b.kind === 'cloud', arcs = () => { const R = Math.min(p.w, p.d) * .3; g.beginPath(); for (let i = 0; i < 4; i++) { const a = c[i], z = c[(i + 1) % 4], o = c[(i + 2) % 4], h = Math.min(.5, R / Math.hypot(z[0] - a[0], z[1] - a[1])), h2 = Math.min(.5, R / Math.hypot(o[0] - z[0], o[1] - z[1])), s = mid(a, z, 1 - h), e = mid(z, o, h2); i ? g.lineTo(tx(s[0]), ty(s[1])) : g.moveTo(tx(s[0]), ty(s[1])); g.quadraticCurveTo(tx(z[0]), ty(z[1]), tx(e[0]), ty(e[1])); } g.closePath(); }; if (soft4) { g.save(); arcs(); g.clip(); }
    const F = [[[r1, r2, q[1], q[0]], nx, ny],"""),
("stroke(hex(col, 1.18), Math.max(.6, k * .16)); }\n    g.beginPath(); quad(c); stroke(line, edge);\n  }\n  // ---- what stands on a roof.","stroke(hex(col, 1.18), Math.max(.6, k * .16)); }\n    if (soft4) { g.restore(); arcs(); stroke(line, edge); return; }\n    g.beginPath(); quad(c); stroke(line, edge);\n  }\n  // ---- what stands on a roof."),
])
ed('sprites.js',[
("    const t = TREEPT[name];\n","""    if (name === 'cloudtree') {                               // the west wind has bent it: a short trunk leaning east, the low crown all to that side
      const r = 2.7 * s * k, X = (x - tx) * k, Y = (y - ty) * k, h = i => Ground.hash(Math.round(x * 3) + i, Math.round(y * 3), 91); if (r < 1) return; const C = [['#6f8f62', '#86a474'], ['#7b9468', '#93aa7c'], ['#658862', '#7fa077']][h(1) * 3 | 0];
      g.save(); g.setLineDash([]); g.fillStyle = 'rgba(58,62,86,.22)'; g.beginPath(); g.ellipse(X + r * .95, Y + r * .42, r * 1.05, r * .62, 0, 0, 7); g.fill(); g.strokeStyle = '#6d5440'; g.lineCap = 'round'; g.lineWidth = Math.max(.7, r * .13); g.beginPath(); g.moveTo(X - r * .55, Y); g.quadraticCurveTo(X, Y - r * .08, X + r * .5, Y); g.stroke();
      const n = r > 7 ? 11 : 6; for (let q = 0; q < 2; q++) for (let i = 0; i < n; i++) { const a = i / n, u = (.02 + 1.35 * a) * r, w = Math.sin(Math.PI * (.12 + .8 * a)) * r * .5 * (h(i + 2) * 2 - 1) * .9, z = r * (.27 + .16 * Math.sin(Math.PI * a) + .06 * h(i + 20)) * (q ? .62 : 1); g.fillStyle = q ? C[1] : C[0]; g.beginPath(); g.ellipse(X + u - (q ? r * .07 : 0), Y + w - (q ? r * .1 : 0), z * 1.2, z, 0, 0, 7); g.fill(); }
      g.restore(); return;
    }
    const t = TREEPT[name];
"""),
])
print('js187 ok')
