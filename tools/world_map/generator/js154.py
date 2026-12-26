# changes of the drawing programs that go with list154 (drives, dropped kerbs, roofs over places). python3 js154.py SITE_DIR
import sys
D=sys.argv[1]+'/';p=open(D+'paint.js').read();s=open(D+'sprites.js').read()
if 'function drive(' not in p:
    p=p.replace("""      if (a.k === 'gravelc') {""","""      if (a.k[0] === 'd' && DRV[a.k]) { drive(a, x1, y1); continue; }
      if (a.k === 'gravelc') {""",1)
    p=p.replace("""  /** pavement slabs, always square to the map""","""  // ---- the way of a house for its car, and the path to its door: the ground, the joints, the edge
  const DRV = { dvg: ['#d6c9aa', '#ddd0b4', '#cbbd9d'], dvb: ['#c79a7c', '#bd8c74', '#c9a489'], dvf: ['#cfc6b2', '#c6bda9', '#d6ccb6'], dvc: ['#c9c6bc', '#c2c1ba', '#d0ccc0'], dvd: ['#aeb0ae', '#b6b3ab', '#a7aaab'], dvs: ['#bcb09b', '#b3a996', '#c3b59d'], dvp: ['#dfe2e2', '#d8dcdd', '#e4e4df'], dve: ['#d2b78a', '#cbb084', '#d8be94'], dvl: ['#b5d192', '#aeca8a', '#bcd49a'] };
  function drive(a, x1, y1) {
    if (k < .7) return; const cx = (a.b[0] + a.b[2]) / 2, cy = (a.b[1] + a.b[3]) / 2, h = Ground.hash(cx * 3 | 0, cy * 3 | 0, 51), t = a.k[2], col = DRV[a.k][(h * 3) | 0], E = { g: '#a99b7a', b: '#94705a', f: '#a09680', c: '#a3a096', d: '#8b8e8d', s: '#92866f', p: '#b4babd', e: '#b0966a', l: '#8fb06a' }[t];
    g.beginPath(); rings(a.ps); g.fillStyle = col; g.fill();
    if (k > 3.2 && t !== 'l') {
      clipArea(a); const c = Math.cos(a.a || 0), s = Math.sin(a.a || 0), r = Math.hypot(a.b[2] - a.b[0], a.b[3] - a.b[1]) / 2 + .5, L = (u0, v0, u1, v1) => { g.moveTo(tx(cx + u0 * c - v0 * s), ty(cy + u0 * s + v0 * c)); g.lineTo(tx(cx + u1 * c - v1 * s), ty(cy + u1 * s + v1 * c)); }, H = (i, j, n) => Ground.hash(i + 900 | 0, j + (h * 999 | 0), n);
      if (t === 'g' || t === 'e') { g.restore(); dots(a, x1, y1, t === 'g' ? '#bfb08e' : '#b99a69', .62, .11); dots(a, x1, y1, t === 'g' ? '#e6dcc4' : '#e3cda4', .83, .1); clipArea(a); g.beginPath(); for (const v of [-.78, .78]) L(-r, v, r, v); stroke('rgba(120,98,60,.10)', k * .55, null, 'butt'); }
      else if (t === 'c' || t === 'd') { g.beginPath(); for (let u = -r; u < r; u += 1.5) L(u, -r, u, r); L(-r, 0, r, 0); stroke('rgba(90,88,80,.28)', Math.max(.6, k * .05), null, 'butt'); if (t === 'd') { g.beginPath(); for (let u = -r + .75; u < r; u += 1.5) L(u, -r, u, r); stroke('rgba(255,255,255,.10)', k * .7, null, 'butt'); } }
      else { const q = t === 'b' ? [.24, .5] : t === 's' ? [.34, .42] : t === 'p' ? [.8, 1.1] : [.62, .95]; if (k * q[0] > 2.6) { for (let i = 0, u = -r; u < r; u += q[0], i++) for (let j = 0, v = -r + (i % 2 ? q[1] / 2 : 0); v < r; v += q[1], j++) { const z = H(i, j, 52); if (z < .36) { g.fillStyle = z < .18 ? 'rgba(255,248,230,.20)' : 'rgba(70,52,34,.10)'; g.beginPath(); g.moveTo(tx(cx + u * c - v * s), ty(cy + u * s + v * c)); for (const [m, n] of [[q[0], 0], [q[0], q[1]], [0, q[1]]]) g.lineTo(tx(cx + (u + m) * c - (v + n) * s), ty(cy + (u + m) * s + (v + n) * c)); g.fill(); } } }
        if (k * q[0] > 1.8) { g.beginPath(); for (let i = 0, u = -r; u < r; u += q[0], i++) { L(u, -r, u, r); for (let v = -r + (i % 2 ? q[1] / 2 : 0); v < r; v += q[1]) L(u, v, u + q[0], v); } stroke(t === 'p' ? 'rgba(120,132,140,.30)' : 'rgba(84,66,46,.26)', Math.max(.5, k * .035), null, 'butt'); } }
      g.beginPath(); rings(a.ps); stroke(E, k * .42); g.beginPath(); rings(a.ps); stroke(col, k * .3); if (k > 6) { g.beginPath(); rings(a.ps); stroke('rgba(80,64,44,.28)', k * .3, [k * .04, k * .4], 'butt'); } g.restore();
    } else if (t === 'l' && k > 3) dots(a, x1, y1, '#93bd6f', .9, .16);
    if (t !== 'l') { g.beginPath(); rings(a.ps); stroke(E, Math.max(.5, k * .07)); }
  }
  /** pavement slabs, always square to the map""",1)
