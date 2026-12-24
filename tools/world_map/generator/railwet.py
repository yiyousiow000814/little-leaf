# bridges where the railway crosses a river without one; no earth slope of a track on a platform or a pavement. exec'd by footsync.py after fencecut
def railwet():
    import pickle as _p;C=collections.Counter();R=[g for r in _p.load(open('/tmp/h/coast9.pkl','rb'))['RIVS'] for g in getattr(r,'geoms',[r]) if g.geom_type=='Polygon'];T=STRtree(R);ls=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>.5]
    P=[a['g'] for a in AR if a['k'] in('platform','walk','plaza','court','court_d') and a['g'].area>8];PT_=STRtree(P)
    for r in W['rails']:
        l=r['l'];ex=[u.buffer(4) for k in('br','tn') for u in r.get(k) or []];d=l.difference(unary_union(ex)) if ex else l;S=[]
        for i in T.query(d,predicate='intersects'):
            for q in ls(d.intersection(R[int(i)])):
                if q.length>2: a,b=sorted((l.project(Point(q.coords[0])),l.project(Point(q.coords[-1]))));S.append([max(0,a-7),min(l.length,b+7)])
        S.sort();M=[]
        for s in S:
            if M and s[0]-M[-1][1]<14: M[-1][1]=max(s[1],M[-1][1])
            else: M.append(s)
        for a,b in M: r.setdefault('br',[]).append(substring(l,a,b));C['bridge over a river']+=1;print('rail bridge',r.get('n'),round(a),round(b-a),[round(v) for v in l.interpolate((a+b)/2).coords[0]])
        if M: r['br'].sort(key=lambda u:l.project(u.interpolate(.5,normalized=True)))
        for k in('cu','bk'):
            if not r.get(k): continue
            o=[]
            for g in r[k]:
                c=[P[int(j)].buffer(5.6) for j in PT_.query(g,predicate='dwithin',distance=5.2)]+[substring(l,a,b).buffer(1) for a,b in M]
                q=g
                if c and k and g.length>0:
                    q=g.difference(unary_union(c))
                    if abs(q.length-g.length)>.5: C[k+' cut back']+=1
                o+=[u for u in ls(q) if u.length>9 or q is g]
            r[k]=o
    print('railwet',dict(C))
