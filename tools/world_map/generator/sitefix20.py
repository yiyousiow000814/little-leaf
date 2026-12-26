# general rules from the light part of the checking list. exec'd by run19.py after sitefix19.py
_n20=_c16.Counter();_w20=_c16.defaultdict(list)
_HARDK=('court','court_d','plaza','yard','parking','walk','pkwalk','gravelc','gravel','schoolyard','platform','deck','asphalt','slab','sandlot','snowlot','pier','quay','spot','garden','jgarden')
@fix('twigs')
def _():                                                  # a brook begins at one spring, not in three thin claws
    k=len(AR)
    def twig(a):
        if a['k']!='water' or not 12<a['g'].area<95 or a['g'].geom_type!='Polygon': return False
        q=list(a['g'].minimum_rotated_rectangle.exterior.coords);u,v=sorted((math.dist(q[0],q[1]),math.dist(q[1],q[2])));return v>17 and a['g'].area/v<3.2
    W['_tw']=[a['g'] for a in AR if twig(a)];AR[:]=[a for a in AR if not twig(a)];_n20['claws of brooks']+=k-len(AR)
@fix('hooks')
def _():                                                  # a brook turns in bends, not in corners
    B=[l for l in LN if l['k']=='brook'];RT=STRtree([r['l'] for r in RD if r['c'] not in('path','trail')])
    for l in B:
        c=list(l['l'].coords);o=[c[0]];ch=0
        for i in range(1,len(c)-1):
            a,b,d=c[i-1],c[i],c[i+1];u,v=math.dist(a,b),math.dist(b,d);t=abs(math.remainder(math.atan2(d[1]-b[1],d[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0]),2*math.pi)) if u>.3 and v>.3 else 0;m=min(16,u*.45,v*.45)
            if t<.75 or m<3 or any(x['l'].distance(Point(b))<6 for x in B if x is not l): o.append(b);continue
            p=(b[0]+(a[0]-b[0])/u*m,b[1]+(a[1]-b[1])/u*m);q=(b[0]+(d[0]-b[0])/v*m,b[1]+(d[1]-b[1])/v*m);o+=[((1-s)**2*p[0]+2*s*(1-s)*b[0]+s*s*q[0],(1-s)**2*p[1]+2*s*(1-s)*b[1]+s*s*q[1]) for s in(0,.25,.5,.75,1)];ch+=1
        if ch: l['l']=LineString(o+[c[-1]]);_n20['corners of brooks rounded']+=ch
@fix('stumps')
def _():                                                  # a giant stump is something one can walk to, or it is not there
    T=STRtree([r['l'] for r in RD if r['c'] in('path','trail','steps','lane')]);k=[]
    for p in PT:
        if p[0]=='stump':
            P=Point(p[1],p[2]);d=T.query_nearest(P,return_distance=True)[1][0]
            if d>30 or d<(p[4] if len(p)>4 else 1)*3+1.5: _n20['giant stumps gone']+=1;continue
        k.append(p)
    PT[:]=k
@fix('reefs')
def _():                                                  # ships keep clear of the coral
    S=unary_union([l['l'].buffer(24 if l['k']=='cargo' else 16) for l in LN if l['k'] in('ferry','cargo')]);k=len(PT)
    for a in [a for a in AR if a['k']=='reef']:
        g=a['g'].buffer(0)
        if not g.intersects(S): continue
        d=g.difference(S).buffer(-3).buffer(3);q=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='Polygon' and u.area>250];AR.remove(a);_n20['reefs out of the ship lane']+=1
        for u in q: AR.append(dict(a,g=u.simplify(.3)))
    from shapely import prepared;q=prepared.prep(S);PT[:]=[p for p in PT if not((p[0].startswith('coral') or p[0] in('kelp','kelprope','seaweed')) and q.contains(Point(p[1],p[2])))];_n20['corals out of the ship lane']+=k-len(PT)
@fix('shoals')
def _():
    k=len(AR);AR[:]=[a for a in AR if not(a['k']=='shoal' and any(b['g'].distance(a['g'])<70 for b in AR if b['k'] in('pier','mole','quay')))];_n20['shoals beside a pier']+=k-len(AR)
