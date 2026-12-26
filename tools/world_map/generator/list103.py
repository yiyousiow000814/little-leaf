# narrow necks of park paths that were lost while their edges were smoothed come back, at least 1.6 m wide
import pickle as _pk3
from shapely.ops import unary_union as _u3,nearest_points as _np3
from shapely.strtree import STRtree as _S3
_L3=_u3([a['g'].buffer(0) for a in _pk3.load(open('/tmp/bt/w51_live.pkl','rb'))['areas'] if a['k']=='pkwalk' and a.get('g') is not None])
_A3=[a for a in AR if a['k']=='pkwalk' and a.get('g') is not None and not a['g'].is_empty];_N3=_u3([a['g'].buffer(0) for a in _A3])
_oth=[g for g in S['w']]+[g for v in S['m'].values() for g in v]+[g for g in S['f']]+[a['g'] for a in AR if a.get('g') is not None and a['k'] in('plaza','platform','gravelc','parking')];_ot3=_S3(_oth)
_comp=[c for c in getattr(_N3,'geoms',[_N3])];_ct=_S3(_comp);_r3=[r['l'] for r in W['rails'] if not r.get('tn')];_rt3=_S3(_r3)
_yd=[a for a in AR if a.get('g') is not None and ('号的后院' in (a.get('t') or '') or '号的院子' in (a.get('t') or ''))];_yt=_S3([a['g'] for a in _yd])
_D=_L3.difference(_N3.buffer(.02));_add3=[]
for P in getattr(_D,'geoms',[_D]):
    if P.area<.15 or P.area>40: continue
    c=P.centroid
    if len(_rt3.query(P,predicate='dwithin',distance=9)) or c.distance(Point(25264,10075))<30: continue
    h=[int(i) for i in _ct.query(P,predicate='dwithin',distance=.12)];o=[int(i) for i in _ot3.query(P,predicate='dwithin',distance=.15)]
    j=None
    if len(h)>=2: j='two paths'
    elif len(h)==1 and o:
        near=_comp[h[0]].intersection(c.buffer(5))
        if not any(_oth[i].distance(near)<.12 for i in o): j='path and street'
    if j: _add3.append((P,j,h))
print('necks',len(_add3))
for P,j,h in _add3:
    c=P.centroid;Q=[_comp[i] for i in h]
    g=P.buffer(.02)
    if len(Q)>1:
        a,b=_np3(Q[0],Q[1]);l=LineString([a,b]);u=(b.x-a.x,b.y-a.y);d=l.length or 1;l=LineString([(a.x-u[0]/d*1.2,a.y-u[1]/d*1.2),(b.x+u[0]/d*1.2,b.y+u[1]/d*1.2)]) if l.length>.05 else a.buffer(.8);g=_u3([g,l.buffer(.85,cap_style=1)])
    g=g.difference(_u3([b['g'].buffer(.3) for b in BL if b['g'].distance(c)<6]+[Point(0,0)]))
    for i in _yt.query(g,predicate='intersects'):
        y=_yd[int(i)];k=y['g'].difference(g.buffer(.5));y['g']=max(getattr(k,'geoms',[k]),key=lambda q:q.area)
    T=[a for a in _A3 if a['g'].distance(g)<.1]
    if not T: print('no owner',c);continue
    t=max(T,key=lambda a:a['g'].area);r=[a for a in T if a is not t];m=_u3([g.buffer(.03)]+[a['g'].buffer(.03) for a in T]);m=m.buffer(.5).buffer(-.5)
    m=_u3([m]) if m.geom_type=='Polygon' else max(m.geoms,key=lambda q:q.area)
    t['g']=m;ids={id(a) for a in r if m.buffer(.1).contains(a['g'])};AR[:]=[a for a in AR if id(a) not in ids];_A3=[a for a in _A3 if id(a) not in ids]
    print('  ',round(c.x),round(c.y),round(P.area,1),j,len(T))
# crumbs of path between two fences go; no yard with a long thin spike
_wy3=_S3([g for v in S['m'].values() for g in v]+list(S['w'])+list(S['f']));_A3=[a for a in AR if a['k']=='pkwalk' and a.get('g') is not None];_at3=_S3([a['g'] for a in _A3]);_cr=[]
for i,a in enumerate(_A3):
    if a['g'].area<11 and len(_at3.query(a['g'],predicate='dwithin',distance=.3))<2 and len(_wy3.query(a['g'],predicate='dwithin',distance=.4))<2:
        lv=[g for g in _L3.geoms if g.distance(a['g'])<.3]
        if not lv or max(g.area for g in lv)>a['g'].area*1.5: _cr.append(a)   # a leftover of a cut, not a pad that was always there
