# 枫林城 2365 and 长桥镇 211 new houses, storeys and true heights (user, 2026-12-28 18:07 and 18:05, cards: 可以,交给 Codex)
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys355.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
print('355',dict(_n))
