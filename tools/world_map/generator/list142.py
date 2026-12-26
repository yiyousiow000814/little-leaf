# pavement pieces that lie a hair apart, with an outline between them, become one piece; the notches beside the join are rounded off
from shapely.geometry import Point,box
from shapely.ops import unary_union as _uu
import shapely
def unary_union(q):                                              # on a fine grid where the plain union trips over itself
    q=list(q) if not hasattr(q,'geom_type') else [q]
    try: return _uu(q)
    except shapely.errors.GEOSException: return shapely.union_all([v.buffer(0) for v in q],grid_size=1e-4)
from shapely.strtree import STRtree
def polys(g): return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>.3]
road=[g for m in S['m'] for g in S['m'][m]];HT=STRtree(road);BT_=STRtree([b['g'] for b in BL]);WT=STRtree(S['w']);FT=STRtree(S['f']);XT=STRtree([Point(p[1:3]) for p in PT]);keep=[];off=[]
for i,g in enumerate(S['w']):
    if g.area<16 and not len(HT.query(g,predicate='dwithin',distance=.45)) and not len(FT.query(g,predicate='intersects')) and any(int(j)!=i and S['w'][int(j)].area>g.area*2 for j in WT.query(g,predicate='dwithin',distance=.17)) and not any(PT[int(k)][0] in('shelter','busstop','bench','stop','zeb','bin','lamp','lantern','gaslamp','tactile') for k in XT.query(g.buffer(.5),predicate='intersects')) and not any(PT[int(k)][0].startswith('bs_') or PT[int(k)][0]=='busbox' for k in XT.query(g.buffer(6),predicate='intersects')) and not any(BL[int(k)]['k'] in('canopy','shelter') for k in BT_.query(g,predicate='intersects')): off.append(g)
    else: keep.append(g)
S['w'][:]=keep;print('leftover lumps off',len(off),round(sum(g.area for g in off),1))
OF=STRtree(off);n0=len(AR);na=[]
for a in AR:
    if a['k']=='walk' and len(OF.query(a['g'])):
        z=unary_union([off[int(q)].buffer(.12) for q in OF.query(a['g'],predicate='intersects')]) if len(OF.query(a['g'],predicate='intersects')) else None
        if z is not None:
            d=a['g'].difference(z.difference(unary_union([w for w in keep if w.intersects(z)])))
            d=polys(d.buffer(-.06).buffer(.06))
            for p in d: na.append(dict(a,g=p))
            continue
    na.append(a)
AR[:]=na;print('areas',n0,len(AR))
w=S['w'];T=STRtree(w);par=list(range(len(w)))
def f(i):
    while par[i]!=i: par[i]=par[par[i]];i=par[i]
    return i
road=[g for m in S['m'] for g in S['m'][m]];HT=STRtree(road);BT_=STRtree([b['g'] for b in BL]);RV=[a['g'] for a in AR if a['k'] in('water','pond','canal','lake','river','sea')];spots=[]
for i,g in enumerate(w):
    for j in T.query(g,predicate='dwithin',distance=.17):
        j=int(j)
        if j<=i: continue
        z=g.buffer(.12,join_style=2).intersection(w[j].buffer(.12,join_style=2))
        z=z.difference(unary_union([road[int(q)] for q in HT.query(z)]).buffer(.05)) if not z.is_empty else z
        if z.area<.08: continue
        par[f(j)]=f(i);spots.append(z)
A0=sum(g.area for g in w);print('joins',len(spots));grp={}
for i in range(len(w)): grp.setdefault(f(i),[]).append(i)
new=[];ed=[]
for r,ix in grp.items():
    if len(ix)==1: new.append(w[ix[0]]);continue
    new+=polys(unary_union([w[i].buffer(.09,join_style=2) for i in ix]).buffer(-.09,join_style=2))
