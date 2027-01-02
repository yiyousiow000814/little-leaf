# the P of a car park stands upright whichever way the building is turned; garage doors are easier to see
import sys
D=sys.argv[1]+'/';m=open(D+'marks.js').read();s=open(D+'sprites.js').read()
a="const sign = (x, y) => { box(x + .25, y + .3, 1.5, 1.5, 'rgba(48,38,56,.3)');"
if a in m:
    i=m.index(a);j=m.index("\n",i);m=m[:i]+"const sign = (x, y) => { g.save(); g.translate(x, y); g.scale(1, O.f); g.rotate(-O.a); box(.2, .25, 1.5, 1.5, 'rgba(48,38,56,.3)'); box(0, 0, 1.5, 1.5, '#3f78b0'); line([-.3, .5, -.3, -.5, .1, -.5, .35, -.25, .1, 0, -.3, 0], '#fff', .2); g.restore(); };"+m[j:]
i=s.index("      O.gdoor = [1.4,");j=s.index("\n",i)
s=s[:i]+"""      O.gdoor = [1.4, (g, q = .5) => { const c = ['#7a6a58', '#5d7285', '#8a5a48', '#6d7a5c', '#c9bfae'][(q * 5) | 0] || '#7a6a58'; box(g, -.42, 0, .7, 3, 'rgba(48,38,56,.24)'); box(g, .05, 0, .62, 3.5, '#d8cfbd'); box(g, .02, 0, .5, 2.9, c); for (let x = -.12; x < .25; x += .14) box(g, x, 0, .03, 2.9, 'rgba(255,255,255,.3)'); for (let y = -.97; y < 1.2; y += .485) box(g, .02, y, .5, .04, 'rgba(30,24,28,.28)'); box(g, -.22, 0, .05, 2.9, 'rgba(30,24,28,.5)'); }];"""+s[j:]
open(D+'marks.js','w').write(m);open(D+'sprites.js','w').write(s)
