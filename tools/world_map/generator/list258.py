# booms that were missing at very slanting crossings, stop lines on tarred lanes, the lighthouse path to its door, two edges
import shapely
def _pp(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
def _cl(p): return next((k for k,v in S['m'].items() for g in v if g.distance(p)<.05),None)
_R=[r for r in RD if not r.get('gone') and r['c'] in('lane','rural','street','main','hw')];_rl=[q['l'] for q in W['rails'] if not q.get('gone')];Z=[];nb=ns=0
_xb=[l for l in LN if l['k']=='xbd'];_rt=STRtree([r['l'] for r in _R])
for l in _xb:
    P=Polygon(list(l['l'].coords)[5:]) if len(l['l'].coords)>8 else None;c0=Point(l['l'].coords[2])
    js=[int(j) for j in _rt.query(c0,predicate='dwithin',distance=4)]
    if not js: continue
    r=_R[min(js,key=lambda j:_R[j]['l'].distance(c0))];L=r['l'].length;s0=r['l'].project(c0);hw=r['w']/2;U=unary_union([g.intersection(c0.buffer(45)) for g in _rl if g.distance(c0)<40])
    for sg in(1,-1):
        have=[t for t in PT if t[0]=='boom' and abs(t[1]-c0.x)+abs(t[2]-c0.y)<45 and r['l'].distance(Point(t[1:3]))<hw+1.5 and 0<(s0-r['l'].project(Point(t[1:3])))*sg<26]
        d=2.;ok=False
        while d<27:
            s=s0-sg*d
            if not 1<s<L-1: break
            c=r['l'].interpolate(s);a=r['l'].interpolate(s-sg*.6);h=(c.x-a.x,c.y-a.y);n=math.hypot(*h) or 1;h=(h[0]/n,h[1]/n);lf=(h[1],-h[0]);one=hw<2.7;e0=(c.x+lf[0]*(hw+.5),c.y+lf[1]*(hw+.5));e1=(c.x-lf[0]*(hw if one else .1),c.y-lf[1]*(hw if one else .1))
            if LineString([e0,e1]).distance(U)>=2.6: ok=True;break
            d+=.25
        if not ok: 
            if not have: print('still no room',r.get('n'),round(c0.x),round(c0.y),sg)
            continue
        an=math.atan2(-lf[1],-lf[0])%math.tau
        if not have: PT.append(('boom',round(e0[0],2),round(e0[1],2),round(an,3),round((math.dist(e0,e1)-.1)/5.1,2)));nb+=1;Z.append([round(c.x,1),round(c.y,1),8]);print('boom added',round(c.x),round(c.y),d)
        if one and s-sg*1.4>1 and s-sg*1.4<L-1:
            c=r['l'].interpolate(s-sg*1.3)
            if _cl(c) in(3,4,5) and not any(t[0]=='stopline' and abs(t[1]-c.x)+abs(t[2]-c.y)<4 for t in PT): PT.append(('stopline',round(c.x,2),round(c.y,2),round(an,3),round((2*hw-.7)/4,2)));ns+=1;Z.append([round(c.x,1),round(c.y,1),8])
print('booms',nb,'stop lines',ns)
_c=Point(4262,11478).buffer(9);_mb=unary_union([g.boundary.intersection(_c) for v in S['m'].values() for g in v if g.intersects(_c)]).buffer(.2);o=[]
for g in S['ed']:
    if g.intersects(_c): d=g.difference(_c.difference(_mb));o+=[v for v in getattr(d,'geoms',[d]) if v.geom_type=='LineString' and v.length>.3]
    else: o.append(g)
print('hook',len(S['ed']),len(o),round(sum(g.length for g in S['ed'])-sum(g.length for g in o),2));S['ed'][:]=o;Z.append([4262,11478,14])
C=Point(25142,9932).buffer(18);D=C.buffer(14);wi=[i for i,g in enumerate(S['w']) if g.intersects(D)];M=unary_union([g.intersection(D).buffer(.03) for v in S['m'].values() for g in v if g.intersects(D)]);U=unary_union([M]+[S['w'][i].intersection(D).buffer(.03) for i in wi]);F=U.buffer(7,quad_segs=24).buffer(-8.6,quad_segs=24).buffer(1.6,quad_segs=24);H=unary_union([b['g'].buffer(.05) for b in BL if b['g'].intersects(D)]+[M]);ad=[q for q in _pp(F.difference(U).intersection(C).difference(H),.02) if q.area<14]
for q in ad: q=q.buffer(.04).difference(H);j=min(wi,key=lambda i:S['w'][i].distance(q));_q=sorted(_pp(unary_union([S['w'][j].buffer(.02),q.buffer(.02)]).buffer(-.02),.3),key=lambda g:-g.area);S['w'][j]=_q[0];S['w']+=_q[1:]
print('lane edge +',round(sum(q.area for q in ad),1));Z.append([25142,9932,10])
b=min(BL,key=lambda b:b['g'].distance(Point(6270.3,11679.8)));dr=b.get('door');print('lighthouse',b.get('n'),dr)
for r in RD:
    if not r.get('gone') and r['c']=='track' and math.dist(r['l'].coords[-1][:2],(6271.2,11680.6))<.3:
        r['l']=LineString([v[:2] for v in r['l'].coords]+[(dr[0],dr[1])]);S['f'].append(LineString(list(r['l'].coords)[-3:]).buffer(r['w']/2,cap_style=2));print('path to the door',round(r['l'].length,1));Z.append([6271,11681,14]);break
json.dump(Z,open('/tmp/bt/z258.json','w'))
