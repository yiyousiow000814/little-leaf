# three grazing farms (exec'd in land_use.py). One lane through each, a handful of large paddocks with shared fences, every paddock has a use
RW.setdefault('track',3.2)
_ry=rng_(811)
def _bis(P,tgt,o,out,d=0):
    if P.area<tgt*1.45 or d>6: out.append(P);return
    m=P.minimum_rotated_rectangle;c=list(m.exterior.coords)[:4];e=[(math.dist(c[i],c[(i+1)%4]),math.atan2(c[(i+1)%4][1]-c[i][1],c[(i+1)%4][0]-c[i][0])) for i in(0,1)];L,a=max(e);a+=_ry.uniform(-.16,.16)+math.pi/2;q=P.centroid;f=_ry.uniform(-.09,.09)*L
    x,y=q.x+f*math.sin(a),q.y-f*math.cos(a);n=(-math.sin(a),math.cos(a));B=5000;bend=_ry.uniform(-9,9)
    half=Polygon([(x-B*math.cos(a),y-B*math.sin(a)),(x+bend*n[0],y+bend*n[1]),(x+B*math.cos(a),y+B*math.sin(a)),(x+B*math.cos(a)+B*n[0],y+B*math.sin(a)+B*n[1]),(x-B*math.cos(a)+B*n[0],y-B*math.sin(a)+B*n[1])]).buffer(0)
    for g in(P.intersection(half),P.difference(half)):
        for u in getattr(g,'geoms',[g]):
            if u.geom_type=='Polygon' and u.area>900: _bis(u,tgt,o,out,d+1)
def _herd(kd,P,n,sp,a0=None):
    """animals graze near one another and mostly face the same way"""
    I=P.buffer(-9);I=I if not I.is_empty else P.buffer(-3)
    if I.is_empty: return
    x0,y0,x1,y1=I.bounds;c=None
    for _ in range(60):
        q=(_ry.uniform(x0,x1),_ry.uniform(y0,y1))
        if I.contains(Point(q)): c=q;break
    if not c: return
    a0=_ry.uniform(0,6.28) if a0 is None else a0;pl=[]
    for _ in range(n*14):
        if len(pl)>=n: break
        q=(c[0]+_ry.gauss(0,sp*1.5),c[1]+_ry.gauss(0,sp))
        if I.contains(Point(q)) and all(math.dist(q,z)>(2.1 if kd=='sheep' else 3.6) for z in pl): pl.append(q);pt(kd,*q,a0+_ry.gauss(0,.5),_ry.uniform(.88,1.06))
def _strips(P,a,w=7):                            # the swaths a mower leaves
    m=P.buffer(-4);x0,y0,x1,y1=m.bounds;c=m.centroid;R=math.hypot(x1-x0,y1-y0);o=[]
    for i in range(int(R/w)):
        if i%2: continue
        v=-R/2+i*w;g=affinity.rotate(box(c.x-R,c.y+v,c.x+R,c.y+v+w*.92),a,origin=(c.x,c.y),use_radians=True).intersection(m);o+=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>30]
    return o
RANCH=[dict(z=9,n='松林牧场',kd='cow',tgt=30000,fence='fence',use=['rest','graze','hay','rest','hay','horse','rest','calf','hay','rest','hay','graze','rest','hay','rest','hay'],tx=dict(graze=['奶牛今天在这块','快生小牛的母牛'],calf=['小牛自己一块地'],hay=['割草晒干的地'],rest=['让草长回来的地'],horse=['拉车的老马'])),
 dict(z=10,n='南坡牧场',kd='sheep',tgt=52000,fence='lowwall',use=['graze','rest','graze','lamb','rest','graze'],tx=dict(graze=['羊群今天在这块','公羊单独一块'],rest=['冬天才放羊的草地'],lamb=['带小羊的母羊'])),
 dict(z=11,n='麦丘牧场',kd='cow',tgt=24000,fence='fence',use=['graze','rest','hay','rest','geese','hay','rest','graze','rest','hay','rest','calf','rest','hay'],tx=dict(graze=['奶牛今天在这块','下午要挤奶的牛'],calf=['刚断奶的小牛'],hay=['留给冬天的干草'],rest=['下个月再放牛的草地'],geese=['养鹅的草地']))]
