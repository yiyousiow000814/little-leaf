# the pin of a quay stands on the quay, not in the water beside it
_n74=[];_q74=[a['g'] for a in AR if a['k'] in('pier','mole','quay','deck','platform','plaza','asphalt')];_t74=_T48(_q74);_ld74=SEA if 'SEA' in globals() else None
for p in W['pois']:
    if not p['n'].endswith('码头'): continue
    q=Point(p['x'],p['y'])
    if len(_t74.query(q,predicate='dwithin',distance=.5)): continue
    if _ld74 is not None and _ld74.contains(q): continue
    c=[(_q74[int(j)].distance(q),int(j)) for j in _t74.query(q,predicate='dwithin',distance=70)]
    if not c: _n74.append(('far',p['n'],round(p['x']),round(p['y'])));continue
    g=_q74[min(c)[1]];i=g.buffer(-3);i=g if i.is_empty else i;b=i.boundary if hasattr(i,'boundary') else i;z=b.interpolate(b.project(q));p['x'],p['y']=round(z.x,1),round(z.y,1);_n74.append((p['n'],round(q.x),round(q.y),'to',round(z.x),round(z.y)))
print('pins of quays',len(_n74),_n74[:60],_ld74 is not None)
