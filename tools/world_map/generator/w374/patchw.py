# 灯河石阶（石头平台加一段段台阶）和电车库旁的工具架：直接写进 world.json 和 w374.pkl，不必整张重做
import json,pickle,math
from shapely.geometry import *
f='/tmp/h/site/world.json';w=json.load(open(f));s=pickle.load(open('/tmp/bt/w374.pkl','rb'))
K=[k for k in w if isinstance(w[k],list) and 'tools' in w[k]];print(K,[(k,type(v).__name__) for k,v in w.items() if k in('kinds','pk','pt','ptk','gear')])
names=w[K[0]] if K else None
if names is None:
    print({k:str(v)[:80] for k,v in w.items()});raise SystemExit
cw=[a['g'] for a in s['areas'] if a['k']=='canalw' and a['g'].contains(Point(23600,13145))][0];e=cw.exterior;new=[];G=[]
for q in json.load(open('/mnt/project-files/story/夜光/灯河步道_石阶.json'))['石阶']:
    a,b=q['上口'],q['往下走的方向'];d=math.dist(a,b);u=((b[0]-a[0])/d,(b[1]-a[1])/d);P=e.interpolate(e.project(Point(a)));v=(-u[1],u[0])
    if not cw.contains(Point(P.x+v[0]*2,P.y+v[1]*2)):v=(-v[0],-v[1])
    k=lambda t,o:(P.x+u[0]*t+v[0]*o,P.y+u[1]*t+v[1]*o);t=0;T=[];ang=math.atan2(u[1],u[0])-math.pi/2
    for i,c in enumerate(q['三段各几级']):
        L=c*.3;m=max(1,round(L/.84))
        for j in range(m):T.append(('stairs',*k(t+L*(j+.5)/m,1.85),ang,.3))
        t+=L+(1.3 if i<2 else 2.6)
    G.append(Polygon([k(0,1.05),k(t,1.05),k(t,2.65),k(0,2.65)]));new+=T
old=[a for a in s['areas'] if a['k'] in('step','pier','mole') and any(a['g'].distance(g)<1.5 for g in G)];print(len(old),len(new))
s['areas']=[a for a in s['areas'] if a not in old]+[{'k':'mole','g':g,'pri':3.6} for g in G]
R=lambda v:round(v*10)
for a,g in zip(w['areas'][43249:43253],G):
    assert a['k'] in('step','pier','mole');c=[(R(x),R(y)) for x,y in g.exterior.coords[:-1]];a['k']='mole';a.pop('a',None)
    l=[*c[0]];[l.extend((c[i][0]-c[i-1][0],c[i][1]-c[i-1][1])) for i in range(1,4)];a['g']=[[l]]
s['pts']+=new;n=names.index('stairs') if 'stairs' in names else None
if n is None:names.append('stairs');n=len(names)-1
for p in new:w['pts']+=[n,R(p[1]),R(p[2]),round(p[3]%(2*math.pi)*100),30]
i=names.index('tools')
for j in range(0,len(w['pts']),5):
    if w['pts'][j]==i and w['pts'][j+1:j+3]==[244480,134346]:w['pts'][j+1]=244508;print('工具架')
for j,p in enumerate(s['pts']):
    if p[0]=='tools' and math.dist(p[1:3],(24448,13434.6))<.1:s['pts'][j]=(p[0],24450.8,*p[2:])
json.dump(w,open(f,'w'),ensure_ascii=False,separators=(',',':'));pickle.dump(s,open('/tmp/bt/w374.pkl','wb'))
g='/home/user/little-leaf/docs/design/world/codex/灯河港/地图/小物件.geojson';t=open(g).read();assert t.count('[24448.0,13434.6]')<=1;open(g,'w').write(t.replace('[24448.0,13434.6]','[24450.8,13434.6]'))
