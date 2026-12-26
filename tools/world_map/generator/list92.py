# closed plots get a way in: two works yards and the back plots of 白鹤城 and 枫林城
def _open92(q,w,post='woodpost'):
    z=q.buffer(w/2);hit=0;kk=None
    for l in list(LN):
        if l['k'] in('fence','lowwall','whitewall','hedge','wall2') and l['l'].distance(q)<w/2-.05:
            i=l['l'];s=i.project(q);t0=i.interpolate(max(0,s-.3));t1=i.interpolate(min(i.length,s+.3));u=i.difference(z)
            LN.remove(l);LN.extend(dict(l,l=g) for g in (u.geoms if hasattr(u,'geoms') else [u]) if g.length>.4)
            if not hit:
                a=math.atan2(t1.y-t0.y,t1.x-t0.x)
                for e in(-1,1):PT.append((post,round(q.x+e*w/2*math.cos(a),2),round(q.y+e*w/2*math.sin(a),2),round(a,3),1))
            hit+=1
    PT[:]=[p for p in PT if p[0] in('woodpost','grate','lamp') or not(p[0] in('bush','bushf','crate','barrel','tree','pot','shrub') and q.distance(Point(p[1:3]))<w/2+.4)]
    return hit
_cnt92=0
_P92=[(24837,6902),(24727,6822),(24726,6837),(24181,7103),(24163,7084),(24172,7095),(25926,11994),(25906,11992),(25938,11960),(25906,11977),(25923,11959),(26050,11919),(26046,11949),(25874,11994),(24866,6901),(25926,12006),(25908,11958),(25920,11940),(25907,11940),(26051,11930),(26021,11924),(26025,11944),(26027,11957)]
_Y92=[a for a in AR if a['k'] in('court','garden','jgarden','yard')]
_R92=unary_union([r['l'].buffer(r['w']/2) for r in RD if r['l'].distance(Point(25970,11960))<140 or r['l'].distance(Point(24800,6870))<120 or r['l'].distance(Point(24172,7095))<60]+[g for g in S['w'] if g.distance(Point(25970,11960))<140 or g.distance(Point(24800,6870))<120 or g.distance(Point(24172,7095))<60])
for x,y in _P92:
    a=min((a for a in _Y92 if a['g'].area<1700 and a['g'].distance(Point(x,y))<4),key=lambda a:a['g'].centroid.distance(Point(x,y)));g=a['g'];L=g.exterior;b=None;_N=[o['g'] for o in _Y92 if o is not a and o['g'].distance(g)<1.5];_f=_R92.intersection(g.buffer(8))
    for s in range(int(L.length*2)):
        q=L.interpolate(s/2)
        if any(q.distance(Point(c))<1.5 for c in g.minimum_rotated_rectangle.exterior.coords):continue
        d=_f.distance(q) if not _f.is_empty else 99;nb=min((o.distance(q) for o in _N),default=9)
        v=d if d<4 else 10+nb*3+d*.02
        if b is None or v<b[0]:b=(v,q)
    if b is None:print('none',x,y);continue
    h=_open92(b[1],1.5);_cnt92+=bool(h);print(a['k'],x,y,round(b[0],1),h,round(b[1].x),round(b[1].y))
print('works yards',_open92(LineString([(8243.6,8370.8),(8250.0,8384.6)]).interpolate(11),5),_open92(Point(13997.2,5256.3),7),'plots',_cnt92)
# the hard way from the lane into the yard beside the depot
_t92=min((r for r in RD if r['l'].distance(Point(8248.2,8380.8))<9),key=lambda r:r['l'].distance(Point(8248.2,8380.8)),default=None)
if _t92 is not None:
    q=_t92['l'].interpolate(_t92['l'].project(Point(8248.2,8380.8)));AR.append(dict(k='asphalt',pri=2.95,g=LineString([(q.x,q.y),(8248.8,8380.5)]).buffer(2.5,cap_style=2)));print('way in',round(q.distance(Point(8248.2,8380.8)),1))
# the tram outside the depot stands on its rails, not on the roof
for i,p in enumerate(PT):
    if p[0]=='tramcar' and abs(p[1]-24433.5)<.6 and abs(p[2]-13407.5)<.6:PT[i]=(p[0],24441.0,13404.4)+tuple(p[3:]);print('tram on its rails')
