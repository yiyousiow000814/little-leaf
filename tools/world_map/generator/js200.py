# js200: the ancient tree's roots as designed on 29 Dec (W['bt']['rt']), and 16 places where a path runs through below a root
import sys
p=sys.argv[1]
def ed(f,L):
    s=open(p+'/'+f,encoding='utf8').read()
    for a,b in L: assert s.count(a)==1,(f,a[:60],s.count(a));s=s.replace(a,b)
    open(p+'/'+f,'w',encoding='utf8').write(s)
ed('world.js',[("skip: J.bt.skip, lv:","skip: J.bt.skip, rt: J.bt.rt, tu: J.bt.tu, lv:")])
ed('bigtree.js',[("  const bb = p =>","""  /** no root ends in a flat cut: near the trunk it runs on into it, farther out it thins out on the root it belongs to */
  function joined(p) {
    const a = p[0], d = Math.hypot(a[0] - T.x, a[1] - T.y), o = []; if (d < 85) return p;
    if (d < 235) { for (let q = 70; q < d - 9; q += 18) o.push([T.x + (a[0] - T.x) * q / d, T.y + (a[1] - T.y) * q / d, a[2]]); return o.concat(p); }
    const b = p[1], l = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, L = a[2] * .9; for (const [t, w] of [[1, .12], [.85, .45], [.6, .72], [.3, .92]]) o.push([a[0] + (a[0] - b[0]) / l * L * t, a[1] + (a[1] - b[1]) / l * L * t, a[2] * w]); return o.concat(p);
  }
  const bb = p =>"""),("    roots = [...roots.filter(","    if (bt.rt) { T.tu = (bt.tu || []).map(p => ({ p, b: bb(p) })); roots = bt.rt.map(joined).map(p => ({ p, o: outline(p), b: bb(p).map((v, i) => v + (i < 2 ? -30 : 30)) })); limbs = limbs.map(p => ({ p, o: outline(p), b: bb(p) })); } else roots = [...roots.filter("),
("; limbs = limbs.map(p => ({ p, o: outline(p), b: bb(p) }));\n    clumps","; if (!bt.rt) limbs = limbs.map(p => ({ p, o: outline(p), b: bb(p) }));\n    clumps"),
("  function trunk(g, k, X, Y) {\n","  function trunk(g, k0, X0, Y0) {\n    const u = T.tu ? 1.85 : 1, k = k0 * u, X = T.x - (T.x - X0) / u, Y = T.y - (T.y - Y0) / u;      // the new trunk is 1.85 times as wide\n"),("      if (k > 1.2) for (let i = 0; i < 64; i++)","      if (k > 1.2 && !T.tu) for (let i = 0; i < 64; i++)"),("T.x + 80 > X && T.x - 80 < x1 && T.y + 80 > Y && T.y - 80 < y1","T.x + 130 > X && T.x - 130 < x1 && T.y + 130 > Y && T.y - 130 < y1"),
("    if (k > .25) {\n","""    if (k > .5) for (const t of T.tu || []) {                 // the root is whole, the path goes through below it
      if (!hits(t.b, X - 8, Y - 8, x1 + 8, y1 + 8)) continue; const L = () => { g.beginPath(); t.p.forEach((q, i) => i ? g.lineTo((q[0] - X) * k, (q[1] - Y) * k) : g.moveTo((q[0] - X) * k, (q[1] - Y) * k)); };
      g.save(); g.beginPath(); poly(g, outline(t.p.map(q => [q[0], q[1], 7])), k, X, Y); g.clip(); wood(g, roots, k, X, Y, x1, y1, false); g.restore();
      g.save(); g.lineCap = 'butt'; g.setLineDash([2.2 * k, 1.8 * k]); L(); g.lineWidth = Math.max(1, 1.5 * k); g.strokeStyle = 'rgba(240,222,180,.6)'; g.stroke(); g.restore();
      for (const [a, b] of [[t.p[0], t.p[1]], [t.p[t.p.length - 1], t.p[t.p.length - 2]]]) { const d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / d * 2.9, ny = (b[0] - a[0]) / d * 2.9; g.beginPath(); g.moveTo((a[0] + nx - X) * k, (a[1] + ny - Y) * k); g.lineTo((a[0] - nx - X) * k, (a[1] - ny - Y) * k); g.lineCap = 'round'; g.lineWidth = Math.max(1, .9 * k); g.strokeStyle = '#4a3524'; g.stroke(); }
    }
    if (k > .25) {
""")])
ed('paint.js',[("    BigTree.ground(g, k, x0, y0, x1, y1);\n","    BigTree.ground(g, k, x0, y0, x1, y1); if (k > .3) for (const a of ar) if (a.k === 'glowpool') glowpool(a, x1, y1);      // the strands go over the pool high up: the pool stays in sight\n")])
