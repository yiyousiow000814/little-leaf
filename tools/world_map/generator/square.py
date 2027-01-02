# a road that runs along the side of a yard and slides into it turns in squarely instead; two lanes that leave a road side by side leave it as one
_sq=0;_YS=[u for a in AR if a['k'] in YK and not a.get('us') and a['g'].area>120 for u in poly(a['g'])];_yst=STRtree(_YS);_bsq=STRtree([b['g'] for b in BL if b['k'] not in keepk]);_bgs=[b['g'] for b in BL if b['k'] not in keepk]
for r in RD:
    if r['c'] not in CAR or r['c'] in('hw','ramp') or r['l'].length<30: continue
    for e in(0,-1):
        l=r['l'] if e==-1 else LineString(list(r['l'].coords)[::-1]);p=Point(l.coords[-1]);js=[j for j in _yst.query(p,predicate='dwithin',distance=3)]
        if not js: continue
        Y=min((_YS[j] for j in js),key=lambda g:g.distance(p));x=l.intersection(Y.exterior);s=min((l.project(Point(c)) for g in getattr(x,'geoms',[x]) for c in g.coords),default=l.length) if not x.is_empty else l.length
        if s<l.length-40 or s<16: continue
        q=l.interpolate(s);ex=Y.exterior;t=ex.project(q);a,b=ex.interpolate(t-1.5),ex.interpolate((t+1.5)%ex.length);ea=math.atan2(b.y-a.y,b.x-a.x);u=l.interpolate(max(0,s-7));ra=math.atan2(q.y-u.y,q.x-u.x)
        if abs(math.sin(ra-ea))>.62: continue
        back=next((v for v in np.arange(s,max(0,s-45),-1.5) if l.interpolate(v).distance(Y)>=8.5),None)
        if back is None or back<6: continue
        P_=l.interpolate(back);N_=shapely.shortest_line(P_,ex).coords[-1];m=ex.project(Point(N_));cs=[ex.project(Point(c)) for c in ex.simplify(.5).coords];w_=r['w']/2+2
        for _ in range(3):
            c=min(cs,key=lambda c:abs(c-m))
            if abs(c-m)<w_: m=c+(w_ if m>=c else -w_)
        N_=ex.interpolate(m%ex.length);d=math.dist((N_.x,N_.y),(P_.x,P_.y)) or 1;I_=(N_.x+(N_.x-P_.x)/d*1.2,N_.y+(N_.y-P_.y)/d*1.2);n=LineString(list(substring(l,0,back).coords)+[(N_.x,N_.y),I_])
        if any(_bgs[k].intersection(LineString([P_,N_]).buffer(r['w']/2)).area>.5 for k in _bsq.query(LineString([P_,N_]).buffer(r['w']/2),predicate='intersects')): continue
        r['l']=n if e==-1 else LineString(list(n.coords)[::-1]);_sq+=1;NT['road turned squarely into the yard']+=1
_A=next((r for r in RD if r['c']=='lane' and min(Point(c).distance(Point(6378,10588)) for c in(r['l'].coords[0],r['l'].coords[-1]))<3 and r['l'].length<420),None);_B=next((r for r in RD if r['c']=='lane' and min(Point(c).distance(Point(6383,10580)) for c in(r['l'].coords[0],r['l'].coords[-1]))<3 and r is not _A),None)
if _A and _B:
    l=_A['l'] if Point(_A['l'].coords[0]).distance(Point(6378,10588))<3 else LineString(list(_A['l'].coords)[::-1]);s=next((s for s in np.arange(10,l.length-20,2) if l.interpolate(s).distance(_B['l'])>24),None)
    if s: q=l.interpolate(s);m=_B['l'].interpolate(_B['l'].project(q));_A['l']=LineString([(m.x,m.y)]+list(substring(l,s,l.length).coords));NT['twin lanes leave as one']+=1
print('roads squared into yards',_sq)
