import json,numpy as np
O=np.array([11454.04,3157.72]);N=np.array([-.2266,-.974]);V=np.array([.974,-.2266])
q=lambda n,v:[round(float(k),2) for k in O+N*n+V*v]
Z=287.86;c=(-1.85,1.15)
g={'原点':O.tolist(),'沿街':N.tolist(),'往里':V.tolist(),'地面':Z,'露台':293.5,'宽从到':[-3.69,3.0],'深从到':[1.5,7.72],'门从到':[-3.3,2.6],'车':c,'走廊':[-7.6,-3.69,6.25,7.72],'接门廊':[1.9,3.0,7.72,10.5],'露台到':9.1}
row={'平台':[q(-3.35,1.5),q(2.65,1.5),q(2.65,7.4),q(-3.35,7.4)],'中心':q(-.35,4.4),'高':Z,'斜向东':0,'斜向南':0,'几辆':2,'斜坡':[q(-3.69,-.2),q(3.0,-.2),q(3.0,1.5),q(-3.69,1.5)]}
a=-.229
S={'雪山村庄':{'台阶':[[[11455.5,3162.8],[[0,31]]]],'楼梯':[{'从':q(4.0,.1)+[288.75],'到':q(4.0,9.14)+[293.5],'宽':1.4,'平台':1.4,'门':q(0,9.5)}],
 '露台车库':g,'不要的平台':[[11457.3,3158.7],[11455.8,3150.8]],'新平台':[row],
 '挪动':[[973,'car_r',0,0,*q(c[0],4.75),a],[991,'car_r',0,0,*q(c[1],4.75),a+np.pi],[972,'dropk',0,0,*q(c[0],-1.65)],[990,'dropk',0,0,*q(c[1],-1.65)]],
 '雪':{'范围':[11405,3060,11500,3250]}}}

import sys;sys.path.insert(0,'/tmp/car')
from lots import rd,sh,R
r=[r for r in rd if r['名字']=='炉火街' and len(r['线形'])>1][0];L=np.array(r['线形']);l=sh.LineString(L[:,:2]);S_=np.r_[0,np.cumsum(np.hypot(*np.diff(L[:,:2],axis=0).T))]
obj=json.load(open('/tmp/r/mp/docs/design/world/codex/雪山村庄/地图/小物件.geojson'))['features']
fi=lambda k,x,y:min((i for i,q in enumerate(obj) if q['properties']['kind']==k),key=lambda i:np.hypot(obj[i]['geometry']['coordinates'][0]-x,obj[i]['geometry']['coordinates'][1]-y))
pv=sh.union_all([g.buffer(0) for p,g in R('路面') if g.distance(sh.Point(11465,3011))<25])
w=3.1;cs=661+7.5;k=4                                       # middle of the four bays along the street
p=np.array(l.interpolate(cs).coords[0]);t=np.array(l.interpolate(cs+6).coords[0])-np.array(l.interpolate(cs-6).coords[0]);t/=np.hypot(*t);n=np.array([-t[1],t[0]])
if n@(np.array([11465,3011])-p)<0:n=-n
if t[0]*n[1]-t[1]*n[0]<0:t=-t                               # same handedness as the garage frame
off=max(pv.intersection(sh.LineString([p+t*a,p+t*a+n*14])).length for a in np.linspace(-6.2,6.2,9))+1.5
o=p+n*off;zz=[]
zs=[float(np.interp(l.project(sh.Point(o+t*((i-k/2+.5)*w))),S_,L[:,2]))+.14 for i in range(k)];zs=np.polyval(np.polyfit(range(k),zs,1),range(k))
for i in range(k):
    c=o+t*((i-k/2+.5)*w);z=float(zs[i]);zz.append(round(z,2))
    q=lambda a,b:[round(float(v),2) for v in c+t*a+n*b]
    row2={'平台':[q(-w/2+.02,0),q(w/2-.02,0),q(w/2-.02,5.85),q(-w/2+.02,5.85)],'中心':q(0,2.9),'高':round(z,2),'斜向东':0,'斜向南':0,'几辆':1,'斜坡':[q(-w/2+.02,-2.6),q(w/2-.02,-2.6),q(w/2-.02,0),q(-w/2+.02,0)]};S['雪山村庄']['新平台'].append(row2)
    S.setdefault('b',[]).append((q(0,3.),q(0,-3.4)))
