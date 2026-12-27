# faults of the checked version 4aa4d834: outer corners of the new streets, things on the station roof, park bridge, paths, an aquarium yard, a yard without a gate
import math,shapely
from collections import Counter
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union,linemerge
_n3=Counter();_pp3=lambda g,a=.05:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>a];_ll3=lambda g,a=.2:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>a]
# 1. outer corners
for cx,cy in((25725,9691),(25446,9755),(25725,9801.4)):
    Z=Point(cx,cy).buffer(11);A=unary_union([g for v in S['m'].values() for g in v if g.distance(Z)<14]);B=A.simplify(.03).buffer(-2.9,quad_segs=24,join_style=1).buffer(2.9,quad_segs=24);D=[u for u in _pp3(A.difference(B)) if u.distance(Point(cx,cy))<1.6 and u.area<9]
    D=unary_union(D);assert not D.is_empty,(cx,cy)
    for v in S['m'].values(): v[:]=[u for g in v for u in([g] if not g.intersects(D) else _pp3(g.difference(D.buffer(.004))))]
    N=A.difference(D);R=N.intersection(Point(cx,cy).buffer(9)).buffer(2.95,quad_segs=24).difference(N);near=D.buffer(4.4)
    o=[]
    for g in S['w']:                                      # the square corner of the pavement goes, the round one follows the kerb
        o+=[g] if not g.intersects(near) else _pp3(unary_union([g.difference(near),g.intersection(near).intersection(N.buffer(3.0,quad_segs=24))]))
    lot=unary_union([a['g'] for a in AR if a['k'] in('parking','pkisle') and a['g'].distance(Z)<1]+[Polygon()]).buffer(.35);bl=unary_union([b['g'] for b in BL if b['g'].distance(Z)<1]+[Polygon()])
    if cy<9790: add=R.intersection(D.buffer(5))
    else: add=unary_union([R.intersection(D.buffer(9)),box(25706,9798,25733,9806).intersection(unary_union([R]+[g for g in o if g.distance(Z)<1]).buffer(2.4).buffer(-2.4))]).difference(N)
    al=unary_union([g for g in o if g.distance(Z)<1]);add=add.difference(al.buffer(.005)).difference(lot).difference(bl)
    S['w'][:]=[u for g in o for u in([g] if not g.intersects(lot) or cy>9790 else _pp3(g.difference(lot)))]+_pp3(add,.3);_n3['round corner']+=1
    e=[]
    for l in S['ed']:
        e+=[l] if not l.intersects(D.buffer(.12)) else _ll3(l.difference(D.buffer(.12)),.1)
    arc=N.boundary.intersection(D.buffer(.13));arc=linemerge(arc) if arc.geom_type=='MultiLineString' else arc;S['ed'][:]=e+_ll3(arc,.3)
    PT[:]=[p for p in PT if not(p[0] in('grate','lamp','round') and D.buffer(.3).contains(Point(p[1:3])))]
# 2. the station: what stood before the old west wall goes out onto the square, what is under the roof is not seen from above
_st=next(b for b in BL if b.get('big') and b.get('n')=='星川中央站');_sr=unary_union([Polygon(l['poly']).buffer(0) for l in _st['big'] if 'poly' in l]).buffer(.2);o=[]
for p in PT:
    if _sr.contains(Point(p[1:3])) and p[0] in('ticketm','mapboard','bin','bench','escal','gates','lift'):
        if p[0] in('ticketm','escal','gates','lift'): _n3['under the station roof']+=1;continue
        p=(p[0],25724.6 if abs(p[2]-10350)>12 else 25723.4,p[2]+(3 if p[0]=='bin' else 0),*p[3:]);_n3['out to the square']+=1
    o.append(p)
PT[:]=o
for l in W['labels']:
    if l['t']=='买票' and abs(l['x']-25727)<1: l['x']=25731.5;l['y']=10357
# 3. small ones
PT[:]=[p for p in PT if not(p[0]=='rock' and Point(24948.5,6344).distance(Point(p[1:3]))<1)]
PT[:]=[p for p in PT if not(p[0]=='seat_b' and Point(25519.6,10155.2).distance(Point(p[1:3]))<1)]
for p in W['pois']:
    if p['n']=='星川百货': p['d']='玻璃屋顶像一条河，从楼中间流过去。下雨的日子，抬头看得见水。'
_bg=next(b for b in BL if b.get('n')=='星川百货')
for l in _bg['big']:
    if l['t']=='线' and l.get('lw')==2.6: g=LineString(l['pts']);l['pts']=[list(c) for c in shapely.ops.substring(g,1.6,g.length-1.6).coords]
