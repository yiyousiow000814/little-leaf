# 21 small villages (user, 2026-12-28 18:59), 白鹤城 (19:02), 鹿鸣原 (18:43), 麦丘村 (19:03), 红岩村 (19:03, 不用一直问我 直接给), 雪山村庄 and the public houses of 鹿鸣原 (same): storeys and heights of the house designs; umbrella trees on dry ground (acacia358.py); four villages on bases and posts (lift358.json)
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys358.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
_a={(round(x,1),round(y,1)) for x,y in json.load(open('/tmp/h/acacia358pts.json'))}      # trees beside the roads and in the yards of 风沙驿 and 盐湾: umbrella trees, same crown
for _j,p in enumerate(PT):
    if p[0]=='round' and (round(p[1],1),round(p[2],1)) in _a: PT[_j]=('acacia',p[1],p[2],p[3],p[4]*.75,*p[5:]);_n['acacia']+=1
from shapely.geometry import Polygon as _Pg                                   # two low walls of 麦丘村 stood before the doors of the fire houses 2435 and 11082
for _q in json.load(open('/tmp/h/wallgap358.json')):
    _q=_Pg(_q).buffer(.05)
    for _l in [l for l in LN if l['k']=='lowwall' and l['l'].intersects(_q)]:
        _r=[u for u in getattr(_l['l'].difference(_q),'geoms',[_l['l'].difference(_q)]) if u.length>.3];_n['wall opened']+=1
        LN[:]=[l for l in LN if l is not _l]+[{**_l,'l':u} for u in _r]
# the bridge over the rails in 鹿鸣原 (342): two stairs going down north, a lift at the south side of each end, as designed
for _j,p in enumerate(PT):
    if not(25990<p[1]<26010 and 9300<p[2]<9360): continue
    if p[0]=='lift': PT[_j]=(p[0],26005.6,9350.25,*p[3:]);_li=p
    elif p[0]=='lamp' and abs(p[2]-9350)<.5: PT[_j]=(p[0],p[1],9355.,*p[3:]);_n['lamp moved']+=1
    elif p[0]=='bench' and abs(p[2]-9336)<.5: PT[_j]=(p[0],p[1],9331.,*p[3:]);_n['bench moved']+=1
PT.append((_li[0],25995.,9350.25,*_li[3:]));_st=next(p for p in PT if p[0]=='stairs')
for _x in(25995.,26005.7): PT.extend([('stairs',_x,round(9335.8+.78*_k,2),0.,.28,*_st[5:]) for _k in range(13)])
for _i,_t in json.load(open('/tmp/h/use358.json')).items(): BL[int(_i)]['use']=_t;_n['new use']+=1      # sheds of 热带岛屿: uses that fit a warm island
print('358',dict(_n))
