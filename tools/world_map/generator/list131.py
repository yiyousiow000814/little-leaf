# lanes whose paving had a half round bite before a door: the cross-section on both sides of the bite is carried through it
import json,math
import numpy as np
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
LAY=[('w',S['w']),('f',S['f'])]+[(m,S['m'][m]) for m in S['m']];FL=[(n,v,i) for n,v in LAY for i in range(len(v))];FT=STRtree([v[i] for n,v,i in FL])
BLT=STRtree([b['g'] for b in BL]);GZ=[a['g'] for a in AR if a['k'] in('garden','parking','court','plaza','yard')];GT_=STRtree(GZ)
def sect(l,s,near):                                            # what lies across the road at s: [(from,to,layer,index)]
    s=min(max(s,.05),l.length-.05);p,a,b=l.interpolate(s),l.interpolate(max(0,s-.8)),l.interpolate(min(l.length,s+.8));d=math.hypot(b.x-a.x,b.y-a.y) or 1;n=(-(b.y-a.y)/d,(b.x-a.x)/d)
    c=LineString([(p.x-n[0]*9,p.y-n[1]*9),(p.x+n[0]*9,p.y+n[1]*9)]);o=[]
    for j in near:
        nn,v,i=FL[j];x=v[i].intersection(c)
        for u in getattr(x,'geoms',[x]):
            if u.length>.3: q=sorted((z[0]-p.x)*n[0]+(z[1]-p.y)*n[1] for z in u.coords);o.append((q[0],q[-1],nn,i))
    return sorted(o),p,n
_RG=[(q[0],q[1],q[3]+2) for q in W['mini']]+[(q['x'],q['y'],q['半径']+2) for q in W['rbt']]
def fill(x,y):
    P=Point(x,y)
    if any(math.dist((x,y),z[:2])<z[2] for z in _RG): return 'ring'
    rs=[r for r in RD if not r.get('gone') and r['c'] in('lane','street','main','alley','ped') and r['l'].distance(P)<r['w']/2+.5 and r['l'].length>6]
    if not rs: return 'no road'
    r=min(rs,key=lambda r:r['l'].distance(P));l=r['l'];s0=l.project(P);near=[int(j) for j in FT.query(P.buffer(20))]
    U=unary_union([FL[j][1][FL[j][2]].intersection(P.buffer(20)) for j in near]);hole=r['l'].buffer(r['w']/2-.3,cap_style=2).intersection(P.buffer(14)).difference(U.buffer(.05))
    hs=[g for g in getattr(hole,'geoms',[hole]) if g.area>.6 and g.distance(P)<1.]
    if not hs: return 'whole'
    t=[l.project(Point(q)) for g in hs for q in g.exterior.coords];a,b=min(t),max(t);best=None
    def side(at,sg):
        bst=None
        for e in[.8,1.6,2.6,4.,6.,8.5,11.,14.,18.,22.,27.,33.,40.,50.,60.]:
            z=at+sg*e
            if not 0<=z<=l.length and e>.8: break
            nr=near if e<13 else [int(j) for j in FT.query(l.interpolate(z).buffer(12))]
            q=[v for v in sect(l,z,nr)[0] if v[0]<r['w']/2+3 and v[1]>-r['w']/2-3];cv=sum(min(v[1],r['w']/2)-max(v[0],-r['w']/2) for v in q if v[1]>-r['w']/2 and v[0]<r['w']/2)
            al=sum(min(v[1],r['w']/2+2.2)-max(v[0],-r['w']/2-2.2) for v in q if v[1]>-r['w']/2-2.2 and v[0]<r['w']/2+2.2);sc=min(al,r['w']+3.4)-.04*e-(3 if cv<r['w']*.9 else 0)-(2 if sum(min(v[1],r['w']/2)-max(v[0],-r['w']/2) for v in q if v[2]=='f' and v[1]>-r['w']/2 and v[0]<r['w']/2)>r['w']*.3 else 0)
            if bst is None or sc>bst[3]+.05: bst=(cv,[(max(v[0],-r['w']/2-2.4),min(v[1],r['w']/2+2.4),*v[2:]) for v in q],min(e,3.),sc)
        return bst
    A,B=side(a,-1),side(b,1);cov=max(A[0],B[0])
    if cov<r['w']*.75: return 'one side %.1f %.1f of %.1f'%(A[0],B[0],r['w'])
    if A[0]<cov*.8 or A[3]<B[3]-1.2: A=(cov,B[1],.8,B[3])
    if B[0]<cov*.8 or B[3]<A[3]-1.2: B=(cov,A[1],.8,A[3])
    M=[]
    for q in A[1]:
        c=[z for z in B[1] if z[2]==q[2] and min(z[1],q[1])-max(z[0],q[0])>.4*min(z[1]-z[0],q[1]-q[0])]
        if c: M.append((q,max(c,key=lambda z:min(z[1],q[1])-max(z[0],q[0]))))
    ok=lambda M:sum(max(0,min(q[1],r['w']/2)-max(q[0],-r['w']/2)) for q,_ in M)>=r['w']*.85
    if not ok(M):                                                                      # the paving changes here: one side's cross-section is carried on
        X=A if A[0]>=r['w']*.85 and (B[0]<r['w']*.85 or A[3]>=B[3]) else B;M=[(q,q) for q in X[1]]
    a-=A[2];b+=B[2];N=max(3,int((b-a)/1.2));near_b=unary_union([BL[int(j)]['g'].buffer(.12) for j in BLT.query(P.buffer(20))]);gz=unary_union([GZ[int(j)] for j in GT_.query(P.buffer(20))]);mk=0
    for q,z in M:
        Lp,Rp=[],[]
        for k in range(N+1):
            f=k/N;_,p,n=sect(l,a+(b-a)*f,[]);u,v=q[0]*(1-f)+z[0]*f,q[1]*(1-f)+z[1]*f;Lp.append((p.x+n[0]*u,p.y+n[1]*u));Rp.append((p.x+n[0]*v,p.y+n[1]*v))
        g=Polygon(Lp+Rp[::-1]).buffer(.03).difference(U).buffer(.02).difference(near_b).difference(gz)
        if g.area<.3: continue
        v=dict((n,w) for n,w in LAY)[q[2]];v.append(g) if g.geom_type=='Polygon' else v.extend(w for w in g.geoms if w.area>.2);ADD.append((q[2],g));mk+=g.area
    return 'filled %.0f'%mk
