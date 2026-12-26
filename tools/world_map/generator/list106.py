# a short pavement in the open country that leads from nothing to nothing goes; the road keeps its plain edge there
from shapely.ops import unary_union as _u6
from shapely.strtree import STRtree as _S6
_U6=_u6([g.buffer(.05) for g in S['w']]);_U6=list(getattr(_U6,'geoms',[_U6]));_b6=_S6([b['g'] for b in BL]);_P6=[Point(p[1],p[2]) for p in PT if p[0].startswith(('zeb','busbox','tactile','busbar'))];_p6=_S6(_P6)
_O6=list(S['f'])+[r['l'] for r in RD if r['c'] in('path','trail','track','ped','alley','steps')]+[a['g'] for a in AR if a.get('g') is not None and a['k'] in('plaza','platform','parking','pkwalk','gravelc','deck','court','yard','asphalt')];_o6=_S6(_O6)
import json as _j6
_R6=[(r['x'],r['y'],r['半径']) for r in _j6.load(open('/tmp/h/roundabouts.json'))];_go=[]
for g in _U6:
    if g.area<60 or g.area/g.length>1.8 or g.length/2>75 or len(_b6.query(g,predicate='dwithin',distance=9)) or len(_p6.query(g,predicate='dwithin',distance=3)) or len(_o6.query(g,predicate='dwithin',distance=.9)): continue
    c=g.centroid
    if any(math.dist((c.x,c.y),(x,y))<q+34 for x,y,q in _R6): continue
    if any(m.distance(g)<.5 and m.boundary.intersection(g.buffer(.4)).length>.75*g.length for v in S['m'].values() for m in v): continue   # an island in the road
    if any(math.dist((c.x,c.y),q)<12 for q in ((4353,11496),(21929,7041),(14328,6788))): _go.append(g)   # the others belong to bus terminals or a crossing
print('orphan pavements',[(round(g.centroid.x),round(g.centroid.y),round(g.length/2)) for g in _go])
if _go:
    G=_u6(_go)
    S['w']=[u for g in S['w'] for u in ([g] if not g.intersects(G) else [q for q in getattr(g.difference(G),'geoms',[g.difference(G)]) if q.geom_type=='Polygon' and q.area>.3])]
    for k in('bo','mo','ed'):
        n=[]
        for l in S[k]:
            if l.distance(G)>.3: n.append(l);continue
            d=l.difference(G.buffer(.3));n+=[q for q in getattr(d,'geoms',[d]) if q.geom_type=='LineString' and q.length>.3]
        S[k]=n
    for v in S['m'].values():
        for m in v:
            if m.distance(G)<.4:
                e=m.boundary.intersection(G.buffer(.3));S['ed']+=[q for q in getattr(e,'geoms',[e]) if q.geom_type=='LineString' and q.length>.5]
    print('kinds near',[ (a['k'],round(a['g'].area)) for a in AR if a.get('g') is not None and a['k']=='walk' and a['g'].distance(G)<.5])
    AR[:]=[a for a in AR if not(a['k']=='walk' and a.get('g') is not None and a['g'].distance(G)<.5 and a['g'].intersection(G.buffer(.4)).area>.7*a['g'].area)]

# 滑雪坡路: where the road gets its third lane the edge swings out softly, and the pavement goes with it
_c6=Point(11333,3383);D=_c6.buffer(30,64);_mk=[(k,i) for k,v in S['m'].items() for i,m in enumerate(v) if m.distance(_c6)<14]
print('snow road',[(k,round(S['m'][k][i].area)) for k,i in _mk],[(k,sum(l.distance(_c6)<14 for l in S[k])) for k in('bo','mo','ed')])
if _mk:
    k,i=max(_mk,key=lambda q:S['m'][q[0]][q[1]].area);m=S['m'][k][i];M=_u6([S['m'][a][b] for a,b in _mk]);N=M.buffer(26,quad_segs=32).buffer(-26,quad_segs=32).intersection(D).difference(M.buffer(.01));N=[u for u in getattr(N,'geoms',[N]) if u.area>.5 and u.distance(_c6)<16];print('fill',[round(u.area,1) for u in N])
    if N:
        F6=_u6(N);oldw=_u6([w for w in S['w'] if w.distance(_c6)<30]);m2=_u6([m,F6.buffer(.03)]).buffer(.02).buffer(-.02);_k6=Point(11333.5,3377.5).buffer(9);sm=m2.buffer(-5.4,quad_segs=32).buffer(5.4,quad_segs=32);m2=_u6([m2.difference(_k6),m2.intersection(_k6).intersection(sm.buffer(.01))]).buffer(.03).buffer(-.03);m2=max(getattr(m2,'geoms',[m2]),key=lambda u:u.area);S['m'][k][i]=m2
        z6=_u6([F6.buffer(5),_k6]).intersection(box(11303,3300,11420,3500));band=m2.buffer(2.4,quad_segs=32).difference(m2.buffer(-.01)).intersection(z6);band=[u for u in getattr(band.intersection(box(11303,3300,11420,3500)),'geoms',[band.intersection(box(11303,3300,11420,3500))]) if u.area>1 and u.distance(F6)<.5]
        W6=_u6([oldw.difference(_u6([m2,z6]))]+[b.buffer(.03) for b in band]).difference(m2);W6=W6.buffer(.6).buffer(-1.2).buffer(.6)
        S['w']=[w for w in S['w'] if w.distance(_c6)>=30]+[u for u in getattr(W6,'geoms',[W6]) if u.area>.5]
        for q in('bo','mo','ed'):
            n=[]
            for l in S[q]:
                if l.distance(F6)>4.5: n.append(l);continue
                d=l.difference(F6.buffer(4.5));n+=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>.2]
            S[q]=n
        e=m2.boundary.intersection(F6.buffer(4.5));S['bo']+=[u for u in getattr(e,'geoms',[e]) if u.geom_type=='LineString' and u.distance(W6)<.3 and u.length>.3]
        for a in AR:
            if a['k']=='walk' and a.get('g') is not None and a['g'].distance(F6)<3: a['g']=_u6([a['g'].difference(z6),W6.intersection(z6)]).buffer(0)
