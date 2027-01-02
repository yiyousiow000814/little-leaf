# 世界边缘: the viewing deck was 68 m across and bare.  It becomes 41 m, with lamps, telescopes, plant tubs and tables along the rail
from shapely.affinity import scale as _sc68
_a68=next(a for a in AR if a['k']=='deck' and a['g'].distance(Point(13687,3067))<1);_o68=(13720.5,3062.5);_z68=lambda x,y,f=.6:(round(_o68[0]+(x-_o68[0])*f,2),round(_o68[1]+(y-_o68[1])*f,2));_old68=_a68['g']
_a68['g']=_sc68(_old68,.6,.6,origin=_o68);_n68=0
for i,p in enumerate(PT):
    if _old68.buffer(1).contains(Point(p[1:3])): PT[i]=(p[0],*_z68(*p[1:3]),*p[3:]);_n68+=1
for l in LN:
    if l['l'].distance(_old68)<2 and l['l'].length<260 and _old68.buffer(3).contains(l['l']): l['l']=_sc68(l['l'],.6,.6,origin=_o68);_n68+=1
for p in W['pois']:
    if p['n']=='世界边缘': p['x'],p['y']=_z68(p['x'],p['y'])
_c68=_a68['g'].centroid;_b68=_a68['g'].bounds;_rx,_ry=(_b68[2]-_b68[0])/2,(_b68[3]-_b68[1])/2
_k68=len(PT)
for k in range(10):
    t=.35+k*.6283;q=lambda f,t=t:(round(_c68.x+_rx*f*math.cos(t),2),round(_c68.y+_ry*f*math.sin(t),2))
    if math.dist(q(.9),_o68)>5: PT.append(('lantern' if k%2 else 'planter',*q(.86),round(t,2),1))
for t in(2.2,3.14,4.1): PT.append(('telescope',round(_c68.x+_rx*.9*math.cos(t),2),round(_c68.y+_ry*.9*math.sin(t),2),round(t,2),1))
for u,v in((-.35,-.42),(-.42,.4),(.3,.5),(.28,-.5)): PT.append(('cafeset',round(_c68.x+_rx*u,2),round(_c68.y+_ry*v,2),round(u*7,2),1))
_nw=PT[_k68:];del PT[_k68:]
for p in _nw:
    if all(math.dist(p[1:3],q[1:3])>2 for q in PT if abs(q[1]-p[1])<3 and abs(q[2]-p[2])<3): PT.append(p)
print('deck at the edge of the world',_n68,[round(v) for v in _b68])
