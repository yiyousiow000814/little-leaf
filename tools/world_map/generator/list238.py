# where the paving of a road changes there is a row of flush stones exactly on the change; short odd pieces take the paving next to them
import shapely, math
def _seams():
    K=[(k,i) for k in S['m'] for i in range(len(S['m'][k]))];G=[S['m'][k][i] for k,i in K];T=STRtree(G);B=[g.buffer(.12) for g in G];L=[g for q in('mo','bo') for g in S[q]];LT=STRtree(L);o=[]
    for a,b in zip(*T.query(B,predicate='intersects')):
        a,b=int(a),int(b)
        if a>=b or K[a][0]==K[b][0]: continue
        s=B[a].intersection(G[b].boundary);s=shapely.line_merge(s) if s.geom_type=='MultiLineString' else s
        for q in getattr(s,'geoms',[s]):
            if q.geom_type=='LineString' and q.length>=2.5: o.append((K[a],K[b],G[a],G[b],q,any(L[int(i)].intersection(q.buffer(.7)).length>.5*q.length for i in LT.query(q.buffer(.6),predicate='intersects'))))
    return o
# 1 small pieces
for rnd in range(3):
    mv={}
    for A,B,ga,gb,q,ok in _seams():
        if ok: continue
        (sk,sg),(bk,bg)=((A,ga),(B,gb)) if ga.area<gb.area else ((B,gb),(A,ga))
        if sg.area<(420 if q.length<1.25*math.dist(q.coords[0][:2],q.coords[-1][:2]) else 1600) and q.length>.05*sg.length and sk not in mv and bk not in mv: mv[sk]=bk[0]
    ad=[(b,S['m'][k][i]) for (k,i),b in mv.items()]
    for (k,i) in mv: S['m'][k][i]=None
    for k in S['m']: S['m'][k]=[g for g in S['m'][k] if g is not None]
    for b,g in ad: S['m'][b].append(g)
    print('pieces',len(mv))
    if not mv: break
# 2 a row of stones on the change; the old row a few metres off goes
ZB=[Point(t[1],t[2]) for t in PT if t[0].startswith('zeb')];ZT=STRtree(ZB);new=[];dr=set();pl=[]
bl=S['bo'];BTr=STRtree(bl)
for A,B,ga,gb,q,ok in _seams():
    if ok: continue
    m=q.interpolate(.5,normalized=True);c=LineString([q.coords[0],q.coords[-1]])
    if any(ZB[int(j)].distance(q)<2.3 for j in ZT.query(q.buffer(3))): continue
    ln=q.simplify(.15) if q.length<1.25*max(c.length,.1) else c
    if ln.length<2.5 or ln.length>40: continue
    for j in BTr.query(q.buffer(7),predicate='intersects'):
        j=int(j);h=bl[j]
        if h.geom_type=='LineString' and .7*ln.length<h.length<1.5*ln.length and h.distance(ln)<6.5 and h.hausdorff_distance(ln)<8: dr.add(j)
    new.append(ln);pl.append([round(m.x,1),round(m.y,1),11])
S['bo']=[g for j,g in enumerate(bl) if j not in dr]+new
print('rows',len(new),'old rows out',len(dr),'left',sum(not s[5] for s in _seams()));json.dump(pl,open('/tmp/bt/z238.json','w'))
