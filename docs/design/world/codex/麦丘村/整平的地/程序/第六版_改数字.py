import json,re
R='/home/user/little-leaf/docs/design/world/codex/麦丘村/整平的地/Godot/整平/麦丘村/整平.json'
o=json.load(open(R));n=json.load(open('/mnt/project-files/story/整平的地/数据/麦丘村_院门改好/整平.json'))
q=dict(o['大门'][49]);q['拿掉']='改成矮墙和树篱，这里没有门';n['大门'].insert(49,q)
for i in(47,57):assert n['大门'][i]['柱子']==o['大门'][i]['柱子'];n['大门'][i]['不做']=o['大门'][i]['不做']
n['车位'][19]['不做']=o['车位'][19]['不做']
d=[i for i in range(64) if {k:v for k,v in n['大门'][i].items()}!=o['大门'][i]];print('门不同',d)
NL=[7,12,22,25,50,52,55]
for i,p in zip(NL,[[7472.58,8562.06]]+n["不装门扇的大门"]):
    a,b=n['大门'][i]['柱子'];print(i,abs((a[0]+b[0])/2-p[0])<.2 and abs((a[1]+b[1])/2-p[1])<.2);n['大门'][i]['只留门柱']=True
from shapely.geometry import Polygon,box   # 0 号门柱后面多出来的一角，挡住门扇，拿掉
B=box(7490.7,8533.4,7491.15,8534.05);r2=lambda c:[[round(x,3),round(y,3)] for x,y in list(c)[:-1]]
for w in n['墙']:
    if w['顶']-71.95>.5:continue
    N=[]
    for r in w['轮廓']:
        g=Polygon(r['外圈'],r.get('洞') or []).buffer(0)
        if not g.intersects(B):N.append(r);continue
        d=g.difference(B);print('去角',round(g.area-d.area,3))
        N+=[{'外圈':r2(q.exterior.coords),**({'洞':[r2(i.coords) for i in q.interiors]} if q.interiors else {})} for q in getattr(d,'geoms',[d]) if q.area>.01]
    w['轮廓']=N
for w in n['墙']:      # 52 号车位前面、站在人行道上的一段矮墙，挡住车，拿掉
    for r in list(w['轮廓']):
        b=Polygon(r['外圈']).buffer(0).bounds
        if 7464<b[0] and b[2]<7465.9 and 8486.2<b[1] and b[3]<8488.6:w['轮廓'].remove(r);print('拿掉 52 前面的墙',b)
n['墙']=[w for w in n['墙'] if w['轮廓']]
json.dump(n,open('/tmp/lv/data/麦丘村/整平.json','w'),ensure_ascii=False,separators=(',',':'))
s=open('/tmp/lv/mesh.py').read()
s=s.replace("for q in J['大门']","for q in [g_ for g_ in J['大门'] if not g_.get('拿掉')]").replace("for w in J['大门']","for w in [g_ for g_ in J['大门'] if not g_.get('拿掉')]")
a="        if not ok(Point(c)):continue\n        small=L<2.2";assert a in s;s=s.replace(a,"        if not ok(Point(c)) or q.get('拿掉'):continue\n        small=L<2.2")
a="        nl=1 if small else 2;";assert a in s;s=s.replace(a,"        nl=0 if q.get('只留门柱') else 1 if small else 2;")
s=s.replace("W_=(L-pw)/nl-.02","W_=(L-pw)/max(nl,1)-.02")
open('/tmp/lv/mesh_mq.py','w').write(s)
