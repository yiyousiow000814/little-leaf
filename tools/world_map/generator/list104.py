# plots that kept the outline of a house taken down become one lawn; lawns go on into the inner corner of an L-shaped house
from shapely.ops import unary_union as _u4
from shapely.strtree import STRtree as _S4
_A4=[a for a in AR if a.get('g') is not None];_B4=[b['g'] for b in BL if b['g'].area>28];_bt4=_S4(_B4)
_O4=[b['g'] for b in BL]+[g for v in S['m'].values() for g in v]+list(S['w'])+list(S['f'])+[a['g'] for a in _A4 if a.get('yd') or a['k'] in('plaza','parking','gravelc','deck','pkwalk','water','pond','park','court','yard','bay')]
from shapely.affinity import rotate as _r4
_O4+=[_r4(box(m['x']-m['w']/2,m['y']-m['d']/2,m['x']+m['w']/2,m['y']+m['d']/2),math.degrees(m['a'])) for m in W['marks'] if m.get('t') in('pug','ptw') and 'd' in m]
_t4=_S4(_O4);_gh4=[];_n4=0
for a in _A4:
    if not a.get('yd') or '院' not in (a.get('t') or '') or a['t'] in('晾陶罐的院子','骆驼院'): continue
    g=a['g'].buffer(0);h=g.convex_hull.buffer(1)
    f=h.difference(_u4([_O4[int(i)].buffer(.02) for i in _t4.query(h,predicate='intersects')]+[g.buffer(.02)])).buffer(-1.6,join_style=2).buffer(1.6,join_style=2,mitre_limit=2.5)
    for u in getattr(f,'geoms',[f]):
        if u.area<12: continue
        r=u.buffer(.6).boundary.intersection(g.buffer(.15)).length/u.length
        nb=u.buffer(.6).boundary.intersection(_u4([_B4[int(i)].buffer(.15) for i in _bt4.query(u.buffer(1),predicate='intersects')]+[Point(0,0)])).length/u.length
        wl=min(u.centroid.distance(Point(q)) for q in ((8762,6721),(9068,7394)))<9
        if u.area>60 and (wl or r>.42 and nb<.1 and not len(_bt4.query(g,predicate='dwithin',distance=.8))): _gh4.append((a,u))
        elif r+nb>.85 and r>.2: a['g']=_u4([a['g'],u.buffer(.12)]).buffer(.45,join_style=2).buffer(-.45,join_style=2);_n4+=1
print('corners filled',_n4,'house outlines',[(round(u.centroid.x),round(u.centroid.y),round(u.area),a['t']) for a,u in _gh4])
for a,u in _gh4:
    m=_u4([a['g'],u]).buffer(1.3,join_style=2).buffer(-1.3,join_style=2)
    z=m.difference(_u4([_O4[int(i)] for i in _t4.query(m,predicate='intersects') if _O4[int(i)] is not a['g'] and _O4[int(i)].intersection(a['g']).area<.5*a['g'].area]+[Point(0,0)]))
    a['g']=max(getattr(z,'geoms',[z]),key=lambda q:q.area);a['t']='街边的小草地';a['d']='拆了旧屋，留给邻居们坐一坐。'
    i4=u.buffer(1.4).union(a['g'].buffer(-.6));n=[]
    for l in LN:
        if l['k'] in('hedge','fence','lowwall') and l['l'].intersects(i4):
            d=l['l'].difference(i4);n+=[{**l,'l':q} for q in getattr(d,'geoms',[d]) if q.geom_type=='LineString' and q.length>2.5]
        else: n.append(l)
    LN[:]=n
    c=u.centroid;PT.append(('bench',round(c.x-2.2,1),round(c.y,1),0,1));PT.append(('round',round(c.x+2.5,1),round(c.y-1.5,1),.7,.9));PT.append(('flowerbed',round(c.x+.5,1),round(c.y+3,1),.2,.9))
