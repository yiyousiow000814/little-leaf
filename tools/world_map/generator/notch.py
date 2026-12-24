# exec'd in export.py once the shore has its final line
# and wherever the shore still has a sharp notch with no water behind it: closed, together with the patch of shallow water a stream once made
_lw7=[l['l'] for l in lines if l['k'] in('brook','canal','ditch','leachditch')];_wt7=STRtree([a['g'] for a in areas if a['k'] in('water','canalw','quay','pier','deck','boardwalk','ramp','slip') and not a['g'].is_empty]+[g for g in RIVS]+_lw7);_nt7=[]
for q in getattr(LAND,'geoms',[LAND]):
    if q.geom_type!='Polygon' or q.area<3e4: continue
    for u in getattr(q.buffer(9).buffer(-9).difference(q.buffer(.2)),'geoms',[]):
        if u.geom_type=='Polygon' and 45<u.area<420 and not len(_wt7.query(u.buffer(16),predicate='intersects')) and not any(u.distance(Point(z['q'][:2]))<z['q'][2]+22 for z in SEAM): _nt7.append(u)
if _nt7:
    LAND=make_valid(unary_union([LAND]+[u.buffer(.6) for u in _nt7]));LAND=MultiPolygon([g for g in getattr(LAND,'geoms',[LAND]) if g.geom_type=='Polygon'])
_sh7=[a for a in areas if a['k'] in('shoal','sandbar') and a['g'].area<4200 and not any(a['g'].distance(Point(z['q'][:2]))<130 for z in SEAM) and any(a['g'].distance(u)<70 for u in _nt7+[z_['g'] for z_ in _dead7])];_id7={id(a) for a in _sh7};areas[:]=[a for a in areas if id(a) not in _id7]
print('empty notches closed',len(_nt7),'shallows gone',len(_sh7))
