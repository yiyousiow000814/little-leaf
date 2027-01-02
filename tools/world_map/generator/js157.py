# the drawing of a road over the railway: the deck is the surface of the road itself. python3 js157.py SITE_DIR
import sys
D=sys.argv[1]+'/';p=open(D+'paint.js').read();w=open(D+'world.js').read()
if 'r.od' not in w:
    a="ov: (r.ov || []).map(a => dec(a, 10)),";assert w.count(a)==1;w=w.replace(a,a+" od: r.od ? polys(r.od.flat()) : null, op: (r.op || []).map(a => dec(a, 10)),")
if 'r.od' not in p:
    a="    for (const r of list) for (const b of r.ov) { const w = rw(r);";assert p.count(a)==1
    p=p.replace(a,"""    const dk = k > 1.2 ? list.filter(r => r.od && r.od.length) : [];
    if (dk.length) {
      const O = () => { g.beginPath(); for (const r of dk) for (const q of r.od) for (const c of q.r) poly(c, true); };
      g.save(); g.beginPath(); g.rect(-9, -9, PX + 18, PX + 18); for (const r of dk) for (const q of r.od) for (const c of q.r) poly(c, true); g.clip('evenodd'); for (const r of dk) for (const b of r.ov) castdeck(b, 2.2, 2.6, rw(r) + k * 3, 'rgba(38,40,58,.28)'); g.restore();
      O(); g.fillStyle = '#d4d3cb'; g.fill(); g.save(); O(); g.clip(); surface(); g.restore();
      for (const r of dk) for (const l of r.op) { g.save(); g.translate(k * .3, k * .36); g.beginPath(); poly(l, false); stroke('rgba(40,36,48,.25)', k * .8, null, 'butt'); g.restore(); g.beginPath(); poly(l, false); stroke('#6b5a48', k * .95, null, 'butt'); g.beginPath(); poly(l, false); stroke('#ddd3bf', k * .5, null, 'butt'); if (k > 5) { g.beginPath(); poly(l, false); stroke('rgba(90,76,60,.5)', k * .5, [k * .06, k * 1.44], 'butt'); } }
    }
    for (const r of list) if (!dk.includes(r)) for (const b of r.ov) { const w = rw(r);""",1)
open(D+'paint.js','w').write(p);open(D+'world.js','w').write(w)
