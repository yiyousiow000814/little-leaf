# level crossings: boards that follow the road, slanted where it runs slanted; each driver has one boom on his own (left) half, before the boards, and a stop line; walkers' crossings have boards only
import shapely, math
_RL=[q for q in W['rails'] if not q.get('gone')];_rt=STRtree([q['l'] for q in _RL]);_R=[r for r in RD if not r.get('gone') and r['c']!='ghost'];_Rt=STRtree([r['l'] for r in _R]);_SF=[g for v in S['m'].values() for g in v]+S['w']+S['f'];_St=STRtree(_SF)
LN[:]=[l for l in LN if l['k']!='xbd'];_old=[t for t in PT if t[0]=='xing'];done=set();nb=ns=0;pl=[];SM={'trail','path','track','alley'};gone=[];_BLt=STRtree([b['g'] for b in BL])

def _wa():
    o=[]
    for k in('rivers','brooks','water'):
        for g in W.get(k) or []:
            g=g.get('g') or g.get('l') if isinstance(g,dict) else g[0] if isinstance(g,(tuple,list)) else g
            if hasattr(g,'geom_type'): o.append(g if g.geom_type!='LineString' else g.buffer(2.5))
    return o
_WA=_wa();print('waters',len(_WA),[ (k,len(W[k])) for k in W if k in('rivers','brooks','water')])
def _reroute():                                                            # a path that meets the track at a sharp angle swings round and crosses nearly square
    n=0;ks=[i for i,r in enumerate(RD) if not r.get('gone') and r['c'] in SM];rt=STRtree([RD[i]['l'] for i in ks]);ob=[b['g'] for b in BL];obt=STRtree(ob)
    pts=STRtree([Point(t[1:3]) for t in PT])
    for t in _old:
        p=Point(t[1:3]);c=[ks[int(i)] for i in rt.query(p.buffer(3),predicate='intersects')]
        if not c: continue
        i=min(c,key=lambda i:RD[i]['l'].distance(p));r=RD[i];l=r['l'];qs=[int(j) for j in _rt.query(p.buffer(3),predicate='intersects')]
        if not qs: continue
        q=_RL[min(qs,key=lambda j:_RL[j]['l'].distance(p))];x=q['l'].intersection(l);x=min(getattr(x,'geoms',[x]),key=lambda v:v.distance(p),default=None)
        if x is None or x.geom_type!='Point': continue
        s=l.project(x);u=q['l'].project(x)
        def dr(g,s,e=2): a=g.interpolate(max(0,s-e));b=g.interpolate(min(g.length,s+e));d=math.dist(a.coords[0],b.coords[0]) or 1;return ((b.x-a.x)/d,(b.y-a.y)/d)
        a=dr(l,s);b=dr(q['l'],u);co=a[0]*b[0]+a[1]*b[1];an=math.degrees(math.acos(min(1,abs(co))))
        if an>=38: continue
        sg=1 if co>0 else -1;b=(b[0]*sg,b[1]*sg);nn=(-b[1],b[0]);
        if nn[0]*a[0]+nn[1]*a[1]<0: nn=(-nn[0],-nn[1])
        th=math.radians(72);h=(b[0]*math.cos(th)+nn[0]*math.sin(th),b[1]*math.cos(th)+nn[1]*math.sin(th));_wb=_WA+[v for v in r.get('br') or [] if hasattr(v,'distance')];Ra=Rb=26
        while Ra>12 and any(shapely.ops.substring(l,max(0,s-Ra-3),s).distance(z)<2 for z in _wb): Ra-=1
        while Rb>12 and any(shapely.ops.substring(l,s,min(l.length,s+Rb+3)).distance(z)<2 for z in _wb): Rb-=1
        if s<Ra+2 or s>l.length-Rb-2: print('path too short to swing',r['c'],round(x.x),round(x.y),round(an));continue
        A=l.interpolate(s-Ra);B=l.interpolate(s+Rb);da=dr(l,s-Ra);db=dr(l,s+Rb)
        def bez(P0,d0,P1,d1,k=9): 
            c0=(P0[0]+d0[0]*k,P0[1]+d0[1]*k);c1=(P1[0]-d1[0]*k,P1[1]-d1[1]*k);return [tuple((1-v)**3*P0[m]+3*(1-v)**2*v*c0[m]+3*(1-v)*v*v*c1[m]+v**3*P1[m] for m in(0,1)) for v in [j/12 for j in range(13)]]
        X0=(x.x-h[0]*3.6,x.y-h[1]*3.6);X1=(x.x+h[0]*3.6,x.y+h[1]*3.6);mid=bez(A.coords[0],da,X0,h,9*Ra/26)+bez(X1,h,B.coords[0],db,9*Rb/26);nl=LineString(mid);w=r['w']
        bad=[k for k in obt.query(nl.buffer(w/2+1),predicate='intersects')];nr=sum(nl.intersects(z['l']) for z in _RL if z['l'].distance(x)<30)
        near=[PT[int(k)] for k in pts.query(nl.buffer(w/2+.5),predicate='intersects')]
        print('swing',r['c'],r.get('n'),round(x.x),round(x.y),round(an),'houses',len(bad),'rails',nr,'things',[v[0] for v in near])
        if bad or nr>1: continue
        old=shapely.ops.substring(l,s-Ra,s+Rb).buffer(w/2+.25,cap_style=2);_a=sum(g.intersection(old).area for g in S['f'] if g.intersects(old));bare=_a<20;w=_a/(Ra+Rb) if not bare else w;w=min(w,r['w']);new=nl.buffer(w/2,cap_style=2);print('  surface',round(_a),'w',round(w,2),'R',Ra,Rb);sf=[k for k,g in enumerate(S['f']) if g.intersects(old)]
        L0=list(shapely.ops.substring(l,0,s-Ra).coords);L1=list(shapely.ops.substring(l,s+Rb,l.length).coords);r['l']=LineString([v[:2] for v in L0]+mid[1:-1]+[v[:2] for v in L1])
        out=[]
        if bare: sf=[]
        for k,g in enumerate(S['f']):
            if k in sf:
                g=g.difference(old)
                out+=[v for v in getattr(g,'geoms',[g]) if v.geom_type=='Polygon' and v.area>.6]
            else: out.append(g)
        touch=[] if bare else [k for k,g in enumerate(out) if g.distance(new)<.3];u_=Polygon() if bare else unary_union([new.buffer(.02)]+[out[k] for k in touch]);S['f'][:]=[g for k,g in enumerate(out) if k not in set(touch)]+[v for v in getattr(u_,'geoms',[u_]) if v.geom_type=='Polygon' and not v.is_empty]
        rm={id(v) for v in near if v[0] not in('xing','barrier')};PT[:]=[v for v in PT if id(v) not in rm];pts=STRtree([Point(v[1:3]) for v in PT]);n+=1
    print('paths swung',n)
