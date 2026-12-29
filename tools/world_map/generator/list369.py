# three car workshops, ring streets of 云端城市 close, floor 2021
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys369.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
import math
from shapely.geometry import LineString
from shapely.ops import substring
sys.path.insert(0,'/tmp/h');import shop369
_n=Counter()
def _shop(name,kind,col,use,car,poi):
    U,V,f,z=shop369.S[name];Y=shop369.yard(f);an=math.atan2(V[1],V[0]);g=Polygon([f(-17,1.5),f(-5,1.5),f(-5,19.5),f(-17,19.5)])
    assert not any(b['g'].distance(Y)<4 for b in BL),name
    W['pts'][:]=[p for p in W['pts'] if not Y.buffer(1).contains(Point(p[1],p[2]))]
    BL.append(dict(parts=[(*f(-11,10.5),18,12,an,'gable',col)],k=kind,n=name,a=None,h=1,g=g,public=1,use=use,door=f(-5,8),dr=(math.atan2(U[1],U[0]),5),town=None,eave=4.6,tall=8.4))
    W['areas'].append(dict(k='court_d',g=Y,a=math.atan2(U[1],U[0])))
    W['lines'].append(dict(k='fence',l=LineString([f(3.6,.7),f(15.9,.7),f(15.9,20.4),f(-17.4,20.4),f(-17.4,.7),f(-3.1,.7)])))
    for u in(5.4,8.6,11.8):
        W['pts']+=[('bayg',*f(u,16.4),round(an+math.pi/2,3),1),(car,*f(u,16.6),an+math.pi,1)]
    W['pts']+=[('dropk',*f(.25,.1),an,1.3),('lamp',*f(4.6,1.6),0,.85),('cartons',*f(-3.6,18.6),an,1)]
    W['pois'].append(dict(i='car',n=name,x=f(-11,10.5)[0],y=f(-11,10.5)[1],d=poi,lv=1,set=1));print(name,len(BL)-1,'gate',f(.25,0),'yard',[round(v,1) for v in Y.centroid.coords[0]]);_n['workshop']+=1
_shop('炉边车坊','chalet','#e6edf1','山地矮人造车的地方，一天只做一辆','car_r','矮人自己打的车，座位矮，踏板高。炉子一开，门口那一段路的雪先化。')
_shop('坡羊车坊','cabin','#506e81','坡羊牌汽车从这里出来，一天只做两辆','car_g','每一辆车出门以前，都要先把后面的坡爬一遍。')
for _q in W['pois']:
    if _q.get('n')=='沙舟车棚': _q['n']='沙舟车坊';_n['renamed']+=1
for _b in BL:
    if _b.get('n')=='沙舟车棚': _b['n']='沙舟车坊';_b['use']='两座土房做车，做好的停在门口的布棚下面卖';_n['renamed']+=1
for _l in W['labels']:
    if _l.get('t')=='沙舟车棚': _l['t']='沙舟车坊'
_p=[p for p in W['pts'] if p[0]=='car_v' and math.dist(p[1:3],(2167.86,6286.71))<.3];assert len(_p)==1;W['pts'][W['pts'].index(_p[0])]=('car_v',2167.55,6287.02)+tuple(_p[0][3:])
print('w369',dict(_n))
print('369',dict(_n))
