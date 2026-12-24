// Railways, trams, ferries, cable cars and buses: the diagrams, the timetable and the journey planner. Data: net.json
const Transit = (() => {
  let N, api, W = [], idx = new Map(), at = [], mode = null, built = {};           // mode: what the big map highlights
  const NAME = { rail: '火车', tram: '电车', bus: '巴士', ferry: '渡轮', cable: '缆车' }, $ = s => document.querySelector(s);
  const el = (t, a = {}, ...k) => { const e = document.createElement(t); for (const q in a) if (a[q] !== undefined && a[q] !== null) q === 'text' ? e.textContent = a[q] : q.startsWith('on') ? e[q] = a[q] : e.setAttribute(q, a[q]); e.append(...k.filter(Boolean)); return e; };
  const S = (t, a = {}, ...k) => { const e = document.createElementNS('http://www.w3.org/2000/svg', t); for (const q in a) q === 'text' ? e.textContent = a[q] : q === 'onclick' ? e.addEventListener('click', a[q]) : e.setAttribute(q, a[q]); e.append(...k.filter(Boolean)); return e; };
  const mins = s => +s.slice(0, 2) * 60 + +s.slice(3), hm = m => { m = Math.round(m) % 1440; return String(m / 60 | 0).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); };
  const ink = c => { const v = [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)); return v[0] * .3 + v[1] * .59 + v[2] * .11 > 165 ? '#2b221a' : '#fff'; };
  const chip = (l, big) => el('i', { class: 'ln' + (big ? ' big' : ''), style: `background:${l.c};color:${ink(l.c)}`, text: l.no });
  const nm = i => N.nodes[i][0], ends = l => l.loop ? '环线' : `${nm(l.s[0])} ↔ ${nm(l.s[l.s.length - 1])}`;
  /** every departure from one end, in minutes after midnight; after eight in the evening the gaps are longer */
  function deps(l) { if (l.D) return l.D; const o = [], a = mins(l.f); let b = mins(l.l); if (b < a) b += 1440; let t = a; while (t <= b) { o.push(t); const h = t % 1440; t += (h >= 1200 || h < 300) && !l.night ? l.ive : l.iv; } if (b - o[o.length - 1] > .5 * (l.night ? l.iv : l.ive)) o.push(b); return l.D = o; }
  /** runs: each line as one or two directions; w = true when it comes back to where it began */
  function runs(l) { if (l.R) return l.R; const T = l.t[l.t.length - 1], f = { l, s: l.s, t: l.t, to: l.loop ? '顺时针' : nm(l.s[l.s.length - 1]) }, r = { l, s: [...l.s].reverse(), t: l.t.map(v => T - v).reverse(), to: l.loop ? '逆时针' : nm(l.s[0]) }; const one = l.no === 'N1' || l.no === 'N2' || (l.loop && l.m === 'bus'); if (one) f.to = nm(l.s[l.s.length - 1]) + (l.loop ? '（绕一圈）' : ''); return l.R = one ? [f] : [f, r]; }

  function init(net, a) {
    N = net; api = a; N.nodes.forEach((n, i) => { at.push([]); idx.set(n[0], i); W.push([]); });
    N.lines.forEach(l => { for (const i of new Set(l.s)) at[i].push(l); }); for (const [x, y, d, m] of N.walk) { W[x].push([y, d, m]); W[y].push([x, d, m]); }
    $('#transit').onclick = () => set(!on); $('#tX').onclick = () => set(false); $('#tGo').onclick = () => open('go'); $('#tAll').onclick = () => open('all'); $('#tRail').onclick = () => open('rail'); $('#tBus').onclick = () => open('bus'); $('#trX').onclick = close; for (const t of document.querySelectorAll('#trTabs button')) t.onclick = () => tab(t.dataset.t);
    $('#tr').addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  }
  function open(t) { $('#tr').hidden = false; tab(t); $('#trX').focus({ preventScroll: true }); }
  function close() { $('#tr').hidden = true; $('#transit').focus({ preventScroll: true }); api.redraw(); }
  function tab(t) { built.tab = t; for (const b of document.querySelectorAll('#trTabs button')) b.setAttribute('aria-selected', b.dataset.t === t); for (const q of ['go', 'rail', 'bus', 'all']) $('#tr-' + q).hidden = q !== t; side(null); if (!built[t]) { built[t] = 1; ({ go: planner, rail: railMap, bus: busMap, all: allLines })[t](); } }
  const side = k => { const s = $('#trSide'); s.replaceChildren(); s.hidden = !k; if (k) { s.append(el('button', { type: 'button', class: 'x', 'aria-label': '关闭', text: '×', onclick: () => side(null) }), ...k); s.scrollTop = 0; } };
  const go = (label, f) => el('button', { type: 'button', class: 'lk', text: label, onclick: f });
  function onMap(f, x0, y0, x1, y1) { mode = f; close(); api.fit(x0, y0, x1, y1); const c = $('#trOn'); c.hidden = false; c.firstElementChild.textContent = f.t; }
  function clear() { mode = null; $('#trOn').hidden = true; api.redraw(); }

  // ---- one stop, one line
  function stopParts(i, small) {
    const n = N.nodes[i], o = [el('h3', { text: n[0] }), el('p', { class: 'sub', text: n[4] + ' · ' + [...new Set(at[i].map(l => NAME[l.m]))].join('、') + (at[i].length > 1 ? ' · 可以换车' : '') })], list = el('ul', { class: 'ls' });
    for (const l of at[i]) for (const r of runs(l)) {
      const q = r.s.indexOf(i), last = r.s.length - 1; if (q === last && !l.loop) continue; const k = q === last ? 0 : q, D = deps(l);
      list.append(el('li', {}, chip(l), el('span', {}, go(l.n + '，往' + r.to, () => lineCard(l)), el('small', { text: `下一站 ${nm(r.s[k + 1])}，${Math.max(1, Math.round((r.t[k + 1] - r.t[k])))} 分钟` }), el('small', { text: `首班 ${hm(D[0] + r.t[k])}　末班 ${hm(D[D.length - 1] + r.t[k])}　每 ${l.iv} 分钟` + (l.ive !== l.iv ? `，晚上 ${l.ive} 分钟` : '') }))));
    }
    o.push(list); const w = W[i].filter(q => q[2] <= 9).sort((a, b) => a[2] - b[2]).slice(0, 6); if (w.length) { const u = el('ul', { class: 'ls' }); for (const [j, d, m] of w) u.append(el('li', {}, el('i', { class: 'ln wk', text: '走' }), el('span', {}, go(nm(j), () => side(stopParts(j))), el('small', { text: `${d} 米，约 ${m} 分钟 · ` + at[j].map(l => l.no).join(' ') })))); o.push(el('h4', { text: '走过去就能换的站' }), u); }
    o.push(el('p', { class: 'act' }, go('在地图上看', () => { mode = null; $('#trOn').hidden = true; close(); api.fly(n[1], n[2], 2.6); }), go('从这里出发', () => { tab('go'); $('#from').value = n[0]; plan(); }), go('去这里', () => { tab('go'); $('#to').value = n[0]; plan(); }))); return o;
  }
  function lineCard(l) {
    const D = deps(l), km = l.km[l.km.length - 1], R = runs(l), o = [el('h3', {}, chip(l, 1), ' ' + l.n), el('p', { class: 'sub', text: `${NAME[l.m]} · ${ends(l)} · ${km} 公里 · 全程 ${Math.round(l.t[l.t.length - 1])} 分钟` })]; if (l.d) o.push(el('p', { text: l.d })); if (l.tm || l.te) o.push(el('p', { class: 'sub', text: [l.tm && `${l.tm[0]} ${l.tm[1]} 号月台开出`, l.te && `终到${l.te[0]} ${l.te[1]} 号月台`].filter(Boolean).join('，') })); if (l.rs) o.push(el('p', { class: 'sub', text: `中途在${l.rs[0]}停 ${l.rs[2]} 分钟，可以下车喝口热的` }));
    o.push(el('p', { text: `首班 ${l.f}，末班 ${l.l}，每 ${l.iv} 分钟一班` + (l.ive !== l.iv ? `，晚上八点以后每 ${l.ive} 分钟` : '') + '。' }));
    const u = el('ol', { class: 'st', style: `--c:${l.c}` }); l.s.forEach((i, k) => { const x = at[i].filter(q => q !== l); u.append(el('li', {}, go(nm(i), () => side(stopParts(i))), el('small', { text: k ? `${Math.round(l.t[k])} 分` : '起点' }), ...x.slice(0, 7).map(q => chip(q)))); }); o.push(u);
    const h = {}; for (const t of D) (h[(t / 60 | 0) % 24] = h[(t / 60 | 0) % 24] || []).push(String(Math.round(t % 60)).padStart(2, '0')); const seen = new Set(), tb = el('table', { class: 'tt' }); for (const t of D) { const q = (t / 60 | 0) % 24; if (seen.has(q)) continue; seen.add(q); tb.append(el('tr', {}, el('th', { scope: 'row', text: q + ' 点' }), el('td', { text: h[q].join('  ') }))); }
    o.push(el('details', {}, el('summary', { text: `时刻表（从${R.length > 1 && !l.loop ? '两头的终点站同时' : nm(l.s[0])}开出）` }), tb));
    o.push(el('p', { class: 'act' }, go('在地图上看这条线', () => { close(); if (!on) set(true); off9.delete(l.m); [...$('#tKeys').children].forEach((b, i) => b.setAttribute('aria-pressed', !off9.has(KINDS[i][0]))); pickLine(l, []); fitLine(l); }))); return side(o);
  }
  const key = (e, f) => { e.setAttribute('tabindex', 0); e.setAttribute('role', 'button'); e.addEventListener('keydown', q => { if (q.key === 'Enter' || q.key === ' ') { q.preventDefault(); f(); } }); return e; };

  // ---- a picture one can drag and zoom
  function pan(svg, w, h, first) {
    let [x, y, vw] = first; const p = new Map(); let d0 = 0, mv = 0; const ap = () => { const r = svg.getBoundingClientRect(); if (!r.height) return; const A = r.width / (r.height || 1); vw = Math.max(w / 9, Math.min(Math.max(w, h * A) * 1.15, vw)); svg.setAttribute('viewBox', `${x - vw / 2} ${y - vw / A / 2} ${vw} ${vw / A}`); svg.classList.toggle('far', r.width / vw < (svg._far || 0)); };
    const cl = () => { x = Math.max(0, Math.min(w, x)); y = Math.max(0, Math.min(h, y)); }, u = () => vw / svg.getBoundingClientRect().width, zoom = (cx, cy, f) => { const r = svg.getBoundingClientRect(), k = u(), px = x + (cx - r.left - r.width / 2) * k, py = y + (cy - r.top - r.height / 2) * k; vw *= f; ap(); const q = u(); x = px - (cx - r.left - r.width / 2) * q; y = py - (cy - r.top - r.height / 2) * q; cl(); ap(); };
    svg.addEventListener('pointerdown', e => { p.set(e.pointerId, [e.clientX, e.clientY]); mv = 0; d0 = 0; });
    svg.addEventListener('pointermove', e => { const q = p.get(e.pointerId); if (!q) return; const dx = e.clientX - q[0], dy = e.clientY - q[1]; q[0] = e.clientX; q[1] = e.clientY; if (p.size === 1) { mv += Math.abs(dx) + Math.abs(dy); if (mv > 6 && !svg.hasPointerCapture(e.pointerId)) svg.setPointerCapture(e.pointerId); x -= dx * u(); y -= dy * u(); cl(); ap(); } else { const [a, b] = [...p.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (d0) zoom((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, d0 / d); d0 = d; mv = 99; } });
    const up = e => { p.delete(e.pointerId); d0 = 0; }; svg.addEventListener('pointerup', up); svg.addEventListener('pointercancel', up); svg.addEventListener('pointerleave', e => { if (!svg.hasPointerCapture(e.pointerId)) up(e); }); svg.addEventListener('click', e => { if (mv > 6) { e.stopPropagation(); e.preventDefault(); } mv = 0; }, true);
    svg.addEventListener('wheel', e => { e.preventDefault(); zoom(e.clientX, e.clientY, Math.exp(Math.max(-90, Math.min(90, e.deltaY)) * .0032)); }, { passive: false }); new ResizeObserver(ap).observe(svg); ap();
    const r = () => svg.getBoundingClientRect(), mid = f => { const q = r(); zoom(q.left + q.width / 2, q.top + q.height / 2, f); }; return el('div', { class: 'zz box' }, el('button', { type: 'button', 'aria-label': '放大', text: '+', onclick: () => mid(.6) }), el('button', { type: 'button', 'aria-label': '缩小', text: '−', onclick: () => mid(1.7) }));
  }
  const round = (P, r) => { let d = `M${P[0]}`; for (let i = 1; i < P.length - 1; i++) { const a = P[i - 1], b = P[i], c = P[i + 1], la = Math.hypot(b[0] - a[0], b[1] - a[1]), lc = Math.hypot(c[0] - b[0], c[1] - b[1]), q = Math.min(r, la / 2, lc / 2); d += `L${b[0] + (a[0] - b[0]) * q / la},${b[1] + (a[1] - b[1]) * q / la}Q${b},${b[0] + (c[0] - b[0]) * q / lc},${b[1] + (c[1] - b[1]) * q / lc}`; } return d + `L${P[P.length - 1]}`; };

  // ---- the rail diagram
  function railMap() {
    const U = 50, X = 1860, Y = 1060, T = ([x, y]) => [x * U + 40, y * U + 50], svg = S('svg', { class: 'dg', role: 'group', 'aria-label': '铁路图' }), off = { H: -5, HX: 5, S: 0, O: 7, C: -5, V: 5 }, gL = S('g'), gS = S('g');
    svg.append(S('path', { class: 'land', d: round([[60, 30], [860, 20], [900, 230], [1080, 250], [1090, 370], [960, 440], [960, 640], [700, 690], [240, 640], [70, 560], [60, 300], [60, 30]], 60) }), S('path', { class: 'land', d: round([[1140, 230], [1260, 140], [1300, 30], [1540, 30], [1680, 330], [1710, 700], [1700, 860], [1490, 1000], [1240, 1000], [1090, 880], [1120, 620], [1140, 230]], 70) }), S('path', { d: round([[1250, 380], [1330, 300], [1480, 300], [1530, 420], [1500, 700], [1430, 800], [1280, 800], [1240, 650], [1250, 380]], 60), fill: 'var(--sea)' }), S('path', { class: 'land', d: round([[200, 840], [500, 830], [560, 900], [460, 990], [220, 1010], [200, 840]], 50) }));
    for (const [t, x, y] of [['初晴', 230, 190], ['眠风', 1180, 940], ['内海', 1385, 362], ['热带群岛', 440, 965]]) svg.append(S('text', { x, y, class: 'isl', text: t }));
    const shift = (P, d) => d ? P.map((p, i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], n = [], f = (u, v) => { const l = Math.hypot(v[0] - u[0], v[1] - u[1]) || 1; return [-(v[1] - u[1]) / l, (v[0] - u[0]) / l]; }; if (i) n.push(f(a, p)); if (i < P.length - 1) n.push(f(p, b)); const m = n.length > 1 ? [n[0][0] + n[1][0], n[0][1] + n[1][1]] : n[0], c = (m[0] ** 2 + m[1] ** 2) / (n.length > 1 ? 2 : 1) || 1; return [p[0] + m[0] * d / c, p[1] + m[1] * d / c]; }) : P;
    const hit = (d, l) => { const w = l.m === 'rail' ? 9 : 5; gL.append(S('path', { d, fill: 'none', stroke: 'var(--paper)', 'stroke-width': w + 4 }), S('path', { d, fill: 'none', stroke: l.c, 'stroke-width': w, 'stroke-dasharray': l.m === 'ferry' ? '2 9' : l.m === 'cable' ? '10 5' : 'none', 'stroke-linecap': 'round' }), key(S('path', { d, class: 'h', 'aria-label': l.n, onclick: () => lineCard(l) }), () => lineCard(l))); };
    for (const l of [...N.lines].sort((a, b) => (a.m === 'rail') - (b.m === 'rail') || (b.no === 'C') - (a.no === 'C'))) if (N.sch.l[l.no]) hit(round(shift(N.sch.l[l.no].map(T), off[l.no] || 0), 26), l);
    for (const l of N.lines) if (N.sch.l[l.no] && l.m !== 'ferry') { const P = N.sch.l[l.no].map(T), long = P.slice(1).map((q, i) => [Math.hypot(q[0] - P[i][0], q[1] - P[i][1]), i]).sort((a, b) => b[0] - a[0])[0][1], a = P[long], b = P[long + 1], f = { S: .55, H: .49, HX: .88, B: .97, C: .8, T1: .235, R: .68, M: .24, G3: .76, T2: .12, T3: .917 }[l.no] || .5, x = a[0] + (b[0] - a[0]) * f, y = a[1] + (b[1] - a[1]) * f + (off[l.no] || 0) * (l.no[0] === 'K' ? 0 : 1) , dx = l.no === 'K1' ? 22 : l.no === 'K2' ? -22 : 0; gS.append(S('rect', { x: x + dx - 13, y: y - 10, width: 26, height: 20, rx: 6, fill: l.c, stroke: 'var(--paper)', 'stroke-width': 2 }), S('text', { x: x + dx, y: y + 5, class: 'no', style: `fill:${ink(l.c)}`, text: l.no })); }
    const near = (a, b) => W[a].find(q => q[0] === b);
    for (const k in N.sch.n) for (const j in N.sch.n) if (+k < +j && near(+k, +j) && !at[+k].some(l => at[+j].includes(l) && l.m === 'tram')) { const a = T(N.sch.n[k]), b = T(N.sch.n[j]); if (Math.hypot(a[0] - b[0], a[1] - b[1]) < 130) gL.append(S('path', { d: `M${a}L${b}`, class: 'wk' })); }
    for (const k in N.sch.n) {
      const i = +k, [gx, gy, dir] = N.sch.n[k], [x, y] = T([gx, gy]), rail = at[i].filter(l => l.m === 'rail').length, big = rail > 1 || (rail && at[i].some(l => l.m === 'tram' || l.m === 'ferry')), main = rail >= 3 || nm(i) === '小叶车站', tram = !rail && at[i].every(l => l.m !== 'rail') && at[i].some(l => l.m === 'tram'), r = main ? 14 : big ? 11 : rail ? 8 : tram ? 5 : 7, f = () => side(stopParts(i)), gg = key(S('g', { class: 'sn', 'aria-label': nm(i), onclick: f }), f);
      gg.append(S('circle', { cx: x, cy: y, r: Math.max(20, r + 6), fill: 'transparent' }), main ? S('rect', { x: x - 21, y: y - 14, width: 42, height: 28, rx: 14, class: 'big' }) : S('circle', { cx: x, cy: y, r, class: big ? 'big' : 'sm' }));
      if (dir !== 'n') { const o = r + 8, A = { l: [x - o - (main ? 8 : 0), y + 5, 'end'], r: [x + o + (main ? 8 : 0), y + 5, 'start'], t: [x, y - o - 2, 'middle'], b: [x, y + o + 13, 'middle'], br: [x + r + 4, y + r + 16, 'start'] }[dir]; gg.append(S('text', { x: A[0], y: A[1], 'text-anchor': A[2], class: tram ? 'tn' : main ? 'mn' : 'nn', text: nm(i) })); } gS.append(gg);
    }
    svg.append(gL, gS); const host = $('#tr-rail'); host.append(svg); const small = innerWidth < 700; host.append(pan(svg, X, Y, small ? [480, 330, 760] : [X / 2, Y / 2, Y * 1.02 * innerWidth / (innerHeight - 50)]), el('p', { class: 'hint box', text: '点站名看换乘和首末班，点线路看每一站。虚线是渡轮和缆车，灰色细线是走路就到。' }));
  }

  // ---- the bus maps: true to the ground, lines that share a street drawn side by side
  const BM = [['小叶镇', l => l.g === '小叶镇' || (l.g === '跨区' && l.s.some(i => nm(i) === '小叶车站')), [8700, 7000, 2700]], ['初晴跨区线路', l => l.g === '跨区', [10200, 7400, 17800]], ['旧城区', l => l.no === '旧1' || l.no === '14' || l.no === '16', [10350, 10100, 2600]], ['海边小镇', l => ['海1', '14', '15', '20'].includes(l.no), [6300, 11150, 2000]], ['东岬和半岛', l => ['17', '18', '23', '24', '25'].includes(l.no), [15900, 10100, 7600]], ['椰风岛', l => l.no === '椰1', [6900, 15150, 2700]], ['眠风', l => l.g === '眠风', [23900, 10000, 10500]], ['樱花小镇', l => ['30', '31', '32'].includes(l.no), [21600, 12700, 3000]], ['枫林城', l => ['33', '34', '37', '39', '45'].includes(l.no), [24900, 6700, 2600]], ['白鹤城和灯河港', l => ['38', '39', '43', '44', 'T1'].includes(l.no), [24900, 12700, 3300]], ['星川', l => ['36', '39', '40', '41', 'N2', 'T2', 'T3'].includes(l.no), [25500, 10450, 2500]]];
  function busMap() {
    const host = $('#tr-bus'), bar = el('div', { class: 'chips', role: 'group', 'aria-label': '选地区' }), stage = el('div', { class: 'stage' }); host.append(bar, stage);
    const show = q => { [...bar.children].forEach((b, i) => b.setAttribute('aria-pressed', i === q)); stage.replaceChildren(...busSvg(BM[q])); }; BM.forEach((m, q) => bar.append(el('button', { type: 'button', text: m[0], onclick: () => show(q) }))); show(0);
  }
  function busSvg([name, ok, [cx, cy, span]]) {
    const L = N.lines.filter(l => (l.m === 'bus' || l.m === 'tram') && ok(l)), box = [cx - span * .8, cy - span * .8, cx + span * .8, cy + span * .8], svg = S('svg', { class: 'dg', role: 'group', 'aria-label': name + '巴士图' }), k = 1000 / span, X = x => (x - box[0]) * k, Y = y => (y - box[1]) * k, SZ = span * 1.6 * k;
    const cid = 'cb' + Math.random().toString(36).slice(2, 7); svg.append(S('defs', {}, S('clipPath', { id: cid }, S('rect', { x: 0, y: 0, width: SZ, height: SZ })))); const lay = S('g', { 'clip-path': `url(#${cid})` }); let d = ''; for (const c of N.coast) { for (let i = 0; i < c.length; i += 2) d += (i ? 'L' : 'M') + (X(c[i]) | 0) + ',' + (Y(c[i + 1]) | 0); d += 'Z'; } lay.append(S('path', { d, class: 'land', 'fill-rule': 'evenodd' })); svg.append(lay);
    // lines run side by side where they share a street: the ground is cut into cells and each cell remembers who passes
    const C = 14 / k, cells = new Map(), pts = L.map(l => { const o = []; for (const p of l.p) { for (let i = 0; i + 3 < p.length; i += 2) { const D = Math.hypot(p[i + 2] - p[i], p[i + 3] - p[i + 1]), n = Math.max(1, Math.ceil(D / C)); for (let j = 0; j < n; j++) o.push([p[i] + (p[i + 2] - p[i]) * j / n, p[i + 1] + (p[i + 3] - p[i + 1]) * j / n]); } const e = p.length; o.push([p[e - 2], p[e - 1]]); } return o; });
    pts.forEach((o, q) => o.forEach(p => { for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const K = Math.round(p[0] / C / 1.6 + a * .6) + ',' + Math.round(p[1] / C / 1.6 + b * .6); let s = cells.get(K); if (!s) cells.set(K, s = new Set()); s.add(q); } }));
    pts.forEach((o, q) => {
      const l = L[q], w = 6, of = o.map(p => { const s = [...(cells.get(Math.round(p[0] / C / 1.6) + ',' + Math.round(p[1] / C / 1.6)) || [q])].sort((a, b) => a - b); return (s.indexOf(q) - (s.length - 1) / 2) * w; }), sm = of.map((_, i) => { let a = 0, n = 0; for (let j = Math.max(0, i - 5); j <= Math.min(of.length - 1, i + 5); j++) { a += of[j]; n++; } return a / n; });
      const P = o.map((p, i) => { const a = o[Math.max(0, i - 3)], b = o[Math.min(o.length - 1, i + 3)]; let ux = b[0] - a[0], uy = b[1] - a[1]; if (ux < -1e-6 || (Math.abs(ux) < 1e-6 && uy < 0)) { ux = -ux; uy = -uy; } const m = Math.hypot(ux, uy) || 1; return [X(p[0]) - uy / m * sm[i], Y(p[1]) + ux / m * sm[i]]; }), dd = P.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ',' + p[1].toFixed(1)).join('');
      lay.append(S('path', { d: dd, fill: 'none', stroke: 'var(--paper)', 'stroke-width': w + 2, 'stroke-linejoin': 'round' }), S('path', { d: dd, fill: 'none', stroke: l.c, 'stroke-width': w - .4, 'stroke-linejoin': 'round', 'stroke-dasharray': l.night ? '9 5' : 'none' }), key(S('path', { d: dd, class: 'h', 'aria-label': l.n, onclick: () => lineCard(l) }), () => lineCard(l))); l.P = P;
    });
    const used = [], free = b => used.every(u => b[0] > u[2] || b[2] < u[0] || b[1] > u[3] || b[3] < u[1]), st = [...new Set(L.flatMap(l => l.s))].map(i => ({ i, x: X(N.nodes[i][1]), y: Y(N.nodes[i][2]), n: at[i].filter(l => L.includes(l)).length, e: L.some(l => l.s[0] === i || l.s[l.s.length - 1] === i), r: at[i].some(l => l.m === 'rail') || W[i].some(q => q[2] < 5 && at[q[0]].some(l => l.m === 'rail')) })).filter(s => s.x > 0 && s.y > 0 && s.x < SZ && s.y < SZ).sort((a, b) => (b.e + b.r) - (a.e + a.r) || b.n - a.n); for (const s of st) used.push([s.x - 7, s.y - 7, s.x + 7, s.y + 7]);
    const top = S('g'); for (const s of st) {
      const f = () => side(stopParts(s.i)), gg = key(S('g', { class: 'sn', 'aria-label': nm(s.i), onclick: f }), f), t = nm(s.i), z = s.e || s.r ? 15 : 12.5, w = [...t].reduce((a, c) => a + (c.charCodeAt(0) < 255 ? .56 : 1), 0) * z, r = s.r ? 9 : s.n > 1 ? 7.5 : 5.5;
      gg.append(S('circle', { cx: s.x, cy: s.y, r: 15, fill: 'transparent' }), S('circle', { cx: s.x, cy: s.y, r, class: s.r || s.n > 1 ? 'big' : 'sm' })); const g9 = r + 5; let best = null; for (const [x, y, a] of [[s.x + g9, s.y + 5, 'start'], [s.x - g9, s.y + 5, 'end'], [s.x, s.y - g9 - 2, 'middle'], [s.x, s.y + g9 + z - 2, 'middle'], [s.x + g9 - 2, s.y - g9, 'start'], [s.x + g9 - 2, s.y + g9 + z * .6, 'start'], [s.x - g9 + 2, s.y - g9, 'end'], [s.x - g9 + 2, s.y + g9 + z * .6, 'end']]) { const x0 = a === 'start' ? x : a === 'end' ? x - w : x - w / 2, b = [x0 - 1, y - z, x0 + w + 1, y + 3]; if (free(b)) { best = [x, y, a, b]; break; } }
      if (best) { used.push(best[3]); gg.append(S('text', { x: best[0], y: best[1], 'text-anchor': best[2], style: `font-size:${z}px`, class: s.e || s.r ? 'mn2' : 'tn', text: t })); } top.append(gg);
    }
    svg.append(top); const key9 = el('div', { class: 'key box' }); for (const l of L) key9.append(el('button', { type: 'button', onclick: () => lineCard(l) }, chip(l), el('span', { text: l.n }))); const small = innerWidth < 700, z = pan(svg, SZ, SZ, [SZ / 2, SZ / 2, small ? 760 : 1500]); return [svg, z, key9];
  }

  // ---- every line in one list
  function allLines() { const h = $('#tr-all'); for (const [m, t] of [['rail', '火车'], ['tram', '电车'], ['ferry', '渡轮'], ['cable', '缆车'], ['bus', '巴士']]) { const G = {}; for (const l of N.lines) if (l.m === m) (G[m === 'bus' ? '巴士 · ' + l.g : t] = G[m === 'bus' ? '巴士 · ' + l.g : t] || []).push(l); for (const q in G) { const u = el('ul', { class: 'ls' }); for (const l of G[q]) u.append(el('li', {}, chip(l), el('span', {}, go(l.n, () => lineCard(l)), el('small', { text: `${ends(l)}　${l.f} 到 ${l.l}，每 ${l.iv} 分钟` })))); h.append(el('h3', { text: q }), u); } } }

  // ---- how do I get there?
  let P2 = null; const places = () => P2 = P2 || new Map([...api.places().map(p => [p.n, p]), ...N.nodes.map((n, i) => [n[0], { n: n[0], x: n[1], y: n[2], i }])]);
  function access(p) { if (p.i !== undefined) return [[p.i, 0]]; return N.nodes.map((n, i) => [i, Math.hypot(n[1] - p.x, n[2] - p.y) * 1.3 / 72]).sort((a, b) => a[1] - b[1]).filter((q, i) => i < 1 || (q[1] < 16 && i < 8)); }
  /** asked three times with a different dislike of changing, because the quickest way to a pier is not always the simplest way to catch the boat */
  function search(A, B, T0) { const o = [4, 11, 22].map(p => find1(A, B, T0, p)).filter(Boolean), v = q => q.t1 - q.t0 + 5 * q.o.filter(e => e.l).length + q.o.reduce((a, e) => a + (e.walk || 0) * .3, 0); return o.sort((a, b) => v(a) - v(b))[0] || null; }
  function find1(A, B, T0, pen) {
    const best = new Map(), from = new Map(), Q = [], end = new Map(B.n), push = (i, t, c, via) => { const o = best.get(i); if (o !== undefined && o <= c) return; best.set(i, c); from.set(i, via); Q.push([c, t, i]); }; let goal = null;
    for (const [i, w] of A.n) push(i, T0 + w, T0 + w * 1.25, { walk: w, a: null, b: i, t0: T0, t1: T0 + w });
    while (Q.length) {
      let q = 0; for (let j = 1; j < Q.length; j++) if (Q[j][0] < Q[q][0]) q = j; const [c, t, i] = Q.splice(q, 1)[0]; if (c > best.get(i)) continue; if (goal && c >= goal[0]) break;
      if (end.has(i)) { const w = end.get(i), g = c + w * 1.25; if (!goal || g < goal[0]) goal = [g, i, t, w]; }
      const V = from.get(i); if (!(V && V.wk2)) for (const [j, d, m] of W[i]) push(j, t + m, c + m * 1.3 + .5, { walk: m, a: i, b: j, t0: t, t1: t + m, d, wk2: 1, pv: V });
      for (const l of at[i]) for (const r of runs(l)) for (let k = 0; k < r.s.length - 1; k++) if (r.s[k] === i) { const wait = V && V.l ? t + 1.5 : t, D = deps(l); let dep = null; for (const day of [-1440, 0, 1440]) { for (const x of D) if (x + day + r.t[k] >= wait - .01) { dep = x + day + r.t[k]; break; } if (dep !== null) break; } if (dep === null) continue; for (let j = k + 1; j < r.s.length; j++) { const T = dep + r.t[j] - r.t[k]; push(r.s[j], T, c + (T - t) + pen, { l, r, a: i, b: r.s[j], k, j, t0: dep, t1: T, pv: V }); } }
    }
    if (!goal) return null; const o = []; let v = from.get(goal[1]); while (v) { o.unshift(v); if (v.a === null) break; v = v.pv; } if (goal[3] > .5) o.push({ walk: goal[3], a: goal[1], b: null, t0: goal[2], t1: goal[2] + goal[3] }); return { o, t0: T0, t1: goal[2] + goal[3] };
  }
  function planner() {
    const h = $('#tr-go'), dl = el('datalist', { id: 'pl' }), sel = [...places().values()]; for (const p of sel) dl.append(el('option', { value: p.n }));
    const inp = (id, l, v) => el('label', {}, el('span', { text: l }), el('input', { id, list: 'pl', value: v, autocomplete: 'off', placeholder: '站名、地方或店名' }));
    h.append(dl, el('form', { id: 'pf', onsubmit: e => { e.preventDefault(); plan(); } }, inp('from', '从', '小叶车站'), el('button', { type: 'button', class: 'sw', 'aria-label': '对调出发地和目的地', text: '⇅', onclick: () => { const a = $('#from').value; $('#from').value = $('#to').value; $('#to').value = a; plan(); } }), inp('to', '到', '白绒山顶站'), el('label', {}, el('span', { text: '出发时间' }), el('input', { id: 'when', type: 'time', value: '09:00', required: '' })), el('button', { type: 'submit', class: 'go', text: '怎么去' })), el('div', { id: 'pr', 'aria-live': 'polite' })); plan();
  }
  const look = v => { v = v.trim(); if (!v) return null; const M = places(); if (M.has(v)) return M.get(v); return [...M.values()].filter(p => p.n.includes(v)).sort((a, b) => a.n.length - b.n.length)[0] || null; };
  function plan() {
    const a = look($('#from').value), b = look($('#to').value), out = $('#pr'); out.replaceChildren(); const say = t => out.append(el('p', { text: t })); if (!a || !b) return say(`没有找到「${(!a ? $('#from') : $('#to')).value}」。可以试试站名、地名或店名。`); $('#from').value = a.n; $('#to').value = b.n; if (a.n === b.n) return say('已经在这里了。');
    const T0 = mins($('#when').value || '09:00'), R = search({ n: access(a) }, { n: access(b) }, T0), direct = Math.hypot(a.x - b.x, a.y - b.y) * 1.3 / 72; if (!R || (direct < 25 && direct <= R.t1 - T0)) return say(`走过去就好，大约 ${Math.max(1, Math.round(direct))} 分钟。`);
    const legs = R.o.filter(v => v.l || v.walk > .5), rides = legs.filter(v => v.l), next = rides.some(v => v.t0 >= 1440 + 180) || rides[0].t0 - T0 > 180;
    out.append(el('p', { class: 'sum' }, el('b', { text: `${Math.round(R.t1 - T0)} 分钟` }), ` ${hm(T0)} 出发，${hm(R.t1)} 到，` + (rides.length > 1 ? `换 ${rides.length - 1} 次车` : '不用换车')));
    if (next) out.append(el('p', { class: 'warn', text: '这个时间中间有一段已经收班，要等到早上的首班车。' }));
    const u = el('ol', { class: 'legs' }); for (const v of legs) {
      if (v.l) { const n = v.j - v.k, D = deps(v.l), late = v.t0 - v.r.t[v.k], lastRun = Math.abs(((late % 1440) + 1440) % 1440 - D[D.length - 1] % 1440) < .5; const wait = Math.round(v.t0 - (legs.indexOf(v) ? legs[legs.indexOf(v) - 1].t1 : T0)); if (wait > 4) u.append(el('li', { class: 'w' }, el('span', { text: `等 ${wait} 分钟` }))); u.append(el('li', { style: `--c:${v.l.c}` }, el('b', { text: hm(v.t0) + ' ' + nm(v.a) }), el('span', {}, chip(v.l), ' ', go(v.l.n, () => lineCard(v.l)), ` 往${v.r.to}，坐 ${n} 站，${Math.max(1, Math.round(v.t1 - v.t0))} 分钟` + (lastRun ? '（这是末班车）' : '')), el('span', { text: `${hm(v.t1)} 在 ${nm(v.b)} 下车` }))); }
      else u.append(el('li', { class: 'w' }, el('span', { text: `走 ${Math.max(1, Math.round(v.walk))} 分钟到 ${v.b === null ? b.n : nm(v.b)}` })));
    } out.append(u);
    const segs = legs.map(v => v.l ? { l: v.l, p: ride(v) } : { p: [[...(v.a === null ? [a.x, a.y] : N.nodes[v.a].slice(1, 3)), ...(v.b === null ? [b.x, b.y] : N.nodes[v.b].slice(1, 3))]] }), all = segs.flatMap(s => s.p.flat()), xs = all.filter((_, i) => !(i & 1)), ys = all.filter((_, i) => i & 1);
    out.append(el('p', { class: 'act' }, go('在地图上看这条路线', () => onMap({ k: 'way', segs, t: `${a.n} 到 ${b.n}，${Math.round(R.t1 - T0)} 分钟` }, Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)))));
  }
  function ride(v) { const m = v.l.p.length, fwd = v.r === runs(v.l)[0]; return fwd ? v.l.p.slice(v.k, v.j) : v.l.p.slice(m - v.j, m - v.k); }

  // ---- all lines on the big map: one press on 交通
  const KINDS = [['rail', '火车'], ['bus', '巴士'], ['tram', '电车'], ['ferry', '船'], ['cable', '缆车']], off9 = new Set(), STEP = 12;
  let on = false, sel = null, geo = null, drawn = [];
  function set(v) {
    on = v; sel = null; mode = null; $('#trOn').hidden = true; $('#transit').setAttribute('aria-pressed', on); $('#tp').hidden = !on; $('#card').hidden = true;
    if (on) { if (Heights.on) Heights.set(false); if (Under.on) Under.set(false); if (!geo) prepare(); if (!$('#tKeys').children.length) keys(); } api.redraw();
  }
  function keys() {
    for (const [m, t] of KINDS) { const L = N.lines.filter(l => l.m === m), b = el('button', { type: 'button', 'aria-pressed': true, 'aria-label': `${t}，${L.length} 条`, onclick: () => { off9.has(m) ? off9.delete(m) : off9.add(m); b.setAttribute('aria-pressed', !off9.has(m)); if (sel && off9.has(sel.m)) { sel = null; $('#card').hidden = true; } api.redraw(); } }, el('i', { class: 'k-' + m }), t); $('#tKeys').append(b); }
  }
  /** every line as points at most 12 m apart; where lines share a street or a track each takes its own lane. The lane is counted from the way the first of them runs, so nobody changes sides on the way */
  function prepare() {
    const GR = { rail: 'r', bus: 'b', tram: 'b', ferry: 'f', cable: 'c' }, Q = 22, cells = new Map(), key9 = (g, x, y) => g + Math.round(x / Q) + ',' + Math.round(y / Q);
    geo = N.lines.map((l, q) => {
      const o = []; let first = true; for (const p of l.p) { for (let i = 0; i + 1 < p.length; i += 2) { const x = p[i], y = p[i + 1]; if (o.length) { const a = o[o.length - 1], D = Math.hypot(x - a[0], y - a[1]); if (D < .5) continue; const n = l.m === 'ferry' || l.m === 'cable' ? Math.ceil(D / 60) : Math.ceil(D / STEP); for (let j = 1; j < n; j++) o.push([a[0] + (x - a[0]) * j / n, a[1] + (y - a[1]) * j / n]); } o.push([x, y]); } first = false; }
      const n = o.length, dir = o.map((_, i) => { const a = o[Math.max(0, i - 2)], b = o[Math.min(n - 1, i + 2)], m = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / m, (b[1] - a[1]) / m]; }); return { l, q, o, dir, g: GR[l.m] };
    });
    for (const G of geo) G.o.forEach((p, i) => { const s = new Set(); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) s.add(key9(G.g, p[0] + a * Q * .45, p[1] + b * Q * .45)); for (const K of s) { let c = cells.get(K); if (!c) cells.set(K, c = new Map()); if (!c.has(G.q)) c.set(G.q, G.dir[i]); } });
    for (const G of geo) {
      const n = G.o.length, raw = G.o.map((p, i) => { const c = cells.get(key9(G.g, p[0], p[1])); if (!c || c.size < 2) return 0; const d = G.dir[i], s = [...c].filter(([, e]) => Math.abs(e[0] * d[0] + e[1] * d[1]) > .7).map(e => e[0]).sort((a, b) => a - b); if (s.length < 2) return 0; const r = c.get(s[0]), f = r[0] * d[0] + r[1] * d[1] < 0 ? -1 : 1; return Math.max(-3.5, Math.min(3.5, s.indexOf(G.q) - (s.length - 1) / 2)) * f; });
      const S9 = 7, sum = [0]; for (let i = 0; i < n; i++) sum.push(sum[i] + raw[i]); G.s = raw.map((_, i) => { const a = Math.max(0, i - S9), b = Math.min(n, i + S9 + 1); return (sum[b] - sum[a]) / (b - a); });
      G.b = []; for (let i = 0; i < n; i += 40) { const e = Math.min(n - 1, i + 40), b = [1e9, 1e9, -1e9, -1e9]; for (let j = i; j <= e; j++) { const p = G.o[j]; b[0] = Math.min(b[0], p[0]); b[1] = Math.min(b[1], p[1]); b[2] = Math.max(b[2], p[0]); b[3] = Math.max(b[3], p[1]); } G.b.push([i, e, b]); }
    }
  }
  const seen9 = l => !off9.has(l.m), local = l => l.m === 'bus' && l.g !== '跨区', shows = l => seen9(l) || l === sel;
  const wide = (l, k) => { const z = Math.max(0, Math.min(1, (Math.log2(k) + 5.4) / 6)); return l.m === 'rail' ? 3.2 + 3.4 * z : l.m === 'bus' ? (local(l) ? 1.3 : 1.7) + 2.9 * z : 2.1 + 2.6 * z; };
  function live(g, view, sx, sy, vw, vh) {
    const k = view.k, x0 = -40, y0 = -40, x1 = vw + 40, y1 = vh + 40; drawn = []; g.save(); g.fillStyle = 'rgba(255,250,240,.52)'; g.fillRect(0, 0, vw, vh); g.lineJoin = 'round'; g.lineCap = 'round';
    const rank = l => l === sel ? 9 : { ferry: 0, bus: local(l) ? 1 : 2, tram: 3, cable: 4, rail: 5 }[l.m], L = geo.filter(G => shows(G.l)).sort((a, b) => rank(a.l) - rank(b.l)), gap = Math.max(0, Math.min(1, (Math.log2(k) + 4.6) / 3));
    for (const G of L) {
      const w = wide(G.l, k), step = Math.max(1, Math.min(20, Math.floor(1.6 / (STEP * k)))), lane = (G.g === 'r' ? 5 : 4.4) * (.25 + .75 * gap) * w / wide(G.l, 1.2) * (G.l.m === 'rail' ? 1.2 : 1), P = []; let run = null;
      for (const [a, e, b] of G.b) {
        if (sx(b[2]) < x0 || sx(b[0]) > x1 || sy(b[3]) < y0 || sy(b[1]) > y1) { run = null; continue; }
        if (!run) P.push(run = []); for (let i = a; ; i = Math.min(e, i + step)) { const p = G.o[i], d = G.dir[i], s = G.s[i] * lane; if (!(run.length && i === a)) run.push([sx(p[0]) - d[1] * s, sy(p[1]) + d[0] * s]); if (i >= e) break; }
      }
      if (P.length) drawn.push({ l: G.l, P, w });
    }
    const path = P => { g.beginPath(); for (const r of P) r.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); };
    for (const d of drawn) {
      const l = d.l, dim = sel && l !== sel, w = l === sel ? d.w + 2.5 : d.w; path(d.P); g.setLineDash([]); g.globalAlpha = dim ? .22 : 1; g.strokeStyle = l.m === 'ferry' ? 'rgba(255,250,240,.75)' : '#fffaf0'; g.lineWidth = w + (l.m === 'bus' ? 1.2 : 2.6) * (.5 + .5 * gap); g.stroke();
      g.strokeStyle = l.c; g.lineWidth = w; if (l.m === 'ferry') g.setLineDash([.1, w * 2.1]); else if (l.m === 'cable') g.setLineDash([w * 2.4, w * 1.9]); g.stroke(); g.setLineDash([]);
      if (l.m === 'rail' && !dim && w > 4) { g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = w * .22; g.stroke(); }
    }
    g.restore();
  }
  function liveOver(g, view, sx, sy, vw, vh, hits, text, taken) {
    const k = view.k, S9 = sel && new Set(sel.s), free = b => taken.every(t => b[0] > t[2] || b[2] < t[0] || b[1] > t[3] || b[3] < t[1]), O = []; g.save();
    N.nodes.forEach((n, i) => {
      const L = at[i].filter(shows); if (!L.length) return; const mine = S9 && S9.has(i), rail = L.some(l => l.m === 'rail'), other = L.some(l => l.m === 'ferry' || l.m === 'cable'), tram = L.some(l => l.m === 'tram'), big = L.filter(l => l.m === 'rail').length > 1, end = L.some(l => l.s[0] === i || l.s[l.s.length - 1] === i);
      if (!mine && k < (big ? 0 : rail ? .035 : other ? .07 : tram ? .16 : end ? .2 : .3)) return; const x = sx(n[1]), y = sy(n[2]); if (x < -30 || y < -20 || x > vw + 30 || y > vh + 20) return; O.push({ i, n, x, y, rail, other, tram, big, end, mine, w: (mine ? 100 : 0) + (big ? 20 : rail ? 10 : other ? 6 : tram ? 4 : end ? 2 : 0) + L.length * .1 });
    }); O.sort((a, b) => b.w - a.w);
    for (const o of [...O].reverse()) { const dim = S9 && !o.mine, r = o.r = (o.big ? 7 : o.rail ? 5.5 : o.other ? 5 : 3.8) * (k < .05 ? .75 : k > 1 ? 1.25 : 1) + (o.mine ? 1 : 0), one = at[o.i].filter(shows); g.globalAlpha = dim ? .3 : 1; g.beginPath(); g.arc(o.x, o.y, r, 0, 7); g.fillStyle = '#fffdf8'; g.fill(); g.lineWidth = o.big ? 3 : o.rail ? 2.6 : 2; g.strokeStyle = o.mine ? sel.c : o.big || one.length > 1 ? '#3a2c1e' : one[0].c; g.stroke(); g.globalAlpha = 1; hits.push([o.x, o.y, Math.max(o.rail ? 18 : 13, r + 5), { stop: o.i, x: o.n[1], y: o.n[2] }]); }
    for (const o of O) taken.push([o.x - o.r, o.y - o.r, o.x + o.r, o.y + o.r]);
    // numbers on the lines first, then the names of the stops
    const chips = d => { const l = d.l; if (sel ? l !== sel : k < (l.m === 'rail' ? .02 : l.m === 'bus' ? (local(l) ? .22 : .075) : .05)) return; const fs = l === sel ? 13 : 11.5, w = Math.max(20, l.no.length * fs * .66 + (/[^\x00-\x7f]/.test(l.no) ? 6 : 0) + 9), h = fs + 6; let n = 0, last = null; const every = l === sel ? 300 : 460;
      for (const r of d.P) { let acc = every * .62; for (let i = 1; i < r.length; i++) { const a = r[i - 1], b = r[i], D = Math.hypot(b[0] - a[0], b[1] - a[1]); acc += D; if (acc < (n ? every : 90)) continue; const x = b[0], y = b[1], q = [x - w / 2 - 2, y - h / 2 - 2, x + w / 2 + 2, y + h / 2 + 2]; if (x < 30 || y < 20 || x > vw - 30 || y > vh - 20 || !free(q)) continue; if (last && Math.hypot(x - last[0], y - last[1]) < every * .5) continue; taken.push(q); last = [x, y]; acc = 0; n++; g.fillStyle = '#fffaf0'; rr(g, x - w / 2 - 1.5, y - h / 2 - 1.5, w + 3, h + 3, 6); g.fill(); g.fillStyle = l.c; rr(g, x - w / 2, y - h / 2, w, h, 5); g.fill(); g.fillStyle = ink(l.c); g.font = `700 ${fs}px system-ui,"PingFang SC","Microsoft YaHei",sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(l.no, x, y + .5); hits.push([x, y, 15, { line: l }]); if (n >= (l === sel ? 9 : 5)) return; } } };
    for (const d of [...drawn].reverse()) if (d.l.m !== 'bus' || sel) chips(d);
    const name = o => { const s = o.big ? 14 : o.rail ? 13 : 12, st = { c: '#2b221a', w: o.rail || o.mine ? 700 : 600, hw: 4 }, t = o.n[0], w = t.length * s / 2, d = o.r + 5; return text(t, o.x, o.y + d + s * .55, s, st) || text(t, o.x, o.y - d - s * .55, s, st) || text(t, o.x + d + w, o.y, s, st) || text(t, o.x - d - w, o.y, s, st); };
    for (const o of O) if (o.mine || (!sel && k >= (o.big ? .03 : o.rail ? .05 : o.other ? .1 : o.tram ? .5 : o.end ? .55 : 1))) name(o);
    if (!sel) for (const d of [...drawn].reverse()) if (d.l.m === 'bus') chips(d);
    g.restore();
  }
  /** the line under the finger; where several run together all of them are named */
  function tapLine(px, py, hit) {
    if (!on) return false; if (hit && hit.stop !== undefined) return false; if (hit && hit.line) { pickLine(hit.line, []); return true; }
    const o = []; for (const d of drawn) { let b = 1e9; for (const r of d.P) for (let i = 1; i < r.length; i++) { const [x, y] = r[i - 1], ux = r[i][0] - x, uy = r[i][1] - y, f = Math.max(0, Math.min(1, ((px - x) * ux + (py - y) * uy) / (ux * ux + uy * uy || 1))); b = Math.min(b, Math.hypot(x + ux * f - px, y + uy * f - py)); } if (b < 13) o.push([b, d.l]); }
    o.sort((a, b) => a[0] - b[0]); if (o.length) { pickLine(o[0][1], o.slice(1).map(q => q[1])); return true; }
    if (sel && !hit) { sel = null; $('#card').hidden = true; api.redraw(); return true; } return false;
  }
  function pickLine(l, also) {
    sel = l; api.card(`${l.no} ${l.n}`, [`${NAME[l.m]} · ${ends(l)} · ${l.km[l.km.length - 1]} 公里，全程 ${Math.round(l.t[l.t.length - 1])} 分钟`, `首班 ${l.f}，末班 ${l.l}，每 ${l.iv} 分钟一班` + (l.ive !== l.iv ? `，晚上每 ${l.ive} 分钟` : '')]);
    const c = $('#card'), t = c.firstChild; t.replaceChildren(chip(l), ' ' + l.n); c.lastChild.onclick = () => { sel = null; c.hidden = true; api.redraw(); };
    c.append(el('div', { class: 'tst' }, ...l.s.map((i, q) => el('button', { type: 'button', onclick: () => { const n = N.nodes[i]; api.fly(n[1], n[2], Math.max(.9, api.k())); api.stop(i); } }, nm(i), el('small', { text: q ? Math.round(l.t[q]) + ' 分' : '起点' })))));
    if (also.length) c.append(el('div', { class: 'tal' }, '这里还有', ...also.slice(0, 9).map(q => el('button', { type: 'button', 'aria-label': q.n, onclick: () => pickLine(q, [l, ...also.filter(z => z !== q)]) }, chip(q)))));
    c.append(el('div', { class: 'tbt' }, el('button', { type: 'button', text: '看整条线', onclick: () => fitLine(l) }), el('button', { type: 'button', text: '时刻表', onclick: () => { $('#tr').hidden = false; tab('all'); lineCard(l); } }))); api.redraw();
  }
  function fitLine(l) { const P = l.p.flat(), xs = P.filter((_, i) => !(i & 1)), ys = P.filter((_, i) => i & 1); api.fit(Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)); }
  /** what a stop's card shows on the big map: each line that calls there */
  const stopChips = i => el('div', { class: 'tal' }, ...at[i].map(l => el('button', { type: 'button', 'aria-label': l.n, onclick: () => { if (!on) set(true); pickLine(l, []); } }, chip(l), el('small', { text: `每 ${l.iv} 分钟` }))));

  // ---- on the big map
  function under(g, view, sx, sy, vw, vh) {
    if (!N) return; if (on && !mode) return live(g, view, sx, sy, vw, vh); if (!mode) return; const k = view.k, line = p => { g.beginPath(); for (let i = 0; i < p.length; i += 2) i ? g.lineTo(sx(p[i]), sy(p[i + 1])) : g.moveTo(sx(p[0]), sy(p[1])); }, st = (c, w, d) => { g.strokeStyle = c; g.lineWidth = w; g.setLineDash(d || []); g.stroke(); }; g.save(); g.lineJoin = g.lineCap = 'round';
    if (mode) { g.fillStyle = 'rgba(255,250,240,.38)'; g.fillRect(0, 0, vw, vh); const L = mode.segs, w = Math.max(5, Math.min(11, k * 5)); for (const s of L) for (const p of s.p) { line(p); st('#fffaf0', w + 5); } for (const s of L) for (const p of s.p) { line(p); st(s.l ? s.l.c : '#5a4630', s.l ? w : 4, s.l ? null : [2, 9]); } }
    g.restore();
  }
  function paint(g, view, sx, sy, vw, vh, hits, text, taken) {
    if (!N || mode) return; if (on) return liveOver(g, view, sx, sy, vw, vh, hits, text, taken); const k = view.k; g.save();
    for (let i = 0; i < N.nodes.length; i++) {
      const n = N.nodes[i], bus = !/[rfc]/.test(n[3]); if (k < (bus ? .62 : 9e9)) continue; const x = sx(n[1]), y = sy(n[2]); if (x < -20 || y < -20 || x > vw + 20 || y > vh + 20) continue; const r = Math.min(8.5, 5 + k * 1.6), c = /t/.test(n[3]) ? '#3f8f8c' : '#2f7d4c';
      { g.fillStyle = '#fffaf0'; rr(g, x - r - 1.2, y - r - 1.2, r * 2 + 2.4, r * 2 + 2.4, 4); g.fill(); g.fillStyle = c; rr(g, x - r, y - r, r * 2, r * 2, 3); g.fill(); g.fillStyle = '#fff'; g.fillRect(x - r * .58, y - r * .55, r * 1.16, r * .92); g.fillStyle = c; g.fillRect(x - r * .4, y - r * .38, r * .8, r * .36); g.fillStyle = '#fff'; g.fillRect(x - r * .5, y + r * .42, r * .28, r * .2); g.fillRect(x + r * .22, y + r * .42, r * .28, r * .2); taken.push([x - r, y - r, x + r, y + r]); if (k > 1.5) text(n[0], x, y + r + 9, 11.5, { c: '#24583a', w: 600, hw: 3 }); }
      hits.push([x, y, 18, { stop: i, x: n[1], y: n[2] }]);
    } g.restore();
  }
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
  const stopAt = i => { $('#tr').hidden = false; tab(built.tab || 'go'); side(stopParts(i)); };
  const brief = i => [N.nodes[i][4] + ' · ' + at[i].map(l => l.no + ' ' + l.n).join('、')], find = n => idx.get(n);
  return { init, open, set, tapLine, stopChips, get on() { return on; }, paint, under, clear, stopAt, brief, find, nodes: () => N ? N.nodes : [], lines: () => N ? N.lines : [], search: (a, b, t) => search({ n: access(look(a)) }, { n: access(look(b)) }, t) };
})();
