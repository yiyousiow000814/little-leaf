# pavements that shrink to a thread: widen them again on the house side
_Q42=_c28.Counter();_P42=[]
def _necks42():
    from shapely.strtree import STRtree as T
    w=S['w'];tw=T(w);mats=[g for v in S['m'].values() for g in v];tm=T(mats);tb=T([b['g'] for b in BL]);ta=T([a['g'] for a in AR]);rl=T([r['l'] for r in RD])
    xt=[];xa=[]
    U=[g for g in _pg(unary_union([g.buffer(.02) for g in w])) if g.area>12]
    cand=[]
    for u in U:
        c=[k for k in _pg(u.buffer(-.42),0) if k.area>3]
        if len(c)<2: continue
        tc=T(c)
        for n in _pg(u.difference(unary_union(c).buffer(.5)),.02):
            q=tc.query(n,predicate='dwithin',distance=1.2)
            if len(set(q))>1 and n.length<30: cand.append(n)
    _Q42['necks']+=len(cand)
    for n in cand:
        Z=n.buffer(5);R=unary_union([mats[i] for i in tm.query(Z)]).intersection(Z.buffer(6))
        if R.is_empty: _Q42['no road']+=1;continue
        block=[R]+[BL[i]['g'].buffer(.05) for i in tb.query(Z)]
        for i in ta.query(Z):
            if AR[i]['k'] in('water','pond','plaza','sea','river','pool'): block.append(AR[i]['g'])
        old=unary_union([w[i] for i in tw.query(Z)])
        add=R.buffer(2.06).intersection(Z).difference(unary_union(block)).difference(old.buffer(.01))
        add=[k for k in _pg(add,.05) if k.distance(old)<.05 and k.distance(n)<1.5]
        if not add: _Q42['no room']+=1;continue
        A=unary_union(add)
        i=max(tw.query(Z),key=lambda i:w[i].intersection(Z).area)
        g=_pg(w[i].union(A.buffer(.03)).buffer(.25).buffer(-.25).difference(unary_union(block)),.5)
        if not g: continue
        g=sorted(g,key=lambda z:-z.area);more=g[1:];g=g[0]
        # keep other pavements clear of it
        o=w[i];w[i]=g;xt.extend(more)
        k_=next((a for a in AR if a['k']=='walk' and a['g'].distance(n)<8),None)
        if k_ is not None: xa.append(dict(k_,g=A if A.geom_type=='Polygon' else max(A.geoms,key=lambda z:z.area)))
        _Q42['widened']+=1;_P42.append((round(n.centroid.x),round(n.centroid.y),round(A.area,1)))
    w.extend(xt);AR.extend(xa)
for _f in(_necks42,):
    try: _f()
    except Exception as _e: import traceback;print('list42',_f.__name__,'failed',traceback.format_exc()[-600:])
print('list42',dict(_Q42),_P42[:14])
