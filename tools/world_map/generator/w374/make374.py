# g6 + 文件夹里后来改的(resid.py, merge.py -> g7.pkl) + 发电、月台、车库 -> /tmp/bt/w374.pkl
import pickle,json,math,glob,collections
from shapely.geometry import *;from shapely.affinity import translate
C='/home/user/little-leaf/docs/design/world/codex/';V='/mnt/project-files/story/发电设计/给Codex/'
s=pickle.load(open('/tmp/bt/w373.pkl','rb'));W=pickle.load(open('/tmp/xk/g8.pkl','rb'))['W'];g6=pickle.load(open('/tmp/xk/g6.pkl','rb'))['W']
B=W['blds'];assert sorted(B)==list(range(len(s['blds']))),(len(B),len(s['blds']))
# 月台
new=[x for x in pickle.load(open('/mnt/project-files/story/地图制作资料/火车加宽/现在用的/plat.pkl','rb')) if isinstance(x,dict)][0]
pl=[dict(a) for a in g6['areas'] if a['k']=='platform'];c=0
for i,g in new.items():
    for a in pl:
        if a['g'].equals(s['areas'][i]['g']):a['g']=g;c+=1;break
W['areas']=[a for a in W['areas'] if a['k']!='platform']+pl;print('月台',c,len(pl))
# 房子
H={}
for f in glob.glob(C+'*/地图/房子.geojson')+glob.glob(C+'城外/格子/*/房子.geojson'):
    for q in json.load(open(f))['features']:H[q['properties']['id']]=q
for i in(1966,1972,1975,1978,17336,2275):
    b=B[i]=dict(B[i]);h=H[i];g=Polygon(h['geometry']['coordinates'][0]);q=h['properties'];dx=g.centroid.x-b['g'].centroid.x;dy=g.centroid.y-b['g'].centroid.y
    if i==17336:
        b['parts']=[(p['x'],p['y'],p['w'],p['d'],p['angle'],p['roof'],p['color']) for p in q['parts']];b['g']=g;b['door']=tuple(q['door']);b['dr']=(-math.pi/2,b['dr'][1])
    else:
        b['parts']=[(p[0]+dx,p[1]+dy,*p[2:]) for p in b['parts']];b['g']=translate(b['g'],dx,dy)
        if b.get('door'):b['door']=(b['door'][0]+dx,b['door'][1]+dy)
    print(i,b['n'],round(dx,2),round(dy,2),b.get('deco') and len(b['deco']),round(b['g'].symmetric_difference(g).area,1))
# 发电
J=json.load(open(V+'太阳能场/每排位置.json'));pos=[(p[0],p[2]) for p in J['p']];ang=json.load(open(V+'太阳能场/排和平台.json'))['角']
hull=MultiPoint(pos).convex_hull.buffer(40);P=W['pts'];n=len(P)
P=[p for p in P if not(p[0]=='solarrow' and hull.contains(Point(p[1],p[2])))];print('板 拿掉',n-len(P),'放',len(pos));P+=[('solarrow',x,y,ang,1) for x,y in pos]
off=json.load(open(V+'云影水坝/拿掉的东西.json'));K=collections.Counter();Q=[]
for p in P:
    if 8980<p[1]<9200 and 4330<p[2]<4470 and any(math.hypot(p[1]-x,p[2]-y)<1.2 for x,y in off):K[p[0]]+=1
    else:Q.append(p)
