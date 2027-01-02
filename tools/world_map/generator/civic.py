# stations, cars, building sites, water, sewage, power, lost magic (exec'd in build2.py after weave.py, before polish12.py)
exec(open('/tmp/h/sitekit.py').read())
_near=lambda x,y,R:(lambda X,Y_:math.dist((X,Y_),(x,y))>R)
TOWNS=[(p.hull.centroid.x,p.hull.centroid.y,math.sqrt(p.hull.area/math.pi)) for p in PL.values()]+[(8755,7080,640)]
_out=lambda m:(lambda X,Y_:all(math.dist((X,Y_),(x,y))>r*.9+m for x,y,r in TOWNS))      # well outside every town
exec(open('/tmp/h/stations.py').read())
exec(open('/tmp/h/motor.py').read())
exec(open('/tmp/h/works.py').read())
exec(open('/tmp/h/water.py').read())
exec(open('/tmp/h/power.py').read())
exec(open('/tmp/h/lost.py').read())
for _k in('testtrack','testskid'):                        # one surface for each driving ground, not strips on top of each other
    _a=[a for a in areas if a['k']==_k];areas[:]=[a for a in areas if a['k']!=_k]
    if _a:
        for u in(lambda z:getattr(z,'geoms',[z]))(unary_union([a['g'].buffer(.05) for a in _a]).buffer(1.6).buffer(-1.6)): areas.append(dict(k=_k,g=u,a=0,pri=2.2 if _k=='testtrack' else 2.3))
_sw=[r['l'].buffer(r['w']/2+.8) for r in roads if r.get('isl')==2]                 # solar rows leave the service track free
pts[:]=[p for p in pts if p[0]!='solarrow' or not any(rect(p[1],p[2],16.4,4,p[3]).intersects(g) for g in _sw)]
_cg=unary_union([g.buffer(1) for g in CLEAR]+CLEARL);_cp=prep(_cg);_n=len(pts)
_mine=set(id(p) for p in pts[_PT0:]);pts[:]=[p for p in pts if id(p) in _mine or p[0] not in('round','palm','pine','cloudtree','birch','redmaple','ginkgo','cedar','sakura','orange_t','bamboo_t','rocks','stone','hedge','flowerbed','bush') or not _cp.contains(Point(p[1],p[2]))];print('civic',len(CIVIC),'plots; trees cleared',_n-len(pts))
json.dump(CIVIC,open('/tmp/h/civic.json','w'),ensure_ascii=False,indent=1)
