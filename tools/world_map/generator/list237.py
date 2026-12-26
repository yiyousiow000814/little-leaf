# things in yards and gardens no longer lie on top of each other
import collections,random
from shapely import affinity
_SZ=json.load(open('/tmp/h/sz.json'));RND={'flowerbed','blooms','table','hive','pottedtree','barrel','tray','bin','crate','roundbed','menhir','umbrella','tableset','well','fountain','basket'}
SKIP=('greens','greens'),('logs','logs'),('logs2','logs2'),('trash1','trash1'),('fishbox','fishbox'),('husk','husk'),('hay','hay'),('cloth','cloth'),('queue','queue'),('boom','booth'),('table','umbrella'),('tableset','umbrella'),('plank','sluice'),('redrock','redrock'),('flag','flag'),('bookleaf','ladder'),('palletrow','palletrow'),('buoy','sailer'),('trash1','trash2'),('trash1','trash3'),('trash2','trash2'),('trash2','trash3'),('trash3','trash3'),('fw_b','gantry')
OVER=('awning','stscrane','gantry','portcrane','crane','towercrane','skytower','greattree','windmill','can','tent','stall','hoist','cloth','cont_','fw_','landstage','rtable','ferris','archway','torii')
DROP=['barrow','basket','ladder','crate','crates','bin','bike','hive','pottedtree','planter','barrel','pot','tray','blooms','tableset','table','bench','board','greens','flowerbed','rack','cart','hay','tiller']
KIND=set(DROP)|{'menhir','stele','bikerack','rack2','logs','logs2','linen','fountain','statue','psign','well','trough','woodpile','boat','bollard','coop','swing','slide','seesaw','climb','compost','mushlog','sacks','saltsack','handcart','horse'}
def shp(t,s=1):
    w,h=(float(v) for v in _SZ[t[0]][:2]);w*=t[4]*s*.94;h*=t[4]*s*.94
    g=Point(0,0).buffer(.5,8) if t[0] in RND else box(-.5,-.5,.5,.5)
    return affinity.translate(affinity.rotate(affinity.scale(g,w,h,origin=(0,0)),t[3],origin=(0,0),use_radians=True),t[1],t[2])
def pairs():
    ix=[i for i,t in enumerate(PT) if t[0] in KIND and not(t[0]=='blooms' and t[4]<.7)];G=[shp(PT[i]) for i in ix];I=STRtree(G).query(G,predicate='intersects');o=[]
    for a,b in zip(*I):
        if a<b and tuple(sorted((PT[ix[a]][0],PT[ix[b]][0]))) not in SKIP:
            r=G[a].intersection(G[b]).area/min(G[a].area,G[b].area)
            if r>.05: o.append((r,ix[a],ix[b]))
    return sorted(o,reverse=True)
o=pairs();c0=collections.Counter(tuple(sorted((PT[a][0],PT[b][0]))) for r,a,b in o);print(len(o),c0.most_common(14));gone=set();sm=set()
for r,a,b in o:
    if a in gone or b in gone: continue
    A,B_=PT[a],PT[b]
    if A[0]==B_[0]=='flowerbed' and r<.45: sm|={a,b};continue
    ka,kb=(DROP.index(t[0]) if t[0] in DROP else 99 for t in(A,B_))
    if ka==kb==99: continue
    if r<.2 and A[0] in('flowerbed','blooms') and B_[0] in('flowerbed','blooms'): sm|={a,b};continue
    gone.add(a if ka<=kb else b)
for i in sm: t=PT[i];PT[i]=t[:4]+(round(t[4]*.84,3),)+tuple(t[5:])
PT[:]=[t for i,t in enumerate(PT) if i not in gone];g1=set()
for r,a,b in pairs():
    if a in g1 or b in g1 or r<.1: continue
    if (PT[a][0] in DROP or PT[b][0] in DROP): g1.add(b if PT[b][0] in DROP else a)
json.dump([[round(PT[i][1],1),round(PT[i][2],1),18] for i in list(g1)[:40]],open('/tmp/bt/z237b.json','w'))
PT[:]=[t for i,t in enumerate(PT) if i not in g1]
print('smaller',len(sm),'out',len(gone),'+',len(g1),'left',len(pairs()))

# on the small islands of turning circles the crown leaves the island and its flowers in sight
from scipy.spatial import cKDTree as _K
_b=[(t[1],t[2]) for t in PT if t[0]=='blooms' and t[4]<.7];_t=_K(_b);n=0
for i,t in enumerate(PT):
    if t[0] in('round','palm','pine','redmaple','sakura','ginkgo','birch') and t[4]>.45 and len(_t.query_ball_point(t[1:3],.95))>=4: PT[i]=t[:4]+(.3,)+tuple(t[5:]);n+=1
print('crowns on islands',n)
