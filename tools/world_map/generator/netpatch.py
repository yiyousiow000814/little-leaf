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
_mini=[dict(x=z[0],y=z[1],半径=(z[2]+z[3])/2) for z in __import__('pickle').load(open('/tmp/h/world.pkl','rb')).get('mini',[])];_rb+=_mini
# a stop whose sign would stand in the garden of a small ring stands where the buses halt, before the ring
_PT=[p for p in __import__('pickle').load(open('/tmp/h/world.pkl','rb'))['pts'] if p[0]=='busbox']
for si,q in enumerate(n['nodes']):
    c=next((c for c in _mini if q[3]=='b' and math.dist(q[1:3],(c['x'],c['y']))<c['半径']+3),None)
    b=min(_PT,key=lambda p:math.dist(p[1:3],q[1:3])) if c else None
    if not c or math.dist(b[1:3],q[1:3])>60: continue
    print('stop moved out of a ring',q[0],q[1:3],'to',b[1:3]);q[1],q[2]=round(b[1]),round(b[2])
    for l in n['lines']:
        for i,s in enumerate(l['s']):
            if s!=si or l['m']!='bus': continue
            A=l['p'][i-1] if i else None;B=l['p'][i] if i<len(l['p']) else None;z=list(zip((A or [])[::2],(A or [])[1::2]))+list(zip((B or [])[::2],(B or [])[1::2]));g=LineString(z);d=g.project(Point(q[1],q[2]));m=g.interpolate(d);e=[g.project(Point(k)) for k in z]
            if A is None or B is None: continue
            l['p'][i-1]=[round(v,1) for k,u in zip(z,e) if u<d-1 for v in k]+[round(m.x,1),round(m.y,1)];l['p'][i]=[round(m.x,1),round(m.y,1)]+[round(v,1) for k,u in zip(z,e) if u>d+1 for v in k]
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
# a bus turns a corner in a curve: where two short pieces of a line meet at an angle the corner is cut twice
import json as _j,math as _m
_d=_j.load(open('/tmp/h/site/net.json'));_n=0
for _l in _d['lines']:
    if _l['m']!='bus': continue
    for _i,_p in enumerate(_l['p']):
        for _t in range(2):
            q=list(zip(_p[::2],_p[1::2]));o=q[:1];ch=0
            for a,b,c in zip(q,q[1:],q[2:]):
                u=_m.dist(a,b);v=_m.dist(b,c);w=abs((_m.atan2(c[1]-b[1],c[0]-b[0])-_m.atan2(b[1]-a[1],b[0]-a[0])+_m.pi)%(2*_m.pi)-_m.pi)
                if .6<w<2.2 and u>1.5 and v>1.5:
                    e,f=min(.34*u,9),min(.34*v,9);o+=[(round(b[0]+(a[0]-b[0])*e/u,1),round(b[1]+(a[1]-b[1])*e/u,1)),(round(b[0]+(c[0]-b[0])*f/v,1),round(b[1]+(c[1]-b[1])*f/v,1))];ch=1;_n+=1
                else: o.append(b)
            o+=q[-1:]
            if not ch: break
            _p=[w for z in o for w in z]
        _l['p'][_i]=_p
_j.dump(_d,open('/tmp/h/site/net.json','w'),ensure_ascii=False,separators=(',',':'));print('bus corners rounded',_n)
# 灯河港, 站前坡: the lines take the new way through the junction (list49). A tram stop on the map stands where its shelter is.
import pickle as _pk2,heapq as _hq
from shapely.geometry import LineString as _LS,Point as _Pt,box as _bx
_d=_j.load(open('/tmp/h/site/net.json'));_w=_pk2.load(open('/tmp/h/world.pkl','rb'));_Z=_bx(24140,13215,24312,13392);_R=[r['l'] for r in _w['roads'] if r['c'] in('hw','main','street','rural') and r['l'].intersects(_Z)];_G={}
for _l in _R:
    _q=[(round(_l.interpolate(s).x,1),round(_l.interpolate(s).y,1)) for s in [i*2. for i in range(int(_l.length/2)+1)]+[_l.length] if _Z.buffer(30).contains(_l.interpolate(s))]
    for a,b in zip(_q,_q[1:]):
        if a!=b and math.dist(a,b)<5: _G.setdefault(a,{})[b]=math.dist(a,b);_G.setdefault(b,{})[a]=math.dist(a,b)
for _l in _R:                                    # ends join what they run into
    for e in(0,-1):
        a=(round(_l.coords[e][0],1),round(_l.coords[e][1],1))
        if a in _G:
            for b in list(_G):
                if a!=b and math.dist(a,b)<2.6: _G[a][b]=_G[b][a]=math.dist(a,b)
