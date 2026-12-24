# bus lines learn their terminal bay and their halt at a rest stop: net0.json + hubs.json -> site/net.json
import json,math,collections
from shapely.geometry import LineString,Point
n=json.load(open('/tmp/h/net1.json'));h=json.load(open('/tmp/h/hubs.json'));T={q['名']:q for q in h['巴士总站']};bay=collections.Counter();halts=collections.defaultdict(list)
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
# a line that only passes through a town calls at its terminal too, when a stop of that town lies near; terminals that no line starts from get their lines this way
via=collections.defaultdict(list)
for l in n['lines']:
    if l['m']!='bus': continue
    for q in T.values():
        if any(l.get(k) and l[k][0]==q['名'] for k in('tm','te')): continue
        d=min((math.dist((q['x'],q['y']),n['nodes'][s][1:3]) for s in l['s'] if n['nodes'][s][4]==q['地区']),default=9e9)
        if d<1500: bay[q['名']]+=1;b_=(bay[q['名']]-1)%q['月台']+1;l.setdefault('tv',[]).append([q['名'],b_]);via[q['名']].append(f"{l['no']} {l['n']}（{b_} 号月台）")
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
# the ferries of the traffic view sail the very lines the map shows
import pickle as _pk
_F={l['n']:[(round(x,1),round(y,1)) for x,y in l['l'].coords] for l in _pk.load(open('/tmp/h/world.pkl','rb'))['seaways'] if l['k']=='ferry'};_IN=[k for k in _F if str(k).startswith('内海线')];_nf=0
for l in n['lines']:
    if l['m']!='ferry': continue
    c=[_F[l['n']]] if l['n'] in _F else [_F[k] for k in _IN] if '内海' in l['n'] and len(_IN)==len(l['p']) else None
    if c is None: print('no sea line for',l['n']);continue
    if len(c)>1:                                             # each leg takes the sea line between the same two piers, whatever the order
        _e=lambda p,q:min(math.dist((p[0],p[1]),q[0])+math.dist((p[-2],p[-1]),q[-1]),math.dist((p[0],p[1]),q[-1])+math.dist((p[-2],p[-1]),q[0]))
        c=[min(c,key=lambda q:_e(p,q)) for p in l['p']]
    for i,(p,q) in enumerate(zip(l['p'],c)):
        a_,b_=(p[0],p[1]),(p[-2],p[-1]);q=q if math.dist(a_,q[0])+math.dist(b_,q[-1])<=math.dist(a_,q[-1])+math.dist(b_,q[0]) else q[::-1];l['p'][i]=[v for z in q for v in z];_nf+=1
print('ferry stretches as on the map',_nf)
# the sign of a ferry stop stands on the pier, not on the water beside it
from shapely.geometry import Point as _P
from shapely.ops import nearest_points as _np,unary_union as _uu
_PI=_uu([a['g'].buffer(0) for a in _pk.load(open('/tmp/h/world.pkl','rb'))['areas'] if a['k'] in('pier','deck','quay','mole')]);_ns=0
for q in n['nodes']:
    if 'f' in q[3]:
        d=_PI.distance(_P(q[1],q[2]))
        if 3<d<60: z=_np(_PI,_P(q[1],q[2]))[0];w=1+2/d;q[1],q[2]=round(q[1]+(z.x-q[1])*w),round(q[2]+(z.y-q[2])*w);_ns+=1
_EN=[(p[i],p[i+1]) for l in n['lines'] if l['m']=='ferry' for p in l['p'] for i in(0,len(p)-2)]
for q in n['nodes']:                                         # and there at the very berth of the ship
    if q[3]=='f':
        e=min(_EN,key=lambda e:math.dist(e,q[1:3]));z=_np(_PI,_P(e))[0]
        if math.dist(e,q[1:3])<70 and z.distance(_P(e))<25: q[1],q[2]=round(z.x),round(z.y);_ns+=1
print('ferry signs set on their pier',_ns)
# ---- a bus never drives a few metres past a corner and back, and rounds a fork instead of folding there
def _bend(a,b,c): return math.remainder(math.atan2(c[1]-b[1],c[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0]),2*math.pi)
def _off(a,b,c,u,v):                                       # how far the end of the shorter leg lies from the longer one
    (e,f,L)=(a,c,v) if u<v else (c,a,u);return abs((f[0]-b[0])*(e[1]-b[1])-(f[1]-b[1])*(e[0]-b[0]))/(L or 1)
_sp=collections.Counter()
for l in n['lines']:
    if l['m']!='bus': continue
    for _i,p in enumerate(l['p']):
        q=[tuple(v) for v in zip(p[::2],p[1::2])];q=[v for i,v in enumerate(q) if i==0 or v!=q[i-1]];go=True
        while go and len(q)>3:
            go=False
            for i in range(1,len(q)-1):
                a,b,c=q[i-1:i+2];t=abs(_bend(a,b,c));u,v=math.dist(a,b),math.dist(b,c)
                if t>2.2 and min(u,v)<48 and _off(a,b,c,u,v)<4.5:                    # there and back: the shorter leg goes
                    if math.dist(a,c)<1.2 and i+1<len(q)-1: del q[i:i+2]
                    elif math.dist(a,c)<1.2 and i-1>0: del q[i-1:i+1]
                    else: del q[i]
                    _sp['spur']+=1;go=True;break
                if i<len(q)-2:
                    w=_bend(b,c,q[i+2]);t=_bend(a,b,c)
                    if t*w<0 and min(abs(t),abs(w))>.8 and v<20 and min(u,math.dist(c,q[i+2]))>3: q[i:i+2]=[((b[0]+c[0])/2,(b[1]+c[1])/2)];_sp['fold']+=1;go=True;break
        l['p'][_i]=[round(w,1) for v in q for w in v]
print('bus lines smoothed',dict(_sp))
json.dump(n,open('/tmp/h/site/net.json','w'),ensure_ascii=False,separators=(',',':'))
for q in h['长途休息站']: q.pop('巴士停几分钟',None);q['停靠的巴士']=halts.get(q['名'],[]);q['说明'] if q['停靠的巴士'] else q.update(巴士说明='没有固定班车，给货车、包车和自己开车的人用')
for q in h['巴士总站']: q['在这里始发或终到']=[l['no']+' '+l['n']+f"（{l[k][1]} 号月台）" for l in n['lines'] for k in('tm','te') if l.get(k) and l[k][0]==q['名']]
for q in h['巴士总站']: q['经过停靠']=via.get(q['名'],[])
print('terminals without any line',[q['名'] for q in h['巴士总站'] if not q['在这里始发或终到'] and not q['经过停靠']])
json.dump(h,open('/tmp/h/hubs.json','w'),ensure_ascii=False,indent=1);print('bus lines with a bay',sum(1 for l in n['lines'] if 'tm' in l or 'te' in l),'halts',{k:len(v) for k,v in halts.items()})
