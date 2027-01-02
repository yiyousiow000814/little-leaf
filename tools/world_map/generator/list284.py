# single bends of footpaths drawn anew as one even ribbon, middle line and surface together
import math,shapely,numpy as np
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union,substring
_pp=lambda g,a=0:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
def chaik(c,n=3):
    for _ in range(n):
        o=[c[0]]
        for a,b in zip(c,c[1:]): o+=[(a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75)]
        c=o+[c[-1]]
    return c
def cross(l,t,G):
    # how far the surface reaches to the left and the right of the middle line at t
    p=l.interpolate(t);a,b=l.interpolate(max(0,t-.5)),l.interpolate(min(l.length,t+.5));dx,dy=b.x-a.x,b.y-a.y;n=math.hypot(dx,dy) or 1;o=[]
    for sg in(1,-1):
        z=LineString([p,(p.x-dy/n*sg*4,p.y+dx/n*sg*4)]).intersection(G);z=[q for q in getattr(z,'geoms',[z]) if q.geom_type=='LineString' and q.distance(p)<.05];o.append(z[0].length if z else None)
    return o
def ribbon(v,w0,w1):
    n=max(4,int(v.length/.6));c=[v.interpolate(v.length*i/n) for i in range(n+1)];L,R_=[],[]
    for i,p in enumerate(c):
        a,b=c[max(0,i-1)],c[min(n,i+1)];dx,dy=b.x-a.x,b.y-a.y;m=math.hypot(dx,dy) or 1;f_=i/n
        l_,r_=w0[0]*(1-f_)+w1[0]*f_,w0[1]*(1-f_)+w1[1]*f_;L.append((p.x-dy/m*l_,p.y+dx/m*l_));R_.append((p.x+dy/m*r_,p.y-dx/m*r_))
    return unary_union([shapely.MultiPoint([L[i],L[i+1],R_[i+1],R_[i]]).convex_hull.buffer(.01) for i in range(n)])
def rib(x,y,R,close=.8):
    GF=unary_union([f_ for f_ in S['f'] if f_.intersects(Point(x,y).buffer(R+6))])
    C=Point(x,y).buffer(R);new=[];old=[]
    for r in RD:
        if r.get('gone') or r['c'] not in('path','alley','trail','ped') or not r['l'].intersects(C) or any(r.get(k) for k in('tn','un')): continue
        l=r['l'];l0=l;g=l.intersection(C);gs=[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>1.5]
        for q in gs:
            l0=l;a,b=sorted((l.project(Point(q.coords[0])),l.project(Point(q.coords[-1]))));u=substring(l,a,b);h=r['w']/2
            s=u.simplify(.6);v=LineString(chaik(list(s.coords)))
            pre,post=substring(l,0,a),substring(l,b,l.length);c=(list(pre.coords)[:-1] if a>.01 else [])+list(v.coords)+(list(post.coords)[1:] if b<l.length-.01 else []);l=r['l']=LineString(c)
            e0=cross(l0,a-.6,GF) if a>1 else [h,h];e1=cross(l0,b+.6,GF) if b<l0.length-1 else [h,h];ck=lambda e:[min(2.4,q) if q and q>.2 else h for q in e];e0,e1=ck(e0),ck(e1);z=ribbon(v,e0,e1)
            if a<.01: z=z.union(Point(v.coords[0]).buffer(h))
            if b>l0.length-.01: z=z.union(Point(v.coords[-1]).buffer(h))
            new.append(z);old.append(u.buffer(h+2.4,cap_style=2))
    if not new: print('nothing at',x,y);return
    N=unary_union(new+[j for j in[unary_union(new).buffer(close).buffer(-close)]]);O=unary_union(old).intersection(C);solid=unary_union([w for w in S['w'] if w.intersects(C)]+[m for k in S['m'] for m in S['m'][k] if m.intersects(C)]+[b['g'] for b in BL if b['g'].intersects(C)]);N=N.difference(solid.buffer(-.01))
    fi=[j for j,f_ in enumerate(S['f']) if f_.intersects(O)]
    if not fi: S['f'].append(max(_pp(N),key=lambda q:q.area));return
    ps=[S['f'][j].difference(O) for j in fi];U=unary_union(ps+[N.buffer(.03)]).buffer(.2,join_style=1).buffer(-.4,join_style=1).buffer(.2,join_style=1).difference(solid);U=unary_union([U]+_pp(U.buffer(close).buffer(-close).difference(U).intersection(C),.02)).buffer(.02).difference(solid);P=[p for p in _pp(U,1.5)]
    for j in sorted(fi,reverse=True): del S['f'][j]
    P=[p for p in P if p.area>6 or p.intersects(N)];S['f'].extend(P);print('ribbon',x,y,'pieces',len(fi),'->',len(P))
for q in((8987,4361,11),(11737,2749,22),(7283,15281,13,1.6),(15785,11129,12),(5223,1184,12),(7203,15140,12),(11123,10111,9)): rib(*q)
# a crumb of path on the rocks at the head of the breakwater
for j in range(len(S['f'])-1,-1,-1):
    if S['f'][j].distance(Point(11135.5,10114.5))<1.2 and S['f'][j].area<14: print('crumb gone',round(S['f'][j].area,1));del S['f'][j]
# the grass left between a path and the pavement at the corner of 锯木街
q=Point(3628.5,7658.5);j=min(range(len(S['w'])),key=lambda j:S['w'][j].distance(q));u=unary_union([S['w'][j]]+[f_ for f_ in S['f'] if f_.distance(q)<4]).buffer(.35).buffer(-.35)
for g in _pp(u):
    for h_ in g.interiors:
        if Polygon(h_).contains(q): S['w'][j]=max(_pp(unary_union([S['w'][j],Polygon(h_).buffer(.36).difference(unary_union([f_ for f_ in S['f'] if f_.distance(q)<4]+[m for k in S['m'] for m in S['m'][k] if m.distance(q)<8]))])),key=lambda t:t.area);print('grass hole closed')
