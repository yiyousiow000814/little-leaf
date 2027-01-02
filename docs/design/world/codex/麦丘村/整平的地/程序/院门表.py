import json,csv
d=json.load(open('整平的地/Godot/整平/麦丘村/整平.json'));G=d['大门'];R=json.load(open('/tmp/x/gates2.json'))
HEAVY={0,1,6,42,49,60,61}   # 墙穿过去的，等新模型
out=[];by={}
for k,v in R.items():by.setdefault(int(k[2:].split('_')[0]),{})[k]=v
import importlib
for i,L in sorted(by.items()):
    q=G[i];p=q['柱子'];big=q['种类']!='bgate'
    f=lambda key:[next((r for r in v if r[0]==key),None) for v in L.values()]
    car='—'
    if big:
        a=f(4.3);b=f(3.3);full=[v[-1][3] for v in L.values()]
        ok=lambda z:all(r is not None and r[3]>=min(u,60)-3 for r,u in zip(z,full))
        car='照现在的车' if ok(a) else '只放小豆（3.3 米）' if ok(b) else '先不放车'
        if i in(12,22,52):car='先不放车'
    fan=[dict(名=k,度=v[-1][2]*max(0,min(90,v[-1][3]-(3 if v[-1][3]<90 else 0)))) for k,v in L.items()]
    z=(f(4.3) if car=='照现在的车' else f(3.3) if '小豆' in car else None)
    lead=z[0][1] if z else None
    if i==7:car,lead='先不放车',None
    out.append(dict(号=i,中=[round((p[0][0]+p[1][0])/2,2),q['地高'],round((p[0][1]+p[1][1])/2,2)],宽=round(((p[0][0]-p[1][0])**2+(p[0][1]-p[1][1])**2)**.5,2),种类='小门' if not big else '大门',平常='关',修=i in HEAVY or i==7,车=car,车头离门=lead,扇=fan))
json.dump(out,open('整平的地/Godot/整平/麦丘村/院门.json','w'),ensure_ascii=False,separators=(',',':'))
from collections import Counter;print(len(out),Counter(o['车'] for o in out));
for o in out:
    if o['修'] or '不放' in o['车'] or any(abs(z['度'])<60 for z in o['扇']):print(o)
