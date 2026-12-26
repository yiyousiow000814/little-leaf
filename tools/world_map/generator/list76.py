# the ground of a car park and its way in lie free: yards, gardens, snow and sand lots end at their edge
import json,collections
_n76=collections.Counter();_K76=('garden','yard','snowlot','sandlot','court','court_d','jgarden','green','raked','lawn')
_S76=json.load(open('/tmp/bt/sites62.json'));_Z76=[]
for s in _S76:
    rc=lambda u0,u1,v0,v1:Polygon([(s['x']+s['t'][0]*u+s['n'][0]*v,s['y']+s['t'][1]*u+s['n'][1]*v) for u,v in((u0,v0),(u1,v0),(u1,v1),(u0,v1))])
    h=s['size'][1]/2;a=s['size'][0]/2;_Z76.append(unary_union([rc(-a-.3,a+.3,-h-.3,h+.3),rc(-3.6,3.6,-h-s['off']-1.2,-h+.5)]))
_t76=_T48(_Z76);_o76=[]
for a in AR:
    if a['k'] in _K76:
        q=[_Z76[int(j)] for j in _t76.query(a['g'],predicate='intersects')]
        if q:
            u=unary_union(q);x=a['g'].intersection(u).area
            if x>.3:
                g=a['g'].difference(u);P=[z for z in getattr(g,'geoms',[g]) if z.geom_type=='Polygon' and z.area>4]
                _n76[a['k']]+=1
                if not P: continue
                for z in P[1:]: b=dict(a);b['g']=z;b.pop('n',None);_o76.append(b)
                a['g']=P[0]
    _o76.append(a)
AR[:]=_o76;_ol=[]
for l in LN:
    if l['k'] in('fence','hedge','lowwall','whitewall','mudwall','adobewall','wall2','swale'):
        q=[_Z76[int(j)] for j in _t76.query(l['l'],predicate='intersects')]
        if q:
            g=l['l'].difference(unary_union(q).buffer(-.35))
            if g.length<l['l'].length-.3:
                _n76['line '+l['k']]+=1
                for z in [z for z in getattr(g,'geoms',[g]) if z.geom_type=='LineString' and z.length>.8]: b=dict(l);b['l']=z;_ol.append(b)
                continue
    _ol.append(l)
LN[:]=_ol
print('car parks laid free',dict(_n76))