# short door paths that were laid through a bite, over the carriageway: the lane comes first
_n=0;_rl=[r for r in RD if not r.get('gone') and r['c'] in('lane','street','main','alley') and r['l'].length>12];_rt=STRtree([r['l'] for r in _rl]);_MT=STRtree([g for m in S['m'] for g in S['m'][m]])
for i,g in enumerate(S['f']):
    if g.area>22: continue
    for j in _rt.query(g,predicate='dwithin',distance=.5):
        r=_rl[int(j)];z=r['l'].buffer(r['w']/2,cap_style=2)
        if g.intersection(z).area<2: continue
        s0=r['l'].project(g.centroid)
        if not any(len(_MT.query(r['l'].interpolate(min(r['l'].length,max(0,s0+d))),predicate='intersects')) for d in(-14,-10,-7,7,10,14)): continue
        g=S['f'][i]=S['f'][i].difference(z.buffer(.05));_n+=1
S['f'][:]=[p for g in S['f'] for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>.05];print('door paths off the lanes',_n)
FL=[(n,v,i) for n,v in LAY for i in range(len(v))];FT=STRtree([v[i] for n,v,i in FL])
ADD=[]
from collections import Counter as _C
def holes():
    G=[v[i] for n,v,i in FL]+[a['g'] for a in AR if a['k'] in('parking','asphalt','court','plaza','square','quay','yard','pier','deck','site','stair','slab','walk','sandp','apron','jdeck','platform','hoard')]+[b['g'].buffer(.3) for b in BL]+[Point(p[1:3]).buffer(7) for p in PT if p[0] in('rbt','isle','island','mini')];T=STRtree(G);o=[];ISL=[Point(q[0],q[1]).buffer(q[2]+1.5) if isinstance(q,(tuple,list)) and len(q)>2 else None for q in(W.get('mini') or [])]
    for r in RD:
        if r.get('gone') or r['c'] not in('lane','street','main','alley','ped') or r['l'].length<6: continue
        d=r['l'].buffer(r['w']/2-.4,cap_style=2).difference(unary_union([x.buffer(r['w']/2) for x in(r.get('br')or[])+(r.get('tn')or[])]+[G[int(j)] for j in T.query(r['l'].buffer(r['w']/2),predicate='intersects')])).buffer(-.3).buffer(.3)
        for g in getattr(d,'geoms',[d]):
            if g.area>1.2:
                c=g.representative_point();u=unary_union(G[0:0]);f=g.convex_hull
                if f.area>10 and g.area<34 and abs(g.length/(2*math.sqrt(math.pi*g.area))-1)<.12: continue            # the round island of a small ring
                if g.area>70 or any(math.dist((c.x,c.y),z[:2])<z[2] for z in _RG): continue
                o.append((round(c.x,1),round(c.y,1),r['c'],round(g.area,1)))
    return o
Q=json.load(open('/tmp/bt/half.json'));NB=0
for turn in range(3):
    _c=_C();_bad=[]
    for q in Q:
        s=fill(q[0],q[1]);_c[s.split()[0]]+=1
        if s[0]!='f': _bad.append((q[0],q[1],q[2],q[3],s))
    FL=[(n,v,i) for n,v in LAY for i in range(len(v))];FT=STRtree([v[i] for n,v,i in FL]);Q=holes();print(turn,dict(_c),'left',len(Q),Q[:50] if turn==2 else '')
print(_bad)
# the pieces grow into the paving beside them
for n,v in LAY:
    new={id(g) for m,g in ADD if m==n};k=len(v)
    A_=[g for g in v if any(g.distance(h)<.01 for m,h in ADD if m==n and abs(h.bounds[0]-g.bounds[0])<4000)] if False else None
for k in('f','w'): S[k][:]=[p for g in S[k] for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>.05]
for m in S['m']: S['m'][m][:]=[p for g in S['m'][m] for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>.05]

for n,v in LAY:                                               # pieces of one paving become one
    P_=[g for m,h in ADD if m==n for g in getattr(h,'geoms',[h])]
    if not P_: continue
    pt=STRtree(P_);tch=[i for i,g in enumerate(v) if len(pt.query(g,predicate='dwithin',distance=.05))]
    u=unary_union([v[i].buffer(.03) for i in tch]).buffer(-.03);rest=[g for i,g in enumerate(v) if i not in set(tch)];v[:]=rest+[g for g in getattr(u,'geoms',[u]) if g.area>.05];print('paving',n,'joined',len(tch),'to',len(v)-len(rest))
