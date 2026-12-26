# every named building has a main door you can see, on the side people come from, and a way to it
import shapely, math, numpy as _np, collections as _co
Q_=[S['m'][k][i] for k in S['m'] for i in range(len(S['m'][k]))];W_=S['w']+S['f']+Q_;wT_=STRtree(W_);YK={'yard','court','court_d','asphalt','plaza','plaza_d','sandlot','snowlot','schoolyard','gravelc','deck','walk','pkwalk','quay','pier','slab','platform','terrace','parking'}
yT_=STRtree([a['g'] for a in AR if a['k'] in YK]);bT_=STRtree([b['g'] for b in BL]);nT_=STRtree([a['g'] for a in AR if a['k'][:2]=='dv' or a['k'] in('water','pond','canalw','moat','pool','vegbed','stall_a')]);hT_=STRtree([l['l'] for l in LN if l['k'] in('wall','whitewall','lowwall','fence','hedge')])
rT_=STRtree([r['l'] for r in W['rails'] if not r.get('tn')])
GR={'stain','ruts','tactile','drain','grate','arrow','dropk','dropw','gdoor'};oT_=STRtree([Point(t[1],t[2]) for t in PT if t[0] not in GR and t[0][:3]!='zeb'])
WAY=STRtree(S['w']+[r['l'] for r in RD if not r.get('gone') and r['c'] in('path','ped','alley','steps','lane')]);m_=_co.Counter();z2=[];cut_=[];none_=[]
def _kind(b):
    k=b['k']
    if k in('temple','chapel'): return 5,4.4
    if k in('ware','factory','shed','barn'): return 6,3.4
    if k in('tower','lighthouse','tree_house','hut','cabin','house','adobe','cloud','funaya','flats','greenhouse'): return 1,1.8
    return 4,3.4
