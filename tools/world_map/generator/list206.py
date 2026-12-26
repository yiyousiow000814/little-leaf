# a road that meets a yard at its corner: the yard widens so the whole road end opens into it
import json,shapely,math
nc=0;rds=[r for r in RD if not r.get('gone') and r['c'] not in('track','alley','path','trail')]
T_=json.load(open('/tmp/bt/tip206.json'));Yk=('yard','court','court_d','asphalt','parking','quay','plaza','plaza_d','sandlot','snowlot','schoolyard','gravelc')
Ya=[a for a in AR if a['k'] in Yk];yT=STRtree([a['g'] for a in Ya]);ob=[b['g'] for b in BL]+[a['g'] for a in AR if a['k'] in('garden','jgarden','water','park','farm','pond','rice','platform') or a['k'][:2]=='dv']+S['w']+S['f'];oT=STRtree(ob);Ml=[u for v in S['m'].values() for u in v];mT=STRtree(Ml);n=0;Z=[]
for x,y,_ in T_:
    P=Point(x,y);J=[int(j) for j in yT.query(P,predicate='dwithin',distance=3.2)]
    if not J: continue
    a=min((Ya[j] for j in J),key=lambda a:a['g'].distance(P));m=unary_union([Ml[int(j)] for j in mT.query(P,predicate='dwithin',distance=.6)])
    if m.is_empty: continue
    rr=[r for r in rds if r['l'].distance(P)<5];ok=None
    for r in rr:
        for q0,q1 in((r['l'].coords[0],r['l'].coords[1]),(r['l'].coords[-1],r['l'].coords[-2])):
            if Point(q0).distance(P)<4.5: ok=(q0,q1)
    if ok:
        (ax,ay),(bx,by)=ok[0][:2],ok[1][:2];dd=math.hypot(ax-bx,ay-by);ux,uy=(ax-bx)/dd,(ay-by)/dd;hw=m.boundary.distance(Point(ax-ux*1.2,ay-uy*1.2)) if dd>1.3 else 0
        if 1.3<hw<4:
            cut=m.intersection(P.buffer(1.9)).difference(LineString([(ax-ux*3,ay-uy*3),(ax+ux*8,ay+uy*8)]).buffer(hw+.03,cap_style=2))
            if .05<cut.area<1.3 and cut.buffer(-.33).is_empty and min(w.distance(cut) for w in S['w'] if w.distance(P)<60 or w is S['w'][0])>.4:
                nc+=1
                for k in S['m']:
                    for i,u in enumerate(S['m'][k]):
                        if u.intersects(cut): z=u.difference(cut.buffer(.01));S['m'][k][i]=max(getattr(z,'geoms',[z]),key=lambda g:g.area)
                m=m.difference(cut.buffer(.01))
    m=max(getattr(m,'geoms',[m]),key=lambda g:g.area) if m.geom_type!='MultiPolygon' else m;tip=m.intersection(P.buffer(2.2));e=a['g'].intersection(P.buffer(6.5));h=unary_union([tip,e]).convex_hull.difference(m.buffer(.02))
    h=h.difference(unary_union([ob[int(j)] for j in oT.query(h,predicate='intersects')]).buffer(.05)) if len(oT.query(h,predicate='intersects')) else h
    add_=h.difference(a['g']).buffer(-.12).buffer(.14);add_=unary_union([z for z in getattr(add_,'geoms',[add_]) if z.area>.25])
    if add_.is_empty or add_.area>22: continue
    g=unary_union([a['g'].buffer(.03),add_.buffer(.03)]).buffer(-.03);g=max(getattr(g,'geoms',[g]),key=lambda z:z.area);g=g.buffer(.5).buffer(-1).buffer(.5) if 0 else g;D3=P.buffer(3.4);v=unary_union([g,m]).buffer(.7).buffer(-.7).intersection(D3).difference(m.buffer(.01)).difference(unary_union([ob[int(j)] for j in oT.query(D3,predicate='intersects')]+[Point(0,0)]).buffer(.05));g=unary_union([g.buffer(.02),v.buffer(.02)]).buffer(-.02).buffer(-.3).buffer(.3);g=max(getattr(g,'geoms',[g]),key=lambda z:z.area);a['g']=g;n+=1
    mo_=[l for l in S['mo'] if l.distance(P)<7];c=m.boundary.intersection(g.buffer(.12)).intersection(P.buffer(5))
    if mo_: c=c.difference(unary_union(mo_).buffer(.35))
    c=shapely.ops.linemerge(c) if c.geom_type=='MultiLineString' else c;S['mo']+=[z for z in getattr(c,'geoms',[c]) if z.geom_type=='LineString' and z.length>.5]
    S['ed'][:]=[z for l in S['ed'] for z in ((lambda k:[u for u in getattr(k,'geoms',[k]) if u.geom_type=='LineString' and u.length>.3])(l.difference(g.buffer(.12))) if l.distance(P)<6 else [l])];Z.append([x,y,14])
print('widened',n,'nubs',nc);json.dump(Z,open('/tmp/x/z206.json','w'))
