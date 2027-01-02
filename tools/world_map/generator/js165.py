# a path over the railway: a plank deck as wide as the path, slim rails, never the shape of a road bridge
import sys
f=sys.argv[1]+'/paint.js';p=open(f).read()
a="castdeck(b, 2.4, 2.8, w + k * 2, 'rgba(38,40,58,.26)'); bridge(b, w, r);"
if a in p:
    p=p.replace(a,"if (!CARS[r.c] && k >= .7) { castdeck(b, 1.9, 2.2, w + k * .9, 'rgba(38,40,58,.24)'); footdecks([[b, { w: r.w, c: 'path' }]]); continue; } "+a);open(f,'w').write(p)
print('js165',"c: 'path' }]]); continue" in p)
