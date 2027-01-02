# the last places where the paving changes in the middle of a road: small pieces take the paving of their neighbour, a row of flush stones lies where two streets with different paving meet
import shapely
_z=STRtree([Point(t[1:3]) for t in PT if t[0].startswith('zebra')]);Z=[];n=0
def _at(k,x,y): return min(((g.distance(Point(x,y)),i) for i,g in enumerate(S['m'][k])),default=(9,0))
for a,b,x,y in((3,4,8429.9,6830.8),(1,5,16878.6,7990.0),(4,3,8859,6786),(4,3,8869,7421)):
    d,i=_at(a,x,y);e,j=_at(b,x,y)
    if d>1 or e>1: print('no piece',x,y,d,e);continue
    g=S['m'][a].pop(i);h=S['m'][b].pop(j);u=unary_union([g.buffer(.02),h.buffer(.02)]).buffer(-.02)
    S['m'][b]+=[v for v in getattr(u,'geoms',[u]) if v.geom_type=='Polygon'];n+=1;Z.append([x,y,7])
d,i=_at(1,21335.6,7885.2);e,j=_at(5,21335.6,7885.2);l=S['m'][1][i].buffer(.06).intersection(S['m'][5][j].boundary);l=shapely.line_merge(l) if l.geom_type=='MultiLineString' else l
q=[v.simplify(.05) for v in getattr(l,'geoms',[l]) if v.geom_type=='LineString' and v.length>2 and v.distance(Point(21335.6,7885.2))<1];print('sill',[round(v.length) for v in q],[type(b).__name__ for b in S['bo'][:2]]);S['bo']+=q;Z.append([21335.6,7885.2,7])
print('pieces',n);json.dump(Z,open('/tmp/bt/z249.json','w'))
def _pl(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
def _merge(a,i,b,x,y):
    g=S['m'][a].pop(i);js=[j for j,h in enumerate(S['m'][b]) if h.distance(g)<.03];u=unary_union([g.buffer(.02)]+[S['m'][b][j].buffer(.02) for j in js]).buffer(-.02);S['m'][b]=[h for j,h in enumerate(S['m'][b]) if j not in set(js)]+_pl(u)
for a,b,x,y in((5,1,12262.1,6764.1),(5,3,4256.2,11497)):
    d,i=_at(a,x,y)
    if d<1: print('piece',a,b,round(S['m'][a][i].area));_merge(a,i,b,x,y);Z.append([x,y,7])
for a,b,x,y in((1,2,14008.1,10794.3),(1,3,14183.7,10731.9)):               # the change of paving is moved to one straight row of stones across the road
    p=Point(x,y);d,i=_at(a,x,y);e,j=_at(b,x,y);A=S['m'][a][i];B=S['m'][b][j];r=min((r for r in RD if not r.get('gone') and r['c']!='ghost' and r['w']>3.5),key=lambda r:r['l'].distance(p));near=[g for g in S['bo'] if g.distance(p)<9 and g.length>2.5 and g.intersects(A.buffer(.3).union(B.buffer(.3)))]
    s=near[0].centroid if near else p;c=r['l'].interpolate(r['l'].project(s));v=r['l'].project(c);q0,q1=r['l'].interpolate(v-1),r['l'].interpolate(v+1);h=math.dist(q0.coords[0],q1.coords[0]);ux,uy=(q1.x-q0.x)/h,(q1.y-q0.y)/h
    U=unary_union([A.buffer(.02),B.buffer(.02)]);D=c.buffer(13);hs=[Polygon([(c.x-uy*30,c.y+ux*30),(c.x+uy*30,c.y-ux*30),(c.x+uy*30+k*ux*40,c.y-ux*30+k*uy*40),(c.x-uy*30+k*ux*40,c.y+ux*30+k*uy*40)]) for k in(1,-1)];L=U.intersection(D);L=max(_pl(L),key=lambda g:g.area)
    if A.intersection(L).intersection(hs[0]).area/(1+L.intersection(hs[0]).area)<A.intersection(L).intersection(hs[1]).area/(1+L.intersection(hs[1]).area): hs=hs[::-1]
    na=unary_union([A.difference(L),L.intersection(hs[0]).buffer(.01)]);nb=unary_union([B.difference(L),L.intersection(hs[1]).buffer(.01)]).difference(na)
    S['m'][a][i:i+1]=_pl(na.buffer(.02).buffer(-.02),.3);j=[k for k,g in enumerate(S['m'][b]) if g is B][0];S['m'][b][j:j+1]=_pl(nb.buffer(.02).buffer(-.02),.3)
    ln=LineString([(c.x-uy*30,c.y+ux*30),(c.x+uy*30,c.y-ux*30)]).intersection(L);ln=max(getattr(ln,'geoms',[ln]),key=lambda g:-g.distance(c));dr={id(g) for g in near};S['bo'][:]=[g for g in S['bo'] if id(g) not in dr]+[ln];print('row moved',round(c.x),round(c.y),round(ln.length,1),'old rows',len(near),[len(_pl(na)),len(_pl(nb))]);Z.append([round(c.x,1),round(c.y,1),7])
_bt=STRtree(S['bo']);nn=0                                                   # 小叶镇: one tone of asphalt wherever no row of stones lies between
for rnd in range(4):
    _tt=time.time() if 'time' in globals() else 0
    big=max(range(len(S['m'][4])),key=lambda i:S['m'][4][i].area);G=S['m'][4][big];shapely.prepare(G);hit=[]
    for i,g in enumerate(S['m'][3]):
        if not G.dwithin(g,.05): continue
        s=shapely.clip_by_rect(G,*g.buffer(1).bounds).buffer(.12).intersection(g.boundary);s=shapely.line_merge(s) if s.geom_type=='MultiLineString' else s
        for q in getattr(s,'geoms',[s]):
            if q.geom_type=='LineString' and q.length>2.5 and not any(S['bo'][int(k)].intersection(q.buffer(.7)).length>.5*q.length for k in _bt.query(q.buffer(.6),predicate='intersects')): hit.append(i);break
    if not hit: break
    nn+=len(hit);u=unary_union([G.buffer(.02)]+[S['m'][3][i].buffer(.02) for i in hit]).buffer(-.02);S['m'][3]=[g for i,g in enumerate(S['m'][3]) if i not in set(hit)];S['m'][4]=[g for i,g in enumerate(S['m'][4]) if i!=big]+_pl(u)
_big=max(S['m'][4],key=lambda g:g.area);_q=[]
for g in S['bo']:
    if g.length<2 or g.distance(Point(8800,7000))>1500: continue
    z=g.buffer(.3)
    if shapely.clip_by_rect(_big,*z.buffer(1).bounds).buffer(.02).intersection(z).area>.98*z.area: _q.append(g)
_ds={id(g) for g in _q};S['bo'][:]=[g for g in S['bo'] if id(g) not in _ds]
print('one tone',nn,round(_big.area),'rows inside one tone out',len(_q));json.dump(Z,open('/tmp/bt/z249.json','w'))