T2=STRtree(new);add=0;rest=[]
for z in spots:
    c=z.buffer(1.8)
    for j in T2.query(z,predicate='intersects'):
        j=int(j);l=new[j].intersection(z.buffer(5));q=l.buffer(1.3).buffer(-1.3).intersection(c).difference(l)
        if q.is_empty: continue
        q=q.difference(unary_union([road[int(k)] for k in HT.query(q)]+[BL[int(k)]['g'] for k in BT_.query(q)]+[v for v in RV if v.intersects(q)]+[g for g in S['f'] if g.intersects(q)]))
        p=[v for v in polys(q.buffer(-.04).buffer(.04)) if v.distance(new[j])<.1 and v.area<9]
        if p:
            u=polys(unary_union([new[j]]+[v.buffer(.05) for v in p]).buffer(.03).buffer(-.03))
            m=max(u,key=lambda v:v.area);rr=unary_union([road[int(k)] for k in HT.query(unary_union(p).buffer(1))]);add+=m.area-new[j].area;y=sorted(polys(m.difference(rr.intersection(c))) if not rr.is_empty else [m],key=lambda v:-v.area);new[j]=y[0];rest+=y[1:]+[v for v in u if v is not m]
new+=rest;S['w'][:]=new;print('rest',len(rest),'area',round(A0,1),round(sum(g.area for g in new),1));print('pieces',len(w) and len(new),'filled',round(add,1))
U=STRtree(new);nz=0
ZT=STRtree(spots)
for k in('bo','mo'):
    o=[]
    for g in S[k]:
        h=ZT.query(g,predicate='intersects')
        if len(h):
            z=unary_union([spots[int(q)].buffer(1.5) for q in h]).intersection(unary_union([new[int(q)] for q in U.query(g)]).buffer(-.12))
            d=g.difference(z);nz+=g.length-d.length;o+=[v for v in getattr(d,'geoms',[d]) if v.geom_type=='LineString' and v.length>.4]
        else: o.append(g)
    S[k][:]=o
print('lines off',round(nz,1))
# footways that were left without paving: paved where people walk, taken out where nothing is left to reach
def bare(x,y):
    P=Point(x,y);a=next(a for a in AR if a['k']=='walk' and a['g'].contains(P));g=a['g'];near=[h for h in S['w']+S['f']+[h for m in S['m'] for h in S['m'][m]]+[b['g'] for b in BL]+[b['g'] for b in AR if b['k'] in('platform','asphalt','busyard','plaza')] if h.intersects(g)]
    d=g.difference(unary_union([h.buffer(.01) for h in near]).buffer(.01));d=d.buffer(-.12,join_style=2).buffer(.12,join_style=2);d=min(polys(d),key=lambda p:p.distance(P));return a,d
for x,y in((25784,10674),(25706,10317),(25705,10352),(25695,10320)):
    try: a,d=bare(x,y)
    except (StopIteration,ValueError): print('nothing at',x,y);continue
    k=min(range(len(S['w'])),key=lambda i:S['w'][i].distance(d));u=polys(S['w'][k].union(d.buffer(.06,join_style=2)).buffer(.04).buffer(-.04));print('paved',x,y,round(d.area,1),'to',round(S['w'][k].distance(d),2),len(u));S['w'][k:k+1]=u
for x,y in((16295,12567),(16301,12559),(11305,3390)):
    a,d=bare(x,y);r=polys(a['g'].difference(d.buffer(.15)).buffer(-.05).buffer(.05));i=next(i for i,b in enumerate(AR) if b is a);AR[i:i+1]=[dict(a,g=p) for p in r];print('off',x,y,round(d.area,1))
# the stone path beside it reaches the pavement
P=Point(25781,10671);i=min(range(len(S['f'])),key=lambda i:S['f'][i].distance(P));z=box(25777.8,10670.2,25784.7,10673).difference(unary_union([h for h in S['w'] if h.distance(P)<9]+[h for m in S['m'] for h in S['m'][m] if h.distance(P)<9]));u=polys(S['f'][i].union(z).buffer(.05).buffer(-.05));S['f'][i:i+1]=u;print('path end',len(u),round(z.area,1))
