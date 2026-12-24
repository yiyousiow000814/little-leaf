# junction audit on world.pkl: where road ends meet, and how
import pickle,math,json,sys,collections,random
from shapely.geometry import *
from shapely.strtree import STRtree
W=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else '/tmp/h_prev/world.pkl','rb'))
R=[r for r in W['roads'] if r['c']!='ghost'];T=STRtree([r['l'] for r in R]);C=collections.Counter();ex=collections.defaultdict(list)
CAR={'hw','ramp','main','street','rural','lane'}
A=[a for a in W['areas'] if a['k'] in('plaza','parking','asphalt','court','yard','quay','plaza_d','court_d','gravelc','pier','platform','deck','snowlot','schoolyard')];TA=STRtree([a['g'] for a in A])
B=W['blds'];TB=STRtree([b['g'] for b in B])
for i,r in enumerate(R):
    if r['c'] not in CAR: continue
    for e in(0,-1):
        p=Point(r['l'].coords[e]);q=r['l'].interpolate(6 if e==0 else r['l'].length-6);best=None
        for j in T.query(p.buffer(25)):
            if j==i or R[j]['c'] in('trail','path','track','steps'): continue
            d=R[j]['l'].distance(p)
            if best is None or d<best[0]: best=(d,j)
        k=r['c']
        if best and best[0]<.6:
            o=R[best[1]];s=o['l'].project(p);endend=min(s,o['l'].length-s)<1.
            a,b=o['l'].interpolate(max(0,s-4)),o['l'].interpolate(min(o['l'].length,s+4));t=math.atan2(b.y-a.y,b.x-a.x);u=math.atan2(q.y-p.y,q.x-p.x);g=abs(math.degrees(math.asin(min(1,abs(math.sin(t-u))))))
            c='end-end' if endend else 'T'
            if c=='T' and g<35: c='T sharp <35'
            if c=='end-end' and abs(o['w']-r['w'])>1.5: c='end-end width jump'
        elif best and best[0]<R[best[1]]['w']/2+r['w']/2+1: c='near but not joined'
        elif best and best[0]<25: c='gap <25 m'
        else:
            c='open end'
        if c in('open end','gap <25 m'):
            if any(A[n]['g'].distance(p)<3 for n in TA.query(p.buffer(3))): c='ends in yard'
            elif any(B[n]['g'].distance(p)<9 for n in TB.query(p.buffer(9))): c='ends at house' if c=='open end' else c+' at house'
        C[(c)]+=1;ex[c].append((round(p.x),round(p.y),k,r.get('n')))
for k,v in C.most_common(): print(k,v,collections.Counter(x[2] for x in ex[k]).most_common(6))
json.dump(ex,open('/tmp/jn.json','w'))
random.seed(4)
for k in ex: print(k,random.sample(ex[k],min(6,len(ex[k]))))
