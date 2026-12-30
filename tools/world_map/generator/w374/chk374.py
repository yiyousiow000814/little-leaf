# 新旧两版比：新多出来的撞房子、压路、挡门
import pickle,math,collections,sys
from shapely.geometry import *;from shapely.strtree import STRtree
def run(f):
    s=pickle.load(open(f,'rb'));O=collections.defaultdict(set);C=0
    bt=STRtree([b['g'].buffer(-.15) for b in s['blds']]);bg=bt.geometries
    rd=[r['l'].buffer(r['w']/2-.15,cap_style=2) for r in s['roads'] if r['c'] not in('path','foot','steps') and r.get('w') and not r.get('tn')];rt=STRtree(rd)
    from shapely import points
    P=s['pts'];X=points([p[1:3] for p in P]);r=lambda p:(p[0],round(p[1],1),round(p[2],1))
    for n,t in(('点在房子里',bt),('点在车道上',rt)):
        i,j=t.query(X,predicate='within')
        for k in set(i.tolist()):
            if n[2]=='车' and P[k][0].startswith(('zeb','car','bus','truck','bike','drain','tact','cross','man','dropk','kbay','give','arrow','van','taxi')):continue
            O[n+' '+P[k][0]].add(r(P[k]))
    L=[l for l in s['lines'] if l['k'] in('fence','hedge','lowwall','whitewall','mudwall','stonewall')];g=[l['l'] for l in L]
    i,j=bt.query(g,predicate='intersects')
    for a,b in zip(i,j):
        n=g[a].intersection(bg[b]).length
        if n>.5:c=g[a].intersection(bg[b]).centroid;O['围栏穿房子 '+L[a]['k']].add((round(c.x),round(c.y)))
    i,j=rt.query(g,predicate='intersects')
    for a,b in zip(i,j):
        x=g[a].intersection(rd[b])
        if x.length>.6:O['围栏在车道 '+L[a]['k']].add((round(x.centroid.x),round(x.centroid.y)))
    lt=STRtree(g)
    # 门口被围栏挡住
    for q,b in enumerate(s['blds']):
        d=b.get('door');a=b.get('dr')
        if not d or not a:continue
        z=LineString([(d[0]+math.cos(a[0])*.3,d[1]+math.sin(a[0])*.3),(d[0]+math.cos(a[0])*1.2,d[1]+math.sin(a[0])*1.2)])
        if any(g[int(k)].intersects(z) for k in lt.query(z)):O['围栏挡门'].add(q)
        if any(int(k)!=q for k in bt.query(z,predicate='intersects')):O['门对着别的房子'].add(q)
    # 车和围栏
    for p in P:
        if p[0].startswith('car') and p[0] not in('cart',):
            u=(math.cos(p[3])*2,math.sin(p[3])*2);z=LineString([(p[1]-u[0],p[2]-u[1]),(p[1]+u[0],p[2]+u[1])]).buffer(.75,cap_style=2)
            if any(g[int(k)].intersection(z).length>.2 for k in lt.query(z)):O['车碰围栏'].add(r(p))
            if len(bt.query(z,predicate='intersects')):O['车碰房子'].add(r(p))
    ys=[(p,Point(p[1:3])) for p in P if p[0] in('lamp','lantern','gaslamp','glowlamp')]
    return O
A,B=run('/tmp/bt/w373.pkl'),run('/tmp/bt/w374.pkl')
for k in sorted(set(A)|set(B)):
    n=B[k]-A[k];
    if n or len(A[k])!=len(B[k]):print(k,len(A[k]),len(B[k]),'新',len(n),sorted(n)[:9])
s=pickle.load(open('/tmp/bt/w374.pkl','rb'));print('门',[(i,s['blds'][i]['k'],round(s['blds'][i]['door'][0]),round(s['blds'][i]['door'][1])) for i in sorted(B['围栏挡门']-A['围栏挡门'])]);print(sorted(B['点在车道上 lantern']-A['点在车道上 lantern']))
