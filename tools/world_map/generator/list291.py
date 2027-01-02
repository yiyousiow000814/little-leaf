# round the houses that became smaller: yards get back a tidy outline, walls and hedges reach the new house (found by the checker, 2026-12-26)
import shapely,math,numpy as np
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
from collections import Counter
_pp=lambda g,a=0:[q for q in getattr(g,"geoms",[g]) if q.geom_type=="Polygon" and q.area>a]
import pickle as _pk
_O=[b['g'] for b in _pk.load(open('/tmp/bt/w280.pkl','rb'))['blds']];_N=[b['g'] for b in BL];_NT=shapely.STRtree(_N);_nk={g.wkb for g in _N}
_CH=[g for g in _O if g.wkb not in _nk and g.area>40];_WS=shapely.STRtree(S['w']);_MS=[z for k in S['m'] for z in S['m'][k]];_MST=shapely.STRtree(_MS);_FS=shapely.STRtree(S['f'])
_YK=[n for n,a in enumerate(AR) if (a.get('yd') or a['k'] in('garden','court','jgarden','court_d','lawn') and a['g'].area<2500) and a['k'] not in('park','quay') and a['g'].geom_type=='Polygon'];_YA=shapely.STRtree([AR[n]['g'] for n in _YK]);_all=shapely.STRtree([a['g'] for a in AR]);ed=Counter();_new2={}
_get=lambda n:_new2.get(n,AR[n]['g'])
_BT=shapely.STRtree(_N);_WK0={'hedge','fence','lowwall','wall','stonewall','bamboo','picket','whitewall','adobewall','mudwall','wall2'};_w0=[l['l'] for l in LN if l['k'] in _WK0];_WT0=shapely.STRtree(_w0)
_tid=lambda u:u.area/u.convex_hull.area
_op=lambda u,r:max(_pp(u.buffer(-r,join_style=2).buffer(r,join_style=2),.5) or [None],key=lambda t:t.area if t is not None else 0)
def _safe(g,b,bb):
    try: return shapely.clip_by_rect(g,*b)
    except Exception: return shapely.make_valid(g).intersection(bb)
_YS=set(_YK);_QF=Point(0,0).buffer(.1)
def _obst(R,n):   # everything a yard may not cover
    o=[_N[int(j)].buffer(.02,join_style=2) for j in _BT.query(R,'intersects')]
    _b=R.buffer(1).bounds;_bb=box(*_b);_cl=lambda g:shapely.make_valid(g).intersection(_bb) if g.area<3e4 else _safe(g,_b,_bb)
    for T,L_ in((_WS,S['w']),(_FS,S['f']),(_MST,_MS)): o+=[_cl(L_[int(j)]).buffer(.05) for j in T.query(R,'intersects')]
    o+=[(_cl(_get(int(j))).difference(_QF) if int(j) in _YS else _cl(_get(int(j)))).buffer(.05,join_style=2) for j in _all.query(R,'intersects') if int(j)!=n and AR[int(j)].get('k') not in('meadow','grass','forest','wood')]
    return unary_union(o)
def _fill(u,H,n):  # the yard as a whole rectangle round the house, without what stands in the way
    R=unary_union([u,H.intersection(u.buffer(1))]).minimum_rotated_rectangle
    if R.geom_type!='Polygon' or R.area>u.area*1.9+H.area: return None
    v=_op(R.difference(_obst(R,n)),.7)
    if v is None: return None
    # a hedge or wall of someone else inside the new part: keep out
    add=v.difference(u.buffer(.3))
    if sum(_w0[int(j)].intersection(add).length for j in _WT0.query(add,'intersects'))>1.5: return None
    return v
_walled=lambda r,q:sum(_w0[int(j)].intersection(q.buffer(.45)).intersection(r.buffer(.45)).length for j in _WT0.query(q,'dwithin',distance=.45))
for g in _CH:
    near=[int(j) for j in _YA.query(g,'dwithin',distance=.4)]
    if not near or any((AR[_YK[j]].get('t') or '').startswith(('店后面','花店的','咖啡馆的')) for j in near): continue
    now=[_N[int(j)] for j in _NT.query(g,'intersects')]
    if not now: continue
    H=unary_union(now)
    for q in _pp(g.difference(H.buffer(.02,join_style=2)),1.):
        own=[(n,_get(n).intersection(q).area) for n in(_YK[j] for j in near)];own=[(n,a) for n,a in own if a>.4]
        _QF=q.buffer(.1,join_style=2);best=(0,None,None)
        for n in(_YK[int(j)] for j in _YA.query(q,'dwithin',distance=.4)):
            r=_op(_get(n).difference(q.buffer(.03,join_style=2)),.05)
            if r is None or r.area<3 or r.distance(q)>.6: continue
            sh=r.buffer(.5,join_style=2).intersection(q.exterior).length
            if sh<1.5 or _walled(r,q)>.25*sh: continue
            u=_op(unary_union([r,q.buffer(.05,join_style=2)]).buffer(.4,join_style=2).buffer(-.4,join_style=2).difference(_obst(q,n)),.5)
            if u is None: continue
            for v in(_fill(u,H,n),u):
                if v is None or v.buffer(.05).intersection(q).area<.7*q.area: continue
                _in=v.buffer(-1.2);_ri=r.buffer(-1.1)
                if not _in.is_empty and sum(_w0[int(j)].intersection(_in).difference(_ri).length for j in _WT0.query(_in,'intersects'))>2: continue
                w=unary_union([v,H]).buffer(.5,join_style=2)
                if w.geom_type!='Polygon': continue
                t=max(_tid(w),_tid(v)-.02)
                if t<(.88 if v is not u else .9): continue
                sc=t+.3*min(1,sh/q.length*2)
                if sc>best[0]: best=(sc,n,v)
                break
        for n,a in own:
            r=_op(_get(n).difference(q.buffer(.03,join_style=2)),.5)
            if r is None or r.area<3: ed['yard was only the old floor']+=1;_new2[n]=Polygon([(0,0),(.01,0),(0,.01)]);continue
            if n!=best[1] and _tid(r)<.8:
                v=_fill(r,H,n)
                if v is not None and _tid(v)>max(.85,_tid(r)): r=v;ed['own yard squared']+=1
            _new2[n]=r
        if best[1] is not None: _new2[best[1]]=best[2];ed['one yard']+=1
        else: ed['open ground']+=1
for n,g in list(_new2.items()):
    if g.area<3: continue
    h=max(_pp(g.simplify(.9).buffer(0),1) or [g],key=lambda t:t.area)
    if h.symmetric_difference(g).area>.12*g.area: continue
    x=h.difference(g.buffer(.02))
    if not x.is_empty: h=h.difference(_obst(h,n)) if x.area>.05 else h
    h=max(_pp(h,1) or [g],key=lambda t:t.area)
    if h.area>.85*g.area and len(h.exterior.coords)<len(g.exterior.coords): _new2[n]=h;ed['edge straightened']+=1
for n,g in _new2.items(): AR[n]['g']=g
print('yards',dict(ed))