_reroute();_R=[r for r in RD if not r.get('gone') and r['c']!='ghost'];_Rt=STRtree([r['l'] for r in _R]);_SF=[g for v in S['m'].values() for g in v]+S['w']+S['f'];_St=STRtree(_SF)
for t in _old:
    p=Point(t[1:3]);c=[int(i) for i in _Rt.query(p.buffer(3),predicate='intersects')]
    if not c: print('no road',[round(v) for v in t[1:3]],[ (q['n'],round(q['l'].distance(p),1)) for q in _RL if q['l'].distance(p)<5]);continue
    i=min(c,key=lambda i:_R[i]['l'].distance(p)-.01*_R[i]['w']);r=_R[i];hw=r['w']/2;Q=[]
    for j in _rt.query(p.buffer(9),predicate='intersects'):
        q=_RL[int(j)]
        if any(z.distance(p)<4 for z in q.get('tn') or []): continue
        X=q['l'].intersection(r['l'])
        for x in getattr(X,'geoms',[X]):
            if x.geom_type=='Point' and x.distance(p)<9: Q.append((q,x))
    if not Q: print('no rail',r['c'],[round(v) for v in t[1:3]]);continue
    key=(i,round(Q[0][1].x/8),round(Q[0][1].y/8))
    ss=[r['l'].project(x) for q,x in Q];strip=shapely.ops.substring(r['l'],max(0,min(ss)-14),min(r['l'].length,max(ss)+14)).buffer(hw+(3.2 if r['c'] not in SM else .35),cap_style=2)
    Z=[]
    for q,x in Q:
        if any(x.distance(d)<.25 for d in done if d.geom_type=='Point'): continue
        sr=q['l'].project(x);seg=shapely.ops.substring(q['l'],max(0,sr-16),min(q['l'].length,sr+16));bed=seg.buffer(1.95,cap_style=2);z=bed.intersection(strip)
        if r['c'] not in SM:
            f=unary_union([_SF[int(k)] for k in _St.query(z.buffer(1),predicate='intersects')]).buffer(.4).buffer(-.35);z=z.intersection(f)
        z=[v for v in getattr(z,'geoms',[z]) if v.geom_type=='Polygon' and v.distance(x)<.5]
        if not z: print('no boards',r['c'],[round(v) for v in t[1:3]]);continue
        z=max(z,key=lambda v:v.area).convex_hull.intersection(bed)
        if z.geom_type!='Polygon' or z.area<6: continue
        z=z.simplify(.04);_u=[seg.project(Point(v[:2])) for v in z.exterior.coords];m=shapely.ops.substring(seg,max(0,min(_u)-.4),min(seg.length,max(_u)+.4));cp=[m.interpolate(v/4,normalized=True).coords[0] for v in range(5)]
        LN.append(dict(k='xbd',l=LineString(cp+[v[:2] for v in z.exterior.coords])));Z.append(z);done.add(x);nb+=1
    gone.append(t)
    if not Z or r['c'] in SM: 
        if Z: pl.append([round(p.x,1),round(p.y,1),12])
        continue
    pl.append([round(p.x,1),round(p.y,1),10]);U=unary_union([q['l'].intersection(p.buffer(40)) for q,x in Q])
    for sg in(1,-1):                                                       # drivers who go up the line of the road, then those who come down
        s0=(min(ss) if sg>0 else max(ss));L=r['l'].length;d=2.
        while d<16:
            s=s0-sg*d
            if not 1<s<L-1: break
            c=r['l'].interpolate(s);a=r['l'].interpolate(s-sg*.6);h=(c.x-a.x,c.y-a.y);n=math.hypot(*h) or 1;h=(h[0]/n,h[1]/n);lf=(h[1],-h[0]);one=hw<2.7;e0=(c.x+lf[0]*(hw+.5),c.y+lf[1]*(hw+.5));e1=(c.x-lf[0]*(hw if one else .1),c.y-lf[1]*(hw if one else .1))
            if LineString([e0,e1]).distance(U)>=2.9: break
            d+=.25
        else: continue
        if not 1<s<L-1: print('no room for a boom',r['c'],[round(v) for v in t[1:3]]);continue
        w_=math.dist(e0,e1);an=math.atan2(-lf[1],-lf[0]);PT.append(('boom',round(e0[0],2),round(e0[1],2),round(an%math.tau,3),round((w_-.1)/5.1,2)));ns+=1
        if not one and s-sg*1.4>1 and s-sg*1.4<L-1:
            c=r['l'].interpolate(s-sg*1.3);PT.append(('stopline',round(c.x+lf[0]*hw/2,2),round(c.y+lf[1]*hw/2,2),round(an%math.tau,3),round((hw-.5)/4,2)))
_XP=STRtree([Point(t[1:3]) for t in gone]);ids={id(t) for t in gone};n0=len(PT);PT[:]=[t for t in PT if id(t) not in ids and not(t[0]=='barrier' and len(_XP.query(Point(t[1:3]).buffer(9),predicate='intersects')))]
print('boards',nb,'booms',ns,'old things out',n0-len(PT),'left xing',sum(t[0]=='xing' for t in PT),'barrier',[tuple(round(v) for v in t[1:3]) for t in PT if t[0]=='barrier']);json.dump(pl,open('/tmp/bt/z246.json','w'))
