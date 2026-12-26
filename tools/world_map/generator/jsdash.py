# a dashed stroke must not leave its dashes behind: otherwise the marks drawn next in the same square are broken off. python3 jsdash.py SITE_DIR
import sys
D=sys.argv[1]+'/';p=open(D+'paint.js').read();s=open(D+'sprites.js').read()
a="g.lineJoin = 'round'; g.stroke(); }"
if "if (dash) g.setLineDash([])" not in p: assert p.count(a)==1;p=p.replace(a,"g.lineJoin = 'round'; g.stroke(); if (dash) g.setLineDash([]); }")
b="    g.save(); g.translate((x - tx) * k, (y - ty) * k); g.scale(k * s, k * s);"
if "g.save(); g.setLineDash([]);" not in s: assert s.count(b)==1;s=s.replace(b,b.replace("g.save();","g.save(); g.setLineDash([]); g.lineCap = 'butt'; g.lineJoin = 'miter';"))
open(D+'paint.js','w').write(p);open(D+'sprites.js','w').write(s)