for R in RANCH:
    z=ZN[R['z']];A=_zp(z,.86);F=_free(A).intersection(LAND.buffer(-45));F=F.buffer(-7).buffer(7);F=max(getattr(F,'geoms',[F]),key=lambda g:g.area) if not F.is_empty else F
    if F.is_empty: print('NO ranch',R['n']);continue
    F=Polygon(F.simplify(3).exterior,[r for r in F.interiors if Polygon(r).area>500]);c=F.representative_point()
    # the farm lane: from the nearest road along the middle of the land
    m=list(F.minimum_rotated_rectangle.exterior.coords);e=[(math.dist(m[i],m[i+1]),i) for i in(0,1)];i=max(e)[1];a=math.atan2(m[i+1][1]-m[i][1],m[i+1][0]-m[i][0]);cx,cy=F.centroid.x,F.centroid.y;Ln=max(e)[0]
    P_=[(cx+math.cos(a)*s*Ln+math.sin(a)*18*math.sin(s*9+z[1]),cy+math.sin(a)*s*Ln-math.cos(a)*18*math.sin(s*9+z[1])) for s in np.linspace(-.40,.34,13)];l=LineString(smooth(P_,5)).intersection(F.buffer(-10));l=max(getattr(l,'geoms',[l]),key=lambda u:u.length)
    ends=[Point(l.coords[0]),Point(l.coords[-1])];rd=[r['l'] for r in roads if r['c'] in('hw','rural','lane','street') and r['c']!='ghost'];n0=[min(r.distance(p) for r in rd) for p in ends]
    if n0[1]<n0[0]: l=LineString(list(l.coords)[::-1])
    roads.append(dict(c='track',n=R['n']+'小路',l=l,w=3.2,isl=2,br=[],tn=[]));yardroad(*l.coords[0],1500,'track')
    lk=l.buffer(5.2,cap_style=2);bl=[];G=F.difference(lk)
    for u in getattr(G,'geoms',[G]): 
        if u.geom_type=='Polygon' and u.area>1500: _bis(u,R['tgt'],0,bl)
    bl=[b.buffer(0) for b in bl if b.area>1500];ed=[]
    for b in bl: ed.append(LineString(b.exterior.coords));ed+=[LineString(r) for r in b.interiors]
    net=unary_union([e_.simplify(.8) for e_ in ed]);ga=[]
    for k_,b in enumerate(sorted(bl,key=lambda b:l.project(b.centroid))):
        u=R['use'][k_] if k_<len(R['use']) else ('rest','hay')[k_%2];q=l.interpolate(l.project(b.representative_point()));e_=b.exterior;s=e_.project(q);g0=e_.interpolate(s);ga.append(g0.buffer(2.3));pt('gate_b',g0.x,g0.y,math.atan2(q.y-g0.y,q.x-g0.x)+math.pi/2,1);aa=math.atan2(q.y-g0.y,q.x-g0.x)
        t=b.representative_point();ha=b.area/1e4
        area('hayfield' if u=='hay' else 'longgrass' if u=='rest' else 'graze',b,pn=R['n'])
        if u=='hay':
            for st in _strips(b,a): area('swath',st)
            I=b.buffer(-12)
            for i_ in range(int(ha*11)):
                x0,y0,x1,y1=I.bounds if not I.is_empty else b.bounds;q_=(_ry.uniform(x0,x1),_ry.uniform(y0,y1))
                if I.contains(Point(q_)): pt('hay',*q_,a+_ry.uniform(-.2,.2),1)
        elif u in('graze','lamb','calf'):
            for _ in range(1 if ha<3 else 2): _herd(R['kd'],b,int((17 if R['kd']=='cow' else 20)*(1+min(ha,6)/4)),11 if R['kd']=='cow' else 9)
            w=e_.interpolate(s+26);pt('trough',w.x+(t.x-w.x)*.06,w.y+(t.y-w.y)*.06,aa+1.57,1);pt('feeder',t.x,t.y,a,1) if R['kd']=='cow' else None
        elif u=='horse': _herd('horse',b,7,14)
        elif u=='geese': _herd('goose',b,26,9);pt('coop',t.x+14,t.y,a,1)
        if u in('graze','horse','lamb','calf','rest'):              # a few old trees for shade, along the fence
            for i_ in range(1+int(ha/2)): p=e_.interpolate(_ry.uniform(0,e_.length));pt('round',p.x+(t.x-p.x)*.09,p.y+(t.y-p.y)*.09,0,_ry.uniform(1.4,2.1))
        if b.area>5000 and R['tx'].get(u): labels.append(dict(t=R['tx'][u].pop(0),x=t.x,y=t.y-6,c='part',rot=0,z=2.2))
    fx=net.difference(unary_union(ga));fx=_lm9(fx) if fx.geom_type=='MultiLineString' else fx
    for u in getattr(fx,'geoms',[fx]):
        if u.length>3: lines.append(dict(k=R['fence'],l=u))
    if R['kd']=='sheep':                         # shearing shed, a round fold with a funnel, a dew pond
        for s_ in range(int(l.length*.35),int(l.length),12):
            p,q=l.interpolate(s_),l.interpolate(s_+2);t=math.atan2(q.y-p.y,q.x-p.x);w=off(p.x,p.y,t,0,24)
            y_=rect(*w,58,34,t)
            if F.contains(y_) and slp(*w)<.2:
                for a_ in list(areas):
                    if a_.get('pn')==R['n'] and a_['g'].intersects(y_.buffer(2)): a_['g']=a_['g'].difference(y_.buffer(2))
                for l_ in list(lines):
                    if l_['k']=='lowwall' and l_['l'].intersects(y_.buffer(3)): l_['l']=l_['l'].difference(y_.buffer(3))
                area('yard',y_,a=t);bld([(*off(*w,t,-13,4),22,11,t,'gable','#8f8578')],'barn')['use']='剪羊毛的棚子，每年五月最热闹';bld([(*off(*w,t,17,8),9,8,t,'gable','#a57c55')],'house','南坡的牧羊人家');fo=Point(off(*w,t,10,-9)).buffer(7);lines.append(dict(k='lowwall',l=LineString(list(fo.exterior.coords)[3:-3])));[pt('sheep',*off(*w,t,10+_ry.uniform(-4,4),-9+_ry.uniform(-4,4)),_ry.uniform(0,6),1) for _ in range(14)];pt('dog',*off(*w,t,0,-10),t);pt('trough',*off(*w,t,-6,-10),t);pt('cart',*off(*w,t,-22,-10),t);lines[:]=[x for x in lines if not x['l'].is_empty];areas[:]=[x for x in areas if not x['g'].is_empty];poi('sheep','剪毛棚',*w,'南坡的羊每年五月在这里剪毛，羊毛送去旧城区织布。',1);break
    labels.append(dict(t=R['n'],x=c.x,y=c.y,c='land',rot=0,z=16));print('ranch',R['n'],len(bl),'paddocks',round(F.area/1e4),'ha')
