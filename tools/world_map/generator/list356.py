# 云端城市, storeys and true heights of its 614 new houses and two water towers (user, 2026-12-28 18:24, card: 可以,交给 Codex)
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys356.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
print('356',dict(_n))
