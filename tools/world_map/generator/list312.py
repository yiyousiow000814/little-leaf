# 贝壳岛, PLAN that waits for the road changes from the 3D side: lanes paved up to the main road, 贝壳岛杂货铺 2.5 m back and 2.5 m east
SHELL_TOO=1
_src=open('/tmp/h/list311.py').read();exec(_src[:_src.index('# ---- back yards')])
from shapely.affinity import translate as _tr
b=BL[12108];o=b['g'];a=b['dr'][0];f=(math.cos(a),math.sin(a));e=(-f[1],f[0]);e=e if e[0]>0 else (-e[0],-e[1]);dx,dy=-f[0]*2.5+e[0]*2.5,-f[1]*2.5+e[1]*2.5
n=_tr(o,dx,dy);d0=b['door'];b['g']=n;b['parts']=[(p[0]+dx,p[1]+dy,*p[2:]) for p in b['parts']];b['door']=(d0[0]+dx,d0[1]+dy)
for k in AR:
    if k['k']=='dve' and k['g'].distance(o)<.3: k['g']=_tr(k['g'],dx,dy);print('drive moved, on the lane or path',round(k['g'].intersection(unary_union(_S['f']+_S['w']+[g for v in _S['m'].values() for g in v if g.distance(o)<40])).area,1))
P0=lambda u,v:(b['door'][0]+e[0]*u+f[0]*v,b['door'][1]+e[1]*u+f[1]*v)
for k,p in enumerate(PT):
    P=Point(p[1],p[2]);D=P.distance(o)
    if (str(p[0]).startswith('sr_') and P.distance(Point(d0))<.6) or o.contains(P) or (p[0] in('crate','car_v','dropk') and D<4): PT[k]=(p[0],p[1]+dx,p[2]+dy,*p[3:]);print('moved',p[0])
for q in W['pois']:
    if o.contains(Point(q['x'],q['y'])): q['x']+=dx;q['y']+=dy
_rd2=unary_union([g for v in _S['m'].values() for g in v if g.distance(o)<20])
fc=Polygon([P0(-5.5,-8.4),P0(5.5,-8.4),P0(5.5,9),P0(-5.5,9)]).union(Polygon([P0(-9.5,-6),P0(-5,-6),P0(-5,9),P0(-9.5,9)])).difference(_rd2.buffer(.02)).difference(n)
hit=[g for g in _S['w'] if g.distance(o)<1.5];w0=unary_union(hit);fc=fc.intersection(w0.buffer(4.2)).difference(w0)
_S['w'][:]=[g for g in _S['w'] if not any(g is h for h in hit)];_S['w'].extend(_pl(unary_union([w0,fc.buffer(.05,join_style=2)]).difference(n).difference(_rd2)))
porch=Polygon([P0(-5.45,1.6),P0(5.45,1.6),P0(5.45,-8.4),P0(-5.45,-8.4)])
print('door',b['door'],'corners',[(round(x,2),round(y,2)) for x,y in n.exterior.coords[:-1]],'centre',b['parts'][0][:2],'porch to road',round(porch.distance(_rd2),2),'wall to road',round(n.distance(_rd2),2))