print('水坝 拿掉',K);W['pts']=Q
line=LineString([p[:2] for p in json.load(open(V+'云影水坝/新小路.json'))])
W['roads'].append({'c':'path','n':None,'l':line,'w':2.4,'br':[],'tn':[],'bt':[],'ov':[],'oa':[],'un':[]})
W['lines']=[{k:v for k,v in l.items() if v is not None} for l in W['lines'] if l['k']!='gone374'];W['areas']=[{k:v for k,v in a.items() if k!='a' or v is not None} for a in W['areas']]
s['blds']=[B[i] for i in range(len(B))]
for k in('areas','pts','lines','surf','roads','rails','pois'):s[k]=W[k]
print({k:len(s[k]) for k in('blds','areas','pts','lines','roads','rails','pois')})
pickle.dump(s,open('/tmp/bt/w374.pkl','wb'))
# 灯河两岸栏杆和四处石阶；停在灯河港电车库屋里的电车不画在屋顶上
cw=[a['g'] for a in s['areas'] if a['k']=='canalw' and a['g'].contains(Point(23600,13145))][0]
ring=cw.buffer(.8,join_style=2).exterior;zone=Polygon([(23412,13150),(23600,13080),(23955,12980),(23955,13110),(23600,13220),(23412,13290)])
br=[r['l'].buffer(r['w']/2+2.2) for r in s['roads'] if r['l'].intersects(cw)]
st=json.load(open('/mnt/project-files/story/夜光/灯河步道_石阶.json'))['石阶'];l=ring.intersection(zone)
from shapely.ops import unary_union,linemerge
from shapely.geometry.polygon import orient
l=l.difference(unary_union(br));N=[]
for q in st:
    a,b=q['上口'],q['往下走的方向'];d=math.hypot(b[0]-a[0],b[1]-a[1]);u=((b[0]-a[0])/d,(b[1]-a[1])/d);n=sum(q['三段各几级'])*.3+1.3*2+2.6
    l=l.difference(LineString([a,(a[0]+u[0]*1.6,a[1]+u[1]*1.6)]).buffer(1.6,cap_style=2))
    e=cw.exterior;p0=e.project(Point(a));P=e.interpolate(p0);w=(-u[1],u[0])
    if not cw.contains(Point(P.x+w[0]*1,P.y+w[1]*1)):w=(-w[0],-w[1])
    k=lambda t,o:(P.x+u[0]*t+w[0]*o,P.y+u[1]*t+w[1]*o)
    s['areas'].append({'k':'step','g':Polygon([k(0,0),k(n,0),k(n,1.5),k(0,1.5)]),'pri':3.6,'a':math.atan2(u[1],u[0])});print(q['名'],round(P.distance(Point(a)),2),round(n,1))
l=linemerge(l) if l.geom_type!='LineString' else l
for g in getattr(l,'geoms',[l]):
    if g.length>4:s['lines'].append({'k':'fence','l':g});N.append(round(g.length))
print('栏杆',N);s['pts']=[p for p in s['pts'] if not(p[0]=='tramcar' and math.dist(p[1:3],(24444.85,13421))<1)]
pickle.dump(s,open('/tmp/bt/w374.pkl','wb'))
import os
if os.path.exists('/mnt/project-files/story/给Codex/w374/gaps.json'):
    j=json.load(open('/mnt/project-files/story/给Codex/w374/gaps.json'));Z=[LineString(o).buffer(.6,cap_style=2) for o in j['口']]
    from shapely.strtree import STRtree
    zt=STRtree(Z);o=[]
    for l in s['lines']:
        k=zt.query(l['l'],predicate='intersects') if l['k'] in('fence','hedge','lowwall','whitewall','mudwall','stonewall') else []
        if not len(k):o.append(l);continue
        g=l['l']
        for i in k:g=g.difference(Z[int(i)])
        o+=[{**l,'l':x} for x in getattr(g,'geoms',[g]) if x.length>.25]
    s['lines']=o
    for a,b in j['灯笼']:
        for i,p in enumerate(s['pts']):
            if p[0]=='lantern' and math.dist(p[1:3],a)<.05:s['pts'][i]=(p[0],*b,*p[3:])
    pickle.dump(s,open('/tmp/bt/w374.pkl','wb'));print('口和灯笼',len(Z),len(j['灯笼']))
    s['pts']=[p for p in s['pts'] if not(p[0]=='bgate' and any(math.dist(p[1:3],k)<.3 for k in j.get('小门',[])))]
    pickle.dump(s,open('/tmp/bt/w374.pkl','wb'))
