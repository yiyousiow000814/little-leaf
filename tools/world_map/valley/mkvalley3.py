import re,colorsys,math
s=open('/tmp/valley_v2.js').read(); homes=open('/tmp/homes.js').read(); art3=open('/tmp/art3.js').read()
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
# ---- colours: the paper-warm palette of the map instead of blue twilight
def conv(R,G,B):
    h,l,sa=colorsys.rgb_to_hls(R/255,G/255,B/255);d=h*360
    if 195<=d<=310 and sa<.5 and l>.12: h,sa=40/360,sa*.42
    elif 170<=d<=310 and l>.8: h,sa,l=46/360,min(sa,.75),min(l,.92)
    elif 215<=d<=310: sa*=.62;h=(h*360-(6 if d>250 else 0))/360;l=min(.9,l*1.12+.04)
    elif sa>.75 and .25<l<.8: sa*=.8
    return [round(v*255) for v in colorsys.hls_to_rgb(h,l,sa)]
def warm(t):
    t=re.sub(r"rgba\((?:4|6|10|30|20|34|8),\s*(?:8|12|10|14|40|30|36|44|24),\s*(?:28|24|34|30|40|60|14),\s*([.\d]+)\)",lambda m:"rgba(38,40,58,%s)"%round(float(m[1])*.72,2),t)
    t=re.sub(r"#([0-9a-fA-F]{6})(?![0-9a-fA-F])",lambda m:'#%02x%02x%02x'%tuple(conv(*[int(m[1][i:i+2],16) for i in(0,2,4)])),t)
    t=re.sub(r"#([0-9a-fA-F]{3})(?![0-9a-fA-F])",lambda m:'#%02x%02x%02x'%tuple(conv(*[int(c*2,16) for c in m[1]])),t)
    return re.sub(r"rgba\((\d+),(\d+),(\d+),",lambda m:m[0] if m[1]=='38' else 'rgba(%d,%d,%d,'%tuple(conv(int(m[1]),int(m[2]),int(m[3]))),t)
i=s.index("  const ART = {");j=s.index("  };\n",i);s=s[:i]+warm(s[i:j])+s[j:]
k0=homes.index("  const morph");homes=homes[:k0]+warm(homes[k0:])
# ---- tools
i=s.index("tw = c => lit");j=s.index("\n",i);s=s[:i]+"tw = c => c;"+s[j:]
r("The valley lies under its own evening: tw() dims a solid colour, lit switches that off for what shines by itself","")
i=s.index("  const glow = (x, y, r, c, a) =>");j=s.index("\n",i);s=s[:i]+"  const glow = (x, y, r, c, a) => { const l = g.createRadialGradient(x, y, 0, x, y, r); l.addColorStop(0, `rgba(255,240,170,${a * .5})`); l.addColorStop(1, 'rgba(255,240,170,0)'); g.fillStyle = l; g.fillRect(x - r, y - r, 2 * r, 2 * r); };"+s[j:]
i=s.index("  const ink = (q, c, w");j=s.index("\n",i);s=s[:i]+"""  const ink = (q, c, w, cut = 1) => { g.lineCap = g.lineJoin = 'round'; if (cut && k > 2) { g.save(); g.translate(.07, .09); g.strokeStyle = 'rgba(255,252,236,.65)'; g.lineWidth = Math.max(w, .5 / k); g.stroke(q); g.restore(); } g.strokeStyle = c; g.lineWidth = Math.max(w, .5 / k); g.stroke(q); };   // cut into stone: a dark groove with a lit lower lip"""+s[j:]
r("const LINE = 'rgba(196,240,255,.85)', GOLD = 'rgba(255,226,150,.9)'","const LINE = 'rgba(96,88,66,.62)', GOLD = 'rgba(158,112,34,.8)'")
i=s.index("  const plaza = (r, seed");j=s.index("\n",i)
s=s[:i]+"""  const plaza = (r, seed) => {                                 // a round floor of fitted stones, no two floors laid alike
    const C = [['#cfc6b1', '#c2b8a1', '#dcd4c1'], ['#d6cbb0', '#c9bb9b', '#e2d9c2'], ['#c6c2b4', '#b8b3a3', '#d6d2c5']][seed % 3]; circ(.3, .4, r + .55, 'rgba(38,40,58,.2)'); circ(0, 0, r + .4, '#a59b86'); circ(0, 0, r, C[0]); if (k < 1.6) return;
    for (let q = r, i = 0; q > .9; i++) { const h = .85 + .6 * H(seed, i, 14), n = Math.max(5, Math.round(q * T / (1.1 + 1.3 * H(seed, i, 15)))), o = H(seed, i, 16); for (let j = 0; j < n; j++) { const c = H(j, i * 31 + seed, 17); if (c > .45) { g.beginPath(); g.arc(0, 0, q - .06, (j + o) * T / n + .03, (j + 1 + o) * T / n - .03); g.arc(0, 0, Math.max(.1, q - h + .06), (j + 1 + o) * T / n - .03, (j + o) * T / n + .03, true); g.closePath(); g.fillStyle = c > .74 ? C[1] : C[2]; g.fill(); } } if (k > 3) { g.beginPath(); for (let j = 0; j < n; j++) { const a = (j + o) * T / n; g.moveTo(Math.cos(a) * q, Math.sin(a) * q); g.lineTo(Math.cos(a) * Math.max(0, q - h), Math.sin(a) * Math.max(0, q - h)); } g.moveTo(q, 0); g.arc(0, 0, q, 0, T); g.strokeStyle = 'rgba(110,98,74,.4)'; g.lineWidth = .07; g.stroke(); } q -= h; }
  };"""+s[j:]
