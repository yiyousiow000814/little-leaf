# bus stops where nobody lives go; bays get soft ends; every stop beside a wide road gets a crossing with an island in the middle
import numpy as np,math,json,pickle
from collections import Counter
from shapely.geometry import LineString,Point,Polygon,box
from shapely.ops import unary_union,substring,linemerge
from shapely.strtree import STRtree
_C5=Counter()
def _pl5(g,a=.5): return [u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>a]
def _ls5(g):
    if g.geom_type=='MultiLineString': g=linemerge(g)
    return [u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>.3]
N5=json.load(open('/tmp/h/net1.json'))['nodes'];OUT5=[364,362,382,368,408]
R5=[r for r in RD if r['c'] in('hw','main','rural','street','lane') and not r.get('gone') and r['l'].length>5];AX5=[LineString([c[:2] for c in r['l'].coords]) for r in R5];T5=STRtree(AX5)
BB=[p for p in PT if p[0]=='busbox'];SH=[p for p in PT if p[0][:3]=='bs_'];WG=list(S['w']);WT5=STRtree(WG);ZP=[p for p in PT if p[0][:3]=='zeb'];BLT=STRtree([b['g'] for b in BL]);RLT=STRtree([LineString([c[:2] for c in r['l'].coords]) for r in W['rails'] if not r.get('gone')])
WAT=STRtree([a['g'] for a in AR if a.get('g') is not None and a['k'] in('water','canalw','pond')]);AWT={id(a['g']):a for a in AR if a.get('g') is not None and a['k']=='walk'};LT5=STRtree([l['l'] for l in LN if l['k'] in('lowwall','stonewall','wall','fence','whitewall','mudwall','adobewall')]);TRM=STRtree([l['l'] for l in LN if l['k'] in('tram','tram1')])
def fr(l,s):
    s=min(max(s,0),l.length);a,b=l.interpolate(max(0,s-1.5)),l.interpolate(min(l.length,s+1.5));L=math.dist((a.x,a.y),(b.x,b.y)) or 1;p=l.interpolate(s);return p.x,p.y,(b.x-a.x)/L,(b.y-a.y)/L
def off(l,s,o): x,y,u,v=fr(l,s);return x-v*o,y+u*o
def sso(l,p): s=l.project(Point(p));x,y,u,v=fr(l,s);return s,-(p[0]-x)*v+(p[1]-y)*u
def band(l,s0,s1,f0,f1,st=1.):
    q=np.linspace(s0,s1,max(2,int((s1-s0)/st)+1));g=Polygon([off(l,s,f0(s)) for s in q]+[off(l,s,f1(s)) for s in q[::-1]]).buffer(0);return g
ZONE=[];DELW=[];ADDW=[];DELM=[];ADDM={k:[] for k in S['m']};DELE=[];ADDE=[];KILL=set();NEWP=[];HCUT=[];NEWL=[];ECUT=[]
_wa5=next(a for a in AR if a['k']=='walk' and not a.get('t'))
def matat(p):
    for k,v in _mt.items():
        for i in v[0].query(Point(p),predicate='dwithin',distance=.2): return k
    return None
_mt={k:(STRtree(v),v) for k,v in S['m'].items() if v}
STOP=[]
for i,n in enumerate(N5):
    if n[3]!='b' : continue
    b=[p for p in BB if math.dist(p[1:3],n[1:3])<60]
    if not b: continue
    j=int(T5.query_nearest(Point(n[1],n[2]))[0]);r=R5[j];l=AX5[j]
    # one road axis past its end counts too
    e=[]
    for p in b:
        s,o=sso(l,p[1:3])
        if abs(o)<r['w']/2+4 and 0<s<l.length: e.append((s,o,p))
    if e: STOP.append(dict(i=i,n=n,r=r,l=l,b=e))
def pads(q):
    H=[]
    for s,o,p in q['b']:
        ok=0
        for k in WT5.query(Point(p[1:3]),predicate='dwithin',distance=5):
            g=WG[int(k)]
            if g.area<150 and g.length<100 and sso(q['l'],(g.centroid.x,g.centroid.y))[1]*o>0: H.append((s,o,p,g));ok=1;break
        if not ok and abs(o)>q['r']['w']/2+.3 and (matat(off(q['l'],s,(1 if o>0 else -1)*(q['r']['w']/2+1.6)))): H.append((s,o,p,Point(p[1:3]).buffer(.1)))  # the bay lies in a longer pavement
    return H
