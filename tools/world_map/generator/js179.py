# js179: the high buildings of 星川 drawn step by step (tiers.js of the design), and the big street pieces
import sys
d=sys.argv[1];p=d+'/world.js';s=open(p,encoding='utf8').read();a="for (const i of J.gear || []) W.blds[i].gear = 1;";assert s.count(a)==1
s=s.replace(a,a+" for (const [i, t, e] of J.tier || []) { const b = W.blds[i], x = [], y = []; let z = 0; if (t) { b.tier = { id: t.i, 外墙: t.c, 顶: t.t, tiers: t.p.map(q => ({ poly: q[0], z0: q[1], z1: q[2], hole: q[3] || undefined, rect: q[4] })) }; for (const q of t.p) { z = Math.max(z, q[2]); for (const p of q[0]) { x.push(p[0]); y.push(p[1]); } } } if (e) { b.deco = e; for (const q of e) for (const p of q[1]) { x.push(p[0]); y.push(p[1]); } } const h = 3 + z * .26; b.b = [Math.min(b.b[0], ...x) - 1, Math.min(b.b[1], ...y) - 1, Math.max(b.b[2], Math.max(...x) + h), Math.max(b.b[3], Math.max(...y) + h)]; }");open(p,'w',encoding='utf8').write(s)
p=d+'/paint.js';s=open(p,encoding='utf8').read();a="  function buildings(list) {\n";assert s.count(a)==1
T=open('/tmp/bt/tiers.js',encoding='utf8').read()
s=s.replace(a,'  '+T.replace('\n','\n  ')+r"""
  // one shadow for all steps of a tower: each step swept from its foot to its top
  function tierShadow(B) {
    const area = q => { let z = 0; for (let i = 0; i < q.length; i++) { const u = q[i], v = q[(i + 1) % q.length]; z += u[0] * v[1] - v[0] * u[1]; } return z; }, put = q => { if (area(q) < 0) q = q.slice().reverse(); q.forEach((p, i) => i ? g.lineTo(tx(p[0]), ty(p[1])) : g.moveTo(tx(p[0]), ty(p[1]))); g.closePath(); }, o = z => z <= 0 ? 0 : .9 + z * .23;
    g.fillStyle = 'rgba(48,38,56,.30)'; g.beginPath();
    for (const b of B) for (const t of b.tier.tiers) { const a = o(t.z0 < 3.5 ? 0 : t.z0), e = o(t.z1), P = t.poly.map(p => [p[0] + a, p[1] + a * 1.1]), Q = t.poly.map(p => [p[0] + e, p[1] + e * 1.1]); put(P); put(Q); P.forEach((p, i) => { const j = (i + 1) % P.length; put([p, P[j], Q[j], Q[i]]); }); }
    g.fill('nonzero');
  }
  // the big things of the streets seen from above: what stands, what hangs, the ropes
  function deco(L) {
    const face = (P, f, w) => { g.beginPath(); P.forEach((p, i) => i ? g.lineTo(tx(p[0]), ty(p[1])) : g.moveTo(tx(p[0]), ty(p[1]))); g.closePath(); if (f) { g.fillStyle = f; g.fill(); } if (w) { g.strokeStyle = w; g.lineWidth = Math.max(.6, .1 * k); g.stroke(); } }, disc = (x, y, r, f, w) => { g.beginPath(); g.arc(tx(x), ty(y), Math.max(.3, r * k), 0, 7); if (f) { g.fillStyle = f; g.fill(); } if (w) { g.strokeStyle = w; g.lineWidth = Math.max(.5, .1 * k); g.stroke(); } };
    const line = (P, c, w) => { g.beginPath(); P.forEach((p, i) => i ? g.lineTo(tx(p[0]), ty(p[1])) : g.moveTo(tx(p[0]), ty(p[1]))); g.strokeStyle = c; g.lineWidth = Math.max(.5, w * k); g.stroke(); };
    for (const d of L) if (d[0] === 'b') { line(d[1].map(p => [p[0] + 1.6, p[1] + 1.8]), 'rgba(48,38,56,.25)', d[4]); line(d[1], '#5f7a86', d[4]); line(d[1], '#eef3f4', d[4] - .5); line(d[1], '#bfe0ea', d[4] * .55); }
    if (k < 2) return;
    for (const d of L) if (d[0] === 'l') {
      const [a, b] = d[1], n = Math.hypot(b[0] - a[0], b[1] - a[1]), at = t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], u = [-(b[1] - a[1]) / n, (b[0] - a[0]) / n];
      if (/五线谱/.test(d[2])) { for (let i = -2; i < 3; i++) line([a, b].map(p => [p[0] + u[0] * i * .28, p[1] + u[1] * i * .28]), '#4a4038', .05); for (let i = 1; i < 9; i++) { const p = at(i / 9), s = ((i * 7 + (n * 10 | 0)) % 5 - 2) * .28; disc(p[0] + u[0] * s, p[1] + u[1] * s, .24, ['#3c4450', '#c65f4a', '#3c4450'][i % 3]); } continue; }
      line([a, b], 'rgba(60,46,40,.75)', .07);
      if (/面具/.test(d[2])) for (let i = 1, m = n / 2.2 | 0; i <= m; i++) { const p = at(i / (m + 1)); disc(p[0] + .25, p[1] + .3, .4, 'rgba(48,38,56,.25)'); disc(p[0], p[1], .4, ['#d79a55', '#8fa968', '#c9704f', '#e6cf9c'][(i + (a[0] | 0)) % 4], '#6b4a34'); }
      if (/灯笼/.test(d[2])) for (let i = 1, m = n / 1.7 | 0; i <= m; i++) { const p = at(i / (m + 1)); disc(p[0], p[1], .34, ['#f3b45c', '#f7dd9a', '#e9836a'][i % 3], '#8a5a34'); }
    }
    for (const d of L.filter(d => d[0] === 'p').sort((a, b) => a[3] - b[3])) {
      const P = d[1], n = d[2], c = d[4], xs = P.map(p => p[0]), ys = P.map(p => p[1]), x = (Math.min(...xs) + Math.max(...xs)) / 2, y = (Math.min(...ys) + Math.max(...ys)) / 2, w = Math.max(...xs) - Math.min(...xs), h = Math.max(...ys) - Math.min(...ys), m = Math.min(w, h), ax = Math.hypot(P[1][0] - P[0][0], P[1][1] - P[0][1]), ay = Math.hypot(P[2][0] - P[1][0], P[2][1] - P[1][1]), I = (u, v) => [P[0][0] + (P[1][0] - P[0][0]) * u + (P[3][0] - P[0][0]) * v, P[0][1] + (P[1][1] - P[0][1]) * u + (P[3][1] - P[0][1]) * v], cell = (a, b, e, f, F, W) => face([I(a, b), I(e, b), I(e, f), I(a, f)], F, W), s = Math.min(1.6, .25 + d[3] * .1);
      if (/灯泡|耳机|舞台/.test(n)) disc(x + s, y + s * 1.1, /耳机/.test(n) ? 0 : m / 2, 'rgba(48,38,56,.24)'); else face(P.map(p => [p[0] + s, p[1] + s * 1.1]), 'rgba(48,38,56,.24)');
      if (n === '大灯泡') { disc(x, y, m / 2, c, '#c9973f'); disc(x, y, m * .3, '#fff6d2'); disc(x, y, m * .13, '#d8a94e', '#8a6a34'); }
      else if (n === '小舞台（先空着）') { disc(x, y, m / 2, '#cdbf9f', '#8a7a5c'); disc(x, y, m * .38, c, '#a99a78'); }
      else if (n === '大耳机') { line(Array.from({ length: 13 }, (_, i) => [x - w * .42 + w * .84 * i / 12, y - h * .12 - Math.sin(i / 12 * Math.PI) * h * .1]), '#2b313b', .9); line(Array.from({ length: 13 }, (_, i) => [x - w * .42 + w * .84 * i / 12, y - h * .12 - Math.sin(i / 12 * Math.PI) * h * .1]), '#6b7686', .4); for (const q of [-1, 1]) { g.beginPath(); g.ellipse(tx(x + q * w * .42), ty(y), w * .075 * k, h * .46 * k, 0, 0, 7); g.fillStyle = c; g.fill(); g.strokeStyle = '#1f242c'; g.lineWidth = Math.max(.6, .12 * k); g.stroke(); g.beginPath(); g.ellipse(tx(x + q * w * .455), ty(y), w * .028 * k, h * .36 * k, 0, 0, 7); g.fillStyle = '#e08a5a'; g.fill(); } }
      else if (n === '月亮灯') { g.beginPath(); g.ellipse(tx(x), ty(y), w / 2 * k, h / 2 * k, 0, 0, 7); g.fillStyle = c; g.fill(); g.strokeStyle = '#c9a65c'; g.lineWidth = Math.max(.6, .1 * k); g.stroke(); g.beginPath(); g.ellipse(tx(x - w * .1), ty(y - h * .1), w * .2 * k, h * .3 * k, 0, 0, 7); g.fillStyle = '#fffaf0'; g.fill(); }
      else if (n === '面具小摊' || n === '小吃车' || n === '花车') { face(P, c, '#6b4a34'); for (let i = 0; i < 5; i += 2) cell(i / 5, 0, (i + 1) / 5, 1, '#fbf3e0'); if (n === '花车') for (let i = 0; i < 6; i++) { const p = I(.12 + .15 * i, 1); disc(p[0], p[1], .22, ['#e9788a', '#f2c14e', '#b98ad0'][i % 3]); } }
      else if (n === '旅馆门廊') { face(P, c, '#7d2f2c'); cell(.08, .08, .92, .92, null, '#dcb867'); disc(x, y, d[3] > 4 && y > 10273 && y < 10274 ? 1.15 : .3, '#dcb867', '#8f6f34'); }
      else if (n === '三只叠起来的大皮箱') { face(P, '#8a5636', '#54341f'); cell(.06, .08, .9, .88, '#b5774a', '#54341f'); cell(.18, .2, .8, .74, '#d09a66', '#54341f'); cell(.3, .2, .36, .74, '#54341f'); cell(.62, .2, .68, .74, '#54341f'); }
      else if (n === '矮戏台') { face(P, '#c49a6c', '#6b4a34'); const west = w < h; cell(0, 0, 1, .12, c); cell(0, .88, 1, 1, c); disc(x, y, .55, '#e6cf9c', '#6b4a34'); void west; }
      else if (n === '面具墙') { face(P, c, '#5a3d28'); for (let i = 0; i < 7; i++) disc(x - w * .15, y - h * .42 + h * .14 * i, i === 3 ? .55 : .34, ['#d79a55', '#8fa968', '#c9704f'][i % 3], '#5a3d28'); }
      else if (n === '街边钢琴') { face(P, c, '#1c1a19'); const q = I(.5, .85); disc(x, y, .28, '#e0a25a'); void q; }
      else if (n === '一排五个挂钟') for (let i = 0; i < 5; i++) disc(x, y - h * .42 + h * .21 * i, .4, '#fbf6ea', '#a77d33');
      else if (n === '大唱片') { face(P, c, '#15171c'); cell(.4, 0, .6, 1, '#e08a5a'); }
      else if (n === '大收音机') { face(P, c, '#8a4a2c'); cell(.12, .1, .88, .45, '#f4e6cb', '#8a4a2c'); cell(.12, .55, .88, .9, '#c86a42'); }
      else if (n === '大风扇') { face(P, c, '#4c7780'); disc(x, y, m * .42, null, '#eef6f7'); disc(x, y, m * .14, '#eef6f7'); }
      else face(P, c, 'rgba(60,40,30,.6)');
    }
    for (const d of L) if (d[0] === 'o') for (const p of d[1]) { disc(p[0] + .5, p[1] + .55, .16, 'rgba(48,38,56,.3)'); disc(p[0], p[1], .17, '#9a6c42', '#5a3d28'); }
  }
"""+a+r"""    if (list.some(b => b.tier || b.deco)) {
      const B = list.filter(b => b.tier), E = list.filter(b => b.deco); buildings(list.filter(b => !b.tier).map(b => b.deco ? Object.assign(Object.create(Object.getPrototypeOf(b)), b, { deco: null }) : b));
      if (k < .35) { for (const b of B) for (const t of b.tier.tiers) { g.beginPath(); t.poly.forEach((p, i) => i ? g.lineTo(tx(p[0]), ty(p[1])) : g.moveTo(tx(p[0]), ty(p[1]))); g.closePath(); g.fillStyle = t.z1 > 40 ? '#eef2f3' : '#dfe3e3'; g.fill(); } return; }
      tierShadow(B); if (k > 3) for (const b of B) if (b.door) steps(b, 0); for (const b of B) cityTiers(g, tx, ty, k, b.tier); if (k > 3) for (const b of B) if (b.dr && b.dr[1] === 3) steps(b, 1); for (const b of E) deco(b.deco); return;
    }
""");open(p,'w',encoding='utf8').write(s);print('js179 ok')
