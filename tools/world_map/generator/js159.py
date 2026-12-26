# foot bridges: a plank deck as wide as the path, slim rails with posts; bridges that meet share one deck; a track over water never lies on it bare
import sys
f=sys.argv[1]+'/paint.js';p=open(f).read()
a="r.br.forEach((b, i) => b.t ? crossing(b, r) : r.c !== 'trail' && bridge(b, rw(r), r, (r.pr || [])[i]));"
if a in p:
    p=p.replace(a,"r.br.forEach((b, i) => b.t ? crossing(b, r) : CARS[r.c] || r.n === '红栏桥' || k < .7 ? r.c !== 'trail' && bridge(b, rw(r), r, (r.pr || [])[i]) : foot.push([b, r])); footdecks(foot);")
    i=p.rindex("for (const r of list)",0,p.index("foot.push([b, r])"));p=p[:i]+"const foot = []; "+p[i:]
    p=p.replace("  function bridge(b, w, r, high) {","""  /** wooden decks for people: all shades, then all rails, then all planks, so that two decks that meet become one */
  function footdecks(F) {
    const hw = r => Math.min(r.w, r.c === 'trail' ? 2.2 : 3.4) / 2 + .15;
    for (const [b, r] of F) castdeck(b, .9, 1, (hw(r) * 2 + .5) * k, 'rgba(38,40,50,.22)');
    for (const [b, r] of F) { g.beginPath(); poly(b); stroke('#5f4630', (hw(r) * 2 + .56) * k, null, 'butt'); }
    if (k > 2.4) for (const [b, r] of F) { const h = hw(r) + .3; g.fillStyle = '#4d3826'; along(b, 2.4, (x, y, dx, dy) => { for (const s of [-1, 1]) { g.save(); g.translate(tx(x - dy * h * s), ty(y + dx * h * s)); g.rotate(Math.atan2(dy, dx)); g.fillRect(-.17 * k, -.17 * k, .34 * k, .34 * k); g.restore(); } }); }
    for (const [b, r] of F) { g.beginPath(); poly(b); stroke('#c69c69', hw(r) * 2 * k, null, 'butt'); }
    if (k > 2.4) for (const [b, r] of F) { const h = hw(r); g.beginPath(); along(b, k > 5 ? .46 : .92, (x, y, dx, dy) => { g.moveTo(tx(x - dy * h), ty(y + dx * h)); g.lineTo(tx(x + dy * h), ty(y - dx * h)); }); stroke('rgba(92,62,36,.42)', Math.max(.5, k * .055), null, 'butt'); }
  }
  function bridge(b, w, r, high) {""")
    open(f,'w').write(p)
