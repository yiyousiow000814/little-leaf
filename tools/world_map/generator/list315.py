# 贝壳岛 follows the 3D world (PR 765, 8fbe1c2e): west bend without a ring, two junctions apart, roads and pavements as built there, 贝壳岛杂货铺 moved back
import json,math,shapely
from shapely.geometry import shape,Point,LineString,Polygon,box
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
from collections import Counter
_I=box(5480,15700,6170,16300);_D='/tmp/h/shell765/';_n5=Counter()
_L5=lambda f:[(q['properties'],shape(q['geometry']).buffer(0) if 'Poly' in q['geometry']['type'] else shape(q['geometry'])) for q in json.load(open(_D+f))['features']]
_pp5=lambda g,a=.05:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>a]
def _ll5(g):
    g=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString']
    if len(g)>1: g=linemerge(g);g=list(getattr(g,'geoms',[g]))
    return [u for u in g if u.length>.05]
S=W['surf'];_pv=_L5('paving.json');_fi={p['material']:g for p,g in _L5('finish.json')}
_road=next(g for p,g in _pv if p.get('kind')=='road');_walk=next(g for p,g in _pv if p.get('kind')=='sidewalk').difference(_road).difference(next(g for p,g in _L5('buildings.json') if p['id']==12108).buffer(.12))
_asp=_fi['珊瑚砂柏油'].union(_fi['齐平石条'].intersection(_fi['珊瑚砂柏油'].buffer(.12))).intersection(_road);_stone=_road.difference(_asp)
_oldR=unary_union([g for v in S['m'].values() for g in v if g.intersects(_I)]);_oldW=unary_union([g for g in S['w'] if g.intersects(_I)])
_ob={i:b['g'] for i,b in enumerate(BL) if b['g'].intersects(_I)}
# ---- the shop moves back
_b=BL[12108];_o=_b['g'];_nw=next(g for p,g in _L5('buildings.json') if p['id']==12108);_dx,_dy=_nw.centroid.x-_o.centroid.x,_nw.centroid.y-_o.centroid.y;_d0=_b['door']
_b['g']=shapely.affinity.translate(_o,_dx,_dy) if hasattr(shapely,'affinity') else __import__('shapely.affinity',fromlist=['translate']).translate(_o,_dx,_dy)
_b['parts']=[(p[0]+_dx,p[1]+_dy,*p[2:]) for p in _b['parts']];_b['door']=(_d0[0]+_dx,_d0[1]+_dy,*_d0[2:])
print('12108 moved',round(_dx,2),round(_dy,2),'door',[round(v,2) for v in _b['door'][:2]],'off by',round(_b['g'].symmetric_difference(_nw).area,2))
for q in W['pois']:
    if _o.contains(Point(q['x'],q['y'])): q['x']+=_dx;q['y']+=_dy
# ---- what stands on the ground: moved exactly as in the list of the 3D side
_mv=[r.split(',') for r in open(_D+'furniture.csv').read().split('\n')[1:] if r];_pi=[k for k,p in enumerate(PT) if _I.contains(Point(p[1],p[2]))];_done5=set()
for r in _mv:
    x,y,X,Y,a0,a1=map(float,r[2:]);c=[k for k in _pi if PT[k][0]==r[1] and math.dist(PT[k][1:3],(x,y))<.12 and k not in _done5]
    if not c: _n5['not found '+r[1]]+=1;print('not found',r[:4]);continue
    k=c[0];_done5.add(k);PT[k]=(PT[k][0],X,Y,a1 if abs(a1-a0)>.01 or r[1] in('dropk','yield') else PT[k][3],*PT[k][4:]);_n5['moved '+r[1]]+=1
for k in _pi:
    p=PT[k];q=Point(p[1],p[2])
    if k in _done5: continue
    if (str(p[0]).startswith('sr_') and q.distance(Point(_d0[:2]))<.7) or (_o.contains(q) and p[0] not in('lamp',)): PT[k]=(p[0],p[1]+_dx,p[2]+_dy,*p[3:]);_done5.add(k);_n5['with the shop '+p[0]]+=1
# ---- roads, pavements
_ax={p['ref']:g for p,g in _L5('axes.json')}
def _road5(ref,near,w):
    g=_ax[ref];r=min((r for r in RD if not r.get('gone') and r['l'].intersects(_I) and r['c'] in('rural','lane','street') and r['l'].length>40),key=lambda r:abs(r['l'].interpolate(.6,normalized=True).distance(g))+abs(r['l'].interpolate(.3,normalized=True).distance(g))+abs(r['l'].length-g.length)/60)
    if r['l'].project(Point(g.coords[0]))>r['l'].project(Point(g.coords[-1])): g=LineString(list(g.coords)[::-1])
    print(ref,r['c'],r.get('n'),round(r['l'].length),'->',round(g.length));r['l']=g;r['w']=w
