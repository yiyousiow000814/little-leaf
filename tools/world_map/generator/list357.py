# 云端城市已在上一版; 沙漠绿洲, 长桥镇 public buildings, 樱花小镇, 小叶镇: storeys and heights of the house designs; crossings and doors that can be walked (walk357.py) (user cards 2026-12-28 18:34 to 18:36)
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys357.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
from shapely.geometry import box as _bx
b=BL[16627];p=b['parts'][0];assert abs(p[0]-21290)<1 and abs(p[1]-7590.1)<1      # 长桥站's old entrance is now a part of the station house 410: only its number stays, one square metre under the station's roof
b['parts']=[(p[0],p[1]-6,1.,1.,0.,'flat',BL[410]['parts'][1][6])];b['g']=_bx(p[0]-.5,p[1]-6.5,p[0]+.5,p[1]-5.5);b['use']='长桥站的进站口，是站房（410）的一部分，不另外盖'
_n['16627']+=1
print('357',dict(_n))
