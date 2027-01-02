# js192: 精灵森林: thin aerial roots (most end in the air), the shining pool in seven levels behind roots, trodden paths with river stones
import sys,shutil
p=sys.argv[1]
shutil.copy('/tmp/x/site_src/bigtree.js',p+'/bigtree.js')
def ed(f,L):
    s=open(p+'/'+f,encoding='utf8').read()
    for a,b in L: assert s.count(a)==1,(f,a[:60],s.count(a));s=s.replace(a,b)
    open(p+'/'+f,'w',encoding='utf8').write(s)
ed('world.js',[("pill: J.bt.pill, skip: J.bt.skip }","pill: J.bt.pill, skip: J.bt.skip, lv: (J.bt.lv || []).map(q => ({ z: q[0], ps: [{ r: q[1].map(r => dec(r, 10)) }] })), dam: (J.bt.dam || []).map(d => dec(d, 10)) }")])
ed('bigtree.js',[("      // props: roots that hang from the boughs, reach the ground and hold them up.","      // roots that hang from the boughs. Only a few reach the ground; the others end in the air: a small end with a few hair roots, nothing on the ground\n      if (k > 1) for (const [x, y, r, on] of T.pill) {\n        if (on || x + 8 < X || x - 8 > x1 || y + 8 < Y || y - 8 > y1) continue; const s = x | 0, px = (x - X) * k, py = (y - Y) * k; g.lineCap = 'round';\n        for (let i = 0; i < 5; i++) { const a = H(i, s) * 1.2 + i * 1.2566, d = r * (1.3 + .9 * H(i + 9, s)); g.beginPath(); g.moveTo(px, py); g.quadraticCurveTo(px + Math.cos(a) * d * .6 * k, py + Math.sin(a) * d * .6 * k, px + Math.cos(a + .5) * d * k, py + Math.sin(a + .5) * d * k); g.strokeStyle = 'rgba(148,118,80,.75)'; g.lineWidth = Math.max(.5, k * .13); g.stroke(); }\n        const c = g.createRadialGradient(px - r * .3 * k, py - r * .3 * k, 0, px, py, r * k); c.addColorStop(0, '#b8956a'); c.addColorStop(.7, '#8a6a48'); c.addColorStop(1, '#6a4f37'); g.fillStyle = c; g.beginPath(); g.ellipse(px, py, r * .9 * k, r * .75 * k, H(3, s) * 3, 0, 7); g.fill(); if (k > 2.5) { g.fillStyle = 'rgba(140,172,96,.8)'; g.beginPath(); g.arc(px + r * .3 * k, py + r * .2 * k, r * .22 * k, 0, 7); g.fill(); }\n      }\n      // those on the ground hold the boughs up."),
("      for (const [x, y, r] of T.pill) {\n","      for (const [x, y, r, on] of T.pill) {\n        if (on === 0) continue;\n")])
ed('paint.js',[("  function glowpool(a, x1, y1) {\n","""  function glowpool(a, x1, y1) {
    const L = (World.bt || {}).lv || []; if (L.length) { terraces(a, L, World.bt.dam); return; }
"""),
("  /** channels: grassy banks, then earth,","""  /** seven level waters, each held by a root that has grown across; the lowest shines least, over every root runs a thin fall */
  function terraces(a, L, D) {
    const edge = () => { g.beginPath(); rings(a.ps, true); }, C = ['#7fbfb0', '#6cbab2', '#5ab3b3', '#4eadb2', '#43a5b0', '#3b9cab', '#3493a4'], Z = [...new Set(L.map(q => q.z))].sort((p, q) => p - q);
    edge(); stroke('rgba(150,240,215,.16)', k * 9); edge(); stroke('rgba(108,98,66,.7)', Math.max(1, k * 1.5)); edge(); g.fillStyle = C[3]; g.fill('evenodd'); g.save(); edge(); g.clip();
    for (const q of L) { g.beginPath(); rings(q.ps); const c = C[Z.indexOf(q.z)]; g.fillStyle = c; g.fill(); stroke(c, k * .5); }
    for (const q of L) { g.save(); g.beginPath(); rings(q.ps); g.clip(); g.beginPath(); rings(q.ps); stroke('rgba(203,240,214,.3)', k * 7); g.beginPath(); rings(q.ps); stroke('rgba(222,246,214,.32)', k * 3); g.restore(); }
    for (let i = 0; i < 90; i++) { if (k < .8 && i > 24) break; const x = a.b[0] + (a.b[2] - a.b[0]) * Ground.hash(i, 1, 61), y = a.b[1] + (a.b[3] - a.b[1]) * Ground.hash(i, 2, 61), q = (.25 + .7 * Ground.hash(i, 3, 61)) * k * (.55 + .45 * Math.min(1, (x - a.b[0]) / 60)), b = g.createRadialGradient(tx(x), ty(y), 0, tx(x), ty(y), q * 3.4); b.addColorStop(0, 'rgba(232,255,226,.85)'); b.addColorStop(.25, 'rgba(170,255,226,.42)'); b.addColorStop(1, 'rgba(150,255,226,0)'); g.fillStyle = b; g.beginPath(); g.arc(tx(x), ty(y), q * 3.4, 0, 7); g.fill(); }
    g.restore(); edge(); stroke('rgba(226,240,206,.55)', Math.max(.6, k * .5)); if (k < .4) return;
    g.save(); g.lineCap = g.lineJoin = 'round'; const T = (d, c, w, o) => { g.save(); g.translate((o || 0) * k, (o || 0) * k); g.beginPath(); soft(d); g.lineWidth = w * k; g.strokeStyle = c; g.stroke(); g.restore(); };
    for (const d of D) { T(d, 'rgba(20,60,62,.3)', 2.1, .5); T(d, '#5f4a30', 2.1); T(d, '#94805f', 1.75); T(d, '#ab9670', .7, -.3); if (k > 1.6) { let n = 0; along(d, 2.1, (x, y, dx, dy) => { const h = Ground.hash(x * 7 | 0, y * 7 | 0, 5); n++; if (h < .45) { g.fillStyle = h < .2 ? 'rgba(126,158,84,.9)' : 'rgba(104,140,78,.85)'; g.beginPath(); g.ellipse(tx(x), ty(y), (.5 + h) * k, .42 * k, Math.atan2(dy, dx), 0, 7); g.fill(); } else if (h > .72) { g.beginPath(); for (const o of [-.35, 0, .35]) { g.moveTo(tx(x - dy * 1.1 + dx * o), ty(y + dx * 1.1 + dy * o)); g.lineTo(tx(x + dy * 1.5 + dx * o), ty(y - dx * 1.5 + dy * o)); } stroke('rgba(240,255,248,.8)', k * .16); } }); } }
    g.restore();
  }
  /** channels: grassy banks, then earth,"""),
("(r.pr || [])[i]); }); surface(); }\n","(r.pr || [])[i]); }); surface(); }\n    if (k > .3) stonepath(list);\n"),
("  /** where a highway turns into a street: width and colour","""  /** the paths of 精灵森林: trodden earth with river stones, no slabs */
  const MUD = new Set(['月光小径', '苔径', '萤火小径', '沿池小路', '苔石小径']);
  function stonepath(list) {
    const L = list.filter(r => MUD.has(r.n) && !CARS[r.c]); if (!L.length) return; g.save(); g.lineCap = 'round';
    for (const [c, f] of [['#7d8054', .5], ['#9a9468', 0], ['rgba(178,170,124,.55)', -1.4]]) { g.beginPath(); for (const r of L) soft2(r.p); g.lineWidth = Math.max(1, (L[0].w + f) * k); g.strokeStyle = c; g.stroke(); }
    if (k > 1.8) for (const r of L) along(r.p, .62, (x, y, dx, dy) => { if (x < X0 - 5 || y < Y0 - 5 || (x - X0) * k > PX + 40 || (y - Y0) * k > PX + 40) return; const u = x * 13 | 0, v = y * 13 | 0;
      for (let i = 0; i < 3; i++) { const h = Ground.hash(u, v, 11 + i), o = (Ground.hash(u, v, 31 + i) - .5) * (r.w - .5), q = .13 + .3 * h * h, e = (Ground.hash(u, v, 51 + i) - .5) * .5, X = tx(x - dy * o + dx * e), Y = ty(y + dx * o + dy * e), A = h * 6; if (h < .3 || k < 3 && q < .2) continue;
        g.fillStyle = 'rgba(58,56,36,.35)'; g.beginPath(); g.ellipse(X + k * .05, Y + k * .07, q * 1.12 * k, q * .82 * k, A, 0, 7); g.fill(); g.fillStyle = ['#b4b6a0', '#9aa088', '#c4bfa6'][(h * 97 | 0) % 3]; g.beginPath(); g.ellipse(X, Y, q * k, q * .72 * k, A, 0, 7); g.fill(); } });
    g.restore();
  }
  /** where a highway turns into a street: width and colour""")])
