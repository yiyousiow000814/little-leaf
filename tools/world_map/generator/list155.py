# places at the kerb lie in a bay: the pavement comes out at both ends and between them, the edge of the lane runs straight past
import math,random,collections
import shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,substring,linemerge
from shapely.strtree import STRtree
_k=collections.Counter()
def ps(g,t='Polygon'): return [u for u in getattr(g,'geoms',[g]) if u.geom_type==t and not u.is_empty]
RR=[r for r in RD if not r.get('gone') and r['c'] in('main','street','lane') and r['l'].length>8];RT=STRtree([r['l'] for r in RR])
AL=[r['l'] for r in RD if not r.get('gone') and r['c'] in('main','street','lane','rural','hw','ramp') and r['l'].length>3];AT_=STRtree(AL);ND=[]
for l in AL:
    for e in(0,-1):
        q=Point(l.coords[e])
        if len(AT_.query(q,predicate='dwithin',distance=1.4))>1: ND.append(q)
NT=STRtree(ND);DEP=2.6
pt=[Point(p[1:3]) for p in PT];PTT=STRtree(pt);bays=collections.defaultdict(list);kill=set()
for i,p in enumerate(PT):
    if p[0] not in('kbay','lbay'): continue
    q=pt[i];j=min((RR[int(j)]['l'].distance(q),int(j)) for j in RT.query(q,predicate='dwithin',distance=9))[1];l=RR[j]['l'];s=l.project(q);a,b=l.interpolate(max(0,s-.5)),l.interpolate(min(l.length,s+.5));sd=1 if (b.x-a.x)*(q.y-a.y)-(b.y-a.y)*(q.x-a.x)>0 else -1
    bays[j,sd].append((s,i))
ZB=[i for i,p in enumerate(PT) if p[0][:3]=='zeb' and p[0][3:].isdigit() or p[0] in('stopline','busbox','xing') or p[0].startswith('bs_')];ZT=STRtree([pt[i] for i in ZB]);DK=[i for i,p in enumerate(PT) if p[0] in('dropk','dropw')];DKt=STRtree([pt[i] for i in DK])
fills=[];movd={};out=[];runs=0;bank=[]
def strip(l,sd,a,b,o0,o1,step=1.):
    n=max(1,int(math.ceil((b-a)/step)));I=[];O=[]
    for k in range(n+1):
        s=a+(b-a)*k/n;p,q=l.interpolate(max(0,s-.6)),l.interpolate(min(l.length,s+.6));h=math.dist((p.x,p.y),(q.x,q.y)) or 1;nx,ny=-(q.y-p.y)/h*sd,(q.x-p.x)/h*sd;c=l.interpolate(s);w0=o0(s) if callable(o0) else o0;w1=o1(s) if callable(o1) else o1;I.append((c.x+nx*w0,c.y+ny*w0));O.append((c.x+nx*w1,c.y+ny*w1))
    return Polygon(I+O[::-1]).buffer(0)