def redo(q,away=False):
    r,l=q['r'],q['l'];w=r['w']/2;P=pads(q);q['pads']=P;q['prof']={}
    for s,o,p,g in P:
        H=g.convex_hull.buffer(.15);sg=1 if o>0 else -1;rib=l.buffer(w+.02,cap_style=2);m=matat(off(l,s,sg*(w+.6))) or matat((l.interpolate(s).x,l.interpolate(s).y));DELW.append(g);DELM.append(H.difference(rib));DELE.append(H.difference(l.buffer(w-.05)).buffer(.3));bay=m and matat(off(l,s,sg*(w+1.6)))
        Z0=band(l,max(0,s-24),min(l.length,s+24),lambda x:sg*(w+.02),lambda x:sg*(w+6.4))
        for k in T5.query(Z0.buffer(4),predicate='intersects'):
            if R5[int(k)] is not r: Z0=Z0.difference(AX5[int(k)].buffer(R5[int(k)]['w']/2+4.5))
        Z0=max(_pl5(Z0,.1) or [Polygon()],key=lambda u:-u.distance(l.interpolate(s)));q.setdefault('ends',{})[sg]=[]
        if bay or away: ZONE.append(Z0);DELM.append(Z0);DELE.append(Z0)
        if away:
            for z in SH+BB:
                if math.dist(z[1:3],p[1:3])<9: KILL.add(id(z))
            continue
        D=(lambda x,s=s:2.8*(1-(lambda t:t*t*(3-2*t))(min(1,max(0,(abs(x-s)-8.6)/13.))))) if bay else (lambda x:0.)
        q['prof'][sg]=(s,D,bool(bay))
        if bay: ADDM[m].append(band(l,max(0,s-21.6),min(l.length,s+21.6),lambda x:sg*(w-.05),lambda x:sg*(w+D(x))))
def okz(q,s):                                                   # is there room to cross here
    r,l=q['r'],q['l'];w=r['w']/2
    if s<12 or s>l.length-12: return False
    x,y,u,v=fr(l,s);Z=LineString([off(l,s,-w-2.6),off(l,s,w+2.6)]);B=Z.buffer(2.2)
    if any(math.dist(z[1:3],(x,y))<40 for z in ZP): return False
    for g in list(r.get('br') or [])+list(r.get('tn') or []):
        if g.distance(Point(x,y))<14: return False
    for k in T5.query(Z.buffer(9),predicate='intersects'):
        if R5[int(k)] is not r: return False
    a=fr(l,s-14);b=fr(l,s+14)
    if a[2]*b[2]+a[3]*b[3]<.93: return False
    if len(BLT.query(B,predicate='intersects')) or len(RLT.query(Z.buffer(12),predicate='intersects')) or len(WAT.query(B,predicate='intersects')) or len(TRM.query(B,predicate='intersects')) or len(LT5.query(Z,predicate='intersects')): return False
    return True
def cross(q,s,strip=True):
    r,l=q['r'],q['l'];W2=r['w']/2;x,y,u,v=fr(l,s);t=math.atan2(v,u);isl=r['w']>=11 and not len(TRM.query(Point(x,y),predicate='dwithin',distance=6))
    if isl:
        h=(r['w']-2.2)/2;m=max(4,round(h))
        for k in(1,-1): c=off(l,s,k*(W2-h/2));NEWP.append((f'zeb{m}',c[0],c[1],t+math.pi/2,h/m))
        NEWP.append(('refuge',x,y,t,1.13));_C5['islands']+=1
        a=lambda z:1.15*(lambda t:t*t*(3-2*t))(min(1,max(0,(24-abs(z))/19.)))
        for k in(1,-1):
            for e in(1,-1): NEWL.append(('e',LineString([off(l,s+e*z,k*a(z)) for z in np.linspace(3.9,24,22)])))
        HCUT.append((r,band(l,max(0,s-24.5),min(l.length,s+24.5),lambda z:-.8,lambda z:.8)))
    else: m=max(4,min(16,round(r['w'])));NEWP.append((f'zeb{m}',x,y,t+math.pi/2,r['w']/m));HCUT.append((r,band(l,s-3.2,s+3.2,lambda z:-.8,lambda z:.8)))
    ECUT.append(LineString([off(l,s,-W2),off(l,s,W2)]).buffer(1.75,cap_style=2))
    for k in(1,-1): c=off(l,s,k*(W2+.75));NEWP.append(('tactile',c[0],c[1],t,1))
    c=off(l,s+3.2,W2+1.7);NEWP.append(('lamp',c[0],c[1],t,1));ZP.append(('zeb',x,y));_C5['crossings']+=1
