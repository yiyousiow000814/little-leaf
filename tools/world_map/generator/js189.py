# js189: 枫林城 (palace of five gables, bell tower, drying frames of the dyers) and 白鹤城 (white towers with a landing and a long roof)
import sys
p=sys.argv[1]
def ed(f,L):
    s=open(p+'/'+f,encoding='utf8').read()
    for a,b in L: assert s.count(a)==1,(f,a[:60],s.count(a));s=s.replace(a,b)
    open(p+'/'+f,'w',encoding='utf8').write(s)
ed('paint.js',[("      if (d[5]) { shell(P, c, d[5], x, y, m, face, line, disc); continue; }","""      if (d[5]) { shell(P, c, d[5], x, y, m, face, line, disc); continue; }
      if (n === '并排的山墙屋顶' || n === '两头扬起的长屋顶') {      // two slopes and a pale ridge; the long roof of the towers is narrow in the middle, its ends rise
        const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), up = n[0] === '两', e = up ? .16 : 0, M = [[0, 0], [.5, e], [1, 0]], lo = M.map(q => A(q[0], q[1])), hi = M.map(q => A(q[0], 1 - q[1])), side = (Q, f) => face(Q, tint(c, f));
        side([...lo, A(1, .5), A(0, .5)], 1.12); side([...hi, A(1, .5), A(0, .5)], .86);
        if (k > 3) for (let i = 1, N = Math.max(6, Math.round(Math.max(ax, ay) / 1.1)); i < N; i++) line([A(i / N, e * (1 - Math.abs(i / N * 2 - 1)) + .03), A(i / N, 1 - e * (1 - Math.abs(i / N * 2 - 1)) - .03)], 'rgba(34,40,66,.22)', .06);
        line([A(0, .5), A(1, .5)], '#f4efe4', up ? .3 : .4); face([...lo, ...hi.slice().reverse()], null, 'rgba(40,42,62,.7)'); if (up) for (const u of [.02, .98]) { const q = A(u, .5); disc(q[0], q[1], .28, '#fbfaf6'); } continue;
      }
      if (n === '八面的尖瓦顶') { P.forEach((p, i) => { const q = P[(i + 1) % P.length], a = Math.atan2((p[1] + q[1]) / 2 - y, (p[0] + q[0]) / 2 - x); face([p, q, [x, y]], tint(c, 1 - .2 * Math.cos(a - .8))); }); for (const r of [.72, .44]) for (let i = 0; i < P.length; i++) { const f = z => [x + (z[0] - x) * r, y + (z[1] - y) * r]; line([f(P[i]), f(P[(i + 1) % P.length])], 'rgba(34,40,66,.3)', .12); } P.forEach(p => line([p, [x, y]], '#e9e4d8', .16)); disc(x, y, .5, '#e0b04a'); continue; }
      if (n === '晾布的高架') {                                 // four posts, long cloths hanging between them, a small roof on top: one looks down between the cloths
        line([P[0], P[1], P[2], P[3], P[0]], c, .26); const C = ['#e2603f', '#f0a23c', '#3f6fa8', '#c93f45', '#5d8f63'], j = Math.abs(Math.round(x * 3 + y)) % 5; for (let i = 0; i < 4; i++) { const v = .14 + i * .24; line([I(.07, v), I(.93, v)], C[(i + j) % 5], .42); line([I(.07, v + .05), I(.93, v + .05)], 'rgba(255,248,230,.45)', .08); }
        face([I(.26, .26), I(.74, .26), I(.74, .5), I(.26, .5)], '#7383a2'); face([I(.26, .5), I(.74, .5), I(.74, .74), I(.26, .74)], '#56678a'); line([I(.26, .5), I(.74, .5)], '#f4efe4', .16); P.forEach(q => disc(q[0], q[1], .24, '#5a3a2e')); continue;
      }""")])
print('js189 ok')
