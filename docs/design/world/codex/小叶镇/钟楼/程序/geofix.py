# 街道文件：拿掉旧钟楼、旧的广场石板（换成我的铺地）
import json,sys
import numpy as np,shapely,math
from shapely.geometry import Polygon,Point
g=json.load(open('/tmp/g/v/geo.json'));A=json.load(open('/mnt/project-files/story/站前街四车道/钟楼广场_地面/广场地面.json'))
P=Polygon([(a[0],a[2]) for a in A['可以铺的地面'][0]['外']],[[(a[0],a[2]) for a in r] for r in A['可以铺的地面'][0].get('里',A['可以铺的地面'][0].get('洞',[]))]).buffer(.01)
print(list(A['可以铺的地面'][0]),P.area);full=Polygon(P.exterior);n=0
for p in g['parts']:
    if p['name']!='sq':continue
    v=np.array(p['v']).reshape(-1,9);c=np.c_[v[:,[0,3,6]].mean(1),v[:,[2,5,8]].mean(1)];k=~shapely.contains_xy(full,c[:,0],c[:,1]);n+=(~k).sum()
    if len(sys.argv)>1:p['v']=v[k].ravel().tolist();p['u']=(np.array(p['u']).reshape(-1,6)[k].ravel().tolist()) if p.get('u') else []
print('拿掉地面三角',n)
e=g['things']['er'];print(e[0] if e else '',len(e))
c,s=math.cos(.05),math.sin(.05);R=6.9;e.append(dict(p=[[9056+x*c-z*s,7131+x*s+z*c] for x,z in((-R,-R),(R,-R),(R,R),(-R,R))],y0=-2.,y1=40.))
json.dump(g,open('/tmp/g/v/geo.json','w'))
