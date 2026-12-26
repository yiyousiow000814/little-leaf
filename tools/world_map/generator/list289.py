# same run as list287, list288: last gaps before the rows
_SU2=shapely.STRtree(_done);_n0=0;_wa=[n for n,a in enumerate(AR) if a['k']=='walk'];_WA=shapely.STRtree([AR[n]['g'] for n in _wa]);_W5=shapely.STRtree(S['w']);_add={}
_allb=[b['g'] for b in BL];_AB=shapely.STRtree(_allb)
for u in _new:
    d=Point(u['door'])
    if len(_W5.query(d,'dwithin',distance=.35)): continue
    p=u['parts'][0];_,g=_lf(p[0],p[1],p[4]);w,h=p[2]/2,p[3]/2;z=Polygon([g(-w-.6,-h-5.5),g(w+.6,-h-5.5),g(w+.6,-h),g(-w-.6,-h)])
    q=[int(j) for j in _WA.query(z,'intersects')]
    if q: j=max(q,key=lambda j:AR[_wa[j]]['g'].intersection(z).area);_add.setdefault(_wa[j],[]).append(z)
for n,L in _add.items():
    U=unary_union(L).buffer(1.2,join_style=2).buffer(-1.2,join_style=2);U=U.difference(unary_union([_allb[int(j)].buffer(.02) for j in _AB.query(U)]+[_MM[int(j)] for j in _MT.query(U)]+[S['w'][int(j)] for j in _W5.query(U)]))
    g=unary_union([AR[n]['g'],U]).buffer(.25,join_style=2).buffer(-.25,join_style=2);g=g.difference(unary_union([_MM[int(j)] for j in _MT.query(g)]+[_allb[int(j)] for j in _AB.query(g)]));AR[n]['g']=max(_pp(g),key=lambda q:q.area);_n0+=1
    for l in list(LN):
        if l['k'] in('hedge','fence','lowwall','wall','mudwall') and U.buffer(-.3).intersects(l['l']): LN.remove(l)
_hf=0;_fill=[]
for j,p in enumerate(S['w']):
    if not p.interiors: continue
    k=[]
    for h in p.interiors:
        z=Polygon(h)
        if z.area<14 and len(_SU2.query(z,'dwithin',distance=6)) and not len(_AB.query(z,'intersects')) and not any(_MM[int(t)].intersection(z).area>.05 for t in _MT.query(z,'intersects')): _hf+=1;_fill.append(z)
        else: k.append(h)
    if len(k)!=len(p.interiors): S['w'][j]=Polygon(p.exterior,k)
if _fill:
    F=unary_union(_fill)
    for l in list(LN):
        if l['k'] in('hedge','fence','lowwall','wall','mudwall') and l['l'].intersects(F): LN.remove(l)
# slivers of grass between a side wall and the pavement
_sl=0;_pl={}
_W6=shapely.STRtree(S['w'])
for u in _done:
    z=u.buffer(2.5,join_style=2);js=[int(j) for j in _W6.query(z,'intersects')]
    if not js: continue
    L=[S['w'][j].intersection(z) for j in js];h=[_done[int(t)] for t in _SU2.query(u,'dwithin',distance=2.5)];A_=unary_union(L+h);c=A_.buffer(.42,join_style=2).buffer(-.42,join_style=2).difference(A_).intersection(z.buffer(-.6,join_style=2))
    o=[_allb[int(t)] for t in _AB.query(c,'intersects')]+[_MM[int(t)] for t in _MT.query(c,'intersects')]
    c=c.difference(unary_union(o)) if o else c
    for q in _pp(c,.03):
        j=min(js,key=lambda j:S['w'][j].distance(q))
        if S['w'][j].distance(q)<.02: _pl.setdefault(j,[]).append(q.buffer(.01,join_style=2));_sl+=1
for j,L in _pl.items():
    g=unary_union([S['w'][j]]+L);o=[_MM[int(t)] for t in _MT.query(unary_union(L),'intersects')];g=g.difference(unary_union(o)) if o else g;S['w'][j]=max(_pp(g),key=lambda q:q.area)
_D9=shapely.STRtree([a['g'] for a in AR if a['k'] in DV or a['k'] in('yard','pyard','parking','sandlot','asphalt','gravelc','depot','plaza')]);_Z9=shapely.STRtree([Point(p[1],p[2]) for p in PT if p[0].startswith('zeb')])
_dk=[n for n,p in enumerate(PT) if p[0]=='dropk' and len(_ST.query(Point(p[1],p[2]),'dwithin',distance=5)) and not len(_D9.query(Point(p[1],p[2]),'dwithin',distance=5)) and not len(_Z9.query(Point(p[1],p[2]),'dwithin',distance=5))]
for n in reversed(_dk): del PT[n]
print('arcades',_n0,'holes filled',_hf,'slivers',_sl,'lowered kerbs gone',len(_dk))
