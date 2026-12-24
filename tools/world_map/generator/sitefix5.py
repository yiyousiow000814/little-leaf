# fifth round: a few places, then hedges, walls and field tracks over the whole map. exec'd at the end of sitefix4.py
@fix(33)
def _():
    P=Point(11112,10111);best=None
    for r in RD:
        if r['c'] in CAR+('path','ped','alley') and 10<r['l'].distance(P)<260:
            for s in np.arange(0,r['l'].length,5):
                z=r['l'].interpolate(s);l=LineString([z,P])
                if l.length<260 and l.intersection(SEA).length>l.length-9 and freeway(l,2) and (best is None or l.length<best.length): best=l
    if best is None: raise ValueError('no way')
    a,b=best.coords;rd('path',[a,((a[0]+b[0])/2+4,(a[1]+b[1])/2-5),b],'防波堤小径',3.2)
@fix(25)
def _():
    P=Point(10619,10148);r=min((r for r in RD if r['c'] in CAR and min(math.dist(r['l'].coords[0],P.coords[0]),math.dist(r['l'].coords[-1],P.coords[0]))<14),key=lambda r:r['l'].distance(P));J=[s for q in RD if q is not r and q['c'] in CAR and q['l'].distance(r['l'])<.5 for s in[r['l'].project(q['l'].interpolate(q['l'].project(r['l'].centroid)))]+[r['l'].project(Point(q['l'].coords[i])) for i in(0,-1) if r['l'].distance(Point(q['l'].coords[i]))<.6]];end=math.dist(r['l'].coords[-1],P.coords[0])<14;L=r['l'].length
    s=max(j for j in J if j<L-3) if end else min(j for j in J if j>3)
    if (L-s if end else s)>60: raise ValueError('too long to cut',L,s)
    r['l']=substring(r['l'],0,s) if end else substring(r['l'],s,L)
    if r['l'].length<6: RD.remove(r)
    ar('plaza',blob(10619,10146,8,6,2,amp=.08),pri=1.6);[pt("bench",10619+u,10149,3.14) for u in(-3,3)];pt("telescope",10619,10151,1.57)
@fix(56)
def _():
    g=area('gravelc',24300,6950);g=g['g'] if g['g'].area>4000 else area('gravel',24300,6950)['g'];st=nearest(g,('main','street'));q=g.exterior.interpolate(g.exterior.project(st['l'].interpolate(st['l'].project(g.centroid))));T=min((b for b in BL if b['k']=='temple' or '塔' in str(b.get('n'))),key=lambda b:b['g'].distance(g.centroid))['g'].centroid;pt('gate_b',q.x,q.y,math.atan2(T.y-q.y,T.x-q.x)+1.57);walk(g,[(q.x,q.y),(T.x,T.y)],2.6);z=st['l'].interpolate(st['l'].project(q));rd('ped',[(z.x,z.y),(q.x,q.y)],None,4.);d=q.distance(T)
    for t in np.arange(.12,.85,.14): x,y=q.x+(T.x-q.x)*t,q.y+(T.y-q.y)*t;nx,ny=-(T.y-q.y)/d*4.4,(T.x-q.x)/d*4.4;pt('lantern',x+nx,y+ny);pt('lantern',x-nx,y-ny)
    for l in LN:
        if l['k'] in('whitewall','lowwall') and l['l'].distance(q)<2:
            x=l['l'].difference(q.buffer(3));l['l']=max(getattr(x,'geoms',[x]),key=lambda u:u.length)
    x0,y0,x1,y1=g.bounds;[pt(k,x,y,0,s) for k,x,y,s in(('jpine',x0+8,y0+8,1.1),('redmaple',x0+9,y1-9,1),('redmaple',x1-9,y0+9,1),('jpine',x0+20,y1-8,.9))]
@fix(713)
def _():
    l=next(l for l in LN if l['k']=='leachditch');h=W['hwy']['l'];x=l['l'].difference(h.buffer(26));P=sorted(getattr(x,'geoms',[x]),key=lambda u:u.distance(Point(13600,6560)));l['l']=P[0];e=max((Point(P[0].coords[0]),Point(P[0].coords[-1])),key=lambda p:-p.distance(h));t=(e.x,e.y);ar('water',blob(t[0]-4,t[1]-4,11,7,12),pri=.8);[pt('reeds',t[0]-4+10*math.cos(a),t[1]-4+6.5*math.sin(a)) for a in np.arange(0,6.2,.5)];poi('drop','黑水沟沉淀池',t[0]-4,t[1]-4,'垃圾场渗出来的水停在这里，芦苇吸掉一半，剩下的每个月抽走，送去污水处理中心。',3)
@fix(756)
def _():
    a=area('yard',20830,7690);P=[Point(p[1],p[2]) for p in PT if p[0].startswith('cont_') and a['g'].distance(Point(p[1],p[2]))<45];o=[p for p in P if not a['g'].contains(p)]
    if o: a['g']=unary_union([a['g'].buffer(.1),unary_union(o).convex_hull.buffer(9)]).buffer(6).buffer(-6);a['g']=max(poly(a['g']),key=lambda u:u.area)
