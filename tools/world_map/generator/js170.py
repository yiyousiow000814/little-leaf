# js170: a wooden pier is open where the way comes on: no frame across the planks
import sys
p=sys.argv[1]+'/paint.js';s=open(p,encoding='utf8').read()
a="if (a.gt && solid) for (const q of a.gt) {";assert s.count(a)==1
s=s.replace(a,"if (a.gt) for (const q of a.gt) {")
b="ln(); stroke(c0, k * 1.62, null, 'butt');";assert s.count(b)==1
s=s.replace(b,"ln(); stroke(c0, k * (solid ? 1.62 : .56), null, 'butt');")
open(p,'w',encoding='utf8').write(s);print('js170 ok')
