# no hut on a path, no path under a wall; slabs where a paved path crosses a brook; the mouths of the new drives without horns or gaps
import math
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from shapely.affinity import translate
from shapely.strtree import STRtree
pp_=lambda g,m=.3:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>m]
n=0;TF=STRtree(S['f'])
for r in RD:
    if r.get('gone') or not r.get('br') or not r.get('bt'): continue
    bt=(list(r['bt'])+[0]*9)[:len(r['br'])]
    for i,b in enumerate(r['br']):
        if bt[i]==1 and len(TF.query(b.interpolate(.5,normalized=True).buffer(.3),predicate='intersects')): bt[i]=9;n+=1
    r['bt']=bt
print('slabs instead of stones',n)
SK={'canopy','bridge','gate','overpass','arcade','footbridge','station'};SM={'shed','hut','ware','barn','cabin'}
sf=lambda:S['f']+S['w']+[g for v in S['m'].values() for g in v]
A=sf();TA=STRtree(A);TB=STRtree([b['g'] for b in BL]);_tr=[r for r in RD if not r.get('gone') and r['c'] in('track','trail','path','lane') and r['l'].length>2];trk=[r['l'].buffer(max(1.2,r['w']/2)) for r in _tr];tre=[[Point(r['l'].coords[0]),Point(r['l'].coords[-1])] for r in _tr];TK=STRtree(trk);WA=[a['g'] for a in AR if a['k'] in('water','paddy','paddyw','paddyg','pond')];TWa=STRtree(WA);RLS=[r['l'].buffer(2.6) for r in W['rails'] if not r.get('gone')];TR_=STRtree(RLS);mv=ct=0
hit=lambda g,T,L:sum(g.intersection(L[int(i)]).area for i in T.query(g,predicate='intersects'))
for j,b in enumerate(BL):
    if b['k'] in SK or b['g'].area>900: continue
    g=b['g'];a=hit(g,TA,A);k=sum(g.intersection(trk[int(i)]).area for i in TK.query(g,predicate='intersects') if min(e.distance(g) for e in tre[int(i)])>2)
    if b['k'] in SM or (b['g'].area<80 and not b.get('n')):
        if a<4.3 and k<4 and min(math.dist((g.centroid.x,g.centroid.y),f_) for f_ in((21649,13055),(7061,14620)))>5: continue
        best=None
        for d in(1,1.5,2,2.5,3,4,5,6,7.5,9):
            for h in range(16):
                dx,dy=d*math.cos(h*math.pi/8),d*math.sin(h*math.pi/8);q=translate(g,dx,dy);z=q.buffer(.5)
                if hit(z,TA,A)>.05 or hit(q,TK,trk)>.3 or hit(z,TWa,WA)>.05 or hit(z,TR_,RLS)>0 or any(int(i)!=j for i in TB.query(z,predicate='intersects')): continue
                best=(dx,dy);break
            if best: break
        if best:
            dx,dy=best;b['g']=translate(g,dx,dy);z=b['g'].buffer(.6)
            if b.get('parts'): b['parts']=[(p[0]+dx,p[1]+dy)+tuple(p[2:]) for p in b['parts']]
            for i,t in enumerate(PT):
                if g.buffer(1).contains(Point(t[1:3])) and t[0] not in('lamp',): PT[i]=(t[0],t[1]+dx,t[2]+dy)+tuple(t[3:])
            PT[:]=[t for t in PT if not(t[0] in('oak','round','pine','bush','stone','rock','tuft','palm','birch') and z.contains(Point(t[1:3])) and not g.contains(Point(t[1:3])))]
            mv+=1;print('moved',b['k'],(round(g.centroid.x),round(g.centroid.y)),round(math.hypot(dx,dy),1),'of',round(a,1),round(k,1));continue
    if a>5:
        z=g.buffer(.45,join_style=2);ok=True
        for L in(S['f'],S['w']):
            for u in [u for u in L if u.intersects(g)]:
                d=pp_(u.difference(z),.6);w=[q for q in d if q.buffer(-.45).area>.2]
                if len(w)>1 and sorted(q.area for q in w)[-2]>12: ok=False;print('would cut in two',b['k'],b.get('n'),(round(g.centroid.x),round(g.centroid.y)),[round(q.area) for q in w]);continue
                L.remove(u);L.extend(w);ct+=1
print('moved',mv,'paths cut back',ct)
# mouths of the drives made last: horns off, thin gaps to the pavement closed
A=sf();TA=STRtree(A);k=0
for x,y in((11461,3417),(21606,12465),(3629,7923),(6276,11143),(14006,7877),(7071,15096),(23885,13167),(26083,12185),(26707,9432),(14166,10711),(26197,12523),(3539,10463),(25819,10664),(20974,7598),(24223,7127)):
    q=Point(x,y)
    for a in [a for a in AR if a['k'][:2]=='dv' and a['g'].distance(q)<5 and a['g'].area>14][:1]:
        g=a['g'];nb=[A[int(i)] for i in TA.query(g.buffer(1.6),predicate='intersects')];u=unary_union(nb);t=g.buffer(-.95,join_style=2).buffer(.95,join_style=2).intersection(g)
        fill=unary_union([t,u]).buffer(.9,join_style=2).buffer(-.9,join_style=2).difference(u).intersection(t.buffer(1.5,cap_style=2,join_style=2));fill=fill.buffer(-.1).buffer(.1);w=pp_(unary_union([t,fill]).buffer(.03).buffer(-.03).difference(u))
        if w: a['g']=max(w,key=lambda v:v.area);k+=1
        z=a['g'].buffer(.5);n0=len(PT);PT[:]=[p for p in PT if not(p[0] in('flowerbed','planter','bench','bush','pot') and Point(p[1:3]).distance(a['g'])<(1.9 if p[0]=='flowerbed' else .4))]
print('mouths',k)
