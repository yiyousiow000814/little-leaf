# squares where people walk (exec'd in final.py before net.py): no road runs across a square; cars and buses go round it
def _pz(x,y): return min((a for a in areas if a['k']=='plaza'),key=lambda a:a['g'].distance(Point(x,y)))
def _clr(g,why):                              # houses keep off a street that became wider
    n=0
    for b in list(blds):
        if not b['g'].intersects(g): continue
        if b.get('n') or b['g'].intersection(g).area/b['g'].area<.12:
            q=b['g'].centroid;e=g.boundary;c=g.centroid;m=0;l=min((r['l'] for r in roads if r['l'].buffer(.1).intersects(g)),key=lambda l:l.distance(q));z=l.interpolate(l.project(q));u=(q.x-z.x,q.y-z.y);h=math.hypot(*u) or 1
            while affinity.translate(b['g'],u[0]/h*m,u[1]/h*m).intersects(g) and m<8: m+=.4
            b['parts']=[(p[0]+u[0]/h*m,p[1]+u[1]/h*m,*p[2:]) for p in b['parts']];b['g']=affinity.translate(b['g'],u[0]/h*m,u[1]/h*m)
        else: blds.remove(b);n+=1
    print(why,'houses removed',n)
# ---- 旧城: the ring round the clock-tower square carries the traffic, everything inside it is for feet
_p=_pz(10120,10210);_ring=min((r for r in roads if r['n']=='内环街'),key=lambda r:r['l'].distance(_p['g']));_ring['c']='street';_ring['w']=7.
_in=Polygon(_ring['l'].coords).buffer(0);_edge=_p['g'].buffer(-.3);_new=[]
for r in list(roads):
    if r['c'] not in('main','street','lane') or r is _ring or not r['l'].intersects(_in.buffer(-2)): continue
    o=[u for u in getattr(r['l'].difference(_in),'geoms',[r['l'].difference(_in)]) if u.length>4];i=[u for u in getattr(r['l'].intersection(_in).difference(_edge),'geoms',[r['l'].intersection(_in).difference(_edge)]) if u.geom_type=='LineString' and u.length>4]
    roads.remove(r)
    for u in o: _new.append({**r,'l':u})
    for u in i:
        _new.append({**r,'l':u,'c':'ped','w':max(4.6,min(r['w'],6.))})
        s=u.length if u.interpolate(0).distance(_p['g'])<u.interpolate(u.length).distance(_p['g']) else 0
        z=u.interpolate(abs(s-6));z2=u.interpolate(abs(s-8));t=math.atan2(z2.y-z.y,z2.x-z.x);w=max(4.6,min(r['w'],6.));[pt('bollard',*off(z.x,z.y,t,0,v),0,1) for v in np.arange(-w/2+.6,w/2,1.5)]
roads+=_new;_clr(_ring['l'].buffer(4.6),'旧城内环')
labels[:]=[l for l in labels if not(l.get('c')=='street' and _p['g'].contains(Point(l['x'],l['y'])))]
# ---- 森林小镇: the four roads meet a street that runs round the square
_p=_pz(3450,7670);_c=_p['g'].centroid;_rl=LineString(list(_p['g'].buffer(-4.2).simplify(.3).exterior.coords));_inn=_p['g'].buffer(-8.6);_all=_p['g'];_p['g']=_inn
for r in roads:
    if r['c'] in('main','street','lane') and r['l'].intersects(Polygon(_rl.coords)):
        d=r['l'].difference(Polygon(_rl.coords));r['l']=max(getattr(d,'geoms',[d]),key=lambda u:u.length)
roads.append(dict(c='street',n='年轮环街',l=_rl,w=6.6,isl=None,br=[],tn=[],town=1))
for a_ in np.arange(.4,6.3,.785): pt('bollard',_c.x+(31 if 0 else 0)+_inn.bounds[2]*0+math.cos(a_)*(_inn.bounds[2]-_inn.bounds[0])/2*.98,_c.y+math.sin(a_)*(_inn.bounds[3]-_inn.bounds[1])/2*.98)
for r in list(roads):
    if r['n'] in('年轮大街','南木路','老林路','蜂蜜街'):
        q=min((Point(r['l'].coords[i]) for i in(0,-1)),key=lambda q:q.distance(_c)); v=(q.x-_c.x,q.y-_c.y);h=math.hypot(*v)
        if h<60: pt('zebra',q.x-v[0]/h*1.2,q.y-v[1]/h*1.2,math.atan2(v[1],v[0]),1)
# ---- 雪山村庄: the street keeps to the east side of the square
_p=_pz(11450,2980);_r=min((r for r in roads if r['n']=='炉火街'),key=lambda r:r['l'].distance(Point(11450,2980)));x0,y0,x1,y1=_p['g'].bounds;_L=_r['l'];s0,s1=sorted((_L.project(Point(11462,y0-6)),_L.project(Point(11441,y1+8))))
A_=list(sub(_L,0,s0).coords) if 'sub' in globals() else None
from shapely.ops import substring as _sb9
A_=list(_sb9(_L,0,s0).coords);B_9=list(_sb9(_L,s1,_L.length).coords);south=A_[0][1]>A_[-1][1]
_m=[(x1-5,y0+7),(x1-3.6,y0+18),(x1-3.6,y1-20),(x1-6,y1-9),(x1-16,y1-3.4),(x0+27,y1-1)];_m=_m[::-1] if south else _m
_mm=smooth([A_[-2],A_[-1],*_m,B_9[0],B_9[1]],7);_r['l']=LineString(A_[:-1]+[p for p in _mm if min(math.dist(p,A_[-1]),1e9)>.5 and True][0:]+B_9[1:]) if len(A_)>2 and len(B_9)>2 else _r['l']
_co=[];[_co.append(p) for p in _r['l'].coords if not _co or math.dist(p,_co[-1])>.8];_r['l']=LineString(_co)
_g=_p['g'].difference(_r['l'].buffer(6));_p['g']=max(getattr(_g,'geoms',[_g]),key=lambda u:u.area).buffer(-1).buffer(1)
_k=[]
for p in pts:                                 # benches, fires and the fountain stay in the square
    if x0<p[1]<x1 and y0<p[2]<y1 and _r['l'].distance(Point(p[1],p[2]))<5.5: q=_p['g'].buffer(-3);z=q.exterior.interpolate(q.exterior.project(Point(p[1],p[2])));_k.append((p[0],z.x,z.y,*p[3:]))
    else: _k.append(p)
pts[:]=_k;_clr(_r['l'].buffer(3.9),'炉火街')
print('walk zones',sum(r['c']=='ped' for r in roads),'streets for feet only')
