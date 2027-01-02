# paths that stop short, left-over scraps of paths, tracks through paddies and salt pans, a road off the rails
_Q47=_c28.Counter()
_ls47=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>.3]
def _addf47(G):
    h=[i for i,g in enumerate(S['f']) if g.distance(G)<.05]
    if h:
        u=unary_union([S['f'][i] for i in h]+[G]).buffer(.05).buffer(-.05);S['f']=[g for i,g in enumerate(S['f']) if i not in set(h)]+_pg(u,.5)
    else: S['f'].append(G)
def _end47(q):
    b=(9,)
    for r in RD:
        if r['l'].length<1 or r['c'] in('main','street','rural','hw'): continue
        c=[z[:2] for z in r['l'].coords]
        for e in(0,-1):
            d=math.dist(c[e],q)
            if d<b[0]: b=(d,r,e,c)
    return b
def _lead47(q,go):                      # leads the free end of a path on: go = metres straight on, or (dx,dy) from the end
    d,r,e,c=_end47(q);p=c[e];o=c[1] if e==0 else c[-2]
    if not isinstance(go,tuple): h=math.dist(p,o) or 1;go=((p[0]-o[0])/h*go,(p[1]-o[1])/h*go)
    n=(p[0]+go[0],p[1]+go[1]);r['l']=LineString([n]+c if e==0 else c+[n]);G=LineString([p,n]).buffer(r['w']/2)
    if any(g.distance(Point(p))<.3 for g in S['f']): _addf47(G)
    for L_ in list(LN):
        if L_['k'] in('fence','lowwall','hedge') and L_['l'].distance(G)<.2:
            z=_ls47(L_['l'].difference(G.buffer(.3)));L_['l']=z[0] if z else LineString([(0,0),(0,.01)]);LN.extend(dict(L_,l=u) for u in z[1:])
    PT[:]=[x for x in PT if not(x[0] in('bench','grass','tuft','stone','rocks','bush','tree') and G.distance(Point(x[1:3]))<.3)];_Q47['led on '+r['c']]+=1;return n
def _pad47(q,rad=3.2):                   # a small place to sit at the end
    d,r,e,c=_end47(q);p=c[e];o=c[1] if e==0 else c[-2];h=math.dist(p,o) or 1;t=((p[0]-o[0])/h,(p[1]-o[1])/h);z=(p[0]+t[0]*rad*.7,p[1]+t[1]*rad*.7)
    G=Polygon([(z[0]+math.cos(a*.314)*rad*(1+.09*math.sin(a*1.9+q[0])),z[1]+math.sin(a*.314)*rad*(1+.09*math.cos(a*1.3+q[1]))) for a in range(20)]).buffer(.6).buffer(-.6)
    PT[:]=[x for x in PT if G.buffer(.8).distance(Point(x[1:3]))>0];AR.append(dict(k='gravel',g=G));PT.append(('bench',round(z[0]+t[0]*rad*.55,2),round(z[1]+t[1]*rad*.55,2),round(math.atan2(t[1],t[0])+math.pi/2,3),1.));_Q47['place to sit']+=1
def _cutf47(K): S['f'][:]=[z for g in S['f'] for z in(_pg(g.difference(K).buffer(-.25).buffer(.25),1) if g.intersects(K) else [g])];_Q47['scrap']+=1
def _single47():
    for q,go in(((23027,6854),2.4),((23140,5800),2.4),((8536,7891),(2.5,-2.2)),((24480,13322),(-2.4,0)),((7356,11290),(5,-2)),((16060,13106),(1.5,-6)),((21170,12640),(12.6,0)),((24475,14125),(8,3)),((14132,7240),3)): _lead47(q,go)
    for q in((14000,3351),(8651,15823),(7631,4999)): _pad47(q)
    _cutf47(Point(3450.5,10366.4).buffer(3.6));_cutf47(Point(3447.4,10367.4).buffer(3.1));_cutf47(box(15560,8460.6,15567.4,8467));_cutf47(box(8306,7751,8327,7761))
