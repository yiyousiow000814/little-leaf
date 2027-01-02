# pieces of path surface that have no way in them and lead nowhere
import math,json,shapely
from shapely.geometry import Point,Polygon
from shapely.ops import unary_union
def _pp(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
_R=[r for r in RD if not r.get('gone') and r['l'].length>1];_T=shapely.STRtree([r['l'] for r in _R])
_G=[a['g'] for a in AR if a['k'] in('dvs','dvg','dvp','plaza','pkwalk','asphalt','deck','pier','platform','step','parking','seat','terrace','yard','court','court_d','sandlot','rest')]+list(S['w'])+[g for m in S['m'].values() for g in m]+[b['g'] for b in BL];_GT=shapely.STRtree(_G)
_P=[p for p in PT if p[0] in('bench','sign','lookout','table','statue','well','shrine','gazebo','lamp','picnic','telescope','board','bikerack','stairs')];_PT=shapely.STRtree([Point(p[1],p[2]) for p in _P])
z268=[[],[]]
for i,G in enumerate(S['f']):
    if G.area<4: continue
    rs=[_R[k] for k in _T.query(G,'dwithin',distance=.5)]
    if not rs:
        ds=len(_GT.query(G,'dwithin',distance=.8)) or len(_PT.query(G,'dwithin',distance=2.2)) or G.area>30
        z268[0 if not ds else 1].append([round(G.centroid.x,1),round(G.centroid.y,1),round(G.area,1),'no line'])
        if not ds: S['f'][i]=None
        continue
    U=unary_union([r['l'].buffer(r['w']/2+.75) for r in rs])
    for q in _pp(G.difference(U).buffer(-.45).buffer(.5),2.):
        q=q.buffer(.75).intersection(G);q=max(_pp(q),key=lambda v:v.area,default=None)
        if q is None: continue
        c=q.centroid;dp=max(U.distance(Point(v)) for v in q.exterior.coords);far=q.difference(U.buffer(max(.8,.6*dp)));goal=[_G[k] for k in _GT.query(far,'dwithin',distance=.7)]
        # corner between two ways (fillet): touches the body all along
        body=G.intersection(U);tb=q.boundary.intersection(U.buffer(.05)).length/q.length
        rec=[round(c.x,1),round(c.y,1),round(q.area,1),round(tb,2),len(goal),len(_PT.query(q,'dwithin',distance=2.2))]
        if tb>.45 or goal or rec[5]: z268[1].append(rec);continue
        b=q.buffer(.1);n=G.difference(b);ps=_pp(n,.3)
        if not ps or max(v.area for v in ps)<G.area-q.area-3: rec.append('splits');z268[1].append(rec);continue
        G=max(ps,key=lambda v:v.area);S['f'][i]=G;z268[0].append(rec)
S['f'][:]=[g for g in S['f'] if g is not None]
print('no line',len([1 for q in z268[0] if len(q)==4]),'stubs taken out',len(z268[0]),sorted(z268[0],key=lambda q:-q[2])[:30]);print('kept',len(z268[1]),sorted(z268[1],key=lambda q:-q[2])[:40]);json.dump(z268,open('/tmp/bt/z268.json','w'))

_all=unary_union
_S=S['f']+list(S['w'])+[g for m in S['m'].values() for g in m]+[a['g'] for a in AR if a['k'] in('dvs','dvg','dvp','plaza','pkwalk','asphalt','deck','pier','platform','step','parking','yard','court','court_d','sandlot','slab','terrace','rest','roundel','pave','jyard','island','sand','beach','snow','rock')]+[b['g'] for b in BL];_ST=shapely.STRtree(_S);un=[]
for r in _R:
    if r['c'] not in('path','alley','trail','ped') or r.get('tn') or r.get('un'): continue
    l=r['l'];N=int(l.length);ts=[a+.5 for a in range(N)]
    if not ts: continue
    ok=[not any(float(v[0])-1<t<float(v[1])+1 for k in('br','oa','ov','bt') for v in (r.get(k) or []) if isinstance(v,(list,tuple)) and len(v)>1 and isinstance(v[0],(int,float))) for t in ts]
    ps=shapely.line_interpolate_point(l,ts);hit=set(_ST.query(ps,'dwithin',distance=.15)[0].tolist());run=[]
    for q in range(N+1):
        if q<N and ok[q] and q not in hit: run.append(q);continue
        if len(run)>2: m=ps[run[len(run)//2]];un.append([round(m.x),round(m.y),len(run),r['c'],r.get('n')])
        run=[]
print('line without surface',len(un),sorted(un,key=lambda q:-q[2])[:60]);json.dump(un,open('/tmp/bt/z268u.json','w'))
