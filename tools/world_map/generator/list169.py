# the castle houses' cars get a way from the yard to the road; two places nobody can reach go; lumps on path edges are rounded off
import math,json
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
_pp=lambda g,m=.3:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>m]
_M=[g for v in S['m'].values() for g in v]+[r['l'].buffer(r['w']/2) for r in RD if not r.get('gone') and r['c'] not in('path','steps','trail','ped')];TM=STRtree(_M);_B=STRtree([b['g'] for b in BL]);_BG=[b['g'] for b in BL];_WL=[l for l in LN if l['k'] in('whitewall','lowwall','fence','hedge','mudwall','stonewall')];TW=STRtree([l['l'] for l in _WL])
new=[]
for x,y in((25424,11864),(25451,11932),(25507,11954),(25520,11956),(25494,12010),(25546,12011),(25521,12008),(25581,12005),(25374,11863),(25383,11919)):
    q=Point(x,y);pad=min((a for a in AR if a['k'][:2]=='dv' and a['g'].area>9),key=lambda a:a['g'].distance(q));ct=[a['g'] for a in AR if a['k'] in('court','court_d','yard','gravelc') and a['g'].distance(pad['g'])<.5]
    base=unary_union([pad['g']]+ct).buffer(.3).buffer(-.3);base=max(_pp(base),key=lambda g:g.area);best=None
    R=[_M[int(i)] for i in TM.query(q,predicate='dwithin',distance=70)];m=unary_union(R)
    for s in range(0,int(base.exterior.length*2)):
        p=base.exterior.interpolate(s/2)
        for dst in(m.boundary.interpolate(m.boundary.project(p)),):
            L=LineString([p,dst]);
            if L.length<.5 or L.length>45: continue
            z=L.buffer(1.7,cap_style=2)
            if any(_BG[int(i)].intersects(z.buffer(.4)) for i in _B.query(z.buffer(1))): continue
            if L.intersection(base).length>1.5: continue
            w=sum(_WL[int(i)]['l'].intersection(z).length for i in TW.query(z,predicate='intersects'))
            sc=L.length+6*w+.6*p.distance(pad['g'])
            if best is None or sc<best[0]: best=(sc,p,dst,w)
    if not best: print('none',x,y);continue
    sc,p,d,w=best;ux,uy=(d.x-p.x)/p.distance(d),(d.y-p.y)/p.distance(d);L=LineString([(p.x-ux*1.2,p.y-uy*1.2),(d.x+ux*.3,d.y+uy*.3)]);z=L.buffer(1.65,cap_style=2)
    # wider where it meets the road
    e=Polygon([(d.x-uy*2.9+ux*.3,d.y+ux*2.9+uy*.3),(d.x+uy*2.9+ux*.3,d.y-ux*2.9+uy*.3),(d.x+uy*1.65-ux*1.6,d.y-ux*1.65-uy*1.6),(d.x-uy*1.65-ux*1.6,d.y+ux*1.65-uy*1.6)])
    g=unary_union([z,e]).difference(unary_union([m]+[u for u in S['w']+S['f'] if u.distance(z)<1]+[base]))
    new+=[dict(k=pad['k'],g=u,a=math.atan2(uy,ux),pri=pad.get('pri',3.3)) for u in _pp(g)]
    for i in TW.query(z,predicate='intersects'): l=_WL[int(i)];c=l['l'].difference(z.buffer(.2));c=[u for u in getattr(c,'geoms',[c]) if u.length>.5];l['l']=c[0] if c else LineString([(1,1),(2,1)]);LN.extend(dict(l,l=u) for u in c[1:])
    PT[:]=[t for t in PT if not(z.buffer(.6).contains(Point(t[1:3])) and t[0] in('oak','olive','round','pine','bush','shrub','tuft','stone','rock','blooms','lamp'))]
    print((x,y),'way',round(L.length,1),'wall',round(w,1),'end',(round(d.x),round(d.y)))
AR.extend(new)
GO=[a for a in AR if a['k'][:2]=='dv' and (a['g'].distance(Point(23811.5,13129.5))<2 or a['g'].distance(Point(7465,4933))<2)];zz=unary_union([a['g'] for a in GO]).buffer(.6);ids={id(a) for a in GO};AR[:]=[a for a in AR if id(a) not in ids];PT[:]=[p for p in PT if not(p[0][:3]=='car' and zz.contains(Point(p[1:3])))]
G_=json.load(open('/tmp/bt/gone167.json'));G_=[g for g in G_ if g[:2] not in([23811.5,13129.5],[7465,4933])]+[[23811.5,13129.5],[7465,4933]];json.dump(G_,open('/tmp/bt/gone167.json','w'));print('out',len(GO))
