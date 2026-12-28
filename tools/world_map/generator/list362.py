# 枫林城: level tracks under the station, three floors; tree houses of 精灵森林; freight branch without the cliff
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys362.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
import rails362;print('level under 枫林中央站',rails362.level(W))
print('freight branch',rails362.branch(W))
print('362',dict(_n))