i0=s.index("      const drop = w => g =>");i1=s.index("      O.dropk = [1, drop(3.4)]")
s=s[:i0]+"""      // the pavement runs on; only the kerb is let down, with a sloping stone at each end
      const drop = w => g => { for (const e of [-1, 1]) { g.fillStyle = 'rgba(96,84,66,.13)'; g.beginPath(); g.moveTo(-1.46, e * w / 2); g.lineTo(-1.46, e * (w / 2 + .75)); g.lineTo(-.95, e * w / 2); g.fill(); g.fillStyle = '#cfc6b3'; g.beginPath(); g.moveTo(-1.5, e * w / 2); g.lineTo(-1.5, e * (w / 2 + .8)); g.lineTo(-1.38, e * (w / 2 + .8)); g.lineTo(-1.28, e * w / 2); g.fill(); } box(g, -1.23, 0, .5, w, 'rgba(255,250,236,.22)'); box(g, -1.4, 0, .22, w, '#e9e1cf'); g.strokeStyle = 'rgba(110,96,74,.45)'; g.lineWidth = .04; g.beginPath(); g.moveTo(-1.29, -w / 2); g.lineTo(-1.29, w / 2); for (let y = -w / 2; y <= w / 2 + .01; y += w / 4) { g.moveTo(-1.5, y); g.lineTo(-1.29, y); } g.stroke(); };
"""+s[i1:]
if 'cport_w' not in s:
    s=s.replace("      O.lbay = [1,","""      // a light roof over the car: boards, bars with a vine, or glass with solar cells
      const posts = g => { for (const x of [-2.7, 2.7]) for (const y of [-1.55, 1.55]) box(g, x, y, .2, .2, '#5b4a3a'); };
      O.cport_w = [1, g => { box(g, .55, .7, 5.9, 3.5, 'rgba(40,34,46,.24)'); box(g, 0, 0, 5.9, 3.5, '#a9835a'); g.strokeStyle = 'rgba(70,46,24,.4)'; g.lineWidth = .06; g.beginPath(); for (let x = -2.65; x < 2.9; x += .35) { g.moveTo(x, -1.75); g.lineTo(x, 1.75); } g.stroke(); box(g, 0, -1.66, 5.9, .18, '#8a6844'); box(g, 0, 1.66, 5.9, .18, '#8a6844'); }];
      O.cport_g = [1, g => { box(g, .55, .7, 5.7, 3.4, 'rgba(40,34,46,.2)'); box(g, 0, 0, 5.7, 3.4, 'rgba(176,200,206,.82)'); g.strokeStyle = '#6d7a7e'; g.lineWidth = .12; g.strokeRect(-2.85, -1.7, 5.7, 3.4); g.lineWidth = .07; g.beginPath(); for (let x = -1.9; x < 2.8; x += .95) { g.moveTo(x, -1.7); g.lineTo(x, 1.7); } g.stroke(); for (let i = 0; i < 3; i++) box(g, -1.42 + i * 1.42, -.55, 1.2, 1.7, '#34567f'); }];
      O.cport_v = [1, g => { g.strokeStyle = 'rgba(40,34,46,.22)'; g.lineWidth = .16; g.beginPath(); for (let x = -2.4; x < 3.4; x += .6) { g.moveTo(x + .3, -1.2); g.lineTo(x + .3, 2.4); } g.stroke(); posts(g); g.strokeStyle = '#8a6844'; g.lineWidth = .15; g.beginPath(); for (let x = -2.7; x < 2.8; x += .6) { g.moveTo(x, -1.8); g.lineTo(x, 1.8); } g.stroke(); g.lineWidth = .2; g.beginPath(); for (const y of [-1.55, 1.55]) { g.moveTo(-2.9, y); g.lineTo(2.9, y); } g.stroke(); for (let i = 0; i < 26; i++) circ(g, -2.8 + (i * .618 % 1) * 3.6, -1.7 + (i * .377 % 1) * 3.2, .2 + .16 * (i % 3), i % 4 ? '#7fa858' : '#9cc06e'); for (let i = 0; i < 7; i++) circ(g, -2.5 + (i * .618 % 1) * 3, -1.4 + (i * .71 % 1) * 2.6, .12, '#b79ad0'); }];
      O.lbay = [1,""",1)
