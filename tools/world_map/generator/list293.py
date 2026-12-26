# last odd yard shapes: slivers go, bent yards become whole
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
_HT=shapely.STRtree(_N);_CT=shapely.STRtree(_CH);ch=Counter();_gone=[]
for n in _YK:
    g=AR[n]['g']
    if AR[n]['k'] not in('garden','court','jgarden','court_d','lawn') or g.area<.1 or g.area>1500 or not len(_CT.query(g,'dwithin',distance=.6)): continue
    o=_op(g,.9)
    if o is None or o.area/g.area<.45: _gone.append(g);_new2[n]=Polygon([(0,0),(.01,0),(0,.01)]);AR[n]['g']=_new2[n];ch['sliver gone']+=1;continue
    H=unary_union([_N[int(j)] for j in _HT.query(g,'dwithin',distance=.8)] or [Point(0,0).buffer(.1)])
    u=unary_union([g,H]).buffer(.6,join_style=2).buffer(-.6,join_style=2);t0=_tid(u)
    if _tid(g)>=.62 or t0>=.7: 
        if o.area<.985*g.area and o.area>.8*g.area: _new2[n]=AR[n]['g']=o;ch['thin arm off']+=1
        continue
    _QF=Point(0,0).buffer(.1)
    c=[(_tid(g),g)]
    for r_ in(.9,1.5,2.2):
        z=_op(g,r_)
        if z is not None and z.area>.55*g.area: c.append((_tid(z)-.12*(1-z.area/g.area),z))
    for z in [x[1] for x in c]:
        v=_fill(z,H.intersection(z.buffer(3)),n)
        if v is not None and v.area>z.area*.8: c.append((max(_tid(v),0)+.03,v))
    b=max(c,key=lambda q:q[0])
    if b[1] is not g and b[0]>_tid(g)+.08: _new2[n]=AR[n]['g']=b[1];ch['bent yard whole']+=1
    else: ch['left']+=1
# walls that stood only round a sliver
if _gone:
    G=shapely.STRtree(_gone);k0=len(LN)
    LN[:]=[l for l in LN if not(l['k'] in _WK0 and l['l'].length<40 and any(l['l'].intersection(_gone[int(j)].buffer(.6)).length>.8*l['l'].length for j in G.query(l['l'],'dwithin',distance=.5)))];ch['walls of slivers']=k0-len(LN)
print('odd yards',dict(ch))
