import pickle,json,math,collections,os
from shapely.geometry import *;from shapely.strtree import STRtree
G=pickle.load(open('/tmp/xk/g6.pkl','rb'));W=G['W'];D=pickle.load(open('/tmp/xk/resid.pkl','rb'));C='/home/user/little-leaf/docs/design/world/codex/';import glob
K=collections.Counter()
# 点
o,w=D['小物件'];P=W['pts'];grid=collections.defaultdict(list)
for i,p in enumerate(P):grid[round(p[1]),round(p[2])].append(i)
def find(k,x,y,r=.12):
    for a in(-1,0,1):
        for b in(-1,0,1):
            for i in grid.get((round(x)+a,round(y)+b),[]):
                if P[i][0]==k and math.hypot(P[i][1]-x,P[i][2]-y)<r and i not in dead:return i
dead=set();rem=collections.Counter()
for k,a,c in o:
    x,y=json.loads(c)[:2];i=find(k,x,y)
    if i is not None and not any(q[0]==k and abs(json.loads(q[2])[0]-x)<.12 and abs(json.loads(q[2])[1]-y)<.12 for q in ()):dead.add(i);rem[k]+=1
props={}
for f in (glob.glob(C+'*/地图/小物件.geojson')+glob.glob(C+'城外/格子/*/小物件.geojson')):
    for q in json.load(open(f))['features']:
        c=q['geometry']['coordinates'];props[q['properties']['kind'],round(c[0],2),round(c[1],2)]=q['properties']
add=collections.Counter();seen=set()
for k,a,c in w:
    x,y=json.loads(c)[:2];i=find(k,x,y)
    if i is not None:continue
    if (k,round(x,1),round(y,1)) in seen:K['重复']+=1;continue
    seen.add((k,round(x,1),round(y,1)));q=props.get((k,round(x,2),round(y,2)),{});P.append((k,x,y,q.get('angle') or 0,q.get('scale') or 1));add[k]+=1
print('点 去',rem.most_common(30),'\n加',add.most_common(30),K)
W['pts']=[p for i,p in enumerate(P) if i not in dead]
def geo(n,A,g):
    o,w=D[n];t=STRtree([a[g] for a in A]);dd=set();r=collections.Counter();ad=collections.Counter();new=[];pr={}
    for f in (glob.glob(C+'*/地图/'+n+'.geojson')+glob.glob(C+'城外/格子/*/'+n+'.geojson')):
        for q in json.load(open(f))['features']:pr.setdefault(q['properties']['kind'],q['properties'])
    def m(k,s):
        for i in t.query(s.buffer(.2)):
            i=int(i)
            if A[i]['k']==k and i not in dd and abs(A[i][g].length-s.length)<.5+.02*s.length and A[i][g].hausdorff_distance(s)<.25:return i
    sh=lambda c:(Polygon(c[0],c[1:]) if n=='地块' and isinstance(c[0][0][0],(int,float)) else MultiPolygon([(z[0],z[1:]) for z in c]) if n=='地块' else LineString(c) if isinstance(c[0][0],(int,float)) else MultiLineString(c))
    W_=[(k,sh(json.loads(c))) for k,_,c in w];keep=set()
    for k,s in W_:
        i=m(k,s)
        if i is None:new.append((k,s))
        else:keep.add(i)
    dd|=keep;b=[]
    for k,_,c in o:
        s=sh(json.loads(c));i=m(k,s)
        if i is not None:dd.add(i);b.append(i);r[k]+=1
    print(n,'去',dict(r),'加',collections.Counter(k for k,_ in new));return b,new
for n,L,g in(('线状物','lines','l'),('地块','areas','g')):
    b,new=geo(n,W[L],g);b=set(b);ref={}
    for a in W[L]:ref.setdefault(a['k'],{k:v for k,v in a.items() if k not in(g,'k')})
    W[L]=[a for i,a in enumerate(W[L]) if i not in b]
    for k,s in new:
        for x in getattr(s,'geoms',[s]):W[L].append({'k':k,g:x})
    if n=='地块':W[L]=[a for a in W[L] if not(a['k']=='farm' and 28800<a['g'].area<28860 and 't' not in a and sum(1 for z in W[L] if z['k']=='farm' and z['g'].intersection(a['g']).area>20000)>1)]
    else:pass
n=[]
for i in D['房子'][1]:
    for f in (glob.glob(C+'*/地图/房子.geojson')+glob.glob(C+'城外/格子/*/房子.geojson')):pass
H={}
for f in (glob.glob(C+'*/地图/房子.geojson')+glob.glob(C+'城外/格子/*/房子.geojson')):
    for q in json.load(open(f))['features']:H[q['properties']['id']]=q
for i in D['房子'][1]:
    d=shape(H[i]['geometry']).buffer(0).symmetric_difference(W['blds'][i]['g'].buffer(0)).area
    if d>1:n.append((i,round(d,1),W['blds'][i]['k'],H[i]['properties'].get('place')))
print('房子不同',n);pickle.dump(G,open('/tmp/xk/g7.pkl','wb'))
o,w=D['路面'];print([ (json.loads(x[2])[0][0][:2]) for x in list(w)[:12]])