@fix('straight')
def _():                                                  # a footpath in open country swings a little
    O=STRtree([b['g'] for b in BL]+[a['g'] for a in AR if a['k'] in('water','canalw','moat','farm','paddy','vine','teab')]+[r['l'] for r in W['rails']]+[r['l'] for r in RD if r['c'] not in('path','trail','steps')])
    J=STRtree([r['l'] for r in RD])
    for i,r in enumerate(RD):
        if r['c']!='trail' or r.get('br'): continue
        c=list(r['l'].coords);o=[c[0]];ch=0
        for a,b in zip(c,c[1:]):
            d=math.dist(a,b)
            if d>75:
                s=LineString([a,b])
                if not len(O.query(s,predicate='dwithin',distance=9)) and sum(int(j)!=i and RD[int(j)]['l'].distance(s.interpolate(.5,normalized=True))<d*.42 for j in J.query(s,predicate='dwithin',distance=8))==0:
                    n=max(2,round(d/62));A=min(7,d*.045);nx,ny=-(b[1]-a[1])/d,(b[0]-a[0])/d;R9=random.Random(int(a[0]+b[1]));f=[R9.uniform(.6,1.25) for _ in range(n)];m=n*7
                    for q in range(1,m): t=q/m;h=A*f[min(n-1,int(t*n))]*math.sin(t*n*math.pi)*(1 if R9 else 0);o.append((a[0]+(b[0]-a[0])*t+nx*h,a[1]+(b[1]-a[1])*t+ny*h))
                    ch+=1
            o.append(b)
        if ch: r['l']=LineString(o);_n20['straight trails given a swing']+=ch
@fix('doorstep')
def _():                                                  # a way that stops a few steps before a house goes on to it
    T=STRtree([r['l'] for r in RD]);BT=STRtree([b['g'] for b in BL]);HD=STRtree([a['g'] for a in AR if a['k'] in _HARDK])
    for i,r in enumerate(list(RD)):
        if r['c'] not in('path','trail','track') or r['l'].length<20 or r.get('us'): continue
        for e in(0,-1):
            c=r['l'].coords[e];p=Point(c)
            if any(int(j)!=i for j in T.query(p,predicate='dwithin',distance=4)) or len(HD.query(p,predicate='dwithin',distance=2.5)): continue
            q=[BL[int(j)] for j in BT.query(p,predicate='dwithin',distance=24)];q=[b for b in q if b['g'].area>14 and b['k'] not in('footbridge','canopy','ruin','arcade')]
            if not q: continue
            b=min(q,key=lambda b:b['g'].distance(p));d=b['g'].distance(p)
            if d<2.2: continue
            z=nearest_points(b['g'],p)[0];l=LineString([c,(z.x+(p.x-z.x)/d*.4,z.y+(p.y-z.y)/d*.4)])
            if any(BL[int(j)] is not b for j in BT.query(l,predicate='dwithin',distance=1)) or any(int(j)!=i for j in T.query(l,predicate='intersects')) or any(a['k'] in('water','canalw','farm') and a['g'].intersects(l) for a in AR if a['g'].distance(p)<25): _n20['door not reached']+=1;continue
            k=list(r['l'].coords);k=[l.coords[1]]+k if e==0 else k+[l.coords[1]];r['l']=LineString(k);_n20['ways led to the door']+=1;_w20['door'].append((round(p.x),round(p.y)))
@fix('stubs')
def _():                                                  # a short dead street that serves nothing is not built
    CS=('street','lane','main','rural','alley');BT=STRtree([b['g'] for b in BL]);YT=STRtree([a['g'] for a in AR if a['k'] in _HARDK and a['g'].area>60 and a['k'] not in('walk','pkwalk','garden','jgarden')])
    for _ in range(2):
        T=STRtree([r['l'] for r in RD]);G=set()
        for i,r in enumerate(RD):
            if r['c'] not in CS or r['l'].length>75 or r.get('hub') or r.get('bus'): continue
            f=[e for e in(0,-1) if not any(int(j)!=i and RD[int(j)]['c'] not in('ghost',) for j in T.query(Point(r['l'].coords[e]),predicate='dwithin',distance=5))]
            if len(f)!=1: continue
            L=r['l'];n=L.length;far=substring(L,0,max(6,n-r['w']/2-6)) if f[0]==0 else substring(L,min(n-6,r['w']/2+6),n)
            if len(BT.query(far,predicate='dwithin',distance=r['w']/2+13)) or len(YT.query(far,predicate='dwithin',distance=r['w']/2+4)) or any(int(j)!=i for j in T.query(far,predicate='dwithin',distance=2)) or any(far.distance(Point(q['x'],q['y']))<25 for q in W['pois']): continue
            G.add(i)
        for i in sorted(G,reverse=True): q=RD.pop(i);p=q['l'].interpolate(.5,normalized=True);_w20['stub'].append((q['c'],q['n'],round(p.x),round(p.y),round(q['l'].length)));_n20['dead ends that serve nothing']+=1
        if not G: break
print('sitefix20 done',dict(_n20),dict(_w20))
