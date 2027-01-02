for b in BL: b.pop('_o',None)
# corners: where the round kerb touches the corner of a house, the kerb swings out, so that one can walk round the corner
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
_KM=[(m,i) for m in S['m'] for i in range(len(S['m'][m]))];_MT=STRtree([S['m'][m][i] for m,i in _KM]);_WT=STRtree(S['w']);_FT=STRtree(S['f']);_ob=[b for b in BL if b.get('k') not in('footbridge','arcade','canopy','castlegate','silo','greenhouse')];_OT=STRtree([b['g'] for b in _ob])
_rl=[r for r in RD if not r.get('gone') and r['c'] in('street','main','lane')];_rt=STRtree([r['l'] for r in _rl]);_rail=unary_union([r['l'].buffer(1.9) for r in W['rails']]) if 0 else None;_RT=STRtree([r['l'] for r in W['rails']])
from shapely import clip_by_rect as _cr
def _cl(gs,z): b=z.bounds;return unary_union([_cr(q,*b) for q in gs])
_zp=[p for p in PT if p[0].startswith('zeb')];_ZT=STRtree([Point(p[1:3]) for p in _zp]);C=1.25;_pc=[]
for b in _ob:
    g=b['g'];k=_MT.query(g,predicate='dwithin',distance=.95)
    if not len(k) or len(_WT.query(g,predicate='dwithin',distance=1.0))==0: continue
    h=g.buffer(C,quad_segs=8);m=_cl([_MT.geometries[int(i)] for i in k],h);x=m.intersection(h)
    for u in getattr(x,'geoms',[x]):
        if u.geom_type!='Polygon' or u.area<.05 or u.area>6: continue
        c=u.centroid
        w=_cl([S['w'][int(i)] for i in _WT.query(u,predicate='dwithin',distance=1.5)],u.buffer(2))
        if w.is_empty or w.intersection(u.buffer(1.2)).area<.5: continue
        if len({id(_rl[int(j)]) for j in _rt.query(c,predicate='dwithin',distance=11)})<2: continue      # only at a corner of two streets
        if len(_RT.query(u,predicate='dwithin',distance=2)): continue
        if min((_rl[int(j)]['l'].distance(u)-_rl[int(j)]['w']/2 for j in _rt.query(c,predicate='dwithin',distance=11)))<-.5: continue
        _pc.append((u,g))
print('corners too tight',len(_pc))
_n=0
if _pc:
    U=unary_union([u.buffer(.02) for u,_ in _pc]);B=[]
    for u in getattr(U,'geoms',[U]):
        z=u.centroid.buffer(max(6,u.length/2+3));k=[int(i) for i in _WT.query(z)];w=unary_union([_cl([S['w'][i] for i in k],z).intersection(z),u]);h=unary_union([_ob[int(i)]['g'] for i in _OT.query(z)]);t=unary_union([w,h.intersection(z)]);cl=t.buffer(2.2).buffer(-2.2).intersection(u.buffer(2.2));m=_cl([_MT.geometries[int(i)] for i in _MT.query(z)],z);p=unary_union([u,cl.intersection(m)]);core=unary_union([_rl[int(j)]['l'].intersection(z.buffer(9)).buffer(_rl[int(j)]['w']/2-.04,cap_style=2) for j in _rt.query(z)]);p=p.difference(core).buffer(-.12).buffer(.12)
        # the new kerb runs in one curve: knobs are shaved off, notches filled
        for _ in range(2):
            cw=m.difference(p.buffer(.02));p=p.difference(cw.buffer(2.6).buffer(-2.6));t2=unary_union([t.difference(u),p])
            fl=t2.buffer(1.6).buffer(-1.6).intersection(m).intersection(u.buffer(3.2));p=unary_union([p,fl]).buffer(-.05).buffer(.05)
        if p.is_empty: continue
        p=max(getattr(p,'geoms',[p]),key=lambda q:q.area)
        if p.area<8: B.append(p)
    BT=STRtree(B);A=unary_union([p.buffer(.03) for p in B])
    for m in S['m']:
        o=[]
        for g in S['m'][m]:
            k=BT.query(g,predicate='intersects')
            if len(k): g=g.difference(unary_union([B[int(i)] for i in k]).buffer(.01));_n+=len(k)
            o+=[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>.1]
        S['m'][m][:]=o
    hit=sorted({int(i) for p in B for i in _WT.query(p,predicate='dwithin',distance=.12)})
    _em=[_m for m in S['m'] for _m in S['m'][m]];_eT=STRtree(_em)
    raw=unary_union([p.buffer(.07) for p in B]+[S['w'][i].buffer(.07) for i in hit]).buffer(-.07)
    hs=STRtree([b['g'] for b in _ob])
    S['w'][:]=[g for i,g in enumerate(S['w']) if i not in set(hit)]+[g for g in getattr(raw,'geoms',[raw])]
    for k in('ed','bo','mo'):
        o=[]
        for l in S[k]:
            q=BT.query(l,predicate='dwithin',distance=.12)
            if len(q): l=l.difference(unary_union([B[int(i)] for i in q]).buffer(.13))
            o+=[v for v in getattr(l,'geoms',[l]) if v.geom_type=='LineString' and v.length>.05]
        S[k][:]=o
    ne=0
    for p in B:
        e=p.boundary.intersection(_cl([_em[int(i)] for i in _eT.query(p,predicate='dwithin',distance=.2)],p.buffer(1)).buffer(.08));e=linemerge(e) if e.geom_type in('MultiLineString',) else unary_union([v for v in getattr(e,'geoms',[e]) if v.geom_type=='LineString']) if e.geom_type=='GeometryCollection' else e
        if e.geom_type=='MultiLineString': e=linemerge(e)
        for v in getattr(e,'geoms',[e]):
            if v.geom_type=='LineString' and v.length>.2: S['ed'].append(v);ne+=1
    print('corners widened',len(B),round(sum(p.area for p in B)),'kerb',ne);B136=[(round(p.centroid.x),round(p.centroid.y),round(p.area,1)) for p in B];import json;json.dump(B136,open('/tmp/bt/b136.json','w'))
    gr=[];gp=STRtree([Point(p[1:3]) for p in PT if p[0]=='grate']);
    _x=[i for i,p in enumerate(PT) if p[0]=='grate' and len(BT.query(Point(p[1:3]),predicate='intersects'))];PT[:]=[p for i,p in enumerate(PT) if i not in set(_x)];print('gratings off',len(_x))
