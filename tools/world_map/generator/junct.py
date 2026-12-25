# Junctions where a pavement breaks off: it goes on round the corner to a zebra, so that one can walk on. exec'd by footsync.py
def _junc(W,RD,do=False):
    import json as _j,numpy as np
    S=W['surf'];C=collections.Counter();Uall=[g for v in S['m'].values() for g in v];UT=STRtree(Uall);WT=STRtree(S['w']);R=[r for r in RD if r['c'] in('hw','main','street','rural','lane') and not r.get('tn') and not r.get('br')];T=STRtree([r['l'] for r in R])
    RG=[Point(q['x'],q['y']).buffer(q['半径']+22) for q in _j.load(open('/tmp/h/roundabouts.json'))];RT=STRtree(RG);N={}
    for r in R:
        for c in(r['l'].coords[0],r['l'].coords[-1]): N.setdefault((round(c[0]),round(c[1])),Point(c[:2]))
    done=[];out=[];HT=STRtree([b['g'] for b in W['blds']])
    for P in N.values():
        if any(P.distance(q)<3 for q in done[-60:]) or len(RT.query(P,predicate='within')): continue
        arms=[]
        for i in T.query(P,predicate='dwithin',distance=1.2):
            r=R[int(i)];l=r['l'];s=l.project(P)
            if l.length-s>9: arms.append((r,LineString([l.interpolate(min(l.length,s+k*.5)) for k in range(int(min(30,l.length-s)*2)+1)])))
            if s>9: arms.append((r,LineString([l.interpolate(max(0,s-k*.5)) for k in range(int(min(30,s)*2)+1)])))
        if not 3<=len(arms)<=5: continue
        done.append(P);D=P.buffer(34);U=unary_union([Uall[int(i)] for i in UT.query(D,predicate='intersects')]).buffer(.06).buffer(-.06).intersection(D)
        cut=[];bad=0
        for r,l in arms:
            f=None
            for s in np.arange(6,min(24,l.length-2.5),1.):
                p=l.interpolate(s);q=l.interpolate(s+1);h=math.dist(p.coords[0],q.coords[0]) or 1;nx,ny=-(q.y-p.y)/h,(q.x-p.x)/h;X=LineString([(p.x+nx*16,p.y+ny*16),(p.x-nx*16,p.y-ny*16)]).intersection(U);X=min((x for x in getattr(X,'geoms',[X]) if x.geom_type=='LineString'),key=lambda x:x.distance(p),default=None)
                if X is None or X.length<1 or X.distance(p)>.6: bad=1;break
                if X.length<r['w']+1.3: f=(r,l,s,X,(nx,ny),p);break
            if f is None: bad=1;break
            cut.append(f)
        if bad: C['no clear arms']+=1;continue
        w=unary_union([S['w'][int(i)] for i in WT.query(D,predicate='intersects')]);side=[]
        for r,l,s,X,n,p in cut:
            z=[]
            for e in(1,-1):
                k=0
                for ds in(1.,3.,5.):
                    q=l.interpolate(min(l.length,s+ds));k+=any(w.distance(Point(q.x+n[0]*e*(X.length/2+o),q.y+n[1]*e*(X.length/2+o)))<.05 for o in(.7,1.2))
                z.append(k>=2)
            side.append(z)
        if not any(a or b for a,b in side): continue
        J=U
        for f in cut:
            x=f[3];a,b=x.coords[0],x.coords[-1];h=x.length;ex=((b[0]-a[0])/h*1.5,(b[1]-a[1])/h*1.5);J=J.difference(LineString([(a[0]-ex[0],a[1]-ex[1]),(b[0]+ex[0],b[1]+ex[1])]).buffer(.04,cap_style=2))
        J=next((g for g in getattr(J,'geoms',[J]) if g.distance(P)<1.5),None)
        if J is None or J.distance(P.buffer(30).boundary)<.5: C['open shape']+=1;continue
        ch=unary_union([f[3].buffer(.09) for f in cut]);arcs=J.exterior.difference(ch);from shapely.ops import linemerge
        arcs=linemerge(arcs) if arcs.geom_type=='MultiLineString' else arcs;arcs=[g for g in getattr(arcs,'geoms',[arcs]) if g.length>1.5];gap=0;st=[]
        for g in arcs:
            m=np.array([w.distance(g.interpolate(t))<.35 for t in np.arange(.4,g.length-.3,.6)]);st.append((round(g.length),round(float(m.mean()),2) if len(m) else 1))
        any_p=[s for s in st if .02<s[1]<.93]
        if any_p or any(a!=b for a,b in side): out.append((P,cut,side,arcs,st,J))
    C['junctions seen']=len(done);C['with a pavement that breaks off']=len(out);print('junct',dict(C));return out
