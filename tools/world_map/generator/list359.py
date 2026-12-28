# 森林小镇 and 千层湾 (designs, user 2026-12-28 19:03: 不用一直问我 直接给): storeys and heights; floors of 306 houses (lift359.json), trails without spikes (road359.json, trailfix.py)
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys359.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
from shapely.geometry import Polygon as _Pg                                   # fences and hedges of 森林小镇 that stood before 13 doors
for _q in json.load(open('/tmp/h/wallgap359.json')):
    _q=_Pg(_q).buffer(.05)
    for _l in [l for l in LN if l['k'] in('hedge','fence') and l['l'].intersects(_q)]:
        _r=[u for u in getattr(_l['l'].difference(_q),'geoms',[_l['l'].difference(_q)]) if u.length>.3];_n['fence opened']+=1
        LN[:]=[l for l in LN if l is not _l]+[{**_l,'l':u} for u in _r]
print('359',dict(_n))
