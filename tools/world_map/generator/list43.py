# junctions paved in one go: every arm with another surface starts at a square line outside the junction (W['surf']['jz'] tells the regions the same)
import json
from shapely.ops import substring
from shapely.geometry import MultiPoint
_Q43=_c28.Counter();_J43=[];DBG43=None
SP43=[p for p in json.load(open('/tmp/h/spots43.json')) if p!=[24821,7112]]
def _junc43():
    OK=[r for r in RD if r['c'] in('hw','main','street','rural','lane','ramp') and r['l'].length>5 and not r.get('tn') and not r.get('gone')];RT=STRtree([r['l'] for r in OK]);RK=dict(hw=6,ramp=5,main=4,rural=3,street=2,lane=1)
    S.setdefault('jz',[]);done=[]
    GR=_pg(unary_union([Point(x,y).buffer(19) for x,y in SP43]))
    for D in GR:
        sp=D.centroid;Q=[Point(x,y) for x,y in SP43 if D.contains(Point(x,y))];nr=[OK[int(i)] for i in RT.query(MultiPoint(Q),predicate='dwithin',distance=22)]
        if not nr: _Q43['no road']+=1;continue
        nd=[]
        for i,a in enumerate(nr):
            for b in nr[i+1:]:
                g=a['l'].intersection(b['l'])
                for p in getattr(g,'geoms',[g]):
                    if p.geom_type=='Point' and not p.is_empty: nd.append(p)
                for u,v in((a,b),(b,a)):
                    for e in(0,-1):
                        p=Point(u['l'].coords[e][:2])
                        if v['l'].distance(p)<1.2: nd.append(p)
        nd=[p for p in nd if min(p.distance(q) for q in Q)<26]
        if not nd: sp=Q[0];r=min(nr,key=lambda r:r['l'].distance(sp));q=r['l'].interpolate(r['l'].project(sp));nd=[q]
        core=MultiPoint([(p.x,p.y) for p in nd]);c0=core.centroid
        if any(c0.distance(o)<9 for o in done): _Q43['same junction']+=1;continue
        done.append(c0);B=core.convex_hull.buffer(75);BX=B.envelope
        mats=[(m,i,g,g.intersection(BX)) for m,v in S['m'].items() for i,g in enumerate(v) if g.envelope.intersects(BX)]
        U=unary_union([h.buffer(.03) for *_,h in mats])
        def mat(p):
            z=min(mats,key=lambda t:t[3].distance(p),default=None);return z[0] if z and z[3].distance(p)<.5 else None
        arms=[];inner=[]
        for r in OK:
            l=r['l'];s=[l.project(p) for p in nd if l.distance(p)<1.3]
            if not s: continue
            lo,hi=min(s),max(s)
            if hi-lo>.5: inner.append(substring(l,lo,hi).buffer(r['w']/2+3,cap_style=2))
            for a,sg in((lo,-1),(hi,1)):
                room=a if sg<0 else l.length-a
                if room<5: continue
                d=None;k=3.
                while k<min(48,room-1):
                    p,q=l.interpolate(a+sg*(k-.4)),l.interpolate(a+sg*(k+.4));h=math.dist((p.x,p.y),(q.x,q.y)) or 1;n=(-(q.y-p.y)/h,(q.x-p.x)/h);c=l.interpolate(a+sg*k);X=LineString([(c.x-n[0]*22,c.y-n[1]*22),(c.x+n[0]*22,c.y+n[1]*22)]).intersection(U)
                    X=next((g for g in getattr(X,'geoms',[X]) if g.geom_type=='LineString' and g.distance(c)<.3),None)
                    if X is not None and X.length<r['w']+1.1: d=k+.8;break
                    k+=.8
                if d is None: d=min(22,room-1.5)
                d=min(d,room-.5);arms.append((r,l,a,sg,d,X if X is not None else None,room))
        if not arms: _Q43['no arms']+=1;continue
        def look(A):
            r,l,a,sg,d,_,room=A;v=_c28.Counter(z for z in(mat(l.interpolate(a+sg*min(room-.3,d+e))) for e in(3,8,13,18,24,30)) if z);return v.most_common(1)[0][0] if v else None
        top=max(arms,key=lambda A:(RK[A[0]['c']],A[0]['w'],A[4]>0));M0=look(top)
        if M0 is None: _Q43['no surface']+=1;continue
        cl=lambda l,a,sg,u,v:substring(l,*sorted((max(0,min(l.length,a+sg*u)),max(0,min(l.length,a+sg*v)))))
        Z=unary_union([cl(l,a,sg,0,d).buffer(r['w']/2+8,cap_style=2) for r,l,a,sg,d,_,_ in arms]+inner+[p.buffer(6) for p in nd])
        far=unary_union([cl(l,a,sg,d,d+34).buffer(r['w']/2+1.2,cap_style=2) for r,l,a,sg,d,_,_ in arms])
        Z=Z.difference(far)
        near=unary_union([g for g in _pg(Z.intersection(U),.01) if g.distance(core)<3]).buffer(.02)
        if near.is_empty: continue
        ch=0;GIVE=[]
        if DBG43 and c0.distance(Point(DBG43))<20: print([(A[0]['c'],A[0].get('n'),A[0]['w'],round(A[4]),look(A)) for A in arms],M0)
        for m,i,g,h_ in mats:
            if m!=M0 and h_.intersects(near):
                ch+=g.intersection(near).area;n=_pg(g.difference(near),.3);S['m'][m][i]=None;lo_=[z for z in n if z.area<130 and z.distance(near)<.2 and z.intersection(far).area<.5*z.area];S['m'][m].extend(z for z in n if not any(z is q for q in lo_));GIVE+=lo_
        t=[(i,g) for m,i,g,h_ in mats if m==M0]
        if ch>.05:
            for i,_ in t: S['m'][M0][i]=None
            S['m'][M0].extend(_pg(unary_union([g.buffer(.04) for _,g in t]+[near.intersection(U).buffer(.02)]+[z.buffer(.04) for z in GIVE]).buffer(-.04),.2))
        for m in S['m']: S['m'][m][:]=[g for g in S['m'][m] if g is not None]
        n0=len(S['bo']);S['bo'][:]=[b for b in S['bo'] if not (near.buffer(2.5).intersection(b).length>.4*b.length)];_Q43['old bands']+=n0-len(S['bo'])
        for A in arms:
            r,l,a,sg,d,X,room=A
            if room<d+3: continue
            m=look(A)
            if m is None or m==M0: continue
            c=l.interpolate(a+sg*d);p,q=l.interpolate(a+sg*(d-.5)),l.interpolate(min(l.length,max(0,a+sg*(d+.5))));h=math.dist((p.x,p.y),(q.x,q.y)) or 1;n=(-(q.y-p.y)/h,(q.x-p.x)/h);w=r['w']/2+1.2
            b=LineString([(c.x-n[0]*w,c.y-n[1]*w),(c.x+n[0]*w,c.y+n[1]*w)]).intersection(U.buffer(-.12));b=max((g for g in getattr(b,'geoms',[b]) if g.geom_type=='LineString'),key=lambda g:g.length,default=None)
            if b is not None and b.length>2: S['bo'].append(b);_Q43['new bands']+=1
        S['jz'].append((round(c0.x,1),round(c0.y,1),max(_pg(Z),key=lambda g:g.area)));_Q43['junctions']+=1;_J43.append((round(c0.x),round(c0.y),M0,round(ch)))
