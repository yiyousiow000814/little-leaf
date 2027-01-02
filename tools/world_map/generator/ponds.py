# every pond gets a natural rim: reeds in clumps, lilies in the quiet corners, a few stones (exec'd in build2.py before the trees are pruned)
_pr=rng_(717);_bdp=STRtree([b['g'] for b in blds]);_rdp=STRtree([r['l'].buffer(r['w']/2+1) for r in roads if r['c']!='ghost']);_hard=unary_union([a['g'].buffer(2) for a in areas if a['k'] in('plaza','plaza_d','court','terrace','court_d')]);_salt=unary_union([Point(hc[n]).buffer(700) for n in('盐田村',)]);_np=0
for a in areas:
    if a['k']!='water' or a.get('brook') or a['g'].area<120: continue
    for g in _polys(a['g']):
        c=g.centroid;cold=hz(c.x,c.y)>300 or a.get('n')=='镜面冰场';dry_=Z['des'][int(c.y/6),int(c.x/6)]>.5
        if g.area<120 or cold or _hard.contains(c) or _hard.distance(g)<1 or _salt.contains(c): continue
        e=g.exterior;s=_pr.uniform(0,10);_np+=1
        while s<e.length:
            if _pr.random()<(.35 if dry_ else .62):
                for k in range(_pr.randint(1,3)):
                    q=e.interpolate((s+k*2.4)%e.length);f=min(.12,2.2/max(6,q.distance(c)));z=(q.x+(c.x-q.x)*f+_pr.uniform(-.7,.7),q.y+(c.y-q.y)*f+_pr.uniform(-.7,.7))
                    if not any(_rdp.geometries[i].contains(Point(z)) for i in _rdp.query(Point(z))): pt('reeds',*z,0,_pr.uniform(.8,1.5))
            s+=_pr.uniform(9,17)
        if not dry_ and g.area>200:
            gi=g.buffer(-3.2)
            for _ in range(min(9,1+int(g.area/320))):
                q=e.interpolate(_pr.random(),normalized=True);z=(q.x+(c.x-q.x)*_pr.uniform(.15,.5),q.y+(c.y-q.y)*_pr.uniform(.15,.5))
                if gi.contains(Point(z)): pt('lily',*z,_pr.uniform(0,6),_pr.uniform(.7,1.25))
print('ponds dressed',_np)
