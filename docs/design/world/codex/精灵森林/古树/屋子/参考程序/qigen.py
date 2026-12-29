# 气根.json（地图坐标），再走一遍：0.58 米宽的身体从每个桥头走到门，气根算进去
import json,math
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
S=json.load(open('spec.json'));o=[];bad=[]
for s in S.values():
    T=s['外观'].get('托',{})
    if s['凹处']!='枝下面':continue
    P=s['位置'];w=lambda q:[round(P['门面正中'][k]+P['往右'][k]*q[0]+P['往屋里'][k]*q[1],2) for k in(0,1)]+[round(P['一楼地板海拔']+q[2],2)]
    o.append(dict(编号=s['古树上'],气根=[dict(号=t['号'],顶=w(t['上']),底=w(t['下']),上头半径=t['上头粗'],下头半径=t['粗'],几股=t['几股'],长在=t['长在']) for t in T['气根']]))
    G=s['外观']['门前'];b=Polygon(s['外观']['屋身'][0]['边']);D=Polygon(G['边']).buffer(.05).difference(b);dm=next(d for d in s['里面'][0]['门'] if d['种']=='大门')['中']
    ob=[Point(t['下'][:2]).buffer(t['粗']*1.05) for t in T['气根']]
    for m in G['摆']:
        e=math.radians(m['朝'])+math.pi/2;W,H=m['宽']/2,m['深']/2;ob.append(Polygon([(m['心'][0]+math.cos(e)*W*i-math.sin(e)*H*j,m['心'][1]+math.sin(e)*W*i+math.cos(e)*H*j) for i,j in((1,1),(-1,1),(-1,-1),(1,-1))]))
    A=unary_union([D,LineString([dm,(dm[0],dm[1]-.4)]).buffer(.5)]).difference(unary_union(ob)).buffer(-.29)
    for e in [G['门前的点']]+[q[:2] for q in G.get('桥头',[])]:
        if not any(q.distance(Point(dm[0],dm[1]-.45))<.15 and q.distance(Point(e))<.95 for q in getattr(A,'geoms',[A])):bad.append((s['古树上'],e))
json.dump(dict(说明='地图坐标，单位米。顶=大枝 0.94 半径处的底面。股在最上面 3 到 5 米分开，各自长进大枝，离中心 0.35 到 1.5 米',屋=o),open('/mnt/project-files/story/店铺设计/房子里外设计/精灵森林/古树上/气根.json','w'),ensure_ascii=False,indent=0);print(len(o),'走不到',bad)
