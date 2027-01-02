# private yards keep off roads and pavements; a fence, hedge or low wall is open where a path goes through; the sheep behind the lighthouse get a paddock of their own
import re as _r0,collections
from shapely.ops import unary_union as _u0,linemerge as _m0
_road0=[g for v in S['m'].values() for g in v]+list(S['w'])+[a['g'] for a in AR if a['k']=='farm' and a.get('g') is not None];_rt0=_T48(_road0);_c0=collections.Counter()
_bg0=[b['g'] for b in BL];_bt0=_T48(_bg0)
for a in AR:
    g=a.get('g')
    if g is None or not _r0.search('号的(后院|院子)',a.get('t') or '') or g.area>3000: continue
    I=[_road0[int(i)] for i in _rt0.query(g.buffer(-.3),predicate='intersects')] if not g.buffer(-.3).is_empty else []
    if not I or sum(z.intersection(g).area for z in I)<2: continue
    R=g.difference(_u0(I).buffer(.25)).buffer(-.5).buffer(.5,join_style=2);C=[c for c in getattr(R,'geoms',[R]) if c.geom_type=='Polygon' and c.area>8]
    if C: n=max(C,key=lambda c:c.area);print('  yard',a['t'],round(g.area),round(n.area));a['g']=n;_c0['yards']+=1
_sh=[p for p in PT if 'sheep' in p[0] and math.dist(p[1:3],(16884,4222))<45];print('sheep',len(_sh))
_way0=[g for v in S['m'].values() for g in v]+list(S['w'])+[g for g in S['f'] if hasattr(g,'area')]+[a['g'] for a in AR if a['k']=='pkwalk'];_wt0=_T48(_way0)
_gone0=set();_add0=[]
if _sh:
    H=_u0([Point(p[1:3]) for p in _sh]).convex_hull.buffer(5);H=H.difference(_u0([_way0[int(i)] for i in _wt0.query(H,predicate='intersects')]).buffer(1.3)).difference(_u0([_bg0[int(i)] for i in _bt0.query(H,predicate='intersects')]+[Point(0,0)]).buffer(1));H=max(getattr(H,'geoms',[H]),key=lambda g:g.area).buffer(-2).buffer(2).simplify(.5)
    for i,l in enumerate(LN):
        if l['k']=='fence' and l['l'].distance(Point(16884,4222))<25 and l['l'].length>25: _gone0.add(i);print('  old fence',round(l['l'].length))
    _add0.append(dict(k='fence',l=LineString(H.exterior.coords)));print('  paddock',round(H.area))
for i,l in enumerate(LN):
    if l['k'] not in('fence','hedge','lowwall','whitewall','mudwall','adobewall') or i in _gone0: continue
    I=[_way0[int(j)] for j in _wt0.query(l['l'],predicate='intersects')]
    if not I: continue
    U=_u0(I);z=U.intersection(l['l']).length
    if z<.6 or l['l'].distance(Point(11623,2805))<40: continue
    P_=[u for u in getattr(U.intersection(l['l']),'geoms',[U.intersection(l['l'])]) if u.length>.5]
    d=l['l'].difference(_u0(P_).buffer(.45));K=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>.9];_gone0.add(i);_c0[l['k']]+=1
    for u in K: _add0.append({**l,'l':u})
LN[:]=[l for i,l in enumerate(LN) if i not in _gone0]+_add0;print('openings',dict(_c0))
