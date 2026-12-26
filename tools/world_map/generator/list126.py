# the waterfalls that were lost when the brooks were widened come back, on the brooks as they run now
import pickle,math,numpy as np
from shapely.geometry import Point,LineString
HF_=np.load('/tmp/h/hf.npy')
def h_(x,y): return float(HF_[min(HF_.shape[0]-1,max(0,int(y/6))),min(HF_.shape[1]-1,max(0,int(x/6)))])
OLD=pickle.load(open('/tmp/bt/falls_live.pkl','rb'))
BR=[l['l'] for l in LN if l['k'] in('brook','stream')]+[LineString([q[:2] for q in c]) for c in W['rivers']]
have=[p for p in PT if p[0]=='fall'];n=0;far=[]
for p in OLD:
    if any(math.dist(p[1:3],q[1:3])<30 for q in have): continue
    P=Point(p[1:3]);l=min(BR,key=lambda u:u.distance(P));s=l.project(P)
    if l.distance(P)>12: far.append(p[1:3]);continue
    a,b=l.interpolate(max(0,s-6)),l.interpolate(min(l.length,s+6));u,v=l.interpolate(max(0,s-15)),l.interpolate(min(l.length,s+15))
    if h_(u.x,u.y)<h_(v.x,v.y): a,b=b,a
    q=l.interpolate(s);t=('fall',q.x,q.y,math.atan2(b.y-a.y,b.x-a.x),p[4]);PT.append(t);have.append(t);n+=1
print('waterfalls back',n,'no brook',far)
# a leftover dot of a field track and ways of no length
g=[r for i,r in enumerate(RD) if r['c'] in('path','trail','track') and (r['l'].length<1.2 and not r.get('gone') or (r['l'].length<6 and r['l'].distance(Point(6167,8972))<3))]
for r in g:                                              # they keep their place in the list, the steps count by number
    r['l']=LineString([(1,1),(2,1)]);r['gone']=1
    for q in('br','tn','bt','bh','ov','oa','un','st'):
        if r.get(q): r[q]=[]
print('ways of no length gone',len(g))
