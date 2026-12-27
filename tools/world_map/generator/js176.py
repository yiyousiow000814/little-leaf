# js176: garden walls as thick as real ones (0.25 to 0.4 m), wide gates for cars (3.5 m, two styles each for iron, wood and garden)
import sys
p=sys.argv[1]+'/paint.js';s=open(p,encoding='utf8').read()
i=s.index("      else if (t === 'lowwall' || t === 'mudwall') {");j=s.index('\n',i)
s=s[:i]+"""      else if (t === 'lowwall' || t === 'mudwall') { if (k < .8) continue; const lw = t === 'lowwall', w = lw ? .27 : .36, c = lw ? '#bdb5a5' : '#dcb988'; g.save(); g.translate(k * .22, k * .27); path(p); stroke('rgba(48,38,56,.24)', k * w * 1.1, null, 'butt'); g.restore(); path(p); stroke(lw ? '#7d705a' : '#94754c', Math.max(1.1, k * (w + .09)), null, 'square'); path(p); stroke(c, Math.max(.6, k * w), null, 'square'); if (k > 9) { path(p); stroke(hex(c, 1.1), k * w * .55, [k * .62, k * .05], 'butt'); } }"""+"\n      else if (t === 'hedge') { if (k < 1.2) continue; g.save(); g.translate(k * .24, k * .3); path(p); stroke('rgba(44,52,34,.26)', k * .66); g.restore(); path(p); stroke('#56803f', k * .66); g.save(); g.translate(-k * .05, -k * .06); path(p); stroke('#79a854', k * .44); g.restore(); if (k > 5) along(p, .42, (x, y) => { const q = Ground.hash(x * 9 | 0, y * 9 | 0, 23), u = Ground.hash(x * 9 | 0, y * 9 | 0, 24); g.fillStyle = q > .5 ? '#93c069' : '#66954a'; g.beginPath(); g.arc(tx(x + (q - .5) * .34), ty(y + (u - .5) * .34), k * (.06 + .07 * u), 0, 7); g.fill(); }); }"+s[j:]
a="const st = t === 'stonewall', w = st ? 2.6 : 1.5; g.save(); g.translate(k * .8, k * 1);";assert s.count(a)==1
s=s.replace(a,"const st = t === 'stonewall', w = st ? 2.6 : .62; g.save(); g.translate(k * (st ? .8 : .3), k * (st ? 1 : .36));")
a="stroke('#5a5f66', Math.max(.7, k * .8), null, 'butt'); }";assert s.count(a)==1;s=s.replace(a,"stroke('#5a5f66', Math.max(.6, k * .42), null, 'butt'); }")
a="k * (st ? w : .8), st ?";assert s.count(a)==1;s=s.replace(a,"k * (st ? w : .42), st ?");open(p,'w',encoding='utf8').write(s)
p=sys.argv[1]+'/sprites.js';s=open(p,encoding='utf8').read();a="    logs_s: [.8, g =>";assert s.count(a)==1
P="for (const x of [-1.75, 1.75]) { box(g, x + .07, .09, .42, .44, sh); box(g, x, 0, .4, .42, '%s'); box(g, x, 0, .26, .28, '%s'); }"
SW="for (const [a, b] of [[-1.58, -.03], [.03, 1.58]]) { const m = (a + b) / 2, w = b - a; box(g, m + .05, .16, w, .16, sh); box(g, m, 0, w, .17, '%s'); box(g, m, -.02, w, .07, '%s'); %s }"
SL="box(g, .05, .2, 3.2, .16, sh); box(g, 0, .17, 3.3, .05, 'rgba(70,66,62,.5)'); box(g, 0, 0, 3.2, .17, '%s'); box(g, 0, -.02, 3.2, .07, '%s'); for (let x = -1.45; x < 1.5; x += %s) box(g, x, 0, .035, .19, '%s');"
o=''
for n,b in (('cgate_i1',SW%('#3f4347','#767c80',"box(g, m, 0, .06, .24, '#2c2f32');")+P%('#a89f8e','#cfc8b8')),('cgate_i2',SL%('#4a5054','#828a8e','.29','#2c2f32')+P%('#a89f8e','#cfc8b8')),
 ('cgate_w1',SW%('#a47a4e','#d2a873',"for (let x = a + .13; x < b; x += .26) box(g, x, 0, .025, .17, '#5f452e');")+P%('#7a6248','#a5876a')),('cgate_w2',SL%('#a47a4e','#d2a873','.24','#5f452e')+P%('#7a6248','#a5876a')),
 ('cgate_g1',SW%('#e9e4d6','#ffffff',"box(g, m, 0, .06, .24, '#b9b2a0');")+P%('#d9d2c0','#f4f0e4')),('cgate_g2',SL%('#5d7a5a','#87a583','.27','#3f573d')+P%('#7a6248','#a5876a'))):
    o+="    %s: [1.4, g => { box(g, 0, 0, 3.3, .5, '#d9d2c2'); %s }],\n"%(n,b)
s=s.replace(a,o+a);open(p,'w',encoding='utf8').write(s);print('js176 ok')

p=sys.argv[1]+'/paint.js';s=open(p,encoding='utf8').read();a="if (a.k.startsWith('terr')) {";assert s.count(a)==1
s=s.replace(a,"if (a.k.startsWith('terr') && a.k !== 'terrace') {");open(p,'w',encoding='utf8').write(s);print('js176 terrace')
