# bus terminals: platforms with real edges, a zebra wherever people cross the bus lanes, a way out to the street, no loose ends on the asphalt
import math,shapely,numpy as np
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,nearest_points
from shapely.affinity import rotate,translate
from shapely.strtree import STRtree
from skimage.graph import MCP_Geometric
def ps(g): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>.2]
def rec(x,y,a,L,w): return translate(rotate(box(-L/2,-w/2,L/2,w/2),a,origin=(0,0),use_radians=True),x,y)
MOB={'lamp','round','redmaple','pine','birch','palm','sakura','signpost'};LOG=[];NEWZ=[]
HUB=[p for p in W['pois'] if '巴士总站' in (p.get('n') or '') or p.get('n')=='椰风转乘处']
for hub in HUB:
    q=Point(hub['x'],hub['y']);Y=min((a for a in AR if a['k']=='parking' and a['g'].area>1000),key=lambda a:a['g'].distance(q));g=max(ps(Y['g'].buffer(0)),key=lambda u:u.area);near=g.buffer(30)
    bl=[b for b in BL if b['g'].distance(g)<30];hall=next(b for b in bl if b.get('n')==hub['n']);sh=[b for b in bl if b['k']=='canopy' and '候车棚' in str(b.get('use')) and b['g'].intersects(g)];oth=[b for b in bl if b is not hall and b not in sh and b['g'].intersects(g)];rest=next((b for b in oth if '司机' in str(b.get('use'))),None)
    P=[(i,p) for i,p in enumerate(PT) if g.contains(Point(p[1:3]))];bay=unary_union([rec(p[1],p[2],p[3],13,3.7) for _,p in P if p[0]=='bayb'])
    old=[a for a in AR if a['k']=='pkwalk' and a['g'].intersection(g).area>.5*a['g'].area];poles=[Point(p[1:3]) for _,p in P if p[0]=='bs_pole'];isl=[a['g'] for a in AR if a['k']=='pkisle' and a['g'].intersects(g)];bg=unary_union([b['g'] for b in bl])
    XZ=None;use=str(hall.get('use'));ring='圆厅' in use
    # ground people stand on
    if ring: main=[unary_union([a['g'] for a in old]).buffer(.01)];sep=[]
    elif len(sh)>=2: 
        main=[hall['g'].buffer(2.3)];sep=[]
        for b in sh:
            r=list(b['g'].minimum_rotated_rectangle.exterior.coords);e=max(range(4),key=lambda i:math.dist(r[i],r[i+1]));a=math.atan2(r[e+1][1]-r[e][1],r[e+1][0]-r[e][0]);L=math.dist(r[e],r[e+1]);w=math.dist(r[(e+1)%4],r[(e+2)%4]);c=b['g'].centroid;sep.append(rec(c.x,c.y,a,L+7.6,w+.7).buffer(-1.2).buffer(1.2))
    else:
        u=unary_union([hall['g'].buffer(2.3)]+[b['g'].buffer(1) for b in sh]+[p.buffer(1.1) for p in poles])
        main=[(u.convex_hull if not sh else u.buffer(5).buffer(-5))];sep=[]
    cut=lambda u:max(ps(u.intersection(g.buffer(-.1)).difference(bay.buffer(.12)).buffer(-.5).buffer(.5)),key=lambda t:t.area)
    slabs=[cut(u) for u in main+sep]
    for i in range(1,len(slabs)): slabs[i]=cut(slabs[i].difference(slabs[0].buffer(3.6)))
    if rest: ra=cut(rest['g'].buffer(1.7).difference(unary_union([b['g'] for b in oth if b is not rest]).buffer(.3)));
    else: ra=None
    # zebras between the platforms, straight, clear of the bays; every platform hangs on the hall in the end
    hard=unary_union([bay,bg]);tree={0};Z=[];lost=0
    while len(tree)<len(slabs):
        best=None
        for i in tree:
            for j in range(len(slabs)):
                if j in tree: continue
                A,Bb=slabs[i],slabs[j]
                for s in np.arange(0,A.exterior.length,.5):
                    p=A.exterior.interpolate(s);r=nearest_points(p,Bb)[1];l=LineString([p,r])
                    if l.length<1 or l.length>26: continue
                    if l.buffer(1.25,cap_style=2).intersection(hard).area>.05 or any(l.buffer(1.2).intersects(slabs[k]) for k in range(len(slabs)) if k not in(i,j)): continue
                    # both kerbs must lie across the way
                    n=(-(r.y-p.y)/l.length*1.2,(r.x-p.x)/l.length*1.2);sk=sum(abs(Point(e.x+n[0]*d,e.y+n[1]*d).distance(S_)) for e,S_ in((p,A),(r,Bb)) for d in(-1,1))
                    v=l.length+sk*6+(7 if l.buffer(4).intersects(bay) else 0)+(12 if any(l.buffer(3).intersects(z_) for z_ in Z) and l.length>9 else 0)
                    if best is None or v<best[0]: best=(v,i,j,l)
        if not best: lost+=1;break
        tree.add(best[2]);Z.append(best[3])
    # the way out: along the outside of the yard to the pavement of the street
    res=.5;x0,y0,x1,y1=[*map(lambda v:round(v),g.buffer(26).bounds)];X=np.arange(x0,x1,res);Yy=np.arange(y0,y1,res);XX,YY=np.meshgrid(X,Yy)
    M=[u for v in S['m'].values() for u in v if u.distance(g)<30];car=unary_union(M).buffer(0);pav=[u for u in S['w'] if u.distance(g)<26];fp=[u for u in S['f'] if u.distance(g)<26]
    inn=lambda G:shapely.contains_xy(G,XX,YY)
    wat=unary_union([a['g'] for a in AR if a['k'] in('water','lake','pond','canal','garden','jgarden','paddy','platform','lot','yard') and a['g'].distance(g)<26]+[l['l'].buffer(1.6) for l in LN if l['k'] in('brook','canal','ditch','whitewall','lowwall','fence','hedge') and l['l'].distance(g)<26]+[r['l'].buffer(3) for r in W['rails'] if not r.get('gone') and r['l'].distance(g)<26]+[a['g'] for a in AR if a['k']=='parking' and a is not Y and a['g'].distance(g)<26])
    trk=unary_union([Point(p[1:3]).buffer(.9+1.1*(p[0] in('round','redmaple','pine','birch','palm','sakura'))*0) for p in PT if near.contains(Point(p[1:3])) and p[0] in('stone','rock','lamp','hydrant','bs_pole','board','signal')])
    C=np.full(XX.shape,1.6);C[inn(g.buffer(3.4).difference(g.buffer(1)))]=1;C[inn(g)]=6;C[inn(car)]=60;C[inn(unary_union(pav+fp))]=.5;C[inn(trk)]=5
    hd=unary_union([bay.buffer(1.3),bg.buffer(1.1),wat.buffer(1)]+[i.buffer(1) for i in isl]);C[inn(hd)]=np.inf
    allsl=unary_union(slabs);C[inn(allsl)]=np.where(np.isinf(C[inn(allsl)]),1.2,.6);C[inn(bg.buffer(.6))]=np.inf
    def way(src,dst,lim):
        s=[tuple(t) for t in np.argwhere(inn(src.buffer(-.4))&np.isfinite(C))];e=[tuple(t) for t in np.argwhere(inn(dst)&np.isfinite(C))]
        if not s or not e: return None
        m=MCP_Geometric(C);cu,_=m.find_costs(s);k=min(e,key=lambda t:cu[t])
        if not np.isfinite(cu[k]) or cu[k]*res>lim: return None
        l=[(X[c],Yy[r]) for r,c in m.traceback(k)];return LineString(l) if len(l)>1 else None
    ps_=unary_union([u.buffer(-.6) for u in pav]).buffer(0) if pav else Polygon();out=way(slabs[0],ps_,400) if not ps_.is_empty else None;kind='w'
    if out is None and fp: out=way(slabs[0],unary_union(fp),400);kind='f'
    if out is None:
        rim=car.buffer(1.6).difference(car.buffer(.7)).difference(g.buffer(5));wf=[u for u in S['w'] if u.distance(g)<45]
        rim=unary_union([p for p in ps(rim)]).intersection(unary_union(wf).buffer(15)) if wf else rim
        out=way(slabs[0],rim,500);kind='road'
        if out is not None:
            e=Point(out.coords[-1]);r=nearest_points(e,unary_union(wf))[1];l=LineString([nearest_points(car,e)[0],r]);print('street zebra',round(l.length,1),e)
            XZ=l
    ways=[]
    if out is None: kind='none'
    else: ways.append(out)
    if ra is not None:
        o=way(ra,unary_union([allsl.buffer(-.4)]+([out.buffer(.6)] if out is not None else [])+[ps_]),500)
        if o is not None: ways.append(o)
    paved=[];zz=list(Z);yard=g.difference(allsl.union(ra) if ra is not None else allsl)
    for o in ways:
        o=o.simplify(1.1)
        ins=o.intersection(yard)
        for t in [t for t in getattr(ins,'geoms',[ins]) if t.geom_type=='LineString']:
            if t.length>3.2: zz.append(LineString([t.coords[0],t.coords[-1]]))
        ou=o.difference(unary_union([z.buffer(.05) for z in []]+[yard])) if not ins.is_empty else o
        b=ou.buffer(1.15).buffer(1.5).buffer(-1.5)
        short=unary_union([t.buffer(1.15) for t in getattr(ins,'geoms',[ins]) if t.geom_type=='LineString' and t.length<=3.2] or [Polygon()]);paved.append(b.union(short))
    pvd=unary_union(paved).difference(car.buffer(.05)).difference(unary_union(pav+fp)) if paved else Polygon();pvd=pvd.difference(bg)
    foot=unary_union([allsl,pvd]+([ra] if ra is not None else []));foot=foot.buffer(.6).buffer(-.6).difference(car).difference(bay.buffer(.1))
    # asphalt that no bus can use turns into lawn
    asp=g.difference(foot).difference(bg.buffer(.3));keep=asp.buffer(-2.7).buffer(2.75,quad_segs=8).union(bay.buffer(.7)).union(unary_union([b['g'] for b in oth if b is not rest]+[Polygon()]).buffer(2)).union(unary_union([z.buffer(2.2) for z in zz]+[Polygon()])).union(car.buffer(3))
    grn=[p for p in ps(asp.difference(keep).difference(unary_union(isl)).buffer(-.45).buffer(.45)) if p.area>5]
    gone={id(a) for a in old};AR[:]=[a for a in AR if id(a) not in gone]
    for p in ps(foot): AR.append(dict(k='pkwalk',g=p,pri=2.3))
    for p in grn: AR.append(dict(k='pkisle',g=p,pri=2.25))
    for z in zz:
        l=z.length;n=max(4,min(16,round(l/.95)));m=z.interpolate(.5,normalized=True);a=math.atan2(z.coords[-1][1]-z.coords[0][1],z.coords[-1][0]-z.coords[0][0]);PT.append(('zeb%d'%n,round(m.x,2),round(m.y,2),a,min(1,l/n)))
    # small things: lamps, trees and signs off the asphalt; no flowers in the lane; the bicycle rack on the paving
    if XZ is not None:
        l=XZ;n=max(4,min(16,round(l.length)));m=l.interpolate(.5,normalized=True);PT.append(('zeb%d'%n,round(m.x,2),round(m.y,2),math.atan2(l.coords[-1][1]-l.coords[0][1],l.coords[-1][0]-l.coords[0][0]),min(1,l.length/n)))
    zb=unary_union([z.buffer(1.8) for z in zz]+[Polygon()]);G=unary_union(grn+isl+[Polygon()]);drop=set();free=unary_union([foot,car,bg.buffer(.8),wat]+pav+fp)
    for i,p in P:
        pp=Point(p[1:3])
        if p[0]=='zebra' or p[0]=='blooms': drop.add(i);continue
        if p[0]=='bikerack':
            t=nearest_points(slabs[0].buffer(-.9).difference(hall['g'].buffer(.9)).difference(unary_union([b['g'].buffer(.8) for b in sh]+[z.buffer(3) for z in zz]+[o.buffer(1.6) for o in ways]+[Polygon()])),pp)[0];PT[i]=(p[0],t.x,t.y)+p[3:];continue
        if p[0] in MOB and not G.buffer(.5).contains(pp) and not (p[0]=='lamp' and foot.contains(pp)):
            r=.4 if p[0] in('lamp','signpost') else 1.2;c=nearest_points(G.buffer(-r),pp)[0] if not G.buffer(-r).is_empty else None
            e=g.exterior.interpolate(g.exterior.project(pp));d=pp.distance(e) or 1;o=Point(e.x+(e.x-pp.x)/d*(1+r),e.y+(e.y-pp.y)/d*(1+r))
            if c is not None and c.distance(pp)<4: t=c
            elif not free.buffer(r*.8).contains(o) and not free.buffer(r*.8).intersects(o): t=o
            else: drop.add(i);continue
            PT[i]=(p[0],t.x,t.y)+p[3:]
        elif zb.contains(pp) and p[0] in('bus','bin','barrel','arrow'): drop.add(i)
    TR={'round','redmaple','pine','birch','palm','sakura','bush','grass','flower','stone','rock','jpine','shrub'};pv2=pvd.buffer(.5)
    for i,p in enumerate(PT):
        if p[0] in TR and pv2.contains(Point(p[1:3])): drop.add(i)
    PT[:]=[p for i,p in enumerate(PT) if i not in drop]
    LOG.append((hub['n'],'slabs',len(slabs),'zebras',len(zz),'lost',lost,'way',kind,round(out.length) if out else 0,'green',len(grn),'rest',len(ways)));print(*LOG[-1],flush=True)

