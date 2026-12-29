# heights measured by the terrain thread, rubbish station of 雾泉乡, motorway end
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys372.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
import math
from shapely.affinity import rotate as _ro,translate as _tr
from shapely.geometry import shape as _sh
# 雾泉乡垃圾站 stood 13 m above the road beside a tunnel mouth: to an open stretch of the same road, 540 m on
_S=json.load(open('/tmp/h/site372.json'));_t=_S['turn'];_c=_S['c0'];_d=_S['c1'];_C,_s=math.cos(_t),math.sin(_t)
_q=lambda x,y:(_d[0]+(x-_c[0])*_C-(y-_c[1])*_s,_d[1]+(x-_c[0])*_s+(y-_c[1])*_C);_g=lambda g:_tr(_ro(g,_t,(_c[0],_c[1]),use_radians=True),_d[0]-_c[0],_d[1]-_c[1])
_b=BL[2381];_y=[a for a in W['areas'] if a['k']=='yard' and a['g'].distance(_b['g'])<1 and abs(a['g'].area-352)<3];assert len(_y)==1 and _b['n']=='雾泉乡垃圾站'
_Y=_y[0]['g'].buffer(.8);_m=[i for i,p in enumerate(W['pts']) if _Y.contains(Point(p[1:3]))];_O=_b['g'].centroid
for i in _m: p=W['pts'][i];W['pts'][i]=(p[0],*_q(p[1],p[2]),p[3]+_t)+tuple(p[4:])
_y[0]['g']=_g(_y[0]['g']);_b['g']=_g(_b['g']);_b['parts']=[(*_q(p[0],p[1]),p[2],p[3],p[4]+_t)+tuple(p[5:]) for p in _b['parts']];_b['door']=_q(*_b['door']);_b['dr']=(_b['dr'][0]+_t,_b['dr'][1])
for p in W['pois']:
    if p['n']=='雾泉乡垃圾站': p['x'],p['y']=_q(p['x'],p['y']);_n['poi']+=1
_n['things moved']=len(_m)
# trees that stood where the yard is now
_Z=_y[0]['g'].buffer(3);_k=[p for p in W['pts'] if _Z.contains(Point(p[1:3])) and p[0][:2] in('tr','pi','bu','co')]
print('in the new yard',[p[0] for p in W['pts'] if _Z.contains(Point(p[1:3]))])
# 雾泉分校: stone stairs from the street 8.4 m up; 沙舟车坊: five cloths over the finished cars
W['pts'].append(('zstair',22974.0,7051.0,math.pi/2,1))
W['pts'].append(('sandawn',14143.95+.9615*.8-.2748*3.7,8797.27+.2748*.8+.9615*3.7,.2782,1))
# the motorway comes down to the country road at its end, in a cutting, no viaduct
_h=W['hwy'];assert _h['z'][-4:]==[33.1,36.9,41.4,45.8];_h['z'][-4:]=[33.1,36.2,39.2,42.3]
_e=_h['seg'][-1];assert _e[2]=='v';_h['seg'][-1]=type(_e)((_e[0],_e[1],'g'));_n['motorway end']=1
print('372',dict(_n))
