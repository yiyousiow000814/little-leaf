# two lane ends by hand: 四条一巷 stops at the footpath it meets, 海滨大道二巷 stops square before the yard; one spike in a road edge
import shapely,shapely.ops
def _pp(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
def _end(nm,q,cut,R,side,tail):
    r=next(r for r in RD if r.get('n')==nm and not r.get('gone'));c=[v[:2] for v in r['l'].coords]
    if math.dist(c[0],q)<math.dist(c[-1],q): c=c[::-1]
    l=LineString(c);s=l.project(Point(cut));e=l.interpolate(s);b=l.interpolate(s-1.5);d=((e.x-b.x)/1.5,(e.y-b.y)/1.5);h=r['w']/2;C=e.buffer(R)
    back=Polygon([(e.x-d[1]*40,e.y+d[0]*40),(e.x+d[1]*40,e.y-d[0]*40),(e.x+d[1]*40-d[0]*40,e.y-d[0]*40-d[1]*40),(e.x-d[1]*40-d[0]*40,e.y+d[0]*40-d[1]*40)])
    st=shapely.ops.substring(l,s-R-3,s);m=st.buffer(h,cap_style=2).intersection(C);far=LineString([e,(e.x+d[0]*side,e.y+d[1]*side)]);wd=unary_union([st.buffer(h+side,cap_style=2)]+([far.buffer(h+side,cap_style=2)] if side and tail else [])).intersection(C)
    k,i=min(((k,i) for k,v in S['m'].items() for i,g in enumerate(v) if g.intersects(m)),key=lambda t:-S['m'][t[0]][t[1]].intersection(m).area);g=S['m'][k][i];g=unary_union([g.difference(C).buffer(.01),m.buffer(.01)]);S['m'][k][i]=max(_pp(g),key=lambda v:v.area)
    W0=[j for j,g in enumerate(S['w']) if g.intersects(C)];o=unary_union([S['w'][j] for j in W0]);inn=wd.difference(m).difference(unary_union([b['g'] for b in BL if b['g'].intersects(C)]))
    n=unary_union([o.difference(C).buffer(.01),inn.buffer(.01)]).buffer(-.005).difference(S['m'][k][i]);S['w'][:]=[g for j,g in enumerate(S['w']) if j not in set(W0)]+_pp(n,.4)
    for kk in('ed','mo','bo','pa'):
        z=[]
        for g in S[kk]:
            if g.intersects(C): x=g.difference(C);z+=[v for v in getattr(x,'geoms',[x]) if v.geom_type=='LineString' and v.length>.3]
            else: z.append(g)
        S[kk][:]=z
    S['bo'].append(LineString([(e.x-d[1]*h,e.y+d[0]*h),(e.x+d[1]*h,e.y-d[0]*h)]))
    for t in(1,-1): S['ed'].append(LineString([(e.x-d[1]*h*t-d[0]*v,e.y+d[0]*h*t-d[1]*v) for v in(0,R-.2)]))
    print('end',nm,round(e.x,1),round(e.y,1));return r,l,s
r,l,s=_end('四条一巷',(24186,6599),(24183.4,6595.0),7,1.3,False)
al=next(q for q in RD if not q.get('gone') and q['c']=='alley' and q['l'].distance(Point(24150,6597.2))<1);r['l']=LineString(list(shapely.ops.substring(l,0,s).coords)+[al['l'].interpolate(al['l'].project(l.interpolate(s))).coords[0]])
z=al['l'].intersection(Point(24185,6597).buffer(14)).buffer(al['w']/2,cap_style=2);z=z.difference(unary_union([g for v in S['m'].values() for g in v if g.intersects(z)]));u=[i for i,g in enumerate(S['f']) if g.intersects(z)];S['f'][:]=[g for i,g in enumerate(S['f']) if i not in set(u)]+_pp(unary_union([S['f'][i].buffer(.02) for i in u]+[z.buffer(.02)]).buffer(-.02),.3)
_end('海滨大道二巷',(25051,10052),(25050.6,10055.0),7,1.2,True)
C=Point(4262,11478).buffer(7)
for k,v in S['m'].items():
    for i,g in enumerate(v):
        if g.intersects(C):
            x=g.intersection(C.buffer(4));y=x.buffer(-1.2).buffer(1.2);t=x.difference(y.buffer(.02)).intersection(C);t=[q for q in _pp(t,.02) if q.area<2]
            if t: v[i]=max(_pp(g.difference(unary_union(t).buffer(.02))),key=lambda q:q.area);print('spike',[round(q.area,2) for q in t])
a,b=(4264.0,11475.36),(4266.3,11472.68);C=Point(4265.3,11474.4).buffer(1);n=0
for i,g in enumerate(list(S['ed'])):
    if g.intersects(C):
        if g.length<2.6: S['ed'][i]=LineString([a,b]);n+=1
        else: S['ed'][i]=max((q for q in getattr(g.difference(LineString([a,(4265.6,11474.0)]).buffer(.6,cap_style=2)),'geoms',[g]) if q.geom_type=='LineString'),key=lambda q:q.length)
print('edge',n);t=Polygon([a,b,(4267.4,11473.2),(4265.6,11475.6),(4264.2,11475.6)])
for k,v in S['m'].items():
    for i,g in enumerate(v):
        if k==3 and 1800<g.area<2000 and g.intersects(t): v[i]=max(_pp(unary_union([g,t])),key=lambda q:q.area);print('fill',k)
