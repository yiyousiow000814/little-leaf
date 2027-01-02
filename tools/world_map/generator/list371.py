# the 544 houses outside the places: floors, heights, stairs of the footbridge
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys371.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
import math
# 南灯站: the two stairs of the footbridge over the rails run along the platforms (house 1963)
_o=(16291.0,12576.87);_r=(.5615,-.8275);_i=(-.8275,-.5615);_p=lambda u,v:(_o[0]+_r[0]*u+_i[0]*v,_o[1]+_r[1]*u+_i[1]*v);_a=math.atan2(_r[1],_r[0])
for v in(.85,13.65): W['pts'].append(('twstair',*_p(5.97,v),_a,1))
for k,x,y,u,v in(('bench',16294.5,12569.93,13.2,1.0),('lamp',16285.14,12560.56,12.2,13.9)):
    q=[p for p in W['pts'] if p[0]==k and math.dist(p[1:3],(x,y))<.5];assert len(q)==1,(k,q);j=W['pts'].index(q[0]);W['pts'][j]=(k,*_p(u,v))+tuple(q[0][3:])
print('371',dict(_n))