# weaving house: the thread runs off to the west over the wall, seen from above
# ---- places
r("{ n: '影子不对的树', x: -50, y: 142","{ n: '影子不对的树', x: -58, y: 110")
i=s.index("    { n: '镜天湖'");j=s.index("\n",i);s=s[:i]+s[j+1:]
r("{ n: '万名碑', x: -19, y: -104, w: 38, h: 62, who: []","{ n: '万名碑', x: -12, y: -106, w: 56, h: 44, pic: 1, who: []")
r("上面密密麻麻的字没有人看得懂","从正上方只看得见窄窄的碑顶，字是凿穿的，太阳照过来，名字全部写在影子里。上面密密麻麻的字没有人看得懂")
r("外面看不清方向，就是这座阵在慢慢转。","小的字刻在石板上，大的字是种出来的：一圈花，一圈矮树篱。从谷底走只觉得是花园，从天上看才知道是字。外面看不清方向，就是这座阵在慢慢转。")
s=s.replace("谷里三十一间屋子都是磐叫石头","谷里四十五间屋子都是磐叫石头")
front=re.search(r"    万名碑\(\) \{\n(.*?)\n    大阵\(\)",s,re.S)[1]; front=front[:front.rstrip().rindex("},")]
s=re.sub(r"    万名碑\(\) \{\n.*?\n    大阵\(\)","    大阵()",s,count=1,flags=re.S)
i=s.index("  for (const v of VEIN) for (const e of [v.length - 1, 1])")
s=s[:i]+homes+art3+"""  /** the stone from the front, for the card: from above nobody can read it, from the front nobody can either */
  function stele() { const c = document.createElement('canvas'), G = g, K = k; c.width = 760; c.height = 1180; c.style.cssText = 'display:block;width:100%;max-width:300px;margin:8px auto 0;border-radius:6px'; g = c.getContext('2d'); k = 18; g.fillStyle = '#e9ecea'; g.fillRect(0, 0, 760, 1180); g.scale(18, 18); g.translate(21, 32); (() => {
"""+front+"""
  })(); g = G; k = K; return c; }
"""+open('/tmp/place.js').read()+s[i:]
r("text(p.n, x, y + ","text(p.n === '柄屋' ? '发光的老树桩' : p.n, x, y + ");r("{ n: b[1].n, x: X","{ n: b[1].n === '柄屋' ? '发光的老树桩' : b[1].n, x: X")
cut("  // ---- the great array on the ground","  let X0_, Y0_",open('/tmp/garden_full.js').read().replace('/*RIBS*/[]',open('/tmp/veins.json').read()))
i=s.index("    for (let i = 0; i < 90; i++) { const a = i / 90 * T + H(i, 3) * .05, p = rim(a, 1.27");j=s.index("\n",i);s=s[:i]+s[j+1:]
i=s.index("    for (const w of [WATER, SINK]) { way(w,");j=s.index("    for (const [x, y, a, w] of BRIDGE)");s=s[:i]+open('/tmp/ways.js').read()+s[j:]
r("'#7f8aac'","'#8a7a5c'");r("'#cdd6ea'","'#c9b48c'");s=s.replace("'rgba(40,54,100,.4)', .08)","'rgba(90,70,40,.5)', .08)").replace("'rgba(4,8,28,.4)'","'rgba(38,40,58,.26)'")
r("mtree(...t);\n","mtree(...t); lives(see); shine(see, 0);\n")
r("lit = p.o ? 1 : 0; p.f(); lit = 0; g.restore(); }","if (shown(p)) p.f(); else plain(p); g.restore(); } shine(see, 1);")
r("const init = img => { floor = img; };","const init = (img, d, l) => { floor = img; duskP = d; lightP = l; };")
r("way(p, 'rgba(255,240,150,.55)', w * .24);","if (stage) way(p, 'rgba(255,240,150,.55)', w * .24);",1) if 'way(p, \'rgba(255,240,150,.55)\'' in s else None
r("if (f < 1) life(","if (f < 1 && stage) life(")
r("return { init, draw,","return { init, STEP, get stage() { return stage; }, set stage(v) { stage = v; }, draw,")
r("'外面的人知道的：' + (b[1].o || NO), '真的：' + b[1].r","...(b[1].o ? ['外面的人知道的：' + b[1].o] : SEEN[b[1].n] ? ['第一次看到的：' + SEEN[b[1].n][2]] : []), '其实是：' + b[1].r, SEEN[b[1].n] ? '第几步露出真样子（草稿）：' + (SEEN[b[1].n][0] ? SEEN[b[1].n][0] + '，' + STEP[SEEN[b[1].n][0]] : '一直都是这样') : ''")
r("'真的住在这里的人：'","(b[1].home ? '住在这里的人：' : '在这里做事的人：')")
# ---- what moves
i=s.index("    { const P_ = t =>");j=s.index("    g.restore(); g = G; k = K; lit = 0;\n  }",i);s=s[:i]+s[j:]
i=s.index("    for (let i = 0; i < 60; i++) { const a = H(i, 1, 90) * T, p = rim(a, 1.03");j=s.index("\n",i);s=s[:i]+s[j+1:]
r("    g.globalCompositeOperation = 'screen';\n","")
r("'rgba(255,236,160,.9)', .16)","'rgba(150,108,36,.55)', .13)");r("'rgba(170,240,255,.75)', .14)","'rgba(96,88,66,.5)', .11)");r("i % 3 ? 'rgba(150,226,255,.7)' : 'rgba(255,226,150,.75)', .11)","i % 3 ? 'rgba(96,88,66,.45)' : 'rgba(150,108,36,.55)', .09)")
i=s.index("    // a cube turning through");j=s.index("    if (see(122, -122, 14))",i)
s=s[:i]+"""    // a square that keeps walking out of a square, seven rings that never agree, rain that falls up towards the eye, and a house that cannot make up its mind
    if (see(-166, -108, 12)) at(-166, -108, 0, () => { const u = s * .16 % 1; for (let i = 7; i >= 0; i--) { const z = (i + u) / 8, r = 6.4 * z ** 1.35, a = z * 2.4 + s * .05, p = [0, 1, 2, 3].map(j => [Math.cos(a + j * T / 4) * r, Math.sin(a + j * T / 4) * r]); g.globalAlpha = f * Math.min(1, 6 * z, 7 * (1 - z)); poly(p.map(q => [q[0] + .2, q[1] + .3])); g.fillStyle = 'rgba(38,40,58,.3)'; g.fill(); poly(p); g.fillStyle = ['#e9e1cd', '#8f8570', '#c9bfa8', '#6f6756'][(i + 800 - Math.floor(s * .16)) % 4]; g.fill(); g.strokeStyle = 'rgba(255,253,240,.8)'; g.lineWidth = .1; g.stroke(); } });
    { const h = P.find(p => p.n === '每次都不一样的家'); if (h && see(h.x, h.y, 12)) at(h.x, h.y, 0, () => { const [p, i, e] = morph(s, 0), C = ['#c98a5c', '#e8e4d8', '#9a948a', '#7ba55f', '#c26e4c'], c = C[(i + (e > .5 ? 1 : 0)) % 5]; g.globalAlpha = f; poly(p.map(q => [q[0] + .9, q[1] + 1.2])); g.fillStyle = 'rgba(38,40,58,.28)'; g.fill(); poly(p); g.fillStyle = c; g.fill(); for (let r = .8; r > .1; r -= .2) { poly(p.map(q => [q[0] * r, q[1] * r])); g.strokeStyle = 'rgba(70,50,36,.35)'; g.lineWidth = .1; g.stroke(); } circ(0, 0, .5, '#ffe9a0'); }); }
"""+s[j:]
r("i % 2 ? 'rgba(180,226,255,.95)' : 'rgba(255,220,140,.95)'","i % 2 ? '#8f8570' : '#c09440'")
i=s.index("    if (see(-104, 60, 30)) for");j=s.index("\n",i)
s=s[:i]+"    if (see(-104, 68, 12)) for (let i = 0; i < 46; i++) { const t = (s * (.2 + .1 * H(i, 1, 93)) + H(i, 2, 93)) % 1, a = H(i, 3, 93) * T, r = 4.4 * Math.sqrt(H(i, 4, 93)) * (1 + t * .3), u = -104 + Math.cos(a) * r, v = 68 + Math.sin(a) * r; g.globalAlpha = f * (1 - t) * .9; circ(u + t * 1.4, v + t * 1.9, .1 + .5 * t, 'rgba(38,40,58,.16)'); circ(u, v, .08 + .5 * t, 'rgba(236,250,252,.9)'); }"+s[j:]
r("k > 3 ? 14 : 12.5, { c: p.o ? '#4a4f63' : '#33306a', w: 600, hw: 4 })","k > 3 ? 14 : 12.5, { c: p.o ? '#4a4f63' : p.home ? '#6a4a34' : '#3c4a2c', w: 600, hw: 4 })")
# names: the longest ones shortened, and five that stand beside their place
r("text(p.n === '柄屋' ? '发光的老树桩' : p.n, x, y + ((p.h * Math.abs(Math.cos(p.a || 0)) + p.w * Math.abs(Math.sin(p.a || 0))) / 2 + 4) * k + 8, k > 3 ? 14 : 12.5, {","{ const n = p.n === '柄屋' ? '发光的老树桩' : SHORT[p.n] || p.n, z = k > 3 ? 14 : 12.5, s = SIDE[n], c = Math.abs(Math.cos(p.a || 0)), q = Math.abs(Math.sin(p.a || 0)); text(n, s ? x + s[0] * (((p.w * c + p.h * q) / 2 + 1) * k + n.length * z / 2 + 4) : x, s ? y + s[1] * k : y + ((p.h * c + p.w * q) / 2 + 4) * k + 8, z, {")
r("c: p.o ? '#4a4f63' : p.home ? '#6a4a34' : '#3c4a2c', w: 600, hw: 4 }); } }","c: p.o ? '#4a4f63' : p.home ? '#6a4a34' : '#3c4a2c', w: 600, hw: 4 }); } } }")
r('  function labels(text, sx, sy, k, vw, vh) {',"  // the longest names keep their last words on the map; the whole name stands on the card\n  const SHORT = { 只让晨风穿过的晾网阁: '晾网阁', 屋顶压在一粒沙上的石渠小屋: '石渠小屋', 每层地板都留着旧脚印的藏物间楼上: '藏物间楼上', 窗上星星一起眨眼的夜灶阁: '夜灶阁', 水下也能呼吸的芦苇池小屋: '芦苇池小屋' };\n  // names that would lie on a neighbour stand beside their place instead of under it: side (1 right, -1 left) and metres down\n  const SIDE = { 少了一角的家: [1, 4], 百工坊: [-1, 0], 夜灶阁: [1, 0], 芦苇池小屋: [-1, 2], 接住第一缕晨光的家: [-1, 0] };\n  function labels(text, sx, sy, k, vw, vh) {")
r("b[1].who.join('、') : ''] };","b[1].who.join('、') : ''], pic: b[1].pic ? stele : null };")
r("if (k < 1.7 && Math.max(p.w, p.h) < 11 && p.w > 0) continue;","if (p.home ? k < 2.6 : k < 1.7 && Math.max(p.w, p.h) < 11 && p.w > 0) continue;")
i=s.index("    open = open || trees");j=s.index("\n",i)+1;t=s[i:j];s=s[:i]+s[j:]
t=t.replace("lives(see); shine(see, 0);","shine(see, 0);");u=s.index("    for (const w of [WATER, SINK]) { way(w, '#a59b86'");s=s[:u]+t+s[u:]
r("    for (const p of ALL) if (p.f && see(","    lives(see);\n    for (const p of ALL) if (p.f && see(")
open('/tmp/h/site/valley.js','w').write(s)
# the slope fields, the reed pond and the animals' meadow (fields3.js)
src=open('/tmp/fields3.js').read()
import re as _re
parts=_re.split(r"(?m)^(?=    \{ n: ')",src);parts=[p for p in parts if p.strip()]
for p in parts:
    n=p.split("'")[1];i=s.index("    { n: '"+n+"', x:");j=s.index("\n    { n: '",i+5)+1;s=s[:i]+p+s[j:]
open('/tmp/h/site/valley.js','w').write(s)
