# which streets may have bays at the kerb.  A car is 2.4 m wide (bus 2.6), a lane 3 m (3.5 with buses), a bay 2.6 m.
# two = bays on both sides, one = on one side and the centre line moves over, ow = one way (left side, both sides if 3.4 m stay free), none
import pickle,sys,json,math,collections
import numpy as np
from shapely import STRtree
from shapely.geometry import Point,LineString
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components,dijkstra
W=pickle.load(open(sys.argv[1],'rb'));K=pickle.load(open(sys.argv[2],'rb'))['pts'];N=json.load(open('/tmp/h/site/net.json'))
BL=[LineString(c) for l in N['lines'] if l['m'] in('bus','tram') for p in l['p'] for c in [[(p[i],p[i+1]) for i in range(0,len(p)-1,2)]] if len(c)>1];BT=STRtree(BL)
def busy(r):
    l=r['l'];n=0
    for f in(.2,.35,.5,.65,.8):
        q=l.interpolate(f,normalized=True);a,b=l.interpolate(max(0,l.length*f-3)),l.interpolate(l.length*f+3);d=np.array([b.x-a.x,b.y-a.y]);d/=np.hypot(*d) or 1
        for j in BT.query(q.buffer(r['w']/2+1),predicate='intersects'):
            s=BL[j].project(q);c,e=BL[j].interpolate(max(0,s-3)),BL[j].interpolate(s+3);v=np.array([e.x-c.x,e.y-c.y]);v/=np.hypot(*v) or 1
            if abs(v@d)>.8: n+=1;break
    return n>=2
R=[r for r in W['roads'] if r['c'] in('main','street','lane') and r['l'].length>24 and not r.get('tn') and r['w']>=5.9];T=STRtree([r['l'] for r in R])
BX=STRtree([Point(p[1:3]) for p in W['pts'] if p[0]=='busbox']);n=collections.Counter(int(T.nearest(Point(p[1:3]))) for p in K if p[0]=='kbay')
# the net of the car roads: a node wherever two of them meet
A=[r for r in W['roads'] if r['c'] in('main','street','lane','rural','hw') and r['l'].length>2];AL=[LineString([z[:2] for z in r['l'].coords]) for r in A];AT=STRtree(AL);cut=[{0.,l.length} for l in AL]
for i,l in enumerate(AL):
    for j in AT.query(l,predicate='dwithin',distance=3):
        j=int(j)
        if j==i: continue
        for k in(0,-1):
            q=Point(AL[j].coords[k])
            if l.distance(q)<3: cut[i].add(round(l.project(q),1))
        x=l.intersection(AL[j])
        for g in getattr(x,'geoms',[x]):
            if g.geom_type=='Point' and not g.is_empty and not any(u.distance(g)<3 for r_ in(A[i],A[j]) for u in list(r_.get('ov') or [])+list(r_.get('br') or []) if hasattr(u,'distance')): cut[i].add(round(l.project(g),1));cut[j].add(round(AL[j].project(g),1))
ND=[];E=[]
for i,l in enumerate(AL):
    s=sorted(cut[i]);s=[z for k,z in enumerate(s) if k==0 or z-s[k-1]>.5];q=[]
    for z in s: p=l.interpolate(z);q.append(len(ND));ND.append((p.x,p.y))
    E+=[(i,a,b,t-u) for a,b,u,t in zip(q,q[1:],s,s[1:])]
P=np.array(ND);from_=STRtree([Point(p) for p in ND]).query([Point(p) for p in ND],predicate='dwithin',distance=6.5)
_np=[[],[]]                                   # a ring whose two ends stop a few metres apart
for l in AL:
    if l.length>200 and math.dist(l.coords[0],l.coords[-1])<12: _q=STRtree([Point(p) for p in ND]).query([Point(l.coords[0]),Point(l.coords[-1])],predicate='dwithin',distance=.5);_np[0].append(int(_q[1][_q[0]==0][0]));_np[1].append(int(_q[1][_q[0]==1][0]))
from_=np.hstack([from_,np.array(_np,int)])
_,lab=connected_components(coo_matrix((np.ones(from_.shape[1]),from_),shape=(len(ND),)*2),directed=False);E=[(i,int(lab[a]),int(lab[b]),d) for i,a,b,d in E if lab[a]!=lab[b]];n_=lab.max()+1
ow={}
def graph():
    r,c,v=[],[],[]
    for i,a,b,d in E:
        o=ow.get(i,0)
        if o>=0: r.append(a);c.append(b);v.append(d)
        if o<=0: r.append(b);c.append(a);v.append(d)
    return coo_matrix((v,(r,c)),shape=(n_,n_)).tocsr()
base=connected_components(graph(),directed=True,connection='strong')[0];out=[];ix={id(r):i for i,r in enumerate(A)}
for k in sorted(range(len(R)),key=lambda k:-n[k]):
    r=R[k];w=r['w'];q=r['l'].interpolate(.5,normalized=True);b=busy(r) or len(BX.query(r['l'],predicate='dwithin',distance=w/2))>0;L=3.5 if b else 2.95
    m='two' if w-5.2>=2*L else 'one' if w-2.6>=2*L else 'none';want=n[k]>=7 and not b and (m=='none' or m=='one' and n[k]>30 and w-5.2>=3.4 and r['l'].length<800 and r['c']=='street');d=0
    if want:
        i=ix[id(r)]
        for d in(-1,1):
            ow[i]=d;g=graph()
            if connected_components(g,directed=True,connection='strong')[0]==base:
                e=[x for x in E if x[0]==i];D=dijkstra(g,indices=[(x[2] if d>0 else x[1]) for x in e]);far=max(D[t][(x[1] if d>0 else x[2])] for t,x in enumerate(e))
                if far<950: break
            ow.pop(i);d=0
        if d: m='ow2' if w-5.2>=3.4 else 'ow1';print('one way',r.get('n'),w,round(r['l'].length),'bays now',n[k],'dir',d,'longest way back',round(far))
        else: print('NOT one way',r.get('n'),w,round(r['l'].length),n[k],[round(q.x),round(q.y)])
    out.append(dict(x=round(q.x,1),y=round(q.y,1),m=m,d=d,b=int(b)))
    if n[k] and not d and m!='two': print('  ',m,r.get('n'),w,'bus' if b else '',n[k])
json.dump(out,open('/tmp/h/kerbplan.json','w'));print(collections.Counter(z['m'] for z in out))
