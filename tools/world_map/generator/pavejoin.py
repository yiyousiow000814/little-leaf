# exec'd in aftercare.py: no pavement stops in the grass. Along both sides of every street with a footway: short gaps are closed; an end that hangs in the open
# goes on to the next side road, path or gate, or is taken back to the last one; a petrol station has a footway past its front as far as the one across the road.
import numpy as np
from shapely.ops import substring
_ST=2.;YK9={'yard','court','court_d','plaza','plaza_d','parking','asphalt','platform','gravelc','quay','schoolyard','water','canalw','sandlot','snowlot'}
def _walktree(): return STRtree(S['w'])
_M9=[u for v in S['m'].values() for q in v for u in poly(q)];_MT9=STRtree(_M9)
_FU9=[frame(m,-.3,m.get('d',31),-m['r']/2,m['r']/2) for m in W['marks'] if m['t']=='fuel']
_Y9=[a['g'] for a in AR if a['k'] in YK9 and not a['g'].is_empty]+[b['g'] for b in BL];_YT9=STRtree(_Y9)
_WA9=[a['g'] for a in AR if a['k'] in('water','canalw','moat','pond','lake') and not a['g'].is_empty]+[u for g in pickle.load(open('/tmp/h/coast9.pkl','rb'))['RIVS'] for u in poly(g)];_WT9=STRtree(_WA9)
_PA9=[r['l'] for r in RD if r['c'] in('path','trail','steps','alley','track','ped') and r['l'].length>5];_PT9=STRtree(_PA9)
_ADD=[];_CUT=[]
def _side(r,sd):
    l=r['l'];n=int(l.length/_ST);off=r['w']/2+r['sw']/2+.25;P=[]
    for j in range(n+1):
        s=min(l.length,j*_ST);a,b=l.interpolate(max(0,s-1)),l.interpolate(min(l.length,s+1));d=math.hypot(b.x-a.x,b.y-a.y) or 1;c=l.interpolate(s);P.append((c.x-(b.y-a.y)/d*off*sd,c.y+(b.x-a.x)/d*off*sd))
    return P
def _state(P):
    pp=shapely.points(P);v=np.zeros(len(P),int);v[np.unique(_YT9.query(pp,predicate='intersects')[0])]=3;v[np.unique(_MT9.query(pp,predicate='intersects')[0])]=2;v[np.unique(_wt9.query(pp,predicate='intersects')[0])]=1;return v
def _strip(r,sd,a,b):                                     # a strip of footway beside r from a to b metres
    u=substring(r['l'],max(0,a),min(r['l'].length,b))
    if u.geom_type!='LineString' or u.length<.5: return None
    g=u.buffer((r['w']/2+r['sw'])*sd,single_sided=True,join_style=2).difference(u.buffer(r['w']/2-.05,cap_style=2))
    z=[_M9[i] for i in _MT9.query(g,predicate='intersects')]+[_WA9[i].buffer(.4) for i in _WT9.query(g,predicate='intersects')]+[b_['g'].buffer(.1) for b_ in (BL[i] for i in _bt9.query(g,predicate='intersects'))]+[f for f in _FU9 if f.intersects(g)]
    g=g.difference(unary_union(z)) if z else g;return [p for p in poly(g) if p.area>1.5]
_bt9=STRtree([b['g'] for b in BL]);_wt9=_walktree()
def _runs(v):
    j=0;o=[]
    while j<len(v):
        k=j
        while k+1<len(v) and v[k+1]==v[j]: k+=1
        o.append((int(v[j]),j,k));j=k+1
    return o
_fuel9=[Point(m['x'],m['y']) for m in W['marks'] if m['t']=='fuel']
def _goal(P,j,step,most):                                 # the next thing worth walking to: a side road, a path, a gate, a yard
    for k in range(1,int(most/_ST)):
        q=j+step*k
        if q<0 or q>=len(P): return None
        p=Point(P[q])
        if _v9[q] in(1,2,3): return q
        if len(_PT9.query(p,predicate='dwithin',distance=2.2)): return q
    return None
