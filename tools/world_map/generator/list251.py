# a yard that vehicles drive out of keeps its open mouth on the road; ragged pavement edges drawn smooth; two farm entrances
import pickle as _pk,shapely,gc
_O=_pk.load(open('/tmp/bt/w232.pkl','rb'));_os=_O['surf'];_Y=[(q[0],q[1]) for q in json.load(open('/tmp/bt/yd251.json'))]
_Y+=[q for q in((23883,13167),(23648,13157),(21284,12858),(10504,10177),(14139,7644),(14145,8813),(14303,7548),(20578,13443)) if not any(math.dist(q,v)<6 for v in _Y)];Z=[]
def _ap(g,k): return [q for q in getattr(g,'geoms',[g]) if q.geom_type==k and (q.area>.02 if k=='Polygon' else q.length>.05)]
_D=[Point(*q).buffer(11) for q in _Y];_DU=unary_union(_D)
def _sw(new,old,kind):
    o=[]
    for g in new:
        o+=[g] if not g.intersects(_DU) else _ap(g.difference(_DU),kind)
    ins=[u for g in old if g.intersects(_DU) for u in _ap(g.intersection(_DU),kind)]
    if kind=='LineString': return o+ins
    for u in ins:                                                          # joined again to the piece it was cut from
        js=[j for j,g in enumerate(o) if g.distance(u)<.02 and g.buffer(.02).intersection(u.boundary).length>.3]
        v=unary_union([u.buffer(.02)]+[o[j].buffer(.02) for j in js]).buffer(-.02);o=[g for j,g in enumerate(o) if j not in set(js)]+_ap(v,'Polygon')
    return o
for k in S['m']: S['m'][k]=_sw(S['m'][k],_os['m'].get(k,[]),'Polygon')
S['w'][:]=_sw(S['w'],_os['w'],'Polygon')
for k in('ed','mo','bo','pa'): S[k][:]=_sw(S[k],_os[k],'LineString')
_a=[a for a in AR if a['k'] in('walk',) and a['g'].intersects(_DU)];_ao=[a for a in _O['areas'] if a['k']=='walk' and a['g'].intersects(_DU)];print('walk areas there',len(_a),len(_ao))
print('mouths open again',len(_Y));Z+=[[*q,7] for q in _Y]
for x,y,r in((25142,9932,16),(25177,10280,12),(24606,6905,13),(16608,10862,5)):
    C=Point(x,y).buffer(r);D=C.buffer(12);wi=[i for i,g in enumerate(S['w']) if g.intersects(D)];mg=[g for v in S['m'].values() for g in v if g.intersects(D)]
    M=unary_union([g.intersection(D).buffer(.03) for g in mg]);U=unary_union([M]+[S['w'][i].intersection(D).buffer(.03) for i in wi]);F=U.buffer(3,quad_segs=20).buffer(-6,quad_segs=20).buffer(3,quad_segs=20)
    H=unary_union([b['g'] for b in BL if b['g'].intersects(D)]+[M]);ad=[q for q in _ap(F.difference(U).intersection(C).difference(H),'Polygon') if q.area<9];rm=[q for q in _ap(U.difference(F).intersection(C).difference(M),'Polygon') if q.area<4]
    for q in ad:
        q=q.buffer(.04).difference(H);j=min(wi,key=lambda i:S['w'][i].distance(q));S['w'][j]=max(_ap(unary_union([S['w'][j].buffer(.02),q.buffer(.02)]).buffer(-.02),'Polygon'),key=lambda g:g.area)
    if rm:
        R=unary_union(rm).buffer(.03)
        for i in wi:
            if S['w'][i].intersects(R): S['w'][i]=max(_ap(S['w'][i].difference(R),'Polygon') or [S['w'][i]],key=lambda g:g.area)
    print('edge smoothed',x,y,'+',round(sum(q.area for q in ad),1),'-',round(sum(q.area for q in rm),1));Z.append([x,y,8])
_p=Point(21462,13572);n0=len(S['f']);S['f'][:]=[g for g in S['f'] if not(g.area<25 and g.distance(_p)<6)];print('scrap of path out',n0-len(S['f']));Z.append([21462,13572,9])
print('old roads there',[(r['c'],r.get('n'),[tuple(round(v) for v in c) for c in r['l'].coords][-4:]) for r in _O['roads'] if r['l'].distance(Point(25843,6742))<9],[round(g.area,1) for g in _os['f'] if g.distance(Point(25843,6742))<5])
_q=Polygon([(25838.6,6744.5),(25841.4,6740),(25842.6,6734.2),(25848.8,6739),(25846.5,6741.5),(25843.6,6748.5)]).buffer(-.6).buffer(1.2).buffer(-.6);_ya=min((a for a in AR if a['k']=='yard'),key=lambda a:a['g'].distance(Point(25830,6760)));_ya['g']=max(_ap(unary_union([_ya['g'],_q]).buffer(.6).buffer(-1.2).buffer(.6).simplify(.03),'Polygon'),key=lambda g:g.area);Z.append([25843,6742,9])
json.dump(Z,open('/tmp/bt/z251.json','w'));del _O;gc.collect()
