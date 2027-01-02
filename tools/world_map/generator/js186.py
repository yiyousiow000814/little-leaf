# js186: 海边小镇 (old harbour), 热带岛屿 (shingle roofs, rain tree), 红岩村 (brick vaults, long kilns, saggar walls)
import sys
p=sys.argv[1]
def ed(f,L):
    s=open(p+'/'+f,encoding='utf8').read()
    for a,b in L: assert s.count(a)==1,(f,a[:60],s.count(a));s=s.replace(a,b)
    open(p+'/'+f,'w',encoding='utf8').write(s)
ed('paint.js',[
("      if (n === '扇贝候船厅' || /^(","      if (n === '扇贝候船厅' || /^砖拱屋顶/.test(n) || /^("),
("      else if (n === '石水渠')","""      else if (/^砖拱屋顶/.test(n)) {                            // brick barrels side by side, bright on the crown, dark in the valleys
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
      else if (n === '石水渠')"""),
("      if (n === '扇贝候船厅' || /^砖拱屋顶/.test(n)","      if (n === '扇贝候船厅' || /^(砖拱屋顶|各家搬来|门前晾的网|晒网的木架|小潮灯塔|晒藤条)/.test(n)"),
("      else if (t === 'lowwall' || t === 'mudwall') { if (k < .8) continue;","""      else if (t === 'mudwall' && l.n === '匣钵墙') {            // a low wall of worn-out saggars: round clay boxes piled up, no two rows alike
        if (k < .8) continue; g.save(); g.translate(k * .22, k * .27); path(p); stroke('rgba(48,38,56,.24)', k * .5, null, 'butt'); g.restore(); path(p); stroke('#8a5a42', Math.max(1.1, k * .44), null, 'butt');
        if (k > 4) { let j = 0; for (let i = 0; i + 3 < p.length; i += 2) { const a = [p[i], p[i + 1]], b = [p[i + 2], p[i + 3]], n = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.max(1, Math.round(n / .42)); for (let q = 0; q < m; q++, j++) { const h = Ground.hash(j, Math.round(a[0]), 5), X = a[0] + (b[0] - a[0]) * (q + .5) / m, Y = a[1] + (b[1] - a[1]) * (q + .5) / m; g.beginPath(); g.arc(tx(X), ty(Y), k * (.19 + h * .05), 0, 7); g.fillStyle = ['#b98866', '#a9775a', '#c79a76', '#8f5f48'][h * 4 | 0]; g.fill(); if (k > 9) { g.strokeStyle = 'rgba(84,48,32,.7)'; g.lineWidth = k * .035; g.stroke(); g.beginPath(); g.arc(tx(X), ty(Y), k * .1, 0, 7); g.stroke(); } } } }
      }
      else if (t === 'lowwall' || t === 'mudwall') { if (k < .8) continue;"""),
])
ed('sprites.js',[
("    woodpile: [1.3,","""    raintree: [.5, g => {                                       // one old rain tree: flat and very wide, light falls through between the boughs
      ov(g, 1.6, 1.9, 12.2, 11.2, 'rgba(40,36,48,.13)'); g.strokeStyle = '#6d5138'; g.lineCap = 'round'; for (let i = 0; i < 7; i++) { const a = i * .9 + .3, L = 8 + 2 * Ground.hash(i, 3, 9); g.lineWidth = .8; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * L * .45, Math.sin(a) * L * .45); g.stroke(); g.lineWidth = .4; g.beginPath(); g.moveTo(Math.cos(a) * L * .45, Math.sin(a) * L * .45); g.lineTo(Math.cos(a + .15) * L, Math.sin(a + .15) * L); g.stroke(); } circ(g, 0, 0, .8, '#5f452f');
      const Q = []; for (let i = 0; i < 150; i++) { const a = i * 2.39996, d = 11.3 * Math.sqrt((i + .6) / 150), h = Ground.hash(i, 1, 77); if (Ground.hash(Math.round(Math.cos(a) * d / 2.6), Math.round(Math.sin(a) * d / 2.6), 78) < .17 && d > 2) continue; Q.push([Math.cos(a) * d + (h - .5), Math.sin(a) * d * .95, .95 + h * .55, h]); }
      for (const q of Q) circ(g, q[0] + .35, q[1] + .4, q[2], 'rgba(40,60,34,.3)'); for (const q of Q) circ(g, q[0], q[1], q[2], ['#5f9150', '#6c9f58', '#7aad62', '#558547'][q[3] * 4 | 0]); for (const q of Q) circ(g, q[0] - .25, q[1] - .3, q[2] * .5, 'rgba(176,208,128,.4)'); }],
    woodpile: [1.3,"""),
])
print('js186 ok')