FAIL=[]
for q in STOP:
    if q['i'] in OUT5: redo(q,True);_C5['stops gone']+=1;continue
    if q['r']['c'] not in('hw','rural','lane','main','street'): continue
    big=q['r']['w']>=7;redo(q) if big else q.update(pads=[],prof={})
    l,r=q['l'],q['r'];w=r['w']/2;s0=np.mean([b[0] for b in q['b']]);two=len({b[1]>0 for b in q['b']})==2;have=any(math.dist(z[1:3],(l.interpolate(s0).x,l.interpolate(s0).y))<62 for z in ZP);sz=None
    if two and not have:
        lo,hi=min(b[0] for b in q['b']),max(b[0] for b in q['b'])
        for d in (24.5,27,30,34,38,43,48,55):
            for e in((hi+d),(lo-d)):
                if sz is None and okz(q,e): sz=e
            if sz is not None: break
        if sz is None and big is False:
            for d in(12,14,17,20):
                for e in((hi+d),(lo-d)):
                    if sz is None and okz(q,e): sz=e
        if sz is None: FAIL.append((q['i'],q['n'][0],r['c'],r['w']))
        else: cross(q,sz)
    # pavement: behind the bay, and on to the crossing, on both sides
    for sg in(1,-1):
        pf=q['prof'].get(sg)
        if pf:
            s,D,bay=pf;a,b=s-13.,s+13.
            if sz is not None: a,b=min(a,sz-2.6),max(b,sz+2.6)
        elif sz is not None:
            b5=[b for b in q['b'] if b[1]*sg>0];a0=b5[0][0] if b5 else sz;D=lambda x:0.;a,b=min(sz-2.6,a0),max(sz+2.6,a0)
            c=Point(off(l,sz,sg*(w+1)));
            if len(WT5.query(c,predicate='dwithin',distance=.3)): continue
        else: continue
        if pf and D(s)>0:                                       # the pavement goes on on this side: meet it
            for e,sgn in((-24.,-1),(24.,1)):
                if 1<s+e+sgn*1.5<l.length-1 and len(WT5.query(Point(off(l,s+e+sgn*1.5,sg*(w+1.4))),predicate='intersects')):
                    if sgn<0: a=min(a,s-24.2)
                    else: b=max(b,s+24.2)
        a,b=max(1,a),min(l.length-1,b);g=band(l,a,b,lambda x:sg*(w+D(x)+.02),lambda x:sg*(w+D(x)+2.9));g=g.buffer(-.9).buffer(.9).union(band(l,a+.7,b-.7,lambda x:sg*(w+D(x)+.02),lambda x:sg*(w+D(x)+1.2)));ADDW.append((g,band(l,a,b,lambda x:sg*(w+D(x)-.25),lambda x:sg*(w+D(x)+.25))))
        if pf:                                                  # shelter at the back of the pavement
            for z in SH:
                zs,zo=sso(l,z[1:3])
                if zo*sg>0 and abs(zs-s)<9 and abs(zo)<w+9: KILL.add(id(z));c=off(l,zs,sg*(w+D(zs)+2.05));NEWP.append((z[0],c[0],c[1])+tuple(z[3:]));break
# other wide roads: a crossing that goes over in one stretch gets its island too
for p in list(ZP):
    if len(p)<5: continue
    L=int(p[0][3:])*p[4]
    if L<10.6 or any(q[0]=='refuge' and math.dist(q[1:3],p[1:3])<5 for q in PT+NEWP) or len(TRM.query(Point(p[1:3]),predicate='dwithin',distance=6)): continue
    j=int(T5.query_nearest(Point(p[1:3]))[0]);r,l=R5[j],AX5[j]
    if r['w']<11 or r['c'] not in('hw','main'): continue
    s,o=sso(l,p[1:3])
    if s<10 or s>l.length-10: continue
    KILL.add(id(p));x,y,u,v=fr(l,s);t=math.atan2(v,u);h=(L-2.2)/2;m=max(4,round(h))
    for k in(1,-1): c=off(l,s,o+k*(L/2-h/2));NEWP.append((f'zeb{m}',c[0],c[1],p[3],h/m))
    NEWP.append(('refuge',p[1],p[2],t,1.13));_C5['islands in old crossings']+=1;HCUT.append((r,band(l,max(0,s-6),min(l.length,s+6),lambda z:-.8,lambda z:.8)))
print(dict(_C5),'no place to cross',FAIL)
# ---- write it all
wt=STRtree([g for g,_ in ADDW]) ;dw={id(g) for g in DELW};DM=unary_union(DELM);AM=[g for v in ADDM.values() for g in v];AMu=unary_union(AM)
ZN=[z for z in ZONE if not z.is_empty];ZT=STRtree(ZN);keep=[]
def cutz(g):
    i=ZT.query(g,predicate='intersects');return [g] if not len(i) else _pl5(g.difference(unary_union([ZN[int(j)] for j in i])).buffer(-.12).buffer(.12),1.5)
