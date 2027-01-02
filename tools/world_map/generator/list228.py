# the pavement goes on for more than half a metre beyond the yellow strip of every crossing
import shapely, math
_w0=list(S['w']);wt=STRtree(_w0);M_=[(k,i) for k in S['m'] for i in range(len(S['m'][k]))];G_=[S['m'][k][i] for k,i in M_];mt=STRtree(G_);bt=STRtree([b['g'] for b in BL]);ft=STRtree(S['f'])
ZE=[(t[1]+e*int(t[0][3:])*t[4]/2*math.cos(t[3]),t[2]+e*int(t[0][3:])*t[4]/2*math.sin(t[3]),math.cos(t[3])*e,math.sin(t[3])*e) for t in PT if t[0].startswith('zeb') for e in(1,-1)];zt=STRtree([Point(z[:2]) for z in ZE])
MM={};WW={};Zs=[];sk=0
for t in PT:
    if t[0]!='tactile': continue
    q=Point(t[1],t[2]);j=zt.query_nearest(q)[0]
    if zt.geometries[j].distance(q)>1.6: continue
    _x,_y,c,s=ZE[int(j)];rc=lambda a,b,w:Polygon([(t[1]+c*u-s*v,t[2]+s*u+c*v) for u,v in((a,-w),(b,-w),(b,w),(a,w))])
    r=rc(-.6,.6,1.9);J=[int(i) for i in wt.query(r,predicate='intersects')];cov=sum(S['w'][i].intersection(r).area for i in J)/r.area
    if cov>.96: continue
    p=rc(-.72,1.5,2.7).buffer(-.5).buffer(.5);p=p.union(rc(-.72,.3,2.7))
    for i in bt.query(p,predicate='intersects'): p=p.difference(bt.geometries[int(i)].buffer(.1,join_style=2))
    front=rc(-.72,1.5,1.95)
    for i in mt.query(p,predicate='intersects'):
        i=int(i);g=MM.get(i,G_[i]);side=p.difference(front).intersection(g).buffer(0)
        p=p.difference(side.buffer(.02)) if side.area>.01 else p
        MM[i]=g.difference(p)
    if p.geom_type!='Polygon': p=max(p.geoms,key=lambda u:u.area)
    p=p.buffer(-.15).buffer(.15)
    if not J: J=[int(i) for i in wt.query(p.buffer(.5),predicate='intersects')]
    if p.is_empty: sk+=1;continue
    if not J: S['w'].append(p);Zs.append(p.buffer(.35));continue
    x0=max(J,key=lambda i:S['w'][i].intersection(p.buffer(.5)).area);WW[x0]=unary_union([WW.get(x0,S['w'][x0]),p.buffer(.03)]).buffer(.4).buffer(-.4).difference(unary_union([MM.get(int(i),G_[int(i)]) for i in mt.query(p.buffer(1.5),predicate='intersects')])) if S['w'][x0].area<4000 else unary_union([WW.get(x0,S['w'][x0]),p.buffer(.03)])
    Zs.append(p.buffer(.35))
def _pp(g): return [u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>.15]
new={k:[] for k in S['m']}
for x,(k,i) in enumerate(M_): new[k]+=_pp(MM[x]) if x in MM else [G_[x]]
for k in new: S['m'][k]=new[k]
S['w']=[u for x,g in enumerate(S['w']) for u in(_pp(WW[x]) if x in WW else [g])]
zz=STRtree(Zs);ed=[]
for l in S['ed']:
    J=zz.query(l,predicate='intersects')
    if not len(J): ed.append(l);continue
    q=l.difference(unary_union([Zs[int(j)] for j in J]));ed+=[u for u in getattr(q,'geoms',[q]) if u.geom_type=='LineString' and u.length>.25]
G2=[g for v in S['m'].values() for g in v];t2=STRtree(G2);w2=STRtree(S['w'])
for b in Zs:
    u=unary_union([G2[int(j)].buffer(.04,join_style=2) for j in t2.query(b,predicate='intersects')]).buffer(-.04,join_style=2);q=u.boundary.intersection(b.buffer(.03));q=shapely.line_merge(q) if q.geom_type=='MultiLineString' else q
    ed+=[v for v in getattr(q,'geoms',[q]) if v.geom_type=='LineString' and v.length>.3]
S['ed']=ed;print('pads',len(Zs),'left',sk);json.dump([[round(z.centroid.x,1),round(z.centroid.y,1),24] for z in Zs],open('/tmp/bt/z228.json','w'))
