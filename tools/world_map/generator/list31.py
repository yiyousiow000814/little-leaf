# more single places (after list29)
_Q31=_c28.Counter()
def _knot31():
    r=_rd28((16836,7891.4),(16812.4,7938))
    if r: _clip28(r['l'].buffer(r['w']/2+1.2).intersection(box(16810,7894.5,16840,7925)).union(Polygon([(16819,7897),(16834,7897),(16834,7915),(16819,7915)])),('f','pa','ed'));C=[(16836,7891.4),(16834.5,7896),(16830.5,7901),(16827.6,7906),(16825.9,7912.5),(16825.2,7918),(16824.4,7922.2)]+[p[:2] for p in r['l'].coords if p[1]>7925];l=_soft27(LineString(C));r['l']=l;_way28(substring(l,1.5,l.project(Point(16823,7926))),r['w']);_Q31['knot in a path']+=1
def _lake31():                                                # the lake road of the oasis keeps its own paving past the end of the gate road
    r=next((r for r in RD if r.get('n')=='环湖路' and r['l'].distance(Point(14235,7206))<12),None)
    if r is None: return
    a,b=sorted((r['l'].project(Point(14199,7208)),r['l'].project(Point(14266,7242))));l=substring(r['l'],a-1,b+1)
    if l.length>140: return
    z=l.buffer(r['w']/2+.05,cap_style=2);src=[(m,g) for m,v in S['m'].items() for g in v if g.intersects(z)];m=2;mv=[]
    for k,g in src:
        if k==m: continue
        q=[u for u in _pg(g.intersection(z),.3)];mv+=q;S['m'][k][:]=[u for u in S['m'][k] if u is not g]+_pg(g.difference(z),.3)
    t=[u for u in S['m'][m] if u.distance(z)<.2];i={id(u) for u in t};S['m'][m][:]=[u for u in S['m'][m] if id(u) not in i]+_pg(unary_union([u.buffer(.05) for u in t+mv]).buffer(-.05))
    S['bo'][:]=[q for q in S['bo'] if q.distance(l)>r['w']/2+1 and q.distance(l)<1e9 or q.distance(l)>30]
    g=next((q for q in RD if q.get('n')=='北门路' and q['l'].distance(l)<25),None)
    if g:
        e=min((0,g['l'].length),key=lambda s:g['l'].interpolate(s).distance(l));s=1 if e==0 else -1
        for d in range(0,30):
            p=g['l'].interpolate(e+s*d*.5)
            if p.distance(l)>r['w']/2+.3: break
        o=g['l'].interpolate(e+s*(d*.5+2));t=((o.x-p.x)/2,(o.y-p.y)/2);h=g['w']/2+4;M=unary_union([u for v in S['m'].values() for u in v if u.distance(p)<30]);x=[u for u in _ln(LineString([(p.x-t[1]*h,p.y+t[0]*h),(p.x+t[1]*h,p.y-t[0]*h)]).intersection(M),1) if u.distance(p)<1]
        S['bo'].extend(x)
    _Q31['one paving along the lake']+=1
def _misc31():
    for s in W['seaways']:
        if s['n']=='半岛沿岸船': c=list(s['l'].coords);s['l']=LineString([c[0]]+[p for p in c if p[0]>12900]);_Q31['ship line without a stray end']+=1
    z=Polygon([(9768,832),(9789.5,838),(9790.8,846),(9789.6,853),(9790,864),(9768,864)]);M=[g for v in S['m'].values() for g in v if g.intersects(z)]
    if M: S['w'][:]=[u for g in S['w'] for u in(_pg(g.difference(z),.3) if g.intersects(z) else [g])];_clip28(z,('m',));_clip28(z,('ed','pa'));e=LineString([(9793,836),(9790.9,841),(9790.6,847),(9789.8,853),(9791.5,859)]);U=unary_union([g for v in S['m'].values() for g in v if g.distance(z)<20]);S['w'].extend(_pg(e.buffer(1.9,cap_style=1).difference(U).difference(unary_union([b['g'] for b in BL if b['g'].distance(z)<15] or [Point(0,0).buffer(.1)])),.5));_Q31['round end taken off the corner']+=1
for _f in(_knot31,_lake31,_misc31):
    try: _f()
    except Exception as _e: import traceback;print('list31 failed',_f.__name__,traceback.format_exc()[-500:])
print('list31',dict(_Q31))