@fix(59)
def _():
    P=[r for r in RD if r['c'] in('path','alley') and r['l'].distance(Point(24104,6863))<12]
    for b in [b for b in BL if b['g'].distance(Point(24104,6863))<14 and any(r['l'].intersection(b['g']).length>2 for r in P)]: BL.remove(b);print('  house on the way gone',b['k'],b.get('a'))
@fix(20)
def _():                                                  # lorries leave the goods yard by two streets, straight onto the ring road
    h=min((r for r in RD if r['c'] in('hw','main') and r['l'].length>300),key=lambda r:r['l'].distance(Point(9625,7220)));n=0
    for y in(7208,7247,7080):
        E=[(math.dist(r['l'].coords[i],(9598,y)),r,i) for r in RD if r['c'] in('lane','street') for i in(0,-1)];d,r,i=min(E,key=lambda e:e[0])
        if d>22: continue
        e=Point(r['l'].coords[i]);q=h['l'].interpolate(h['l'].project(e));l=LineString([e,q])
        if not 3<l.length<60 or not freeway(l,3.5): continue
        for p in [p for p in RD if p['c']=='path' and p['l'].length<60 and p['l'].distance(e)<8 and p['l'].distance(h['l'])<12]: RD.remove(p)
        c=list(r['l'].coords);r['l']=LineString([(q.x,q.y)]+c if i==0 else c+[(q.x,q.y)]);n+=1
    print('  goods yard streets joined',n)
@fix(130)
def _():
    P=Point(21400,12298);b=min((b for b in BL if b['g'].distance(P)<14 and b['g'].area<120),key=lambda b:b['g'].distance(P));c=b['g'].centroid;BL.remove(b);bl(c.x,c.y,6.4,6.4,0,'hip','#5b5048','temple',None,'钟亭，四根柱子一口铜钟。花落得最多的那天敲一百零八下。')
SEWPONDS_W=W;exec(open('/tmp/h/sewponds.py').read(),dict(globals()))
# ------------------------------------------------ over the whole map
_n5=collections.Counter();_bt5=STRtree([b['g'] for b in BL]);_rt5=STRtree([r['l'] for r in RD])
_ad=[]
for l in LN:
    if l['k'] in('hedge','whitewall','lowwall','mudwall') or l['k']=='fence' and 0:
        c=[]
        for i in _rt5.query(l['l'],predicate='intersects'):
            r=RD[i]
            if r['c'] in CAR+('path','ped','alley','track') and not r.get('tn') and not any(b.distance(l['l'])<2 for b in r.get('br') or []): c.append(r['l'].buffer(r['w']/2+.7))
        if l['k']=='hedge': c+=[_bt5.geometries[i].buffer(.9) for i in _bt5.query(l['l'],predicate='intersects')]
        if not c: continue
        x=l['l'].difference(unary_union(c))
        if x.length>=l['l'].length-.3 or x.is_empty: continue
        P=[u for u in getattr(x,'geoms',[x]) if u.length>1.5]
        if P: l['l']=P[0];_ad+=[{**l,'l':u} for u in P[1:]];_n5['cut at a road, a path or a house: '+l['k']]+=1
LN+=_ad
YD=[a for a in AR if a['k'] in('yard','court_d') and 150<a['g'].area<6000 and a['g'].geom_type=='Polygon'];_yt=STRtree([a['g'] for a in YD])
for r in RD:
    if r['c'] not in('track','path') or r['l'].length<25: continue
    for i in(0,-1):
        P=Point(r['l'].coords[i])
        if len(_rt5.query(P,predicate='dwithin',distance=2.2))>1: continue
        for j in _yt.query(P,predicate='dwithin',distance=9):
            g=YD[int(j)]['g']
            if g.distance(P)<.4: break
            q=shapely.shortest_line(P,g.buffer(-1.2)).coords[-1] if not g.buffer(-1.2).is_empty else None
            if q is None or len(_bt5.query(LineString([P,q]).buffer(1),predicate='intersects')): continue
            c=list(r['l'].coords);r['l']=LineString([q]+c if i==0 else c+[q]);_n5['track led into the yard']+=1;break
# a farm track ends at the yard; inside the yard one drives where one likes
_sh=STRtree([b['g'] for b in BL]);_out=[]
for r in RD:
    if r['c'] not in('track','path','alley') or r.get('n'): continue
    cut=[]
    for j in _yt.query(r['l'],predicate='intersects'):
        a=YD[int(j)];g=a['g'].buffer(-2.5)
        if a['k']!='yard' or not 250<a['g'].area<3000 or g.is_empty: continue
        x=r['l'].intersection(g)
        if x.length>12 and len(_sh.query(x,predicate='dwithin',distance=2.2)): cut.append(g)
    if not cut: _out.append(r);continue
    x=r['l'].difference(unary_union(cut));P=[u for u in getattr(x,'geoms',[x]) if u.length>9];_n5['track stops at the yard']+=1
    for u in P: _out.append({**r,'l':u})
RD[:]=_out+[r for r in RD if r['c'] not in('track','path','alley') or r.get('n')]
print('sitefix5',len(_fx),dict(_n5),flush=True)
exec(open('/tmp/h/sitefix6.py').read(),dict(globals()))
exec(open('/tmp/h/commons.py').read(),dict(globals()))
