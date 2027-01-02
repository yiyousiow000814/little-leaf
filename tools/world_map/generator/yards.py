# nobody's garden, yard or field lies under a road or a pavement: every plot ends at the kerb and its fence follows the new edge
YPRIV={'garden','jgarden','terrace','yard','court','court_d','sandlot','snowlot','gravelc','park','farm','veg','paddy','paddyg','paddyw','terr1','terr2','terr3','wheat','bean','fallow','teab','tea','pasture','graze','herb','flower','nursery','lawn','green','hayfield','meadow','schoolyard','solarfield','grass_p','site','platform','hotspring','longgrass','cemetery','camp','turf','turfgrass','raked','sandp','vine','date1','date2','date3','glade'}
YHEDGE={'garden','jgarden'};YF=('wall','fence','lowwall','whitewall','stonewall','hedge','adobewall','mudwall','brickwall')
def ypriv(k): return k in YPRIV or k.startswith(('fr_','flw_','pink'))
_yr=list(UP)+list(getattr(WKU,'geoms',[WKU]));_yT=STRtree(_yr);_fg=[l['l'] for l in LN if l['k'] in YF];_fk=[l for l in LN if l['k'] in YF];_fT=STRtree(_fg)
_fpT=STRtree(FP) if FP else None;_yo=[];_yn=0;_new=[];_bT=STRtree([b['g'] for b in BL])
for a in AR:
    if not ypriv(a['k']): _yo.append(a);continue
    g=a['g'];m=.3 if a['k'] in YHEDGE else 0;q=_yT.query(g.buffer(m),predicate='intersects')
    if not len(q): _yo.append(a);continue
    R=_uu([_yr[i] for i in q]);
    if R.intersection(g).area<.15 and not m: _yo.append(a);continue
    h=g.difference(R.buffer(m,join_style=2) if m else R);h=h.buffer(-.45,join_style=2).buffer(.45,join_style=2).intersection(h) if g.area<4000 else h
    ps=[p for p in poly(h) if p.area>max(5,.03*g.area) or (p.area>4 and len(_bT.query(p,predicate='intersects')))];_yn+=1
    if not ps: NT['plot that was all road gone']+=1;continue
    for p in ps: _yo.append({**a,'g':p})
    # the fence that stood where the road is now goes along the new edge
    k=None;L=0
    for i in _fT.query(R,predicate='intersects'):
        if _fg[i].distance(g.boundary)>.8: continue
        x=_fg[i].intersection(R).intersection(g.boundary.buffer(1.2)).length
        if x>L: L=x;k=_fk[i]
    if k is not None and L>2.5:
        for p in ps:
            e=p.buffer(-.25,join_style=2).boundary.intersection(R.buffer(m+.45)).difference(_uu([_fg[i].buffer(.4) for i in _fT.query(p,predicate='dwithin',distance=1)]) if len(_fT.query(p,predicate='dwithin',distance=1)) else Point(0,0))
            cut=[FP[i].buffer(.4) for i in _fpT.query(e,predicate='dwithin',distance=.8)] if _fpT is not None and not e.is_empty else []
            for b in (BL[i] for i in _bT.query(p,predicate='intersects')):         # a gate before the door
                d=Point(b['door']) if b.get('door') else b['g'].centroid
                if not e.is_empty and not cut: cut.append(shapely.shortest_line(d,e).buffer(1.1))
            if cut: e=e.difference(_uu(cut))
            for u in lines(e):
                if u.length>1.2: _new.append({**k,'l':u.simplify(.05)});NT['fence set along the road']+=1
AR[:]=_yo
_no=[]
for l in LN:                                             # and none is left lying on the surface
    if l['k'] in YF:
        q=_yT.query(l['l'],predicate='intersects')
        if len(q):
            for u in lines(l['l'].difference(_uu([_yr[i].buffer(.1) for i in q]))):
                if u.length>.8: _no.append({**l,'l':u})
            continue
    _no.append(l)
LN[:]=_no+[{**l,'l':u} for l in _new for u in [l['l']]]
NT['plots that end at the kerb now']=_yn;print('plots cut to the kerb',_yn,'fences',len(_new))
