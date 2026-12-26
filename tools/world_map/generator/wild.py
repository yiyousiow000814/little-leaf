# small things in open country, the canopy of the ancient tree, the irrigated gardens of the oasis
_P=PL['精灵森林'];_r=rng_(77);BT=dict(x=_P.x,y=_P.y,R=1420.)
_th=np.linspace(0,2*np.pi,121)[:-1];BT['out']=[(BT['x']+BT['R']*(1+.055*math.sin(3*t+.6)+.05*math.sin(5*t+2)+.03*math.sin(9*t))*math.cos(t),BT['y']+BT['R']*.94*(1+.05*math.sin(2*t+1)+.04*math.sin(7*t+.4))*math.sin(t)) for t in _th]
_can=Polygon(BT['out']);BT['gaps']=[(_P.x+560,_P.y-420,70),(_P.x-620,_P.y+520,60),(_P.x+330,_P.y+760,52)]
_bz=STRtree([b['g'].buffer(6) for b in blds]+[r['l'].buffer(r['w']/2+7) for r in roads]+[r['l'].buffer(12) for r in rails]+[a['g'].buffer(5) for a in areas if a['k']!='urban']+[g.buffer(8) for g in getattr(WATER,'geoms',[WATER])]);_bg=_bz.geometries
def _clear(x,y,r): g=Point(x,y).buffer(r);return LP.contains(g) and not any(_bg[i].intersects(g) for i in _bz.query(g))
BT['skip']=ELF_SKIP;BT['pill']=[]                     # roots that hung down from the boughs and grew into trunks: they carry the outer crown
for i in range(150):
    d=(.24+.70*math.sqrt((i+.5)/150))*BT['R'];t=i*2.39996
    for k in range(14):
        x=BT['x']+d*math.cos(t)+_r.uniform(-1,1)*k*9;y=BT['y']+d*.94*math.sin(t)+_r.uniform(-1,1)*k*9;r=_r.uniform(4.5,8)*(1.5 if i%9==0 else 1)
        if _clear(x,y,r*2.1) and all(math.dist((x,y),p[:2])>70 for p in BT['pill']): BT['pill'].append((x,y,r));break
print('pillars',len(BT['pill']))
for n,ic,(x,y,_),d in zip(('叶隙天光','西天光','南天光'),('star','star','star'),BT['gaps'],('树冠只在这里留了一道口子，中午会有一束光落到地上。','','')): poi(ic,n,x,y,d,2 if d else 1);pois[-1]['set']=1;area('glade',blob([(x+34*math.cos(a)*(1+.2*math.sin(3*a)),y+30*math.sin(a)) for a in np.arange(0,6.28,.7)]));yardroad(x,y,900)
_q=min(BT['pill'],key=lambda p:math.dist(p[:2],(_P.x-420,_P.y-500)));poi('tree','气根林',_q[0],_q[1]+14,'树枝上垂下来的气根落了地，又长成新的树干，一根一根撑着树冠。',2);pois[-1]['set']=1;yardroad(_q[0]+12,_q[1]+20,900)
# scattered small scenes, each on its own path
def _seat(kind,n,ok,gap,rr=800):
    k=0;tries=0
    while k<n and tries<n*150:
        tries+=1;x,y=_r.uniform(1500,17000),_r.uniform(700,13000)
        if not ok(x,y) or slp(x,y)>.2 or not _clear(x,y,42 if kind is _fold else 24) or any(math.dist((x,y),s)<gap for s in _small): continue
        d=min(r['l'].distance(Point(x,y)) for r in _wy)
        if not 60<d<rr: continue
        _small.append((x,y));kind(x,y);S9=_S9[0];nr=len(roads)
        if kind in(_hut,_camp,_ruin): area('spot',blob([(x+_r.uniform(5,11)*math.cos(a),y+_r.uniform(5,11)*math.sin(a)) for a in np.arange(0,6.2,.7)]))
        yardroad(x,y,rr+50);k+=1
        if len(roads)>nr and S9.g:              # the path stops at the door, the gate or the water's edge
            c=roads[-1]['l'].difference(unary_union([g.buffer(1.4) for g in S9.g]));c=max((u for u in getattr(c,'geoms',[c]) if u.geom_type=='LineString'),key=lambda z:z.length,default=None)
            if c is not None and c.length>12: roads[-1]['l']=c
    return k
_small=[];_wy=[r for r in roads if r['c'] in('hw','rural','trail','lane','street','track')]
_v=lambda k:(lambda x,y:float(Z[k][int(y/6),int(x/6)]))
_des,_elf=_v('des'),_v('elf');_out=prep(unary_union([p.hull.buffer(60) for p in PL.values()]+[box(OX,OY,OX+2000,OY+1500)]))
_open=lambda x,y:_des(x,y)<.2 and _elf(x,y)<.4 and hz(x,y)<300 and not _out.contains(Point(x,y))
_dry=lambda x,y:_des(x,y)>.55 and not _out.contains(Point(x,y));_high=lambda x,y:hz(x,y)>=300 and _des(x,y)<.4 and not _out.contains(Point(x,y));_deep=lambda x,y:_elf(x,y)>.4 and not _out.contains(Point(x,y))
exec(open('/tmp/h/scenelets.py').read())
print('small scenes',_seat(_fold,16,_open,900),_seat(_hut,34,_open,620),_seat(_well,20,_open,620),_seat(_camp,9,_dry,800,1100),_seat(_ruin,10,_dry,700,1100),_seat(_cairn,18,_high,600,900),_seat(_hut,10,_deep,420),round(time.time()-t0))