for (j,sd),B in bays.items():
    r=RR[j];l=r['l'];w=r['w'];B.sort();stop=[]                    # places along the road where the kerb must stay where it is
    for q in ND:
        if l.distance(q)<1.5: s=l.project(q);stop.append((s-11,s+11))
    for i in ZT.query(l,predicate='dwithin',distance=w/2+3):
        z=ZB[int(i)];s=l.project(pt[z]);e=3.6 if PT[z][0][:3]=='zeb' else 2 if PT[z][0]=='stopline' else 9;stop.append((s-e,s+e))
    dk=sorted(l.project(pt[DK[int(i)]]) for i in DKt.query(l,predicate='dwithin',distance=w/2+3.2) if ((lambda s:(lambda a,b,q:(b.x-a.x)*(q.y-a.y)-(b.y-a.y)*(q.x-a.x))(l.interpolate(max(0,s-.5)),l.interpolate(min(l.length,s+.5)),pt[DK[int(i)]]))(l.project(pt[DK[int(i)]]))>0)==(sd>0))
    ok=lambda a,b:not any(x<b and y>a for x,y in stop) and a>1 and b<l.length-1
    # a place that is too near a drive or a junction has no room for the pavement to come out: it goes
    keep=[]
    for s,i in B:
        if not ok(s-6.4,s+6.4) or any(abs(d-s)<6.2 for d in dk): kill.add(i);_k['bays with no room for a kerb taken out']+=1
        else: keep.append((s,i))
    if not keep: continue
    G=[]                                                      # pockets: places one behind the other
    for s,i in keep:
        if G and s-G[-1][-1][0]<9.2: G[-1].append((s,i))
        else: G.append([(s,i)])
    P=[]
    for g in G:                                               # inside a pocket the places stand 6.4 m apart, close together
        n=len(g);m=(g[0][0]+g[-1][0])/2;L=n*6.4
        P.append([m-L/2,m+L/2,g])
    F=[]
    for n,(a,b,g) in enumerate(P):                            # the pavement between two pockets comes out all the way when they are near one another
        a0,b0=a-5.2,b+5.2
        if F and (a0-F[-1][1]<14) and ok(F[-1][1]-5.2,a0+5.2): F[-1][1]=b0;F[-1][2].append((a,b,g))
        else: F.append([a0,b0,[(a,b,g)]])
    for a0,b0,Q in F:
        a0,b0=max(a0,.6),min(b0,l.length-.6);T=2.4;runs+=1
        for d in dk:                                          # a drive never comes out in the slope of the kerb
            if a0-1.5<d<a0+T+2.4: a0=max(.6,d-T-2.6) if ok(d-T-2.6,a0) else a0
            if b0-T-2.4<d<b0+1.5: b0=min(l.length-.6,d+T+2.6) if ok(b0,d+T+2.6) else b0
        def edge(s,a0=a0,b0=b0,T=T,w=w):
            u=min(1,max(0,(s-a0)/T));v=min(1,max(0,(b0-s)/T));t=min(u,v);t=t*t*(3-2*t);return w/2-DEP*t+.0
        f=strip(l,sd,a0,b0,edge,w/2+.25,.3);pk=[]
        for a,b,g in Q:
            for k,(s,i) in enumerate(g):
                s1=a+6.4*(k+.5);p0,p1=l.interpolate(s1-.5),l.interpolate(s1+.5);h=math.dist((p0.x,p0.y),(p1.x,p1.y)) or 1;nx,ny=-(p1.y-p0.y)/h*sd,(p1.x-p0.x)/h*sd;c=l.interpolate(s1);o=w/2-1.12;old=pt[i];np_=(c.x+nx*o,c.y+ny*o)
                for z in PTT.query(old.buffer(1.0),predicate='contains'):
                    if PT[int(z)][0].startswith(('car','van')) and int(z)!=i: movd[int(z)]=(c.x+nx*(w/2-1.1),c.y+ny*(w/2-1.1))
                movd[i]=np_
            pk.append(strip(l,sd,a-1.1,b+1.1,w/2-DEP-.5,lambda s,a=a,b=b:w/2-DEP*min(1,max(0,a-s,s-b)/1.1),.1))
        f=f.difference(unary_union(pk).buffer(.35).buffer(-.7).buffer(.35))
        f=unary_union([u for u in ps(f.buffer(-.08).buffer(.08)) if u.area>1.2]);fills.append(f);r.setdefault('bay9',[]).append((a0,b0,sd));_k['runs']+=1
        # a tree in the pavement that has come out, at the ends where there is room
        for a,b,g in Q:
            for s in(a-2.0,b+2.0):
                if a0+T<s<b0-T and not any(abs(d-s)<3.4 for d in dk): out.append((l,s,sd,w,r));
        bank.append((l,a0,b0,sd,w,dk))
print('runs',runs,dict(_k),flush=True)
FU=unary_union(fills);FT_=STRtree(fills)
# drives inside such a run: the kerb is let down further out
for l,a0,b0,sd,w,dk in bank:
    for i in DKt.query(l,predicate='dwithin',distance=w/2+3.2):
        z=DK[int(i)];s=l.project(pt[z]);a,b=l.interpolate(max(0,s-.5)),l.interpolate(min(l.length,s+.5))
        if a0+2<s<b0-2 and ((b.x-a.x)*(pt[z].y-a.y)-(b.y-a.y)*(pt[z].x-a.x)>0)==(sd>0) and z not in movd: movd[z]=(PT[z][1]-math.cos(PT[z][3])*DEP,PT[z][2]-math.sin(PT[z][3])*DEP);_k['dropped kerbs moved out']+=1
