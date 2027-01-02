# last look at the houses once the surface is made: none stands on a road or on a pavement
_ro=UP+WP;_rq=STRtree(_ro);_bg=[b['g'] for b in BL];_bq=STRtree(_bg);_out=set();_stay=[]
_wg=STRtree(WG) if WG else None
for b in BL:
    if b.get('n')=='旧城大教堂':
        mv(b,.4,3.6)
        for p in W['pois']:
            if p['n']=='旧城大教堂': p['x']+=.4;p['y']+=3.6
for i,b in enumerate(BL):
    if b['k'] in keepk: continue
    a=sum(_ro[k].intersection(b['g']).area for k in _rq.query(b['g'],predicate='intersects'))
    if a<1.2: continue
    ok=None;c=b['g'].centroid
    for d in np.arange(.5,16,.75):
        for t in np.arange(0,6.28,.39):
            g=affinity.translate(b['g'],d*math.cos(t),d*math.sin(t))
            if len(_rq.query(g.buffer(-.15),predicate='intersects')) or len(WT.query(g,predicate='intersects')) or len(_rt.query(g.buffer(2.5),predicate='intersects')) or any(j!=i and j not in _out and BL[j]['k'] not in keepk and BL[j]['g'].intersection(g).area>.35+BL[j]['g'].intersection(b['g']).area for j in _bq.query(g.buffer(1),predicate='intersects')): continue
            ok=(d*math.cos(t),d*math.sin(t));break
        if ok: break
    if ok:
        for p in W['pois']:
            if b['g'].buffer(.5).contains(Point(p['x'],p['y'])): p['x']+=ok[0];p['y']+=ok[1]
        mv(b,*ok);NT['house off the finished road']+=1
    elif not b.get('n') and not b.get('who'): _out.add(i);NT['house in the finished road gone']+=1
    else: _stay.append((round(c.x),round(c.y),b.get('n') or b.get('who'),round(a)))
BL[:]=[b for i,b in enumerate(BL) if i not in _out];_hb=[b['g'] for b in BL if b['k'] not in keepk];_ht=STRtree(_hb);BT=STRtree([b['g'] for b in BL]);print('houses that stay on a road',_stay)
_mo2=[a for a in AR if a['k']=='moat']
if _mo2:                                                 # the castle moat runs on under its bridges
    _mu=_uu([a['g'] for a in _mo2]);_fl=[g for g in poly(_mu.buffer(6.5,join_style=2).buffer(-6.5,join_style=2).difference(_mu)) if g.area>12]
    _one=_uu([_mu]+[g.buffer(.15) for g in _fl]).buffer(.05,join_style=2);AR[:]=[a for a in AR if a['k']!='moat']+[{**_mo2[0],'g':g} for g in poly(_one)]
    print('moat gaps closed',[(round(g.centroid.x),round(g.centroid.y),round(g.area)) for g in _fl])
