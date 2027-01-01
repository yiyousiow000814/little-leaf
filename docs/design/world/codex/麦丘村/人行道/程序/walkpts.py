import sys;sys.path.insert(0,'/tmp/pv');sys.argv=['x']
from base import *
import topo,pickle;topo.setup(P.rsplit('/',2)[0]);D=pickle.load(open('/tmp/pv/all.pkl','rb'))
r=lambda p:[float(p[0]),float(topo.road(*p))+.35,float(p[1])]
W={}
for i,L in enumerate(D['K']):
    if L.length<40:continue
    q=L.parallel_offset(1.05,'left' if D['SG'][i]>0 else 'right') if False else None
    S=np.arange(3,L.length-3,2.5);p=shapely.get_coordinates(shapely.line_interpolate_point(L,S));a=shapely.get_coordinates(shapely.line_interpolate_point(L,S-.2));b=shapely.get_coordinates(shapely.line_interpolate_point(L,S+.2));t=b-a;t/=np.hypot(*t.T)[:,None];n=np.c_[-t[:,1],t[:,0]]*D['SG'][i];x=p+n*1.0;ok=shapely.contains_xy(D['WK'],*x.T);W['沿街_%d'%i]=[r(q) for q in x[ok]]
k=0
for g,w in D['DK']:
    m=np.array(g.interpolate(.5,normalized=True).coords[0]);a,b=[np.array(g.interpolate(t,normalized=True).coords[0]) for t in(.45,.55)];t=(b-a)/np.hypot(*(b-a));n=np.array((-t[1],t[0]));n*=1 if D['WK'].contains(Point(m+n*.1)) else -1
    W['降口_%d'%k]=[r(m-n*1.5),r(m+n*.4),r(m+n*1.6)];k+=1
json.dump(W,open('/tmp/pv/walk.json','w'));print(len(W))
