# a door sits in the wall of its house
import shapely
from shapely.ops import nearest_points as _np
import collections as _co
n=_co.Counter();ex=[]
for b in BL:
    if not b.get('door'): continue
    p=Point(b['door'][:2]);d=b['g'].exterior.distance(p) if b['g'].geom_type=='Polygon' else 0
    n[min(int(d/.3)*.3,6)]+=1
    if d>.7:
        z=_np(p,b['g'].exterior)[1];ex.append((b['k'],round(d,1),round(p.x),round(p.y)))
        b['door']=(z.x,z.y,*b['door'][2:])
        if b.get('dr') and not b['g'].contains(p): b['dr']=(math.atan2(p.y-z.y,p.x-z.x),*b['dr'][1:])
print(sorted(n.items()),len(ex),ex[:14]);json.dump([[a[2],a[3],14] for a in ex],open('/tmp/bt/z217.json','w'))
# round houses of 云端城市 get a door you can see, and a way from it to the pavement
W_=S['w']+S['f']+[u for v in S['m'].values() for u in v];wT_=STRtree(W_);cT_=STRtree([a['g'] for a in AR if a['k'] in('plaza','walk','deck','terrace','quay')]);bT_=STRtree([b['g'] for b in BL]);dT_=STRtree([a['g'] for a in AR if a['k'][:2]=='dv' or a['k'] in('water','pond')]);hT_=STRtree([l['l'] for l in LN if l['k'] in('wall','whitewall','lowwall','fence','hedge')])
tT_=STRtree([Point(t[1],t[2]) for t in PT if t[0] in('round','sakura','orange_t','lamp','gaslamp','pine','cloudtree','birch') or t[0][:3]=='car' or t[0]=='evpost'])
cut_=[];z2=[];m_=_co.Counter()
for b in BL:
    if b['k']!='cloud' or b.get('dr') or not b.get('parts') or b['parts'][0][5] not in('dome','cone') or b['g'].geom_type!='Polygon': continue
    x,y,w=b['parts'][0][:3];R=w/2;best=None
    for i in range(72):
        a=i*math.pi/36;u=(math.cos(a),math.sin(a));q=Point(x+u[0]*R,y+u[1]*R);ray=LineString([(q.x+u[0]*.05,q.y+u[1]*.05),(q.x+u[0]*14,q.y+u[1]*14)])
        if not b['g'].exterior.distance(q)<.4: continue
        d=min([q.distance(W_[int(j)].intersection(ray)) for j in wT_.query(ray,predicate='intersects')],default=99)
        on=len(cT_.query(Point(q.x+u[0]*.8,q.y+u[1]*.8),predicate='intersects'))
        if d>13.5: continue
        l=LineString([(q.x+u[0]*.05,q.y+u[1]*.05),(q.x+u[0]*(d+.1),q.y+u[1]*(d+.1))]);s=l.buffer(.8,cap_style=2)
        if any(bT_.geometries[int(j)] is not b['g'] and not bT_.geometries[int(j)].equals(b['g']) for j in bT_.query(s,predicate='intersects')): continue
        c=d+(4 if len(dT_.query(s,predicate='intersects')) else 0)+(2.5 if len(tT_.query(s.buffer(.5),predicate='intersects')) else 0)+(.7 if len(hT_.query(l,predicate='intersects')) else 0)-(1 if on else 0)
        if best is None or c<best[0]: best=(c,d,a,q,l,on)
    if not best: m_['none']+=1;z2.append([round(x),round(y),12]);continue
    c,d,a,q,l,on=best;b['door']=(q.x,q.y);b['dr']=(a,3 if d<.45 else 1 if d<1.7 or on else 2);m_[b['dr'][1]]+=1
    if d>.5 and not on: AR.append(dict(k='dvf',g=l.buffer(.75,cap_style=2),a=round(a,3),pri=3.31));cut_.append(l.buffer(.85,cap_style=2));m_['path']+=1
    z2.append([round(q.x),round(q.y),14])
C_=unary_union(cut_);shapely.prepare(C_);e_=[]
for q in LN:
    if q['k'] in('wall','whitewall','lowwall','fence','hedge') and C_.intersects(q['l']):
        z=q['l'].difference(C_);z=[u for u in getattr(z,'geoms',[z]) if u.geom_type=='LineString' and u.length>.6]
        if z: q['l']=z[0];e_+=[dict(q,l=u) for u in z[1:]]
LN.extend(e_);print('round houses',dict(m_));json.dump(z2,open('/tmp/bt/z217.json','w'))
