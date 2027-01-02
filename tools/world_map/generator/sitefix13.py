# further faults found while going through the list: springs beside a road, houses without a way, stray dams, ways across a port, the landing of the sea cable. exec'd in joints.py after sitefix12.py
_n13=collections.Counter();_l13=[]
if 'joinup' not in globals(): _s=open('/tmp/h/sitefix.py').read();exec(_s[_s.index('def clear_line'):_s.index('def yardat')])
@fix(964)
def _():                                                  # a stream never begins at the kerb with nothing on the other side: its spring lies a little way off, among stones
    CR=[r for r in RD if r['c'] in('hw','main','rural','street','lane')];CT=STRtree([r['l'] for r in CR]);BR_=[l for l in LN if l['k'] in('brook','canal','drain','ditch')];BT=STRtree([l['l'] for l in BR_]);BR0=[l for l in BR_ if l['k']=='brook']
    big=[a['g'] for a in AR if a['k']=='water' and a['g'].area>4000];GT=STRtree(big)
    for l in BR0:
        L=l['l'];p=Point(L.coords[0])
        if L.length<160 or GT.query(p,predicate='dwithin',distance=5).size or not LAND.contains(p.buffer(12)) or BT.query(p,predicate='dwithin',distance=5).size>1: continue
        i=CT.nearest(p);r=CR[i];d=r['l'].distance(p)-r['w']/2
        if d>15 or any(r2['l'].intersects(substring(L,0,30)) for r2 in(CR[j] for j in CT.query(p.buffer(40)))): continue
        s=0.
        while s<min(120,L.length*.4) and CR[CT.nearest(L.interpolate(s))]['l'].distance(L.interpolate(s))-CR[CT.nearest(L.interpolate(s))]['w']/2<24: s+=4
        if s<4: continue
        old=substring(L,0,s);new=substring(L,s,L.length);cut=old.buffer(8,cap_style=2).union(Point(old.coords[0]).buffer(14)).difference(new.buffer(7,cap_style=2))
        tip=substring(new,0,16);q=[tip.interpolate(t) for t in range(0,17,2)];tri=unary_union([z.buffer(.35+k_*.11) for k_,z in enumerate(q)]).convex_hull if tip.length>8 else None
        for a in AR:
            if a['k'] in('water','shoal','bank','reedbed') and a['g'].area<30000 and a['g'].distance(old)<10 and not a.get('bridge'):
                g=a['g'].buffer(0).difference(cut);u=[v for v in poly(g) if v.area>3];a['g']=(MultiPolygon(u) if len(u)>1 else u[0]) if u else Polygon()
        AR[:]=[a for a in AR if not a['g'].is_empty];l['l']=new;x,y=new.coords[0];th=math.atan2(new.interpolate(5).y-y,new.interpolate(5).x-x)
        for j in range(7): u=th+1.2+j*.62;pt('rock',x+math.cos(u)*(1.7+.5*(j%2)),y+math.sin(u)*(1.7+.4*(j%3)),u,.5+.13*(j%4))
        for j in range(4): u=th+1.6+j*1.1;pt('reed',x+math.cos(u)*3.4,y+math.sin(u)*3.4,u,.9)
        _n13['springs moved away from the road']+=1
@fix(1106)
def _():                                                  # a dam that holds nothing back
    BRN=unary_union([a['g'] for a in AR if a['k'].startswith('brine') or a['k'] in('water','saltpan')]).buffer(4)
    for a in AR:
        if a['k']!='bund': continue
        u=poly(a['g']);k_=[v for v in u if v.area>1500 or v.intersection(BRN).area>v.area*.12];_n13['stray dams']+=len(u)-len(k_)
        if len(k_)<len(u) and k_: a['g']=MultiPolygon(k_) if len(k_)>1 else k_[0]
