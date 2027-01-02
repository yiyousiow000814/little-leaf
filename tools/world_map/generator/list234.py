# street mouths that a strip of pavement had closed are open again, with a zebra across where people walk on
import shapely, math, numpy as _np
from shapely.ops import substring as _sub
SP=[(10301.5,10242.3,6.4,None),(10376.9,10241.7,5.0,None),(6547.3,11330,None,None),(25415.3,10470,None,1),(25404.7,10470,None,1),(25415.3,10580,None,None)]
Zs=[];dead=set();o_=[]
for X,Y,wd,zb in SP:
    p=Point(X,Y);r=min((r for r in RD if not r.get('gone') and r['c'] in('street','lane','main','ave','road')),key=lambda r:r['l'].distance(p));l=r['l'];s=l.project(p);wd=wd or r['w']
    Mk=[(k,i) for k in S['m'] for i in range(len(S['m'][k]))];G=[S['m'][k][i] for k,i in Mk];T=STRtree(G);on=lambda s:len(T.query(l.interpolate(s),predicate='intersects'))>0
    a=b=s
    while a>0 and not on(a): a-=.2
    while b<l.length and not on(b): b+=.2
    c0=_sub(l,max(0,a-1.2),min(l.length,b+1.2)).buffer(wd/2,cap_style=2);near=[int(j) for j in T.query(p.buffer(26),predicate='intersects')];U0=unary_union([G[j].intersection(p.buffer(24)).buffer(.03,join_style=2) for j in near])
    U=U0.union(c0);U=U.union(U.buffer(3).buffer(-3).intersection(p.buffer(15)))
    H=unary_union([x['g'].buffer(1.2) for x in BL if x['g'].distance(p)<20]);U=U.difference(H.difference(U0)) if not H.is_empty else U
    add=U.difference(U0);add=unary_union([q for q in getattr(add,'geoms',[add]) if q.geom_type=='Polygon' and q.area>.03 and (q.distance(c0)<.3)])
    if add.is_empty: print('nothing',X,Y);continue
    k,i=max(((Mk[j],G[j].area if G[j].distance(add)<.2 else 0) for j in near),key=lambda q:q[1])[0];q=unary_union([S['m'][k][i],add.buffer(.05)]);q=sorted(getattr(q,'geoms',[q]),key=lambda g:-g.area);S['m'][k][i]=q[0];S['m'][k]+=[g for g in q[1:] if g.area>.1]
    nw=[]
    for g in S['w']:
        if g.intersects(add): g=g.difference(add.buffer(.02));nw+=[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>.2]
        else: nw.append(g)
    S['w']=nw
    for x in AR:
        if x['k'] in('walk','pkisle','lawn','green') and x['g'].intersects(add):
            q=x['g'].difference(add);x['g']=max(getattr(q,'geoms',[q]),key=lambda g:g.area)
    n0=len(PT);PT[:]=[t for t in PT if not(t[0][:3]!='zeb' and t[0] not in('arrow','drain','grate','stain') and abs(t[1]-X)<20 and abs(t[2]-Y)<20 and add.distance(Point(t[1],t[2]))<.45)];z=add.buffer(.5);Zs.append(z)
    ed=[]
    for q in S['ed']:
        if not q.intersects(z): ed.append(q);continue
        d=q.difference(z);ed+=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>.25]
    G2=[g for v in S['m'].values() for g in v if g.intersects(z)];u=unary_union([g.buffer(.06,join_style=2) for g in G2]).buffer(-.06,join_style=2);q=u.boundary.intersection(z.buffer(.03));q=shapely.line_merge(q) if q.geom_type=='MultiLineString' else q
    ed+=[v for v in getattr(q,'geoms',[q]) if v.geom_type=='LineString' and v.length>.3];S['ed']=ed
    for key in('mo','bo','pa'):
        if key in S: S[key]=[u for q in S[key] for u in (([q] if not q.intersects(add) else [v for v in getattr(q.difference(add),'geoms',[q.difference(add)]) if v.geom_type=='LineString' and v.length>.3]))]
    if zb:
        best=None
        for dd in [q*.25*e for q in range(0,40) for e in(1,-1)]:
            sm=(a+b)/2+dd;m=l.interpolate(sm);e1,e2=l.interpolate(sm-.5),l.interpolate(sm+.5);h=math.atan2(e2.y-e1.y,e2.x-e1.x)+math.pi/2;c,sn=math.cos(h),math.sin(h);Ls=[];ok=1
            for v in(-1.7,0,1.7):
                x_,y_=m.x+v*sn,m.y-v*c;cr=LineString([(x_-c*12,y_-sn*12),(x_+c*12,y_+sn*12)]).intersection(U);cr=min(getattr(cr,'geoms',[cr]),key=lambda q:q.distance(Point(x_,y_)));Ls.append(cr)
            if max(q.length for q in Ls)<r['w']+1.3: best=Ls[1];break
        if best is None: print('no zebra',X,Y);continue
        A,B=best.coords[0],best.coords[-1];L=math.hypot(B[0]-A[0],B[1]-A[1])
        N=min(range(4,17),key=lambda n:abs((L-.1)/n-1));PT.append(('zeb%d'%N,(A[0]+B[0])/2,(A[1]+B[1])/2,h,(L-.1)/N))
        for e,E_ in((-1,A),(1,B)): PT.append(('tactile',E_[0]+e*c*.86,E_[1]+e*sn*.86,h+math.pi/2,.97))
        o_.append((N,round(L,1)))
    o_.append((round(X),round(Y),r['n'],round(b-a,1),round(add.area),n0-len(PT)))
print('mouths open',o_)
