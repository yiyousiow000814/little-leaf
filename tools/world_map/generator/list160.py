# the ground before the small stations: a ring to set people down and turn, one straight way to the door, the way out apart, nothing across them
import math,json,shapely,numpy as np
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,nearest_points,substring
from shapely.affinity import translate
from shapely.strtree import STRtree
def ps(g,t='Polygon'): return [q for q in getattr(g,'geoms',[g]) if q.geom_type==t and not q.is_empty]
def ls(g): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>.3]
def uu(L):
    L=[g for g in L if not g.is_empty]
    if not L: return Polygon()
    try: return unary_union(L)
    except Exception: return shapely.union_all([g.buffer(0) for g in L],grid_size=.01)
NAMES='半山驿站 落羽站 东岔口站 风沙站 西湾站 盐田站 渡口站 风草站 海门站 桥头站 湖尾站 北角站 青榄站 鹭湾站 南灯站 雪笠站 茶山站 雾泉站 千层湾站 灯河港站 白鹤城站 鹿鸣原站 铜栗车站 海边车站'.split()
FLIP={'渡口站'};CARS=('street','lane','rural','main','avenue','trunk','drive','highway','old','setts');ISLE={'盐田站':[('saltheap',0,0,.8)],'海门站':[('anchor',0,0,1)],'北角站':[('lighthouse_s',0,0,1)]}
Z=[];LOG=[]
def subtract(L,z,mn=1.5):
    o=[]
    for g in L:
        if not g.intersects(z): o.append(g);continue
        o+=[p for p in ps(g.difference(z)) if p.area>mn]
    L[:]=o
def cutl(L,z):
    o=[]
    for g in L:
        if g.intersects(z): o+=[q for q in ls(g.difference(z)) if q.length>.8]
        else: o.append(g)
    L[:]=o
