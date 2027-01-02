# 星川: floors of 119 houses raised to the street (lift360.json), true heights of the pitched roofs, 128 shops got their trade (user 2026-12-28 19:03: 不用一直问我 直接给)
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys360.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
for _i,_t in json.load(open('/tmp/h/use360.json')).items(): BL[int(_i)]['use']=_t;_n['shop']+=1      # shops of 星川 that had no trade yet
print('360',dict(_n))