PT_A=[t for t in PT if t[0][:6]=='awning'];aT_=STRtree([Point(t[1],t[2]) for t in PT_A]);swT=STRtree(S['w']);sd=set()
for p in W['pois']:
    J=bT_.query(Point(p['x'],p['y']),predicate='within')
    if not len(J): continue
    b=BL[int(J[0])]
    if id(b) in sd or b.get('door') or b['k'] in('canopy','station') or b['g'].geom_type!='Polygon' or b['g'].area<9: continue
    sd.add(id(b));t,w=_kind(b)
    if b['g'].area<45 and t!=1: t,w=1,1.8
    e=b['g'].exterior;rd=4*math.pi*b['g'].area/e.length**2>.93;g=b['g'] if b['g'].exterior.is_ccw else None;C=list(e.coords);best=None;cen=b['g'].centroid;S_=[]
    if rd:
        for i in range(48): q=e.interpolate(i/48,normalized=True);S_.append((q.x,q.y,math.atan2(q.y-cen.y,q.x-cen.x),0,9))
        t,w=1,1.8
    else:
        for (x0,y0),(x1,y1) in zip(C,C[1:]):
            L=math.hypot(x1-x0,y1-y0)
            if L<w+.7: continue
            a=math.atan2(y1-y0,x1-x0)-math.pi/2
            if b['g'].contains(Point((x0+x1)/2+.2*math.cos(a),(y0+y1)/2+.2*math.sin(a))): a+=math.pi
            for s in _np.linspace(w/2+.35,L-w/2-.35,max(1,int((L-w)/1.2))|1): S_.append((x0+(x1-x0)*s/L,y0+(y1-y0)*s/L,a,abs(s-L/2),L))
    mr=list(b['g'].minimum_rotated_rectangle.exterior.coords);e1=(mr[1][0]-mr[0][0],mr[1][1]-mr[0][1]);e2=(mr[2][0]-mr[1][0],mr[2][1]-mr[1][1]);e1=e1 if math.hypot(*e1)>math.hypot(*e2) else e2;ax_=math.atan2(e1[1],e1[0])
    for x,y,a,off,L in S_:
        u=(math.cos(a),math.sin(a));q=Point(x+u[0]*.7,y+u[1]*.7);o4=Point(x+u[0]*3,y+u[1]*3);on=len(yT_.query(q,predicate='intersects')) or len(wT_.query(q,predicate='intersects'))
        dep=2.9 if t in(4,5) else 1.6;st=Polygon([(x+u[0]*c-u[1]*v,y+u[1]*c+u[0]*v) for c,v in((.05,-w/2),(dep,-w/2),(dep,w/2),(.05,w/2))])
        if any(BL[int(j)] is not b for j in bT_.query(st,predicate='intersects')) or len(rT_.query(st,predicate='intersects')): continue
        if on: d=0
        else:
            ray=LineString([(x+u[0]*.05,y+u[1]*.05),(x+u[0]*22,y+u[1]*22)]);d=min([q.distance(T.geometries[int(j)].intersection(ray)) for T in(wT_,yT_) for j in T.query(ray,predicate='intersects')],default=99)
            if d>21: continue
            l=LineString([(x,y),(x+u[0]*(d+.8),y+u[1]*(d+.8))]).buffer(.9,cap_style=2)
            if any(BL[int(j)] is not b for j in bT_.query(l,predicate='intersects')) or len(nT_.query(l,predicate='intersects')): continue
        kr=sum(T.geometries[int(j)].intersection(st).area for T in(STRtree(Q_),) for j in T.query(st,predicate='intersects')) if on and t in(4,5) and len(wT_.query(st,predicate='intersects')) else 0
        way=WAY.geometries[int(WAY.query_nearest(o4)[0])].distance(o4);obs=len(oT_.query(st.buffer(.4),predicate='intersects'));fc=len(hT_.query(LineString([(x+u[0]*.1,y+u[1]*.1),(x+u[0]*(max(d,2)+.7),y+u[1]*(max(d,2)+.7))]),predicate='intersects'))
        c=d*.8+min(way,40)*.35+off*((2.2 if t==5 else .5) if not rd else 0)/(max(L,1)**.5)+obs*14+fc*3-(1.5 if on else 0)-min(L,16)*.12+(8 if kr>.3 else 0)+(9 if b['k']=='chapel' and abs(math.cos(a-ax_))<.7 else 0)
        if best is None or c<best[0]: best=(c,d,x,y,a,u,on,t if kr<.3 else 3)
    aw=[PT_A[int(j)] for j in aT_.query(b['g'],predicate='dwithin',distance=1.6)]
    if aw and t not in(5,6):
        w0=aw[0];q=e.interpolate(e.project(Point(w0[1],w0[2])));b['door']=(q.x,q.y);a=math.atan2(w0[2]-q.y,w0[1]-q.x) if q.distance(Point(w0[1],w0[2]))>.15 and not b['g'].contains(Point(w0[1],w0[2])) else w0[3]-math.pi/2;b['dr']=(a,1);m_['awning']+=1;z2.append([round(q.x,1),round(q.y,1),14,1,p['n']]);continue
    if not best and b['k'] in('school','cloud','cabin'):
        for x,y,a,off,L in S_:
            u=(math.cos(a),math.sin(a));o4=Point(x+u[0]*3,y+u[1]*3);st=LineString([(x+u[0]*.1,y+u[1]*.1),(x+u[0]*2.2,y+u[1]*2.2)]).buffer(.8,cap_style=2)
            if any(BL[int(j)] is not b for j in bT_.query(st,predicate='intersects')) or len(oT_.query(st,predicate='intersects')): continue
            c=WAY.geometries[int(WAY.query_nearest(o4)[0])].distance(o4)+off*.2
            if best is None or c<best[0]: best=(c,0,x,y,a,u,1,4 if b['k']=='school' else 1)
    if not best: m_['none']+=1;none_.append((p['n'],b['k'],round(p['x']),round(p['y'])));continue
    c,d,x,y,a,u,on,t=best
    if t==4 and len(swT.query(Point(x+u[0]*1.3,y+u[1]*1.3),predicate='intersects')): t=7
    b['door']=(x,y);b['dr']=(a,t);m_[t]+=1
    if not on:
        s0=2.2 if t in(4,5) else .9
        l=LineString([(x+u[0]*.05,y+u[1]*.05),(x+u[0]*(d+.8),y+u[1]*(d+.8))]);AR.append(dict(k='dvf',g=l.buffer(1.0 if t!=6 else 1.7,cap_style=2),a=round(a,3),pri=3.31));cut_.append(l.buffer(1.1 if t!=6 else 1.8,cap_style=2));m_['path']+=1
    z2.append([round(x,1),round(y,1),14,t,p['n']])
if cut_:
    C_=unary_union(cut_);shapely.prepare(C_);e_=[]
    for q in LN:
        if q['k'] in('wall','whitewall','lowwall','fence','hedge') and C_.intersects(q['l']):
            z=q['l'].difference(C_);z=[u for u in getattr(z,'geoms',[z]) if u.geom_type=='LineString' and u.length>.6]
            if z: q['l']=z[0];e_+=[dict(q,l=u) for u in z[1:]]
    LN.extend(e_)
# small things that stand in the doorway step aside
D_=STRtree([Point(z[0],z[1]) for z in z2]);mv=0
print('doors',dict(m_),none_);json.dump(z2,open('/tmp/bt/z232.json','w'))
