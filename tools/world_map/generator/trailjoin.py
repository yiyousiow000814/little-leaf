# where a paved or trodden path (a joined surface) meets a trail or a field track (a drawn line): the shape both have together near the join,
# so that the page can let one colour run into the other and draw one outline round both
from shapely.geometry import Point,LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.strtree import STRtree
def trailjoin(W):
    def e(c,q=20):
        o=[];x=y=0
        for u,v in c:
            a,b=int(round(u*q)),int(round(v*q));o+=[a-x,b-y];x,y=a,b
        return o
    S=W['surf'];F=[g for g in S['f'] if g.area>4];ft=STRtree(F);cars=[g for v in S['m'].values() for g in v]+list(S['w']);ct=STRtree(cars)
    half=lambda r:r['w']*(.425 if r['c']=='trail' else .5);T=[r for r in W['roads'] if r['c'] in('trail','track') and r['l'].length>3];tt=STRtree([r['l'] for r in T]);O=[];seen=[]
    br=[b for r in W['roads'] for b in (r.get('br') or ()) if hasattr(b,'length')];bt=STRtree(br) if br else None
    for i,r in enumerate(T):
        for j in ft.query(r['l'].buffer(half(r)),predicate='intersects'):
            g=F[int(j)];tr=r['l'].buffer(half(r),cap_style=1)
            x=tr.intersection(g)
            for u in getattr(x,'geoms',[x]):
                if u.area<.15: continue
                c=u.centroid
                if any(c.distance(p)<2 for p in seen): continue
                if bt is not None and len(bt.query(c,predicate='dwithin',distance=2.5)): continue
                inn=unary_union([g.boundary.intersection(tr.buffer(-.05)),tr.boundary.intersection(g.buffer(-.05))]).intersection(u.buffer(.3))
                if inn.is_empty: continue
                R=max(c.distance(Point(q)) for l in getattr(inn,'geoms',[inn]) if l.geom_type=='LineString' for q in l.coords) if any(l.geom_type=='LineString' for l in getattr(inn,'geoms',[inn])) else 0
                if not R or R>16: print('trail join left',round(c.x),round(c.y),round(R,1));continue
                r0=R+.35;r1=r0+3.5;D=c.buffer(r1,48)
                near=[F[int(k)] for k in ft.query(D,predicate='intersects')]
                oth=[T[int(k)]['l'].buffer(half(T[int(k)])) for k in tt.query(D,predicate='intersects') if T[int(k)]['c']==r['c']]
                U=unary_union([q.buffer(.02) for q in near+oth]).intersection(D)
                U=max(getattr(U,'geoms',[U]),key=lambda q:q.contains(c)*1e6+q.area)
                road=[cars[int(k)] for k in ct.query(D,predicate='intersects')]
                if road: U=U.difference(unary_union(road).buffer(.05));U=max(getattr(U,'geoms',[U]),key=lambda q:q.area)
                U=U.buffer(1.4).buffer(-1.4) if not road else U
                L=U.boundary.intersection(c.buffer(r0+.4))
                if road: L=L.difference(unary_union(road).buffer(.3))
                U=orient(U.simplify(.02));seen.append(c)
                O.append(dict(c=r['c'],x=round(c.x,2),y=round(c.y,2),a=round(r0,2),b=round(r1,2),g=[e(U.exterior.coords)]+[e(q.coords) for q in U.interiors if q.length>1],l=[e(q.simplify(.02).coords) for q in getattr(L,'geoms',[L]) if q.geom_type=='LineString' and q.length>.2]))
    print('trail joins',len(O));return O
def seams(sf):
    # a path that changes its ground at the border of two regions: the ground of one side fades out over 7 m on the other side
    import math
    from shapely.geometry import Polygon
    def d(a):
        x=y=0;o=[]
        for i in range(0,len(a),2): x+=a[i];y+=a[i+1];o.append((x/20,y/20))
        return o
    def e(c):
        o=[];x=y=0
        for u,v in c:
            a,b=int(round(u*20)),int(round(v*20));o+=[a-x,b-y];x,y=a,b
        return o
    P=[(z,Polygon(d(q[0]),[h for h in map(d,q[1:]) if len(h)>3]).buffer(0)) for z,v in sf['f'] for q in v if len(q[0])>6];t=STRtree([p[1] for p in P]);O=[]
    for i,(z,g) in enumerate(P):
        for j in t.query(g,predicate='dwithin',distance=.06):
            j=int(j);h=P[j][1]
            if j<=i or P[j][0]==z: continue
            s=g.buffer(.08).intersection(h.buffer(.08))
            if s.length<2.5: continue
            A,B,zz=(g,h,z) if h.area>g.area else (h,g,P[j][0]);c=s.centroid;D=c.buffer(8.5);p=max(getattr(B.intersection(D),'geoms',[B.intersection(D)]),key=lambda q:q.area)
            if p.area<4: continue
            m=B.intersection(c.buffer(2.5)).centroid;k=math.hypot(m.x-c.x,m.y-c.y) or 1
            O.append([zz,round(c.x,2),round(c.y,2),round((m.x-c.x)/k,3),round((m.y-c.y)/k,3),e(p.exterior.coords)])
    print('path seams',len(O));return O
if __name__=='__main__':
    import pickle,json,sys
    W=pickle.load(open(sys.argv[1],'rb'));J=json.load(open('/tmp/h/site/world.json'));J['tj']=trailjoin(W);J['sf']['fs']=seams(J['sf']);json.dump(J,open('/tmp/h/site/world.json','w'),ensure_ascii=False,separators=(',',':'))
