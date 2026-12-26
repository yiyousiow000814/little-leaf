# loose wall and hedge ends beside the houses that became smaller
import shapely,math,numpy as np
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
from collections import Counter
_pp=lambda g,a=0:[q for q in getattr(g,"geoms",[g]) if q.geom_type=="Polygon" and q.area>a]
import pickle as _pk
_O=[b['g'] for b in _pk.load(open('/tmp/bt/w280.pkl','rb'))['blds']];_N=[b['g'] for b in BL];_NT=shapely.STRtree(_N);_nk={g.wkb for g in _N}
_CH=[g for g in _O if g.wkb not in _nk and g.area>40];_WS=shapely.STRtree(S['w']);_MS=[z for k in S['m'] for z in S['m'][k]];_MST=shapely.STRtree(_MS);_FS=shapely.STRtree(S['f'])
_YK=[n for n,a in enumerate(AR) if (a.get('yd') or a['k'] in('garden','court','jgarden','court_d','lawn') and a['g'].area<2500) and a['k'] not in('park','quay') and a['g'].geom_type=='Polygon'];_YA=shapely.STRtree([AR[n]['g'] for n in _YK]);_all=shapely.STRtree([a['g'] for a in AR]);ed=Counter();_new2={}
def _clip(g,*b):
    try: return shapely.clip_by_rect(g,*b)
    except Exception: return shapely.make_valid(g).intersection(box(*b))
# walls
WK={'hedge','fence','lowwall','wall','stonewall','bamboo','picket','whitewall','adobewall','mudwall','wall2'}
_CT=shapely.STRtree(_CH);_hw=[g for g in _N if g.area>8];_HT=shapely.STRtree(_hw);_wl=[l for l in LN if l['k'] in WK];_WL=shapely.STRtree([l['l'] for l in _wl]);we=Counter()
_block=lambda s:any(_MS[int(j)].intersection(s).length>.2 for j in _MST.query(s,'intersects')) or any(S['w'][int(j)].intersection(s).length>.6 for j in _WS.query(s,'intersects')) or any(S['f'][int(j)].intersection(s).length>.5 for j in _FS.query(s,'intersects')) or any(AR[int(j)]['k'].startswith('dv') and AR[int(j)]['g'].intersection(s).length>.5 for j in _all.query(s,'intersects'))
_dang=[]
for i,l in enumerate(_wl):
    c=[p[:2] for p in l['l'].coords]
    for e in(0,-1):
        q=Point(c[e])
        if not len(_CT.query(q,'dwithin',distance=7)) or len(_HT.query(q,'dwithin',distance=.75)) or any(int(j)!=i for j in _WL.query(q,'dwithin',distance=.6)): continue
        m=c[1 if e==0 else -2];L=math.hypot(q.x-m[0],q.y-m[1]) or 1;_dang.append((i,e,q.x,q.y,(q.x-m[0])/L,(q.y-m[1])/L))

