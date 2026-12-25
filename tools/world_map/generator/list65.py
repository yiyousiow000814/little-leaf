# no bus stop before the gate of a fire house or an ambulance bay; no shelter in the mouth of a path; a stop that stands on grass gets a paved place
_n65=collections.Counter();_l65=[]
_E65=[p for p in PT if p[0] in('firetruck','ambulance')];_H65=[(p['x'],p['y']) for p in W['pois'] if any(k in p['n'] for k in('水龙屋','守火屋','消防屋'))]
def _bad65(x,y):
    for e in _E65:
        dx,dy=x-e[1],y-e[2]
        if abs(dx)<48 and abs(dy)<48:
            c,s=math.cos(e[3]),math.sin(e[3])
            for c,s in((c,s),(-s,c)):
                if abs(dx*c+dy*s)<46 and abs(-dx*s+dy*c)<8.5 and any(LineString([(e[1],e[2]),(x,y)]).length<46 for _ in(0,)):
                    if (c,s)==(math.cos(e[3]),math.sin(e[3])): return 1
    return any(math.dist((x,y),h)<19 for h in _H65)
for i in [i for i,p in enumerate(PT) if p[0]=='busbox']:
    if not _bad65(*PT[i][1:3]): continue
    for w_ in sorted([k*3*g for k in range(3,28) for g in(1,-1)],key=abs):
        x=_slide61(i,w_)
        if not x: continue
        g=x[0][0][1]
        if _bad65(*g) or any(math.dist(g,PT[j][1:3])<15.5 for j in _BX61 if j!=i and PT[j][0]=='busbox'): continue
        for j,g in x[0]: z=PT[j];PT[j]=(z[0],round(g[0],2),round(g[1],2),round(z[3]+x[1],4),*z[4:])
        _n65['stop away from the fire gate']+=1;_l65.append((round(g[0]),round(g[1])));break
    else: _n65['no room']+=1;_l65.append(('no',round(PT[i][1]),round(PT[i][2])))
_P65=[r['l'].buffer(r['w']/2+.3) for r in RD if r['c'] in('path','track','trail','alley','ped','steps') and r['l'].length>2]+[Point(p[1:3]).buffer(2) for p in PT if p[0]=='dropk'];_pt65=_T48(_P65)
_wk65=_T48(list(S['w'])+list(S['pa'])+[g for g in S['bo'] if hasattr(g,'area')]);_wg65=list(S['w'])+list(S['pa'])+[g for g in S['bo'] if hasattr(g,'area')]
_sq65=lambda x,y,t,a=2.2,b=.72:Polygon([(x+u*math.cos(t)-v*math.sin(t),y+u*math.sin(t)+v*math.cos(t)) for u,v in((-a,-b),(a,-b),(a,b),(-a,b))])
_on65=lambda q:sum(q.intersection(_wg65[int(k)]).area for k in _wk65.query(q,predicate='intersects'))/q.area
for i,p in enumerate(PT):
    if p[0][:3]!='bs_' or p[0] in('bs_pole','bs_tram'): continue
    if not len(_pt65.query(_sq65(*p[1:4]),predicate='intersects')): continue
    co,si=math.cos(p[3]),math.sin(p[3])
    near=[q for j,q in enumerate(PT) if j!=i and abs(q[1]-p[1])<14 and abs(q[2]-p[2])<14 and (q[0][:3]=='bs_' or q[0] in('lamp','bench','bin','gaslamp','lantern','hydrant','signal'))]
    for e in sorted([k*.6*g for k in range(1,13) for g in(1,-1)],key=abs):
        x,y=p[1]+e*co,p[2]+e*si;q=_sq65(x,y,p[3])
        if len(_pt65.query(q,predicate='intersects')) or len(_ca64.query(q,predicate='intersects')) or len(_bl64.query(q,predicate='intersects')) or _on65(q)<.6 or any(Point(z[1:3]).distance(q)<(2.4 if z[0][:3]=='bs_' else .5) for z in near): continue
        PT[i]=(p[0],round(x,2),round(y,2),*p[3:]);_n65['shelter out of the path mouth']+=1;break
    else: _n65['path mouth, no room']+=1;_l65.append(('path',round(p[1]),round(p[2])))
_wd65=_ca65=unary_union
for i,p in enumerate(PT):
    if p[0][:3]!='bs_' or p[0] in('bs_pole','bs_tram') or _on65(_sq65(*p[1:4]))>=.5 or math.dist(p[1:3],(25694,10294))<4: continue
    pad=_sq65(p[1],p[2],p[3],4,1.5);r=[_M61[int(k)] for k in _mt61.query(pad.buffer(1),predicate='intersects')];bx=min((q for q in PT if q[0]=='busbox'),key=lambda q:math.dist(q[1:3],p[1:3]))
    pad=unary_union([pad,_sq65((p[1]*.6+bx[1]*.4),(p[2]*.6+bx[2]*.4),p[3],4,1.4)]).convex_hull
    g=pad.difference(unary_union(r)) if r else pad
    for k in _bl64.query(g,predicate='intersects'): g=g.difference(_bl64.geometries[int(k)])
    if g.geom_type!='Polygon': g=max(g.geoms,key=lambda a:a.area)
    if g.area>3: S['w'].append(g);_n65['paved place']+=1;_l65.append(('pad',round(p[1]),round(p[2])))
print('stops and gates',dict(_n65),_l65)
