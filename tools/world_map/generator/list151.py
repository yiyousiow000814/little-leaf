# where a side street comes in from one side only, the through street has one zebra, not two side by side
import math
from shapely.geometry import Point,LineString
from shapely.strtree import STRtree
Z=[p for p in PT if p[0].startswith('zeb')];R=[r for r in RD if not r.get('gone') and r['c'] in('lane','main','street','rural','hw') and r['l'].length>3];T=STRtree([r['l'] for r in R])
def near(q): return min(T.query(q,predicate='dwithin',distance=7),key=lambda j:R[int(j)]['l'].distance(q),default=None)
G=[];used=set();P=STRtree([Point(p[1:3]) for p in Z])
for a,p in enumerate(Z):
    if a in used: continue
    g=[a];used.add(a)
    for b in P.query(Point(p[1:3]),predicate='dwithin',distance=9):
        b=int(b)
        if b in used: continue
        q=Z[b]
        if abs(math.sin(p[3]-q[3]))<.25:
            j=near(Point((p[1]+q[1])/2,(p[2]+q[2])/2))
            if j is None: continue
            l=R[int(j)]['l']
            if abs(l.project(Point(p[1:3]))-l.project(Point(q[1:3])))<2.5: g.append(b);used.add(b)
    G.append((sum(Z[k][1] for k in g)/len(g),sum(Z[k][2] for k in g)/len(g),g,p[3]))
ST=STRtree([Point(g[0],g[1]) for g in G]);pairs=[]
for a,g in enumerate(G):
    j=near(Point(g[0],g[1]))
    if j is None: continue
    l=R[int(j)]['l'];w=R[int(j)]['w']
    for b in ST.query(Point(g[0],g[1]),predicate='dwithin',distance=32):
        b=int(b)
        if b<=a: continue
        h=G[b];q=Point(h[0],h[1]);jb=near(q);d=math.dist(g[:2],h[:2])
        if abs(math.sin(g[3]-h[3]))>.35: continue
        if l.distance(q)>3 and (jb is None or R[int(jb)]['l'].distance(Point(g[0],g[1]))>3): continue
        L=l if l.distance(q)<=3 else R[int(jb)]['l'];c=LineString([g[:2],h[:2]]);ux,uy=(h[0]-g[0])/d,(h[1]-g[1])/d;sides=set()
        for t in T.query(c,predicate='dwithin',distance=w/2+3):
            r=R[int(t)]
            if r['l'].equals(L): continue
            x=r['l'].intersection(c.buffer(w/2+7,cap_style=2))
            for m in getattr(x,'geoms',[x]):
                if m.is_empty: continue
                for e in m.coords[0],m.coords[-1]:
                    v=ux*(e[1]-g[1])-uy*(e[0]-g[0])
                    if abs(v)>w/2+2: sides.add(1 if v>0 else -1)
        if len(sides)<2: pairs.append((d,a,b))
BX=STRtree([Point(p[1:3]) for p in PT if p[0]=='busbox']);WY=STRtree(S['f']);off=set();out=[]
def worth(g):
    q=Point(g[0],g[1]);b=[BX.geometries[int(i)].distance(q) for i in BX.query(q,predicate='dwithin',distance=60)];s=0
    if b: s+=60-min(b)                                        # the one by the bus stop stays
    if len(WY.query(q,predicate='dwithin',distance=9)): s+=25  # and the one where a path arrives
    o=[Point(h[0],h[1]).distance(q) for i,h in enumerate(G) if i not in off and h is not g and abs(h[0]-g[0])<70 and abs(h[1]-g[1])<70 and math.dist(h[:2],g[:2])>30]
    return s+min(o+[70])/4
for d,a,b in sorted(pairs):
    if a in off or b in off: continue
    k=a if worth(G[a])<worth(G[b]) else b;off.add(k);out.append((round(G[k][0]),round(G[k][1]),8))
gone={id(Z[i]) for k in off for i in G[k][2]};OP=STRtree([Point(G[k][0],G[k][1]) for k in off]);KG=[g for i,g in enumerate(G) if i not in off];KT=STRtree([Point(g[0],g[1]) for g in KG])
def drop(p):
    if id(p) in gone: return True
    if p[0] in('refuge','tactile','xing','dropk'):
        q=Point(p[1:3]);r={'refuge':2.5,'xing':3}.get(p[0],9.5)
        i=OP.query(q,predicate='dwithin',distance=r)
        if not len(i) or p[0]=='dropk': return False
        do=min(OP.geometries[int(x)].distance(q) for x in i);j=KT.query(q,predicate='dwithin',distance=do)
        return not len(j)
    return False
n=len(PT);PT[:]=[p for p in PT if not drop(p)];print('zebras',len(G),'pairs',len(pairs),'taken out',len(off),'points',n-len(PT));__import__('json').dump(out,open('/tmp/x/z151.json','w'))
# a splinter of a path under the boardwalk
q=Point(8295,7775);S['f'][:]=[g for g in S['f'] if not(g.area<12 and g.distance(q)<3)]
