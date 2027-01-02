# the east side of the desert town: the houses there stood 300 m from the next car park.  A lane runs round the edge of the town to a car park of its own (site from east56), the alleys open on it.
from shapely import affinity
_ex56=next(r for r in RD if r['c']=='lane' and 3.9<r['w']<5.6);_new56=lambda l,nm,w,c,**k:RD.append({**{k_:([] if isinstance(v,list) else v) for k_,v in _ex56.items()},'l':l,'n':nm,'w':w,'c':c,'bus':0,**k})
_L56=LineString(_smooth49([(14276,7644.4),(14284,7652),(14294,7656.4),(14306,7656.6),(14317,7662),(14325,7677),(14328,7712),(14325,7752),(14314,7792),(14299,7832),(14288,7862),(14276,7892),(14268,7912)],3))
_B56=Point(14288.7,7655.8);_Z56=_L56.buffer(12,cap_style=2).union(_B56.buffer(14)).union(Point(_L56.coords[-1]).buffer(14));_K56=max(S['m'],key=lambda m:sum(g.intersection(Point(14285,7650).buffer(20)).area for g in S['m'][m] if g.distance(Point(14285,7650))<20))
_o56=unary_union([_clip49(g,14240,7600,14360,7960) for v in S['m'].values() for g in v if g.distance(_Z56)<1]);_c56=_o56.difference(_B56.buffer(11.5));_s56=next(r for r in RD if r['c']=='street' and r['l'].distance(Point(14290,7660))<1);_q56=[z[:2] for z in _s56['l'].coords];_q56=_q56 if math.dist(_q56[0],(14290,7660))<3 else _q56[::-1];_s56['l']=LineString([(14284,7652)]+[z for z in _q56 if math.dist(z,(14290,7660))>12])
_N56=unary_union([_c56,LineString([(14268,7636),(14276,7644.4),(14282,7650.4)]).buffer(4.3,cap_style=2),_L56.buffer(2.75,cap_style=2),Point(_L56.coords[-1]).buffer(8.5)]);_N56=_N56.buffer(5).buffer(-5).union(_c56)
print('lane 56',_K56,round(_L56.length),_resurf49(_N56,_Z56,_K56));_new56(_L56,'东城外巷',5.5,'lane')
for p in((14317,7709),(14300,7764),(14288,7800),(14269,7856)):
    q=Point(p);e=_L56.interpolate(_L56.project(q));d=q.distance(e);l=LineString([p,(e.x+(p[0]-e.x)/d*4.5,e.y+(p[1]-e.y)/d*4.5)]);print('alley',p,round(l.length,1),[b['k'] for b in BL if b['g'].distance(l)<1.7]);_new56(l,None,3.,'alley')
print('houses on it',[(b['k'],b['g'].centroid.coords[0]) for b in BL if b['g'].distance(_L56)<6.4],'yards',[(a['k'],round(a['g'].intersection(_L56.buffer(5.8)).area)) for a in AR if a['g'].area<3e4 and a['g'].intersects(_L56.buffer(5.8))])
for s in range(14,int(_L56.length)-8,27):
    a,b=_L56.interpolate(s),_L56.interpolate(s+1);v=(b.y-a.y,-(b.x-a.x));sg=1 if (s//27)%2 else -1;PT.append(('lamp',round(a.x+v[0]*3.4*sg,2),round(a.y+v[1]*3.4*sg,2),round(math.atan2(v[1]*-sg,v[0]*-sg),3),1))
# the town wall makes room for the lane and the car park: from the east tower on it stands up to 34 m further out
_o_=(14180.,7800.);_sm56=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)))
for l in LN:
    if l['k']=='adobewall' and l['l'].length>300 and l['l'].distance(Point(14348,7710))<3:
        L=l['l'];a,b=sorted((L.project(Point(14348,7725)),L.project(Point(14129,8019))));n=max(2,int(L.length/8));_sh56=lambda p,s:(lambda d,h:(p[0]+(p[0]-_o_[0])/h*d,p[1]+(p[1]-_o_[1])/h*d))(34*min(_sm56((s-a)/125),_sm56((b-s)/125)),math.dist(p,_o_))
        _t56=[b_ for b_ in BL if b_['k']=='stone' and b_['g'].distance(Point(14336,7792.5))<2]
        for b_ in _t56:
            c=b_['g'].centroid;q=_sh56((c.x,c.y),L.project(c));dx,dy=q[0]-c.x,q[1]-c.y;b_['g']=affinity.translate(b_['g'],dx,dy);b_['parts']=[(z[0]+dx,z[1]+dy,*z[2:]) for z in b_['parts']]
        ss=sorted({L.length*i/n for i in range(n+1)}|{L.project(Point(c)) for c in L.coords[1:-1]});l['l']=LineString([_sh56((L.interpolate(s).x,L.interpolate(s).y),s) for s in ss]);print('wall moved out',round(L.length),'->',round(l['l'].length),len(_t56),'tower; houses on it',len([1 for z in BL if z['g'].distance(l['l'])<2 and z['k'] not in('stone','tower')]),'lane to wall',round(_L56.distance(l['l']),1))
