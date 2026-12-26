# the straight little water channels of the oasis gardens and salt works become real channels: even width, joined to each other and to their source (after irrig.py)
_mv=[];_w9=[]
for a in areas:
    if a['k']!='water' or a.get('brook') or a['g'].is_empty: continue
    r=list(a['g'].minimum_rotated_rectangle.exterior.coords);d0,d1=math.dist(r[0],r[1]),math.dist(r[1],r[2])
    if min(d0,d1)>5 or max(d0,d1)<60: continue
    m=lambda p,q:((p[0]+q[0])/2,(p[1]+q[1])/2);l=[m(r[0],r[1]),m(r[2],r[3])] if d0<d1 else [m(r[1],r[2]),m(r[3],r[0])];_w9.append((min(d0,d1),l));_mv.append(id(a))
areas[:]=[a for a in areas if id(a) not in _mv];_big9=[LineString(l) for w,l in _w9 if w>=2.5]
for l in _big9:                              # the main channel starts at the nearest open water
    a,b=l.coords;W_=min([LAKES]+RIVS+[LAND.boundary],key=lambda g:g.distance(l));e=min((a,b),key=lambda p:W_.distance(Point(p)));f=b if e==a else a;bd=W_ if W_.geom_type.endswith('LineString') else W_.boundary;q=bd.interpolate(bd.project(Point(e)));co=[(q.x,q.y)]*(0<LAKES.distance(Point(e)) and 3<math.dist((q.x,q.y),e)<420)+[e,f];lines.append(dict(k='canal',l=LineString(co)));pt('sluice',*(LineString(co).interpolate(9).coords[0]),math.atan2(f[1]-e[1],f[0]-e[0]),1.1);print('runnel source',round(math.dist((q.x,q.y),e)))
for w,l in _w9:
    if w>=2.5: continue
    _d=LineString(l).difference(LAKES.buffer(1.5));_d=[u for u in getattr(_d,'geoms',[_d]) if u.length>14]
    if not _d: continue
    l=[max(_d,key=lambda u:u.length).coords[i_] for i_ in(0,-1)];g=LineString(l);M=min(_big9,key=lambda b:b.distance(g));e=min(l,key=lambda p:M.distance(Point(p)));f=l[1] if e==l[0] else l[0];q=M.interpolate(M.project(Point(e)));co=([(q.x,q.y)] if 1<math.dist((q.x,q.y),e)<40 else [])+[e,f];lines.append(dict(k='ditch',l=LineString(co)));an=math.atan2(f[1]-e[1],f[0]-e[0]);pt('sluice',*off(*co[0],an,3,0),an,.62)
    g=LineString(co)
    for t in np.arange(18,g.length-6,24): z=g.interpolate(t);[lines.append(dict(k='notch',l=LineString([(z.x,z.y),off(z.x,z.y,an,0,s_*2.6)]))) for s_ in(-1,1)]
print('runnels',len(_w9))
if DYE.ok:                                   # 漂布溪: a real stream, down from a spring, past the dye works, on to the sea
    A_,B_=DYE(-46,0),DYE(46,0);A_,B_=(A_,B_) if hz(*A_)>=hz(*B_) else (B_,A_);yy,xx=np.ogrid[:_iN,:_iM];d9=np.hypot((xx*_IS-A_[0]),(yy*_IS-A_[1]));top=_lead(A_,(d9>90)&(d9<420)&(_ih>hz(*A_)+1)&(_solid==0),9000,1);dn=_lead(B_,_src|_sea,15000,0)
    co=(list(top.coords)[::-1] if top is not None else [A_])+[DYE(-20 if hz(*DYE(-46,0))>=hz(*DYE(46,0)) else 20,2.4),DYE(8,-2)]+(list(dn.coords) if dn is not None else [B_]);co=[co[0]]+[c for a_,c in zip(co,co[1:]) if math.dist(a_,c)>.5];g=LineString(smooth(co[::2]+[co[-1]],4)).simplify(.4);lines.append(dict(k='stream',l=g));RES.append(g.buffer(3));_cu.append(g.buffer(3.5));print('dye stream',round(g.length),top is not None,dn is not None)
    if top is not None: area('water',affinity.translate(ell(0,0,17,12,20,.3,.2,3),*co[0]));[pt('stone',co[0][0]+18*math.cos(t),co[0][1]+13.5*math.sin(t),t*3,.3+.75*abs(math.sin(t*7))) for t in(.3,.55,1.2,2.2,2.45,3.3,3.9,4.1,5.2)]
    else: area('water',affinity.translate(ell(0,0,19,13,20,.4,.2,3),*A_));[pt('stone',A_[0]+20*math.cos(t),A_[1]+14.5*math.sin(t),t*3,.3+.75*abs(math.sin(t*7))) for t in(.3,.55,1.2,2.2,2.45,3.3,3.9,4.1,5.2)];pt('reeds',A_[0]-7,A_[1]+4,0,1)
    [pt('stone',*DYE(6+i*.9,-4+i*1.9),0,.45) for i in range(5)];[pt('cloth' if i%2 else 'cloth_w',*DYE(-36+i*13,8.6),DYE.a,1) for i in range(6)]
    for r in roads:
        if r['c'] in('trail','ghost'): continue
        x=r['l'].intersection(g.buffer(2.4))
        for u in getattr(x,'geoms',[x]):
            if u.geom_type=='LineString' and u.length>2: r['br']=list(r.get('br') or [])+[u]
