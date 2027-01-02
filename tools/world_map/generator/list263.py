# the mouth of a yard is one straight row of flush stones from kerb to kerb, no wavy line
import math,json,shapely
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import substring,unary_union,linemerge,polygonize
def _pp(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
_KY=('yard','asphalt','court','plaza','quay','parking','snowlot','sandlot')
_Y=[a for a in AR if a['k'] in _KY or a['k'].startswith(('court','yard','fore'))];_YT=shapely.STRtree([a['g'] for a in _Y]);_mk=[(k,i) for k,v in S['m'].items() for i in range(len(v))];_MT=shapely.STRtree([S['m'][k][i] for k,i in _mk])
L=linemerge(list(S['mo']));L=list(getattr(L,'geoms',[L]));new=[];z263=[];n=[0]*5
_BT=shapely.STRtree([b['g'] for b in BL]);RQ=[r for r in RD if not r.get('gone') and r['c'] not in('path','trail','alley','ped')];_RT=shapely.STRtree([r['l'] for r in RQ])
for g in L:
    a,b=g.coords[0],g.coords[-1];c=math.dist(a,b)
    if g.length<2 or c<2 or g.length<1.06*c or g.length>2.6*c or c>40: new.append(g);continue
    # the mouth lies between the two points of the line that are farthest apart on the chord
    ch=LineString([a,b]);mid=g.interpolate(.5,normalized=True)
    pc=[q for q in polygonize(unary_union([g,ch])) if q.area>.02]
    if sum(q.area for q in pc)>60 or not pc: n[1]+=1;new.append(g);continue
    ys=[i for i in _YT.query(g,'dwithin',distance=.6)];ms=[_mk[j] for j in _MT.query(g,'dwithin',distance=.6)]
    if not ys or not ms or any(_BT.query(q.buffer(-.05),'intersects').size for q in pc): n[2]+=1;new.append(g);continue
    yi=max(ys,key=lambda i:_Y[i]['g'].buffer(.6).intersection(g).length);k,i=max(ms,key=lambda t:S['m'][t[0]][t[1]].buffer(.6).intersection(g).length)
    y=_Y[yi]['g'];m=S['m'][k][i];y0,m0=y,m
    for q in pc:
        if m.intersection(q).area>q.area*.5: m=m.difference(q.buffer(.005));y=unary_union([y,q.buffer(.03)])
        else: m=unary_union([m,q.buffer(.03)]);y=y.difference(q.buffer(.005))
    m=m.buffer(.02).buffer(-.02);mq=_pp(m,.5)
    if len(mq)!=1 : 
        if not mq or sorted(v.area for v in mq)[-1]<m0.area*.97: n[3]+=1;new.append(g);continue
    lost=m0.intersection(ch.buffer(9)).difference(m)
    if any(r['l'].length>4 and substring(r['l'],2.6,r['l'].length-2.6).buffer(r['w']*.42,cap_style=2).intersection(lost).area>.8 for r in(RQ[t] for t in _RT.query(lost,'dwithin',distance=5))): n[4]+=1;new.append(g);print('would cut a lane',round(mid.x),round(mid.y));continue
    S['m'][k][i]=max(mq,key=lambda v:v.area);_Y[yi]['g']=y if y.geom_type=='Polygon' else max(_pp(y),key=lambda v:v.area);n[0]+=1;new.append(ch);z263.append([round(mid.x,1),round(mid.y,1)])
S['mo'][:]=new;print('mouths straight',n[0],'too large',n[1],'no yard',n[2],'split',n[3]);json.dump(z263,open('/tmp/bt/z263.json','w'))