def _scraps47():                         # pieces of path left from roads that are gone: out, if they lead nowhere
    from shapely.strtree import STRtree as T_
    B=[r['l'].buffer(r['w']/2+.7) for r in RD if r['l'].length>.5];t=T_(B)
    M=[g for v in S['m'].values() for g in v]+list(S['w'])+[a['g'] for a in AR if a['k'] in('yard','plaza','gravel','gravelc','platform','deck','court','quay','schoolyard','sandlot','asphalt','parking','walk','court_d','snowlot','terrace')]+[b['g'].buffer(1.2) for b in BL];tm=T_(M);N=[]
    for g in S['f']:
        u=unary_union([B[i] for i in t.query(g)]);cut=[]
        for z in _pg(g.difference(u).buffer(-.4).buffer(.41),4):
            live=g.intersection(u);n=len([1 for x in getattr(z.buffer(.5).intersection(live),'geoms',[z.buffer(.5).intersection(live)]) if x.area>.15]);n+=sum(1 for i in tm.query(z.buffer(.6)) if M[i].distance(z)<.6)
            if n<2: cut.append(z)
        if cut:
            k=unary_union(cut).buffer(.15);N+=_pg(g.difference(k).buffer(-.3).buffer(.3),1);_Q47['scraps out']+=len(cut)
        else: N.append(g)
    S['f']=N
def _soft47():                           # slivers between two paths that meet at a sharp angle are filled, ragged notches closed
    from shapely.strtree import STRtree as T_
    O=[g for v in S['m'].values() for g in v]+list(S['w'])+[b['g'] for b in BL]+[a['g'] for a in AR if a['k'] in('water','canalw','pond','deck','platform')];t=T_(O);N=[]
    for g in S['f']:
        g=Polygon(g.exterior,[r for r in g.interiors if Polygon(r).area>7]);h=g.buffer(1.8).buffer(-1.8);x=h.difference(g)
        if x.area>.4:
            x=x.difference(unary_union([O[i] for i in t.query(x)]));y=max(_pg(unary_union([g,x.buffer(.03)]),.5),key=lambda u:u.area);_Q47['slivers']+=1;_Q47['sliver m2']+=round(x.area);N.append(y)
        else: N.append(g)
    S['f']=N
def _paddy47():                          # a track runs on a bank between the fields, not through the water
    from shapely.strtree import STRtree as T_
    P=[(r['l'],r['w']) for r in RD if r['l'].length>1 and r['c'] in('path','track','lane','alley','trail')];t=T_([p[0] for p in P]);tf=T_(S['f']);D=[]
    for a in list(AR):
        if a['k'] in('paddy','paddyg','paddyw','brine1','brine2','brine3','wheat','veg') and a['g'].area<30000:
            b=a['g'].buffer(-.3);h=[P[i] for i in t.query(b) if P[i][0].intersects(b)]
            if not h or sum(x[0].intersection(b).length for x in h)<2: continue
            if all(s in('trail',) for s in()): pass
            K=unary_union([x[0].buffer(x[1]/2+1.1) for x in h]+[S['f'][i].buffer(1.0) for i in tf.query(b)]).buffer(1.5).buffer(-1.5);z=sorted(_pg(a['g'].difference(K).buffer(-1.2).buffer(1.2),25),key=lambda u:-u.area);_Q47['cut '+a['k']]+=1
            if z: a['g']=z[0];AR.extend(dict(a,g=u) for u in z[1:])
            else: D.append(id(a))
    AR[:]=[a for a in AR if id(a) not in D]
