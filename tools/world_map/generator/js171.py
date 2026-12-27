# js171: the shadow of a round house hangs together with its foot too (the lighthouse's shadow lay apart as a disc)
import sys
p=sys.argv[1]+'/paint.js';s=open(p,encoding='utf8').read()
a="g.arc(tx(p.x + h), ty(p.y + h * 1.1), p.w / 2 * k, 0, 7); } else {";assert s.count(a)==1
s=s.replace(a,"g.arc(tx(p.x + h), ty(p.y + h * 1.1), p.w / 2 * k, 0, 7); const r = p.w / 2 / 1.4866, u = r * 1.1, q = [[p.x - u, p.y + r], [p.x + u, p.y - r], [p.x + u + h, p.y - r + h * 1.1], [p.x - u + h, p.y + r + h * 1.1]]; quad(q); } else {")
open(p,'w',encoding='utf8').write(s);print('js171 ok')
