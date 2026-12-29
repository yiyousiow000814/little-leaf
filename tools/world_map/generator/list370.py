# parking on slopes of the other regions, the hill beside 炉火街
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys370.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
import math
_n=Counter();_DV=('dvp','dvs','dvc','dvd','dve','dvl','dvf','dvg')
def _get(x,y,r=.6): 
    c=[p for p in W['pts'] if p[0].startswith('car') and p[0]!='cartons' and math.dist(p[1:3],(x,y))<r];assert len(c)==1,(x,y,c);return c[0]
def _pad(x,y):
    for a in[a for a in W['areas'] if a['k'] in _DV and a['g'].area<110 and a['g'].distance(Point(x,y))<.1]: W['areas'].remove(a);_n['pads away']+=1
def _things(x,y,k,r):
    q=[p for p in W['pts'] if p[0].startswith(k) and math.dist(p[1:3],(x,y))<r];W['pts'][:]=[p for p in W['pts'] if id(p) not in {id(v) for v in q}];_n['things away']+=len(q)
# nine cars on steep places go to the free place next to them (其他地区停车)
for x,y,u,v,h in((14557.9,3148.3,14540.5,3155.13,.176),(14466.2,3167.9,14464.47,3171.71,3.36),(14466.9,3163.2,14439.85,3184.36,1.944),(14557.2,3152,14555.37,3154.95,.186),(14423,2916.4,14416.74,2897.23,.93),(21951.37,14294.54,21938.01,14302.71,.49),(22848.3,7028.6,22841.34,7030.71,1.145),(14313.5,7860.1,14305.2,7856.6,8.497)):
    c=_get(x,y);i=W['pts'].index(c);W['pts'][i]=(c[0],u,v,h)+tuple(c[4:]);_n['car moved']+=1
    if x!=14313.5: _pad(x,y);_things(x,y,('cport',),1.2)
# 雾泉乡: one shelter of four bays, one of two; 森林小镇: a timber deck of three bays
def _bays(o,al,into,w,dep): return lambda i,n:(o[0]+al[0]*w*(i-(n-1)/2)+into[0]*dep,o[1]+al[1]*w*(i-(n-1)/2)+into[1]*dep)
_f=_bays((23163.3,6868.95),(-.99655,.083),(-.083,-.99655),3.1,2.85);_h=math.atan2(-.99655,-.083)
_c=[_get(23172.4,6865.3),_get(23121.7,6871.1),_get(23161.6,6866.7)]
for x,y in((23172.4,6865.3),(23121.7,6871.1),(23161.6,6866.7),(23164.9,6867.05),(23158.42,6867.58)): _pad(x,y)
_things(23121.7,6875.4,('dropk',),2.2)
for c,i,a in zip(_c,(0,2,3),(_h+math.pi,_h+math.pi,_h)): W['pts'][W['pts'].index(c)]=(c[0],*_f(i,4),a)+tuple(c[4:])
for i in(.5,2.5): W['pts'].append(('mshelt',*_f(i,4),_h,1))
_f=_bays((23273.314,6861.09),(-.9955,.095),(-.095,-.9955),3.1,2.85);_h=math.atan2(-.9955,-.095);_c=[_get(23289.5,6856.4),_get(23271.5,6858.4)]
for x,y in((23289.5,6856.4),(23271.5,6858.4)): _pad(x,y)
_things(23290.3,6861.1,('dropk',),.6)
for i,c in enumerate(_c): W['pts'][W['pts'].index(c)]=(c[0],*_f(i,2),_h+math.pi)+tuple(c[4:])
W['pts'].append(('mshelt',*_f(.5,2),_h,1))
_f=_bays((3642.03,7637.9),(-.90837,.41817),(-.41817,-.90837),3.15,2.85);_h=math.atan2(-.90837,-.41817);_c=[_get(3637.4,7636.7),_get(3640.8,7635.2)]
_things(3637.4,7636.7,('cport',),1.2);_things(3640.8,7635.1,('cport',),1.2)
for x,y in((3637.4,7636.7),(3640.8,7635.2),(3644.7,7634.98)): _pad(x,y)
for i,c in zip((2,1),_c): W['pts'][W['pts'].index(c)]=(c[0],*_f(i,3),_h+math.pi)+tuple(c[4:])
for i in(0,1,2): W['pts'].append(('dshelt',*_f(i,3),_h,1))
print('w370',dict(_n))
print('370',dict(_n))
