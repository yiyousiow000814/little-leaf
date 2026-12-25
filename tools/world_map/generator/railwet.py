# bridges where the railway crosses a river without one; no earth slope of a track on a platform or a pavement. exec'd by footsync.py after fencecut
from shapely.ops import substring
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
def railyard():
    C=collections.Counter();RL=[]
    for r in W['rails']:
        tn=[t.buffer(5) for t in r.get('tn') or []];l=r['l'].difference(unary_union(tn)) if tn else r['l']
        if not l.is_empty: RL.append(l)
    B=[l.buffer(4.6,cap_style=2) for l in RL];T=STRtree(B);HT=STRtree([b['g'] for b in BL]);pol=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>6];zone=[];new=[]
    from shapely.ops import linemerge
    for a in list(AR):
        if not(a.get('yd') or a['k'] in('court','court_d','garden','jgarden','veg','vegbed','yard')) or a['k']=='platform': continue
        z=[B[int(i)] for i in T.query(a['g'],predicate='intersects')]
        if not z: continue
        u=unary_union(z);w=a['g'].intersection(u)
        if w.area<1.5: continue
        q=[p for p in pol(a['g'].difference(u)) if len(HT.query(p,predicate='dwithin',distance=.6))] or pol(a['g'].difference(u));C['ground cut at the railway '+a['k']]+=1;zone.append(a['g'].buffer(.6))
        if q:
            g=max(q,key=lambda p:p.area);rest=a['g'].difference(g.buffer(.05));zone[-1]=rest.buffer(.4);a['g']=g
            e=g.boundary.intersection(u.buffer(.05));e=linemerge(e) if e.geom_type=='MultiLineString' else e
            if a.get('yd'): new+=[dict(k='fence',l=q_.simplify(.05)) for q_ in getattr(e,'geoms',[e]) if q_.geom_type=='LineString' and q_.length>2]      # the yard is closed toward the track
        else: AR.remove(a)
    keep=('railcar','xing','bufstop','barrier','rescueloco','cranecar','flatcar','detframe','lamp','grate','lift','busbar','roofgear','board','round');near=unary_union([l.buffer(2.1,cap_style=2) for l in RL]);z=unary_union(zone) if zone else Polygon();shapely.prepare(near);shapely.prepare(z);pp=shapely.points([(p[1],p[2]) for p in PT]);i1=shapely.contains(near,pp);i2=shapely.contains(z,pp);o=[]
    for p,a,b in zip(PT,i1,i2):
        if (a and not(p[0] in keep or str(p[0]).startswith(('fw_','zeb','sig','rail')))) or (b and p[0] in('greens','flowerbed','bench','barrel','blooms','swing','table','crate','pottedtree','potted','cloth','rack','hive','barrow','stone','sandpit','bike','orange','birch','well')): C['things off']+=1;C[str(p[0])]+=1;continue
        o.append(p)
    PT[:]=o;f=unary_union([l.buffer(4.,cap_style=2) for l in RL]);n=[]
    for l in LN:
        if l['k'] in('fence','hedge','lowwall','whitewall','mudwall','adobewall','stonewall') and (l['l'].intersects(f) or zone and l['l'].intersects(z)):
            c=f.union(z.intersection(l['l'].buffer(1))) if zone and l['l'].intersects(z) else f
            q=l['l'].difference(c);C['fences cut at the railway']+=1;n+=[dict(l,l=u) for u in getattr(q,'geoms',[q]) if u.geom_type=='LineString' and u.length>1.2]
        else: n.append(l)
    LN[:]=n+new;C['fences beside the track']=len(new);PT[:]=[p for p in PT if not(p[0]=='car2' and abs(p[1]-14208.4)<.5 and abs(p[2]-8167)<.5)];s=[p for p in PT if p[0] in('taxi','car2') and Point(p[1:3]).distance(Point(14208,8163))<9];print('railyard',dict(C),s)
def laneyard():                                               # 仓前坊二巷 of 星川: the two halves of the lane meet again; a yard lay between them
    A=B=None
    for r in RD:
        if r.get('n')=='仓前坊二巷':
            c=[tuple(q[:2]) for q in r['l'].coords]
            if abs(c[0][0]-25141.3)<.2 and abs(c[0][1]-9937.4)<.2: A=(r,c)
            if abs(c[0][0]-25149.6)<.2 and abs(c[0][1]-9934.9)<.2: B=(r,c)
    if not(A and B): print('laneyard: nothing to do');return
    B[0]['l']=LineString(B[1][2:]);A[0]['l']=LineString([(25136.2,9928.4),(25138.6,9930.6),(25140.6,9933.6)]+A[1]);k=A[0]['l'].intersection(Point(25139,9932).buffer(11)).buffer(1.7);k=max(getattr(k,'geoms',[k]),key=lambda g:g.area)
    side=k.buffer(1.1);S=W['surf'];old=unary_union([g for g in S['m'][1] if g.intersects(side)]);stub=LineString(B[1][:3]).buffer(1.9).difference(side).difference(Point(25135.5,9927).buffer(3))
    S['w'][:]=[q for g in S['w'] for q in ([g] if not g.intersects(k) else [u for u in getattr(g.difference(k),'geoms',[g.difference(k)]) if u.geom_type=='Polygon' and u.area>.2])]
    for a in list(AR):
        if a['k']=='walk' and a['g'].intersects(k): g=a['g'].difference(k)
        elif a.get('yd') and a['g'].intersects(side): g=a['g'].difference(side)
        else: continue
        g=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>3]
        if g and a['k']=='walk': i=AR.index(a);AR[i:i+1]=[dict(a,g=u) for u in g]
        elif g: a['g']=max(g,key=lambda u:u.area)
        else: AR.remove(a)
    S['m'][1][:]=[g for g in S['m'][1] if not g.intersects(side)]+[u for u in getattr(old.union(k).difference(stub),'geoms',[old.union(k).difference(stub)]) if u.geom_type=='Polygon' and u.area>1]
    LN[:]=[dict(l,l=q) for l in LN for q in ([l['l']] if not(l['l'].intersects(side) and l['k'] in('fence','hedge','lowwall','whitewall','mudwall')) else [u for u in getattr(l['l'].difference(side),'geoms',[l['l'].difference(side)]) if u.length>1])]
    n=len(PT);PT[:]=[p for p in PT if not side.contains(Point(p[1:3]))];print('laneyard: joined, things off',n-len(PT))
