# behind the street fronts of the big towns: every house has its own yard straight behind it, as wide as the house; what is left in the middle of a deep block is a back lane with houses that have their doors on it and one green place for the neighbours. Replaces the random plots of backs.py. exec'd in joints.py before waterways.py
from shapely.ops import polygonize as _pz9,linemerge as _lm9
_yn=collections.Counter();_nam=collections.Counter();_by=__import__('random').Random(8128);BYLOG=[];_FK9=('fence','lowwall','whitewall','stonewall','hedge','wall2','adobewall','mudwall','brickwall')
_PLK=('jgarden','court','garden','park','gravelc','asphalt','yard','grass_p','lawn','green','flower','veg','court_d','flowers')
_TOWN={'枫林城':dict(d=15,back='machiya',cols=('#5a5f66','#666b70','#6e665f','#746c66'),rf='gable',fen=('whitewall','fence','fence','hedge'),R=1050),'白鹤城':dict(d=15,back='machiya',cols=('#5a5f66','#60656d','#6e665f'),rf='gable',fen=('whitewall','fence','lowwall'),R=1050),'鹿鸣原':dict(d=15,back='machiya',cols=('#6e665f','#7a6a5a'),rf='gable',fen=('fence','hedge'),R=900),'灯河港':dict(d=13,back='house',cols=('#a9583f','#b5694a','#8d5a48','#6f7f86'),rf='gable',fen=('lowwall','fence','hedge'),R=1050),'星川':dict(d=7,back='shop_b',cols=('#c9c4bb','#b9bfc4','#d3c9b8','#a9b3b8'),rf='flat',fen=('lowwall','fence'),R=1050),'长桥镇':dict(d=15,back='machiya',cols=('#5f6b73','#6e665f','#7a6a5a'),rf='gable',fen=('fence','hedge','lowwall'),R=800),'森林小镇':dict(d=15,back='cabin',cols=('#6b5a45','#77654d','#5d6b52'),rf='gable',fen=('fence','hedge','fence'),R=950),'椰风村':dict(d=14,back='hut',cols=('#b08d5b','#a5834f','#bb9a68'),rf='hip',fen=('hedge','fence'),R=520),'欧洲旧城区':dict(d=12,back='stone',cols=('#b06a4f','#a5745a','#8f6a55'),rf='gable',fen=('lowwall','fence','hedge'),R=1150),'海边小镇':dict(d=12,back='house',cols=('#7f9bb0','#c98f62','#a9b7bd'),rf='gable',fen=('fence','hedge','fence'),R=800),'樱花小镇':dict(d=14,back='machiya',cols=('#5f6b63','#6e665f','#666b70'),rf='gable',fen=('fence','hedge','fence'),R=1050)}
def _parts9(g): return [u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>1]
class _Yard:
    """the strip of ground behind one house, in the house's own directions: u along the wall, v away from the street"""
    def __init__(s,b):
        s.b=b;x,y,w,d,a=b['parts'][0][:5];dx,dy=b['door'][0]-x,b['door'][1]-y;c=(math.cos(a),math.sin(a));p,q=dx*c[0]+dy*c[1],-dx*c[1]+dy*c[0]
        if abs(p)/max(w,.1)>abs(q)/max(d,.1): s.V=(-math.copysign(c[0],p) if 0 else -c[0]*math.copysign(1,p),-c[1]*math.copysign(1,p));hw,hd=d/2,w/2
        else: s.V=(c[1]*math.copysign(1,q),-c[0]*math.copysign(1,q));hw,hd=w/2,d/2
        s.U=(-s.V[1],s.V[0]);s.o=(x+s.V[0]*hd,y+s.V[1]*hd);s.l,s.r=-hw,hw;s.d=0;s.hd=hd
    def at(s,u,v): return (s.o[0]+s.U[0]*u+s.V[0]*v,s.o[1]+s.U[1]*u+s.V[1]*v)
    def rect(s,d,v0=0,i=0): return Polygon([s.at(s.l+i,v0),s.at(s.r-i,v0),s.at(s.r-i,d),s.at(s.l+i,d)])
    @property
    def ang(s): return math.atan2(s.U[1],s.U[0])
def _put(k,Y,u,v,r=0,z=1,H=None):
    q=Y.at(u,v)
    if H is not None and H.distance(Point(q))<.9: return False
    PT.append((k,*q,Y.ang+r,z));return True