_st4=[a for a in AR if a.get('g') is not None and a['g'].area<6 and any(a['g'].distance(u)<2.5 for _,u in _gh4)];print('door steps',[(a['k'],round(a['g'].area,1),round(a['g'].centroid.x),round(a['g'].centroid.y)) for a in _st4])
_is4={id(a) for a in _st4 if a['k'] in('pkwalk','step','plot','stoop','walk')};AR[:]=[a for a in AR if id(a) not in _is4]
for a in AR:
    if a.get('t')=='北门大街 35 号的后院': a['t']='城墙边的小菜园'
    if a.get('t')=='灯光街 52 号的后院': a['t']='路口的小花园'
AR[:]=[a for a in AR if not(a.get('t')=='椰风路 73 号的院子' and a['g'].area<10)]
print('street bits',[ (k,round(g.area,1),round(g.centroid.x),round(g.centroid.y)) for k,L in [('w',S['w']),('f',S['f'])] for g in L if g.area<8 and any(g.distance(u)<3 for _,u in _gh4)], [ (r['c'],round(r['l'].length),r['w']) for r in RD if r['l'].length<12 and any(r['l'].distance(u)<3 for _,u in _gh4)])
# sidings that stopped a metre or two beside the main line run into it
_rt4=_S4([r['l'] for r in W['rails']]);_sw=[]
for i,r in enumerate(W['rails']):
    if r['l'].length<60 or not r.get('sd'): continue
    for e in (0,-1):
        c=[tuple(q) for q in r['l'].coords];p=Point(c[e][:2]);best=None
        for j in _rt4.query(p,predicate='dwithin',distance=2.6):
            l=W['rails'][int(j)]['l'];s=l.project(p)
            if int(j)!=i and 3<s<l.length-3 and (best is None or l.distance(p)<best[0]): best=(l.distance(p),l)
        if not best or best[0]<.05: continue
        q=best[1].interpolate(best[1].project(p));dx,dy=q.x-p.x,q.y-p.y;L=r['l'].length;l0=LineString([k[:2] for k in c]);D=45
        import numpy as _np
        s0=[l0.project(Point(k[:2])) for k in c];ss=sorted(set([round(v,3) for v in s0]+[float(v) for v in (_np.arange(0,D+1,5) if e==0 else L-_np.arange(0,D+1,5))]));n=[]
        for s in ss:
            k=l0.interpolate(s);t=max(0,1-(s if e==0 else L-s)/D);f=t*t*(3-2*t);n.append((k.x+dx*f,k.y+dy*f))
        r['l']=LineString(n);_sw.append((i,e,round(best[0],2)))
print('sidings joined',_sw)
for i,r in enumerate(W['rails']):          # banks and cuttings only where rails still lie
    for k in('bk','cu'):
        if r.get(k):
            n=[]
            for u in r[k]:
                x=u.intersection(r['l'].buffer(2.5));P=[v for v in getattr(x,'geoms',[x]) if v.geom_type=='LineString' and v.length>4]
                if u.length-sum(v.length for v in P)>6: print('bank cut',i,k,round(u.centroid.x),round(u.centroid.y),round(u.length),round(sum(v.length for v in P)))
                n+=P
            r[k]=n
for a in AR:                               # the lawn closes over the spike that was cut off the yard
    if a['k']=='park' and a['g'].distance(Point(8472,15757))<3:
        z=box(8462,15745,8482,15775).difference(_u4([q['g'].buffer(.05) for q in AR if q is not a and q.get('g') is not None and q['g'].distance(Point(8472,15760))<14 and q['k']!='walk']+[b['g'].buffer(.3) for b in BL if b['g'].distance(Point(8472,15760))<14]))
        w=a['g'].buffer(1.3).buffer(-1.3).intersection(z);a['g']=_u4([a['g'],w]).buffer(.03);print('park closed',round(w.area),a['g'].geom_type)
for l in LN:
    if l['l'].distance(Point(8471,15758))<3: print('line at spike',l['k'],round(l['l'].length),[tuple(map(round,q)) for q in l['l'].coords])
for a in AR:
    if a.get('t')=='椰影岛 9 号的院子' and a['g'].distance(Point(8471,15768))<8:
        o=a['g'].difference(box(8468,15764,8474.4,15773.6));a['g']=max(getattr(o,'geoms',[o]),key=lambda q:q.area);print('nub',round(a['g'].area))
