# gate of the freight yard, banks of two rivers
_Q46=_c28.Counter()
def _gate46():
    r=min((r for r in RD if r['c']=='rural'),key=lambda r:r['l'].distance(Point(25375,7156)));l=r['l'];Y=min((a for a in AR if a['k']=='yard' and a['g'].area>3000),key=lambda a:a['g'].distance(Point(25380,7185)))
    s=l.project(Point(25368,7150));p,q=l.interpolate(s-1),l.interpolate(s+1);c=l.interpolate(s);h=math.dist((p.x,p.y),(q.x,q.y));t=((q.x-p.x)/h,(q.y-p.y)/h);n=(-t[1],t[0])
    if Y['g'].distance(Point(c.x+n[0]*9,c.y+n[1]*9))>Y['g'].distance(Point(c.x-n[0]*9,c.y-n[1]*9)): n=(-n[0],-n[1])
    P=lambda u,v:(c.x+t[0]*u+n[0]*v,c.y+t[1]*u+n[1]*v);w=r['w']/2;d=next(k*.25 for k in range(8,80) if Y['g'].contains(Point(P(0,k*.25))))+1.2;f=min(3.,d-w-1)
    arc=lambda sx:[P(sx*(3+f-f*math.sin(a*.1745)),w+f-f*math.cos(a*.1745)) for a in range(10)]
    G=Polygon([P(-3-f,w-.2)]+arc(-1)+[P(-3,d),P(3,d)]+arc(1)[::-1]+[P(3+f,w-.2)]).buffer(0)
    m=min((g.distance(c),k) for k,v in S['m'].items() for g in v)[1];rest=unary_union([g for v in S['m'].values() for g in v if g.distance(G)<1]);A=G.difference(rest);S['m'][m].extend(_pg(A.buffer(.04),.5))
    S['w'][:]=[z for g in S['w'] for z in (_pg(g.difference(G),.3) if g.intersects(G) else [g])]
    for a in list(AR):
        if a['k']=='walk' and a['g'].intersects(G): z=sorted(_pg(a['g'].difference(G),.3),key=lambda u:-u.area);a['g']=z[0];AR.extend(dict(a,g=u) for u in z[1:])
    ls=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>.3]
    H=G.buffer(.12);S['ed'][:]=[u for e in S['ed'] for u in (ls(e.difference(H)) if e.intersects(H) else [e])];S['ed'].extend([LineString([P(-3,d)]+arc(-1)[::-1]),LineString([P(3,d)]+arc(1)[::-1])])
    for L_ in list(LN):
        if L_['k'] in('fence','lowwall','hedge') and L_['l'].distance(G)<2:
            z=ls(L_['l'].difference(G.buffer(1.2)));L_['l']=z[0] if z else LineString([(0,0),(0,.01)]);LN.extend(dict(L_,l=u) for u in z[1:])
    PT[:]=[p for p in PT if G.buffer(1).distance(Point(p[1:3]))>0 or p[0]=='grate'];PT.append(('gatepost',*[round(v,2) for v in P(0,d+.1)],round(math.atan2(t[1],t[0]),3),1.25))
    n0=len(AR);AR[:]=[a for a in AR if not(a['k']=='asphalt' and a['g'].area<200 and a['g'].distance(Point(25413,7179))<14)];_Q46['gate']+=1;_Q46['loose asphalt']+=n0-len(AR);print('gate',[round(v) for v in P(0,d)],round(d,1))
def _bank46():
    RV=pickle.load(open('/tmp/h/coast9.pkl','rb'))['RIVS']
    for q,R,r in(((12636,4079),30,12),((4588,3424),34,13)):
        Z=Point(q).buffer(R);AR[:]=[a for a in AR if not(a['k']=='gravel' and a['g'].area<200 and a['g'].distance(Point(q))<8)];PT[:]=[p for p in PT if not(p[0] in('stone','rocks','pebbles') and math.dist(p[1:3],q)<15)]
        near=[a for a in AR if a['k']=='water' and a['g'].distance(Point(q))<60];U=unary_union([g.buffer(0) for g in RV if g.distance(Point(q))<60]+[a['g'] for a in near]).intersection(Z.buffer(60))
        V=U.buffer(r).buffer(-r).intersection(Z).difference(U)
        o=unary_union([x['l'].buffer(x['w']/2+1) for x in RD if x['l'].distance(Point(q))<60]+[b['g'].buffer(1) for b in BL if b['g'].distance(Point(q))<60]);V=V.difference(o);a=max(near,key=lambda a:a['g'].area)
        g=[u for u in _pg(V,.5)];a['g']=max(_pg(unary_union([a['g'].buffer(.05)]+[u.buffer(.08) for u in g]).buffer(-.03)),key=lambda u:u.area);AR.extend(dict(k='water',g=u.buffer(.6)) for u in g if u.distance(a['g'])>.3 or not a['g'].buffer(.1).contains(u));_Q46['bank m2']+=round(sum(u.area for u in g))
for _f in(_gate46,_bank46):
    try: _f()
    except Exception as _e: import traceback;print('list46',_f.__name__,'failed',traceback.format_exc()[-700:])
print('list46',dict(_Q46))
