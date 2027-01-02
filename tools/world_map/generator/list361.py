# eleven floors that lay far from the street in front (lift361.json)
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys361.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
print('361',dict(_n))
