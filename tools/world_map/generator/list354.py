# 海边小镇, storeys and true heights of its 877 new houses (user, 2026-12-28 17:36, card: 可以,交给 Codex, 地图上的层数也跟着改成一到四层)
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n4=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys354.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n4[s]+=1
print('354',dict(_n4))
