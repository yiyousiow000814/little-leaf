# every region of the world with its boundary, what belongs to it, and an empty field for how it is unlocked. Runs after gamedata.py
import json,math,collections,numpy as np,pickle,shapely
from shapely.geometry import Polygon,Point,box,mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
O='/tmp/h/gamedata/';J=json.load(open('/tmp/h/site/world.json'));W=pickle.load(open('/tmp/h/world.pkl','rb'));LAND=pickle.load(open('/tmp/h/coastN.pkl','rb'))
A={l['t']:(l['x'],l['y'],l.get('r') or 640) for l in J['labels'] if l['c'] in('place','town')};HAM={l['t']:(l['x'],l['y']) for l in J['labels'] if l['c']=='ham'}
LP=[p for p in getattr(LAND,'geoms',[LAND]) if p.area>400];LT=STRtree(LP)
def isle(x,y): i=int(LT.nearest(Point(x,y)));return i
IS={n:isle(x,y) for n,(x,y,r) in A.items()};par={}
for h,(x,y) in HAM.items():
    c=[n for n in A if IS[n]==isle(x,y)] or list(A);par[h]=min(c,key=lambda n:math.dist((x,y),A[n][:2])-A[n][2])
G=40;V=(12050,1850);cells=collections.defaultdict(list);S=[(x,y,r,n) for n,(x,y,r) in A.items()]+[(x,y,260,par[h]) for h,(x,y) in HAM.items()]
for i,p in enumerate(LP):
    x0,y0,x1,y1=p.bounds;own=[s for s in S if IS[s[3]]==i] or S
    if p.area<60000: c=p.representative_point();n=min(own,key=lambda s:math.dist((c.x,c.y),s[:2])-s[2])[3];cells[n].append(p);continue
    X,Y=np.meshgrid(np.arange(math.floor(x0/G),math.ceil(x1/G))*G+G/2,np.arange(math.floor(y0/G),math.ceil(y1/G))*G+G/2);D=np.stack([np.hypot(X-s[0],Y-s[1])-s[2] for s in own]);K=D.argmin(0);pp=shapely.prepared.prep(p) if hasattr(shapely,'prepared') else None
    for n in {s[3] for s in own}:
        m=np.isin(K,[j for j,s in enumerate(own) if s[3]==n]);q=shapely.union_all(shapely.box(X[m]-G/2-.01,Y[m]-G/2-.01,X[m]+G/2+.01,Y[m]+G/2+.01)).simplify(G*.9);cells[n].append(q.intersection(p))
val=shapely.affinity.scale(Point(V).buffer(1,48),640,520) if hasattr(shapely,'affinity') else __import__('shapely.affinity',fromlist=['a']).scale(Point(V).buffer(1,48),640,520)
R={n:unary_union(c).difference(val).buffer(0) for n,c in cells.items()};R['忘归谷']=val
# no overlaps, no holes between neighbours
seen=None
for n in R: R[n]=R[n] if seen is None else R[n].difference(seen);seen=R[n] if seen is None else seen.union(R[n])
N=list(R);T=STRtree([R[n] for n in N]);of=lambda x,y:N[int(T.nearest(Point(x,y)))]
rep=lambda n:n.replace('欧洲旧城区','旧城区');out={n:dict(地区=rep(n),解锁=None,隐藏=n=='忘归谷',解锁前看到='只看得到一直在刮的风雪' if n=='忘归谷' else '还没决定',面积平方公里=round(R[n].area/1e6,2),村子=[h for h,p in par.items() if p==n],地点=[],店和公共建筑=[],路名=[],人物=[],边界=[]) for n in N}
for n in N: out[n]['边界']=[[[round(x),round(y)] for x,y in g.simplify(6).exterior.coords] for g in sorted(getattr(R[n],'geoms',[R[n]]),key=lambda g:-g.area) if g.geom_type=='Polygon' and g.area>150]
for p in W['pois']: out[of(p['x'],p['y'])]['地点'].append(p['n'])
for b in W['blds']:
    if b.get('n'): c=b['g'].centroid;out[of(c.x,c.y)]['店和公共建筑'].append(b['n'])
rn=collections.defaultdict(collections.Counter)
for r in W['roads']:
    if r.get('n') and r['l'].length>1:
        for i in range(max(1,int(r['l'].length//200))+1): q=r['l'].interpolate(min(1,i*200/r['l'].length),normalized=True);rn[r['n']][of(q.x,q.y)]+=1
for r,c in rn.items():
    for n in c: out[n]['路名'].append(r)
H=json.load(open('/mnt/project-files/story/人物草稿/homes.json'));valley=[l.split('|')[0] for l in open('/mnt/project-files/story/人物草稿/忘归谷/叶骨族50人.txt') if '|' in l];away={'垂露':'小叶镇','晚灯':'雪山村庄','望秋':'云端城市'}
PP=json.load(open('/mnt/project-files/story/人物草稿/people310.json'));RV={rep(n):n for n in N};lost=[]
for q in PP:
    k,t=q['n'],q.get('town') or '';n=('忘归谷' if k not in away else away[k]) if k in valley else RV.get(t) or par.get(t) or next((v for u,v in list(RV.items())+list(par.items()) if u in t or t and t in u),None) or (of(H[k]['x'],H[k]['y']) if k in H else None)
    if n is None: lost.append((k,t));continue
    out[n]['人物'].append(k)
import re
out['忘归谷']['地点']+=re.findall(r"\{ n: '([^']+)'",open('/tmp/h/site/valley.js').read())
print('people without a region',lost[:9])
for o in out.values():
    for k in('地点','店和公共建筑','路名','人物'): o[k]=sorted(set(o[k]))
json.dump(dict(说明='每个地区一条边界，加上属于它的地点、店、路和人物。玩家解锁以后才看得到这个地区里的东西。「解锁」现在是空的，等决定怎么解锁再填。地图本身什么都不藏，这里只是做标记。单位是米，y 往南增加。',四处走的人物=[k for k,_ in lost],地区=list(out.values())),open(O+'地区和解锁.json','w'),ensure_ascii=False,separators=(',',':'))
al=[k for o in out.values() for k in o['人物']];print('regions',len(out),'people',len(al),'twice',[k for k,c in collections.Counter(al).items() if c>1][:5],'land covered',round(seen.intersection(LAND).area/LAND.area,4));print([(o['地区'],o['面积平方公里'],len(o['地点']),len(o['店和公共建筑']),len(o['路名']),len(o['人物'])) for o in out.values()])