SMALLP={'round','bench','bin','ticketm','mapboard','table','umbrella','barrel','barrow','blooms','trolley','cart','telescope','sled','snowheap','fishbox','basket','pot','lantern','reeds','taps','logs','windsock','rowboat','pottedtree','flowerbed','saltheap','deer','trough','skirack','ricerack','bikerack','birch','pine','jpine','redmaple','palm','sakura','olive','surfrack','board','steam','clockpole','anchor','bikeshed','lamp','umbrella2'}
BIGR={'saltheap':3,'logs':3,'bikeshed':3.4,'round':1.4,'pine':1.2,'jpine':1.2,'palm':1,'redmaple':1.2,'sakura':1.6,'birch':1.2,'rowboat':2.4,'skirack':1.6,'steam':1.5}
for n in NAMES:
    b=next((b for b in BL if b['k']=='station' and b.get('n')==n),None);print(n,round(time.time()-t0),end=' ',flush=True)
    if not b: print('no',n);continue
    c=b['parts'][0];hw,hd=c[2]/2,c[3]/2
    pz=[a for a in AR if a['k'] in('plaza','court','court_d','plaza_d','gravelc','deck','snowlot','sandlot','sandp','shingle','flagst','slab','lawn','yard') and a['g'].distance(b['g'])<9 and 200<a['g'].area<9000]
    a=c[4]
    loc=lambda x,y:((x-c[0])*math.cos(a)+(y-c[1])*math.sin(a),-(x-c[0])*math.sin(a)+(y-c[1])*math.cos(a))
    rq=min((r['l'] for r in W['rails'] if not r.get('gone')),key=lambda l:l.distance(b['g']));q=rq.interpolate(rq.project(Point(c[0],c[1])))
    if loc(q.x,q.y)[1]>0: a+=math.pi
    F=lambda u,v:(c[0]+u*math.cos(a)-v*math.sin(a),c[1]+u*math.sin(a)+v*math.cos(a))
    B=lambda u0,v0,u1,v1:Polygon([F(u0,v0),F(u1,v0),F(u1,v1),F(u0,v1)])
    pz=[z for z in pz if loc(*z['g'].centroid.coords[0])[1]>hd-1]
    if not pz: print('no forecourt',n);continue
    A=max(pz,key=lambda z:z['g'].area);g0=max(ps(A['g'].buffer(0)),key=lambda u:u.area);zone=g0.buffer(45)
    L=[loc(*p) for p in g0.exterior.coords];u0,u1,v0,v1=min(p[0] for p in L),max(p[0] for p in L),min(p[1] for p in L),max(p[1] for p in L)
    bl=[x for x in BL if x['g'].distance(g0)<30];can=next((x for x in bl if x['k']=='canopy' and x.get('use','') and '进站口' in str(x.get('use'))),None)
    dv=hd+(1.5 if len(b['parts'])>1 else 0);door=(0,max(dv,loc(*can['g'].centroid.coords[0])[1]+1.2 if can else dv))
    wc=next((x for x in bl if x['k']=='public' and '厕所' in str(x.get('use'))),None)
    nearRD=[r for r in RD if r['l'].distance(g0)<70]
    hard=[g for m in S['m'] for g in S['m'][m] if g.distance(g0)<30]
    # does a road for cars end here?
    ends=[]
    for r in RD:
        if r.get('gone') or r['c'] in('path','trail','steps','ped','alley','track','ghost') or r['l'].length<12 or r['l'].distance(g0)>9: continue
        for e in(0,-1):
            p=Point(r['l'].coords[e]);k=sum(1 for q_ in nearRD if not q_.get('gone') and q_ is not r and not(q_['c']=='lane' and q_['l'].length<110 and not q_.get('n')) and q_['l'].length>12 and q_['c'] not in('path','trail','steps','ped','alley','track') and q_['l'].distance(p)<2.5)
            if p.distance(g0)<9 : ends.append((k,p.distance(g0),r,e))
    ends.sort(key=lambda q:(q[0]>0,q[1]));loop=None
    ob=uu([x['g'].buffer(1) for x in bl if x is not wc]+[r['l'].buffer(3.4) for r in W['rails'] if not r.get('gone') and r['l'].distance(g0)<40]+[a_['g'] for a_ in AR if a_['k'] in('water','lake','pond','paddy','paddyw','paddyg','platform','garden','jgarden','court','parking','asphalt','terrace','veg','yard') and a_ is not A and a_['g'].distance(g0)<30]+[l['l'].buffer(1) for l in LN if l['k'] in('brook','canal','ditch','whitewall','fence','lowwall') and l['l'].distance(g0)<25])
    if ends and ends[0][0]==0 and n!='灯河港站':
        _,_,r,e=ends[0];l=r['l'] if e==-1 else LineString(r['l'].coords[::-1]);oth=uu([q_['l'].buffer(q_['w']/2+1.5) for q_ in nearRD if not q_.get('gone') and q_ is not r and q_['l'].length>12 and q_['c'] in CARS and not(q_['c']=='lane' and q_['l'].length<110 and not q_.get('n')) and q_['l'].distance(g0)<40]);best=None
        cc=list(l.coords)
        while len(cc)>3 and (lambda x,y,z:(y[0]-x[0])*(z[0]-y[0])+(y[1]-x[1])*(z[1]-y[1]))(*cc[-3:])<0: cc.pop()
        l=LineString(cc)
        for R,dn in((8.2,None),(7.4,None),(6.8,None),(6.8,-4),(6.2,-4.4)):
            for s in np.arange(-6,30,1.0):
                P=l.interpolate(max(0,l.length-max(0,s)));Q=l.interpolate(max(0,l.length-max(0,s)-2));h=math.atan2(P.y-Q.y,P.x-Q.x)
                if s<0: P=Point(P.x-math.cos(h)*s,P.y-math.sin(h)*s)
                for t in range(-11,12):
                    C=(P.x-math.sin(h)*t,P.y+math.cos(h)*t);D=Point(C).buffer(R+1.9);da=Point(C).distance(g0) if not g0.contains(Point(C)) else -Point(C).distance(g0.exterior);vh=loc(*C)[1]-hd
                    if (da<R-1.4 if dn is None else da<dn or vh<R+(4.6 if abs(loc(*C)[0])<8 else 3)) or da>R+3.5 or D.intersects(ob) or D.intersects(oth): continue
                    # what is left between ring and door must be wide enough
                    w_=abs(t)*.7+abs(da-R)*2+abs(s)*.15+(0 if R>8 else 3 if R>7 else 6)+abs(loc(*C)[0])*.08
                    if best is None or w_<best[0]: best=(w_,C,R,r,l,h)
            if best: break
        loop=best
    done=[];uz=[]
    if loop:
        _,C,R,r,l,h=loop;cp=Point(C);w=r['w'];disc=cp.buffer(R,quad_segs=24);far=l.length-(l.project(cp)-R-6) if l.project(cp)-R-6>0 else l.length
        keep=substring(l,0,max(0,l.project(cp)-R*.55));lost=substring(l,max(0,l.project(cp)-R-7),l.length);Q=uu([disc.buffer(3.4),lost.buffer(w/2+3.2)])
        if lost.length: Q=uu([Q,LineString([l.coords[-1],C]).buffer(w/2+1)])
        Q=Q.difference(uu([q_['l'].buffer(q_['w']/2+2.6) for q_ in nearRD if not q_.get('gone') and q_ is not r and q_['c'] in CARS and q_['l'].length>12 and not(q_['c']=='lane' and q_['l'].length<110 and not q_.get('n')) and q_['l'].distance(cp)>R+4]));Q=max(ps(Q),key=lambda u:u.area)
        mat=min(S['m'],key=lambda m:min((g.distance(Point(l.interpolate(l.length-12))) for g in S['m'][m]),default=99))
        road=uu([keep.buffer(w/2,cap_style=2),LineString([keep.interpolate(max(0,keep.length-5)),C]).buffer(w/2,cap_style=2)]);N=uu([road.intersection(disc.buffer(24)),disc]);N=N.buffer(5,quad_segs=12).buffer(-5,quad_segs=12);oldc=uu([g for m in S['m'] for g in S['m'][m] if g.distance(cp)<60])
        N=N.intersection(Q);N=max(ps(N),key=lambda u:u.area);isl=cp.buffer(max(1.1,R-5.3),quad_segs=20);oth2=uu([q_['l'].buffer(q_['w']/2) for q_ in nearRD if not q_.get('gone') and q_ is not r and q_['c'] not in('path','trail','steps','ped','alley','track') and q_['l'].length>5 and q_['l'].distance(cp)<30]);rest=Polygon() if n=='盐田站' else oldc.intersection(Q).intersection(oth2.buffer(1.2))
        N2=uu([N,rest]).buffer(2.5).buffer(-2.5).difference(isl);N2=N2.intersection(uu([Q,rest]))
        hadw=any(g.distance(l.interpolate(max(0,l.length-22)))<w/2+3 for g in S['w'])
        ring=(uu([N,rest]).buffer(2.2).intersection(Q.buffer(-.2))).difference(uu([N2,isl.buffer(.1)]))
        for m in S['m']: subtract(S['m'][m],Q)
        subtract(S['w'],Q);subtract(S['f'],Q)
        for p in ps(uu([N2]+[g for g in S['m'][mat] if g.distance(Q)<.3]).buffer(.06).buffer(-.05)): done.append(p)
        S['m'][mat][:]=[g for g in S['m'][mat] if g.distance(Q)>=.3]+done
        hw_=uu([g for m in S['m'] for g in S['m'][m] if g.distance(Q)<20]);ring=ring.difference(hw_)
        for z in ps(uu([ring]+[g for g in S['w'] if g.distance(Q)<.35]).buffer(.2).buffer(-.2).difference(hw_)):
            if z.area>3: uz.append(z)
        S['w'][:]=[g for g in S['w'] if g.distance(Q)>=.35]+uz
        for k in('ed','mo','bo'): cutl(S[k],Q)
        if hadw or True:
            k_=[]
            for t,x in S['mk']:
                if x.intersects(Q): k_+=[(t,y) for y in ls(x.difference(Q)) if y.length>2]
                else: k_.append((t,x))
            S['mk'][:]=k_
        AR.append(dict(k='pkisle',g=isl.buffer(-.05),pri=1.9))
        PT[:]=[p for p in PT if not(abs(p[1]-C[0])<40 and abs(p[2]-C[1])<40 and Q.contains(Point(p[1:3])) and not p[0].startswith('sp_'))]
        x_=ISLE.get(n);PT.append((('round' if A['k'] not in('snowlot','sandlot') else 'pine' if A['k']=='snowlot' else 'palm'),round(C[0],2),round(C[1],2),0,.62))
        for i in range(6): t=i*math.pi/3;PT.append(('blooms',round(C[0]+math.cos(t)*max(.8,R-6.4),2),round(C[1]+math.sin(t)*max(.8,R-6.4),2),round(t+1.57,2),.55))
        for t in(h+.9,h-.9): 
            q=(C[0]+math.cos(t)*(R+1.6),C[1]+math.sin(t)*(R+1.6))
            if ring.buffer(.3).contains(Point(q)): PT.append(('lamp',round(q[0],2),round(q[1],2),0,1))
        LN[:]=[x for x in LN if not(x['k'] in('swale','hedge') and x['l'].distance(cp)<R+3)] if False else LN
        for x in LN:
            if x['k']=='swale' and x['l'].distance(cp)<R+4:
                d=ls(x['l'].difference(Q.buffer(.8)))
                if d: x['l']=max(d,key=lambda y:y.length)
        OUT=uu([N2,isl])
    else: OUT=Polygon();Q=Polygon()
    # the forecourt keeps its shape; it closes up to the pavement of the ring
    pave=uu([x for x in S['w']+[g for m in S['m'] for g in S['m'][m]] if x.distance(g0)<20])
    g=g0
    if loop: g=max(ps(uu([g0,disc.buffer(2.4).intersection(LineString([C,F(0,(v0+v1)/2)]).buffer(R*.9))]).buffer(3).buffer(-3).difference(uu([OUT]))),key=lambda u:u.area)
    solid=[x['g'] for x in bl if x not in(wc,can) and x['k']!='station'];inA=g.difference(uu([OUT.buffer(2.2)]))
    # where one arrives
    I=None
    if loop:
        core=g0.difference(OUT.buffer(2.4)).buffer(-2);core=max(ps(core),key=lambda u:u.area);D,I=nearest_points(OUT,core)
    else:
        W_=uu([x.intersection(zone.buffer(5)) for x in S['w']+S['f'] if x.distance(g)<1.3]);D=None
        if not W_.is_empty:
            tc=W_.intersection(g.buffer(1.4).difference(g.buffer(-1.2)));D=nearest_points(Point(F(0,v1)),tc)[1] if not tc.is_empty else None
    vm=min(max(door[1]+3.2,(v0+v1)/2),v1-2.2)
    gate=next((p for p in PT if p[0]=='gates' and Point(p[1:3]).distance(b['g'])<9),None)
    uo=None
    if gate: uo=loc(*gate[1:3])[0]
    if gate and n in FLIP:
        gv=loc(*gate[1:3])[1];PT.remove(gate);uo=-uo;x=F(uo,gv);gate=('gates',round(x[0],2),round(x[1],2),*gate[3:]);PT.append(gate)
        for l_ in W['labels']:
            if l_['t']=='出站' and Point(l_['x'],l_['y']).distance(b['g'])<9: l_['x'],l_['y']=F(uo,v0+1.6)
        PT[:]=[(p[0],*[round(z,2) for z in F(-loc(*p[1:3])[0],loc(*p[1:3])[1])],*p[3:]) if p[0] in('ticketm','bin','mapboard') and Point(p[1:3]).distance(b['g'])<8 else p for p in PT]
        for l_ in W['labels']:
            if l_['t']=='买票' and Point(l_['x'],l_['y']).distance(b['g'])<9: q=loc(l_['x'],l_['y']);l_['x'],l_['y']=F(-q[0],q[1])
    main=[]
    if D is not None:
        pt_=[loc(D.x,D.y)] if I is None else [loc(I.x,I.y),loc(D.x,D.y)];so_=uu([x.buffer(.5) for x in solid]);bst=None
        du,dv_=pt_[0]
        def tidy_(m): return [p for i,p in enumerate(m) if not i or math.dist(p,m[i-1])>.6 or i==len(m)-1]
        for vv in [dv_]+list(np.arange(door[1]+2.6,v1-1.7,.5)):
            if vv<door[1]+2: continue
            m_=[(0,door[1]),(0,vv),(du,vv)]+pt_ if abs(du)>1.6 else [(0,door[1])]+pt_
            m_=tidy_(m_);l_=LineString([F(*p) for p in m_]);z_=l_.buffer(1.7,cap_style=2)
            w_=l_.length+len(m_)*3+z_.intersection(so_).area*8+z_.difference(g0).area*.6+abs(vv-vm)*.4+(4 if vv<door[1]+2.6 else 0)
            if bst is None or w_<bst[0]: bst=(w_,m_,vv)
        for vv in (door[1]+1.6,door[1]+2.4,door[1]+3.4):        # straight to it, a little aslant
            m_=[(0,door[1]),(0,vv),loc(D.x,D.y)];l_=LineString([F(*p) for p in m_]);z_=l_.buffer(1.7,cap_style=2)
            if m_[2][1]<vv+1 and abs(m_[2][0])<30 and m_[2][1]<vv-1: continue
            w_=l_.length+6+z_.intersection(so_).area*8+max(0,z_.difference(uu([g0,OUT])).area-4)*1.2
            if w_<bst[0]: bst=(w_,m_,vv)
        if bst: main=bst[1]
    mainl=LineString([F(*p) for p in main]) if len(main)>1 else None
    exl=None
    if uo is not None:
        gv=loc(*gate[1:3])[1];tgt=(0,vm if len(main)<3 or abs(main[1][0])>.5 else main[1][1]);p_=[(uo,min(gv-2,v0)),(uo,tgt[1]),tgt];exl=LineString([F(*p) for p in p_])
    st=uu([x.buffer(1.7,cap_style=2,join_style=1) for x in(mainl,exl) if x is not None]);ex0=B(uo-1.7,min(loc(*gate[1:3])[1]-3,v0)-3,uo+1.7,v0+1) if uo is not None else Polygon()
    pf=uu([z['g'] for z in AR if z['k']=='platform' and z['g'].distance(b['g'])<12]);ex0=ex0.difference(uu([pf,b['g']]));ex0=max(ps(ex0),key=lambda u:u.area) if ps(ex0) else ex0
    st=uu([st.difference(uu([b['g']]+[OUT]+solid)),ex0]).buffer(.9).buffer(-.9)
    # take the old ways out of the forecourt
    old=uu([g0.buffer(.4),g,ex0.buffer(1.2)]+([wc['g'].buffer(2.2)] if wc else []));nw=[]
    for z in list(AR):
        if z['k'] in('pkwalk','tact') and z['g'].intersects(old) and z is not A:
            if z['k']=='tact': AR.remove(z);continue
            q=[p for p in ps(z['g'].difference(old)) if p.area>9];AR.remove(z);nw+=[dict(z,g=p) for p in q]
        elif z['k']=='pkisle' and z['pri']==1.95 and z['g'].intersects(uu([st.buffer(.9),OUT.buffer(2.3)])) and z['g'].distance(g)<1:
            q=[p for p in ps(z['g'].difference(uu([st.buffer(.9),OUT.buffer(2.3)])).buffer(-.7).buffer(.7)) if p.area>5];AR.remove(z);nw+=[dict(z,g=p) for p in q]
    AR.extend(nw);kill=uu([g.buffer(.1),B(-hw-2,-hd,hw+2,v0+1) if n in('落羽站',) else Polygon()])
    subtract(S['f'],kill,4)
    ow=uu([x for x in S['w']+[g_ for m in S['m'] for g_ in S['m'][m]] if x.distance(g)<90]+[z['g'] for z in AR if z['k'] in('parking','asphalt','court','yard','pkwalk','platform','plaza') and z is not A and z['g'].distance(g)<90])
    S['f'][:]=[x for x in S['f'] if not(x.distance(g)<1 and x.area<330 and x.distance(ow)>1 and not any(y is not x and y.distance(x)<1 for y in S['f'] if y.distance(g)<60))]
    for r in RD:
        if r.get('gone') or r['c'] not in('path','trail','steps','track','ped','alley') or not r['l'].intersects(kill): continue
        d=ls(r['l'].difference(kill))
        if r.get('br'):
            nb=[];nt=[]
            for i,x in enumerate(r['br']):
                for y in ls(x.difference(kill.buffer(.5))):
                    if y.length>3: nb.append(y);nt.append((r.get('bt') or [0]*99)[i] if i<len(r.get('bt') or []) else 0)
            r['br']=nb
            if 'bt' in r: r['bt']=nt
        if d: r['l']=max(d,key=lambda y:y.length)
        else: r['l']=LineString([(1,1),(2,1)]);r['gone']=1
    if mainl is not None: g=max(ps(uu([g,mainl.buffer(2.6).difference(uu([OUT,b['g'],pave]+solid))]).buffer(1.5).buffer(-1.5).difference(OUT)),key=lambda u:u.area)
    A['g']=g
    for p in ps(st):
        if p.area>3: AR.append(dict(k='pkwalk',g=p.intersection(uu([g,ex0])).buffer(0) if p.intersection(uu([g,ex0])).geom_type=='Polygon' else p,pri=max(2.3,A.get('pri',1.7)+.2)))
    if mainl is not None: tl=mainl.intersection(g.buffer(-.4)) if loop else mainl;[AR.append(dict(k='tact',g=q,pri=max(2.35,A.get('pri',1.7)+.3))) for q in ps(uu([y.buffer(.3,cap_style=2,join_style=2) for y in ls(tl)]))]
    # the washroom: beside, on the ground of the forecourt, off every way
    free=g.difference(uu([st.buffer(1),OUT.buffer(3)]+[x.buffer(1) for x in solid]+[z['g'].buffer(.3) for z in AR if z['k']=='pkisle' and z['g'].distance(g)<1]))
    if wc:
        wa=wc['parts'][0];cu,cv=loc(wa[0],wa[1]);W0=[abs(math.cos(wa[4]-a))>.7,wa[2],wa[3]];dx,dy=(wa[2],wa[3]) if W0[0] else (wa[3],wa[2]);best=None
        for ff,pen in((free,0),(uu([free,g.buffer(3.4,join_style=2).difference(uu([g0.buffer(0),OUT.buffer(3),st.buffer(1),ob]))]).buffer(.05),6)):
            for uu_ in np.arange(u0-4,u1+4,.7):
                for vv in np.arange(v0,v1+2,.7):
                    z=B(uu_-dx/2-.5,vv-dy/2-.5,uu_+dx/2+.5,vv+dy/2+.5)
                    if not ff.contains(z): continue
                    s=pen-abs(uu_)*.35+min(abs(vv-dy/2-v0),abs(v1-vv-dy/2))*.5+(3 if uo is not None and uu_*uo>0 else 0)+math.hypot(uu_-cu,vv-cv)*.03+(12 if abs(uu_)<hw+1.5 and vv<v0+7 else 0)
                    if best is None or s<best[0]: best=(s,uu_,vv)
            if best: break
        if best:
            x,y=F(best[1],best[2]);tx,ty=x-wa[0],y-wa[1]
            if math.hypot(tx,ty)>.4:
                wc['parts']=[(p[0]+tx,p[1]+ty,*p[2:]) for p in wc['parts']];wc['g']=translate(wc['g'],tx,ty)
                for k in('door',):
                    if wc.get(k): d_=wc[k];wc[k]=(d_[0]+tx,d_[1]+ty,*d_[2:])
                z=B(best[1]-dx/2-.6,best[2]-dy/2-.6,best[1]+dx/2+.6,best[2]+dy/2+.6)
                if not g.contains(z): A['g']=g=max(ps(uu([g,z.buffer(1,join_style=2)]).buffer(1.5).buffer(-1.5).difference(uu([OUT]))),key=lambda u:u.area)
            sgn=1 if best[2]<(v0+v1)/2 else -1
            for l_ in W['labels']:
                if l_['t']=='厕所' and Point(l_['x'],l_['y']).distance(Point(wa[0],wa[1]))<9: q=F(best[1],best[2]+sgn*(dy/2+1.1));l_['x'],l_['y']=q[0],q[1]
            solid.append(wc['g'])
        else: LOG.append((n,'washroom stays'));solid.append(wc['g'])
    # the bicycle shed on the edge of the forecourt; other things off the ways
    occ=[x.buffer(.9) for x in solid]+[st.buffer(.7),OUT.buffer(2.4)];isg=[z['g'] for z in AR if z['k']=='pkisle' and z['g'].distance(g)<1]
    P_=[i for i,p in enumerate(PT) if p[0] in SMALLP and (Point(p[1:3]).distance(g)<1 or p[0]=='bikeshed' and Point(p[1:3]).distance(g)<26)];P_.sort(key=lambda i:-BIGR.get(PT[i][0],.8));kill_=set()
    for i in P_:
        p=PT[i];q=Point(p[1:3]);rr=BIGR.get(p[0],.75)*(p[4] if len(p)>4 and p[0] in('round','palm') else 1);oc=uu(occ);d_=q.buffer(rr);inis=any(z.buffer(.3).contains(q) for z in isg)
        if p[0] in('ticketm',): occ.append(d_);continue
        if p[0]!='bikeshed' and not d_.intersects(oc) and (g.contains(q)): occ.append(d_);continue
        if inis: continue
        cu,cv=loc(*p[1:3]);best=None
        for uu_ in np.arange(u0+rr,u1-rr,.6):
            for vv in np.arange(v0+rr*.5,v1-rr*.4,.6):
                z=B(uu_-3.4,vv-1.6,uu_+3.4,vv+1.6) if p[0]=='bikeshed' else Point(F(uu_,vv)).buffer(rr)
                if p[0]=='bikeshed' and abs(uu_)<hw+4 and vv<v0+7: continue
                if not g.buffer(.2).contains(z) or z.intersects(oc) or any(z.intersects(k) for k in isg): continue
                s=math.hypot(uu_-cu,vv-cv)+(3*min(v1-vv,vv-v0) if p[0]=='bikeshed' else 0)
                if best is None or s<best[0]: best=(s,uu_,vv)
        if best:
            x,y=F(best[1],best[2]);PT[i]=(p[0],round(x,2),round(y,2),round(a+(math.pi if best[2]>(v0+v1)/2 else 0),3) if p[0]=='bikeshed' else p[3],*p[4:]);occ.append(B(best[1]-3.6,best[2]-1.8,best[1]+3.6,best[2]+1.8) if p[0]=='bikeshed' else Point(x,y).buffer(rr))
        elif p[0]!='bikeshed': kill_.add(i)
    PT[:]=[p for i,p in enumerate(PT) if i not in kill_]
    hit=[x['k'] for x in bl if x['k']!='station' and x is not can and st.intersection(x['g']).area>.3]
    LOG.append((n,'ring' if loop else 'no ring (%d ends)'%len(ends),[round(p,1) for p in (loop[1] if loop else (0,0))],'way over '+str(hit) if hit else ''))
    Z.append([round(F(0,8)[0]),round(F(0,8)[1]),8])
