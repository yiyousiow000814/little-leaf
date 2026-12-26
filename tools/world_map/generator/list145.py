# every common yard, small park, workshop and square has a way in from the street
import math,heapq,shapely,json as _js
import numpy as np
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,nearest_points,linemerge
from shapely.strtree import STRtree
from shapely.prepared import prep
way=S['w']+S['f']+[g for m in S['m'] for g in S['m'][m]]+[r['l'].buffer(r['w']/2) for r in RD if not r.get('gone') and r['c'] in('track','trail','steps','path') and r['l'].length>2]+[a['g'] for a in AR if a['k'] in('asphalt','parking','gravelc','coach','quay','platform','forecourt','pkwalk','walk')];WT=STRtree(way)
K=[a for a in AR if a['k'] in('plaza','yard','busyard','park','court_d') and a['g'].area>120];KT=STRtree([a['g'] for a in K])
BT5=STRtree([b['g'] for b in BL]);block=[a['g'] for a in AR if a['k'] in('court','jgarden','field','paddy','water','pond','garden','lake','orchard','filterbed','pool')];OT=STRtree(block)
wl=[l['l'] for l in LN if l['k'] in('fence','hedge','lowwall','whitewall','mudwall','adobewall','wall2','stonewall','wall','ditch','canal','brook','drain','tea')];LT=STRtree(wl);RT=STRtree([r['l'] for r in W['rails'] if not r.get('gone')] or [LineString([(0,0),(0,1)])]);tree=[Point(p[1:3]) for p in PT if 'tree' in p[0] or p[0] in('pine','sakura','maple','palm','oak','birch')];TT=STRtree(tree)
todo=[];done=[];fail=[]
for i,a in enumerate(K):
    if len(WT.query(a['g'],predicate='dwithin',distance=.6)): continue
    n=[int(j) for j in KT.query(a['g'],predicate='dwithin',distance=.6) if int(j)!=i];todo.append((i,n))
