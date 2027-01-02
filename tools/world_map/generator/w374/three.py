# 2271、1510、1750 的新做法（31 日），写进 g7.pkl -> g8.pkl 和 Codex 文件夹；只跑一次
import json,math,pickle
from shapely.geometry import *
C='/home/user/little-leaf/docs/design/world/codex/';P=C+'小叶镇/'
def dump(f,d):open(f,'w').write(json.dumps(d,ensure_ascii=False,separators=(',',':')))
r=lambda v:round(float(v),2)
G=pickle.load(open('/tmp/xk/g7.pkl','rb'));W=G['W'];PT=W['pts'];f=P+'地图/小物件.geojson';F=json.load(open(f));FS=F['features']
n1=math.atan2(-.92,-.39);n2=math.atan2(7669.6-7674.55,8615.5-8614.5)
def mv(k,a,b,ang=None):
    i=min((i for i,p in enumerate(PT) if p[0]==k),key=lambda i:math.dist(PT[i][1:3],a));o=PT[i];assert math.dist(o[1:3],a)<.3,(k,a,o)
    PT[i]=(k,b[0],b[1],o[3] if ang is None else ang,*o[4:])
    q=min((q for q in FS if q['properties']['kind']==k),key=lambda q:math.dist(q['geometry']['coordinates'][:2],a));assert math.dist(q['geometry']['coordinates'][:2],a)<.3
    q['geometry']['coordinates'][:2]=[r(b[0]),r(b[1])]
    if ang is not None:q['properties']['angle']=round(ang,3)
A=[(8690.6,7651.1),(8691.8,7653.7),(8693.0,7656.4)];Bn=[(8685.53,7646.07),(8688.02,7645.01),(8690.50,7643.96)]
base=next(p[3] for p in PT if p[0]=='bay' and math.dist(p[1:3],A[0])<.3);print('bay 角',base,n1)
for a,b in zip(A,Bn):mv('bay',a,b,n1-math.pi/2 if abs(math.sin(base-4.297))<.01 else n1)
mv('car2',A[1],Bn[1],n1);mv('round',(8692.0,7641.2),(8694.2,7640.4));mv('round',(8687.8,7634.6),(8687.2,7633.4))
mv('gtruck',(8613.3,7677.0),(8613.66,7678.67),n2);mv('treepit',(8614.1,7667.7),(8610.2,7667.0));mv('round',(8614.1,7667.7),(8610.2,7667.0))
mv('kbay',(8619.2,7668.7),(8620.38,7668.9));mv('car_w',(8619.2,7668.7),(8620.38,7668.9))
new=('dropk',8615.5,7669.6,n2+math.pi,1.05);PT.append(new);FS.append(dict(type='Feature',properties=dict(kind='dropk',angle=round(new[3],3),scale=1.05),geometry=dict(type='Point',coordinates=[8615.5,7669.6])));dump(f,F)
# 平台三面的石墙，东边留 1.5 米的台阶；1510 平台后面和右边的石墙，留台阶
q=[(8678.87,7639.33),(8688.63,7635.19),(8693.08,7645.69),(8683.32,7649.83)];mix=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
e1,e2=mix(q[1],q[2],.72),mix(q[1],q[2],.855);t=[(8609.16,7674.48),(8618.04,7675.98),(8616.7,7683.87),(8607.82,7682.37)];s1,s2=mix(t[1],t[2],.6),mix(t[1],t[2],.79)
L=[LineString([q[0],q[1],e1]),LineString([e2,q[2],q[3]]),LineString([(8617.1+.55,7675.92),t[1],s1]),LineString([s2,t[2],t[3]])]
def stair(a,b,o,n):return Polygon([a,b,(b[0]+o[0]*n,b[1]+o[1]*n),(a[0]+o[0]*n,a[1]+o[1]*n)])
S=[stair(e1,e2,(.92,-.39),3.3),stair(s1,s2,(.986,.167),2.2)]
W['lines']+=[{'k':'lowwall','l':l} for l in L];W['areas']+=[{'k':'step','g':g,'pri':3.45} for g in S]
for n,k,gs in(('线状物','lowwall',L),('地块','step',S)):
    f=P+'地图/'+n+'.geojson';F=json.load(open(f));pr=next((x['properties'] for x in F['features'] if x['properties']['kind']==k),{'kind':k})
    for g in gs:m=mapping(g);F['features'].append(dict(type='Feature',properties=dict(pr),geometry=dict(type=m['type'],coordinates=[[r(x),r(y)] for x,y in m['coordinates']] if n=='线状物' else [[[r(x),r(y)] for x,y in m['coordinates'][0]]])))
    dump(f,F)