for m in S['m']:
    o=[]
    for g in S['m'][m]:
        q=[fills[int(i)] for i in FT_.query(g,predicate='intersects')]
        if not q: o.append(g);continue
        d=g.difference(unary_union(q));o+=[u for u in ps(d) if u.area>.4]
    S['m'][m]=o
WT_=STRtree(S['w']);mer=collections.defaultdict(list);lon=[]
for f in [u for g in fills for u in ps(g)]:
    j=[(g.intersection(f.buffer(.3)).area,int(i)) for i in WT_.query(f,predicate='dwithin',distance=.3) for g in [S['w'][int(i)]]]
    if j: mer[max(j)[1]].append(f)
    else: lon.append(f)
gone=set()
for i,fs in mer.items():
    g=unary_union([S['w'][i]]+[f.buffer(.03,join_style=2) for f in fs]).buffer(.02).buffer(-.02);S['w'][i]=max(ps(g),key=lambda u:u.area);S['w']+=[u for u in ps(g) if u is not S['w'][i] and u.area>.3]
S['w']+=lon;_k['no pavement beside']=len(lon)
Z=FU.buffer(.12)
for k in('ed','bo','mo'): 
    T=STRtree(S[k]);hit={int(i) for f in fills for i in T.query(f.buffer(.12),predicate='intersects')};o=[]
    for i,g in enumerate(S[k]):
        if i in hit: o+=[u for u in ps(g.difference(unary_union([fills[int(j)].buffer(.12) for j in FT_.query(g,predicate='dwithin',distance=.2)])),'LineString') if u.length>.3]
        else: o.append(g)
    S[k]=o
MA=[g for m in S['m'] for g in S['m'][m]];MTT=STRtree(MA)
for f in fills:
    e=f.boundary.intersection(unary_union([MA[int(i)].intersection(f.buffer(1)) for i in MTT.query(f,predicate='dwithin',distance=.3)]).buffer(.08))
    e=linemerge(e) if e.geom_type=='MultiLineString' else e;S['ed']+=[u for u in ps(e,'LineString') if u.length>.4]
# lines of paint that lay where the pavement is now
S['mk']=[(t,u) for t,g in S['mk'] for u in (ps(g.difference(Z),'LineString') if g.intersects(Z) else [g]) if u.length>.3]
new=[]
for i,p in enumerate(PT):
    if i in movd: PT[i]=(p[0],round(movd[i][0],2),round(movd[i][1],2),*p[3:])
    elif p[0] in('grate','arrow','yield','giveway') and len(FT_.query(pt[i],predicate='dwithin',distance=.4)): kill.add(i);_k['gratings under the new pavement']+=1
for l,s,sd,w,r in out:
    p,q=l.interpolate(s-.5),l.interpolate(s+.5);h=math.dist((p.x,p.y),(q.x,q.y)) or 1;nx,ny=-(q.y-p.y)/h*sd,(q.x-p.x)/h*sd;c=l.interpolate(s);z=(c.x+nx*(w/2-1.25),c.y+ny*(w/2-1.25));n_=[PT[int(i)][0] for i in PTT.query(Point(z),predicate='dwithin',distance=2.6) if int(i) not in kill]
    if any(k in('lamp','signal','hydrant','busbox','round','gaslamp') or k[:3] in('zeb','bs_','sp_') for k in n_): continue
    new+=[('treepit',round(z[0],2),round(z[1],2),math.atan2(q.y-p.y,q.x-p.x),1),('round',round(z[0],2),round(z[1],2),round(random.Random(int(z[0]*9)).random()*6,2),.52)];_k['street trees']+=1
for i in kill:                                                # with a bay goes the car that stood in it
    if PT[i][0] in('kbay','lbay'): kill=kill|{int(z) for z in PTT.query(pt[i],predicate='dwithin',distance=.8) if PT[int(z)][0].startswith(('car','van'))}
# a bay is left only where the cars have a lane of 3 m each way
json.dump([(p[1],p[2]) for i,p in enumerate(PT) if i in kill and p[0]=='kbay'],open('/tmp/bt/gonebays.json','w'))
PT[:]=[p for i,p in enumerate(PT) if i not in kill]+new
json.dump([[round(l.interpolate((a+b)/2).x),round(l.interpolate((a+b)/2).y),round(b-a),w] for l,a,b,sd,w,dk in bank],open('/tmp/x/z155.json','w'))
print(dict(_k),flush=True)
