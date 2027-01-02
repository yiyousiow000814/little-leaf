# the named waterfall gets its fall and a rounder pool; no fall between the water houses at the outlet of the lake
from shapely.geometry import Point
import numpy as np
HF_=np.load('/tmp/h/hf.npy')
def h_(x,y): return float(HF_[min(HF_.shape[0]-1,max(0,int(y/6))),min(HF_.shape[1]-1,max(0,int(x/6)))])
n=len(PT);PT[:]=[p for p in PT if not(p[0]=='fall' and abs(p[1]-5816)<25 and abs(p[2]-5537)<25)];print('fall by the water houses',n-len(PT))
c=Point(6273,4188).buffer(38)
for a in AR:
    if a['k']=='water' and a.get('brook') and a['g'].distance(Point(6273,4186))<5:
        o=a['g'];l=o.intersection(c);s=l.buffer(6).buffer(-6).intersection(Point(6273,4188).buffer(30));a['g']=o.union(s).buffer(0);print('pool rounded',round(a['g'].area-o.area,1),a['g'].geom_type)
print([p for p in PT if p[0]=='fall' and p[4]>1])
# the cold store at the north cape gets a drive for its lorries
from shapely.geometry import LineString
from shapely.ops import unary_union
hw=min((r for r in RD if r.get('n')=='雪口公路'),key=lambda r:r['l'].distance(Point(5108,1495)));y=next(a for a in AR if a['k']=='yard' and a['g'].contains(Point(5150,1560)))
L=LineString([(5107,1493.6),(5118,1500.5),(5130,1508.5),(5142,1518),(5154,1526)]);R_=hw['l'].buffer(hw['w']/2+.1)
D=L.buffer(3.6,cap_style=2);z=D.union(R_.intersection(Point(5108,1495).buffer(24))).buffer(6).buffer(-6).difference(R_)
z=max(getattr(z,'geoms',[z]),key=lambda u:u.area)
y['g']=y['g'].union(z.buffer(.05)).buffer(3.5).buffer(-3.5).difference(R_).buffer(0);y['g']=max(getattr(y['g'],'geoms',[y['g']]),key=lambda u:u.area)
n=len(PT);Z=z.buffer(1.8);PT[:]=[p for p in PT if not(Z.contains(Point(p[1:3])))]
print('drive to the cold store',round(z.area),n-len(PT),[(a['k'],round(a['g'].intersection(z).area)) for a in AR if a is not y and a['g'].area<2e4 and a['g'].intersects(z)])
# thin leftovers of old brook beds beside the brooks as they run now
from shapely.strtree import STRtree
BL_=[l['l'] for l in LN if l['k'] in('brook','stream','rill','ditch','swale')]+[LineString([q[:2] for q in c]) for c in W['rivers']];BT_=STRtree(BL_);n=0;CUT=[]
for a in AR:
    if a['k']!='water' or not a.get('brook'): continue
    g=a['g'];o=g.buffer(-.55).buffer(.62);rest=g.difference(o);cut=[]
    for u in getattr(rest,'geoms',[rest]):
        if u.geom_type!='Polygon' or u.area<.4 or max(u.bounds[2]-u.bounds[0],u.bounds[3]-u.bounds[1])<4: continue
        i=BT_.query_nearest(u.representative_point())[0]
        if BL_[int(i)].distance(u.representative_point())<1: continue
        cc=[q for q in getattr(o,'geoms',[o]) if q.distance(u)<.05];up=False
        if len(cc)==1:                                       # a rill that would have to run uphill
            P_=[Point(q) for q in u.exterior.coords];t_=max(P_,key=lambda q:q.distance(cc[0]));m_=min(P_,key=lambda q:q.distance(cc[0]));up=h_(t_.x,t_.y)-h_(m_.x,m_.y)<-1.
        if not up and u.difference(o.buffer(8)).area>u.area*.2: continue      # a rill that comes in from the hill stays
        m=u.buffer(.05);k=sum(1 for q in getattr(o,'geoms',[o]) if q.intersects(m) and q.area>3)
        if k<2: cut.append(u);print('sliver',[round(v) for v in u.representative_point().coords[0]],round(u.area,1))
    if cut:
        n+=len(cut);CUT+=cut;x=g.difference(unary_union([u.buffer(.03) for u in cut]));a['g']=unary_union([u for u in getattr(x,'geoms',[x]) if u.geom_type=='Polygon' and u.area>1.5])
print('slivers of old beds gone',n)
if CUT:
    CT=STRtree(CUT);m=len(PT);PT[:]=[p for p in PT if p[0] not in('stone','rock','rocks') or not len(CT.query(Point(p[1:3]),predicate='dwithin',distance=1.3))];print('stones of them',m-len(PT))
# brooks that stop just short of the water they run into, and the last thorn of the old bed
from shapely.ops import nearest_points
WA=[]
for a in AR:
    if a['k']=='water' and a['g'].geom_type in('Polygon','MultiPolygon'):
        for u in getattr(a['g'],'geoms',[a['g']]): WA.append((a,u))
WT=STRtree([u for _,u in WA]);n=0
for i,(a,u) in enumerate(WA):
    if not a.get('brook') or u.area>9e4: continue
    for j in WT.query(u,predicate='dwithin',distance=1.6):
        j=int(j)
        if j==i or WA[j][1].distance(u)<.02 or (WA[j][0].get('brook') and j<i): continue
        p,q=nearest_points(u,WA[j][1]);k=1.6/max(.05,p.distance(q));t=(q.x+(q.x-p.x)*k,q.y+(q.y-p.y)*k);s=(p.x-(q.x-p.x)*k,p.y-(q.y-p.y)*k)
        if any(b['g'].distance(p)<1 for b in BL if abs(b['g'].bounds[0]-p.x)<60 and abs(b['g'].bounds[1]-p.y)<60): continue
        w=min(1.5,max(.4,min(u.intersection(p.buffer(3)).area,WA[j][1].intersection(q.buffer(3)).area)/6));br=LineString([s,p,q,t]).buffer(w);a['g']=a['g'].union(br).buffer(.4).buffer(-.4).buffer(0) if a['g'].area<200 else a['g'].union(br);n+=1;print('joined',[round(p.x),round(p.y)],round(p.distance(q),2),round(w,2),round(u.area),round(WA[j][1].area),WA[j][0]['k'])
print('brooks joined',n)
c=Point(14307,2643).buffer(6)
for a in AR:
    if a['k']=='water' and a.get('brook') and a['g'].intersects(c):
        g=a['g'];z=g.intersection(c.buffer(8));d=g.intersection(Point(14309.9,2644.8).buffer(2.1)).difference(z.buffer(-1.15).buffer(1.2));print('thorn',round(d.area,2));a['g']=g.difference(d.buffer(.02))