f=C+'共用/停车的地方/停车平台/小叶镇.json';D=json.load(open(f));at=lambda i:next(p for p in D['平台'] if p.get('家')==i)
R2=lambda q:[[r(x),r(y)] for x,y in q];cen=lambda q:[round(v,1) for v in Polygon(q).centroid.coords[0]]
p=at(2271);[p.pop(k) for k in('斜坡','斜坡坡度','坡脚高','坡顶高','坡长')];near=[[8683.7,7637.3,-.3],[8690.9,7640.4,-2.0],[8688.2,7647.8,-2.0],[8681.1,7644.6,.3]]
p.update(平台=R2(q),中心=cen(q),高=47.5,离街=4.0,挖深=.3,垫高=2.0,没有路到=False,四边旁边的地高多少=near,车种类和位置=[['bay',*b] for b in Bn]+[['car2',*Bn[1]]],车头朝=[-.39,-.92],四周='靠院子的三面用石墙托住，高约 2 米，加栏杆；东边一段台阶下到院子。西边的矮墙和入口位置不变，入口跟街差不多平，不做坡')
p=at(1510);z=[(8612.9,7674.2),(8616.1,7674.9),(8617.1,7669.9),(8613.9,7669.3)]
p.update(平台=R2(t),中心=cen(t),斜坡=R2(z),车种类和位置=[['gtruck',8613.66,7678.67]],车头朝=[.2,-.98],四周='坡朝北接粉红色入口，不朝西。放垃圾箱的后半保持原来的高，后面一道约 1.3 米的石墙，加栏杆和一段台阶');p.pop('四边旁边的地高多少',None)
p=at(1750);o,z2=p['平台'],p['斜坡'];H=Polygon([o[0],o[1],z2[1],z2[0],o[2],o[3]]);assert H.is_valid;print('1750',R2(H.exterior.coords[:-1]));p.update(平台=R2(H.exterior.coords[:-1]),中心=cen(H.exterior.coords))
B=W['blds'];print('1750 碰房子',[(i,r(b['g'].intersection(H).area)) for i,b in B.items() if b['g'].intersects(H)])
for n,g in(('2271',Polygon(q)),('1510',Polygon(t)),('1510坡',Polygon(z)),('s0',S[0]),('s1',S[1])):print(n,[(i) for i,b in B.items() if b['g'].intersects(g)],[(x[0],r(x[1]),r(x[2])) for x in PT if g.buffer(.4).contains(Point(x[1:3]))],[(l['k'],r(l['l'].intersection(g).length)) for l in W['lines'] if l['l'].intersects(g)])
dump(f,D);pickle.dump(G,open('/tmp/xk/g8.pkl','wb'))
f=P+'大门和坡/说明.md';T=open(f).read().split('\n');src=open('/mnt/project-files/story/小叶镇大门/说明.md').read().split('\n')
for i,l in enumerate(T):
    for k in('1750','1510','2271'):
        if l.startswith(f'- **{k} 号'):T[i]=next(x for x in src if x.startswith(f'- **{k} 号')).replace('（31 日改了做法）','')
        if k=='1510' and l.startswith('- **1510'):T[i]=T[i].replace('垃圾车转过来','平地往后加深到 8 米，垃圾车放得下。入口旁边的行道树往西移到 (8610.2, 7667.0)。垃圾车转过来')
open(f,'w').write('\n'.join(T))
