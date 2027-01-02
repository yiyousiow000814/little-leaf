
# a second sill left inside the carriageway beside the real one goes; tiny closed patches too
import shapely as _sh
from shapely.geometry import LineString as _LS,Point as _P
from shapely.ops import linemerge as _lm
_mm=[g for v in S['m'].values() for g in v];_sh.prepare(_mm);_T=_sh.STRtree(_mm);_L=_lm(list(S['mo']));_L=list(getattr(_L,'geoms',[_L]));_TL=_sh.STRtree(_L);keep=[];dl=[];pt=[]
for i,g in enumerate(_L):
    if g.is_ring and g.length<9:
        for k,v in S['m'].items():
            for j in range(len(v)-1,-1,-1):
                if v[j].area<9 and v[j].distance(g)<.1: pt.append([round(g.centroid.x),round(g.centroid.y),round(v[j].area,1)]);del v[j]
        if pt and pt[-1][:2]==[round(g.centroid.x),round(g.centroid.y)]: continue
    if g.length>2:
        ps=[g.interpolate(t,normalized=True) for t in(.1,.3,.5,.7,.9)]
        ins=[any(_mm[j].contains_properly(p.buffer(.35,4)) for j in _T.query(p)) for p in ps]
        if sum(ins)>=4 and any(j!=i and _L[j].length>g.length*.6 and sum(_L[j].distance(p)<3 for p in ps)>=4 for j in _TL.query(g.buffer(3))): dl.append([round(ps[2].x),round(ps[2].y),round(g.length,1)]);continue
    keep.append(g)
