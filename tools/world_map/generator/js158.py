# strips and walks on a wooden deck are drawn after the deck
import sys
f=sys.argv[1]+'/paint.js';p=open(f).read();a="areas(ar.filter(a => OVER[a.k]), x1, y1, 2);"
if a in p:
    p=p.replace(a,"areas(ar.filter(a => OVER[a.k] || (a.k === 'tact' || a.k === 'pkwalk') && ar.some(d => d.k === 'deck' && (a.b[0] + a.b[2]) / 2 > d.b[0] && (a.b[0] + a.b[2]) / 2 < d.b[2] && (a.b[1] + a.b[3]) / 2 > d.b[1] && (a.b[1] + a.b[3]) / 2 < d.b[3])), x1, y1, 2);")
    open(f,'w').write(p)