# first: an end that stands at the edge of a yard follows that edge to the next wall, house, drive or gate
_YB={}
_rx={};_rdn=set()
_YA=shapely.STRtree([AR[n]['g'] for n in _YK])
for a_,(i,e,x,y,dx,dy) in enumerate(_dang):
    if (i,e) in _rdn: continue
    q=Point(x,y);bj=None
    for j in _YA.query(q,'dwithin',distance=1.2):
        Yg=AR[_YK[int(j)]]['g']
        if Yg.area<25 or Yg.geom_type!='Polygon' or Yg.exterior.distance(q)>1.2: continue
        if not any(_wl[i]['l'].intersection(Yg.buffer(1)).length>.5 for _ in(0,)): continue
        if bj is None or Yg.exterior.distance(q)<bj[0]: bj=(Yg.exterior.distance(q),int(j),Yg)
    if bj is None: continue
    Yg=bj[2];off=min(.8,max(.15,bj[0])) if Yg.contains(q) else .3
    I=Yg.buffer(-off,join_style=2)
    if I.geom_type!='Polygon': continue
    Bd=I.exterior;bx=q.buffer(46);h_=[_hw[int(j)].buffer(off+.3,join_style=2) for j in _HT.query(bx,'intersects')];w_=[_wl[int(j)]['l'].buffer(.9 if int(j)!=i else .7,cap_style=2) for j in _WL.query(bx,'intersects')]
    o_=[_clip(AR[int(j)]['g'],*bx.bounds).buffer(.3) for j in _all.query(bx,'intersects') if AR[int(j)]['k'].startswith('dv')]+[_clip(S['f'][int(j)],*bx.bounds).buffer(.2) for j in _FS.query(bx,'intersects')]+[_clip(S['w'][int(j)],*bx.bounds) for j in _WS.query(bx,'intersects')]
    M_=Bd.difference(unary_union(h_+w_+o_))
    M_=shapely.line_merge(M_) if M_.geom_type=='MultiLineString' else M_
    best=None
    for z in getattr(M_,'geoms',[M_]):
        if z.geom_type!='LineString' or z.length<.3 or z.length>44: continue
        c_=list(z.coords);D0=math.hypot(c_[0][0]-x,c_[0][1]-y);D1=math.hypot(c_[-1][0]-x,c_[-1][1]-y)
        if D1<D0: c_=c_[::-1];D0=D1
        if D0<1.6 and (best is None or D0<best[0]): best=(D0,c_)
    if best is None: continue
    c_=best[1]
    if len(c_)>1 and math.hypot(c_[0][0]-x,c_[0][1]-y)<.95: c_=c_[1:]
    z_=c_[-1];t2=[(math.hypot(_dang[b][2]-z_[0],_dang[b][3]-z_[1]),b) for b in range(len(_dang)) if b!=a_ and abs(_dang[b][2]-z_[0])<1.6 and abs(_dang[b][3]-z_[1])<1.6 and (_dang[b][0],_dang[b][1]) not in _rdn]
    if t2 and min(t2)[0]<1.6: b=min(t2)[1];c_=c_[:-1]+[(_dang[b][2],_dang[b][3])] if len(c_)>1 else [(_dang[b][2],_dang[b][3])];_rdn.add((_dang[b][0],_dang[b][1]))
    else:   # to the wall that is there
        hq=_HT.query(Point(z_),'dwithin',distance=off+.8)
        if len(hq): p_=shapely.ops.nearest_points(_hw[int(hq[0])],Point(z_))[0];c_=c_+[(p_.x,p_.y)]
        near_=[] if len(hq) else [(_wl[int(j)]['l'].distance(Point(z_)),int(j)) for j in _WL.query(Point(z_),'dwithin',distance=1.3) if int(j)!=i]
        if near_: p_=shapely.ops.nearest_points(_wl[min(near_)[1]]['l'],Point(z_))[0];c_=c_+[(p_.x,p_.y)]
    _rx[i,e]=c_;_rdn.add((i,e));we['along the yard']+=1
_dang=[d for d in _dang if (d[0],d[1]) not in _rdn]
# two loose ends of one yard edge: straight on, or round the corner
_cand=[]
for a_ in range(len(_dang)):
    i,e,x,y,dx,dy=_dang[a_]
    for b_ in range(a_+1,len(_dang)):
        i2,e2,x2,y2,ex,ey=_dang[b_];D=math.hypot(x2-x,y2-y)
        if D>19 or (i==i2 and len(_wl[i]['l'].coords)<3) or _wl[i]['k']!=_wl[i2]['k']: continue
        vx,vy=(x2-x)/(D or 1),(y2-y)/(D or 1)
        if vx*dx+vy*dy>.985 and -(vx*ex+vy*ey)>.985: _cand.append((D,a_,b_,None));continue
        det=dx*ey-dy*ex
        if abs(det)<.5 or D>14: continue
        t=((x2-x)*ey-(y2-y)*ex)/det;u=((x2-x)*dy-(y2-y)*dx)/det
        if -.4<t<12 and -.4<u<12: _cand.append((max(t,0)+max(u,0)+1,a_,b_,(x+dx*t,y+dy*t)))