print('车棚',p,off,zz,o)
g['车棚']=[{'原点':o.tolist(),'沿街':t.tolist(),'往里':n.tolist(),'一格宽':w,'地面':zz}]
S['雪山村庄']['不要的平台']+=[[11479.9,2996.5],[11461.41,3014.2],[11468.15,3009.31],[11492.1,2902.1]]
an=float(np.arctan2(n[1],n[0]));B_=S.pop('b');order=np.argsort([b[0][0] for b in B_])
for j,(kd,x,y) in zip(order,(('car_y',11461.4,3014.2),('car_g',11468.1,3009.3),('car_r',11479.9,2996.5))):S['雪山村庄']['挪动'].append([fi(kd,x,y),kd,0,0,*B_[j][0],an])
S['雪山村庄']['挪动'].append([fi('dropk',11475.4,2994.6),'dropk',0,0,*B_[order[2]][1]])
S['雪山村庄']['挪动']+=[[fi('car',11492.1,2902.1) if 0 else fi(c_,11492.1,2902.1),c_,0,0,11482.0,2904.5,.657] for c_ in [min((q['properties']['kind'] for q in obj if q['properties']['kind'].startswith('car') and np.hypot(q['geometry']['coordinates'][0]-11492.1,q['geometry']['coordinates'][1]-2902.1)<1),default='car')]]
S['雪山村庄']['拿掉']=[[fi('bayg',11468.1,3009.3),'bayg'],[fi('bayg',11461.4,3014.2),'bayg'],[fi('cport_g',11492.1,2902.1),'cport_g'],[fi('bench',11472,3007.7),'bench']]

pvs=pv.union(sh.union_all([g_.buffer(0) for p_,g_ in R('路面') if g_.distance(sh.Point(11474,3001))<12 and g_.area>60]))
A=np.array([11470.6,2999.7]);d1=np.array([.815,.579])
while pvs.contains(sh.Point(A)):A=A+d1*.1
z0=float(np.interp(l.project(sh.Point(A)),S_,L[:,2]))+.14;E1=A+d1*8.4;C=E1+d1*.7;d2=np.array([11486.9,3000.2])-C;D2=np.hypot(*d2);d2/=D2;B0=C+d2*.72;B1=C+d2*(D2-.4);zm=z0+(322.6-z0)*.5
f2=lambda v:[round(float(k_),2) for k_ in v];S['雪山村庄']['楼梯']+=[{'从':f2(A)+[round(z0,2)],'到':f2(E1)+[round(zm,2)],'宽':1.4,'平台':1.4,'门':f2(B1)},{'从':f2(B0)+[round(zm,2)],'到':f2(B1)+[322.6],'宽':1.4,'平台':.5,'门':[11488.0,2999.36]}];print('到1号屋',S['雪山村庄']['楼梯'][1:],np.hypot(*(B1-B0)))
S['雪山村庄']['拿掉地块']=[501,502,474];pa=json.load(open('/tmp/r/mp/docs/design/world/codex/雪山村庄/地图/路面.geojson'))['features']
from shapely.geometry import shape
S['雪山村庄']['拿掉路面']=[i for i,q_ in enumerate(pa) if shape(q_['geometry']).area<60 and shape(q_['geometry']).distance(sh.Point(11481,2996.5))<1.5];print('路面',S['雪山村庄']['拿掉路面'],[ (q_['properties'],round(shape(q_['geometry']).area)) for q_ in pa if shape(q_['geometry']).distance(sh.Point(11482,2996.8))<1.5])
S['雪山村庄']['拿掉']+=[[fi('cgate_w1',11490,2903.9),'cgate_w1']]
S['雪山村庄']['雪']['范围']=[11405,2945,11500,3250]
json.dump(S,open('/tmp/car/site.json','w'),ensure_ascii=False);print(S)
