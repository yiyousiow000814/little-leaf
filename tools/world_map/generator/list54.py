# list54.py: 1370 one road surface in front of the gate of the rubbish depot (the drawn patch in marks.js is gone); 1380 the pavement round the upper ring of the cloud town drawn as one curve
def _redraw54(C,close,open_,side,add=None,walk=True):          # inside C the carriageways and pavements are drawn anew from their own outline
    b=C.buffer(25).bounds;ms=[(m,i,g) for m,v in S['m'].items() for i,g in enumerate(v) if g.intersects(C)];O=unary_union([_clip49(g,*b).buffer(.03) for *_,g in ms]);k9=max(((g.intersection(C).area,m) for m,i,g in ms))[1]
    A=O.union(add) if add is not None else O
    N=A.buffer(close).buffer(-close-open_).buffer(open_);hb=unary_union([z['g'].buffer(.4) for z in BL if z['g'].distance(C)<5] or [Polygon()]);N=N.difference(hb).intersection(C)
    for m,i,g in ms: S['m'][m][i]=None
    for m in S['m']: S['m'][m][:]=[g for g in S['m'][m] if g is not None]
    for m,i,g in ms: S['m'][m].extend(_pg(g.difference(C),.3))
    S['m'][k9].extend(_pg(N.buffer(.05),.3));U=N.union(O.difference(C)).buffer(.06).buffer(-.03)
    if walk:
        wi=[i for i,g in enumerate(S['w']) if g.intersects(C)];w0=unary_union([_clip49(S['w'][i],*b).buffer(.03) for i in wi]);w=N.buffer(side).difference(U).difference(hb).intersection(C);w=w.buffer(-.4).buffer(.4)
        out=[g for i in wi for g in _pg(S['w'][i].difference(C),.5)];S['w'][:]=[g for i,g in enumerate(S['w']) if i not in set(wi)]+out+_pg(w.buffer(.04),1)
        ai=[a for a in AR if a['k']=='walk' and a['g'].intersects(C)];AR[:]=[a for a in AR if not any(a is z for z in ai)];AR.extend(dict(a,g=g) for a in ai for g in _pg(a['g'].difference(C),.5));AR.extend(dict(ai[0],g=g) for g in _pg(w.buffer(.04),1))
        for a in AR:
            if a['k'] in('grassverge','verge') and a['g'].intersects(C): a['g']=a['g'].difference(U.union(w))
    S['ed'][:]=[u for e in S['ed'] for u in(_ls48(e.difference(C)) if e.intersects(C) else [e])];S['ed'].extend(_ln48(U.boundary.intersection(C)));print('redrawn',C.centroid.coords[0],round(O.intersection(C).symmetric_difference(N).area))
    return N
_c,_s=math.cos(.3),math.sin(.3)
_l=[268.0,-163.7,271.6,-170.9,273.2,-177.3,276.7,-177.5,279.1,-173.0,278.9,-169.2,275.8,-161.5]
_ap=Polygon([(13480+x*_c-y*_s,6623+x*_s+y*_c) for x,y in zip(_l[::2],_l[1::2])]);print('apron',_ap.centroid.coords[0])
_redraw54(Point(13793,6542).buffer(17),5,1.5,0,add=_ap,walk=False)
_redraw54(Point(13981,2964).buffer(26),6,1.9,2.0)
import pickle
# 1280: where streams meet, all banks are one outline: the points and steps between the pieces go
for _P,_R,_r in(((12637,4078),58,14),):
    _k=Point(_P).buffer(_R);_I=[a for a in AR if a['k']=='water' and a.get('brook') is not None and a['g'].intersects(_k) or a['k']=='water' and a['g'].within(_k)];_A=unary_union([a['g'].buffer(.03) for a in _I]+[pickle.load(open('/tmp/h/water51.pkl','rb')).intersection(_k.buffer(70)).buffer(.03)]).intersection(_k.buffer(60))
    _c=_A.buffer(_r).buffer(-_r);_o=_c.buffer(-6).buffer(6);_V=_o.union(unary_union([g.buffer(.05) for g in _pg(_c.difference(_o),25)] or [Polygon()])).buffer(3).buffer(-3).intersection(_k);print('streams meet',_P,len(_I),round(_V.symmetric_difference(_A.intersection(_k)).area))
    for a in _I: a['g']=a['g'].difference(_k)
    AR[:]=[a for a in AR if not a['g'].is_empty];_big=max((a for a in _I if not a['g'].is_empty),key=lambda a:a['g'].area);_big['g']=unary_union([a['g'].buffer(.05) for a in _I if not a['g'].is_empty]+[_V.buffer(.05)]);AR[:]=[a for a in AR if a is _big or not any(a is z for z in _I)]
    PT[:]=[p for p in PT if not _V.contains(Point(p[1:3]))]
