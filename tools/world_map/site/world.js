// Decodes world.json (delta coded decimetres) and answers "what is inside this box?"
const World = (() => {
  const W = {}, CELL = 500;
  function dec(a, q) { const n = a.length, o = new Float32Array(n); let x = 0, y = 0; for (let i = 0; i < n; i += 2) { x += a[i]; y += a[i + 1]; o[i] = x / q; o[i + 1] = y / q; } return o; }
  function bbox(p, b) { b = b || [1e9, 1e9, -1e9, -1e9]; for (let i = 0; i < p.length; i += 2) { if (p[i] < b[0]) b[0] = p[i]; if (p[i] > b[2]) b[2] = p[i]; if (p[i + 1] < b[1]) b[1] = p[i + 1]; if (p[i + 1] > b[3]) b[3] = p[i + 1]; } return b; }
  class Index {
    constructor(items) { this.items = items; this.g = new Map(); items.forEach((it, i) => { const b = it.b; for (let x = Math.floor(b[0] / CELL); x <= b[2] / CELL; x++) for (let y = Math.floor(b[1] / CELL); y <= b[3] / CELL; y++) { const k = x * 4096 + y; let a = this.g.get(k); if (!a) this.g.set(k, a = []); a.push(i); } }); this.m = new Uint32Array(items.length); this.t = 0; }
    query(x0, y0, x1, y1) {
      const o = [], t = ++this.t;
      for (let x = Math.floor(x0 / CELL); x <= x1 / CELL; x++) for (let y = Math.floor(y0 / CELL); y <= y1 / CELL; y++) { const a = this.g.get(x * 4096 + y); if (a) for (const i of a) if (this.m[i] !== t) { this.m[i] = t; const b = this.items[i].b; if (b[0] <= x1 && b[2] >= x0 && b[1] <= y1 && b[3] >= y0) o.push(i); } }
      return o.sort((a, b) => a - b).map(i => this.items[i]);
    }
  }
  function polys(list) { return list.map(rs => { const r = rs.map(a => dec(a, 10)); return { r, b: bbox(r[0]) }; }); }
  function load(J) {
    W.J = J;
    W.land = polys(J.land); W.lakes = polys(J.lakes); W.rivers = polys(J.rivers); W.fades = (J.fade || []).map(f => { const ps = polys(f.p), b = ps.map(q => q.b), r = f.q[2] * 2.2; return { ps, w: f.w && polys(f.w), m: f.m, q: f.q, c: f.c, b: [Math.min(f.q[0] - r, ...b.map(v => v[0])), Math.min(f.q[1] - r, ...b.map(v => v[1])), Math.max(f.q[0] + r, ...b.map(v => v[2])), Math.max(f.q[1] + r, ...b.map(v => v[3]))] }; }); for (const c of J.cold || []) W.rivers[c[0]].s = c[1]; W.water = [...W.lakes, ...W.rivers]; W.crops = J.crops || []; W.zones = J.zones || [];
    W.roads = J.roads.map(r => { const p = dec(r.p, 10); return { ...r, p, b: bbox(p).map((v, i) => v + (i < 2 ? -9 : 9)), br: (r.br || []).map((a, i) => { const d = dec(a, 10); d.t = r.bt ? r.bt[i] : 0; return d; }), st: (r.st || []).map(a => dec(a, 10)), tn: (r.tn || []).map(a => dec(a, 10)), ov: (r.ov || []).map(a => dec(a, 10)), od: r.od ? polys(r.od.flat()) : null, op: (r.op || []).map(a => dec(a, 10)), oa: (r.oa || []).map(a => dec(a, 10)), un: (r.un || []).map(a => ({ p: dec(a[0], 10), w: a[1], a: a[2], b: a[3] })) }; });
    W.rails = J.rails.map(r => { const p = dec(r.p, 10); return { ...r, p, b: bbox(p), br: (r.br || []).map(a => dec(a, 10)), tn: (r.tn || []).map(a => dec(a, 10)), bk: (r.bk || []).map(a => dec(a, 10)), cu: (r.cu || []).map(a => dec(a, 10)), sh: (r.sh || []).map(a => dec(a, 10)) }; }); W.tu = (J.tu || []).map(t => { const p = t.p.map(v => v / 50), q = t.q.map(v => v / 50); return { ...t, p, q, b: bbox(p.concat(q)) }; });
    W.areas = J.areas.map(a => { const ps = polys(a.g); let b = null; for (const q of ps) b = b ? [Math.min(b[0], q.b[0]), Math.min(b[1], q.b[1]), Math.max(b[2], q.b[2]), Math.max(b[3], q.b[3])] : q.b.slice(); return { ...a, ps, b: b || [0, 0, 0, 0] }; });
    W.lines = J.lines.map(l => { const p = dec(l.p, 10); return { ...l, p, b: bbox(p).map((v, i) => v + (i < 2 ? -12 : 12)) }; });
    W.nav = J.nav || []; W.sea = (J.sea || []).map(s => { const p = dec(s.p, 10); return { ...s, p, b: bbox(p) }; }); W.cont = J.cont.map(c => { const p = dec(c.slice(1), 1); return { z: c[0], p, b: bbox(p) }; });
    W.blds = J.blds.map((d, id) => {
      const f = d[0], parts = []; let b = [1e9, 1e9, -1e9, -1e9];
      for (let i = 0; i < f.length; i += 7) { const p = { x: f[i] / 10, y: f[i + 1] / 10, w: f[i + 2] / 10, d: f[i + 3] / 10, a: f[i + 4] / 1000, roof: J.roofs[f[i + 5]], col: J.cols[f[i + 6]] }; parts.push(p); const r = Math.hypot(p.w, p.d) / 2; b = [Math.min(b[0], p.x - r), Math.min(b[1], p.y - r), Math.max(b[2], p.x + r), Math.max(b[3], p.y + r)]; }
      const h = d[2]; return { id, parts, kind: J.kinds[d[1]], h, addr: d[3] ? [J.streets[d[3][0]], d[3][1]] : null, name: d[4] || null, who: d[5] || null, door: d[6] ? [d[6][0] / 10, d[6][1] / 10] : null, dr: d[6] && d[6].length > 2 ? [d[6][2] * Math.PI / 180, d[6][3]] : null, use: d[7] ? J.uses[d[7] - 1] : null, b: [b[0], b[1], b[2] + h * 2, b[3] + h * 2], x: parts[0].x, y: parts[0].y };
    }); for (const i of J.gear || []) W.blds[i].gear = 1;
    W.pts = []; for (let i = 0; i < J.pts.length; i += 5) { const x = J.pts[i + 1] / 10, y = J.pts[i + 2] / 10, n = J.ptk[J.pts[i]], r = ({ turbine: 60, turbase: 62, offplat: 24, solarrow2: 10, towercrane: 44, solarrow: 10, clararm: 14, mast: 13, cartrans: 9, lorry: 7, greattree: 42, crane: 18, skytower: 104, ferris: 44, keep: 30, pagoda: 15, coaster: 28, ferryboat: 24, trawler: 16, portcrane: 18, roofcrown: 28, railcar: 12, rescueloco: 10, cranecar: 10, flatcar: 10, tramcar: 9, damgate: 14 })[n] || (n.startsWith('windmill') ? 16 : n.startsWith('rb_') ? 11 : 8); W.pts.push({ n, x, y, a: J.pts[i + 3] / 100, s: J.pts[i + 4] / 100, b: [x - r, y - r, x + r, y + r] }); }
    W.rv = J.rv.map(r => ({ n: r.n, p: dec(r.p, 1), c: 'river', w: 50 })); W.pois = J.pois; if (J.bt) W.bt = { x: J.bt.x, y: J.bt.y, out: dec(J.bt.out, 10), gaps: J.bt.gaps, pill: J.bt.pill, skip: J.bt.skip }; W.labels = J.labels;
    W.jk = (J.jk || []).map(j => { const ps = polys(j.g); return { c: j.c, ps, b: ps[0].b }; });
    W.falls = (J.falls || []).map(f => { const q = [...f.l, ...f.r, ...f.f, ...f.c.flat(2)]; return { ...f, b: bbox(q) }; });
    Canyon.load(J.cany);
    W.tj = (J.tj || []).map(j => { const g = j.g.map(a => dec(a, 20)); return { c: j.c, x: j.x, y: j.y, a: j.a, w: j.b, g, l: j.l.map(a => dec(a, 20)), b: bbox(g[0]) }; }); W.i_tj = new Index(W.tj);
    W.sfs = (J.sf?.fs || []).map(([z, x, y, dx, dy, q]) => { const p = dec(q, 20); return { z, x, y, dx, dy, p, b: bbox(p) }; }); W.i_sfs = new Index(W.sfs);
    if (J.sf) { const pc = (q, x) => { const r = q.map(a => dec(a, 20)); return { ...x, r, b: bbox(r[0]) }; }, ln = (a, t) => { const p = dec(a, 20); return { t, p, b: bbox(p) }; }; W.sfb = (J.sf.bl || []).map(([q, x, y, dx, dy, c]) => { const p = dec(q, 20); return { p, x, y, dx, dy, c, b: bbox(p) }; }); W.sfm = []; for (const [m, z, v] of J.sf.m) for (const q of v) W.sfm.push(pc(q, { m, z })); W.sff = J.sf.f.flatMap(([z, v]) => v.map(q => pc(q, { z }))); W.sfw = J.sf.w.flatMap(([z, v]) => v.map(q => pc(q, { z }))); W.sfl = []; for (const t of ['bo', 'mo', 'ed', 'pa']) for (const a of J.sf[t]) W.sfl.push(ln(a, t)); for (const [t, a] of J.sf.mk) W.sfl.push(ln(a, t)); for (const k of ['sfm', 'sff', 'sfw', 'sfl']) W['i_' + k] = new Index(W[k]); }
    for (const k of ['jk', 'falls', 'land', 'lakes', 'water', 'roads', 'rails', 'tu', 'areas', 'lines', 'cont', 'blds', 'pts']) W['i_' + k] = new Index(W[k]);
  }
  W.load = load; return W;
})();
