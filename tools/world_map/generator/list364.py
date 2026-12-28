# 炉火街 an open street, 灯河港 storeys, three floors of 云端城市, cars without a street, car park of the cable car
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys364.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
import math,json
_no=[('car2',11613.4,2849.2)]                                   # cars no street reaches: taken away with their drive, the home gets a place in a car park (gone364.json, homefix.py)
_rm=[(k,x,y) for k,x,y in json.load(open('/tmp/h/nocar364.json'))];_dv=0;_pt=0
for _k,_x,_y in _rm:
    _d,_j=min((math.hypot(_p[1]-_x,_p[2]-_y),_j) for _j,_p in enumerate(W['pts']) if _p[0]==_k)
    if _d>3:print('no such car',_k,_x,_y,round(_d,1));continue
    W['pts'].pop(_j);_pt+=1
    _g=Point(_x,_y);_a=[a for a in W['areas'] if a['k'] in('dvp','dvs','dvf','dvc','dvg') and a['g'].contains(_g)]
    for a in _a:W['areas'].remove(a);_dv+=1
print('cars taken away',_pt,'drives',_dv)
_L=json.load(open('/tmp/h/lot364.json'));_a=[a for a in W['areas'] if a['k']=='parking' and a['g'].area<6000 and a['g'].contains(Point(11595,2836))];assert len(_a)==1,len(_a)
_o=_a[0]['g'];_a[0]['g']=Polygon(_L['平台']).buffer(-.6).buffer(.6);_pt=0
for _k,_x,_y in _L['要搬走的车']+_L['要搬走的车位']:
    _d,_j=min((math.hypot(_p[1]-_x,_p[2]-_y),_j) for _j,_p in enumerate(W['pts']) if _p[0]==_k);assert _d<1.5,(_k,_d);W['pts'].pop(_j);_pt+=1
print('car park of the cable car',round(_o.area),'->',round(_a[0]['g'].area),'taken away',_pt)
print('364',dict(_n))
