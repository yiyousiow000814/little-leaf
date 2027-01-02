# 生成每家要拿掉的 765 旧件清单 drop_<编号>.json（给拍图用，也给 Codex）
import json,numpy as np
from shapely.geometry import box,Polygon
from shapely.ops import unary_union
R=json.load(open('/tmp/n/left_rows.json'));HB={b['编号']:b for b in json.load(open('/tmp/mq/麦丘村.json'))}
ZH={'Shrubs':'旧绿篱','Fences':'旧篱笆','Stone':'旧石墙、石墩','Timber':'旧木桩、木门','Props':'旧杂物'}
# 另外点名的：(编号,网格,距离上限,说明)
MORE={(11063,'Props'):(2.3,'旧布棚的布边（设计里没有布棚）')}
D={}
for h,d,k,n,u0,u1,v0,v1,y0,y1 in R:
    m=k.split('/')[-1];lim=.75 if m in('Shrubs','Fences') else .45;t=ZH.get(m,'旧棚门')
    if (h,m) in MORE:lim,t=MORE[h,m]
    elif m=='Props' or m=='PorchLight':continue
    if h==13607 and m=='Timber' and y0>1.4:continue
    if d>lim:continue
    D.setdefault((h,m,t),[]).append((u0-.06,v0-.06,u1+.06,v1+.06,y0-.05,y1+.05))
O={}
for (h,m,t),L in D.items():
    b=HB[h]['位置'];o,r,i=map(np.array,(b['门面正中'],b['往右'],b['往屋里']));fl=b['一楼地板海拔']
    U=unary_union([box(*q[:4]).buffer(.05) for q in L]);U=[U] if U.geom_type=='Polygon' else U.geoms
    for g in U:
        y=[(q[4],q[5]) for q in L if g.intersects(box(*q[:4]))];c=np.array(g.simplify(.03).exterior.coords)[:-1]
        O.setdefault(h,[]).append({'件':'' if m[0]=='@' else m,'说明':t,'块':(o+np.outer(c[:,0],r)+np.outer(c[:,1],i)).round(3).tolist(),'低':round(fl+min(q[0] for q in y),3),'高':round(fl+max(q[1] for q in y),3)})
for h in O:json.dump(O[h],open(f'/tmp/n/g9/mqyard/drop_{h}.json','w'),ensure_ascii=False);print(h,len(O[h]),{q['说明'] for q in O[h]})