open(D+'paint.js','w').write(p);open(D+'sprites.js','w').write(s)
# ---- bays at the kerb: a darker course of setts, a clear outer line, room to open the door; and the bed of a street tree
s=open(D+'sprites.js').read()
i=s.index("      O.kbay = [1,");j=s.index("\n",i)
s=s[:i]+"""O.kbay = [1, g => { box(g, 0, .06, 6.4, 2.12, 'rgba(86,78,66,.17)'); g.strokeStyle = 'rgba(70,62,52,.20)'; g.lineWidth = .04; g.beginPath(); for (let y = -.75; y < 1.1; y += .3) { g.moveTo(-3.2, y); g.lineTo(3.2, y); } for (let j = 0, y = -1; y < 1.1; y += .3, j++) for (let x = -3.2 + (j % 2 ? .3 : 0); x < 3.2; x += .6) { g.moveTo(x, y); g.lineTo(x, Math.min(1.12, y + .3)); } g.stroke(); g.strokeStyle = 'rgba(255,253,244,.95)'; g.lineWidth = .12; g.beginPath(); g.moveTo(-3.2, -1.02); g.lineTo(3.2, -1.02); g.moveTo(-3.2, 1.1); g.lineTo(-3.2, -1.02); g.moveTo(3.2, 1.1); g.lineTo(3.2, -1.02); g.stroke(); }];
      O.treepit = [1, g => { box(g, 0, 0, 1.7, 1.7, '#b9ae98'); box(g, 0, 0, 1.4, 1.4, '#8a6f52'); g.fillStyle = 'rgba(110,150,80,.7)'; for (let i = 0; i < 9; i++) { g.beginPath(); g.arc(-.5 + (i * .618 % 1), -.5 + (i * .377 % 1), .12, 0, 7); g.fill(); } }];"""+s[j:]
open(D+'sprites.js','w').write(s);p=open(D+'paint.js').read();p=p.replace("/^(cpad|cway|drop[kw]$|kbay|lbay|cbay)/","/^(cpad|cway|drop[kw]$|kbay|lbay|cbay|treepit)/");open(D+'paint.js','w').write(p)
