# 正门一出来就撞上围栏的家：门前开 1.2 米口；白鹤城小巷里的灯笼挪到路边。地图状态写进 make374（gaps.json），Codex 文件夹直接改。只跑一次
import pickle,math,json,glob
from shapely.geometry import *;from shapely.strtree import STRtree
C='/home/user/little-leaf/docs/design/world/codex/';s=pickle.load(open('/tmp/bt/w374.pkl','rb'));F=('fence','hedge','lowwall','whitewall','mudwall','stonewall')
L=[l for l in s['lines'] if l['k'] in F];t=STRtree([l['l'] for l in L])
W=[a['g'] for a in s['areas'] if a['k'] in('walk','pkwalk')]+[r['l'].buffer((r.get('w') or 2)/2+.3) for r in s['roads'] if not r.get('tn')]
S=s['surf'];
for k in S:
    v=S[k]
    for x in (v.values() if isinstance(v,dict) else v if isinstance(v,(list,tuple)) else [v]):
        for g in (x if isinstance(x,(list,tuple)) else [x]):
            if hasattr(g,'geom_type') and 'olygon' in g.geom_type:W.append(g)
wt=STRtree(W);out=[];skip=0
for i,b in enumerate(s['blds']):
    d,a=b.get('door'),b.get('dr')
    if not d or not a or b['k'] in('ware','footbridge'):continue
    u=(math.cos(a[0]),math.sin(a[0]));P=lambda t:(d[0]+u[0]*t,d[1]+u[1]*t);z=LineString([P(.2),P(1.25)])
    if not any(L[int(k)]['l'].intersects(z) for k in t.query(z)):continue
    if not any(len(wt.query(Point(P(q)),predicate='within')) for q in(1.4,2,2.6)):skip+=1;continue
    out.append((i,[list(P(-.1)),list(P(1.7))]))
print('开口',len(out),'外面不是路',skip,[o[0] for o in out])
Z=[LineString(o[1]).buffer(.6,cap_style=2) for o in out];zt=STRtree(Z);cars=0
rd=[r for r in s['roads'] if r['l'].distance(Point(25500,11800))<700];lan=[]
for p in s['pts']:
    if p[0]=='lantern' and 25390<p[1]<25770 and 11630<p[2]<11980:
        for r in rd:
            q=Point(p[1:3]);h=(r.get('w') or 2)/2;D=r['l'].distance(q)
            if r['c'] not in('path','foot','steps') and D<h+.05:
                e=r['l'].interpolate(r['l'].project(q));m=h+.35;n=(e.x+(q.x-e.x)*m/D,e.y+(q.y-e.y)*m/D);lan.append(([p[1],p[2]],[round(v,2) for v in n]));break
print('灯笼',len(lan))
json.dump({'口':[o[1] for o in out],'灯笼':lan},open('/mnt/project-files/story/给Codex/w374/gaps.json','w'))
n=m=0
for f in glob.glob(C+'*/地图/线状物.geojson')+glob.glob(C+'城外/格子/*/线状物.geojson'):
    J=json.load(open(f));o=[];ch=0
    for q in J['features']:
        g=shape(q['geometry']);k=[int(i) for i in zt.query(g,predicate='intersects')] if q['properties']['kind'] in F else []
        if not k:o.append(q);continue
        ch+=1
        for i in k:g=g.difference(Z[i])
        for x in getattr(g,'geoms',[g]):
            if x.length>.25:o.append({**q,'geometry':{'type':'LineString','coordinates':[[round(a,2),round(b,2)] for a,b in x.coords]}})
    if ch:J['features']=o;open(f,'w').write(json.dumps(J,ensure_ascii=False,separators=(',',':')));n+=ch
f=C+'白鹤城/地图/小物件.geojson';J=json.load(open(f))
for q in J['features']:
    if q['properties']['kind']=='lantern':
        for a,b in lan:
            if math.dist(q['geometry']['coordinates'][:2],a)<.05:q['geometry']['coordinates'][:2]=b;m+=1
open(f,'w').write(json.dumps(J,ensure_ascii=False,separators=(',',':')));print('文件夹 围栏',n,'灯笼',m)
