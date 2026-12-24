// What grows and lies on open ground. Class map: 1 grass 2 wood floor 3 dunes 4 snow 5 rock 6 beach 7 flower meadow 8 dry scrub 9 blossom
const Wild = (() => {
  let C = null, VW, VH; const H = Ground.hash;
  function init(cls, w, h) { C = cls; VW = w; VH = h; }
  const FL = ['#f4f0ff', '#f7d65a', '#e98fb0', '#b69be0', '#ffffff', '#f2a65a'];
  function draw(g, k, X, Y, x1, y1) {
    if (!C || k < .22) return;
    const i0 = Math.max(0, Math.floor(X / 6) - 2), i1 = Math.min(VW - 1, Math.floor(x1 / 6) + 2), j0 = Math.max(0, Math.floor(Y / 6) - 2), j1 = Math.min(VH - 1, Math.floor(y1 / 6) + 2);
    const px = x => (x - X) * k, py = y => (y - Y) * k; g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
    const B = {}; const line = (c, w) => { const q = c + '|' + w; return B[q] || (B[q] = { c, w, p: new Path2D() }); }, F = {}; const fill = c => F[c] || (F[c] = new Path2D());
    const dot = (c, x, y, r) => { const p = fill(c); p.moveTo(px(x) + r * k, py(y)); p.arc(px(x), py(y), r * k, 0, 6.2832); };
    const lump = (x, y, r, c, hi) => { dot('rgba(45,45,40,.24)', x + r * .4, y + r * .5, r); dot(c, x, y, r); if (k * r > 1.6) dot(hi, x - r * .22, y - r * .26, r * .6); };
    const rock = (x, y, r, s, c, hi) => { const n = 7, pt = (q, d, o) => { const p = fill(q); for (let i = 0; i < n; i++) { const a = i / n * 6.2832, m = r * d * (.75 + .4 * H(s, i, 40)); const u = px(x + o + Math.cos(a) * m * 1.2), v = py(y + o * 1.2 + Math.sin(a) * m); i ? p.lineTo(u, v) : p.moveTo(u, v); } p.closePath(); }; pt('rgba(45,45,40,.26)', 1, r * .3); pt(c, 1, 0); if (k * r > 2) pt(hi, .55, -r * .16); };
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const t = C[j * VW + i]; if (!t) continue; const a = H(i, j, 51), b = H(i, j, 52), c = H(i, j, 53), x = (i + b) * 6, y = (j + c) * 6, patch = Ground.vnoise(i / 9, j / 9), fine = Ground.vnoise(i / 3 + 40, j / 3);
      if (t === 3) {                                  // dunes: long ripples across the wind, small stones, dry bushes
        if (!(j & 1) && !(i & 1) && k > .3) {        // the wind turns from place to place: fields of ripples with bare sand between them, now fine, now long
          const v = Ground.vnoise(i / 14, j / 14), u = Ground.vnoise(i / 23 + 70, j / 23 + 30);
          if (u > -.08 && c < .55 + u) { const t9 = .55 * Ground.vnoise(i / 46 + 11, j / 46 + 5) + .12 * (a - .5), ca = Math.cos(t9), sa = Math.sin(t9), l = (5 + 9 * b) * (.7 + 1.1 * Math.min(1, u + .25)), up = (1.5 + c * 2.2) * (.7 + u), q = i * 6 + 5 * a, w = j * 6 + v * 7 + 3 * c, P = (n, m) => [px(q + n * ca - m * sa), py(w + n * sa + m * ca)], bow = (z, m) => { z.moveTo(...P(0, m)); z.quadraticCurveTo(...P(l * .42, m - up), ...P(l * .72, m - up * .35)); if (b > .45) z.quadraticCurveTo(...P(l * .9, m), ...P(l * 1.3, m - up * .5)); };
            bow(line('rgba(150,104,52,.26)', .5).p, 0); if (k > 1.2) bow(line('rgba(255,246,214,.5)', .35).p, .8); } }
        if (a < .02) lump(x, y, .9 + b, '#9aa063', '#b5b878'); else if (a > .985 && k > .6) rock(x, y, .6 + 1.3 * c, i * 7 + j, '#b98f63', '#d6b084');
        if (k > 3 && a > .4) for (let n = 0; n < 5; n++) dot('rgba(140,96,48,.35)', x + 5 * H(i, j, 60 + n) - 2, y + 5 * H(i, j, 70 + n) - 2, .1);
        continue;
      }
      if (t === 4) { if (a < .22 && k > .6) { const p = line('rgba(150,172,196,.42)', .35).p, l = 3 + 5 * b; p.moveTo(px(x), py(y)); p.quadraticCurveTo(px(x + l * .5), py(y - 1.5), px(x + l), py(y + .4)); } if (a > .985) rock(x, y, .8 + 1.4 * c, i * 7 + j, '#8f949c', '#c3c8ce'); else if (a > .965 && k > .8) lump(x, y, .8 + .6 * b, '#6f8f7c', '#dfe8e4'); if (k > 3 && b > .3) for (let n = 0; n < 3; n++) dot('rgba(140,165,192,.4)', x + 5 * H(i, j, 60 + n) - 2, y + 5 * H(i, j, 70 + n) - 2, .12); continue; }
      if (t === 5) { if (a < .10) rock(x, y, .7 + 1.9 * c * c, i * 7 + j, '#8e897f', '#b4aea2'); if (a > .72 && k > .7) { const p = line('rgba(84,78,72,.36)', .22).p; p.moveTo(px(x), py(y)); p.lineTo(px(x + 2 + 2 * b), py(y + 1.4 * c)); p.lineTo(px(x + 3 + 3 * b), py(y + 2.4 + c)); } if (k > 2 && b > .55) dot('rgba(126,146,92,.55)', x + 1, y - 1, .35 + .5 * c); if (k > 3) for (let n = 0; n < 4; n++) dot('rgba(92,86,78,.4)', x + 5 * H(i, j, 60 + n) - 2, y + 5 * H(i, j, 70 + n) - 2, .16); continue; }
      if (t === 6) { if (a < .03 && k > .8) rock(x, y, .4 + .9 * c, i * 7 + j, '#a9a08d', '#cfc6b2'); if (a > .965 && k > 1.2) { const p = line('#a98a62', .3).p; p.moveTo(px(x), py(y)); p.lineTo(px(x + 1.6 + b), py(y + .8 * c)); } if (k > 2) for (let n = 0; n < 4; n++) dot(n % 3 ? 'rgba(160,130,80,.35)' : '#fff8ec', x + 5 * H(i, j, 60 + n) - 2, y + 5 * H(i, j, 70 + n) - 2, n % 3 ? .1 : .16); continue; }
      if (t === 10) {                                 // tall yellow grass, combed by the wind
        if (k > .3 && c > .35) { const v = Ground.vnoise(i / 16, j / 11), l = 4 + 5 * b, p = line(a > .5 ? 'rgba(178,140,54,.42)' : 'rgba(255,240,176,.55)', k > 2 ? .22 : .6).p; for (let n = 0; n < (k > 2 ? 4 : 1); n++) { const u = x + 6 * H(i, j, 60 + n) - 3, w = y + 6 * H(i, j, 70 + n) - 3; p.moveTo(px(u), py(w)); p.quadraticCurveTo(px(u + l * .4), py(w - 1.1 + v), px(u + l * (k > 2 ? .5 : 1)), py(w - 1.6 + v * 1.5)); } }
        if (a > .992) rock(x, y, .6 + 1.2 * c, i * 7 + j, '#9b978b', '#bfbaae'); else if (a < .012) lump(x, y, 1 + b, '#a3a35a', '#bdbb74'); continue;
      }
      if (t === 11) {                                 // reeds with brown heads, dark water between them
        if (patch < .1 && a < .3 && k > .3) { const p = fill('rgba(88,150,158,.45)'), r = (2 + 4 * b) * k; p.moveTo(px(x) + r, py(y)); p.ellipse(px(x), py(y), r, r * .5, 0, 0, 6.2832); p.closePath(); }
        if (fine > -.5 && k > .35) { const m = k > 2 ? 6 : k > .9 ? 3 : 2; for (let n = 0; n < m; n++) { const u = x + 6 * H(i, j, 80 + n) - 3, w = y + 6 * H(i, j, 90 + n) - 3, s = 1.5 + 1.4 * H(i, j, 40 + n), q = line(n & 1 ? 'rgba(94,122,62,.85)' : 'rgba(150,158,84,.85)', k > 2 ? .16 : .4).p; q.moveTo(px(u), py(w)); q.quadraticCurveTo(px(u + .2), py(w - s * .6), px(u + .7), py(w - s)); if (k > 1.6 && n % 3 === 0) { const h = line('#7d5434', .34).p; h.moveTo(px(u + .7), py(w - s)); h.lineTo(px(u + .8), py(w - s - .7)); } } } continue;
      }
      if (t === 12) {                                 // heather in purple cushions
        if (k > .25 && fine > -.5) for (let n = 0; n < (k > 1.2 ? 2 : 1); n++) {
          const u = x + 6 * H(i, j, 60 + n) - 3, w = y + 6 * H(i, j, 70 + n) - 3, r = .9 + 1.1 * H(i, j, 30 + n) + (patch > .1 ? .5 : 0), bloom = patch + fine * .5 > -.25, body = bloom ? (n & 1 ? '#8d6f8a' : '#96728f') : (n & 1 ? '#7c8650' : '#8a8a56');
          if (k > .8) dot('rgba(45,45,40,.24)', u + r * .3, w + r * .4, r * 1.05); const q = k > 1.2 ? 5 : 1; for (let e = 0; e < q; e++) { const o = e * 1.2566 + a * 6, d = q > 1 ? r * .55 : 0; dot(e & 1 ? body : bloom ? '#a27f9c' : '#939a62', u + Math.cos(o) * d * 1.25, w + Math.sin(o) * d * .8, q > 1 ? r * .58 : r); }
          if (k > 1.6) for (let e = 0; e < (k > 4 ? 26 : 11); e++) { const o = e * 2.4 + a * 9, d = Math.sqrt((e + .5) / (k > 4 ? 26 : 11)) * r * 1.05; dot(bloom ? (e % 4 ? '#c896c4' : '#ecc9e6') : e % 3 ? '#a8b070' : '#c896c4', u + Math.cos(o) * d * 1.2, w + Math.sin(o) * d * .8, k > 4 ? .11 : .2); }
        }
        if (k > 1.6 && b > .5) { const p = line('rgba(120,130,70,.6)', .14).p; for (let n = 0; n < 3; n++) { const u = x + 6 * H(i, j, 80 + n) - 3, w = y + 6 * H(i, j, 90 + n) - 3; p.moveTo(px(u), py(w)); p.lineTo(px(u + .3), py(w - 1)); p.moveTo(px(u), py(w)); p.lineTo(px(u - .4), py(w - .8)); } }
        if (a > .975) rock(x, y, .7 + 1.6 * c, i * 7 + j, '#94918a', '#bcb8af'); continue;
      }
      if (t === 13) {                                 // cropped pasture: short tufts, clover, daisies
        if (k > 1 && b < .6) { const p = line('rgba(96,142,66,.45)', .16).p; for (let n = 0; n < 3; n++) { const u = x + 6 * H(i, j, 80 + n) - 3, w = y + 6 * H(i, j, 90 + n) - 3; p.moveTo(px(u - .3), py(w - .4)); p.lineTo(px(u), py(w)); p.lineTo(px(u + .3), py(w - .45)); } } if (k > 1.4 && fine > .2) for (let n = 0; n < 4; n++) dot(n & 1 ? '#fffdf4' : '#f3dc6b', x + 6 * H(i, j, 60 + n) - 3, y + 6 * H(i, j, 70 + n) - 3, .17); if (k > .45 && k < 4 && !(i & 3) && !(j & 3) && c > .5) dot('rgba(84,132,58,.10)', x, y, 8 + 8 * b); continue;
      }
      if (t === 14 || t === 15 || t === 16) {         // leaf litter under maple, bamboo and birch
        const L = t === 14 ? ['#d98a4c', '#c9603f', '#e6b35c'] : t === 15 ? ['#c9c77c', '#a9b862', '#dcd79a'] : ['#e4dc8e', '#cdd488', '#f1eab0'];
        if (k > .8) for (let n = 0; n < (k > 2.2 ? 9 : 3); n++) dot(L[(n + i) % 3], x + 6 * H(i, j, 60 + n) - 3, y + 6 * H(i, j, 70 + n) - 3, k > 2.2 ? .2 : .42);
        if (k > .3 && a < .05) lump(x, y, .8 + b, t === 14 ? '#a98a55' : '#8bab62', t === 14 ? '#c2a368' : '#a4c178'); else if (a > .99) rock(x, y, .6 + 1.2 * c, i * 7 + j, '#9b978b', '#bfbaae');
        if (k > 1.4 && a > .5 && a < .515) { const p = line(t === 16 ? '#e9e4d4' : '#8a6a49', .6).p; p.moveTo(px(x), py(y)); p.lineTo(px(x + 3 + 2 * b), py(y + 2 * c - 1)); } continue;
      }
      if (k > .45 && k < 4 && !(i & 3) && !(j & 3) && c > .3) { const p = fill(t === 8 ? 'rgba(196,176,96,.13)' : a > .5 ? 'rgba(84,132,58,.10)' : 'rgba(226,214,132,.15)'); const r = (8 + 11 * b) * k; p.moveTo(px(x) + r, py(y)); p.ellipse(px(x), py(y), r, r * (.5 + .4 * a), 0, 0, 6.2832); p.closePath(); }
      const wood = t === 2, dry = t === 8, bl = t === 9;
      if (k > .22 && a < (wood ? .05 : dry ? .06 : .034) + (patch > .25 ? .085 : 0)) lump(x, y, (.8 + 1.1 * b) * (k < .6 ? 1.25 : 1), dry ? '#a3a765' : wood ? '#6f9460' : bl ? '#c9a3ae' : '#86ab62', dry ? '#bcbc7c' : wood ? '#86a874' : bl ? '#eac3cf' : '#a0c077');
      else if (a > .988 && k > .5) rock(x, y, .5 + 1.3 * c, i * 7 + j, '#9b978b', '#bfbaae');
      if (k > .8 && !wood && (t === 7 ? fine > -.2 : fine > .48)) for (let n = 0; n < (k > 2 ? 5 : 2); n++) dot(bl ? '#f3bfd0' : FL[(Math.floor(patch * 9) + 12 + (n > 3)) % 6], x + 6 * H(i, j, 60 + n) - 3, y + 6 * H(i, j, 70 + n) - 3, k > 2 ? .22 : .42);
      if (k > .9 && b < (wood ? .36 : .78)) { const m = k > 2.4 ? 4 : 1, p = line(dry ? 'rgba(140,128,66,.55)' : wood ? 'rgba(66,96,62,.45)' : patch > 0 ? 'rgba(92,134,62,.5)' : 'rgba(118,146,72,.5)', k > 2.4 ? .13 : .26).p; for (let n = 0; n < m; n++) { const u = x + 6 * H(i, j, 80 + n) - 3, v = y + 6 * H(i, j, 90 + n) - 3, s = .55 + .5 * a; p.moveTo(px(u - s * .7), py(v - s)); p.lineTo(px(u), py(v)); p.lineTo(px(u + s * .1), py(v - s * 1.3)); p.moveTo(px(u), py(v)); p.lineTo(px(u + s * .8), py(v - s * .9)); } }
      if (wood && k > 1.4) { if (a > .5 && a < .53) { const p = line('#8a6a49', .75).p; p.moveTo(px(x), py(y)); p.lineTo(px(x + 3 + 2 * b), py(y + 2 * c - 1)); } else if (a > .6 && a < .64) for (let n = 0; n < 3; n++) dot(n ? '#e9dcc0' : '#c8674a', x + n * .6, y + H(n, i, 3), .26); if (k > 2.4 && c > .45) for (let n = 0; n < 4; n++) dot('rgba(150,116,66,.4)', x + 6 * H(i, j, 60 + n) - 3, y + 6 * H(i, j, 70 + n) - 3, .18); }
    }
    for (const q in B) { g.strokeStyle = B[q].c; g.lineWidth = Math.max(.55, B[q].w * k); g.stroke(B[q].p); }
    const order = Object.keys(F).sort((a, b) => (b.startsWith('rgba(45') ? 1 : 0) - (a.startsWith('rgba(45') ? 1 : 0) || (/,\.1[035]\)$/.test(b) ? 1 : 0) - (/,\.1[035]\)$/.test(a) ? 1 : 0)); for (const c of order) { g.fillStyle = c; g.fill(F[c]); }
    g.restore();
  }
  return { init, draw };
})();
