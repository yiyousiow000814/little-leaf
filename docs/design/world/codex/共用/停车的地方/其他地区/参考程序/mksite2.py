import json,numpy as np,shapely as sh
from shapely.geometry import shape
C='/tmp/r/mp/docs/design/world/codex/';S=json.load(open('site.json'))
F=lambda n,f:json.load(open(C+n+'/地图/'+f+'.geojson'))['features']
PL=lambda n:json.load(open(C+'共用/停车的地方/停车平台/%s.json'%n))['平台']
def plan(n,style,O,N,W,z,front,old,cars,area):
    O=np.array(O);N=np.array(N)/np.hypot(*N);V=np.array([-N[1],N[0]]);k=len(z);q=lambda a,b:[round(float(v),3) for v in O+N*a+V*b]
    P=PL(n);sm=F(n,'小物件');pl=F(n,'地块');box=sh.Polygon([q(-k*W/2-.4,-front),q(k*W/2+.4,-front),q(k*W/2+.4,6.4),q(-k*W/2-.4,6.4)])
    s=S.setdefault(n,{});s['不要的平台']=[P[i]['中心'] for i in old];s['新平台']=[];s['合用']=[dict(样式=style,原点=[float(v) for v in O],沿街=N.tolist(),往里=V.tolist(),一格宽=W,地面=z,前面=front)]
    for i,h in enumerate(z):
        a=-k*W/2+i*W;r=lambda v0,v1:[q(a,v0),q(a+W,v0),q(a+W,v1),q(a,v1)]
        s['新平台'].append(dict(平台=r(0,5.7),斜坡=r(-front,.02),中心=q(a+W/2,2.85),高=h,斜向东=0,斜向南=0,几辆=1,空车道=False))
    s['挪动']=[]
    for i,(kind,xy,ang0) in cars.items():
        j=next(j for j,f in enumerate(sm) if f['properties']['kind']==kind and np.hypot(*(np.array(f['geometry']['coordinates'][:2])-xy))<.6)
        c=q(-k*W/2+(i+.5)*W,2.75);print(n,kind,sm[j]['properties']);s['挪动'].append([j,kind,0,0,*c]+([ang0] if ang0 is not None else []))
    s['拿掉']=[[j,f['properties']['kind']] for j,f in enumerate(sm) if f['properties']['kind'].startswith('cport') and shape(f['geometry']).distance(box)<.5]
    s['拿掉地块']=[j for j,f in enumerate(pl) if f['properties']['kind'].startswith('dv') and shape(f['geometry']).buffer(0).intersection(sh.union_all([box,*[sh.box(x-2,y-2,x+2,y+2) for x,y in area]])).area>2]
    print(n,'拿掉',s['拿掉'],[(j,pl[j]['properties']['kind']) for j in s['拿掉地块']],box.bounds)
    print([ (f['properties']['kind']) for f in sm if shape(f['geometry']).distance(box)<1.5])
P=PL('雾泉乡')
plan('雾泉乡','泉',(23163.3,6868.95),(-.9966,.083),3.1,[39.05,39.0,38.97,38.93],1.25,(11,12,22,32,33),{3:('car_w',(23161.6,6866.7),None),2:('car',(23121.7,6871.1),None),0:('car_y',(23172.4,6865.3),None)},[(23172.4,6865.3),(23121.7,6871.1)])
plan('森林小镇','木台',(3642.03,7637.9),(-.908,.418),3.15,[62.9,63.25,63.62],1.75,(67,68,203),{2:('car_y',(3637.4,7636.7),None),1:('car2',(3640.8,7635.2),None)},[])
json.dump(S,open('site.json','w'),ensure_ascii=False)