for x in LOG:
    if x[1]=='ring':
        z=Point(x[2]).buffer(30)
        for L_ in [S['w'],S['f']]+list(S['m'].values()): L_[:]=[g for g in L_ if g.area>16 or not g.intersects(z)]
# 盐田站: the lane to the car park runs in one even curve
_l=min((r for r in RD if r['c']=='lane' and not r.get('gone') and r['l'].length<90 and r['l'].distance(Point(8902,10022))<3),key=lambda r:r['l'].length,default=None)
if _l is not None:
    o=_l['l'];oldg=o.buffer(_l['w']/2+1.2);c_=list(o.coords)
    if o.length>50:
        _c=next((x for x in LOG if x[0]=='盐田站'),None);C=_c[2] if _c and _c[1]=='ring' else c_[0]
        def bez(p,q,r,s,n=30): return [tuple((1-t)**3*p[i]+3*t*(1-t)**2*q[i]+3*t*t*(1-t)*r[i]+t**3*s[i] for i in(0,1)) for t in[j/n for j in range(n+1)]]
        P3=c_[-1] if Point(c_[-1]).distance(Point(8902,10027))<5 else c_[0];nl=LineString(bez(C,(C[0]-17,C[1]-3),(P3[0]-2,P3[1]-30),P3));keepz=Point(C).buffer(9.5)
        for m in S['m']:
            t_=[g for g in S['m'][m] if g.intersects(oldg)]
            if t_: print('mat',m,[round(g.area) for g in t_])
        m_=max(S['m'],key=lambda m:sum(g.intersection(oldg).area for g in S['m'][m]))
        for k in('w','f'): subtract(S[k],oldg.buffer(1.5).difference(keepz))
        for k in('ed','mo','bo'): cutl(S[k],oldg.buffer(1).difference(keepz))
        subtract(S['m'][m_],oldg.difference(keepz));new=nl.buffer(_l['w']/2,cap_style=2).difference(uu([g for m in S['m'] for g in S['m'][m] if g.distance(nl)<8]+[A_['g'] for A_ in AR if A_['k'] in('gravelc',) and A_['g'].distance(nl)<6]))
        subtract(S['w'],new,1);S['m'][m_].append(max(ps(new),key=lambda u:u.area));_l['l']=nl
        PT[:]=[p for p in PT if not(new.contains(Point(p[1:3])) and p[0]!='giveway' and Point(C).distance(Point(p[1:3]))>10)]
json.dump(Z,open('/tmp/x/z160.json','w'))
for x in LOG: print(x)

for n in('北角站','雪笠站'):
    b=next(b for b in BL if b['k']=='station' and b.get('n')==n);print(n,[(a['k'],round(a['g'].area)) for a in AR if a['g'].distance(b['g'])<9][:9])

_z=Point(8927,9991).buffer(32)
for L_ in [S['w'],S['f']]+list(S['m'].values()): L_[:]=[g for g in L_ if g.area>16 or not g.intersects(_z)]
print([(a['k'],a.get('pri')) for a in AR if a['k']=='deck' and a['g'].distance(Point(16969,7722))<25])