@fix(1084)
def _():                                                  # a footway does not run across a container yard: it ends at the gate; the edge above the sea has a wall
    for a in [a for a in AR if a['k']=='asphalt' and a['g'].area>20000]:
        g=a['g'];i_=g.buffer(-3)
        for r in list(RD):
            if r['c'] not in('path','track','trail') or not r['l'].intersects(i_): continue
            q=[v for v in getattr(r['l'].difference(g),'geoms',[r['l'].difference(g)]) if v.length>25]
            RD.remove(r);_n13['ways taken off port yards']+=1
            for v in q: RD.append(dict(r,l=v,br=[b for b in r.get('br') or [] if b.distance(v)<1],tn=[]))
        e=g.exterior.intersection(LAND.boundary.buffer(14)) if g.geom_type=='Polygon' else LineString();Q=unary_union([b['g'] for b in AR if b['k'] in('quay','mole','pier')]).buffer(3);e=e.difference(Q)
        for v in getattr(e,'geoms',[e]):
            if v.length>12: LN.append(dict(k='lowwall',l=v));_n13['sea walls']+=1
        for l in [l for l in LN if l['k']=='narrow' and l['l'].intersects(g)]:
            q=[v for v in getattr(l['l'].difference(g),'geoms',[l['l'].difference(g)]) if v.length>20];LN.remove(l);_n13['rails under the boxes']+=1
            for v in q: LN.append(dict(l,l=v))
@fix(1137)
def _():                                                  # where a sea cable comes ashore stands a small house with a fence, and a way to it
    done=[]
    for l in [l for l in LN if l['k']=='seacable']:
        for e in(0,-1):
            p=Point(l['l'].coords[e])
            if not LAND.buffer(6).contains(p) or any(p.distance(q)<60 for q in done) or any(b['g'].distance(p)<45 for b in BL): continue
            q=nearest_points(LAND.buffer(-24),p)[0];th=math.atan2(q.y-p.y,q.x-p.x);x,y=q.x+math.cos(th)*4,q.y+math.sin(th)*4;done.append(p)
            c=list(l['l'].coords);l['l']=LineString([(x,y)]+c if e==0 else c+[(x,y)]);G=shapely.affinity.rotate(box(x-9,y-7,x+9,y+7),math.degrees(th),origin=(x,y));nopt(G.buffer(3))
            ar('gravel',G);bl(x-math.sin(th)*2,y+math.cos(th)*2,7,5,th,col='#6d7f86',k='shed',n='海底电缆登岸房',use='海里来的电在这里换成地上的电线');LN.append(dict(k='fence',l=LineString(list(G.exterior.coords)[1:]+[tuple(np.add(G.exterior.coords[0],np.subtract(G.exterior.coords[1],G.exterior.coords[0])*.7))])))
            joinup(G,('street','main','lane','rural','hw','track'),'track',3.,limit=420);_n13['sea cable houses']+=1
@fix(1102)
def _():                                                  # every house has a way to its door
    R=[r for r in RD if r['c']!='ghost'];T=STRtree([r['l'] for r in R]);HARD=('court','court_d','yard','parking','asphalt','plaza','deck','walk','pier','slab','gravelc','quay','site','schoolyard','garden','depot','pkwalk','mole','dam');Y=STRtree([a['g'] for a in AR if a['k'] in HARD]);new=[]
    WT=STRtree([a['g'] for a in AR if a['k']=='water'])
    for b in list(BL):
        g=b['g']
        if b.get('k') not in('house','gassho','shop','school','machiya','adobe','chalet','cabin','hut','temple','barn','stone','greenhouse','station','factory','kiln') or g.area<14: continue
        if any(g.distance(v)<9 for v in new) or len(Y.query(g,predicate='dwithin',distance=3)): continue
        i=T.nearest(g);r=R[i];d=r['l'].distance(g)-r['w']/2
        if not 14<d<95: continue
        q,s=nearest_points(r['l'],g);m=list(g.minimum_rotated_rectangle.exterior.coords);mids=[((a_[0]+c_[0])/2,(a_[1]+c_[1])/2) for a_,c_ in zip(m,m[1:])];o=min(mids,key=lambda z:q.distance(Point(z)));h=math.dist(o,(g.centroid.x,g.centroid.y)) or 1;o=(o[0]+(o[0]-g.centroid.x)/h*1.3,o[1]+(o[1]-g.centroid.y)/h*1.3)
        if len(WT.query(Point(o),predicate='intersects')): continue
        L=_go12((q.x,q.y),o,w=1.8,pad=22,S=1.)
        if L is None or L.length>2.6*d+24 or len(WT.query(L,predicate='intersects')) or any(c['g'].distance(L)<.6 for c in BL if c is not b and c['g'].distance(b['g'])<120): _n13['no free way']+=1;continue
        RD.append(dict(_rt('path'),l=L,w=1.8,c='path',n=None,br=[],tn=[]));new.append(L);nopt(L.buffer(1.4),keep=('rock',));_n13['ways to a door']+=1
print('sitefix13',dict(_n13))
