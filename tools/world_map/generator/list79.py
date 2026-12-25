# bus stops moved too far: into a junction mouth, onto the head of a bridge, close to a level crossing, under an awning.  Each goes on along its road to the nearest place where the kerb is whole
exec('\n'.join(open('/tmp/h/list61.py').read().split('\n')[:28]))
_k79=[i for i,g in enumerate(S['w']) if g.area<8 and g.distance(Point(6605,15147))<1]
for i in _k79[::-1]: S['w'].pop(i)
_L79=[r['l'].difference(unary_union([u.buffer(1) for u in r['tn']])) if r.get('tn') else r['l'] for r in W['rails']];_L79=[g for g in _L79 if not g.is_empty];_lt79=_T48(_L79)
def _ok79(i,x,wall):
    c=Point(x[0][0][1]);r=_RS61[int(_RT61.nearest(c))];l=r['l'];s=l.project(c);q=l.interpolate(s);t=_dl61(r)(s);n=(-t[1],t[0]);o=(c.x-q.x)*n[0]+(c.y-q.y)*n[1];e=1 if o>0 else -1
    for u in(-8,-6,-3,0,3,6,8):
        v=0
        while v<9 and len(_mt61.query(Point(c.x+t[0]*u+n[0]*e*v,c.y+t[1]*u+n[1]*e*v),predicate='intersects')): v+=.25
        if not .8<v<3.1: return False
    if any(u.distance(c)<11 for k in('ov','br') for u in (r.get(k) or []) if hasattr(u,'distance')): return False
    if any(_L79[j].distance(c)<19 for j in _lt79.query(c,predicate='dwithin',distance=19)): return False
    for j,p in enumerate(PT):
        if abs(p[1]-c.x)<30 and abs(p[2]-c.y)<30 and j not in wall and j!=i:
            d=math.dist(p[1:3],c.coords[0]);a=abs((p[1]-c.x)*t[0]+(p[2]-c.y)*t[1])
            if p[0]=='busbox' and a<14.5: return False
            if p[0][:3]=='bs_' and d<9 and ((p[1]-q.x)*n[0]+(p[2]-q.y)*n[1])*e>0: return False
    for _,g in x[0][1:]:
        if len(_mt61.query(Point(g).buffer(.45),predicate='intersects')): return False
    return True
for X,Y in((6602,15148),(4003,7602),(6042,5646),(11697,6612)):
    i=min((i for i,p in enumerate(PT) if p[0]=='busbox'),key=lambda i:math.dist(PT[i][1:3],(X,Y)));hit=None
    for d in range(1,90):
        for s in(1,-1):
            x=_slide61(i,d*s)
            if x and _ok79(i,x,{m[0] for m in x[0]}): hit=(d*s,x);break
        if hit: break
    if hit:
        for j,g in hit[1][0]: z=PT[j];PT[j]=(z[0],round(g[0],2),round(g[1],2),round(z[3]+hit[1][1],4),*z[4:])
    print('stop',X,Y,'goes',hit and hit[0],'things',hit and len(hit[1][0]),hit and hit[1][0][0][1])
def _near79(x,y,k,d=4): return min((i for i,p in enumerate(PT) if p[0][:3]==k and math.dist(p[1:3],(x,y))<d),key=lambda i:math.dist(PT[i][1:3],(x,y)))
def _sign79(X,Y,at,shx,shy):                                   # no room for a second place: only a sign stands on this side
    j=_near79(shx,shy,'bs_');PT[j]=('bs_pole',*at,*PT[j][4:]);PT.pop(_near79(X,Y,'bus'))
_sign79(9319.9,7008,(9305.1,7009.9,-.35),9320.1,7004.2)
_sign79(1885.7,8643.7,(1918.9,8628.4,-2.67),1888.4,8646.5)
i=_near79(18552.5,7383.8,'bus');p=PT[i];r=_RS61[int(_RT61.nearest(Point(p[1:3])))];c=r['l'].interpolate(r['l'].project(Point(p[1:3])));h=math.dist(p[1:3],(c.x,c.y));k=(r['w']/2+.7)/h
_sign79(18589.5,7355.5,(round(c.x-(p[1]-c.x)*k,2),round(c.y-(p[2]-c.y)*k,2),round(p[3]+math.pi,4)),18590.6,7359.2)
for n,x,y,a,b in(('bus',8449.4,6813.6,8468,6802.4),('bs_',8450,6817.3,8468.4,6806.2)): i=_near79(x,y,n);PT[i]=(PT[i][0],a,b,2.64,*PT[i][4:])
i=_near79(10712.1,10121.7,'bus');x=[(_near79(10712.1,10121.7,'bus'),0),(_near79(10710.9,10125.4,'bs_'),0)]
for i,_ in x: z=PT[i];PT[i]=(z[0],z[1]+4.4,z[2]-.4,*z[3:])
S['w'].append(Polygon([(10106.3,10582.05),(10112,10582.3),(10112,10585.2),(10106.3,10584.85)]))      # the pavement goes on over the culvert
print('signs only, moved back, pavement over the culvert')
