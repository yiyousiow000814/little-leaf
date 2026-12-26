# js161: piers that touch are one structure: no frame across a joint, the wide walkway goes through, small ones run up to it
import sys
p=sys.argv[1]+'/paint.js';s=open(p,encoding='utf8').read()
a="for (const a of ar) if (a.dk) dock(a, x1, y1); else if (a.k === 'pier'"
i=s.index(a);j=s.index('\n',i)
new="for (const a of ar) if (a.dk) dock(a, x1, y1); piers(ar, x1, y1);"
s=s[:i]+new+s[j:]
fn='''  // piers, moles and dams: joined ones look like one structure
  function piers(ar, x1, y1) {
    const size = a => { if (a.pz === undefined) { let v = 0; const r = a.ps[0].r[0]; const n = r.length; if (typeof r[0] === 'number') for (let i = 0; i < n; i += 2) { const j = (i + 2) % n; v += r[i] * r[j + 1] - r[j] * r[i + 1]; } else for (let i = 0; i < n; i++) { const q = r[(i + 1) % n]; v += r[i][0] * q[1] - q[0] * r[i][1]; } a.pz = Math.abs(v / 2); } return a.pz; };
    const P = ar.filter(a => !a.dk && (a.k === 'pier' || a.k === 'mole' || a.k === 'dam')).sort((a, b) => size(a) - size(b) || a.b[0] - b.b[0]); if (!P.length) return;
    const D = ar.filter(d => d.k === 'deck' || d.k === 'quay'), hit = (a, d) => a.b[0] < d.b[2] && a.b[2] > d.b[0] && a.b[1] < d.b[3] && a.b[3] > d.b[1];
    const keep = a => { g.save(); if (a.k === 'dam') return; for (const d of D) if (hit(a, d)) { g.beginPath(); g.rect(-60, -60, g.canvas.width + 120, g.canvas.height + 120); rings(d.ps); g.clip('evenodd'); } };
    for (const a of P) { keep(a); g.translate(k * 1.1, k * 1.3); g.beginPath(); rings(a.ps); g.fillStyle = 'rgba(20,50,70,.25)'; g.fill(); g.restore(); }
    for (const a of P) { keep(a); g.beginPath(); rings(a.ps); stroke(a.k === 'pier' ? '#7f5a30' : '#77705f', Math.max(1, k * .5)); g.restore(); }
    for (const a of P) { keep(a); g.beginPath(); rings(a.ps); g.fillStyle = AREA[a.k]; g.fill('evenodd'); if (a.k !== 'dam') pave(a, x1, y1); g.restore(); }
  }
'''
m="  function dock(a, x1, y1) {";assert s.count(m)==1
s=s.replace(m,fn+m);open(p,'w',encoding='utf8').write(s);print('js161 ok')
