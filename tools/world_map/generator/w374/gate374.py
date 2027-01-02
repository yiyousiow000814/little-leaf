# one wide gate for every fenced home with its own car: python3 gate374.py in.pkl out.pkl
import pickle,json,math,sys,collections,glob
import shapely
from shapely.geometry import *;import shapely.affinity;from shapely.ops import unary_union,nearest_points;from shapely.strtree import STRtree
FK={'fence':'w','hedge':'g','lowwall':'i','mudwall':'w','whitewall':'w'}
CARS={'car','car2','car_r','car_g','car_w','car_b','car_y','car_v'}
def gates(W,GL,skip=(),log=None):
    BL,AR,PT,LN,S=W['blds'],W['areas'],W['pts'],W['lines'],W['surf']
    roads=[g for v in S['m'].values() for g in v];walk=S['w'];hardk={'asphalt','parking','plaza','pkwalk','walk','deck','quay','pier'}
    bi=list(BL);BIX={x:n for n,x in enumerate(bi)};BG=[BL[i]['g'] for i in bi];bt=STRtree(BG)
    tgt=roads+list(walk)+[a['g'] for a in AR if a['k'] in('asphalt','parking')]+list(S['f']);nr=len(roads);tt=STRtree(tgt)
    ag=[a['g'] for a in AR];at=STRtree(ag);pg=[Point(p[1:3]) for p in PT];pt=STRtree(pg)
    lines=dict(enumerate(LN));lt=STRtree([l['l'] for l in LN]);extra=[];dead=set();pdead=set();adead=set();newp=[];newa=[];st=collections.Counter();out={}
    def near_lines(g):
        r=[(int(k),lines[int(k)]) for k in lt.query(g,predicate='intersects') if int(k) not in dead and lines[int(k)]['k'] in FK]
        return r+[(('x',k),l) for k,l in enumerate(extra) if l is not None and l['k'] in FK and l['l'].intersects(g)]
    def kill(k):
        if isinstance(k,tuple):extra[k[1]]=None
        else:dead.add(k)
    for p,ids in GL.items():
        for i,_ in ids:
            if p in skip or i in skip:continue
            b=BL[i];h=b['g'];a=b['dr'][0] if b.get('dr') else None;D=Point(b['door'][:2]) if b.get('door') else h.centroid
            reg=h.buffer(9);near=[int(k) for k in pt.query(reg,predicate='contains') if int(k) not in pdead]
            if any(PT[k][0].startswith('cgate') and pg[k].distance(h)<8.5 and int(bt.query_nearest(pg[k])[0])==BIX[i] for k in near):st['already']+=1;continue
            own=lambda k:bi[int(bt.query_nearest(pg[k])[0])]==i
            cars=[k for k in near if PT[k][0] in CARS and own(k)];gd=[k for k in near if PT[k][0]=='gdoor' and pg[k].distance(h)<.6]
            dv=[int(k) for k in at.query(h,'dwithin',distance=.6) if AR[int(k)]['k'] in('dvf','dvs','dvb','dvg','dvc','dvl','dvp','dve','dvd') and int(bt.query_nearest(ag[int(k)].representative_point())[0])==BIX[i]]
            def wid(g):
                c=list(g.minimum_rotated_rectangle.exterior.coords) if g.area>.5 else [(0,0)]*4;return min(math.dist(c[0],c[1]),math.dist(c[1],c[2]))
            dv=[k for k in dv if wid(ag[k])>=2.2 and not ag[k].buffer(-1.05).is_empty]
            if not dv and not cars and not gd:
                dv=[int(k) for k in at.query(h,'dwithin',distance=5) if AR[int(k)]['k'] in('dvs','dvb','dvg','dvc','dvl','dvp','dve','dvd') and wid(ag[int(k)])>=2.4 and int(bt.query_nearest(ag[int(k)].representative_point())[0])==BIX[i]]
            for c_ in cars:
                dv+=[int(k) for k in at.query(pg[c_],'dwithin',distance=.4) if AR[int(k)]['k'][:2]=='dv' and int(k) not in dv and wid(ag[int(k)])>=2.2]
            starts=[]
            for k in cars:starts.append(('car',pg[k],[PT[k][3],PT[k][3]+math.pi]))
            for k in gd:
                starts.append(('garage',pg[k],[PT[k][3],PT[k][3]+math.pi]))
            for k in ([q for q in dv if not any(ag[q].distance(pg[z])<.5 for z in cars)] if cars or not gd else []):
                m=ag[k].minimum_rotated_rectangle;c=list(m.exterior.coords);t=math.atan2(c[1][1]-c[0][1],c[1][0]-c[0][0]);
                er=ag[k].buffer(-1.25);rp=(er if not er.is_empty else ag[k]).representative_point();rn=min((nearest_points(tgt[int(z)],rp)[0] for z in tt.query(rp.buffer(16))),key=lambda q:q.distance(rp),default=None)
                starts.append(('drive',rp,[t+q*math.pi/2 for q in range(4)]+([math.atan2(rn.y-rp.y,rn.x-rp.x)] if rn is not None else [])))
            if not starts:
                mk=None;tn=[tgt[int(z)] for z in tt.query(h.buffer(14))];plot=[int(k) for k in at.query(h,'dwithin',distance=.8) if AR[int(k)]['k'] in('garden','jgarden','court','court_d','yard','sandlot','gravelc','snowlot','lawn','terrace') and int(bt.query_nearest(ag[int(k)].representative_point())[0])==BIX[i]]
                pu=unary_union([ag[k].buffer(.12) for k in plot]) if plot else Polygon()
                for k,l in near_lines(h.buffer(12)):
                    if not tn or pu.is_empty or l['l'].distance(pu)>.6:continue
                    c_=list(l['l'].coords)
                    for A,B_ in zip(c_[:-1],c_[1:]):
                        n_=math.dist(A,B_)
                        if n_<3.7:continue
                        e=((B_[0]-A[0])/n_,(B_[1]-A[1])/n_)
                        for t_ in [1.85+q*.6 for q in range(int((n_-3.7)/.6)+1)]:
                            M=(A[0]+e[0]*t_,A[1]+e[1]*t_);Mp=Point(M)
                            if min(g.distance(Mp) for g in tn)>1.4:continue
                            for sg in(1,-1):
                                w=(-e[1]*sg,e[0]*sg);R_=Polygon([(M[0]+e[0]*x+w[0]*y,M[1]+e[1]*x+w[1]*y) for x,y in((-1.65,.12),(1.65,.12),(1.65,5.5),(-1.65,5.5))])
                                if R_.intersection(h).area>.02 or R_.difference(pu).area>1.2 or R_.intersection(ou).area>.02:continue
                                outw=LineString([M,(M[0]-w[0]*6,M[1]-w[1]*6)])
                                if outw.buffer(1.2).intersection(ou).area>.05:continue
                                sc=Point(M[0]+w[0]*3,M[1]+w[1]*3).distance(D)+.8*sum(1 for q in near if R_.contains(pg[q]))+(2 if any(PT[q][0]=='bgate' and pg[q].distance(Mp)<2.6 for q in near) else 0)
                                if mk is None or sc<mk[0]:mk=(sc,M,w,R_)
                if mk is not None:
                  _,M,w,R_=mk;c0=(M[0]+w[0]*2.95,M[1]+w[1]*2.95);newp.append((('car_r','car_g','car_w','car_v','car_y')[i%5],*c0,math.atan2(w[1],w[0]),1));newa.append((next((k for k in plot if AR[k]['k'][:5]=='court'),None),R_));st['new place in the yard']+=1
                  for q in near:
                      if R_.buffer(.3).contains(pg[q]) and PT[q][0]!='bgate':pdead.add(q)
                  starts.append(('car',Point(c0),[math.atan2(-w[1],-w[0])]))
            if not starts:
                co=[int(k) for k in at.query(h,'dwithin',distance=.5) if AR[int(k)]['k'] in('court','court_d','yard','sandlot','gravelc','terrace') and ag[int(k)].buffer(-1.2).area>.5 and int(bt.query_nearest(ag[int(k)].buffer(-1.2).representative_point())[0])==BIX[i]]
                for k in co[:3]:starts.append(('court',ag[k].buffer(-1.2).representative_point(),[a+q*math.pi/2 for q in range(4)] if a is not None else [q*math.pi/2 for q in range(4)]))
            if not starts:st['no room for a car']+=1;out[i]=(p,'no place');continue
            cg=unary_union([ag[k].buffer(.15) for k in dv]) if dv else None
            best=None;others=[BG[int(k)] for k in bt.query(h.buffer(26)) if bi[int(k)]!=i and BL[bi[int(k)]]['k'] not in('canopy',)]
            ou=unary_union(others) if others else Polygon();tk=[int(k) for k in tt.query(h.buffer(24))]
            for rank,(kind,s,ds) in enumerate(starts):
                for t in ds:
                    u=(math.cos(t),math.sin(t));ray=LineString([(s.x,s.y),(s.x+u[0]*22,s.y+u[1]*22)]);dm=99
                    for k in tk:
                        g=tgt[k]
                        if g.intersects(ray):
                            q=g.intersection(ray).distance(s)
                            if q<dm:dm=q
                    if dm>21 or kind=='court' and dm>6.5 or dm<.3 and kind!='garage':continue
                    c=LineString([(s.x+u[0]*(.6 if kind=='garage' else 0),s.y+u[1]*(.6 if kind=='garage' else 0)),(s.x+u[0]*max(dm,.7),s.y+u[1]*max(dm,.7))]);cor=c.buffer(1.25,cap_style=2)
                    if cor.intersection(ou).area>.2 or cor.intersection(h).area>.4:continue
                    fl=near_lines(cor.buffer(.5,cap_style=2));dg=cg.intersection(cor).area if cg is not None else 0;off=max(0,(cor.area-dg)/2.5-1.2) if dv else 0
                    if kind=='drive' and off>2.2 and off<5:continue
                    if cg is not None and kind!='garage':
                        en=Point(s.x+u[0]*dm,s.y+u[1]*dm)
                        if cg.distance(en)>1:off+=5
                    sc=dm+1.2*off+{'car':0,'garage':1,'drive':1,'court':6}[kind]+(0 if t==ds[0] or kind!='garage' else 3)+2.5*max(0,len({k for k,_ in fl})-1)
                    if best is None or sc<best[0]:best=(sc,kind,s,u,dm,fl,c)
            if best is None:
                if gd:st['garage door in the front']+=1;out[i]=(p,'garage door');continue
            if best is None:st['no way out']+=1;out[i]=(p,'no way');continue
            if any(PT[int(k)][0].startswith('cgate') for k in pt.query(best[6],'dwithin',distance=2.2)):st['already']+=1;continue
            sc,kind,s,u,dm,fl,c=best;v=(-u[1],u[0]);loc=lambda x,y:((x-s.x)*u[0]+(y-s.y)*u[1],(x-s.x)*v[0]+(y-s.y)*v[1])
            # where the yard's edge crosses the way out
            cr=[]
            for k,l in fl:
                x=l['l'].intersection(c)
                if not x.is_empty:
                    q=x.representative_point();cr.append((loc(q.x,q.y)[0],k,l))
            if kind=='garage' and (dm<1.6 or not cr and dm<5):st['garage at the pavement']+=1;out[i]=(p,'garage door');continue
            side=LineString([(s.x+u[0]*max(dm-2.5,0)-v[0]*6,s.y+u[1]*max(dm-2.5,0)-v[1]*6),(s.x+u[0]*(dm+.3)-v[0]*6,s.y+u[1]*(dm+.3)-v[1]*6)])
            if cr:
                at_,k,l=max(cr,key=lambda q:q[0]);m=(s.x+u[0]*at_,s.y+u[1]*at_);typ='cut'
                # direction of that fence there
                L=l['l'];pr=L.project(Point(m));A,B=L.interpolate(max(0,pr-.8)),L.interpolate(min(L.length,pr+.8));an=math.atan2(B.y-A.y,B.x-A.x);fk=l['k']
                if abs(math.cos(an-math.atan2(u[1],u[0])))>.55:an=math.atan2(v[1],v[0])
            else:
                # open mouth: fence ends on both sides near the pavement
                z=Polygon([(s.x+u[0]*x+v[0]*y,s.y+u[1]*x+v[1]*y) for x,y in((max(dm-3.2,.2),-5.2),(dm+.5,-5.2),(dm+.5,5.2),(max(dm-3.2,.2),5.2))])
                E=[]
                for k,l in near_lines(z):
                    for q in (l['l'].coords[0],l['l'].coords[-1],*[x for x in l['l'].coords[1:-1]]):
                        if z.covers(Point(q)):E.append((loc(*q[:2]),l['k'],q))
                hz=h.intersection(z)
                if not hz.is_empty:
                    hp=nearest_points(hz,Point(s.x+u[0]*(dm-.4),s.y+u[1]*(dm-.4)))[0];E.append((loc(hp.x,hp.y),None,(hp.x,hp.y)))
                Lf=[e for e in E if e[0][1]<-1];Rt=[e for e in E if e[0][1]>1]
                if (not Lf or not Rt) and kind in('drive','car') and dv:
                    # a bay beside the yard: becomes part of the yard, fenced on its open sides, gate at its mouth
                    B=cg.buffer(.25,join_style=2);B=max(getattr(B,'geoms',[B]),key=lambda q:q.area).simplify(.25);yl=[(k,l) for k,l in near_lines(B.buffer(3.6)) if l['l'].distance(h)<9]
                    J=unary_union([l['l'] for _,l in yl]+[h]);gp=J.distance(B)
                    if .5<gp<3.6:
                        x0,y0=nearest_points(B,J);from_=B;B=unary_union([shapely.affinity.translate(B,(y0.x-x0.x)*q,(y0.y-x0.y)*q) for q in(0,.33,.66,.98)]).convex_hull.difference(h.buffer(.02))
                        B=max(getattr(B,'geoms',[B]),key=lambda q:q.area)
                        if B.intersection(ou).area>.05 or any(B.intersection(ag[int(k)]).area>.6 for k in at.query(B) if int(k) not in dv and AR[int(k)]['k'] in('dvf','dvb','dvg','dvc','dvl','dvp','asphalt','water','parking')) or any(B.intersection(tgt[z]).area>2 for z in tk):B=from_
                    yf=[(k,l) for k,l in near_lines(B.buffer(.9)) if l['l'].distance(h)<9]
                    if B.area<110 and (unary_union([l['l'] for _,l in yf]+[h.boundary]).intersection(B.buffer(.9)).length>1.5):
                        kf=collections.Counter(l['k'] for _,l in yf).most_common(1)[0][0] if yf else min(((l['l'].distance(h),l['k']) for _,l in near_lines(h.buffer(45))),default=(0,'fence'))[1];edge=B.exterior;far=Polygon([(s.x+u[0]*x+v[0]*y,s.y+u[1]*x+v[1]*y) for x,y in((dm-.9,-4),(dm+3,-4),(dm+3,4),(dm-.9,4))])
                        mo_=edge.intersection(far);
                        if mo_.length>2.6:
                            inner=unary_union([l['l'] for _,l in yf]).buffer(1.1).union(h.buffer(.8));rest=edge.difference(far).difference(inner).difference(ou.buffer(.4));hit=unary_union([g for g in tgt[:nr+len(walk)] if g.distance(B)<1] or [Polygon()]);rest=rest.difference(hit.buffer(.05))
                            otherdv=unary_union([ag[int(k)] for k in at.query(B.buffer(1)) if AR[int(k)]['k'][:2]=='dv' and int(k) not in dv] or [Polygon()]);rest=rest.difference(otherdv.buffer(.1))
                            for k,l in yf:
                                g=l['l'].difference(B.buffer(.85));kill(k);extra+=[dict(l,l=q) for q in getattr(g,'geoms',[g]) if q.length>1.2]
                            extra+=[dict(k=kf,l=q) for q in getattr(rest,'geoms',[rest]) if q.geom_type=='LineString' and q.length>1.2]
                            pm=(s.x+u[0]*(dm-.25),s.y+u[1]*(dm-.25));mr=[loc(x,y)[1] for g_ in getattr(mo_,'geoms',[mo_]) for x,y in g_.coords];w=min(3.5,max(mr)-min(mr));mid=(max(mr)+min(mr))/2
                            m=(pm[0]+v[0]*mid,pm[1]+v[1]*mid);an=math.atan2(v[1],v[0]);newp.append(('cgate_'+FK[kf]+'2',*m,an,round(w/3.5,3)));st['bay joined to the yard']+=1;out[i]=(p,'bay',kind,round(dm,1),m);continue
                if not Lf or not Rt:st['open front, no fence to join']+=1;out[i]=(p,'open',kind);continue
                e1=max(Lf,key=lambda e:e[0][1]*1.0+.5*e[0][0]);e2=min(Rt,key=lambda e:e[0][1]-.5*e[0][0]);an=math.atan2(e2[2][1]-e1[2][1],e2[2][0]-e1[2][0]);w=math.hypot(e2[2][1]-e1[2][1],e2[2][0]-e1[2][0]);m=((e1[2][0]+e2[2][0])/2,(e1[2][1]+e2[2][1])/2);fk=e1[1] or e2[1] or 'fence';typ='mouth'
                if w<2.6:st['mouth too narrow']+=1;out[i]=(p,'narrow',round(w,1));continue
                if w>3.7:   # gate on the way itself, short fences to both ends
                    t0=max(-w/2+1.8,min(w/2-1.8,((s.x-m[0])*math.cos(an)+(s.y-m[1])*math.sin(an))));m2=(m[0]+math.cos(an)*t0,m[1]+math.sin(an)*t0)
                    for e,sg in((e1,-1),(e2,1)):
                        q=(m2[0]+sg*1.75*math.cos(an),m2[1]+sg*1.75*math.sin(an))
                        if math.hypot(q[0]-e[2][0],q[1]-e[2][1])>.25:extra.append(dict(lines[0],k=fk,l=LineString([e[2][:2],q])) if False else dict(k=fk,l=LineString([e[2][:2],q])))
                    m=m2;scl=1
                else:scl=round(w/3.5,3)
            if typ=='cut':
                scl=1;e=(math.cos(an),math.sin(an));hole=LineString([(m[0]-e[0]*1.78,m[1]-e[1]*1.78),(m[0]+e[0]*1.78,m[1]+e[1]*1.78)]).buffer(.9,cap_style=2)
                for k,l in near_lines(hole):
                    g=l['l'].difference(hole);kill(k);extra+=[dict(l,l=q) for q in getattr(g,'geoms',[g]) if q.length>.35]
                # any other fence across the way
                for k,l in near_lines(c.buffer(1.3,cap_style=2)):
                    g=l['l'].difference(c.buffer(1.3,cap_style=2))
                    if l['l'].length-g.length>.4 and l['l'].intersects(c):kill(k);extra+=[dict(l,l=q) for q in getattr(g,'geoms',[g]) if q.length>.5]
            if kind=='car':
                rc=Polygon([(s.x+u[0]*x+v[0]*y,s.y+u[1]*x+v[1]*y) for x,y in((-2.45,-1),(2.45,-1),(2.45,1),(-2.45,1))]);gl=lambda M,A:LineString([(M[0]-1.7*math.cos(A),M[1]-1.7*math.sin(A)),(M[0]+1.7*math.cos(A),M[1]+1.7*math.sin(A))])
                if gl(m,an).intersects(rc):
                    m=(s.x+u[0]*max(2.75,dm-.3),s.y+u[1]*max(2.75,dm-.3));an=math.atan2(v[1],v[0]);scl=1;st['gate put before the car']+=1
                    if gl(m,an).distance(ou)<.02 or dm<2.5:st['car too near the pavement']+=1
            e=(math.cos(an),math.sin(an));d_car=abs((s.x-m[0])*-e[1]+(s.y-m[1])*e[0]);style=FK[fk]+('1' if kind!='car' and d_car>2.2 or d_car>4.3 else '2')
            newp.append(('cgate_'+style,m[0],m[1],an,scl));st[typ]+=1;st['by '+kind]+=1;out[i]=(p,typ,kind,round(dm,1),m)
            # the bay and the yard are one: the fence between them goes
            if cg is not None and kind in('car','drive'):
                hull=unary_union([max(getattr(cg,'geoms',[cg]),key=lambda q:q.area),h]).convex_hull;hull=hull.difference(unary_union([LineString([(m[0]-e[0]*30,m[1]-e[1]*30),(m[0]+e[0]*30,m[1]+e[1]*30)]).buffer(.75),ou.buffer(.3)]))
                sh_=cg.buffer(1.1).intersection(hull)
                for k,l in near_lines(sh_):
                    if l['l'].distance(h)>6 or l['l'].intersection(sh_).length<1:continue
                    side_=max((g for g in getattr(l['l'].intersection(sh_),'geoms',[l['l'].intersection(sh_)])),key=lambda g:g.length);q_=side_.interpolate(.5,normalized=True);cc=cg.centroid
                    if h.distance(q_)>h.distance(cc)-.6:continue
                    g=l['l'].difference(sh_);kill(k);extra+=[dict(l,l=q) for q in getattr(g,'geoms',[g]) if q.length>.6];st['fence between bay and yard gone']+=1
            # the small gate on the same side goes, its gap is closed
            for k in near:
                if PT[k][0]!='bgate' or k in pdead:continue
                q=PT[k];rel=(q[1]-m[0])*-e[1]+(q[2]-m[1])*e[0];al=(q[1]-m[0])*e[0]+(q[2]-m[1])*e[1]
                if not own(k) or abs(rel)>2.6 or abs(math.sin(q[3]-an))>.5 or abs(al)>16:continue
                pdead.add(k);st['small gate gone']+=1;w=(math.cos(q[3]),math.sin(q[3]));P=Point(q[1:3]);E=[]
                for kk,l in near_lines(P.buffer(1.6)):
                    for c_ in(l['l'].coords[0],l['l'].coords[-1]):
                        if P.distance(Point(c_))<1.6:E.append((((c_[0]-q[1])*w[0]+(c_[1]-q[2])*w[1]),c_[:2],l['k']))
                lo=[x for x in E if x[0]<0];hi=[x for x in E if x[0]>0]
                if lo and hi:extra.append(dict(k=lo[0][2],l=LineString([max(lo)[1],min(hi)[1]])))
                elif abs(al)>2.6:st['gap not closed']+=1
                # the path from the door turns to the court
                for x in at.query(P,'dwithin',distance=1.1):
                    x=int(x)
                    if AR[x]['k'] in('walk','dvs','dvf') and ag[x].area<16 and ag[x].distance(D)<1.2 and x not in dv:
                        inn=(D.x-m[0])*-e[1]+(D.y-m[1])*e[0];sg=1 if inn>0 else -1;y0=max(.9,min(abs(inn)-.75,1.6 if abs(inn)<2.4 else abs(inn)-.8));sp=lambda t,y:(m[0]+e[0]*t-e[1]*sg*y,m[1]+e[1]*t+e[0]*sg*y);td=(D.x-m[0])*e[0]+(D.y-m[1])*e[1]
                        if abs(td)>1.7:
                            w_=unary_union([LineString([sp(td,abs(inn)),sp(td,y0),sp(math.copysign(1.2,td),y0)]).buffer(.6,cap_style=2,join_style=2)]).difference(h.buffer(.03))
                            if w_.geom_type=='Polygon' and w_.intersection(ou).area<.05:newa.append((x,w_));st['path turned']+=1
                        adead.add(x)
    # write back
    LN[:]=[l for k,l in lines.items() if k not in dead]+[l for l in extra if l is not None]
    PT[:]=[q for k,q in enumerate(PT) if k not in pdead]+newp
    add=[dict(AR[x],g=g) if x is not None else dict(k='court',g=g,a=None) for x,g in newa];
    if add:
        t=STRtree([q['g'] for q in add])
        for k,q in enumerate(AR):
            if k in adead or q['k'] not in('garden','jgarden','lawn','yard','snowlot','moss','flower','bed'):continue
            hit=t.query(q['g'],predicate='intersects')
            if len(hit):
                g=q['g'].difference(unary_union([add[int(z)]['g'] for z in hit]));gs=[z for z in getattr(g,'geoms',[g]) if z.area>.3]
                if gs:
                    AR[k]=dict(q,g=gs[0]);add+=[dict(q,g=z) for z in gs[1:]]
    AR[:]=[q for k,q in enumerate(AR) if k not in adead]+add
    return st,out
if __name__=='__main__':
    d=pickle.load(open(sys.argv[1],'rb'));W=d['W'];GL=json.load(open('/tmp/x/gates.json'));W['blds']=W['blds']
    skip={'小叶镇','雪口驿','贝壳岛'};only=sys.argv[3].split(',') if len(sys.argv)>3 else None
    if only:GL={k:v for k,v in GL.items() if k in only}
    import time;t=time.time();st,out=gates(W,GL,skip);print(st,time.time()-t);d['gates']=out;pickle.dump(d,open(sys.argv[2],'wb'))
    print(collections.Counter((v[0],v[1]) for v in out.values()).most_common(80))
