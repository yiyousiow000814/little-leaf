# where the rivers meet the sea: the banks open like a funnel into the coast, the river stops there and its colour fades into the sea (exec'd in wl.py)
MOUTHS=[]
def _along(l,s): p=l.interpolate(max(0,min(l.length,s)));return p.x,p.y
def _flare(l,s0,w,L,out,grow,seed):
    """funnel round line l: from width w at s0-L to grow*w at the coast s0"""
    r=random.Random(seed);f=[r.uniform(0,6) for _ in range(4)];a=[];b=[]
    for s in np.arange(s0-L,s0+out+.1,max(1.5,L/40)):
        t=(s-s0+L)/(L+out);p,q=_along(l,s-3),_along(l,s+3);d=math.hypot(q[0]-p[0],q[1]-p[1]) or 1;nx,ny=-(q[1]-p[1])/d,(q[0]-p[0])/d;x,y=_along(l,s)
        k=t*t*(3-2*t);h=w/2*(1+(grow-1)*k);m=w*.16*k
        u=h+m*(math.sin(t*7+f[0])+.6*math.sin(t*15+f[1]));v=h+m*(math.sin(t*6+f[2])+.6*math.sin(t*13+f[3]));a.append((x+nx*u,y+ny*u));b.append((x-nx*v,y-ny*v))
    return Polygon(a+b[::-1]).buffer(0)
for i,(p,w) in enumerate(WAT['rl']):
    if LAND.contains(Point(p[-1])): continue
    l=LineString(p);w=float(w[-1]) if hasattr(w,'__len__') else float(w);w=max(w,sum(1 for _ in ()) or w)
    main=max(LAND.geoms,key=lambda g:g.intersection(l).length);s0=max(l.project(q) for q in (lambda x:[Point(c) for g in getattr(x,'geoms',[x]) for c in g.coords])(l.intersection(main)))
    a=_along(l,s0-60);b=_along(l,s0-4);d=math.dist(a,b);e=(a[0]+(b[0]-a[0])/d*(64+w*2.5),a[1]+(b[1]-a[1])/d*(64+w*2.5));from shapely.ops import substring
    l=LineString(list(substring(l,0,s0-4).coords)+[e]);L=max(70,min(340,w*4.6));tw=RIVS[i].intersection(LineString([off_ for off_ in (lambda x,y,nx,ny:[(x-nx*w*2,y-ny*w*2),(x+nx*w*2,y+ny*w*2)])(*_along(l,s0-L),-(b[1]-a[1])/d,(b[0]-a[0])/d)])).length or w
    w=max(4,min(w*1.3,tw));E=_flare(l,s0,w,L,w*1.1,2.7,40+i);cut=_flare(l,s0,w,L,w*2.4,2.7,40+i);head=Point(_along(l,s0-L)).buffer(L*.42);zone=Point(_along(l,s0)).buffer(L*1.25)
    n_=LAND.difference(cut.difference(head));r=w*.5;sm=n_.intersection(zone.buffer(60)).buffer(-r*.5).buffer(r*1.2).buffer(-r*.7);LAND=make_valid(unary_union([n_.difference(zone),sm.intersection(zone)]).buffer(.4).buffer(-.4))
    LAND=unary_union([g for g in getattr(LAND,'geoms',[LAND]) if g.geom_type=='Polygon' and g.area>500])
    far=Point(_along(l,s0+w*4+40)).buffer(w*4+40-w*.5);RIVS[i]=make_valid(unary_union([RIVS[i].difference(Point(_along(l,s0)).buffer(L*.98)).difference(affinity.translate(zone,0,0).difference(LAND.buffer(w)))]+[E.intersection(zone)]+[RIVS[i].intersection(LAND)]).buffer(.5).buffer(-.5));RIVS[i]=max(getattr(RIVS[i],'geoms',[RIVS[i]]),key=lambda g:g.area)
    MOUTHS.append(dict(i=i,l=l,s0=s0,w=w,L=L,g0=_along(l,s0-L*.42),g1=_along(l,s0+w*.55),zone=zone));print('mouth',i,[round(v) for v in _along(l,s0)],'w',round(w),'L',round(L)) if __name__=='__main__' else None
    x0,y0,x1,y1=[int(v/6) for v in zone.buffer(120).bounds];x0,y0=max(0,x0),max(0,y0);x1,y1=min(H.shape[1]-1,x1),min(H.shape[0]-1,y1);from PIL import ImageDraw as _ID   # distance to the shore, near the new banks
    im=Image.new('L',(x1-x0,y1-y0),0);dr_=_ID.Draw(im)
    for g in LAND.geoms:
        if g.intersects(zone.buffer(400)): dr_.polygon([(x/6-x0,y/6-y0) for x,y in g.exterior.coords],fill=1)
    m_=np.asarray(im)>0;sd_=(ndi.distance_transform_edt(~m_)-ndi.distance_transform_edt(m_))*6;Y_,X_=np.mgrid[y0:y1,x0:x1]*6.;k_=np.clip((L*1.25+110-np.hypot(X_-_along(l,s0)[0],Y_-_along(l,s0)[1]))/110,0,1);SD[y0:y1,x0:x1]=SD[y0:y1,x0:x1]*(1-k_)+np.maximum(sd_,-240)*k_ if 0 else np.where((k_>0)&(np.abs(sd_)<150),sd_*k_+SD[y0:y1,x0:x1]*(1-k_),SD[y0:y1,x0:x1])
Z['sd']=SD
