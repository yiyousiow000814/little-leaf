# single places of the list: a loose slab at a car park, a zebra out of line, the empty corner of 葡萄园路
_n0=len(AR);AR[:]=[a for a in AR if not(a['k']=='asphalt' and a['g'].area<40 and a['g'].distance(Point(21720,6758.5))<.5 and a['g'].centroid.distance(Point(21718,6759))<4)];print('slab gone',_n0-len(AR))
_d96=(-.7498*1.9,.6617*1.9)
for i,p in enumerate(PT):
    if (p[0]=='zeb8' and math.dist(p[1:3],(11572.18,2831.84))<.1) or (p[0]=='tactile' and min(math.dist(p[1:3],(11575.43,2835.52)),math.dist(p[1:3],(11569,2828.23)))<.1):
        PT[i]=(p[0],round(p[1]+_d96[0],2),round(p[2]+_d96[1],2),p[3],1.0125);print(PT[i])
def _corner96(X,Y,rad,skip=()):
    q=Point(X,Y);z=q.buffer(rad);R=[r for r in RD if r['c'] in('main','street','lane','rural') and r['l'].distance(q)<rad*.6]
    need=unary_union([r['l'].buffer(r['w']/2+.35) for r in R]).buffer(5).buffer(-5)
    for v in S['m'].values():
        for i,g in enumerate(v):
            if g.distance(q)>3: continue
            ex=g.intersection(z).difference(need).buffer(-.35).buffer(.35);P=[e for e in getattr(ex,'geoms',[ex]) if e.geom_type=='Polygon' and e.area>6]
            for e in P:
                if e.distance(g.boundary)>.2: continue
                e=e.buffer(.6).intersection(g).difference(need);e=max(getattr(e,'geoms',[e]),key=lambda u:u.area);n=g.difference(e);n=max(getattr(n,'geoms',[n]),key=lambda u:u.area)
                print('corner',X,Y,'paved',round(e.area),[round(b) for b in e.bounds]);v[i]=g=n
                W=[w for w in S['w'] if w.distance(e)<.3];S['w'][:]=[w for w in S['w'] if not any(w is o for o in W)]
                u=unary_union([w.buffer(.06) for w in W]+[e.buffer(.06)]).buffer(-.06);S['w'].extend(o for o in getattr(u,'geoms',[u]) if o.area>.3)
                k=e.buffer(.25);L=[]
                for l in S['ed']:
                    if l.distance(e)<.25:
                        d=l.difference(k);L.extend(o for o in getattr(d,'geoms',[d]) if o.length>.3)
                    else:L.append(l)
                S['ed'][:]=L;d=LineString(e.exterior.coords).intersection(n.buffer(.03));d=linemerge(d) if d.geom_type=='MultiLineString' else d
                S['ed'].extend(o for o in getattr(d,'geoms',[d]) if o.geom_type=='LineString' and o.length>.5)
                PT[:]=[p for p in PT if not(p[0]=='grate' and e.buffer(.6).contains(Point(p[1:3])))]
