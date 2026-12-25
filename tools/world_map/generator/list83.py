# the moved stops get a paved place up to the kerb; no kerb bay on the bridge over the railway
_sq83=lambda x,y,t,a,b:Polygon([(x+u*math.cos(t)-v*math.sin(t),y+u*math.sin(t)+v*math.cos(t)) for u,v in((-a,-b),(a,-b),(a,b),(-a,b))])
_M83=[g for v in S['m'].values() for g in v]
for X,Y in((4009,7598),(11736,6598)):
    p=min((p for p in PT if p[0][:3]=='bs_'),key=lambda p:math.dist(p[1:3],(X,Y)));b=min((q for q in PT if q[0]=='busbox'),key=lambda q:math.dist(q[1:3],p[1:3]))
    pad=unary_union([_sq83(p[1],p[2],p[3],4,1.5),_sq83(p[1]*.6+b[1]*.4,p[2]*.6+b[2]*.4,p[3],4,1.4)]).convex_hull;g=pad.difference(unary_union([m for m in _M83 if m.distance(pad)<1]))
    g=max(getattr(g,'geoms',[g]),key=lambda a:a.area);S['w'].append(g);print('paved place',X,Y,round(g.area),'shelter to box',round(math.dist(p[1:3],b[1:3]),1))
_n=[p for p in PT if math.dist(p[1:3],(9329,7013))<7];print(_n)
PT[:]=[p for p in PT if not (p[0]=='kbay' and math.dist(p[1:3],(9329,7013))<2)]
