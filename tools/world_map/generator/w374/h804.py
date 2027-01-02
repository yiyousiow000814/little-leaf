import json,math,pickle
from shapely.geometry import *
P='/home/user/little-leaf/docs/design/world/codex/小叶镇/地图/线状物.geojson'
G=pickle.load(open('g6.pkl','rb'));W=G['W'];g=min((p for p in W['pts'] if p[0][:5]=='cgate'),key=lambda p:math.dist(p[1:3],(8936.5,6798.7)));print(g)
e=(math.cos(g[3]),math.sin(g[3]));LN=W['lines'];near=[l for l in LN if l['k']=='hedge' and l['l'].distance(Point(g[1:3]))<4];print([(round(l['l'].length,2),[(round(x,2),round(y,2)) for x,y in l['l'].coords]) for l in near])
sm=[l for l in near if l['l'].length<1.2]
posts=[(g[1]+s*1.78*e[0],g[2]+s*1.78*e[1]) for s in(-1,1)]
big=[l for l in near if l['l'].length>=1.2];new=[]
for q in posts:
    E=[z for l in big for z in(l['l'].coords[0],l['l'].coords[-1])];z=min(E,key=lambda z:math.dist(z,q));d=math.dist(z,q);print('柱到围栏',round(d,2))
    if .15<d<2:new.append(LineString([q,z]))
F=json.load(open(P));n0=len(F['features']);pr=next(f['properties'] for f in F['features'] if f['properties']['kind']=='hedge')
F['features']=[f for f in F['features'] if not(f['properties']['kind']=='hedge' and any(shape(f['geometry']).hausdorff_distance(l['l'])<.03 for l in sm))];print(n0,len(F['features']))
for l in sm:LN.remove(l)
for l in new:LN.append(dict(k='hedge',l=l));F['features'].append(dict(type='Feature',properties=dict(pr),geometry=dict(type='LineString',coordinates=[[round(x,2),round(y,2)] for x,y in l.coords])))
open(P,'w').write(json.dumps(F,ensure_ascii=False,separators=(',',':')));pickle.dump(G,open('g6.pkl','wb'))
