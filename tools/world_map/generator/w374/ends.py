import pickle,math,collections,sys
from shapely.geometry import *;from shapely.ops import nearest_points;from shapely.strtree import STRtree
d=pickle.load(open('g3.pkl','rb'));W=d['W'];B=W['blds'];P=W['pts'];G={i:v for i,v in d['gates'].items() if v[1] in('cut','mouth','bay')}
print(collections.Counter(x['k'] for x in W['lines']).most_common(30))
FK={'whitewall','wall2','adobewall','oysterwall','brickwall','xbd','fence','hedge','lowwall','mudwall','woodfence','ironfence','bamboofence','wall','stonewall','netfence','picket','rail','railing'}
F=[x for x in W['lines'] if x['k'] in FK];ft=STRtree([x['l'] for x in F]);bi=list(B);bt=STRtree([B[i]['g'] for i in bi]);rt=STRtree([g for v in W['surf']['m'].values() for g in v]);wt=STRtree(W['surf']['w'])
gk=[k for k,p in enumerate(P) if p[0][:6]=='cgate_'];gt=STRtree([Point(P[k][1:3]) for k in gk]);H=collections.Counter();add=[];FAR=[];KN={'w':'fence','g':'hedge','i':'lowwall'}
for i,v in G.items():
    k=[int(j) for j in gt.query(Point(v[-1]),'dwithin',distance=.7)]
    if not k:continue
    k=gk[k[0]];p=P[k];ux,uy=math.cos(p[3]),math.sin(p[3]);w=3.5*p[4]
    # push off the house
    for _ in range(12):
        L=LineString([(p[1]-ux*w/2,p[2]-uy*w/2),(p[1]+ux*w/2,p[2]+uy*w/2)]);hit=[B[bi[int(j)]]['g'] for j in bt.query(L) if B[bi[int(j)]]['g'].buffer(-.02).intersects(L)]
        if not hit:break
        s=1 if hit[0].distance(Point(L.coords[1]))>hit[0].distance(Point(L.coords[0])) else -1
        p=(p[0],p[1]+ux*.05*s,p[2]+uy*.05*s,*p[3:]);H['push']+=1
    P[k]=p
    for s in(-1,1):
        e=Point(p[1]+ux*w/2*s,p[2]+uy*w/2*s);c=[]
        for t,gs in((ft,None),(bt,None)):
            for j in t.query(e,'dwithin',distance=5):
                j=int(j);g=t.geometries[j];q=nearest_points(g,e)[0]
                if q.distance(e)>.3 and ((q.x-e.x)*ux+(q.y-e.y)*uy)*s<-.3:q=nearest_points(g.intersection(Polygon([(e.x-uy*6,e.y+ux*6),(e.x+uy*6,e.y-ux*6),(e.x+uy*6+ux*6*s,e.y-ux*6+uy*6*s),(e.x-uy*6+ux*6*s,e.y+ux*6+uy*6*s)])),e)[0] if g.intersects(Polygon([(e.x-uy*6,e.y+ux*6),(e.x+uy*6,e.y-ux*6),(e.x+uy*6+ux*6*s,e.y-ux*6+uy*6*s),(e.x-uy*6+ux*6*s,e.y+ux*6+uy*6*s)])) else None
                if q is not None:c.append((q.distance(e),t is ft,j,q))
        if not c:H['nothing within 5 m']+=1;FAR.append(i);continue
        m=min(c,key=lambda x:x[0]);m[0]>=5 and FAR.append(i);H['le.3' if m[0]<.3 else 'le1' if m[0]<1 else 'le2.5' if m[0]<2.5 else 'le5' if m[0]<5 else 'far']+=1
        if .15<m[0]<5:
            l=LineString([e,m[3]])
            if m[3].distance(Point(p[1:3]))<w/2:H['back across the gate']+=1;continue
            if any(rt.geometries[int(j)].intersects(l) for j in rt.query(l)) or any(wt.geometries[int(j)].buffer(-.15).intersects(l) for j in wt.query(l)):H['over the pavement']+=1;continue
            kd=F[m[2]]['k'] if m[1] else KN[p[0][6]];add.append((i,kd,l))
print(H,len(add));W['lines']+=[dict({k:v for k,v in F[0].items() if k not in('l','k')},k=k,l=l) for i,k,l in add];pickle.dump(d,open('g4.pkl','wb'))
print([a[0] for a in add][:40])
print('FAR',FAR);print('L',[a[0] for a in add if a[2].length>2.5])