S['mo'][:]=keep;print('second sills',len(dl),dl[:40],'patches',pt)
# second pass, slightly crooked sills too: the mouth of a yard is one straight row of flush stones from kerb to kerb, no wavy line
import math,json,shapely
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import substring,unary_union,linemerge,polygonize
def _pp(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
_KY=('yard','asphalt','court','plaza','quay','parking','snowlot','sandlot')
_Y=[a for a in AR if a['k'] in _KY or a['k'].startswith(('court','yard','fore'))];_YT=shapely.STRtree([a['g'] for a in _Y]);_mk=[(k,i) for k,v in S['m'].items() for i in range(len(v))];_MT=shapely.STRtree([S['m'][k][i] for k,i in _mk])
_later=[];L=linemerge(list(S['mo']));L=list(getattr(L,'geoms',[L]));new=[];z263=[];n=[0]*5
_BT=shapely.STRtree([b['g'] for b in BL]);RQ=[r for r in RD if not r.get('gone') and r['c'] not in('path','trail','alley','ped')];_RT=shapely.STRtree([r['l'] for r in RQ])
for g in L:
    a,b=g.coords[0],g.coords[-1];c=math.dist(a,b)
    _h=max((Point(p).distance(LineString([a,b])) for p in g.coords),default=0)
    if c<2.5 or c>17 or _h<.2 or _h>1.7 or g.length>1.6*c: new.append(g);continue
    # the mouth lies between the two points of the line that are farthest apart on the chord
    ch=LineString([a,b]);mid=g.interpolate(.5,normalized=True)
    pc=[q for q in polygonize(unary_union([g,ch])) if q.area>.02]
    if sum(q.area for q in pc)>60 or not pc: n[1]+=1;new.append(g);continue
    ys=[i for i in _YT.query(g,'dwithin',distance=.6)];ms=[_mk[j] for j in _MT.query(g,'dwithin',distance=.6)]
    if not ms or any(_BT.query(q.buffer(-.05),'intersects').size for q in pc): n[2]+=1;new.append(g);continue
    yi=max(ys,key=lambda i:_Y[i]['g'].buffer(.6).intersection(g).length) if ys else None;k,i=max(ms,key=lambda t:S['m'][t[0]][t[1]].buffer(.6).intersection(g).length)
    y=_Y[yi]['g'] if ys else Polygon();m=S['m'][k][i];y0,m0=y,m
    for q in pc:
        if m.intersection(q).area>q.area*.5: m=m.difference(q.buffer(.005));y=unary_union([y,q.buffer(.03)])
        else: m=unary_union([m,q.buffer(.03)]);y=y.difference(q.buffer(.005))
    m=m.buffer(.02).buffer(-.02);mq=_pp(m,.5)
    if len(mq)!=1 : 
        if not mq or sorted(v.area for v in mq)[-1]<m0.area*.97: n[3]+=1;new.append(g);continue
    lost=m0.intersection(ch.buffer(9)).difference(m)
    if any(r['l'].length>4 and substring(r['l'],2.6,r['l'].length-2.6).buffer(r['w']*.42,cap_style=2).intersection(lost).area>.8 for r in(RQ[t] for t in _RT.query(lost,'dwithin',distance=5))): n[4]+=1;_later.append((len(new),g,ch,m0,y0,k,i,yi));new.append(g);continue
    if lost.difference(unary_union([y.buffer(.12)]+[_Y[t]['g'].buffer(.12) for t in ys])).area>.25: n[4]+=1;_later.append((len(new),g,ch,m0,y0,k,i,yi));new.append(g);continue
    S['m'][k][i]=max(mq,key=lambda v:v.area)
    if ys: _Y[yi]['g']=y if y.geom_type=='Polygon' else max(_pp(y),key=lambda v:v.area)
    n[0]+=1;new.append(ch);z263.append([round(mid.x,1),round(mid.y,1)])
_done=0
for ni,g,ch,_a,_b,k,i,yi in _later:
    # the straight sill lies further out, nothing of the lane is cut
    (ax,ay),(bx,by)=ch.coords;L_=math.dist((ax,ay),(bx,by));nx,ny=-(by-ay)/L_,(bx-ax)/L_
    o=[(p[0]-ax)*nx+(p[1]-ay)*ny for p in g.coords];hi,lo=max(o),min(o)
    m=S['m'][k][i];test=lambda d:m.intersection(LineString([(ax+nx*d,ay+ny*d),(bx+nx*d,by+ny*d)])).length
    d=(hi+.02) if test(hi+.35)<test(lo-.35) else (lo-.02)
    c2=LineString([(ax+nx*d,ay+ny*d),(bx+nx*d,by+ny*d)]);P=Polygon([(ax-nx*d*.02,ay-ny*d*.02),*c2.coords,(bx-nx*d*.02,by-ny*d*.02)])
    if not P.is_valid or _BT.query(P,'intersects').size: continue
    m=unary_union([m,P.buffer(.03),*[q for q in polygonize(unary_union([g,ch]))]]).buffer(.02).buffer(-.02);mq=_pp(m,.5)
    if not mq: continue
    S['m'][k][i]=max(mq,key=lambda v:v.area)
    if yi is not None:
        y=_Y[yi]['g'].difference(P)
        if _pp(y): _Y[yi]['g']=max(_pp(y),key=lambda v:v.area)
    new[ni]=c2;_done+=1;mid=c2.interpolate(.5,normalized=True);z263.append([round(mid.x,1),round(mid.y,1),1])
print('moved out',_done,'of',len(_later))
_bm=[(k,j) for k,v in S['m'].items() for j,g in enumerate(v) if g.area<9]
_all=[g for v in S['m'].values() for g in v];_AT=shapely.STRtree(_all)
_kill=[(k,j) for k,j in _bm if len(_AT.query(S['m'][k][j],'dwithin',distance=.3))<2 and not any(r['l'].distance(S['m'][k][j])<.5 for r in RQ)];print('patches',[[round(S['m'][k][j].centroid.x),round(S['m'][k][j].centroid.y),round(S['m'][k][j].area,1)] for k,j in _kill])
for k,j in sorted(_kill,key=lambda o:-o[1]):
    _pz=S['m'][k][j].buffer(.3)
    for q_ in('ed',): S[q_][:]=[g for g in S[q_] if not g.within(_pz)]
    new=[g for g in new if not g.within(_pz)];del S['m'][k][j]
S['mo'][:]=new;print('mouths straight',n[0],'too large',n[1],'no yard',n[2],'split',n[3]);json.dump(z263,open('/tmp/bt/z279.json','w'))
