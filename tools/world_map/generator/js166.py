# level crossings: the boards lie as a slab that follows the road, planks along the rails, the rails run through
import sys
f=sys.argv[1]+'/paint.js';p=open(f).read()
if 'xboards' not in p:
    a="rails(World.i_rails.query(x0 - m, y0 - m, x1 + m, y1 + m)); ";assert p.count(a)==1
    p=p.replace(a,a+"xboards(World.i_lines.query(x0 - 6, y0 - 6, x1 + 6, y1 + 6)); ")
    a="  function footdecks(F) {";assert p.count(a)==1
    b=p.rindex("  /** wooden decks for people",0,p.index(a))
    p=p[:b]+"""  /** boards of a level crossing: five points along the track, then the outline of the slab */
  function xboards(L) {
    if (k < 1) return;
    for (const rail of [0, 1]) for (const l of L) { if (l.k !== 'xbd') continue; const c = l.p.slice(0, 10), o = l.p.slice(10), n = c.length;
      g.save(); g.beginPath(); poly(o, true); if (!rail) { g.fillStyle = '#8b7a62'; g.fill(); } g.clip();
      if (!rail && k > 2.2) for (let i = 0, v = -1.8; v < 1.95; v += .45, i++) { if (Math.abs(Math.abs(v) - .72) < .12) continue; g.beginPath(); offset(c, v); stroke(i % 2 ? '#b39b78' : '#a68e6c', .39 * k, null, 'butt'); }
      if (!rail && k > 5) { const dx = c[n - 2] - c[0], dy = c[n - 1] - c[1], D = Math.hypot(dx, dy) || 1; g.beginPath(); for (let i = 0; i < 9; i++) for (const s of [-1.8, -1.35, -.45, 0, .45, 1.35, 1.8]) { const u = (i + (Math.round(s * 20) % 3) * .33) * 2.4, x = c[0] + dx / D * u - dy / D * s, y = c[1] + dy / D * u + dx / D * s; g.moveTo(tx(x + dy / D * .2), ty(y - dx / D * .2)); g.lineTo(tx(x - dy / D * .2), ty(y + dx / D * .2)); } stroke('rgba(70,52,34,.5)', Math.max(.5, k * .05), null, 'butt'); }
      if (rail) for (const s of [-.72, .72]) { g.beginPath(); offset(c, s); stroke('#6d6154', Math.max(1.4, k * .34), null, 'butt'); g.beginPath(); offset(c, s); stroke('#4d4a48', Math.max(1, k * .17), null, 'butt'); }
      g.restore(); if (!rail) { g.beginPath(); poly(o, true); stroke('rgba(74,58,42,.75)', Math.max(.8, k * .1), null, 'butt'); } }
  }
"""+p[b:];open(f,'w').write(p)
print('js166','xboards(World' in p)
