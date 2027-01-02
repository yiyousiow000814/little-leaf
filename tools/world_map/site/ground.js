// Terrain: height grid (12 m cells), smooth interpolation, relief shading with extra fine detail.
const Ground = (() => {
  const GW = 2334, GH = 1467, CELL = 12;
  let H = null, veg = null, VW = 4668, VH = 2934;
  // small tiling noise table
  const NS = 256, noise = new Float32Array(NS * NS);
  (() => { let s = 12345; for (let i = 0; i < NS * NS; i++) { s = (s * 1103515245 + 12345) & 0x7fffffff; noise[i] = (s >> 8 & 0xffff) / 32768 - 1; } })();
  function vnoise(x, y) {
    const xi = Math.floor(x), yi = Math.floor(y); let u = x - xi, v = y - yi;
    u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
    const x0 = xi & 255, x1 = (xi + 1) & 255, y0 = (yi & 255) << 8, y1 = ((yi + 1) & 255) << 8;
    const a = noise[y0 + x0], b = noise[y0 + x1], c = noise[y1 + x0], d = noise[y1 + x1];
    return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
  }
  function pixels(img) {
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
    const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0);
    return g.getImageData(0, 0, c.width, c.height).data;
  }
  function init(hImg, vImg) {
    const p = pixels(hImg); H = new Float32Array(GW * GH);
    for (let i = 0; i < H.length; i++) H[i] = (p[i * 4] * 256 + p[i * 4 + 1]) / 20;
    const q = pixels(vImg); VW = vImg.width; VH = vImg.height; veg = new Uint8Array(VW * VH);
    const cls = new Uint8Array(veg.length); for (let i = 0; i < veg.length; i++) { veg[i] = q[i * 4]; cls[i] = q[i * 4 + 1]; } return { cls, VW, VH };
  }
  // cubic B-spline: no creases between cells however far you zoom in
  const H0 = () => H;
  let HR = null;
  /** ground without the gorge, for the shading alone */
  function fill(f) { if (!f) return; HR = H.slice(); let i = 0; for (let y = 0; y < f.h; y++) for (let x = 0; x < f.w; x++, i++) if (f.v[i] >= 0) HR[(f.y + y) * GW + f.x + x] = f.v[i] / 2; }
  function height(x, y, H_) {
    const H = H_ || H0();
    let gx = x / CELL, gy = y / CELL;
    gx = Math.max(1, Math.min(GW - 3.01, gx)); gy = Math.max(1, Math.min(GH - 3.01, gy));
    const i = Math.floor(gx), j = Math.floor(gy), u = gx - i, v = gy - j;
    const u2 = u * u, u3 = u2 * u, v2 = v * v, v3 = v2 * v;
    const a0 = (1 - 3 * u + 3 * u2 - u3) / 6, a1 = (4 - 6 * u2 + 3 * u3) / 6, a2 = (1 + 3 * u + 3 * u2 - 3 * u3) / 6, a3 = u3 / 6;
    const b0 = (1 - 3 * v + 3 * v2 - v3) / 6, b1 = (4 - 6 * v2 + 3 * v3) / 6, b2 = (1 + 3 * v + 3 * v2 - 3 * v3) / 6, b3 = v3 / 6;
    let k = (j - 1) * GW + i - 1, s = 0;
    s += b0 * (a0 * H[k] + a1 * H[k + 1] + a2 * H[k + 2] + a3 * H[k + 3]); k += GW;
    s += b1 * (a0 * H[k] + a1 * H[k + 1] + a2 * H[k + 2] + a3 * H[k + 3]); k += GW;
    s += b2 * (a0 * H[k] + a1 * H[k + 1] + a2 * H[k + 2] + a3 * H[k + 3]); k += GW;
    return s + b3 * (a0 * H[k] + a1 * H[k + 1] + a2 * H[k + 2] + a3 * H[k + 3]);
  }
  const shadeCanvas = document.createElement('canvas');
  /** relief overlay for the square at (x0,y0), `size` metres wide */
  function relief(x0, y0, size) {
    const n = 256, p = size / n, w = n + 2;
    const step = 1, cw = Math.ceil(w / step) + 2;
    const coarse = new Float32Array(cw * cw);
    for (let j = 0; j < cw; j++) for (let i = 0; i < cw; i++) coarse[j * cw + i] = height(x0 + (i * step - 1) * p, y0 + (j * step - 1) * p, HR);
    const z = new Float32Array(w * w), slope = new Float32Array(cw * cw);
    for (let j = 0; j < cw; j++) for (let i = 0; i < cw; i++) {
      const a = j * cw + i, r = i < cw - 1 ? 1 : -1, d = j < cw - 1 ? cw : -cw; slope[a] = Math.hypot(coarse[a + r] - coarse[a], coarse[a + d] - coarse[a]) / (p * step);
    }
    const oct = []; for (const [L, A] of [[26, 1.5], [11, .75], [5, .36], [2.2, .16], [1, .07]]) if (L > p * 3) oct.push([Math.cos(L * 1.7) / L, Math.sin(L * 1.7) / L, A]);
    for (let j = 0; j < w; j++) {
      const cj = Math.floor(j / step), v = j / step - cj;
      for (let i = 0; i < w; i++) {
        const ci = Math.floor(i / step), u = i / step - ci, k = cj * cw + ci;
        let h = (coarse[k] * (1 - u) + coarse[k + 1] * u) * (1 - v) + (coarse[k + cw] * (1 - u) + coarse[k + cw + 1] * u) * v;
        const s = (slope[k] * (1 - u) + slope[k + 1] * u) * (1 - v) + (slope[k + cw] * (1 - u) + slope[k + cw + 1] * u) * v, amp = .10 + Math.min(1.1, Math.max(0, s - .3) * 1.7);
        const X = x0 + i * p, Y = y0 + j * p; let d = 0;
        const rock = Math.min(1, Math.max(0, (s - .5) * 3)); for (const [c, q, A] of oct) { const t = vnoise(X * c - Y * q + 7, X * q + Y * c + 3); d += A * (t + (1 - 2 * Math.sqrt(t * t + .01) - t) * rock); }
        z[j * w + i] = h + d * amp;
      }
    }
    const img = new ImageData(n, n), D = img.data, lx = -.55, ly = -.6, lz = .62, ln = Math.hypot(lx, ly, lz);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const k = (j + 1) * w + i + 1, gx = (z[k + 1] - z[k - 1]) / (2 * p) * 1.25, gy = (z[k + w] - z[k - w]) / (2 * p) * 1.25;
      const l = (-gx * lx - gy * ly + lz) / Math.sqrt(gx * gx + gy * gy + 1) / lz, o = (j * n + i) * 4;
      if (l < 1) { const f = (-gx * .7 + gy * .45) / Math.sqrt(gx * gx + gy * gy + 1), a = .33 * (1 - Math.exp(-1.25 * (1 - l))) * Math.min(1.25, Math.max(.3, 1.05 - .95 * f));   // never one flat dark patch: a weak second light from the other side keeps the ridges and gullies of a shaded slope readable
         D[o] = 46; D[o + 1] = 48; D[o + 2] = 72; D[o + 3] = a * 255; }
      else { D[o] = 255; D[o + 1] = 252; D[o + 2] = 236; D[o + 3] = Math.min(.5, (l - 1) * .85) * 255; }
    }
    shadeCanvas.width = shadeCanvas.height = n; shadeCanvas.getContext('2d').putImageData(img, 0, 0);
    return shadeCanvas;
  }
  const hash = (i, j, k) => { let h = Math.imul(i, 374761393) + Math.imul(j, 668265263) + Math.imul(k, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
  /** every tree of the wild vegetation in a box; the same place always gives the same trees */
  function trees(x0, y0, x1, y1, out) {
    const P = [.85, .10, .26, .5], R = [0, 4.1, 3.4, 3.6, 5.0, 4.2, 4.0, 3.6, 3.0, 3.1, 4.2, 4.3, 3.9, 3.6, 4.2, 4.2];
    const i0 = Math.max(0, Math.floor(x0 / 6)), i1 = Math.min(VW - 1, Math.floor(x1 / 6)), j0 = Math.max(0, Math.floor(y0 / 6)), j1 = Math.min(VH - 1, Math.floor(y1 / 6));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const v = veg[j * VW + i]; if (!v) continue;
      if (hash(i, j, 1) >= P[v & 3]) continue;
      const t = v >> 2, h2 = hash(i, j, 2), h3 = hash(i, j, 3), h4 = hash(i, j, 4);
      out.push((i + .15 + .7 * h2) * 6, (j + .15 + .7 * h3) * 6, t, R[t] * (.72 + .5 * h4), h4 * 97 | 0);
    }
  }
  return { init, fill, height, relief, trees, hash, vnoise };
})();
