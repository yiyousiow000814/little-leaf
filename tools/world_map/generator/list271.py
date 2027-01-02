# carriageways with a knot or a bulge get even kerbs again; a broken path in the deer meadow joined
import math,json,shapely
import numpy as np
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,substring
def _pp(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
def _ls(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>a]
def _chk(c,n=3):
    for _ in range(n): c=[c[0]]+[q for a,b in zip(c,c[1:]) for q in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[c[-1]]
    return c
def ease(p,R=2.6):
    # a small step in the kerb becomes one straight line
    d=p.buffer(R);ms=[(k,i,g) for k,v in S['m'].items() for i,g in enumerate(v) if g.intersects(d)];M=unary_union([g.buffer(.01) for _,_,g in ms]);e=[q for q in _ls(M.boundary.intersection(d.buffer(-.01)) if M.geom_type=='Polygon' else M.boundary.intersection(d.buffer(-.01)))]
    from shapely.ops import linemerge
    e=linemerge(e) if len(e)>1 else e[0] if e else None
    e=max(_ls(e),key=lambda q:q.length) if e is not None else None
    if e is None or e.length<R*1.5: print('no ease',p);return
    a,b=e.coords[0],e.coords[-1];v=(b[0]-a[0],b[1]-a[1]);n=math.hypot(*v);v=(v[0]/n,v[1]/n);side=lambda s:Polygon([(a[0]-v[0]*9,a[1]-v[1]*9),(b[0]+v[0]*9,b[1]+v[1]*9),(b[0]+v[0]*9-v[1]*9*s,b[1]+v[1]*9+v[0]*9*s),(a[0]-v[0]*9-v[1]*9*s,a[1]-v[1]*9+v[0]*9*s)]).intersection(d)
    s1=max((side(1),side(-1)),key=lambda q:q.intersection(M).area);s2=d.difference(s1);ws=[(i,g) for i,g in enumerate(S['w']) if g.intersects(d)];W_=unary_union([g for _,g in ws]) if ws else Polygon();k,i,g=max(ms,key=lambda o:o[2].intersection(d).area)
    for K,I,G in ms:
        q=G.difference(s2)
        if (K,I)==(k,i): q=unary_union([q.buffer(.01),s1.difference(unary_union([x for a_,b_,x in ms if (a_,b_)!=(k,i)] or [Polygon()])).buffer(.01)]).buffer(-.01)
        S['m'][K][I]=max(_pp(q),key=lambda z:z.area)
    for i,g in ws: S['w'][i]=max(_pp(g.difference(s1)),key=lambda z:z.area,default=g)
    if W_.intersection(s2).area>.55*s2.area:
        j=max(ws,key=lambda o:o[1].intersection(d).area)[0];gap=s2.intersection(LineString([a,b]).buffer(.6)).difference(unary_union([g for _,g in ws]));S['w'][j]=max(_pp(unary_union([S['w'][j].buffer(.02),gap.buffer(.02)]).buffer(-.02)),key=lambda z:z.area)
    z=[]
    for g in S['ed']:
        if g.intersects(d) and g.distance(p)<1: z+=_ls(g.difference(d),.1)
        else: z.append(g)
    S['ed'][:]=z+[LineString([a,b])]
def reshape(D,l,h):
    band=l.buffer(h).intersection(D);old=[];best=None
    for k,v in S['m'].items():
        for i,g in enumerate(v):
            if g.intersects(D): old.append((k,i,g))
    U=unary_union([g for _,_,g in old]).intersection(D);W0=unary_union([g for g in S['w'] if g.intersects(D)]);miss=band.difference(unary_union([g for _,_,g in old]).buffer(.01))
    k0,i0,_=max(old,key=lambda o:o[2].intersection(band).area)
    for k,i,g in old:
        n=unary_union([g.difference(D).buffer(.01),g.intersection(band).buffer(.01)]+([miss.buffer(.02)] if (k,i)==(k0,i0) else [])).buffer(-.01);S['m'][k][i]=max(_pp(n),key=lambda q:q.area)
    free=U.difference(band.buffer(.01));gain=[q for q in _pp(free,.02) if q.buffer(.05).intersection(W0).length>.4]
    for i,g in enumerate(S['w']):
        if g.intersects(band):
            q=_pp(g.difference(band),.05);S['w'][i]=max(q,key=lambda v:v.area) if q else Polygon();S['w']+=[v for v in q if v is not S['w'][i]]
    S['w'][:]=[g for g in S['w'] if not g.is_empty]
    for q in gain:
        j=max(range(len(S['w'])),key=lambda j:S['w'][j].intersection(q.buffer(.05)).area if S['w'][j].intersects(q.buffer(.05)) else 0);n=unary_union([S['w'][j].buffer(.03),q.buffer(.03)]).buffer(-.03);S['w'][j]=max(_pp(n),key=lambda v:v.area)
    z=[]
    for g in S['ed']:
        if g.intersects(D): z+=_ls(g.difference(D),.2)
        else: z.append(g)
    S['ed'][:]=z
    for sg in(1,-1):
        for o in _ls(l.offset_curve(sg*h).intersection(D),.3): S['ed'].append(o)
    for sg in(1,-1):
        for o in _ls(l.offset_curve(sg*h).intersection(D),.3):
            for p in(Point(o.coords[0]),Point(o.coords[-1])):
                if D.boundary.distance(p)<.1: ease(p)
    print('reshaped',[round(v) for v in D.centroid.coords[0]],'to pavement',round(sum(q.area for q in gain),1),'to grass',round(free.area-sum(q.area for q in gain),1))
r=min((r for r in RD if not r.get('gone') and r['c']=='lane'),key=lambda r:r['l'].distance(Point(20161.5,12971.3)));c=list(r['l'].coords)
def rep(c,a,b,mid):
    i=min(range(len(c)),key=lambda i:math.dist(c[i],a));j=min(range(len(c)),key=lambda i:math.dist(c[i],b));assert i<j;return c[:i]+_chk([c[i]]+mid+[c[j]])+c[j+1:]
c=rep(c,(20171.5,12972.0),(20163.5,12960.0),[(20164.6,12966.0)]);c=rep(c,(20323.5,12540.0),(20334.8,12520.5),[(20329.3,12531.2),(20330.2,12525.2)]);r['l']=LineString(c)
reshape(Point(20163.5,12968).buffer(9.5),r['l'],r['w']/2);reshape(Point(20330,12528).buffer(11),r['l'],r['w']/2)
r=next(r for r in RD if r.get('n')=='仓前坊二巷' and not r.get('gone'));l=r['l'];a=l.project(Point(25140.4,9933.4));s=substring(l,max(0,a-9),a+12)
l2=LineString(_chk(list(s.coords)));reshape(box(25136,9930.5,25147.5,9940.6),l2,r['w']/2)
ease(Point(25138,9927.6),3.2)
# deer meadow: the last stretch is a trail like the rest of the way
for r in RD:
    if not r.get('gone') and r['c']=='path' and r['l'].within(box(26015,9250,26072,9292)): r['c']='trail';r['w']=3.0;print('trail',[round(v) for v in r['l'].bounds])
# fences stop at the edge of the small gravel places
_ga=shapely.STRtree([a['g'] for a in AR if a['k']=='gravelc' and a['g'].area<140]);_n=0
for x in LN:
    if x['k'] not in('wall2','fence','wall','woodfence','logwall') : continue
    for k in _ga.query(x['l'],'intersects'):
        q=_ls(x['l'].difference(_ga.geometries[k].buffer(-.25)),.8)
        if len(q)>=1 and sum(v.length for v in q)>x['l'].length-9: x['l']=max(q,key=lambda v:v.length);LN+=[{**x,'l':v} for v in q if v is not x['l']];_n+=1
print('fences at places',_n)
# 缆车路 car park: the path ends at the pavement of the road, not across its mouth
B=box(23262,6773.4,23274,6782);S['f'][:]=[max(_pp(g.difference(B)),key=lambda q:q.area) if g.intersects(B) and _pp(g.difference(B)) else g for g in S['f']]
for r in RD:
    if r.get('gone') or r['c'] not in('path','alley') or r['l'].distance(Point(23270.2,6775))>.6: continue
    q=_ls(r['l'].difference(B),2);
    if q: r['l']=max(q,key=lambda v:v.length);print('path cut',r['c'],r.get('n'))
# leftovers of old paths: beside the windmill, a tooth at a yard
for B_ in(box(6262,14860,6277,14871),box(7781.5,4965,7788,4972)):
    k_=unary_union([r['l'].buffer(r['w']/2+.12) for r in RD if not r.get('gone') and r['l'].distance(B_)<4])
    for i,g in enumerate(S['f']):
        if g.intersects(B_): q=_pp(g.difference(B_.difference(k_)),.3);S['f'][i]=max(q,key=lambda v:v.area) if q else g
