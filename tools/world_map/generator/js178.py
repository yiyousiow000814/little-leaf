# js178: big buildings drawn from the layers of their design
import sys
d=sys.argv[1];p=d+'/world.js';s=open(p,encoding='utf8').read();a="for (const i of J.gear || []) W.blds[i].gear = 1;";assert s.count(a)==1
s=s.replace(a,a+" for (const [i, l] of J.big || []) { const b = W.blds[i], x = [], y = []; b.big = l; for (const q of l) for (const p of q.poly || q.pts || q.at) { x.push(p[0]); y.push(p[1]); } b.b = [Math.min(b.b[0], ...x), Math.min(b.b[1], ...y), Math.max(b.b[2], Math.max(...x) + 6), Math.max(b.b[3], Math.max(...y) + 6)]; }");open(p,'w',encoding='utf8').write(s)
p=d+'/paint.js';s=open(p,encoding='utf8').read();a="  function buildings(list) {\n";assert s.count(a)==1
s=s.replace(a,"""  // layers from the lowest to the highest: faces with a shadow of their own height, lines, dots
  function big(b) {
    const path = (P, o = 0) => { g.beginPath(); P.forEach((p, i) => i ? g.lineTo(tx(p[0] + o), ty(p[1] + o)) : g.moveTo(tx(p[0] + o), ty(p[1] + o))); };
    for (const l of b.big) {
      if (l.min && k < l.min) continue;
      if (l.t === '面') { if (l.h) { path(l.poly, Math.min(5, .11 * l.h)); g.closePath(); g.fillStyle = 'rgba(38,52,74,.28)'; g.fill(); } path(l.poly); g.closePath(); g.fillStyle = l.fill; g.fill(); if (l.line && k > .5) { g.strokeStyle = l.line; g.lineWidth = Math.max(.6, (l.lw || .15) * k); g.stroke(); } }
      else if (l.t === '线') { if (k < .5 && l.lw < .5) continue; path(l.pts); g.strokeStyle = l.line; g.lineWidth = Math.max(.4, l.lw * k); g.stroke(); }
      else for (const p of l.at) { if (p[2] * k < .35) continue; g.beginPath(); g.arc(tx(p[0]), ty(p[1]), p[2] * k, 0, 7); g.fillStyle = l.fill; g.fill(); if (l.line) { g.strokeStyle = l.line; g.lineWidth = Math.max(.4, .12 * k); g.stroke(); } }
    }
  }
"""+a+"    if (list.some(b => b.big)) { const B = list.filter(b => b.big); buildings(list.filter(b => !b.big)); if (k > 3) for (const b of B) if (b.door) steps(b, 0); B.sort((p, q) => p.big.length - q.big.length).forEach(big); return; }\n");open(p,'w',encoding='utf8').write(s);print('js178 ok')
