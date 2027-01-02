# last single places of the list: path round the roots, a notch in a field
_Q41=_c28.Counter()
def _roots41():
    r=_rd28((2126.4,3195.8),(1946.5,3372.7),c='trail')
    if r is None: _Q41['not found']+=1;return
    C=[c[:2] for c in r['l'].coords];k=[c for c in C if math.dist(c,(1949.7,3354.3))>22 and c[1]<3350];r['l']=LineString(k+[(1968.6,3344.5),(1969.3,3351),(1968,3358),(1964.6,3364.5),(1959.5,3369.3),(1953,3372),(1946.5,3372.7)]);_Q41['path round the roots']+=1
def _notch41():
    P=Point(10269,8741)
    for a in AR:
        if a['k']=='farm' and a['g'].distance(P)<1 and a['g'].area>9000:
            g=a['g'];o=[b['g'] for b in AR if b is not a and b['k'] in('green','farm','water') and b['g'].distance(P)<14 and b['g'].area<5e4];Z=P.buffer(14);W_=unary_union([r['l'].buffer(r['w']/2+1) for r in RD if r['l'].distance(P)<20])
            n=g.union(g.buffer(6).buffer(-6).intersection(Z).difference(unary_union(o+[W_])));q=_pg(n)
            if q: a['g']=max(q,key=lambda u:u.area);_Q41['notch']+=round(a['g'].area-g.area)
for _f in(_roots41,_notch41):
    try: _f()
    except Exception as _e: import traceback;print('list41',_f.__name__,'failed',traceback.format_exc()[-600:])
print('list41',dict(_Q41))
