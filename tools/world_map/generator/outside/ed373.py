p='/tmp/h/list373.py';s=open(p).read()
a="_H={(k,round(x,1)";i=s.index(a);j=s.index("\n",i)
new='''import csv as _csv
_mv={(r['kind'],float(r['原来x']),float(r['原来y'])):(float(r['新x']),float(r['新y'])) for r in _csv.DictReader(open('/tmp/h/elder_moved373.csv',encoding='utf-8-sig'))}
for _i,p in enumerate(W['pts']):
    _k=(p[0],round(p[1],1),round(p[2],1))
    if _k in _mv: W['pts'][_i]=(p[0],*_mv[_k])+tuple(p[3:]);_n['things beside the root']+=1
_H={(k,round(x,1),round(y,1)) for k,x,y in _J['hit']}-set(_mv);_o=[p for p in W['pts'] if (p[0],round(p[1],1),round(p[2],1)) not in _H];_n['things in roots out']=len(W['pts'])-len(_o);_n['asked']=len(_H);W['pts'][:]=_o
# tree house 137 leaves the root behind it
from shapely.affinity import translate as _tl
_b=BL[137];_g0=_b['g'];_dx,_dy=2.89,-5.26;_b['g']=_tl(_g0,_dx,_dy);_b['parts']=[(q[0]+_dx,q[1]+_dy)+tuple(q[2:]) for q in _b['parts']]
if _b.get('door'): _b['door']=(_b['door'][0]+_dx,_b['door'][1]+_dy)
for a in W['areas']:
    if a['k']=='deck' and 240<a['g'].area<270 and a['g'].distance(_g0)<1: a['g']=_tl(a['g'],_dx,_dy);_n['deck']+=1
for _i,p in enumerate(W['pts']):
    if p[0]=='crownring' and abs(p[1]-2660)<.1 and abs(p[2]-3940)<.1: W['pts'][_i]=(p[0],p[1]+_dx,p[2]+_dy)+tuple(p[3:]);_n['crown']+=1
for l in W['lines']:
    if l['k']=='rope' and l['l'].distance(_g0)<4:
        c=list(l['l'].coords);k=min((0,-1),key=lambda q:_g0.distance(Point(c[q])));c[k]=(c[k][0]+_dx,c[k][1]+_dy)+tuple(c[k][2:]);l['l']=LineString(c);_n['ropes']+=1'''
s=s[:i]+new+s[j:];open(p,'w').write(s)
