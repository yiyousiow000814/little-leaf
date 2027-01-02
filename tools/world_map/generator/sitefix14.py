# ends of the ferry lines, summit, gates of a substation and other single places. exec'd in joints.py after sitefix13.py
_n14=collections.Counter()
@fix(1150)
def _():                                                  # a line on the sea starts at the pier, and no crumb of a line drifts about
    Q=[u for a in AR if a['k'] in('pier','quay','mole','deck') for u in poly(a['g'])];T=STRtree(Q);FL=[l for l in LN if l['k'] in('ferry','cargo')]
    for l in FL:
        L=l['l'];n=[T.query(Point(L.coords[e]),predicate='dwithin',distance=90).size for e in(0,-1)]
        if L.length<140 and not any(n): LN.remove(l);_n14['crumbs of a line']+=1;continue
        c=list(L.coords)
        for e in(0,-1):
            p=Point(c[e]);i=T.nearest(p);d=Q[i].distance(p)
            if 4<d<46:
                q=nearest_points(Q[i].boundary,p)[0];z=(q.x+(p.x-q.x)/d*2.5,q.y+(p.y-q.y)/d*2.5)
                if LineString([z,c[e]]).intersection(LAND).length>1: continue
                if e==0: c.insert(0,z)
                else: c.append(z)
                _n14['lines led to the pier']+=1
        l['l']=LineString(c)
@fix(1250)
def _():
    LN[:]=[l for l in LN if not(l['k']=='mudwall' and min(l['l'].distance(Point(14474,7978)),l['l'].distance(Point(14658,8333)))<50 and l['l'].length<220)]
@fix(1263)
def _():                                                  # the way goes round the fence of the substation
    Y_=box(25776,10594,25824,10626)
    for r in list(RD):
        if r['c'] in('path','alley') and r['l'].intersects(Y_.buffer(2)):
            a,b=Point(r['l'].coords[0]),Point(r['l'].coords[-1]);d=r['l'].difference(Y_.buffer(5));RD.remove(r)
            for v in getattr(d,'geoms',[d]):
                if v.length>8: RD.append(dict(r,l=v,br=[],tn=[]))
    p=min((r for r in RD if r['c']=='path' and r['l'].distance(Point(25795,10560))<80),key=lambda r:r['l'].distance(Point(25795,10575)));q=max(p['l'].coords,key=lambda c:c[1]);s=min((r for r in RD if r is not p and r['c'] in('path','street','lane','main') and r['l'].distance(Point(25770,10660))<60),key=lambda r:r['l'].distance(Point(25768,10650)));e=s['l'].interpolate(s['l'].project(Point(25768,10650)))
    RD.append(dict(p,l=LineString([q,(q[0]-9,q[1]+12),(25767,10598),(25766,10630),(e.x,e.y)]),br=[],tn=[]))
@fix(1224)
def _():                                                  # no house at the foot of the fall
    P=Point(5826,5546);BL[:]=[b for b in BL if b['g'].distance(P)>6]
    AR[:]=[a for a in AR if not(a['k'] in('deck','pier') and a['g'].area<200 and a['g'].distance(P)<8)];_n14['house under the fall']+=1
@fix(1300)
def _():                                                  # a field way that the motorway has cut in two goes on under the deck
    M=W['hwy']['l'];E=[]
    for r in RD:
        if r['c'] not in('track','path','trail','lane'): continue
        for e in(0,-1):
            p=Point(r['l'].coords[e]);d=M.distance(p)
            if d>34: continue
            s=M.project(p);u,v=M.interpolate(s-2),M.interpolate(s+2);sd=1 if (v.x-u.x)*(p.y-u.y)-(v.y-u.y)*(p.x-u.x)>0 else -1;E.append((s,sd,p,r))
    used=set()
    for i,(s,sd,p,r) in enumerate(E):
        c=[(abs(s-t),j) for j,(t,sd2,q,r2) in enumerate(E) if sd2!=sd and j not in used and r2 is not r and abs(s-t)<55]
        if i in used or not c: continue
        j=min(c)[1];q=E[j][2]
        if any(z['l'].buffer(4).contains(LineString([p,q]).centroid) for z in RD if z['c'] in('track','path','trail','lane','rural','hw') and z['l'].distance(p)<60): continue
        RD.append(dict(r,l=LineString([p,q]),br=[],tn=[]));used|={i,j};_n14['ways led on under the motorway']+=1
@fix(1219)
def _():                                                  # the name of the summit stands on the summit, and the trail goes up there
    import numpy as _np
    p=next(p for p in W['pois'] if p['n']=='白顶峰');t=min((r for r in RD if r['c']=='trail' and r.get('n')=='白顶峰登山道'),key=lambda r:r['l'].distance(Point(p['x'],p['y'])));e=min((t['l'].coords[0],t['l'].coords[-1]),key=lambda c:math.dist(c,(p['x'],p['y'])));T_=(14650,2370)
    w=[(e[0]+(T_[0]-e[0])*u+s*34,e[1]+(T_[1]-e[1])*u+s*24) for u,s in((.16,1),(.34,-.7),(.52,.8),(.7,-.6),(.86,.5))];L=[e]+w+[T_]
    for _ in range(3): L=[L[0]]+[z for a,b in zip(L,L[1:]) for z in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[L[-1]]
    RD.append(dict(t,l=LineString(L),br=[],tn=[]));ox,oy=p['x'],p['y'];p['x'],p['y']=T_;_n14['summit']+=1
    for l in W['labels']:
        if (l.get('n') or l.get('t'))=='白顶峰' and 'x' in l: l['x'],l['y']=T_
print('sitefix14',dict(_n14))
