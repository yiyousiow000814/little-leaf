# piers: the landward end fits the pavement, road or quay it starts from, and is open there (2026-12-27)
import shapely,math,numpy as np
from collections import Counter
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union,linemerge,nearest_points
_pp=lambda g,a=0:[q for q in getattr(g,"geoms",[g]) if q.geom_type=="Polygon" and q.area>a]
_t=open('/tmp/h/export.py').read();_i=_t.index('def _gt(a):');_l=_t[_i:].split('\n');_k=next(k for k,z in enumerate(_l) if k and z and not z.startswith(' '))
exec('\n'.join(_l[:_k]),globals())
_W=S['w']+[u for v in S['m'].values() for u in v];_WT=shapely.STRtree(_W);_fT=shapely.STRtree(S['f'])
_q=[a['g'] for a in AR if a['k'] in('quay','plaza') and not a.get('dk')];_qT=shapely.STRtree(_q);_hs=[b['g'] for b in BL];_hT=shapely.STRtree(_hs)
pc=Counter()
_dk=unary_union([a['g'] for a in AR if a.get('dk')]);_wT=shapely.STRtree(S['w'])
def _keep(R,g):   # the strip a passing road and its pavements need
    o=[]
    for r in RD:
        l=r['l']
        if r.get('gone') or r['c'] in('ghost','path','trail') or l.length<12 or l.distance(R)>8: continue
        c=[Point(q[:2]) for q in(l.coords[0],l.coords[-1])]
        if any(_dk.distance(q)<1.2 for q in c) and l.length<60: continue
        z=l.intersection(R.buffer(8))
        if z.is_empty: continue
        for v in getattr(z,'geoms',[z]):
            if v.geom_type!='LineString' or v.length<2: continue
            # an end that runs into the pier is no passing road
            if any(_dk.distance(q)<1.2 and v.distance(q)<.1 for q in c): v=v.difference(_dk.buffer(3))
            for x in getattr(v,'geoms',[v]):
                if x.geom_type!='LineString' or x.length<2: continue
                for sd in(1,-1):
                    h=r['w']/2+.1;t=[x.interpolate(x.length*f) for f in(.15,.3,.5,.7,.85)];y=x.parallel_offset(h+.8,'left' if sd>0 else 'right') if 0 else None
                    k=0
                    for f in(.15,.3,.5,.7,.85):
                        p0=x.interpolate(x.length*f);p1=x.interpolate(min(x.length,x.length*f+.5));d=math.hypot(p1.x-p0.x,p1.y-p0.y) or 1;q=Point(p0.x-sd*(p1.y-p0.y)/d*(h+.9),p0.y+sd*(p1.x-p0.x)/d*(h+.9))
                        k+=len(_wT.query(q,'intersects'))>0
                    o.append(x.buffer(sd*(h+(2. if k>=2 else 0)),single_sided=True))
    return unary_union(o) if o else Point(0,0).buffer(.01)
for a in AR:
    if not a.get('dk'): continue
    g=a['g'];g0=g;arms=[list(z) for z in a['dk'][2]];m=arms[0];w=m[0]/2;A=np.array(m[1:3]);B=np.array(m[3:5]);u=(A-B)/(np.hypot(*(A-B)) or 1);n=np.array([-u[1],u[0]])
    P=Point(*A);R=P.buffer(max(16,m[0]*1.6))
    ob=[_W[int(i)].intersection(R) for i in _WT.query(R,'intersects')]+[_q[int(i)].intersection(R) for i in _qT.query(R,'intersects')]
    hs=[_hs[int(i)].buffer(.5,join_style=2) for i in _hT.query(g.buffer(1),'intersects') if _hs[int(i)].intersection(g).area<.5*_hs[int(i)].area]
    OB=unary_union(ob) if ob else Point(0,0).buffer(.01);WY=unary_union([_W[int(i)].intersection(R) for i in _WT.query(R,'intersects')] or [Point(0,0).buffer(.01)]);KO=_keep(R,g);QQ=unary_union([_q[int(i)].intersection(R) for i in _qT.query(R,'intersects') if _q[int(i)].area>1500 and _q[int(i)].intersection(g).area>.35*m[0]*2] or [Point(0,0).buffer(.01)])
    # too short of the pavement: carry it on, if the whole width meets something within 6 m
    end=[A+n*t for t in(-w,-w/2,0,w/2,w)];hit=[]
    if ob and not WY.intersects(P.buffer(.3)):
        for e in end:
            z=LineString([e-u*.5,e+u*10]).intersection(WY);hit.append(None if z.is_empty else z.distance(Point(*(e-u*.5)))-.5)
        if all(h is not None for h in hit) and max(hit)>.15:
            t=max(hit)+.3;x=Polygon([A-n*w-u*.3,A+n*w-u*.3,A+n*w+u*t,A-n*w+u*t]);bl=[_hs[int(i)] for i in _hT.query(x,'intersects')]
            if not bl: g=unary_union([g,x]).buffer(.01,join_style=2);m[1:3]=[float(v) for v in A+u*t];pc['carried on to the pavement']+=1
    c=g.difference(unary_union([KO,QQ]+hs));p=max(_pp(c,1) or [None],key=lambda q:q.area if q is not None else 0)
    if p is None or p.area<.6*g.area: pc['left as it was']+=1;print('  pier not cut',a.get('t'),round(A[0]),round(A[1]));p=g;c=g
    p=p.buffer(-.15,join_style=2).buffer(.15,join_style=2);p=max(_pp(p),key=lambda q:q.area)
    if g0.difference(p).area>.3: pc['cut at the edge']+=1
    a['g']=p;a['dk']=[a['dk'][0],a['dk'][1],arms]+list(a['dk'][3:])
    pl=a['dk'][4];pl=[v for i in range(0,len(pl),2) if p.distance(Point(pl[i],pl[i+1]))<.6 for v in pl[i:i+2]];a['dk'][4]=pl
    a.pop('_gt',None);old=_gt(a) or [];sh=p.exterior.intersection(unary_union([OB,KO]).buffer(.25)).intersection(R)
    sh=linemerge(sh) if sh.geom_type=='MultiLineString' else sh
    sh=[z for z in getattr(sh,'geoms',[sh]) if z.geom_type=='LineString' and z.length>1.2]
    near=[z for z in sh if z.distance(P)<max(9,w*2)]
    lines_=[]
    for z in sorted(near,key=lambda z:-z.length)[:1]: lines_.append([round(v,1) for q in z.simplify(.05).coords for v in q[:2]])
    # a path that ends at the pier opens it too
    if not lines_:
        f=[S['f'][int(i)].buffer(.4) for i in _fT.query(P.buffer(w+2),'intersects')]
        if f:
            z=p.exterior.intersection(unary_union(f));z=linemerge(z) if z.geom_type=='MultiLineString' else z
            z=[q for q in getattr(z,'geoms',[z]) if q.geom_type=='LineString' and q.length>1.]
            if z: lines_.append([round(v,1) for q in max(z,key=lambda q:q.length).simplify(.05).coords for v in q[:2]])
    a['_gt']=lines_ or old;pc['open to the land' if a['_gt'] else 'closed']+=1
    if not a['_gt']: print('  closed',a.get('t'),round(A[0]),round(A[1]))
print('piers',dict(pc))