for r in RD:
    near=[f for f in _fuel9 if r['l'].distance(f)<9]
    if near and not r.get('sw') and r['c'] in('hw','rural','lane','street','main'): continue          # open country: nobody walks there
    if r['c'] not in('main','street','rural','lane') or not r.get('sw') or r.get('tn') or r['l'].length<20: continue
    T={sd:_side(r,sd) for sd in(1,-1)};V={sd:_state(T[sd]) for sd in T}
    if near:                                               # past the front of the station
        f=near[0];j=int(r['l'].project(f)/_ST);sd=max(T,key=lambda s:-Point(T[s][min(j,len(T[s])-1)]).distance(max((u for u in _FU9),key=lambda u:-u.distance(f)).centroid));v,o=V[sd],V[-sd]
        c=[k for k in range(len(o)) if o[k]==1]
        if c:
            lo=max(min(c),j-75);hi=min(max(c),j+75);e=_strip(r,sd,lo*_ST,hi*_ST);_ADD+=e or [];C['footway past a station, metres']+=int((hi-lo)*_ST);v[lo:hi+1]=np.where(v[lo:hi+1]==0,1,v[lo:hi+1])
    for sd in(1,-1):
        P,_v9,o=T[sd],V[sd],V[-sd];R=_runs(_v9)
        for q,(t,a,b) in enumerate(R):
            if t!=0: continue
            pv=R[q-1][0] if q else None;nx=R[q+1][0] if q+1<len(R) else None;L=(b-a+1)*_ST
            if pv==1 and nx in(1,2,3) and L<=130 or nx==1 and pv in(2,3) and L<=130: _ADD+=_strip(r,sd,a*_ST-2,b*_ST+2) or [];_v9[a:b+1]=1;C['gap in a footway closed']+=1
        R=_runs(_v9)
        for q,(t,a,b) in enumerate(R):
            if t!=1: continue
            for e,st,nb in((b,1,q+1),(a,-1,q-1)):
                if not(0<=nb<len(R)) or R[nb][0]!=0: continue
                w=R[nb];L=(w[2]-w[1]+1)*_ST
                if L<6: continue
                opp=0<=e+4*st<len(o) and (o[min(len(o)-1,max(0,e+4*st))]==1)
                g=_goal(P,e,st,150 if opp else 60)
                if g is not None: x,y=sorted((e,g));_ADD+=_strip(r,sd,x*_ST-1,y*_ST+1) or [];_v9[x:y+1]=1;C['footway goes on to the next way']+=1
                elif opp and (b-a+1)*_ST<60:
                    s=_strip(r,sd,a*_ST-1,b*_ST+1)
                    if s: _CUT.append((r,sd,a*_ST-1,b*_ST+1));C['stump of a footway taken away']+=1
                else: C['footway ends with the town' if not opp else 'one side goes on alone']+=1
if _CUT:
    _K=unary_union([r['l'].interpolate(0).buffer(.01) for r,*_ in _CUT[:1]]+[u for r,sd,a,b in _CUT for u in [substring(r['l'],max(0,a),min(r['l'].length,b)).buffer((r['w']/2+r['sw']+.4)*sd,single_sided=True)]])
    for i in list(_wt9.query(_K,predicate='intersects')):
        old=S['w'][i];new=poly(old.difference(_K).buffer(-.3).buffer(.3));S['w'][i]=max(new,key=lambda u:u.area) if new else Point(0,0).buffer(.01);S['w']+=[u for u in new if u is not S['w'][i] and u.area>3]
        z=next((a for a in AR if a['k']=='walk' and a['g'].equals(old)),None) or max((a for a in AR if a['k']=='walk' and a['g'].distance(old.representative_point())<.01),key=lambda a:a['g'].intersection(old).area,default=None)
        if z is not None:
            n=poly(z['g'].difference(_K).buffer(-.3).buffer(.3));AR.remove(z);AR+=[{**z,'g':u} for u in n if u.area>3]
if _ADD:
    U9=unary_union([u.buffer(.12) for u in _ADD]);WL9=[a for a in AR if a['k']=='walk' and a['g'].geom_type=='Polygon'];T9=STRtree([a['g'] for a in WL9]);proto={k:v for k,v in WL9[0].items() if k!='g'}
    import networkx as _nx
    G9=_nx.Graph();PU=poly(U9)
    for i,u in enumerate(PU):
        G9.add_node(('n',i))
        for j in T9.query(u.buffer(.3),predicate='intersects'): G9.add_edge(('n',i),('w',int(j)))
    dead=set()
    for c in _nx.connected_components(G9):
        g=unary_union([PU[i].buffer(.1) if k=='n' else WL9[i]['g'].buffer(.1) for k,i in c]).buffer(.25).buffer(-.35);near=_MT9.query(g,predicate='intersects')
        g=g.difference(unary_union([_M9[i] for i in near]).intersection(unary_union([PU[i] for k,i in c if k=='n']).buffer(3))) if len(near) else g
        for k,i in c:
            if k=='w': dead.add(id(WL9[i]))
        new=[u for u in poly(g) if u.area>3];AR+=[{**proto,'g':u} for u in new]
    AR[:]=[a for a in AR if id(a) not in dead];S['w']+=PU
    Z=U9.buffer(.9);shapely.prepare(Z);keep={'lamp','gaslamp','tactile','stopline','drain','sign','busstop','stop'}
    n=len(PT);PT[:]=[p for p in PT if p[0] in keep or p[0].startswith('zeb') or 'sign' in p[0] or not Z.contains(Point(p[1],p[2]))];C['things on the new footway']+=n-len(PT)
    for l in list(LN):
        if l['k'] in('hedge','fence','lowwall','stonewall','whitewall','swale','verge','hedgerow') and l['l'].intersects(Z):
            q=[u for u in line(l['l'].difference(Z)) if u.length>5];LN.remove(l);LN+=[{**l,'l':u} for u in q];C['hedges and ditches cut']+=1
    for a in AR:
        if a['k'] in('garden','jgarden','park','lawn','grass_p') and a['g'].intersects(Z) and a['g'].area<20000: n_=max(poly(a['g'].difference(U9)),key=lambda u:u.area,default=None);a['g']=n_ if n_ is not None else a['g']
    print('new footway m2',round(U9.area),[tuple(round(v) for v in u.centroid.coords[0]) for u in sorted(PU,key=lambda u:-u.area)[:14]])