print('crumbs',[(round(a['g'].centroid.x),round(a['g'].centroid.y),round(a['g'].area,1)) for a in _cr]);_ic={id(a) for a in _cr};AR[:]=[a for a in AR if id(a) not in _ic]
_sp=[];_bt3=_S3([b['g'] for b in BL]);_yl3=[a['g'] for a in AR if a.get('g') is not None and '号的' in (a.get('t') or '')];_yl3t=_S3(_yl3)
for a in AR:
    g=a.get('g')
    if g is None or not('号的' in (a.get('t') or '') or a['k'] in('court','sandlot','yard','court_d')) or g.geom_type!='Polygon' or g.area>4000: continue
    o=g.buffer(-.75,join_style=2,mitre_limit=2).buffer(.75,join_style=2,mitre_limit=2);d=g.difference(o)
    P=[u for u in getattr(d,'geoms',[d]) if u.area>1.2 and u.length/2>6 and not len(_bt3.query(u,predicate='dwithin',distance=1.2)) and len(_yl3t.query(u,predicate='dwithin',distance=.5))<2]
    if P and o.geom_type=='Polygon' and o.area>.7*g.area:
        n=g.difference(_u3(P).buffer(.03));n=max(getattr(n,'geoms',[n]),key=lambda q:q.area)
        if n.area>.7*g.area: a['g']=n;_sp.append((round(P[0].centroid.x),round(P[0].centroid.y),round(P[0].area,1)))
print('spikes off yards',len(_sp),_sp)
# and the fences open again where a path came back
_way3=_S3(_wl3:=[a['g'] for a in AR if a['k']=='pkwalk' and a.get('g') is not None]);_g3=set();_n3=[]
for i,l in enumerate(LN):
    if l['k'] not in('fence','hedge','lowwall','whitewall','mudwall') or l['l'].distance(Point(11623,2805))<40: continue
    I=[_wl3[int(j)] for j in _way3.query(l['l'],predicate='intersects')]
    if not I: continue
    z=_u3(I).intersection(l['l']);P=[u for u in getattr(z,'geoms',[z]) if u.length>.5]
    if not P: continue
    d=l['l'].difference(_u3(P).buffer(.45));_g3.add(i);_n3+=[{**l,'l':u} for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>.9]
LN[:]=[l for i,l in enumerate(LN) if i not in _g3]+_n3;print('openings',len(_g3))
# a green square called a car park, with no road to it; bee hives and a flower bed on a football ground
_gp=[a for a in AR if a['k']=='grass_p' and a['g'].contains(Point(26044,9260))];AR[:]=[a for a in AR if not any(a is q for q in _gp)]
W['labels'][:]=[l for l in W['labels'] if not(l.get('t')=='停车场 37 位' and abs(l['x']-26044)<3)]
_m3=[a['g'] for a in AR if a['k']=='meadow' and a['g'].contains(Point(7615,5021))][0]
PT[:]=[p for p in PT if not(p[0]in('hive','flowerbed') and _m3.contains(Point(p[1],p[2]))) and not(p[0]=='bench' and Point(p[1],p[2]).distance(Point(7617,5023))<2)]
for a in AR:   # the sand yard of 椰影岛 9
    if a.get('t')=='椰影岛 9 号的院子' and a['g'].distance(Point(8471,15758))<8:
        o=a['g'].buffer(-1).buffer(1);a['g']=max(getattr(o,'geoms',[o]),key=lambda q:q.area);print('yard',a['g'].area,a['g'].bounds)
print('lot',len(_gp))
# stubs of path that lead from nothing to nothing
_wy3=_S3([g for v in S['m'].values() for g in v]+list(S['w'])+list(S['f'])+[a['g'] for a in AR if a.get('g') is not None and a['k'] in('plaza','platform','gravelc','parking','deck')])
_A3=[a for a in AR if a['k']=='pkwalk' and a.get('g') is not None];_at3=_S3([a['g'] for a in _A3]);_be3=_S3([Point(p[1],p[2]) for p in PT if p[0] in('bench','table','picnic','fountain','statue','pavilion','well')]);_st3=[]
for a in _A3:
    g=a['g']
    if g.area>45 or g.geom_type!='Polygon' or len(_at3.query(g,predicate='dwithin',distance=.4))>1 or len(_wy3.query(g,predicate='dwithin',distance=.5)) or len(_be3.query(g,predicate='dwithin',distance=1.5)): continue
    e=g.minimum_rotated_rectangle.exterior.coords;w,h=sorted((Point(e[0]).distance(Point(e[1])),Point(e[1]).distance(Point(e[2]))))
    if h/w>1.6 and min(g.distance(Point(q)) for q in ((3523,7816),(5176,1309)))>6: _st3.append(a)   # the alley of the allotments and the station path stay
print('stubs',len(_st3),[(round(a['g'].centroid.x),round(a['g'].centroid.y),round(a['g'].area)) for a in _st3]);_is={id(a) for a in _st3};AR[:]=[a for a in AR if id(a) not in _is]