def _way(a,b):
    D={a:0};P={};h=[(0,a)]
    while h:
        d,u=_hq.heappop(h)
        if u==b: break
        if d>D[u]: continue
        for v,w in _G[u].items():
            if d+w<D.get(v,9e9): D[v]=d+w;P[v]=u;_hq.heappush(h,(d+w,v))
    if b not in D: return None
    o=[b]
    while o[-1]!=a: o.append(P[o[-1]])
    return o[::-1]
_nr=lambda p:min(_G,key=lambda q:math.dist(p,q));_n=0;_B=_bx(24186,13268,24304,13384)
for _l in _d['lines']:
    if _l['m'] not in('bus','tram'): continue
    for _i,_p in enumerate(_l['p']):
        q=list(zip(_p[::2],_p[1::2]))
        if len(q)<2 or not _LS(q).intersects(_B): continue
        g=_LS(q);z=[g.interpolate(s) for s in [i*2. for i in range(int(g.length/2)+1)]+[g.length]];ins=[k for k,p in enumerate(z) if _B.contains(p)]
        if not ins: continue
        a,b=ins[0],ins[-1];s=_way(_nr((z[a].x,z[a].y)),_nr((z[b].x,z[b].y)))
        if not s or len(s)<2: continue
        s=list(_LS(s).simplify(.3).coords);pre=[c for c in q if g.project(_Pt(c))<a*2-1];post=[c for c in q if g.project(_Pt(c))>min(b*2,g.length)+1];_l['p'][_i]=[round(v,1) for c in pre+s+post for v in c];_n+=1
_sh=[p for p in _w['pts'] if p[0]=='bs_tram'];_m=0
for v in (_d['nodes'].values() if isinstance(_d['nodes'],dict) else _d['nodes']):
    if v[3]!='t' or not _sh: continue
    p=min(_sh,key=lambda p:math.dist(p[1:3],v[1:3]));e=math.dist(p[1:3],v[1:3])
    if v[0]=='站前坡': p=min(_sh,key=lambda p:math.dist(p[1:3],(24285,13311)));e=20
    if e<45:
        n_=(p[1]-math.sin(p[3])*-5.6,p[2]+math.cos(p[3])*-5.6);n2=(p[1]+math.sin(p[3])*-5.6,p[2]-math.cos(p[3])*-5.6);v[1:3]=[round(z) for z in min((n_,n2),key=lambda z:min((r['l'].distance(_Pt(z)) for r in _w['roads'] if r['l'].distance(_Pt(z))<14),default=99))];_m+=1
_bb=[p for p in _w['pts'] if p[0]=='busbox']
for v in (_d['nodes'].values() if isinstance(_d['nodes'],dict) else _d['nodes']):          # a stop stands where its painted place is
    if 'b' in v[3] and _bx(24200,13260,24312,13392).contains(_Pt(v[1:3])):
        q=[p for p in _bb if math.dist(p[1:3],v[1:3])<34]
        if len(q)>1: q=sorted(q,key=lambda p:math.dist(p[1:3],v[1:3]))[:2];v[1:3]=[round((q[0][1]+q[1][1])/2),round((q[0][2]+q[1][2])/2)]
_t=next(l for l in _d['lines'] if l.get('no')=='T1');_T9=_w['tram49'];_N=_d['nodes'];_ar=[(24169.4+20.3*math.cos(x),13250.7+20.3*math.sin(x)) for x in [math.atan2(_T9['main'][-1][1]-13250.7,_T9['main'][-1][0]-24169.4)*(1-i/12)+(math.atan2(_T9['west'][0][1]-13250.7,_T9['west'][0][0]-24169.4))*(i/12) for i in range(1,12)]]
_a=[c for c in zip(_t['p'][0][::2],_t['p'][0][1::2]) if c[0]>24264]+[c for c in _T9['main'] if c[0]<24264]+_ar+list(_T9['west']);_g=_LS(_a);_v=_N[_t['s'][1]];_c=_g.project(_Pt(_v[1:3]));_t['p'][0]=[round(z,1) for c in [c for c in _a if _g.project(_Pt(c))<_c]+[_g.interpolate(_c).coords[0]] for z in c];_t['p'][1]=[round(z,1) for c in [_g.interpolate(_c).coords[0]]+[c for c in _a if _g.project(_Pt(c))>_c] for z in c]
_j.dump(_d,open('/tmp/h/site/net.json','w'),ensure_ascii=False,separators=(',',':'));print('lines at 站前坡',_n,'tram stops at their shelters',_m,'T1',_v[0],len(_t['p'][0])//2,len(_t['p'][1])//2)