from shapely.ops import substring
from shapely.geometry import MultiPoint
def _thin43():                                                # strips of another surface along a road, and tongues of a lane beside it
    a_=next(r for r in RD if r.get('n')=='七条三巷');P=a_['l'].buffer(a_['w']/2+.3,cap_style=2);R=[r for r in RD if r.get('n')=='枫林大街' and r['l'].distance(a_['l'])<14];Hw=unary_union([r['l'].buffer(r['w']/2+.2,cap_style=2) for r in R])
    U=[(m,g) for m,v in S['m'].items() for g in v];T=STRtree([g for _,g in U]);tak=_c28.defaultdict(list);giv=_c28.defaultdict(list)
    for i,(m,g) in enumerate(U):
        z=[]
        if g.area>4: z=_pg(g.difference(g.buffer(-2.05).buffer(2.15,join_style=2)),.4)
        if g.intersects(Hw) and m==1 and g.distance(a_['l'])<1: z+=_pg(g.intersection(Hw),1)
        if not z: continue
        nb=[int(j) for j in T.query(g,predicate='dwithin',distance=.2) if U[int(j)][0]!=m]
        for u in z:
            best=max(((U[j][1].buffer(.12).intersection(u.boundary).length,j) for j in nb),default=(0,0))
            if best[0]>.36*u.length: tak[i].append(u);giv[best[1]].append(u)
    X=_c28.defaultdict(list)
    for i,(m,g) in enumerate(U):
        if i in tak: g=g.difference(unary_union(tak[i]).buffer(.02))
        if i in giv: g=unary_union([g.buffer(.05)]+[u.buffer(.05) for u in giv[i]]).buffer(-.05)
        X[m]+=_pg(g,.3)
    for m in list(S['m']): S['m'][m][:]=X[m]
    _Q43['strips']+=sum(map(len,tak.values()))
for _f in(_junc43,_thin43):
    try: _f()
    except Exception as _e: import traceback;print('list43',_f.__name__,'failed',traceback.format_exc()[-900:])
print('list43',dict(_Q43),_J43)