for g in S['w']:
    if id(g) not in dw: keep+=cutz(g)
_A5=[]
for a in AR:
    if a['k']=='walk' and a.get('g') is not None and len(ZT.query(a['g'],predicate='intersects')): _A5+=[{**a,'g':u} for u in cutz(a['g'])]
    else: _A5.append(a)
AR[:]=_A5
KT=STRtree(keep)
def eqd(a): return any(g.intersection(a).area>.6*a.area for g in DELW if g.distance(a)<1)
AR[:]=[a for a in AR if not(a['k']=='walk' and a.get('g') is not None and a['g'].area<150 and eqd(a['g']))]
for k,v in S['m'].items():
    o=[]
    for g in v:
        if g.intersects(DM):
            h=g.difference(DM);o+=_pl5(h,1)
        else: o.append(g)
    S['m'][k]=o
S['w'][:]=keep
MT={k:STRtree(v) for k,v in S['m'].items() if v}
for k,v in ADDM.items():
    for g in v:                                                 # one surface with the road it belongs to
        ids=[int(i) for i in STRtree(S['m'][k]).query(g.buffer(.1),predicate='intersects')];
        if ids: b=max(ids,key=lambda i:S['m'][k][i].area);u=_pl5(S['m'][k][b].union(g).buffer(.3).buffer(-.3).union(S['m'][k][b]).union(g).buffer(.03).buffer(-.03),1);S['m'][k][b]=max(u,key=lambda x:x.area)
        else: S['m'][k].append(g)
AM_=STRtree([g for v in S['m'].values() for g in v]);MG=[g for v in S['m'].values() for g in v];bt=BLT;nw=0
DE=unary_union(DELE+[g.buffer(.3) for g,_ in ADDW]) if DELE or ADDW else Point(0,0);S['ed'][:]=[u for e in S['ed'] for u in(_ls5(e.difference(DE)) if e.intersects(DE) else [e])]
for g,kb in ADDW:
    c=[keep[int(i)] for i in KT.query(g,predicate='intersects')]+[MG[int(i)] for i in AM_.query(g,predicate='intersects')]+[a for a in [BL[int(i)]['g'].buffer(.05) for i in bt.query(g,predicate='intersects')]]
    h=g.difference(unary_union(c)) if c else g
    for u in _pl5(h,1.5):
        if u.buffer(-.72).is_empty: continue
        S['w'].append(u);AR.append({**{q:v for q,v in _wa5.items() if q!='g'},'g':u});nw+=1;S['ed'].extend(_ls5(u.exterior.intersection(kb)))
HR=STRtree([g for _,g in HCUT]);HG=[g for _,g in HCUT];ET=STRtree(ECUT);q=[]
for t,l in S['mk']:
    if t in('h','m'):
        c=[HG[int(i)] for i in HR.query(l,predicate='intersects')];l2=[l] if not c else _ls5(l.difference(unary_union(c)))
    elif t=='e': c=[ECUT[int(i)] for i in ET.query(l,predicate='intersects')];l2=[l] if not c else _ls5(l.difference(unary_union(c)))
    else: l2=[l]
    q+=[(t,u) for u in l2]
S['mk'][:]=q+NEWL
NP=STRtree([g for g,_ in ADDW]+AM);n0=len(PT);DPAD=STRtree([g.convex_hull for g in DELW]);grow={'oak','birch','pine','fir','maple','olive','jpine','tree','palm','acacia','bush','shrub','rock','rocks','redrock','pebbles','reed','tuft','flowers','fern','leaves','stump','log'}
PT[:]=[p for p in PT if id(p) not in KILL and not(p[0] in grow and len(NP.query(Point(p[1:3]),predicate='dwithin',distance=1.8 if p[0] in('oak','birch','pine','fir','maple','olive','jpine','tree','palm','acacia') else .5)))]+NEWP
print('points',n0,'->',len(PT),'new pavement',nw)
json.dump(OUT5,open('/tmp/h/stops_out.json','w'))

_sp=STRtree([Point(q['n'][1:3]) for q in STOP])
def _op5(g):
    if not len(_sp.query(g,predicate='dwithin',distance=30)): return [g]
    o=g.buffer(-.4).buffer(.41,join_style=2).intersection(g);return [g] if g.area-o.area<1.2 else _pl5(o,1.5)
S['w'][:]=[u for g in S['w'] for u in _op5(g)];AR[:]=[x for a in AR for x in([{**a,'g':u} for u in _op5(a['g'])] if a['k']=='walk' and a.get('g') is not None else [a])]