_us=set();_ext=dict(_rx)
for D,a_,b_,k in sorted(_cand,key=lambda q:q[0]):
    if a_ in _us or b_ in _us: continue
    A,B=_dang[a_],_dang[b_];P_=[(A[2],A[3])]+([k] if k else [])+[(B[2],B[3])];s_=LineString(P_)
    if s_.length<.05 or _block(s_) or any(_hw[int(j)].intersection(s_).length>.3 for j in _HT.query(s_,'intersects')): continue
    _us|={a_,b_};_ext[A[0],A[1]]=P_[1:];_us_=1;we['joined']+=1
    _wl[B[0]].setdefault('_dn',set()).add(B[1])
for i,l in enumerate(_wl):
    c=[p[:2] for p in l['l'].coords];ch=False
    _dn=l.pop('_dn',set())
    for e in(0,-1):
        if (i,e) in _ext: X=_ext[i,e];c=X[::-1]+c if e==0 else c+X;ch=True;continue
        if e in _dn or (i,e) in _rdn: continue
        q=Point(c[e])
        if not len(_CT.query(q,'dwithin',distance=1.8)) or len(_HT.query(q,'dwithin',distance=.75)) or any(int(j)!=i for j in _WL.query(q,'dwithin',distance=.6)): continue
        m=c[1 if e==0 else -2];L=math.hypot(q.x-m[0],q.y-m[1]) or 1;d=((q.x-m[0])/L,(q.y-m[1])/L);opt=[]
        ray=LineString([(q.x,q.y),(q.x+d[0]*11,q.y+d[1]*11)])
        for j in _HT.query(ray,'intersects'):
            z=_hw[int(j)].intersection(ray);t=z.distance(q);opt.append((t,LineString([(q.x,q.y),(q.x+d[0]*(t+.05),q.y+d[1]*(t+.05))])))
        for j in _WL.query(ray,'intersects'):
            if int(j)==i: continue
            z=_wl[int(j)]['l'].intersection(ray);t=z.distance(q)
            if t>.3: opt.append((t,LineString([(q.x,q.y),(q.x+d[0]*t,q.y+d[1]*t)])))
        j=_HT.nearest(q);t=shapely.ops.nearest_points(_hw[int(j)],q)[0];D=t.distance(q)
        if D<9: v=((t.x-q.x)/D,(t.y-q.y)/D);opt.append((D+(1.5 if v[0]*d[0]+v[1]*d[1]>-.25 else 30),LineString([(q.x,q.y),(t.x,t.y)])))
        _own=[AR[_YK[int(j)]]['g'] for j in _YA.query(q,'dwithin',distance=1.)];_hs=[_CH[int(j)] for j in _CT.query(q,'dwithin',distance=1.8)]
        def _okk(o):
            z=o[1]
            if o[0]<2: return True
            if _own: return any(z.difference(Y.buffer(.8)).length<.3 for Y in _own)
            x=Point(z.coords[-1]);return any(x.distance(g)<.6 for g in _hs) and not any(AR[int(j)]['g'].intersection(z).length>.8 for j in _all.query(z,'intersects') if AR[int(j)].get('yd'))
        opt=[o for o in opt if _okk(o)]
        # a short back wall that ran along the old house: go square to the new one through the corner
        opt=[o for o in sorted(opt,key=lambda o:o[0]) if o[0]<14 and o[1].length>.05 and not _block(o[1])]
        if opt: x=opt[0][1].coords[-1];c=[x]+c if e==0 else c+[x];ch=True;we['reached']+=1
        else:
            we['left']+=1;we.setdefault('at',[]).append((round(q.x),round(q.y))) if False else None
    if ch: l['l']=LineString(c)
print('wall ends',dict(we))