def _cross47():                          # the side road of 长桥镇 met the main road on the rails: it now comes in beside them
    r=min((r for r in RD if r['c']=='rural' and abs(r['w']-5.3)<.2),key=lambda r:r['l'].distance(Point(20975,7608)));m=min((x for x in RD if x['c']=='rural' and x is not r),key=lambda x:x['l'].distance(Point(20984.8,7600)))
    c=[z[:2] for z in r['l'].coords];rev=c[0][0]<c[-1][0];c=c[::-1] if rev else c;old=r['l'];k=[z for z in c if z[0]<20962]
    t=m['l'].interpolate(m['l'].project(Point(20984.4,7596.2)));B=[(20966.4,7610.4),(20970.6,7607.7),(20973.4,7603.9),(20975.6,7600.3),(20978.6,7597.6),(20981.6,7596.5),(t.x,t.y)]
    B=[(t.x,t.y)]+B[:-1][::-1]
    for _ in range(3): B=[B[0]]+[z for a,b in zip(B,B[1:]) for z in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[B[-1]]
    nl=LineString(B+k);r['l']=LineString(list(nl.coords)[::-1]) if rev else nl;rw=r['w']/2
    mb=m['l'].buffer(m['w']/2);Z=Point(20978,7601).buffer(26);G=nl.intersection(Z).buffer(rw,cap_style=2);W_=unary_union([G,mb.intersection(Z)]);F=W_.buffer(2.4).buffer(-2.4).difference(mb).intersection(Z)
    out=old.intersection(Point(20981,7606).buffer(17)).buffer(rw+1.6).union(Point(20981,7606).buffer(9)).difference(mb).difference(F)
    for a in S['m']: S['m'][a]=[z for g in S['m'][a] for z in(_pg(g.difference(out),.5) if g.intersects(out) else [g])]
    mk=min((g.distance(Point(20984.5,7596)),k_) for k_,v in S['m'].items() for g in v)[1];rest=unary_union([g for v in S['m'].values() for g in v if g.distance(F)<2]);F2=F.union(F.buffer(1.2).intersection(W_.buffer(2.4).buffer(-2.4)));S['m'][mk].extend(_pg(F2.difference(rest).buffer(.06),.02))
    H=unary_union([out,F]).buffer(.3);S['ed'][:]=[u for e in S['ed'] for u in(_ls47(e.difference(H)) if e.intersects(H) else [e])]
    al=unary_union([g for v in S['m'].values() for g in v if g.distance(F)<30]).buffer(.3).buffer(-.27);S['ed'].extend(_ls47(linemerge(al.boundary.intersection(H)) if al.boundary.intersection(H).geom_type!='LineString' else al.boundary.intersection(H)))
    sub=min((a for a in AR if a['k']=='gravelc' and a['g'].area>400),key=lambda a:a['g'].distance(Point(20966,7596)));K2=nl.buffer(rw+1.5);b0=sub['g'];sub['g']=max(_pg(b0.difference(K2),5),key=lambda u:u.area);gate=Point(20968.9,7603.5).buffer(3)
    for L_ in list(LN):
        if L_['k']=='fence' and L_['l'].distance(K2)<.01 and L_['l'].distance(b0)<1.5: z=_ls47(L_['l'].difference(K2));L_['l']=z[0] if z else LineString([(0,0),(0,.01)]);LN.extend(dict(L_,l=u) for u in z[1:])
    fb=sub['g'].boundary.intersection(K2.buffer(.05)).difference(gate);LN.extend(dict(k='fence',l=u) for u in _ls47(linemerge(fb) if fb.geom_type=='MultiLineString' else fb))
    K=F.buffer(1.1)
    for L_ in list(LN):
        if L_['k'] not in('hv','cable','wire') and L_['l'].distance(K)<.01:
            z=_ls47(L_['l'].difference(K));L_['l']=z[0] if z else LineString([(0,0),(0,.01)]);LN.extend(dict(L_,l=u) for u in z[1:])
    PT[:]=[p for p in PT if not(p[0] in('xing','barrier') and abs(p[1]-20983)<1.2 and abs(p[2]-7606)<1.2) and not(F.buffer(.8).distance(Point(p[1:3]))==0 and p[0]!='grate')]
    S['f']=[z for g in S['f'] for z in(_pg(g.difference(F.buffer(.1)),.5) if g.intersects(F) else [g])];_Q47['road off the rails']+=1
    R=[x['l'] for x in W.get('rail',[])] if isinstance(W.get('rail'),list) and W['rail'] and isinstance(W['rail'][0],dict) else [];print('to the rails',round(min([x.distance(nl) for x in R] or [-1]),1))
from shapely.ops import linemerge
for _f in(_cross47,_single47,_scraps47,_paddy47,_soft47):
    try: _f()
    except Exception as _e: import traceback;print('list47',_f.__name__,'failed',traceback.format_exc()[-700:])
print('list47',dict(_Q47))