_cl=box(25798.4,10661.4,25801.6,10666.5)                      # 展厅: the path runs out between the bays to the drive
AR[:]=[a for a in AR if not(a['k']=='pkwalk' and a['g'].distance(Point(25800,10661))<.5 and a['g'].area<30)]
AR.append(dict(k='pkwalk',g=unary_union([box(25798.8,10655.8,25801.2,10669.2),box(25798.8,10666.8,25818,10669.2)]),pri=2.3))
PT[:]=[p for p in PT if not(p[0]=='bayg' and abs(p[1]-25800)<.6 and abs(p[2]-10660)<1)]
_aq=next(b for b in BL if b.get('n')=='星川水族馆')['g']                 # 水族馆: the left-over pieces of the old yard become grass, the fence goes
for a in AR:
    if a['k']=='asphalt' and a['g'].distance(Point(24930,10165))<1 and a['g'].area<400: a['k']='grass_p' if False else 'park';a.pop('pri',None);_n3['old yard to grass']+=1
    elif a['k']=='asphalt' and a['g'].distance(Point(24930,10188))<1 and a['g'].area<200: a['k']='park';a.pop('pri',None);_n3['old yard to grass']+=1
_yq=box(24919,10126,24941,10200);_o=[]
PT[:]=[p for p in PT if not(p[0] in('crates','pallet','barrel','trolley','forklift') and _yq.contains(Point(p[1:3])))]
for a in AR:
    if a['k']=='deck' and a.get('pri')==3.2 and a['g'].distance(Point(25133,10097))<3: # the wooden bridge begins at the edge of the ring path
        r=[LineString(g.exterior.coords) for g in _pp3(a['g'])];w=[q['g'] for q in AR if q['k']=='pkwalk' and q['g'].distance(Point(25133,10097))<3];a['g']=max(_pp3(a['g'].difference(unary_union(w).buffer(-.15).intersection(box(25125,10088,25137.5,10106)))),key=lambda g:g.area);_n3['bridge end']+=1
for a in AR:
    if a['k']=='pkwalk' and a['g'].distance(Point(24903,6181))<6 and a['g'].intersects(box(24890,6170,24915,6200)):
        z=[q['g'] for q in AR if q['k']=='water' and q.get('brook') and q['g'].distance(Point(24903,6180))<8];a['g']=max(_pp3(a['g'].difference(unary_union(z).buffer(.35))),key=lambda g:g.area) if z else a['g'];_n3['path beside the spring']+=1
# 4. a gate where the yard lost its way out
_FK3={'fence','hedge','lowwall','whitewall','mudwall','wall2'}
def _gate3(x,y,a0):
    q=Point(x,y);ray=LineString([(x,y),(x+14*math.cos(a0),y+14*math.sin(a0))]);pv=unary_union([g for g in S['w'] if g.intersects(ray)]+[Polygon()]);
    if pv.is_empty: print('no pavement in front',x,y);return
    d=q.distance(ray.intersection(pv));P=LineString([(x,y),(x+(d+.1)*math.cos(a0),y+(d+.1)*math.sin(a0))]);AR.append(dict(k='pkwalk',g=P.buffer(.6,cap_style=2),pri=2.3));n=0
    for l in list(LN):
        if l['k'] in _FK3 and l['l'].intersects(P):
            c=l['l'].intersection(P);c=c if c.geom_type=='Point' else c.centroid;s=l['l'].project(c);u,v=l['l'].interpolate(max(0,s-.4)),l['l'].interpolate(s+.4);o=math.atan2(v.y-u.y,v.x-u.x);LN.remove(l);LN.extend([{**l,'l':w} for w in _ll3(l['l'].difference(c.buffer(.62)),.3)])
            if not n: PT.append(('bgate',c.x,c.y,o,1))
            n+=1
    PT[:]=[p for p in PT if not(p[0] in('flowerbed','bed','raisedbed','bench','round') and P.buffer(1).contains(Point(p[1:3])))];_n3['new gate']+=1 if n else 0
_gate3(8689.364,6406.407,.1008)
_dv=unary_union([a['g'] for a in AR if a['k'] in('dvd','asphalt','parking') and a['g'].distance(Point(25812,10668))<8]+[g for v in S['m'].values() for g in v if g.distance(Point(25812,10668))<8]+[g for g in S['w']+S['f'] if g.distance(Point(25812,10668))<8]+[a['g'] for a in AR if a['k']=='walk' and a['g'].distance(Point(25812,10668))<8])
for a in AR:
    if a['k']=='pkwalk' and a['g'].distance(Point(25812,10668))<.1 and a['g'].area<90: a['g']=max(_pp3(a['g'].difference(_dv)),key=lambda g:-g.distance(Point(25800,10660)))
_q=box(25706.5,9801.2,25726,9804.2).difference(unary_union([g for v in S['m'].values() for g in v if g.distance(Point(25716,9803))<15]+[g for g in S['w'] if g.distance(Point(25716,9803))<15]+[b['g'] for b in BL if b['g'].distance(Point(25716,9803))<15])).difference(box(25724.5,9803.6,25727,9805));S['w']+=_pp3(_q,.1)
for p in range(len(PT)):
    if PT[p][0]=='dropk' and abs(PT[p][1]-25692.7)<.1 and abs(PT[p][2]-9691)<.1: PT[p]=(*PT[p][:3],-math.pi/2,1)
for b in BL:
    if b.get('use')=='城墙塔楼' and Point(5850,15900).distance(b['g'])<250: b['use']='风铃亭';_n3['wind bell pavilion']+=1
print('323',dict(_n3))
