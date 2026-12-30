import json,math,pickle
from shapely.geometry import *
C='/home/user/little-leaf/docs/design/world/codex/';P=C+'小叶镇/'
def dump(f,d):open(f,'w').write(json.dumps(d,ensure_ascii=False,separators=(',',':')))
G=pickle.load(open('g6.pkl','rb'));W=G['W'];B=W['blds']
f=P+'房子设计/房子/没有街名.json';s=open(f).read();D=json.loads(s);h=next(h for h in D if h['编号']==786)
for l in h['里面']:
    for r in l['房间']:
        for k in r.get('家具',[]):
            if r['名']=='洗衣和柴房':
                if k['东西']=='熨衣台' and k['范围'][1]==6.85:k['范围'][1],k['范围'][3]=6.82,8.1
                if k['东西']=='篮子' and k['范围'][1]==8.17:k['范围'][1],k['范围'][3]=8.12,8.52
        if r['名']=='洗衣和柴房':
            Q=[(k['东西'],box(*k['范围'])) for k in r['家具']];print('叠',[(a[0],b[0]) for i,a in enumerate(Q) for b in Q[i+1:] if a[1].intersection(b[1]).area>.005])
open(f,'w').write(json.dumps(D,ensure_ascii=False) if ', ' in s[:300] else json.dumps(D,ensure_ascii=False,separators=(',',':')))
f=C+'共用/停车的地方/停车平台/小叶镇.json';D=json.load(open(f));PL=D['平台'];at=lambda c:min(PL,key=lambda p:Polygon(p['平台']).distance(Point(c)))
R2=lambda g:[[round(x,2),round(y,2)] for x,y in g.exterior.coords[:-1]];strip=lambda a,b,w:LineString([a,b]).buffer(w/2,cap_style=2)
def chk(n,g):print(n,'碰到房子',[(i,round(b['g'].intersection(g).area,2)) for i,b in B.items() if b['g'].intersects(g)],'东西',[(p[0],round(p[1],1),round(p[2],1)) for p in W['pts'] if g.contains(Point(p[1:3]))],'围栏',[(l['k'],round(l['l'].intersection(g).length,1)) for l in W['lines'] if l['l'].intersects(g)])
def flat(p,z):
    q=Polygon(p['平台']).centroid
    for t in p.get('四边旁边的地高多少',[]):t[2]=round(t[2]+p['高']-z,1)
    p.update(高=z,斜向东=0.0,斜向南=0.0,中心=[round(q.x,1),round(q.y,1)],没有路到=False)
# 1750
p=at((9358.9,6978.7));d=(-1.9,-7.8);p['平台']=[[round(a+d[0],2),round(b+d[1],2)] for a,b in p['平台']]
for t in p.get('四边旁边的地高多少',[]):t[0]=round(t[0]+d[0],1);t[1]=round(t[1]+d[1],1)
flat(p,68.9);a=(9359.5,6988.2);u=(-2.5/17.48,-17.3/17.48);b=(a[0]+u[0]*11,a[1]+u[1]*11);g=strip(a,b,3.6);p.update(斜坡=R2(g),斜坡坡度=.12,坡脚高=70.2,坡顶高=68.9,坡长=11,家=1750,车种类和位置=[['van',9357.0,6970.9]]);chk('1750 坡',g);chk('1750 平台',Polygon(p['平台']))
# 1873
p=at((9421.9,7311.8));flat(p,57.5);u=(math.cos(-.769),math.sin(-.769));a=(9421.9+u[0]*2.6,7311.8+u[1]*2.6);e=(a[0]+u[0]*9,a[1]+u[1]*9);g=strip(a,e,3.6);p.update(斜坡=R2(g),斜坡坡度=.1,坡脚高=56.6,坡顶高=57.5,坡长=9,家=1873,四周='靠围栏那边用石墙托住，最高约 2 米，加栏杆');chk('1873',g);k1=e
rw=min(((x.distance(Point(e)),k) for k in('w','m') for x in ([y for v in W['surf'][k].values() for y in v] if isinstance(W['surf'][k],dict) else W['surf'][k])),default=0);print('街边离人行道',rw)
# 1510
p=at((8613.3,7677.0));q=Polygon(p['平台']);flat(p,51.0);p.update(坡脚高=50.4,坡顶高=51.0,坡长=5,斜坡坡度=.12,家=1510,四周='后半放垃圾箱的地方保持原来的高，中间一道约 1.3 米的石墙，加栏杆和一段台阶')
# 2271
p=at((8691.8,7653.7));a=(8680.1,7641.2);b=(a[0]+.92*14,a[1]-.39*14);g=strip(a,b,3.6);flat(p,45.5);p.update(斜坡=R2(g),斜坡坡度=.12,坡脚高=47.2,坡顶高=45.5,坡长=14,家=2271,四周='坡的两边做矮石墙；坡下来以后走院子的平地到车位');chk('2271',g)
dump(f,D)
# 放低的路边、垃圾车掉头
new=[('dropk',9359.5,6988.2,math.atan2(17.3,2.5),1.05),('dropk',k1[0],k1[1],-.769,1.05)]
k=min((k for k,p in enumerate(W['pts']) if p[0]=='gtruck'),key=lambda k:math.dist(W['pts'][k][1:3],(8613.3,7677)));o=W['pts'][k];W['pts'][k]=(o[0],o[1],o[2],o[3]+math.pi,*o[4:]);W['pts']+=new;pickle.dump(G,open('g6.pkl','wb'))
f=P+'地图/小物件.geojson';F=json.load(open(f))
for q in F['features']:
    if q['properties']['kind']=='gtruck' and math.dist(q['geometry']['coordinates'][:2],o[1:3])<.2:q['properties']['angle']=round(o[3]+math.pi,3);print('垃圾车掉头')
for n in new:F['features'].append(dict(type='Feature',properties=dict(kind=n[0],angle=round(n[3],3),scale=n[4]),geometry=dict(type='Point',coordinates=[round(n[1],2),round(n[2],2)])))
dump(f,F)
