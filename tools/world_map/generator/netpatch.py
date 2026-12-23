# bus lines learn their terminal bay and their halt at a rest stop: net0.json + hubs.json -> site/net.json
import json,math,collections
from shapely.geometry import LineString,Point
n=json.load(open('/tmp/h/net0.json'));h=json.load(open('/tmp/h/hubs.json'));T={q['名']:q for q in h['巴士总站']};bay=collections.Counter();halts=collections.defaultdict(list)
def term(s):
    N=n['nodes'][s];b=min(T.values(),key=lambda q:math.dist((q['x'],q['y']),N[1:3]));return b if math.dist((b['x'],b['y']),N[1:3])<1100 and (b['地区']==N[4] or math.dist((b['x'],b['y']),N[1:3])<600) else None
for l in n['lines']:
    if l['m']!='bus': continue
    for s,k in((l['s'][0],'tm'),(l['s'][-1],'te')):
        b=term(s)
        if b and not(k=='te' and l.get('loop')): bay[b['名']]+=1;l[k]=[b['名'],(bay[b['名']]-1)%b['月台']+1]
    best=None
    for i,p in enumerate(l['p']):
        if len(p)<4: continue
        g=LineString(list(zip(p[::2],p[1::2])))
        for q in h['长途休息站']:
            d=g.distance(Point(q['x'],q['y']))
            if d<130 and (best is None or d<best[0]): best=(d,i,q['名'])
    if best:
        m=12 if l['no']=='21' else 5;l['rs']=[best[2],best[1],m];l['t']=[t+(m if j>best[1] else 0) for j,t in enumerate(l['t'])];halts[best[2]].append(dict(线=l['no']+' '+l['n'],停几分钟=m))
# buses go round the rings, not through the garden in the middle: keep left, so clockwise as seen on the map
def rings(p):
    global _nr
    q=list(zip(p[::2],p[1::2]));hit=False
    for c in _rb:
        C=(c['x'],c['y']);R=c['半径'];D=Point(C).buffer(R+.6,48);g=LineString(q) if len(q)>1 else None
        if g is None or g.distance(Point(C))>R-1.5: continue
        i=g.intersection(D);i=max(getattr(i,'geoms',[i]),key=lambda u:u.length);a,b=g.project(Point(i.coords[0])),g.project(Point(i.coords[-1]))
        if a>b: a,b=b,a
        if a<1 or b>g.length-1: continue
        A,B=g.interpolate(a),g.interpolate(b);x,y=(math.atan2(P.y-C[1],P.x-C[0]) for P in(A,B));sw=(y-x)%math.tau;m=max(3,int(sw*R/4));L=[(C[0]+R*math.cos(x+sw*k/m),C[1]+R*math.sin(x+sw*k/m)) for k in range(m+1)]
        d=[g.project(Point(z)) for z in q];q=[z for z,e in zip(q,d) if e<a-2]+L+[z for z,e in zip(q,d) if e>b+2];hit=True
    if hit: _nr+=1
    return [round(v,1) for z in q for v in z] if hit else p
import os
_rb=json.load(open('/tmp/h/roundabouts.json')) if os.path.exists('/tmp/h/roundabouts.json') else [];_nr=0
for l in n['lines']:
    if l['m']=='bus': l['p']=[rings(p) if len(p)>3 else p for p in l['p']]
print('bus stretches led round a ring',_nr)
json.dump(n,open('/tmp/h/site/net.json','w'),ensure_ascii=False,separators=(',',':'))
for q in h['长途休息站']: q.pop('巴士停几分钟',None);q['停靠的巴士']=halts.get(q['名'],[]);q['说明'] if q['停靠的巴士'] else q.update(巴士说明='没有固定班车，给货车、包车和自己开车的人用')
for q in h['巴士总站']: q['在这里始发或终到']=[l['no']+' '+l['n']+f"（{l[k][1]} 号月台）" for l in n['lines'] for k in('tm','te') if l.get(k) and l[k][0]==q['名']]
json.dump(h,open('/tmp/h/hubs.json','w'),ensure_ascii=False,indent=1);print('bus lines with a bay',sum(1 for l in n['lines'] if 'tm' in l or 'te' in l),'halts',{k:len(v) for k,v in halts.items()})
