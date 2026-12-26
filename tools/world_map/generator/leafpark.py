# 叶心公园: a lake with an island, a rowing hut, a bandstand, a playground, flower walks (exec'd before the ponds are dressed)
_lr=rng_(515);_pk=next(a['g'] for a in areas if a.get('n')=='叶心公园');_lk=next(a for a in areas if a.get('n')=='叶心湖')
_isl=blob([(8646,7292),(8656,7287),(8668,7291),(8671,7300),(8661,7306),(8648,7303)],5);_lk['g']=blob([(8611,7291),(8620,7266),(8642,7252),(8664,7260),(8684,7255),(8702,7247),(8722,7260),(8733,7284),(8722,7306),(8728,7328),(8712,7346),(8690,7339),(8668,7351),(8644,7345),(8630,7330),(8614,7318)],6).difference(_isl);LKG=_lk['g']
roads[:]=[r for r in roads if not(r['c'] in('path','trail') and r['l'].length>0 and r['l'].intersection(_pk.buffer(4)).length>.6*r['l'].length)];_ring=Polygon(LKG.exterior).buffer(15).buffer(-3).simplify(1).exterior
_strm=unary_union([g for g in getattr(WATER,'geoms',[WATER]) if g.distance(_pk)<5]+[a['g'] for a in areas if a['k']=='water' and a is not _lk and a['g'].distance(_pk)<2]+[r_ for r_ in RIVS if r_.distance(_pk)<2])
def _pway(p,n=None,w=2.4):
    l=LineString(p);x=l.intersection(_strm.buffer(1.5));roads.append(dict(c='path',n=n,l=l,w=w,town=1,br=[u for u in getattr(x,'geoms',[x]) if u.geom_type=='LineString' and u.length>2],tn=[]));return l
_rgl=_pway(list(_ring.coords),'湖边小路',2.8);_ob3=unary_union([b['g'].buffer(1.5) for b in blds if b['g'].distance(_pk)<60]);_gates=[]
for x,y in((8545,7385),(8585,7270),(8650,7190),(8740,7178),(8800,7250),(8800,7360),(8660,7420),(8600,7420)):
    b=None
    for r in roads:
        if r['c'] not in('street','main','lane') or r['l'].distance(Point(x,y))>70: continue
        for t in np.arange(0,r['l'].length,5):
            q=r['l'].interpolate(t);e=_rgl.interpolate(_rgl.project(q));m=((q.x+e.x)/2+(q.y-e.y)*.10,(q.y+e.y)/2-(q.x-e.x)*.10);l=LineString(smooth([(q.x,q.y),m,(e.x,e.y)],6))
            if l.intersects(_ob3): continue
            s=q.distance(Point(x,y))+l.length*.4
            if b is None or s<b[0]: b=(s,l)
    if b and all(b[1].coords[0] and Point(b[1].coords[0]).distance(Point(g.coords[0]))>38 for g in _gates): _pway(list(b[1].coords));_gates.append(b[1])
_pw=unary_union([_rgl]+_gates);_pks=[LKG.buffer(4),_strm.buffer(3),_pw.buffer(2.6)]
def _pf(x,y,r):
    for d in range(0,120,4):
        for a in np.arange(0,6.28,.4):
            g=Point(x+d*math.cos(a),y+d*math.sin(a)).buffer(r)
            if _pk.buffer(-3).contains(g) and not any(g.intersects(h) for h in _pks): _pks.append(g);return g.centroid.x,g.centroid.y
    return None
q=_pf(8590,7345,15);area('sandlot',ell(*q,13,12,24,0,.06,3));[pt(k,q[0]+a,q[1]+b,r,1.1) for k,a,b,r in(('slide',-4,-5,.4),('swing',5,-4,0),('sandpit',-4,5,.2),('seesaw',5,5,1.2))];poi('tree','公园游乐场',*q,'放学以后最热闹的地方。',1)
q=_pf(8690,7385,14);area('plaza',ell(*q,12,10,24));bld([(q[0],q[1]+4,9,9,0,'hip','#4f8a7a')],'shed','露天小舞台');blds[-1]['use']='音乐亭';[pt('bench',q[0]+a,q[1]-4-abs(a)*.0-j*2.6) for a in(-6,-2,2,6) for j in(0,1)];poi('music','露天小舞台',q[0],q[1]+4,'星期天下午有人在这里演奏，谁都可以上去。',1)
e=_lk['g'].exterior;q=min((e.interpolate(t) for t in range(0,int(e.length),2)),key=lambda z:math.dist((z.x,z.y),(8612,7296)));area('pier',rect(q.x+6,q.y,15,2.6,0));[pt('boat',q.x+5+i*4.2,q.y+(3.6 if i%2 else -3.6),1.5,.55) for i in range(3)];s=_pf(q.x-13,q.y,4.5);bld([(*s,6,5,1.57,'gable','#5f93ab')],'shed','划船小屋');blds[-1]['use']='租小船的地方';poi('anchor','划船小屋',*s,'小船按半小时算，迟一点回来也没有人催。',1)
q=_pf(8765,7300,10);bld([(*q,8,8,.3,'hip','#a86a55')],'shed','湖边茶水亭');blds[-1]['use']='卖茶水和冰淇淋';[pt('table',q[0]+a,q[1]+b) for a,b in((-7,3),(-6.5,-3.5),(7,2))];poi('cup','湖边茶水亭',*q,'',1)
for x,y in((8570,7310),(8780,7380),(8720,7205),(8640,7215)):
    q=_pf(x,y,6)
    if q: [pt('tableset',q[0]+a,q[1]+b,_lr.uniform(0,3)) for a,b in((-3,-1),(3,1.5))]
for l in [_rgl]+_gates:
    for t in np.arange(8,l.length-4,17): a,b=l.interpolate(t),l.interpolate(t+1);th_=math.atan2(b.y-a.y,b.x-a.x);z=off(a.x,a.y,th_,0,_lr.choice((-3.4,3.4)));g=Point(z);(pt('bench',*z,th_) if int(t)%3==0 else pt('lamp',*z) if int(t)%3==1 else pt('flowerbed',*z,th_,.72)) if not LKG.buffer(1.5).contains(g) and not _strm.buffer(2).contains(g) and _pk.contains(g) and _pw.distance(g)>2.2 else None
pt('round',8658,7297,0,1.35);pt('bench',8664,7301,.4);[pt('duck',8690+i*2.2,7300+(i%2)*2,.4*i) for i in range(6)]
x0,y0,x1,y1=_pk.bounds;n_=0;cl_=[(x0+(i+_lr.random())*(x1-x0)/6,y0+(j+_lr.random())*(y1-y0)/5) for i in range(6) for j in range(5)]      # groves, not an even sprinkle
for _ in range(900):
    if n_>=150: break
    c=_lr.choice(cl_);z=(c[0]+_lr.gauss(0,11),c[1]+_lr.gauss(0,11));g=Point(z).buffer(3.2)
    if _pk.contains(g) and not any(g.intersects(h) for h in _pks) and all(math.dist(z,p[1:3])>5 for p in pts[-n_:] if n_): pt(_lr.choice(('round','round','round','pine','sakura')),*z,0,_lr.uniform(.8,1.45));n_+=1
print('leaf park gates',len(_gates),'trees',n_)
