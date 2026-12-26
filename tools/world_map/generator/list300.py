# yards of rubbish stations, works and lots keep the walls and the open side they had; loose ends; three small path corners
import shapely,math
from shapely.geometry import Point,LineString,box
from shapely.ops import unary_union,linemerge
from collections import Counter
WK_={'hedge','fence','lowwall','wall','stonewall','bamboo','picket','whitewall','adobewall','mudwall','wall2'};gc=Counter();_pp=lambda g,a=0:[q for q in getattr(g,"geoms",[g]) if q.geom_type=="Polygon" and q.area>a]
_SV={'court_d','sandlot','snowlot','yard','asphalt','plaza','parking'};_ld=[l for l in _live['lines'] if l['k'] in WK_];_LT=shapely.STRtree([l['l'] for l in _ld]);_lw={l['l'].wkb for l in _ld};_hs=[b['g'] for b in BL];_hT=shapely.STRtree(_hs);_la={a['g'].wkb for a in _live['areas']}
_sy=[a['g'] for a in AR if a['k'] in _SV and 20<a['g'].area<6000 and a['g'].geom_type=='Polygon' and a['g'].wkb in _la];_sT2=shapely.STRtree(_sy);_ex=[g.exterior.buffer(1.25) for g in _sy];_ch2=set();new=[]
for i,l in enumerate(LN):      # which yards have other walls than before
    if l['k'] in WK_ and l['l'].wkb not in _lw:
        for j in _sT2.query(l['l'],'dwithin',distance=1.25):
            if l['l'].intersection(_ex[int(j)]).length>1.5: _ch2.add(int(j))
print('service yards',len(_sy),'with other walls',len(_ch2))
_z=[_ex[j] for j in sorted(_ch2)];_zT=shapely.STRtree(_z);out=[]
for l in LN:
    if l['k'] in WK_:
        js=_zT.query(l['l'],'intersects')
        if len(js):
            r=l['l'].difference(unary_union([_z[int(j)] for j in js]))
            for q in getattr(r,'geoms',[r]):
                if q.geom_type=='LineString' and q.length>1.6: out.append(dict(l,l=q))
            continue
    out.append(l)
for j in sorted(_ch2):
    e=_ex[j]
    for i in _LT.query(e,'intersects'):
        r=_ld[int(i)]['l'].intersection(e);h=[_hs[int(k)].buffer(.25) for k in _hT.query(r,'intersects')];r=r.difference(unary_union(h)) if h else r;r=linemerge(r) if r.geom_type=='MultiLineString' else r
        for q in getattr(r,'geoms',[r]):
            if q.geom_type=='LineString' and q.length>1. and not any(q.intersection(u.buffer(.3)).length>.7*q.length for u in new if u.distance(q)<.3): out.append(dict(_ld[int(i)],l=q));new.append(q);gc['old wall back']+=1
LN[:]=out
# a short loose end of a new wall goes
_all=[l['l'] for l in LN if l['k'] in WK_]
for _ in range(2):
    idx=[i for i,l in enumerate(LN) if l['k'] in WK_];T=shapely.STRtree([LN[i]['l'] for i in idx]);dr=set()
    for n,i in enumerate(idx):
        g=LN[i]['l']
        if g.wkb in _lw or g.length>3.2 or g.is_ring: continue
        fr=0
        for e in(0,-1):
            q=Point(g.coords[e]);fr+=not(len(_hT.query(q,'dwithin',distance=.6)) or any(int(j)!=n for j in T.query(q,'dwithin',distance=.4)))
        if fr: dr.add(i)
    gc['loose end gone']+=len(dr);LN[:]=[l for i,l in enumerate(LN) if i not in dr]
    if not dr: break
# path corners
for x,y,op in((12215.7,6804.,'c'),(6261.,14858.,'o'),(6275.5,14862.5,'o')):
    b=Point(x,y).buffer(7);js=[j for j in range(len(S['f'])) if S['f'][j].intersects(b)]
    if not js: print('no path at',x,y);continue
    u=unary_union([S['f'][j] for j in js]);w=u.buffer(2.6).buffer(-2.6) if op=='c' else u.buffer(-.85).buffer(.85);v=unary_union([u.difference(b),w.intersection(b)]).buffer(.03).buffer(-.03)
    for j in sorted(js,reverse=True): del S['f'][j]
    S['f'].extend(_pp(v,.5));gc['path corner']+=1
# narrow slits of grass that run into a yard are closed (not where a wall, a house or paving stands in them)
_yk=_SV|{a['k'] for a in AR if a.get('yd')};_yi=[i for i,a in enumerate(AR) if a['k'] in _yk and 20<a['g'].area<6000 and a['g'].geom_type=='Polygon'];_yT=shapely.STRtree([AR[i]['g'] for i in _yi])
_sf=[u for v in S['m'].values() for u in v]+S['w']+S['f'];_sT=shapely.STRtree(_sf);_wl=[l['l'] for l in LN];_wT=shapely.STRtree(_wl);_ng=[]
for i in _yi:
    g=AR[i]['g'];c=g.buffer(.5,join_style=2).buffer(-.5,join_style=2).intersection(g.envelope.buffer(.01)).difference(g)
    ad=[q for q in _pp(c,.15) if q.intersection(g.buffer(.02)).length>0 and g.boundary.buffer(.05).intersection(q.boundary).length>.72*q.length and not len(_wT.query(q.buffer(-.03),'intersects'))]
    if not ad: continue
    ob=[_hs[int(j)] for j in _hT.query(g,'dwithin',distance=.6)]+[_sf[int(j)] for j in _sT.query(g,'dwithin',distance=.6)]+[AR[_yi[int(j)]]['g'] for j in _yT.query(g,'dwithin',distance=.6) if _yi[int(j)]!=i]
    ad=[q.buffer(.04,join_style=2) for q in ad];u=unary_union([g]+[unary_union(ad).difference(unary_union(ob)) if ob else unary_union(ad)]);u=_pp(u,5)
    if u and max(q.area for q in u)>g.area: _ng.append((i,max(u,key=lambda t:t.area)))
for i,u in _ng: AR[i]['g']=u;gc['grass slit closed']+=1
print('service',dict(gc))