for ref,w in(('R10',6.2),('R11',6.2),('R12',6.2),('R13',6.2),('R14',8.56),('R15',6.2),('R16',6.2),('R19',6.2)): _road5(ref,None,w)
_m5=next(r for r in RD if r['c']=='rural' and r['l'].intersects(_I) and r['l'].length>200);_m5['l']=LineString([*_ax['east'].coords][:1]+[c for c in _ax['R09'].coords]);_m5['w']=6.96
for k in S['m']: S['m'][k][:]=[g for g in S['m'][k] if not g.intersects(_I)]
S['m'][3].extend(_pp5(_asp));S['m'][1].extend(_pp5(_stone));S['w'][:]=[g for g in S['w'] if not g.intersects(_I)]+_pp5(_walk)
_cov=_road.union(_walk).buffer(.01);_f5=[]
for g in S['f']:
    if not g.intersects(_I): _f5.append(g);continue
    _f5+=[u for u in _pp5(g.difference(_cov),.2)]
S['f'][:]=_f5+[u for p,g in _pv if p.get('material')=='步道红砖' for u in _pp5(g.difference(unary_union([h for h in _f5 if h.intersects(_I)]).union(_cov)),.3)]
S['ed'][:]=[l for l in S['ed'] if not l.intersects(_I)]+_ll5(_road.boundary.intersection(_walk.buffer(.06)))
S['bo'][:]=[l for l in S['bo'] if not l.intersects(_I)];_fl=_ll5(_asp.boundary.intersection(_stone.buffer(.06)));S.setdefault('fl',[]).extend([l for l in _fl if l.length>1]);print('stone rows',[round(l.length,1) for l in _fl])
# ---- places for cars, yards, fences
_pk=_L5('parking.json');_src={p['ref']:g for p,g in _pk if p['state']=='source'}
for p,g in _pk:
    if p['state']!='current' or not p['changed']: continue
    c=[a for a in AR if a['k']==p['kind'] and a['g'].distance(_src[p['ref']].centroid)<1.5]
    if c: c[0]['g']=max(_pp5(g.difference(_cov)),key=lambda u:u.area);_n5['car place '+p['ref']]+=1
    else: print('no place found',p['ref'])
_fe=_L5('fence.json')
for p,g in _fe:
    if p['state']!='source': continue
    k=min(range(len(LN)),key=lambda k:LN[k]['l'].hausdorff_distance(g) if LN[k]['k'] in('fence','hedge') and LN[k]['l'].distance(g)<.5 else 99);t=next(h for q,h in _fe if q['index']==p['index'] and q['state']=='current');print('fence',p['index'],round(LN[k]['l'].hausdorff_distance(g),2));LN[k]={**LN[k],'l':t}
_new=[]
for l in LN:
    if l['k'] not in('fence','hedge') or not l['l'].intersects(_I): _new.append(l);continue
    q=l['l'].difference(_cov.buffer(.12)) if l['l'].intersects(_cov) else l['l']
    if q is not l['l']: _n5['fence cut']+=1
    _new+=[l] if q is l['l'] else [{**l,'l':u} for u in _ll5(q) if u.length>.6]
LN[:]=_new
for a in AR:                                          # the old bed under roads and pavements goes with them
    if a['k']=='walk' and a['g'].intersects(_I) and a['g'].intersection(_oldW).area>.3*a['g'].area: u=_pp5(a['g'].difference(_oldW.union(_oldR).buffer(1.2)).buffer(-.4).buffer(.4),6);_n5['old bed']+=1;print('old bed left',[round(v.area) for v in u]);a['g']=max(u,key=lambda v:v.area) if u else Polygon()
_keep={'walk','park','reef','saltcrust','sandp','quay','pier','water'}
for a in AR:
    if a['g'].intersects(_I) and a['k'] not in _keep and a['g'].intersection(_cov).area>.02:
        u=_pp5(a['g'].difference(_cov),.3);_n5['ground cut '+a['k']]+=1;a['g']=max(u,key=lambda v:v.area) if u else Polygon()
