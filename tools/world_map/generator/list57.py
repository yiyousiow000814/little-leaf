# what is left of the old turning place at the start of the lane goes; no lamp stands in a drive
_b57=Point(14288.7,7655.8).buffer(14);_m57=unary_union([_clip49(g,14240,7600,14360,7720) for v in S['m'].values() for g in v if g.distance(_b57)<4]);_d57=unary_union(_pg(_b57.difference(_m57.buffer(3.06)).intersection(unary_union([g for g in S['w'] if g.distance(_b57)<1]+[a['g'] for a in AR if a['k']=='walk' and a['g'].distance(_b57)<1])).buffer(.05),.1))
S['w'][:]=[u for g in S['w'] for u in(_pg(g.difference(_d57),1) if g.intersects(_d57) else [g])]
for a in AR:
    if a['k']=='walk' and a['g'].intersects(_d57): a['g']=a['g'].difference(_d57)
S['ed'][:]=[u for e in S['ed'] for u in(_ls48(e.difference(_d57.buffer(.4))) if e.intersects(_d57) else [e])];print('old bulb gone',round(_d57.area))
_e57=[p for p in PT if p[0] in('dropk','cwayc') and 14240<p[1]<14360 and 7640<p[2]<7930];_n57=len(PT);PT[:]=[p for p in PT if not(p[0]=='lamp' and 14240<p[1]<14360 and 7650<p[2]<7930 and any(math.dist(p[1:3],q[1:3])<2.6 for q in _e57))];print('lamps out of drives',_n57-len(PT))