# places that touch one another share one way
seen=set();extra=[]
todo.sort(key=lambda q:min((way[int(j)].distance(K[q[0]]['g']) for j in WT.query(K[q[0]]['g'],predicate='dwithin',distance=45)),default=99))
for i,n in todo:
    if i in seen: continue
    grp={i};st=[i];ok=False;d=dict(todo)
    while st:
        x=st.pop()
        for y in d.get(x,[]):
            if y not in d: ok=True
            elif y not in grp: grp.add(y);st.append(y)
    seen|=grp
    if ok: continue
    g=unary_union([K[j]['g'].buffer(.05) for j in grp]);w2=3.2 if any(K[j]['k'] in('yard','busyard') for j in grp) else 2.4;m=w2/2+.35
    R=None
    for reach in(18,45,90):
        hs=[int(j) for j in WT.query(g,predicate='dwithin',distance=reach)];ex=[q for q in extra if q.distance(g)<reach]
        if not hs and not ex: continue
        z=g.buffer(reach+6);x0,y0,x1,y1=z.bounds;c=.75
        if (x1-x0)*(y1-y0)/c/c>4e5: c=1.5
        nx,ny=int((x1-x0)/c)+1,int((y1-y0)/c)+1;X,Y=np.meshgrid(x0+np.arange(nx)*c,y0+np.arange(ny)*c)
        P=shapely.points(X,Y);cost=np.ones(P.shape)
        cl=lambda q:shapely.clip_by_rect(q,x0-5,y0-5,x1+5,y1+5);ob=[BL[int(j)]['g'].buffer(m) for j in BT5.query(z)]+[cl(block[int(j)]).buffer(m-.5) for j in OT.query(z)]+[cl(RT.geometries[int(j)]).buffer(m+1.6) for j in RT.query(z)]+[cl(wl[int(j)]).buffer(m-.3) for j in LT.query(z)]
        shapely.prepare(g);inn=shapely.contains(g,P);bad=np.zeros(P.shape,bool)
        if ob: oz=unary_union(ob);shapely.prepare(oz);bad=shapely.intersects(oz,P)
        tr=[tree[int(j)].buffer(1.7) for j in TT.query(z)]
        if tr: tu=unary_union(tr);cost[shapely.intersects(tu,P)]=4
        ou=unary_union([shapely.clip_by_rect(way[j],*z.bounds) for j in hs]+ex).buffer(-.2);shapely.prepare(ou);goal=shapely.intersects(ou,P);bad&=~goal;bad&=~inn
        D=np.full(P.shape,1e9);Q=[];pr={}
        ed_=inn&~(np.roll(inn,2,0)&np.roll(inn,-2,0)&np.roll(inn,2,1)&np.roll(inn,-2,1));D[inn]=0
        for u,v in zip(*np.nonzero(ed_)): Q.append((0,int(u),int(v)))
        if not Q: r=g.representative_point();u,v=int((r.y-y0)/c),int((r.x-x0)/c);D[u,v]=0;Q=[(0,u,v)]
        heapq.heapify(Q);e=None
        while Q:
            d0,u,v=heapq.heappop(Q)
            if d0>D[u,v]: continue
            if goal[u,v]: e=(u,v);break
            if d0>reach*1.7: break
            for du,dv in((0,1),(1,0),(0,-1),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
                a_,b_=u+du,v+dv
                if 0<=a_<ny and 0<=b_<nx and not bad[a_,b_]:
                    q=d0+c*math.hypot(du,dv)*cost[a_,b_]
                    if q<D[a_,b_]: D[a_,b_]=q;pr[a_,b_]=(u,v);heapq.heappush(Q,(q,a_,b_))
        if e: 
            p=[e]
            while p[-1] in pr: p.append(pr[p[-1]])
            L=LineString([(x0+v*c,y0+u*c) for u,v in p][::-1]) if len(p)>1 else None
            if L is None: break
            ob_=unary_union(ob) if ob else Polygon();shapely.prepare(ob_);free=g.union(ou);s=list(L.coords);o=[s[0]];k=0                   # straightened where nothing stands in between
            tz_=unary_union(tr) if tr else Polygon();shapely.prepare(tz_)
            while k<len(s)-1:
                q=len(s)-1
                while q>k+1:
                    h=LineString([s[k],s[q]])
                    if not ob_.intersects(h) or not ob_.intersects(h.difference(free)):
                        if not tz_.intersects(h) or tz_.intersects(L): break
                    q-=max(1,(q-k)//8)
                o.append(s[q]);k=q
            for _ in range(3): o=[o[0]]+[t for a1,b1 in zip(o,o[1:]) for t in((a1[0]*.8+b1[0]*.2,a1[1]*.8+b1[1]*.2),(a1[0]*.2+b1[0]*.8,a1[1]*.2+b1[1]*.8))]+[o[-1]]
            R=LineString(o)
            if R.length>30 and R.length>1.3*math.dist(o[0],o[-1]): R=None                 # a way that runs round a fence and back is no way
            break
    c0=g.representative_point()
    if R is not None and min(math.hypot(R.centroid.x-q[0],R.centroid.y-q[1]) for q in((10217,10147),(4168,11605),(14220,7550),(4197,11641)))<12: R=None      # would run across the boats and the drying places
    if R is None: fail.append((K[i]['k'],round(g.area),round(c0.x),round(c0.y)));continue
    b=R.buffer(w2/2,cap_style=1);bb=b.buffer(2).bounds;hard=unary_union([q for q in extra if q.intersects(b)]+[shapely.clip_by_rect(way[int(j)],*bb) for j in WT.query(b)]+[BL[int(j)]['g'] for j in BT5.query(b)]);inside=unary_union([K[j]['g'] for j in grp]).buffer(-.08);sh=b.difference(hard).difference(inside)
    sh=max(getattr(sh,'geoms',[sh]),key=lambda v:v.area);u8=unary_union([hard,sh]);u8=u8.buffer(1).buffer(-1).difference(hard).difference(inside).intersection(b.buffer(1.4));u8=u8.difference(unary_union([block[int(j)] for j in OT.query(b)] or [Polygon()])).buffer(-.35).buffer(.35)
    u8=[v for v in getattr(u8,'geoms',[u8]) if v.geom_type=='Polygon' and v.distance(sh)<.1]
    if u8: sh=max(u8,key=lambda v:v.intersection(sh).area)                    # rounded corners where the way meets the street
    sh=sh.buffer(.04).buffer(-.04);S['f'].append(sh);extra+=[sh,g];RD.append(dict(c='path',w=w2,l=R,n=None,br=[],tn=[],ov=[],oa=[],un=[]));done.append((K[i]['k'],round(R.length),round(R.centroid.x),round(R.centroid.y),w2))
    z=sh.buffer(1);PT[:]=[x for x in PT if not(z.contains(Point(x[1:3])) and x[0] not in('lamp','gaslamp','zeb'))]
print('no way in',len(todo),'ways made',len(done),sorted(d[1] for d in done));print('fail',fail);_js.dump([[d[2],d[3],5 if d[1]<30 else 3.5] for d in done],open('/tmp/x/w145.json','w'))