# rest stops beside the highways: a zebra from the mouth of the footpath to the row of buses and lorries
for p in [p for p in W['pois'] if '休息站' in (p.get('n') or '')]:
    q=Point(p['x'],p['y'])
    for Y in [a for a in AR if a['k']=='asphalt' and a['g'].distance(q)<45 and a['g'].area>700]:
        g=Y['g'];wk=[a['g'] for a in AR if a['k']=='pkwalk' and a['g'].distance(g)<.6 and a['g'].distance(q)<60];il=[a['g'] for a in AR if a['k']=='pkisle' and g.contains(a['g'].centroid)];ob=unary_union([rec(t[1],t[2],t[3],13,3.6) for t in PT if t[0]=='bayb' and g.contains(Point(t[1:3]))]+[b['g'] for b in BL if b['g'].intersects(g)])
        best=None
        for u in wk:
            for v in il:
                m=u.intersection(g.buffer(.6));
                if m.is_empty: continue
                a=m.centroid;b=nearest_points(a,v)[1];l=LineString([a,b])
                if 3<l.length<24 and l.buffer(1.2).intersection(ob).area<.1 and (best is None or l.length<best.length): best=l
        if best:
            l=best.intersection(g)
            if l.geom_type!='LineString': continue
            n=max(4,min(16,round(l.length/.95)));m=l.interpolate(.5,normalized=True);c=l.coords;PT.append(('zeb%d'%n,round(m.x,2),round(m.y,2),math.atan2(c[-1][1]-c[0][1],c[-1][0]-c[0][0]),min(1,l.length/n)))
        print(p['n'],'zebra',round(best.length,1) if best else None)