def _small(Y,u,v,w,d,rf,col,k,use,H):
    q=Y.at(u,v);c,s_=math.cos(Y.ang),math.sin(Y.ang);g=Polygon([(q[0]+a*w/2*c-b*d/2*s_,q[1]+a*w/2*s_+b*d/2*c) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
    if H is not None and H.distance(g)<.5: return None
    b=dict(parts=[(*q,w,d,Y.ang,rf,col)],k=k,n=None,a=None,h=1,g=g,use=use);BL.append(b);return g
def _furnish(Y,H,town,who):
    """what stands in the yard: chosen for the house, laid out along its own walls"""
    W_=Y.r-Y.l;D=Y.d;m=(Y.l+Y.r)/2;free=H;hsh=int(abs(Y.o[0])*7+abs(Y.o[1])*13);t=hsh%8
    P=lambda k,u,v,r=0,z=1:_put(k,Y,Y.l+u*W_,v,r,z,H)
    T_=('palm','palm','orange_t','palm','palm') if town=='椰风村' else ('redmaple','round','pottedtree','orange_t','birch') if town in('枫林城','鹿鸣原') else ('round','orange_t','pottedtree','pine') if town!='樱花小镇' else ('sakura','round','pottedtree','redmaple')
    if town=='星川':
        K_='court';P('bin',.2,1.2,0,.9);P('crate',.36,1.3,0,.8);[P('bike',.55+.12*i,1.7,1.57,.9) for i in range(1+hsh%3)]
        if t%3==0: P('vending',.86,.9,0,.9)
        if D>5: P('pottedtree',.15,D-1.2,0,.8)
        return K_,'后院，放垃圾桶和单车'
    if D<4: P('pottedtree',.25,D*.5,0,.8);P('bin' if t%2 else 'barrel',.75,D*.5,0,.7);return 'court','窄窄的后院，只放得下几盆花'
    if t==0:
        [P('greens',.28+.44*(i%2),2.4+1.9*(i//2),0,.85) for i in range(int(max(1,(D-4.5)//1.9))*2)];_small(Y,Y.r-1.9,D-1.6,2.6,2.2,'gable','#8b7d68','shed','工具棚',H);P('barrel',.15,1.,0,.7);return 'garden','自己种菜的后院'
    if t==1:
        P(T_[0],.3,D*.62,0,.85);P('stone',.62,D*.7,.4,.8);P('stone',.7,D*.48,1.,.55);P('toro',.72,D*.3,0,.7);P('pottedtree',.14,1.2,0,.7)
        return 'jgarden','种着一棵大树和几块石头的院子'
    if t==2 and D>9: _small(Y,m,D-4.,min(W_-1.6,6.4),5.,'gable','#59606a','ware',('白墙土仓，放着这家人的旧东西','土仓，冬天放味噌和酱油','土仓改成的小书房')[hsh%3],H);P('barrel',.2,1.4,0,.75);P('crate',.8,1.5,.1,.8);return 'court','院子尽头有一间土仓'
    if t==3: [P('cloth',.5,2.6+2.4*i,0,.8) for i in range(2 if D>7 else 1)];P('pottedtree',.12,D-1.4,0,.8);P('pottedtree',.88,D-1.3,0,.9);P('bench',.5,1.,0,.8);return 'court','晒衣服的院子'
    if t==4 and D>8:
        w=Polygon([Y.at(m+math.cos(q)*W_*.24*(1+.12*math.sin(2*q+hsh)),D*.62+math.sin(q)*min(2.6,D*.2)*(1+.1*math.cos(3*q))) for q in [i*.3 for i in range(21)]]).buffer(0)
        if H.distance(w)>1: AR.append(dict(k='water',g=w,s=0,small=1));P('pine',.18,D-1.7,0,.7);P('toro',.84,D*.45,0,.7);P('stone',.2,D*.42,.5,.7);return 'jgarden','有一个小池塘的院子，养着三条鱼'
    if t==5: [P('bamboo_t',.14+.18*i,D-1.3-.5*(i%2),i,.75) for i in range(5)];P('bench',.5,D*.45,0,.8);P('stone',.8,D*.4,0,.6);return 'jgarden','靠后墙种了一排竹子'
    if t==6: P(T_[1],.26,D*.6,0,.8);P(T_[3],.74,D*.72,0,.75);P('flowerbed',.5,1.7,0,.8);P('table',.6,D*.38,0,.75);return 'garden','果树下面放着一张桌子'
    P('flowerbed',.25,D-1.5,0,.8);P('flowerbed',.7,D-1.5,0,.8);P('blooms',.5,D*.5,0,.8);_small(Y,Y.l+1.7,1.9,2.2,2.,'gable','#8f8a80','shed','放单车和雪铲的小棚',H);P('bike',.7,1.6,1.57,.85);return 'garden','种花的院子'
_pp={l['t']:(l['x'],l['y']) for l in W['labels'] if l['c'] in('town','place','dist','village')};_bwho=[b for b in BL if b.get('who')]
_lost=[]
def backyards(only=None):
    for town,Q in _TOWN.items():
        if __import__('os').environ.get('BY_TOWN') and town not in __import__('os').environ['BY_TOWN']: continue
        if town not in _pp: continue
        Z=Point(_pp[town]).buffer(Q['R']);_fd=STRtree([Point(b['door']) for b in BL if b.get('a') and b.get('door')]);_mid=lambda l:substring(l,min(16,l.length*.4),max(l.length-16,l.length*.6));_od=[r for r in RD if r['c']=='lane' and not r.get('n') and r['l'].length<300 and not r.get('br') and not r.get('ham') and r['l'].within(Z) and len(_fd.query(_mid(r['l']),predicate='dwithin',distance=5.5))<3 and not any(p['x'] is not None and r['l'].distance(Point(p['x'],p['y']))<14 for p in W['pois'])];_yn['old lanes in the middle gone']+=len(_od);_lost.extend(_od);_od={id(r) for r in _od};RD[:]=[r for r in RD if id(r) not in _od];
        rr=[r for r in RD if r['c'] in('street','main','lane','hw') and r['l'].intersects(Z) and not r.get('tn')]
        blocks=[g for g in _pz9(unary_union([r['l'] for r in rr])) if 1500<g.area<95000 and Z.contains(g)];RT=STRtree([r['l'] for r in rr])
        fw=[r for r in RD if r['c'] in('path','ped','alley','steps') and r['l'].intersects(Z)];FT_=STRtree([r['l'] for r in fw]) if fw else None
        for g in blocks:
            if only and not g.contains(Point(only)): continue
            c0=g.representative_point();mine=[b for b in BL if b['g'].intersects(g) and g.contains(b['g'].representative_point())];front=[b for b in mine if b.get('a') and b.get('door')];
            if len(front)<4: continue
            if sum(u.intersection(g).area for u in(WG[i] for i in WT.query(g)))>.06*g.area: continue
            infill=[b for b in mine if not b.get('a') and not b.get('door') and not b.get('n') and not b.get('who') and b['k'] in('machiya','ware','shed','temple','shop_b','tower_b','house','stone')];keep=[b for b in mine if b not in front and b not in infill]
            pois=[Point(p['x'],p['y']) for p in W['pois'] if g.contains(Point(p['x'],p['y']))]
            solid=[a for a in AR if a['k'] in('plaza','plaza_d','schoolyard','platform','water','canalw','moat','quay','pier','playground','cemetery','parking','site','sandcourt','turf') and not a.get('small') and a['g'].intersects(g)]+[a for a in AR if a['k'] in _PLK and a['g'].intersects(g) and (a.get('n') or any(a['g'].contains(p) for p in pois) or any(a['g'].intersects(b['g']) and a['g'].area>1.6*b['g'].area and b.get('n') for b in keep))]
            solid=[a for a in solid if not(a['k']=='water' and a['g'].area<120 and not a.get('n'))]
            road=unary_union([rr[i]['l'].buffer(rr[i]['w']/2+(3. if rr[i]['c'] in('street','main') else .5),cap_style=2) for i in RT.query(g.buffer(9),predicate='intersects')]+([fw[i]['l'].buffer(fw[i]['w']/2+.3) for i in FT_.query(g,predicate='intersects')] if FT_ is not None else []))
            block=unary_union([b['g'].buffer(.25,join_style=2) for b in keep]+[a['g'] for a in solid]+[road])
            I=g.difference(block);FR=[_Yard(b) for b in front];FR=[y for y in FR if I.buffer(1).contains(Point(y.at(0,1.2)))];hs=[b['g'] for b in front]
            if len(FR)<4: continue
            # neighbours share the ground between their walls
            for y in FR:
                for z in FR:
                    if z is y or abs(y.U[0]*z.U[0]+y.U[1]*z.U[1])<.98 or y.V[0]*z.V[0]+y.V[1]*z.V[1]<.98: continue
                    dx,dy=z.o[0]-y.o[0],z.o[1]-y.o[1];u,v=dx*y.U[0]+dy*y.U[1],dx*y.V[0]+dy*y.V[1];hw=(z.b['parts'][0][2] if abs(z.hd*2-z.b['parts'][0][3])<.01 else z.b['parts'][0][3])/2
                    if abs(v)>9: continue
                    if u>0 and 0<(u-hw)-y.r<4.4: y.r=max(y.r,min(y.r+2.2,(y.r+u-hw)/2)) if not hasattr(y,'_r') else y.r;y._r=1
                    if u<0 and 0<y.l-(u+hw)<4.4 and not hasattr(y,'_l'): y.l=(y.l+u+hw)/2;y._l=1
            HT_=STRtree(hs)
            def grow(limit):
                live=[y for y in FR if y.d<limit]
                while live:
                    nx=[]
                    for y in live:
                        n=y.rect(y.d+1,v0=y.d+.02,i=.12)
                        if not I.contains(n) or any(hs[i] is not y.b['g'] and hs[i].intersection(n).area>.25 for i in HT_.query(n,predicate='intersects')) or any(z is not y and z.d>0 and z.rect(z.d,i=.06).intersection(n).area>.02 for z in FR if abs(z.o[0]-y.o[0])+abs(z.o[1]-y.o[1])<120): continue
                        y.d+=1
                        if y.d<limit: nx.append(y)
                    live=nx
            grow(Q['d'])
            left=lambda:I.difference(unary_union([y.rect(y.d) for y in FR if y.d>0]+[h.buffer(.3) for h in hs])).buffer(-3).buffer(3)
            lanes=[];tried=[]
            for _pass in range(5):                          # one back lane for every big piece of ground that is left in the middle
                M=max((u for u in _parts9(left()) if u.area>700 and not any(q.distance(u.representative_point())<4 for q in tried)),key=lambda u:u.area,default=None)
                if M is None: break
                room=M.buffer(-8)
                if room.is_empty or room.area<40 or M.buffer(-4).is_empty: tried.append(M);continue
                m=list(M.buffer(-4).minimum_rotated_rectangle.exterior.coords);a=math.atan2(m[1][1]-m[0][1],m[1][0]-m[0][0]);L1,L2=math.dist(m[0],m[1]),math.dist(m[1],m[2]);a=a if L1>=L2 else a+math.pi/2;short=min(L1,L2);c=M.buffer(-5).representative_point() if not M.buffer(-4).contains(M.centroid) else M.centroid;best=None
                for da in(0,math.pi/2):
                    for o in range(-int(short*.42),int(short*.42)+1,2):
                        q=(c.x-math.sin(a+da)*o,c.y+math.cos(a+da)*o);l=LineString([(q[0]-400*math.cos(a+da),q[1]-400*math.sin(a+da)),(q[0]+400*math.cos(a+da),q[1]+400*math.sin(a+da))]).intersection(g);l=min(getattr(l,'geoms',[l]),key=lambda u:u.distance(Point(q)))
                        if l.geom_type!='LineString' or l.length<30: continue
                        s=l.project(Point(q))
                        for part in((0,l.length),(0,None),(None,l.length)):
                            inner=l.intersection(M);ip=[l.project(Point(z)) for u in getattr(inner,'geoms',[inner]) if hasattr(u,'coords') for z in u.coords] or [s];x0=part[0] if part[0] is not None else min(ip)+3;x1=part[1] if part[1] is not None else max(ip)-3
                            if x1-x0<24: continue
                            l2=substring(l,x0,x1);z=l2.buffer(2.1);h=[b for b in front if b['g'].intersects(z)]
                            if any(b.get('who') or b.get('n') for b in h) or any(b['g'].intersects(z) for b in keep) or any(a_['g'].intersects(z) for a_ in solid): continue
                            w=len(h)*4+abs(o)*.04+(1.2 if da else 0)+(1.6 if None in part else 0)-l2.intersection(M).length*.02
                            if best is None or w<best[0]: best=(w,l2,h,part)
                if not best or len(best[2])>3 or any(best[1].distance(q)<24 for q in lanes): tried.append(M);continue
                lane=best[1];lanes.append(lane);gone={id(b) for b in best[2]};BL[:]=[b for b in BL if id(b) not in gone];front=[b for b in front if id(b) not in gone];hs=[b['g'] for b in front];FR=[y for y in FR if id(y.b) not in gone];HT_=STRtree(hs);_yn['house in the way of a back lane gone']+=len(gone)
                I=I.difference(lane.buffer(1.9,cap_style=2))
                for y in FR: y.d=0
                grow(Q['d'])
            if not lanes: grow(34)
            lane=unary_union(lanes) if lanes else None;MM=left();M=MM if not MM.is_empty else None
            # the old plots go
            region=unary_union([y.rect(max(y.d,1),v0=-.5) for y in FR]+([M] if M is not None else [])+([lane.buffer(2)] if lane is not None else []));inner=g.difference(road)
            dead={id(b) for b in infill if inner.contains(b['g'].centroid)};BL[:]=[b for b in BL if id(b) not in dead];sg={id(a_) for a_ in solid};ng=[];_yn['old back houses gone']+=len(dead)
            for a_ in AR:
                if id(a_) in sg or not a_['g'].intersects(inner) or a_['k'] not in _PLK+('water','walk','spot'): ng.append(a_);continue
                if a_['k']=='water' and a_['g'].area>120: ng.append(a_);continue
                if inner.buffer(1).contains(a_['g']): continue
                h=a_['g'].difference(region)
                for u in _parts9(h):
                    if u.area>12: ng.append({**a_,'g':u})
            AR[:]=ng;keepz=unary_union([a_['g'] for a_ in solid]) if solid else Polygon();rz=region.difference(keepz)
            shapely.prepare(rz);PT[:]=[p for p in PT if not(abs(p[1]-c0.x)<260 and abs(p[2]-c0.y)<260 and rz.contains(Point(p[1],p[2])) and p[0] not in('grate',))]
            iz=inner.difference(keepz.buffer(.5)) if solid else inner;nl=[]
            for l in LN:
                if l['k'] in _FK9 and l['l'].intersects(iz):
                    x=l['l'].difference(iz)
                    for u in getattr(x,'geoms',[x]):
                        if u.geom_type=='LineString' and u.length>2: nl.append({**l,'l':u})
                else: nl.append(l)
            LN[:]=nl
            names=[]
            for lane1 in lanes:
                nm=front[0]['a'][0] if front else '';w0=sorted(collections.Counter(b['a'][0] for b in front).items(),key=lambda v:-v[1])[0][0];_nam[w0]+=1;name=w0+'一二三四五六七八九'[(_nam[w0]-1)%9]+'巷' if _nam[w0]<10 else w0+'东北南西'[_nam[w0]%4]+'一二三四五六七八九'[_nam[w0]%9]+'巷';RD.append(dict(c='lane',n=name,l=LineString([lane1.interpolate(t,normalized=True) for t in(0,.5,1)]),w=3.4,isl=2,fp=1,br=[],tn=[],town=1,bus=False,trk=False));names.append(name);_yn['back lanes']+=1
            H=unary_union(hs+[b['g'] for b in keep]) if hs else Polygon();drawn=[]
            for y in FR:
                if y.d<2: continue
                b=y.b;k,say=_furnish(y,H,town,b.get('who'));f=y.rect(y.d).difference(H.buffer(.02));f=max(_parts9(f),key=lambda u:u.area,default=None)
                if f is None: continue
                AR.append(dict(k=k,g=f,a=y.ang,t=f"{b['a'][0]} {b['a'][1]} 号的后院",d=('住户：'+'、'.join(b['who'])+'。' if b.get('who') else '')+say+'。',yd=1));_yn['yards']+=1
                kf=Q['fen'][int(abs(y.o[0]*3+y.o[1]))%len(Q['fen'])]
                back=[y.at(y.l,y.d),y.at(y.r,y.d)];onlane=lane is not None and LineString(back).distance(lane)<2.8 or road.distance(LineString(back))<1.4;mid=(y.l+y.r)/2+(y.r-y.l)*.18
                E=[LineString([y.at(y.l,0),back[0]]),LineString([y.at(y.r,0),back[1]])]+([LineString([back[0],y.at(mid-.7,y.d)]),LineString([y.at(mid+.7,y.d),back[1]])] if onlane else [LineString(back)])
                for e in E:                              # one border, one fence
                    near_=[q for q in drawn if q.distance(e)<.55]
                    x=e.difference(unary_union(near_).buffer(.55)) if near_ else e
                    x=x.difference(H.buffer(.1))
                    for u in getattr(x,'geoms',[x]):
                        if u.geom_type=='LineString' and u.length>.9: LN.append(dict(k=kf,l=u));drawn.append(u)
                if onlane: PT.append(('woodpost',*y.at(mid-.8,y.d),y.ang,.9));PT.append(('woodpost',*y.at(mid+.8,y.d),y.ang,.9))
            taken=[]
            for lane,name in zip(lanes,names):            # both sides of the lane: houses with their doors on it, and one place for everybody
                free=I.difference(unary_union([y.rect(y.d,v0=-.3) for y in FR if y.d>0]+[h.buffer(.5) for h in hs]+taken+[o.buffer(1.9) for o in lanes if o is not lane]));a=math.atan2(lane.coords[-1][1]-lane.coords[0][1],lane.coords[-1][0]-lane.coords[0][0]);num=[1,2];lots=[]
                for sd in(1,-1):
                    s=1.
                    while s<lane.length-6:
                        w=_by.uniform(9,11.5) if town!='星川' else _by.uniform(12,17);p=lane.interpolate(min(lane.length,s+w/2));nx,ny=-math.sin(a)*sd,math.cos(a)*sd;F=lambda u,v,p=p,nx=nx,ny=ny:(p.x+math.cos(a)*u+nx*v,p.y+math.sin(a)*u+ny*v);d=0
                        while d<21 and free.contains(Polygon([F(-w/2+.1,2+d),F(w/2-.1,2+d),F(w/2-.1,3+d),F(-w/2+.1,3+d)])): d+=1
                        if d>=5: lots.append((sd,s,w,d,F));s+=w
                        else: s+=2
                big=sorted(range(len(lots)),key=lambda i:-lots[i][3]*lots[i][2]+abs(lots[i][1]+lots[i][2]/2-lane.length/2)*3);com=big[0] if len(lots)>2 else None;ys=[]
                for i,(sd,s,w,d,F) in enumerate(lots):
                    y=_Yard.__new__(_Yard);y.U=(math.cos(a),math.sin(a));y.V=(-math.sin(a)*sd,math.cos(a)*sd);y.o=F(0,2);y.l,y.r=-w/2,w/2;y.d=d;lot=Polygon([F(-w/2,2),F(w/2,2),F(w/2,2+d),F(-w/2,2+d)]);taken.append(lot);T=lambda k,u,v,r=0,z=1:PT.append((k,*y.at(y.l+u*w,v),y.ang+r,z))
                    if i==com or d<9.5:
                        AR.append(dict(k='park',g=lot,a=a,t=name+'的街坊院子',d='整条后巷的人共用：孩子在这里玩，老人在这里下棋，初一有人来给石狐狸换水。' if i==com else '一小块公用的地，谁先来谁种花。'))
                        if i==com:
                            [T(*q) for q in(('swing',.24,d*.62,0,.8),('sandpit',.72,d*.66,0,.8),('bench',.2,1.6,0,.9),('bench',.5,1.6,0,.9),('well',.82,1.8,0,.8),('palm' if town=='椰风村' else 'round' if town!='樱花小镇' else 'sakura',.12,d-1.5,0,.9),('redmaple' if town in('枫林城','鹿鸣原') else 'palm' if town=='椰风村' else 'round',.9,d-1.5,0,.8))]
                            if d>11: b9=dict(parts=[(*y.at(0,d-2.2),2.6,2.4,y.ang,'hip','#a34b3a')],k='temple',n=None,a=None,h=1,use='街坊供的石狐狸，每个月初一换一次水');x9,y9,w9,d9,a9=b9['parts'][0][:5];b9['g']=affinity.rotate(box(x9-w9/2,y9-d9/2,x9+w9/2,y9+d9/2),a9,use_radians=True);BL.append(b9)
                        else: [T('flowerbed' if j%2 else 'greens',.25+.5*(j%2),1.6+1.8*(j//2),0,.8) for j in range(int(max(1,(d-1.5)//1.8))*2)];T('bench',.5,.9,0,.8)
                        for e in(LineString([F(-w/2,2),F(-w/2,2+d)]),LineString([F(w/2,2),F(w/2,2+d)]),LineString([F(-w/2,2+d),F(w/2,2+d)])):
                            x=e.difference(unary_union(drawn).buffer(.7)) if drawn else e
                            for u in getattr(x,'geoms',[x]):
                                if u.geom_type=='LineString' and u.length>1.2: LN.append(dict(k='hedge' if i==com else 'fence',l=u));drawn.append(u)
                        _yn['places for the neighbours']+=1;continue
                    hd=min(d-3.,_by.uniform(8,10.5));hw=w-_by.uniform(.7,1.4);col=_by.choice(Q['cols']);ht=1 if town!='星川' else _by.choice((2,3,4));n=num[0 if sd>0 else 1];num[0 if sd>0 else 1]+=2;x,yy=y.at(0,.7+hd/2);a_=y.ang;B=affinity.rotate(box(x-hw/2,yy-hd/2,x+hw/2,yy+hd/2),a_,origin=(x,yy),use_radians=True)
                    BL.append(dict(parts=[(x,yy,hw,hd,a_,Q['rf'],col)],k=Q['back'],n=None,a=(name,n),h=ht,g=B,door=y.at(hw*_by.choice((-.22,0,.2)),.7),use=None));_yn['houses on a back lane']+=1
                    y.o=y.at(0,.7+hd);y.d=d-.7-hd
                    if y.d>=2:
                        k,say=_furnish(y,B,town,None);AR.append(dict(k=k,g=y.rect(y.d),a=y.ang,t=f'{name} {n} 号的后院',d=say+'。'))
                        for e in(LineString([y.at(y.l,-hd*.4),y.at(y.l,y.d)]),LineString([y.at(y.r,-hd*.4),y.at(y.r,y.d)]),LineString([y.at(y.l,y.d),y.at(y.r,y.d)])):
                            x_=e.difference(unary_union(drawn).buffer(.7)) if drawn else e;x_=x_.difference(B.buffer(.1))
                            for u in getattr(x_,'geoms',[x_]):
                                if u.geom_type=='LineString' and u.length>1.: LN.append(dict(k=Q['fen'][-1],l=u));drawn.append(u)
                BYLOG.append((town,round(c0.x),round(c0.y),name,len(lots),[round(q[3]) for q in lots]))
            # what is still left over belongs to everybody: a kitchen garden with beds in rows, a well, fruit trees
            used9=unary_union([y.rect(y.d,v0=-.3) for y in FR if y.d>0]+[h.buffer(.6) for h in hs]+taken+[l.buffer(2.2) for l in lanes])
            for u in _parts9(I.difference(used9).buffer(-1.6).buffer(1.6)):
                if u.area<70: continue
                m=list(u.minimum_rotated_rectangle.exterior.coords);a=math.atan2(m[1][1]-m[0][1],m[1][0]-m[0][0]);inn=u.buffer(-1.6);big=u.area>420;c=u.representative_point();num9=0
                AR.append(dict(k='garden' if big else 'park',g=u,a=a,t='街坊的公用菜园' if big else '街坊的小绿地',d='整个街区的人一起种，谁家做饭缺葱都来这里拔。' if big else '几棵树，一张长椅。',yd=1));R_=max(math.dist(m[0],m[1]),math.dist(m[1],m[2]))/2;cx,cy=u.minimum_rotated_rectangle.centroid.coords[0]
                kd=(int(abs(c.x)*3+abs(c.y)*7)//11)%4 if u.area<2600 else 3
                if town=='星川': kd=4
                if town=='椰风村': kd=1
                A9=AR[-1];ca,sa=math.cos(a),math.sin(a);G9=lambda x_,y_:(cx+ca*x_-sa*y_,cy+sa*x_+ca*y_);WD=min(math.dist(m[0],m[1]),math.dist(m[1],m[2]))/2 or 1;L9=R_
                if math.dist(m[0],m[1])<math.dist(m[1],m[2]): a+=math.pi/2;ca,sa=math.cos(a),math.sin(a);G9=lambda x_,y_:(cx+ca*x_-sa*y_,cy+sa*x_+ca*y_)
                ok9=lambda p,r=1.:inn.contains(Point(p)) and not any(Point(p).distance(l)<2.4+r for l in lanes)
                def way9(q,w=1.1):
                    for z in _parts9(LineString([G9(*t) for t in q]).buffer(w,cap_style=2).intersection(u)):
                        if z.area>4: AR.append(dict(k='pkwalk',g=z,pri=2.3))
                if not big:
                    for iu in range(-int(R_//4),int(R_//4)+1):
                        for iv in range(-int(R_//3),int(R_//3)+1):
                            p=G9(iu*4.2,iv*2.6)
                            if ok9(p) and (iu*7+iv*5)%9==0: PT.append((('orange_t','round','palm' if town=='椰风村' else 'redmaple' if town in('枫林城','鹿鸣原') else 'round')[(iu+iv)%3],*p,iu,.8))
                elif kd in(0,3):                          # plots of single families: a path through the middle, hedges between, every plot sown differently
                    if kd==3: A9['k']='grass_p' if 0 else 'garden'
                    way9([(-L9,0),(L9,0)]);n9=max(2,int(2*L9/13));st=2*L9/n9
                    A9['t'],A9['d']='几家人分着种的园子','中间一条小路，每块地插着一根写名字的木牌。种得最好的那块，牌子上只写着「谢谢」。'
                    for i9 in range(n9):
                        for sd in(1,-1):
                            x0=-L9+i9*st;h9=(i9*5+(sd>0)*3+int(c.x))%6;mid9=G9(x0+st/2,sd*(WD*.55+.6))
                            z=Polygon([G9(x0+.7,sd*1.8),G9(x0+st-.7,sd*1.8),G9(x0+st-.7,sd*(WD-.6)),G9(x0+.7,sd*(WD-.6))]).intersection(u.buffer(-1.))
                            z=max(_parts9(z),key=lambda q:q.area,default=None)
                            if z is None or z.area<22 or any(z.distance(l)<2.2 for l in lanes): continue
                            if i9: 
                                e9=LineString([G9(x0,sd*2),G9(x0,sd*(WD-.5))]).intersection(u)
                                if e9.geom_type=='LineString' and e9.length>3: LN.append(dict(k=('hedge','fence','hedge')[i9%3],l=e9))
                            if h9 in(0,1,4): AR.append(dict(k={0:'veg',1:'flower',4:'herb'}[h9],g=z.buffer(-.4),a=a+(math.pi/2 if i9%2 else 0),pri=2.1))
                            elif h9==2:
                                for q9 in range(5):
                                    p=G9(x0+2+(q9%2)*(st-4),sd*(3.2+q9//2*3.6)); ok9(p) and z.contains(Point(p)) and PT.append(('orange_t',*p,q9,.7))
                            elif h9==3:
                                b9=G9(x0+st/2,sd*max(3.6,WD-3.2));bb=affinity.rotate(box(b9[0]-1.6,b9[1]-1.3,b9[0]+1.6,b9[1]+1.3),a,use_radians=True)
                                if u.contains(bb): BL.append(dict(parts=[(*b9,3.2,2.6,a,'gable','#8b7d68')],k='shed',n=None,a=None,h=1,g=bb,use='放锄头和水壶的小棚'))
                                for q9 in range(4): p=G9(x0+2+q9%2*(st-4),sd*(3+q9//2*2.4)); ok9(p) and PT.append(('greens',*p,a,.8))
                            else:
                                for q9 in range(6): p=G9(x0+2+q9%3*(st-4)/2,sd*(3+q9//3*3)); ok9(p) and PT.append((('blooms','flowerbed','greens')[q9%3],*p,a,.8))
                elif kd==1:                                # an orchard in the grass
                    tr=('palm','palm','orange_t') if town=='椰风村' else ('sakura','orange_t','round') if town=='樱花小镇' else ('orange_t','round','orange_t')
                    A9.update(k='park',t='街坊的椰子园' if town=='椰风村' else '街坊的果园',d='果子熟了，先敲三下竹筒，再一起摘。');way9([(-L9,-WD*.3),(0,WD*.15),(L9,-WD*.2)])
                    for iu in range(-int(L9//6.4),int(L9//6.4)+1):
                        for iv in range(-int(WD//6),int(WD//6)+1):
                            p=G9(iu*6.4+(iv%2)*3.2,iv*6+(iu*7%3-1)*.6)
                            if ok9(p,2) and abs(iv*6+WD*.1)>2.6: PT.append((tr[(iu*3+iv)%3],*p,iu+iv,.72+.09*((iu+iv*2)%3)))
                    for x_ in(-L9*.4,L9*.4): p=G9(x_,WD*.5); ok9(p) and PT.append(('bench',*p,a,.9))
                elif kd==2:                                # drying ground and a place to play
                    A9.update(k='park',t='街坊的晒场',d='晴天晒被子，晚上晒月亮。孩子在被子中间捉迷藏。');way9([(-L9,0),(L9,0)])
                    for i9 in range(-int(L9//7),int(L9//7)+1):
                        p=G9(i9*7,WD*.45);q9=G9(i9*7,-WD*.5)
                        ok9(p,1.5) and PT.append((('cloth','cloth','round','swing','bench','cloth','sandpit')[i9%7],*p,a,.9));ok9(q9,1.5) and PT.append((('round','table','flowerbed','bench','orange_t','rug' if 0 else 'greens','round')[i9%7],*q9,a,.85))
                else:                                      # in the big city: paving, bicycles, planters, a tree or two
                    A9.update(k='court',t='楼后的小广场',d='白天停单车和送货的小车，晚上有人把椅子搬出来吃面。');way9([(-L9,0),(L9,0)],1.6)
                    for i9 in range(-int(L9//4.4),int(L9//4.4)+1):
                        for sd in(1,-1):
                            p=G9(i9*4.4,sd*max(2.8,WD*.55)); ok9(p,1.2) and PT.append((('planter','bike','bike','ginkgo','bench','pottedtree','vending','bikerack')[(i9*3+(sd>0)*5)%8],*p,a+(math.pi/2 if (i9*3+(sd>0)*5)%8 in(1,2) else 0),.9))
                PT.append(('well' if big and town!='星川' else 'bench',c.x,c.y,a,.9));_yn['kitchen gardens' if big else 'small greens']+=1
            _yn['blocks '+town]+=1
def _backlanes():
    """an old lane whose houses are still there comes back: those houses have no other way to the street"""
    T=STRtree([r['l'] for r in RD if r['c'] not in('ghost','trail','track') and not r.get('tn')]);H=[b for b in BL if b['g'].area>35 and b['k'] in('house','stone','machiya','adobe','cabin','chalet','shop_b','tower_b','flats','gassho')];HT=STRtree([b['g'] for b in H]);A=[a for a in AR if a.get('yd') or a['k'] in _PLK];n=0
    for r in _lost:
        h=[int(i) for i in HT.query(r['l'],predicate='dwithin',distance=12) if not len(T.query(H[i]['g'],predicate='dwithin',distance=15))]
        if len(h)<4: continue
        RD.append(r);n+=1;z=r['l'].buffer(r['w']/2+.6,cap_style=2);r['back']=1
        for a in A:
            if a['g'].intersects(z): a['g']=max(_parts9(a['g'].difference(z)),key=lambda u:u.area,default=a['g'])
        PT[:]=[p for p in PT if p[0]=='grate' or not z.contains(Point(p[1],p[2]))]
        o=[]
        for l in LN:
            if l['k'] in _FK9 and l['l'].intersects(z): o+=[{**l,'l':u} for u in getattr(l['l'].difference(z),'geoms',[l['l'].difference(z)]) if u.geom_type=='LineString' and u.length>.9]
            else: o.append(l)
        LN[:]=o;q=r['l'].interpolate(.5,normalized=True);print('lane given back',round(q.x),round(q.y),len(h),'houses')
    _yn['lanes given back']=n
backyards(globals().get('BY_ONLY'));_backlanes();print('backyards',dict(_yn));json.dump(BYLOG,open('/tmp/h/backyards.json','w'),ensure_ascii=False)
