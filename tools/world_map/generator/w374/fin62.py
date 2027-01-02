import json,math,pickle,csv
from shapely.geometry import *
C='/home/user/little-leaf/docs/design/world/codex/';P=C+'小叶镇/地图/'
dump=lambda f,d:open(f,'w').write(json.dumps(d,ensure_ascii=False,separators=(',',':')))
G=pickle.load(open('g6.pkl','rb'));W=G['W'];PT=W['pts'];u=(math.cos(-.769),math.sin(-.769))
F=json.load(open(P+'小物件.geojson'))
def mv(k,a,b):
    for i,p in enumerate(PT):
        if p[0]==k and math.dist(p[1:3],a)<.2:PT[i]=(p[0],*b,*p[3:])
    for q in F['features']:
        if q['properties']['kind']==k and math.dist(q['geometry']['coordinates'][:2],a)<.2:q['geometry']['coordinates'][:2]=[round(b[0],2),round(b[1],2)];print('挪',k)
mv('bench',(8692.7,7636.8),(8693.6,7633.4));e0=(9421.9+u[0]*11.6,7311.8+u[1]*11.6);e1=(e0[0]+u[0]*2.6,e0[1]+u[1]*2.6);mv('dropk',e0,e1)
dump(P+'小物件.geojson',F);pickle.dump(G,open('g6.pkl','wb'))
f=C+'共用/停车的地方/停车平台/小叶镇.json';D=json.load(open(f));p=next(p for p in D['平台'] if p.get('家')==1873);a=(9421.9+u[0]*2.6,7311.8+u[1]*2.6);p.update(斜坡=[[round(x,2),round(y,2)] for x,y in LineString([a,e1]).buffer(1.8,cap_style=2).exterior.coords[:-1]],坡长=11.6,斜坡坡度=.078);dump(f,D)
# 从写好的文件里再查一次
F=F['features'];L=[(shape(f['geometry']),f['properties']['kind']) for f in json.load(open(P+'线状物.geojson'))['features'] if f['properties']['kind'] in('fence','hedge','lowwall','whitewall','mudwall')]
H=[(shape(f['geometry']).buffer(0),f['properties']['id']) for f in json.load(open(P+'房子.geojson'))['features']]
pt=[(f['properties']['kind'],*f['geometry']['coordinates'][:2],f['properties'].get('angle',0),f['properties'].get('scale',1)) for f in F if f['geometry']['type']=='Point']
soft={'dropk','dropw','round','cgate','tuft','tactile','grate','bstep'};n=0
for p in D['平台']:
    if '大门' not in p:continue
    n+=1;g=p['大门'];u=p['朝路'];car=min((q for q in pt if q[0][:3]=='car' and q[0] not in('cart','cartons')),key=lambda q:min(math.dist(q[1:3],t[1:3]) for t in p['车种类和位置']) if 0 else math.dist(q[1:3],p['中心']))
    a=car[3];rc=Polygon([(car[1]+x*math.cos(a)-y*math.sin(a),car[2]+x*math.sin(a)+y*math.cos(a)) for x,y in((-2.1,-.88),(2.1,-.88),(2.1,.88),(-2.1,.88))])
    way=LineString([(car[1],car[2]),g,(g[0]+u[0]*1.5,g[1]+u[1]*1.5)]).buffer(1.15,cap_style=2)
    r=[]
    for l,k in L:
        if l.intersects(rc):r.append('车压'+k)
        x=l.intersection(way).length
        if x>.15:r.append(f'路上{k}{x:.1f}')
    for h,i in H:
        if h.intersects(rc):r.append(f'车压房{i}')
        if h.intersection(way).area>.02:r.append(f'路上房{i} {h.intersection(way).area:.2f}')
    gt=[q for q in pt if q[0][:5]=='cgate' and math.dist(q[1:3],g)<4]
    if len(gt)!=1:r.append(f'门 {len(gt)}')
    for q in pt:
        if way.contains(Point(q[1:3])) and q is not car and q[0][:5] not in('cgate','dropk') and q[0] not in soft:r.append('路上有'+q[0])
    if r:print(p['家'],r)
print('查了',n)
