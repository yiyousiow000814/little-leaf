# cliffs instead of a beach where the shore is steep: no sand, a face of rock with ledges, boulders at its foot
import sys
d=sys.argv[1];f=d+'/world.js';p=open(f).read()
if 'W.cliff' not in p:
    a="W.nav = J.nav || [];";assert p.count(a)==1
    p=p.replace(a,a+" W.cliff = (J.cliff || []).map(p => ({ p, b: bbox(p) }));");open(f,'w').write(p)
f=d+'/paint.js';p=open(f).read()
if 'cliffFace' not in p:
    a="        if (!fades.length) beach();";assert p.count(a)==1
    p=p.replace(a,"        const cl = (World.cliff || []).filter(c => c.b[0] < x1 + 40 && c.b[2] > x0 - 40 && c.b[1] < y1 + 40 && c.b[3] > y0 - 40), line = c => { g.moveTo(tx(c.p[0]), ty(c.p[1])); for (let i = 2; i < c.p.length; i += 2) g.lineTo(tx(c.p[i]), ty(c.p[i + 1])); };\n        const cliffCut = () => { if (!cl.length) return; g.save(); g.globalCompositeOperation = 'destination-out'; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); cl.forEach(line); stroke('#000', k * 36); g.restore(); };\n        if (!fades.length && !cl.length) beach();")
    a="g = sandc.getContext('2d'); beach(); g.globalCompositeOperation";assert p.count(a)==1
    p=p.replace(a,"g = sandc.getContext('2d'); beach(); cliffCut(); g.globalCompositeOperation")
    a="          g = main; g.drawImage(sandc, 0, 0);\n        }";assert p.count(a)==1
    p=p.replace(a,a+"\n        cliffFace(cl, line, x0, y0, x1, y1);")
    a="  function shoreWalk(a, x1, y1) {";assert p.count(a)==1
    p=p.replace(a,"""  /** the rock face of a sea cliff, seen from above: dark foot, lit ledges, cracks across, turf hanging over the top */
  function cliffFace(cl, line, x0, y0, x1, y1) {
    if (!cl.length) return;
    g.save(); g.lineJoin = 'round'; g.lineCap = 'round';
    for (const [w, c] of [[25, 'rgba(96,110,64,.20)'], [21, 'rgba(120,112,92,.55)'], [18, '#a79c88'], [13.5, '#938877'], [8.5, '#80766a'], [4, '#696157']]) { g.beginPath(); cl.forEach(line); stroke(c, k * w); }
    if (k > .3) {                                            // the rim is ragged: spurs of rock run up into the turf
      const each = (S, f) => { for (const c of cl) { let acc = 0; for (let i = 2; i < c.p.length; i += 2) { const ax = c.p[i - 2], ay = c.p[i - 1], L = Math.hypot(c.p[i] - ax, c.p[i + 1] - ay); if (L < .01) continue; const ux = (c.p[i] - ax) / L, uy = (c.p[i + 1] - ay) / L; for (; acc < L; acc += S) { const x = ax + ux * acc, y = ay + uy * acc; if (x > x0 - 20 && x < x1 + 20 && y > y0 - 20 && y < y1 + 20) f(x, y, ux, uy, Ground.hash(Math.round(x * 2), Math.round(y * 2), 41), Ground.hash(Math.round(x * 2), Math.round(y * 2), 42)); } acc -= L; } } };
      for (const [col, o, q] of [['rgba(120,112,92,.5)', 9.2, 1], ['#a79c88', 7.2, 1], ['#938877', 4.6, .8]]) { g.beginPath(); each(4.2, (x, y, u, v, h, h2) => { for (const s of [1, -1]) { const n = o + h * 4.2 * q, r = (1.3 + h2 * 3) * q, X = tx(x - v * s * n), Y = ty(y + u * s * n); g.moveTo(X + r * k * 1.5, Y); g.ellipse(X, Y, r * k * 1.5, r * k, Math.atan2(v, u) + (h2 - .5), 0, 7); } }); g.fillStyle = col; g.fill(); }
    }
    if (k > .7) {
      const S = 3.2; g.beginPath(); const lit = [], rocks = [];
      for (const c of cl) { let acc = 0; for (let i = 2; i < c.p.length; i += 2) {
        const ax = c.p[i - 2], ay = c.p[i - 1], bx = c.p[i], by = c.p[i + 1], L = Math.hypot(bx - ax, by - ay); if (L < .01) continue; const ux = (bx - ax) / L, uy = (by - ay) / L;
        for (; acc < L; acc += S) { const x = ax + ux * acc, y = ay + uy * acc; if (x < x0 - 14 || x > x1 + 14 || y < y0 - 14 || y > y1 + 14) continue;
          const h = Ground.hash(Math.round(x * 3), Math.round(y * 3), 31), h2 = Ground.hash(Math.round(x * 3), Math.round(y * 3), 32), n0 = 1 + h * 3, n1 = n0 + 3 + h2 * 5;
          for (const s of [1, -1]) { const nx = -uy * s, ny = ux * s, sk = (h2 - .5) * 2.4; g.moveTo(tx(x + nx * n0), ty(y + ny * n0)); g.lineTo(tx(x + nx * (n0 + n1) / 2 + ux * sk), ty(y + ny * (n0 + n1) / 2 + uy * sk)); g.lineTo(tx(x + nx * n1), ty(y + ny * n1)); if (h > .45) lit.push([x + nx * (4.5 + h2 * 4), y + ny * (4.5 + h2 * 4), ux, uy, 1.2 + h * 2]); if (h2 > .72) rocks.push([x + nx * 1.4, y + ny * 1.4, .7 + h * 1.1]); } }
        acc -= L; } }
      stroke('rgba(66,58,50,.34)', Math.max(.6, k * .28)); g.beginPath(); for (const [x, y, u, v, l] of lit) { g.moveTo(tx(x - u * l), ty(y - v * l)); g.lineTo(tx(x + u * l), ty(y + v * l)); } stroke('rgba(222,212,190,.55)', Math.max(.6, k * .5));
      g.beginPath(); for (const [x, y, r] of rocks) { g.moveTo(tx(x) + r * k, ty(y)); g.ellipse(tx(x), ty(y), r * k, r * k * .8, x, 0, 7); } g.fillStyle = '#8d8375'; g.fill(); stroke('rgba(60,54,48,.4)', Math.max(.5, k * .15));
    }
    g.restore();
  }
"""+a);open(f,'w').write(p)
print('js169')
