function cityTiers(g, tx, ty, k, b) {
  const path = (P, x = 0, y = 0) => { P.forEach((p, i) => i ? g.lineTo(tx(p[0] + x), ty(p[1] + y)) : g.moveTo(tx(p[0] + x), ty(p[1] + y))); g.closePath(); };
  const T = [...b.tiers].sort((a, c) => a.z1 - c.z1), zt = Math.max(...T.map(t => t.z1)), h = (a, z) => { const v = Math.sin(b.id * 12.9898 + a * 78.233 + z * 37.7) * 43758.5453; return v - Math.floor(v); };
  const shp = (t, x, y) => { g.beginPath(); path(t.poly, x, y); if (t.hole) path(t.hole, x, y); };
  const inset = (P, d) => { let s = 0; P.forEach((p, i) => { const q = P[(i + 1) % P.length]; s += p[0] * q[1] - q[0] * p[1]; }); const o = s > 0 ? 1 : -1, n = P.length; return P.map((p, i) => { const a = P[(i + n - 1) % n], c = P[(i + 1) % n], u = [p[0] - a[0], p[1] - a[1]], v = [c[0] - p[0], c[1] - p[1]], lu = Math.hypot(...u) || 1, lv = Math.hypot(...v) || 1, m = [-u[1] / lu * o, u[0] / lu * o], w = [-v[1] / lv * o, v[0] / lv * o], q = Math.max(.35, 1 + m[0] * w[0] + m[1] * w[1]); return [p[0] + (m[0] + w[0]) / q * d, p[1] + (m[1] + w[1]) / q * d]; }); };
  const TOP = { 屋顶花园: '#8fb07a', 空中花园: '#8fb07a', 屋顶菜园: '#9aad66', 草坡: '#a3c07f', 广告架改的菜园: '#9aad66', 海景露台: '#c39a6c', 晒台: '#c9a77c', 木平台: '#b98e62', 看塔的长椅: '#c39a6c', 屋顶酒吧: '#a9805a', 露天小舞台: '#b98e62', 玻璃冠: '#bfe0ea', 玻璃斜顶: '#bfe0ea', 锯齿天窗: '#cfdde2', 金色檐口: '#dcb867', 拱顶: '#d9b26a', 游戏场: '#e07a62' };
  for (const t of T) {
    const top = t.z1 > zt - .5, dz = t.z1 - Math.max(0, t.z0), sh = Math.min(5, .11 * dz);
    if (t.z0 > .5) { g.save(); const lo = T.filter(q => q !== t && q.z1 <= t.z0 + .6); g.beginPath(); lo.forEach(q => path(q.poly)); g.clip('nonzero'); shp(t, sh, sh); g.fillStyle = 'rgba(38,52,74,.30)'; g.fill('evenodd'); g.restore(); }
    shp(t); g.fillStyle = b.外墙; g.fill('evenodd'); g.strokeStyle = '#54707e'; g.lineWidth = Math.max(.6, Math.min(1.4, k * .1)); g.stroke();
    if (t.hole) { g.beginPath(); path(t.hole); g.fillStyle = '#9cc07c'; g.fill(); g.strokeStyle = 'rgba(40,55,70,.45)'; g.lineWidth = Math.max(.7, k * .25); g.stroke(); }
    const I = inset(t.poly, .45), J = inset(t.poly, .85), H = t.hole && inset(t.hole, -.45);
    g.beginPath(); path(I); if (H) path(H); g.fillStyle = '#f8faf9'; g.fill('evenodd');
    g.beginPath(); path(J); if (t.hole) path(inset(t.hole, -.85)); g.fillStyle = top ? TOP[b.顶] || ['#dfe4e6', '#b9c2c9', '#c9cfd3'][b.id % 3] : ['#d5d9db', '#a9b1b7', '#c3b79f'][b.id % 3]; g.fill('evenodd');
    if (!top && k > 1.5) for (let i = 0; i < 9; i++) { const a = J[Math.floor(h(i, 1) * J.length)], c = J[(J.indexOf(a) + 1) % J.length], s = h(i, 2); g.beginPath(); g.arc(tx(a[0] + (c[0] - a[0]) * s), ty(a[1] + (c[1] - a[1]) * s), (.35 + .4 * h(i, 3)) * k, 0, 7); g.fillStyle = ['#7ba35c', '#93b86d', '#6b9350'][i % 3]; g.fill(); }
    if (top && k > 1.2 && !t.hole) {
      let cx = 0, cy = 0; t.poly.forEach(p => { cx += p[0]; cy += p[1]; }); cx /= t.poly.length; cy /= t.poly.length; const xs = t.poly.map(p => p[0]), ys = t.poly.map(p => p[1]), [W, D] = t.rect ? [t.rect[2], t.rect[3]] : [Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)], m = Math.min(W, D); if (t.rect) { cx = t.rect[0]; cy = t.rect[1]; } else { cx = (Math.max(...xs) + Math.min(...xs)) / 2; cy = (Math.max(...ys) + Math.min(...ys)) / 2; } if (m < 1.5) continue;
      const R = (x, y, w, d, f) => { g.fillStyle = f; g.fillRect(tx(x - w / 2), ty(y - d / 2), w * k, d * k); }, O = (x, y, r, f, l) => { g.beginPath(); g.arc(tx(x), ty(y), r * k, 0, 7); if (f) { g.fillStyle = f; g.fill(); } if (l) { g.strokeStyle = l; g.lineWidth = Math.max(.7, .3 * k); g.stroke(); } };
      g.save(); g.beginPath(); path(J); g.clip(); const K = b.顶;
      if (/花园|菜园|草坡/.test(K)) for (let i = 0; i < W * D / 22; i++) O(cx + (h(i, 4) - .5) * W * .85, cy + (h(i, 5) - .5) * D * .85, .5 + h(i, 6) * .7, ['#6b9350', '#7ba35c', '#a8c884'][i % 3]);
      else if (K === '直升机坪') { O(cx, cy, m * .3, '#8a949d', '#fff'); O(cx, cy, m * .17, null, '#fff'); }
      else if (K === '泳池' || K === '露天澡堂') { R(cx, cy, Math.min(W * .7, 13), Math.min(D * .45, 7.4), '#c39a6c'); R(cx, cy, Math.min(W * .55, 11), Math.min(D * .3, 5.4), K === '泳池' ? '#58c4dc' : '#9fd6cf'); }
      else if (K === '水塔') { const r = Math.min(1.7, m * .42); O(cx + .5, cy + .5, r + .1, 'rgba(38,52,74,.35)'); O(cx, cy, r, '#a9764a', '#5b4636'); O(cx, cy, r * .12, '#5b4636'); }
      else if (K === '太阳能板') for (let i = -2; i < 3; i++) R(cx, cy + i * D * .15, W * .66, D * .09, '#3f5f86');
      else if (K === '锯齿天窗') for (let i = 0; i < 5; i++) { R(cx, cy + (i - 2) * D * .16, W * .74, D * .05, '#7fb7cf'); R(cx, cy + (i - 2) * D * .16 + D * .06, W * .74, D * .05, '#fff'); }
      else if (K === '冷却塔') { const L = Math.max(W, D), n = Math.max(1, Math.min(3, Math.floor((L - .6) / 3.1))), r = Math.min(1.3, m * .4); for (let i = 0; i < n; i++) { const o = (i - (n - 1) / 2) * 3.1; O(cx + (W >= D ? o : 0), cy + (W >= D ? 0 : o), r, '#eef1f2', '#6b7680'); } }
      else if (K === '尖塔') { R(cx, cy, m * .55, m * .55, '#eef1f2'); R(cx, cy, m * .3, m * .3, '#cfd6da'); O(cx, cy, .7, '#6b7680'); }
      else if (K === '白色圆环') { O(cx, cy, m * .3, null, '#fff'); O(cx, cy, m * .2, null, '#fff'); }
      else if (K === '游戏场') { O(cx, cy, m * .22, null, '#fff'); g.strokeStyle = '#fff'; g.lineWidth = Math.max(.7, .2 * k); g.beginPath(); g.moveTo(tx(cx), ty(cy - D * .45)); g.lineTo(tx(cx), ty(cy + D * .45)); g.stroke(); }
      else if (K === '玻璃冠' || K === '玻璃斜顶') { g.strokeStyle = 'rgba(255,255,255,.85)'; g.lineWidth = Math.max(.5, k * .1); for (let i = -4; i < 5; i++) { g.beginPath(); g.moveTo(tx(cx + i * W / 9), ty(cy - D)); g.lineTo(tx(cx + i * W / 9), ty(cy + D)); g.moveTo(tx(cx - W), ty(cy + i * D / 9)); g.lineTo(tx(cx + W), ty(cy + i * D / 9)); g.stroke(); } }
      else if (/露台|晒台|平台|长椅|酒吧|舞台$|遮阳棚|晒衣架/.test(K)) for (let i = 0; i < 4; i++) O(cx + (h(i, 7) - .5) * W * .6, cy + (h(i, 8) - .5) * D * .6, Math.min(1.2, m * .22), ['#e0735c', '#f6ead2', '#5fa9a4', '#f0c04a'][i], 'rgba(255,255,255,.7)');
      else { R(cx + .4, cy + .4, m * .4, m * .26, 'rgba(38,52,74,.3)'); R(cx, cy, m * .4, m * .26, '#eef1f2'); R(cx + m * .27, cy + m * .1, m * .12, m * .2, '#8a949d'); }
      g.restore();
    }
  }
}