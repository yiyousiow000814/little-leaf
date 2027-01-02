# sharp bends in footpaths and field tracks become round curves, also where two pieces of path meet end to end
import math,json,shapely
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union,substring
KI=('track','path','alley','trail','ped')
def _pp(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
def _soft(c,cut):
    o=[c[0]]
    for a,b,d in zip(c,c[1:],c[2:]):
        la=math.dist(a,b);lb=math.dist(b,d);m=min(cut,la,lb)
        if m<.1: o.append(b);continue
        p=(b[0]+(a[0]-b[0])*m/la,b[1]+(a[1]-b[1])*m/la);q=(b[0]+(d[0]-b[0])*m/lb,b[1]+(d[1]-b[1])*m/lb)
        for i in range(11): t=i/10;o.append((p[0]*(1-t)**2+2*b[0]*t*(1-t)+q[0]*t*t,p[1]*(1-t)**2+2*b[1]*t*(1-t)+q[1]*t*t))
    o.append(c[-1]);return [p for i,p in enumerate(o) if not i or math.dist(p,o[i-1])>.03]
def _tn(l,s,h=1.5):
    a,b,e=l.interpolate(s-h),l.interpolate(s),l.interpolate(s+h);return abs((math.atan2(e.y-b.y,e.x-b.x)-math.atan2(b.y-a.y,b.x-a.x)+math.pi)%(2*math.pi)-math.pi)
_R=[r for r in RD if not r.get('gone')];_T=shapely.STRtree([r['l'] for r in _R]);_f=shapely.STRtree(S['f']);_F=[];_done=[];_ch={}
_OB=[b['g'].buffer(.2) for b in BL]+[a['g'] for a in AR if a.get('a') is not None and a.get('fd') or a.get('fd') or a['k'] in('pkwalk','water','pond','lake','pool','paddy','court','garden','jgarden','veg','vegbed','plaza','platform','deck','pier','yard','asphalt','gravelc','court_d','parking','slab','sandlot','snowlot','flagst','gravel','pkisle')]+[l['l'].buffer(.25) for l in LN if l['k'] in('wall','fence','hedge','rail','stonewall','retain','whitewall','lowwall','mudwall','adobewall','hoard','rope','rope2')]+[r['l'].buffer(2.5) for r in W['rails']]+[g for m in S['m'].values() for g in m]+list(S['w'])
_dr=[Point(b['door'][:2]) for b in BL if b.get('door')];_dT=shapely.STRtree(_dr);_mess0=[0];_no=[];_pk=shapely.STRtree([a['g'] for a in AR if a['k']=='pkwalk']);_O=shapely.STRtree(_OB);_P=shapely.STRtree([Point(p[1],p[2]) for p in PT]);_n=[0]*6;_cur={}
_AY=shapely.STRtree([a['g'] for a in AR if a['k'] in('yard','court','plaza','pkwalk','walk')])
def _mess(at):
    C=at.buffer(8);L=[S['f'][i].intersection(C) for i in _f.query(C,'intersects')]+[r['l'].intersection(C).buffer(r['w']/2) for r in _R if r['c'] in('track',) and r['l'].distance(at)<8]+[_OB[i].intersection(C) for i in _O.query(C,'intersects')]+[_AY.geometries[i].intersection(C) for i in _AY.query(C,'intersects')]
    u=unary_union([g.buffer(.02) for g in L]).buffer(0);D=at.buffer(6);a=u.buffer(.7).buffer(-.7).difference(u.buffer(.01)).intersection(D).area;b=u.difference(u.buffer(-.7).buffer(.72)).intersection(D).area
    ho=sum(Polygon(h_).area for v in _pp(u) for h_ in v.interiors if Polygon(h_).area<9 and at.distance(h_)<6)
    return a+b+ho
def _bend(c,w,at,put):
    # c: line as points through the bend, at: the corner, put(line): stores the new line
    if any(math.dist(at.coords[0][:2],q)<4 for q in((4207,11685),(16836,7891),(11549,4117),(25752,11717),(5598.8,11103.8),(8930.6,10442.6))): return
    l=LineString(c);s=l.project(at);lo,hi=max(0,s-5),min(l.length,s+5)
    if s<4.5 or l.length-s<4.5: _n[1]+=1;return
    D=at.buffer(5.2);near=[_R[i] for i in _T.query(at,'dwithin',distance=5) if _R[i] not in put[1]]
    if near or _tn(l,s,2.5)>2.2 or _pk.query(at,'dwithin',distance=4).size: _n[1]+=1;return
    a,b=l.interpolate(lo),l.interpolate(hi);mid=[(a.x,a.y),(at.x,at.y),(b.x,b.y)];cut=min(s-lo,hi-s)
    m=LineString(_soft(mid,cut));h=w/2
    e_=[[h,h],[h,h]];mc=[p[:2] for p in m.coords]
    for v in _f.query(at,'dwithin',distance=h):
        for k_,(u,z) in enumerate(((mc[0],mc[1]),(mc[-2],mc[-1]))):
            c0=mc[0] if k_==0 else mc[-1];d=math.dist(u,z) or 1;n_=(-(z[1]-u[1])/d,(z[0]-u[0])/d)
            for sd,sg in enumerate((1,-1)):
                k=LineString([c0,(c0[0]+n_[0]*sg*3,c0[1]+n_[1]*sg*3)]).intersection(S['f'][v]);t_=[q.length for q in getattr(k,'geoms',[k]) if q.distance(Point(c0))<.05 and q.length>.3]
                if t_ and .6*h<t_[0]<1.6*h: e_[k_][sd]=t_[0]
                elif t_ and put[1][0]['c']!='track': _n[1]+=1;return
    L_=[0]
    for a_,b_ in zip(mc,mc[1:]): L_.append(L_[-1]+math.dist(a_,b_))
    lf=[];rt=[]
    for q_,(c0,t_) in enumerate(zip(mc,L_)):
        u=mc[max(0,q_-1)];z=mc[min(len(mc)-1,q_+1)];d=math.dist(u,z) or 1;n_=(-(z[1]-u[1])/d,(z[0]-u[0])/d);f_=t_/L_[-1];f_=f_*f_*(3-2*f_)
        wl=e_[0][0]*(1-f_)+e_[1][0]*f_;wr=e_[0][1]*(1-f_)+e_[1][1]*f_;lf.append((c0[0]+n_[0]*wl,c0[1]+n_[1]*wl));rt.append((c0[0]-n_[0]*wr,c0[1]-n_[1]*wr))
    nv=unary_union([Polygon([lf[q],lf[q+1],rt[q+1],rt[q]]).buffer(.012) if Polygon([lf[q],lf[q+1],rt[q+1],rt[q]]).is_valid else shapely.MultiPoint([lf[q],lf[q+1],rt[q+1],rt[q]]).convex_hull.buffer(.012) for q in range(len(mc)-1)])
    old=substring(l,lo,hi);nb=nv;ob0=old.buffer(h,cap_style=2);ob=old.buffer(h+.35,cap_style=2)
    if LineString([mid[0],mid[1]]).hausdorff_distance(substring(l,lo,s))>.9 or LineString([mid[1],mid[2]]).hausdorff_distance(substring(l,s,hi))>.9: _n[2]+=1;return
    if any(nb.distance(_dr[i])>ob.distance(_dr[i])+.35 for i in _dT.query(at,'dwithin',distance=5)): _n[3]+=1;return
    if any(_OB[i].intersection(nb).area>_OB[i].intersection(ob0).area+.05 for i in _O.query(nb,'intersects')): _n[3]+=1;return
    if any(not ob.contains(Point(PT[i][1],PT[i][2])) for i in _P.query(nb,'intersects')): _n[3]+=1;return
    _mess0[0]=_mess(at);_old=dict()
    fs=[i for i in _f.query(nb,'intersects')]
    if not fs and put[1][0]['c']!='track': _n[4]+=1;_no.append([round(at.x,1),round(at.y,1)]);return
    if fs:
     i=max(fs,key=lambda i:S['f'][i].intersection(ob).area);g=S['f'][i]
     cap=unary_union([a.buffer(.05),b.buffer(.05)]);rm=ob.difference(nb.buffer(.01)).difference(cap)
     g2=unary_union([g.difference(rm).buffer(.01),nb.buffer(.01)]).buffer(-.01);g2=unary_union([g2]+_pp(g2.intersection(at.buffer(7)).buffer(.6).buffer(-.62).intersection(at.buffer(5.6))));g2=unary_union([Polygon(v.exterior,[h_ for h_ in v.interiors if not(Polygon(h_).area<4 and at.distance(h_)<4)]) for v in _pp(g2)]);q=_pp(g2,.4)
     if len(q)>1 and sorted(v.area for v in q)[-2]>3: _n[4]+=1;_no.append([round(at.x,1),round(at.y,1)]);return
     _old[i]=S['f'][i];S['f'][i]=max(q,key=lambda v:v.area)
    _sv=[(r,r['l']) for r in put[1]];_m0=_mess0[0]
    pr=list(substring(l,0,lo).coords) if lo>0 else [];po=list(substring(l,hi,l.length).coords) if hi<l.length else []
    put[0]([p[:2] for p in pr]+[p for p in m.coords if not pr or math.dist(p,pr[-1])>.02][:]+[p[:2] for p in po if math.dist(p,m.coords[-1])>.02],s,m);_m1=_mess(at)
    if _m1>_m0+.25:
        for r,x in _sv: r['l']=x
        for i,x in _old.items(): S['f'][i]=x
        _n[5]+=1;return
    _n[0]+=1;_done.append([round(at.x,1),round(at.y,1)])
def _busy(r): return any(r.get(k) for k in('br','tn','bt','ov','oa','un'))
for r in _R:
    if r['c'] not in KI or r['l'].length<5: continue
    for _ in range(6):
        l=r['l'];best=max(((_tn(l,s/2),s/2) for s in range(4,int(l.length*2)-3)),default=(0,0))
        z=[(t,s) for t,s in(( _tn(l,s/2),s/2) for s in range(4,int(l.length*2)-3)) if t>.85 and all(Point(d).distance(l.interpolate(s))>4 for d in _done) and l.interpolate(s).coords[0] not in _cur]
        if not z: break
        t,s=max(z);at=l.interpolate(s);v=min(l.coords,key=lambda p:Point(p).distance(at));at=Point(v[:2]) if Point(v).distance(at)<1 else at
        _cur[l.interpolate(s).coords[0]]=1;_n0=_n[0]
        if _busy(r): break
        _bend([p[:2] for p in l.coords],r['w'],at,(lambda c,s,m,r=r:r.__setitem__('l',LineString(c)),[r]))
    for e in(0,-1):
        p=Point(r['l'].coords[e][:2]);n=[_R[i] for i in _T.query(p,'dwithin',distance=1) if _R[i] is not r]
        if len(n)!=1 or n[0]['c'] not in KI or _busy(r) or _busy(n[0]): continue
        q=n[0];k=next((k for k in(0,-1) if Point(q['l'].coords[k]).distance(p)<1),None)
        if k is None or q['l'].length<3 or r['l'].length<3 or any(Point(d).distance(p)<4 for d in _done): continue
        A=[v[:2] for v in r['l'].coords];A=A[::-1] if e==0 else A;B=[v[:2] for v in q['l'].coords];B=B[::-1] if k==-1 else B
        l=LineString(A+B[1:]);s=LineString(A).length
        if s<1.6 or l.length-s<1.6 or _tn(l,s,1.5)<.75: continue
        def put(c,s,m,r=r,q=q,e=e,k=k,p=p):
            L=LineString(c);u=L.project(Point(m.interpolate(.5,normalized=True)));x=list(substring(L,0,u).coords);y=list(substring(L,u,L.length).coords)
            r['l']=LineString(x[::-1] if e==0 else x);q['l']=LineString(y[::-1] if k==-1 else y)
        _bend(list(l.coords),min(r['w'],q['w']),p,(put,[r,q]))
print('bends made round',_n[0],'other path near',_n[1],'winding',_n[2],'no room',_n[3],'no surface',_n[4],'worse, put back',_n[5]);json.dump([_done,_no],open('/tmp/h/z261.json','w'))