AR[:]=[a for a in AR if not a['g'].is_empty]
# the bed of the old ring stands on the grass of the outer bend now; crushed shells beside 12124
_pt=_ax['planter'];AR.append(dict(k='flower',g=_pt.buffer(1.93),a=0));PT.append(('palm',_pt.x+.4,_pt.y,1.2,.8))
AR[:]=[a for a in AR if a['g'].geom_type=='Polygon' or not a['g'].intersects(_I)]
# ---- marks
PT[:]=[p for p in PT if not (p[0] in('yield','giveway') and _I.contains(Point(p[1],p[2])) and (Point(p[1],p[2]).distance(_road)<1 ))]
_y=[g for p,g in _L5('paint.json') if p.get('kind')=='yield'];_c=[]
for g in _y:
    z=g.centroid;q=next((c for c in _c if any(h.centroid.distance(z)<1.3 for h in c)),None)
    if q is None: _c.append([g])
    else: q.append(g)
print('give-way rows',[(len(c),[round(v,1) for v in unary_union(c).centroid.coords[0]]) for c in _c])
for c in _c:
    z=unary_union(c).centroid;f=min(_fl,key=lambda l:l.distance(z)) if _fl else None;e=f.interpolate(f.project(z)) if f is not None and f.distance(z)<9 else None
    v=[]                                             # the tip of a tooth: the corner farthest from the middle of the other two
    for g in c:
        P=[*g.exterior.coords][:-1]
        if len(P)>=3: P=max(((P[i],P[j],P[k]) for i in range(len(P)) for j in range(i) for k in range(j)),key=lambda t:Polygon(t).area);s=sorted(P,key=lambda t:-min(math.dist(t,o) for o in P if o is not t));v.append((s[0][0]-(s[1][0]+s[2][0])/2,s[0][1]-(s[1][1]+s[2][1])/2))
    ax,ay=sum(x for x,_ in v),sum(y for _,y in v);PT.append(('yteeth',z.x,z.y,math.atan2(ay,ax)-math.pi/2,1))
# lowered kerbs keep their place on the kerb line; what the 3D side took away goes
_ok5=_oldR.boundary;_nk5=_road.boundary
for k,p in enumerate(PT):
    if p[0] in('dropk','dropw') and _I.contains(Point(p[1],p[2])) and _ok5.distance(Point(p[1],p[2]))<4 and _nk5.distance(Point(p[1],p[2]))<4 and not any(abs(p[1]-float(r[4]))<.01 and abs(p[2]-float(r[5]))<.01 for r in _mv):
        q=Point(p[1],p[2]);a=_ok5.interpolate(_ok5.project(q));b=_nk5.interpolate(_nk5.project(q));PT[k]=(p[0],p[1]+b.x-a.x,p[2]+b.y-a.y,*p[3:]);_n5['kerb ramp follows '+p[0]]+=1
PT[:]=[p for p in PT if not (p[0]=='crate' and math.dist(p[1:3],(5863.0,15901.3))<.3)]
_c=[a for a in AR if a['k'][:2]=='dv' and a['g'].distance(Point(5904.7,15981.5))<1.5];print('pressed sand and shells',[(a['k'],round(a['g'].area)) for a in _c])
for a in _c: a['k']='dve'
PT[:]=[(p[0],5950.6,15847.8,*p[3:]) if p[0]=='palm' and math.dist(p[1:3],(5952.8,15846.4))<.3 else p for p in PT]
0 and print([(p[0],round(_ok5.distance(Point(p[1],p[2])),2),round(_nk5.distance(Point(p[1],p[2])),2)) for p in PT if p[0] in('dropk','dropw') and _I.contains(Point(p[1],p[2]))][:40])
# what still stands on a road or in a house
_h5=STRtree([b['g'] for b in BL]);bad=[]
for p in PT:
    q=Point(p[1],p[2])
    if _I.contains(q) and p[0] not in('zeb4','zeb6','zeb8','tactile','grate','yteeth','arrow','bayh','bayg') and not str(p[0]).startswith('coral'):
        if q.distance(_road)<.05: bad.append(('road',p[0],round(p[1],1),round(p[2],1)))
        elif q.distance(_walk)<.05 and q.distance(_oldW)>.1: bad.append(('pavement',p[0],round(p[1],1),round(p[2],1)))
print('on the road or newly on the pavement',bad)
for i,g in _ob.items():
    a=BL[i]['g'].intersection(_cov).area
    if a>.05: print('house on the paving',i,round(a,2))
print('315',dict(_n5))
