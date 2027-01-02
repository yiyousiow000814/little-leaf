# paths in parks as one net: fewer of them, each goes somewhere, round joints; ground of the old lanes becomes lawn
import math,json,collections,shapely,time
import numpy as np,networkx as nx
from shapely.geometry import Point,LineString,Polygon,MultiPoint,box
from shapely.ops import unary_union,nearest_points
from shapely.strtree import STRtree
from skimage.morphology import medial_axis
from skimage.draw import polygon as _dpoly
_u=collections.Counter()
def ps(g,t='Polygon'): return [q for q in getattr(g,'geoms',[g]) if q.geom_type==t and not q.is_empty]
def uu(L):
    L=[g for g in L if not g.is_empty]
    if not L: return Polygon()
    try: return unary_union(L)
    except Exception: return shapely.union_all([g.buffer(0) for g in L],grid_size=.01)
def chaik(c,n=3):
    c=[tuple(p[:2]) for p in c]
    for _ in range(n):
        o=[c[0]]
        for a,b in zip(c,c[1:]): o+=[(a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75)]
        c=o+[c[-1]]
    return c
def soft(L,cut=5):
    # every corner is drawn round, at most `cut` metres from the corner
    c=[tuple(p[:2]) for p in L.coords];o=[c[0]]
    for a,b,d in zip(c,c[1:],c[2:]):
        la=math.dist(a,b);lb=math.dist(b,d);m=min(cut,la*.48,lb*.48)
        if m<.15: o.append(b);continue
        p=(b[0]+(a[0]-b[0])*m/la,b[1]+(a[1]-b[1])*m/la);q=(b[0]+(d[0]-b[0])*m/lb,b[1]+(d[1]-b[1])*m/lb)
        for i in range(9): t=i/8;o.append((p[0]*(1-t)**2+2*b[0]*t*(1-t)+q[0]*t*t,p[1]*(1-t)**2+2*b[1]*t*(1-t)+q[1]*t*t))
    o.append(c[-1]);return LineString([p for i,p in enumerate(o) if not i or math.dist(p,o[i-1])>.02])
KS=box(8815,7150,8921,7258)      # 拾穗街 in 小叶镇, planned by hand
pwi=[i for i,a in enumerate(AR) if a['k']=='pkwalk'];goneA=set();goneP=set();newA=[];newP=[];Z=[]
circ=lambda g:4*math.pi*g.area/g.length**2>.86
WAYS=S['w']+S['f']+[g for m in S['m'] for g in S['m'][m]]+[r['l'].buffer(r['w']/2) for r in RD if not r.get('gone') and r['c'] in('track','trail','steps','path','ped','alley') and r['l'].length>2]+[a['g'] for a in AR if a['k'] in('asphalt','parking','gravelc','coach','quay','platform','forecourt','walk','plaza','plaza_d','spot','deck','pier','boardwalk','playground','track','court_d','schoolyard')]
WT=STRtree(WAYS);BT=STRtree([b['g'] for b in BL]);PTG=[Point(p[1:3]) for p in PT];PTT=STRtree(PTG)
OB=[a['g'] for a in AR if a['k'] in('garden','jgarden','court','veg','vegbed','paddy','water','pond','lake','track','sandlot','snowlot','pool','sandp','flower','turf','turfgrass','reedbed','hotspring')]+[l['l'].buffer(.3) for l in LN if l['k'] in('fence','hedge','lowwall','whitewall','mudwall','adobewall','wall2','stonewall','wall','ditch','canal','brook')]+[r['l'].buffer(2.4) for r in W['rails'] if not r.get('gone')]+[b['g'].buffer(.35) for b in BL];OT=STRtree(OB)
ALW=[a['g'] for a in AR if a['k'] in('pier','deck')]
hedgeok=lambda ln,old:uu([shapely.clip_by_rect(OB[int(j)].buffer(0),*box(*ln.bounds).buffer(1).bounds) for j in OT.query(ln,predicate='intersects')]).intersection(ln.difference(old)).area
POI=STRtree([Point(p['x'],p['y']) for p in W['pois']])
def net(U,rs=.25):
    # the middle lines of the paths and how wide they are
    x0,y0,x1,y1=U.bounds;x0-=1;y0-=1;w=int((x1-x0+2)/rs);h=int((y1-y0+2)/rs)
    if w*h>9e6: return None
    M=np.zeros((h,w),bool)
    for p in ps(U):
        for k_,r in enumerate([p.exterior]+list(p.interiors)):
            c=np.array(r.coords);rr,cc=_dpoly((c[:,1]-y0)/rs,(c[:,0]-x0)/rs,(h,w));M[rr,cc]=k_==0
    sk,D=medial_axis(M,return_distance=True,rng=1);Y,X=np.nonzero(sk);idx={(a,b):i for i,(a,b) in enumerate(zip(Y,X))};G=nx.Graph()
    for (a,b) in idx:
        G.add_node((a,b))
        for da,db in((0,1),(1,0),(1,1),(1,-1)):
            q=(a+da,b+db)
            if q in idx and not(da and db and ((a+da,b) in idx or (a,b+db) in idx)): G.add_edge((a,b),q)
    J=[n for n in G if G.degree(n)!=2];E=[];seen=set();js=set(J)
    for n in J:
        for m in G[n]:
            if (n,m) in seen: continue
            ch=[n,m];seen.add((n,m))
            while ch[-1] not in js:
                nx_=[q for q in G[ch[-1]] if q!=ch[-2]]
                if not nx_: break
                ch.append(nx_[0])
            seen.add((ch[-1],ch[-2]));E.append(ch)
    lone=[c for c in nx.connected_components(G) if not (c&js) and len(c)>8]
    for c in lone:
        s=next(iter(c));ch=[s];p=None;q=s
        while True:
            n_=[m for m in G[q] if m!=p]
            if not n_: break
            p,q=q,n_[0];ch.append(q)
            if q==s: break
        E.append(ch)
    xy=lambda n:(x0+n[1]*rs,y0+n[0]*rs)
    return [dict(a=c[0],b=c[-1],c=[xy(n) for n in c],w=float(np.median([D[n] for n in c]))*rs*2) for c in E],xy,D,rs
def rebuild(U,circles):
    r=net(U)
    if not r: return None
    E,xy,D,rs=r;rad=lambda n:D[n]*rs
    pos={}
    for e in E: pos[e['a']]=xy(e['a']);pos[e['b']]=xy(e['b'])
    fil=lambda e:[p for p in e['c']]
    G=nx.MultiGraph()
    for i,e in enumerate(E): G.add_edge(e['a'],e['b'],key=i,L=LineString(e['c']) if len(e['c'])>1 else None,w=e['w'])
    # little branches of the middle line that only point into a corner
    while True:
        k=None
        for n in list(G):
            if G.degree(n)==1:
                a,b,i,d=next(iter(G.edges(n,keys=True,data=True)));l=d['L'].length if d['L'] else 0
                if l<rad(b)*1.25+.4 and G.degree(b)>1: k=(a,b,i,n);break
        if not k: break
        G.remove_edge(*k[:3]);G.remove_node(k[3])
    def melt():
        ch=True
        while ch:
            ch=False
            for n in list(G):
                if G.degree(n)==2:
                    es=list(G.edges(n,keys=True,data=True))
                    if len(es)!=2 or es[0][1]==n or es[1][1]==n: continue
                    (_,p,i,d),(_,q,j,f)=es
                    if d['L'] is None or f['L'] is None: continue
                    c=list(d['L'].coords);e=list(f['L'].coords);P=pos[n]
                    if math.dist(c[-1],P)>math.dist(c[0],P): c=c[::-1]
                    if math.dist(e[0],P)>math.dist(e[-1],P): e=e[::-1]
                    if len(c+e[1:])<2: continue
                    G.remove_node(n);G.add_edge(p,q,L=LineString(c+e[1:]),w=(d['w']*len(c)+f['w']*len(e))/(len(c)+len(e)));ch=True
    melt()
    # joints that lie close together are one joint
    H=nx.Graph();H.add_nodes_from(G)
    for a,b,i,d in list(G.edges(keys=True,data=True)):
        if a!=b and d['L'] is not None and d['L'].length<3.2 and G.degree(a)>2 and G.degree(b)>2: H.add_edge(a,b)
        elif d['L'] is None and a!=b: H.add_edge(a,b)
    mp={}
    for c in nx.connected_components(H):
        n=min(c);P=np.mean([pos[q] for q in c],0)
        for q in c: mp[q]=n
        pos[n]=tuple(P)
    G2=nx.MultiGraph()
    for a,b,d in G.edges(data=True):
        a_,b_=mp[a],mp[b]
        if d['L'] is None or (a_==b_ and d['L'].length<9): continue
        L=d['L'].simplify(.55);c=list(L.coords)
        if a_==b_ or math.dist(c[0],pos[a_])<=math.dist(c[-1],pos[a_]): c=[pos[a_]]+c[1:-1]+[pos[b_]]
        else: c=[pos[b_]]+c[1:-1]+[pos[a_]]
        c=[p for i,p in enumerate(c) if not i or math.dist(p,c[i-1])>.05]
        if len(c)>1: G2.add_edge(a_,b_,L=LineString(c).simplify(.5),w=max(1.6,min(d['w'],4.2)))
    return G2,pos
def ways_near(p,d): return [int(j) for j in WT.query(Point(p),predicate='dwithin',distance=d)]
PLAIN={'round','pine','sakura','ginkgo','redmaple','birch','palm','bush','shrub','rock','cedar','maple','fruit','flowers','tuft','stone','bench','lamp','blooms','flowerbed','grate','pottedtree','bike','bin','litter','dropk','dropw','tactile','hydrant','car','car2','bamboo','fern','grass','cat','dog','bird','pigeon','duck'}
def big(p): return p[0] not in PLAIN or p[4]>1.35
def goal(p):
    q=Point(p)
    if len(POI.query(q,predicate='dwithin',distance=7)) or len(BT.query(q,predicate='dwithin',distance=2.6)): return 1
    return any(big(PT[int(j)]) for j in PTT.query(q,predicate='dwithin',distance=5))
groups=[]
ACT=[i for i in pwi if not AR[i]['g'].intersects(KS) or AR[i]['g'].centroid.y>7258]
for i in pwi:
    if i not in ACT: goneA.add(i)
CI=[i for i in ACT if circ(AR[i]['g']) and AR[i]['g'].area>9];UU=uu([AR[i]['g'].buffer(.12) for i in ACT if i not in CI]);CT=STRtree([AR[i]['g'] for i in CI] or [Point(0,0)])
comp=ps(UU);AG=STRtree([AR[i]['g'] for i in ACT]);t0=time.time();print('nets',len(comp),flush=True)
def outline(G,pos,U,cs):
    out=[];ends=[]
    base=uu([U]+cs)
    for a,b,d in G.edges(data=True):
        L=d['L'];c=list(L.coords)
        for n in(a,b):
            if G.degree(n)==1:
                P=pos[n];w=ways_near(P,d['w']/2+1.6);rev=math.dist(c[0],P)>math.dist(c[-1],P)
                if w:
                    q=nearest_points(Point(P),WAYS[w[0]])[1];v=(q.x-P[0],q.y-P[1]);l=math.hypot(*v)
                    e=(q.x+(v[0]/l*.4 if l>.01 else 0),q.y+(v[1]/l*.4 if l>.01 else 0))
                    if l>.05: c=(c+[e]) if rev else ([e]+c)
        S_=soft(LineString(c),6);g=S_.buffer(d['w']/2)
        if hedgeok(g,base)>.35:
            S_=soft(LineString(c),2);g=S_.buffer(d['w']/2)
            if hedgeok(g,base)>.35: g=g.intersection(base.buffer(.2))
        out.append(g)
    Q=uu(out+cs);R=Q.buffer(1.5).buffer(-1.5)
    add=R.difference(Q)
    if hedgeok(add,base)>.1: R=uu([Q]+[p for p in ps(add) if hedgeok(p,base)<.05])
    return R
SM=[]
for U in comp:
    if U.area<14: continue
    ids=[ACT[int(j)] for j in AG.query(U,predicate='intersects') if ACT[int(j)] not in CI and AR[ACT[int(j)]]['g'].representative_point().within(U)]
    cs=[AR[CI[int(j)]]['g'] for j in CT.query(U,predicate='dwithin',distance=.4)] if CI else []
    try: r=rebuild(uu([U]+cs),cs)
    except Exception as x_: _u['net not read']+=1;print('?',x_,U.centroid.wkt);continue
    if not r: _u['net too large']+=1;continue
    G,pos=r
    if not G.number_of_edges(): continue
    changed=False
    # ends that lead nowhere
    for _ in range(6):
        k=None
        for n in list(G):
            if G.degree(n)==1:
                a,b,i,d=next(iter(G.edges(n,keys=True,data=True)));P=pos[n]
                if ways_near(P,d['w']/2+1.6) or goal(P) or any(c.distance(Point(P))<1.5 for c in cs): continue
                if d['L'].length<16 and G.degree(b)>1: k=(a,b,i,n);break
        if not k: break
        Z.append((*pos[k[3]],'end'));G.remove_edge(*k[:3]);G.remove_node(k[3]);changed=True;_u['ends to nowhere taken out']+=1
    # narrow bits of lawn between paths that run side by side
    for _ in range(14):
        zb=box(*U.bounds).buffer(4);wy=uu([shapely.clip_by_rect(WAYS[int(j)].buffer(0),*zb.bounds) for j in WT.query(zb,predicate='intersects')] )
        eg=[(a,b,i,d['L'].buffer(d['w']/2)) for a,b,i,d in G.edges(keys=True,data=True)];al=uu([wy.buffer(.1)]+[g.buffer(.1) for *_,g in eg]+[c.buffer(.1) for c in cs]);bad=[]
        for p in ps(al):
            for h in p.interiors:
                h=Polygon(h);th=2*h.area/h.length
                if 1<h.area<190 and (th<2.7 or h.area<45) and not len(BT.query(h.buffer(-.2),predicate='intersects')) and not any(big(PT[int(j)]) for j in PTT.query(h,predicate='intersects')): bad.append((th,h))
        done=False
        for th,h in sorted(bad,key=lambda q:q[0]):
            cand=[]
            for a,b,i,g in eg:
                if g.distance(h)>.25: continue
                sh=g.buffer(.4).intersection(h.exterior).length
                if sh<2: continue
                H=G.copy();H.remove_edge(a,b,i)
                # what is left must still hang together, over the streets too
                ok=True
                for n in(a,b):
                    if H.degree(n)==0:
                        if not ways_near(pos[n],2.6): ok=ok and not goal(pos[n])
                    else:
                        cc=nx.node_connected_component(H,n);ok=ok and any(ways_near(pos[m],2.6) for m in cc)
                if ok: cand.append((sh/g.area**.5+ (0 if G.degree(a)>1 and G.degree(b)>1 else .5),g.area,a,b,i))
            if cand:
                _,_,a,b,i=max(cand,key=lambda q:(q[0]));m=G[a][b][i]['L'].interpolate(.5,True);Z.append((m.x,m.y,'pair'));G.remove_edge(a,b,i);[G.remove_node(n) for n in{a,b} if G.degree(n)==0];_u['paths beside another taken out']+=1;changed=done=True;break
        if not done: break
    # joints left with two arms become one run
    for n in list(G):
        if G.degree(n)==2:
            es=list(G.edges(n,keys=True,data=True))
            if len(es)==2 and es[0][1]!=n and es[1][1]!=n and not any(c.distance(Point(pos[n]))<.5 for c in cs):
                (_,p,i,d),(_,q,j,f)=es;c=list(d['L'].coords);e=list(f['L'].coords);P=pos[n]
                if math.dist(c[-1],P)>math.dist(c[0],P): c=c[::-1]
                if math.dist(e[0],P)>math.dist(e[-1],P): e=e[::-1]
                G.remove_node(n);G.add_edge(p,q,L=LineString(c+e[1:]),w=max(d['w'],f['w']))
    # ends that stay get a small place with a seat
    seat=[]
    for n in list(G):
        if G.degree(n)==1:
            d=next(iter(G.edges(n,data=True)))[2];P=pos[n]
            if not ways_near(P,d['w']/2+1.6) and not goal(P) and not any(c.distance(Point(P))<1.5 for c in cs):
                c_=Point(P).buffer(2.4)
                if hedgeok(c_,U)<.1: seat.append(c_);cs.append(c_);_u['places at the end of a path']+=1;Z.append((*P,'seat'))
    R=outline(G,pos,U,cs) if G.number_of_edges() else uu(cs)
    old=uu([AR[i]['g'] for i in ids]);same=R.symmetric_difference(uu([old]+cs)).area
    if same<.04*old.area and not changed: _u['nets as before']+=1;continue
    # nothing may lose its way: every end of the old net on a street of its own keeps one
    goneA|=set(ids);_u['nets drawn anew']+=1
    for p in ps(R):
        if p.area>3: newA.append(dict(k='pkwalk',g=p.simplify(.03),pri=2.3))
    SM.append((R,old,seat))
print(dict(_u),round(time.time()-t0),flush=True)
# 拾穗街: one walk through the green, two short ways to the streets beside it
q_=lambda *P:[(8850+(x-750)/9,7225+(y-650)/9) for x,y in zip(P[::2],P[1::2])]
A_=[(q_(1352,178,1290,232,1225,305,1205,420),2.6),(q_(1205,420,1165,520,1085,600,1010,690,955,775),2.6),(q_(955,775,880,890,800,975,690,1003,592,1020),2.6),(q_(1052,424,1120,412,1205,420),2.4),(q_(1040,812,1000,800,955,775),2.4),(q_(955,775,840,742,700,738,560,748,440,775,300,752,190,700,75,625),2.4),(q_(1325,82,1262,76,1236,130,1262,195,1290,232),2.2)]
K_=[Point(q_(1205,420)[0]).buffer(4.3),Point(q_(955,775)[0]).buffer(4.3)];K2=[soft(LineString(c),9).buffer(w/2) for c,w in A_];R=uu(K_+K2).buffer(1.6).buffer(-1.6);KSOLD=uu([AR[i]['g'] for i in pwi if i in goneA and AR[i]['g'].intersects(KS)])
print('by hand over other things',round(hedgeok(R,KSOLD),1),[ (round(OB[int(j)].centroid.x),round(OB[int(j)].centroid.y)) for j in OT.query(R,predicate='intersects')])
newA.append(dict(k='pkwalk',g=R,pri=2.3));hub=[Point(q_(1205,420)[0]),Point(q_(955,775)[0])]
AR[:]=[a for i,a in enumerate(AR) if i not in goneA]+newA
# things along the paths: off the new ones, away where the old one is gone
SM.append((R,KSOLD,[]));NT=STRtree([r for r,_,_ in SM]);nw=[r for r,_,_ in SM];SEAT={'bench','flowerbed','blooms','lamp','pottedtree'};mv=0
for j,(r,old,seat) in enumerate(SM):
    lost=old.difference(r.buffer(.3)).buffer(-.5).buffer(3.2)
    for i in PTT.query(uu([r.buffer(1),lost]),predicate='intersects'):
        i=int(i);p=PT[i];q=PTG[i]
        if i in goneP: continue
        if CI and len(CT.query(q,predicate='dwithin',distance=2.6)):
            if p[0] not in('blooms','flowerbed','bench') or CT.geometries[int(CT.nearest(q))].distance(q)<.01 or r.distance(q)>.35: continue
        k=p[0];sm=k in('round','pine','sakura','ginkgo','redmaple','birch','palm','bush','shrub','rock','cedar','maple','fruit','flowers','tuft','stone')
        if k in('blooms','flowerbed') and (KS.contains(q) and j==len(SM)-1 or r.distance(q)<.9 or lost.contains(q) and r.distance(q)>1.6): goneP.add(i);continue
        if k=='bench':
            if j==len(SM)-1 and KS.contains(q) and p[1]<8912: goneP.add(i);continue
            if r.distance(q)<.45 or lost.contains(q) and r.distance(q)>2.2:
                goneP.add(i)
            continue
        if sm and r.distance(q)<1.1:
            e=nearest_points(r.exterior if r.geom_type=='Polygon' else uu([g.exterior for g in ps(r)]),q)[0];v=(q.x-e.x,q.y-e.y);l=math.hypot(*v) or 1;s=-1 if r.contains(q) else 1
            c=(e.x+v[0]/l*s*1.7,e.y+v[1]/l*s*1.7)
            if r.distance(Point(c))>1.2 and not len(BT.query(Point(c),predicate='dwithin',distance=1.5)) and not ways_near(c,1): PT[i]=(p[0],round(c[0],2),round(c[1],2),*p[3:]);mv+=1
            else: goneP.add(i)
        elif k=='lamp' and r.distance(q)<.4: goneP.add(i)
    for s_ in seat:
        c=s_.centroid;t_=nearest_points(r.difference(s_.buffer(.4)),c)[0] if not r.difference(s_.buffer(.4)).is_empty else Point(c.x,c.y+1);a=math.atan2(c.y-t_.y,c.x-t_.x);newP.append(('bench',round(c.x+math.cos(a)*1.5,2),round(c.y+math.sin(a)*1.5,2),round(a-math.pi/2,2),.85))
def beside(L,w,at,off,k,rot=0,sc=1):
    p=L.interpolate(at);a=L.interpolate(max(0,at-.5));b=L.interpolate(at+.5);h=math.atan2(b.y-a.y,b.x-a.x);s=1 if off>0 else -1;d=w/2+abs(off);return (k,round(p.x-math.sin(h)*d*s,2),round(p.y+math.cos(h)*d*s,2),round(h+rot,2),sc)
hw=nw[-1]
for h_ in hub:
    for n_ in range(16):
        a=n_*math.pi/8;c=(h_.x+math.cos(a)*5.4,h_.y+math.sin(a)*5.4)
        if hw.distance(Point(c))>.85: newP.append(('blooms',round(c[0],2),round(c[1],2),round(a+math.pi/2,2),.8))
    for n_ in range(24):
        a=n_*math.pi/12;c=(h_.x+math.cos(a)*7.2,h_.y+math.sin(a)*7.2)
    for a in(.6,2.6,4.7): newP.append(('bench',round(h_.x+math.cos(a)*3.2,2),round(h_.y+math.sin(a)*3.2,2),round(a-math.pi/2,2),.85))
for (c,w),L_ in zip(A_[:3],(1,2,3)):
    L=soft(LineString(c),9);d=9
    while d<L.length-7:
        for o in(1.15,-1.15):
            z=beside(L,w,d,o,'flowerbed' if int(d/9)%2 else 'bench',0 if int(d/9)%2 else (0 if o>0 else math.pi),.85)
            if (int(d/9)+(o>0))%2 or z[0]=='flowerbed':
                if hw.distance(Point(z[1:3]))>.35 and not len(BT.query(Point(z[1:3]),predicate='dwithin',distance=2)) and all(PTG[int(j)].distance(Point(z[1:3]))>1.5 for j in PTT.query(Point(z[1:3]).buffer(2),predicate='intersects') if int(j) not in goneP): newP.append(z)
        d+=9
_fb=[]
for z in newP[:]:
    if z[0]=='flowerbed':
        if any(math.dist(z[1:3],y)<3.4 for y in _fb) or hub[0].distance(Point(z[1:3]))<7.4 or hub[1].distance(Point(z[1:3]))<7.4: newP.remove(z)
        else: _fb.append(z[1:3])
PT[:]=[p for i,p in enumerate(PT) if i not in goneP]+newP
print('things taken away',len(goneP),'moved',mv,'new',len(newP),flush=True)
# pieces that touch are one paving
_w=[a for a in AR if a['k']=='pkwalk'];_t=STRtree([a['g'] for a in _w]);_g=nx.Graph();_g.add_nodes_from(range(len(_w)))
for i,a in enumerate(_w):
    for j in _t.query(a['g'],predicate='dwithin',distance=.15):
        if int(j)>i: _g.add_edge(i,int(j))
_new=[]
for c in nx.connected_components(_g):
    c=list(c)
    if len(c)==1: _new.append(_w[c[0]]);continue
    q=uu([_w[i]['g'].buffer(.1) for i in c]);q2=q.buffer(1.2).buffer(-1.3);bad_=[p for p in ps(q2.difference(q)) if hedgeok(p,q)>.05];q2=q2.difference(uu(bad_).buffer(.02)) if bad_ else q2
    for p in ps(q2):
        if p.area>2: _new.append(dict(k='pkwalk',g=p.simplify(.02),pri=2.3))
_ids={id(a) for a in _w};AR[:]=[a for a in AR if id(a) not in _ids]+_new;print('pieces joined',len(_w),'->',len(_new))
# 灯河港 见港路: one way in, not two arms side by side
_r=min((r for r in RD if not r.get('gone') and r['c']=='path' and r['l'].distance(Point(23730,13550))<1.5 and r['l'].length<30),key=lambda r:r['l'].distance(Point(23728,13543)))
_o=_r['l'].buffer(1.9);_k=uu([r['l'].buffer(1.5) for r in RD if r is not _r and not r.get('gone') and r['l'].distance(_r['l'])<6 and r['c']=='path']);S['f'][:]=[g if g.distance(Point(23726,13542))>8 or g.area>400 else max(ps(g.difference(_o.difference(_k)).buffer(-.3).buffer(.3)),key=lambda u:u.area) for g in S['f']]
_r.update(l=LineString([(1,1),(2,1)]),gone=1)
# ground of old lanes and corners beside a park that belongs to nobody becomes part of the park
SOL=[a['g'] for a in AR if a['g'].area<4e5 and a['k'] not in('urban','meadow','tact','swath','notch','longgrass','pkwalk')]+S['w']+S['f']+[g for m in S['m'] for g in S['m'][m]];ST_=STRtree(SOL);PK=[a for a in AR if a['k']=='park' and a['g'].area>150];nj=0;ar_=0
import warnings;warnings.filterwarnings('ignore')
BG=[a['g'] for a in AR if a['g'].area>=4e5 and a['k'] in('water','lake','sandlot')];
for a in PK:
    g=a['g'].buffer(0);z=g.buffer(14)
    if g.area>4e5: continue
    x=box(*z.bounds);near=[shapely.clip_by_rect(SOL[int(j)].buffer(0),*x.bounds) for j in ST_.query(x,predicate='intersects')];free=g.buffer(9).difference(uu(near).buffer(.25,join_style=2).buffer(-.2,join_style=2))
    for w_ in BG: free=free.difference(w_)
    add=[]
    for f_ in ps(free):
        for q in ps(f_.buffer(-.05)):
            if .4<q.area<700:
                sh=q.exterior.intersection(g.buffer(.4)).length
                rim=q.exterior.intersection(g.buffer(8.8).exterior.buffer(.3)).length      # open country beyond: not a pocket
                if sh>.2*q.length and rim<.12*q.length: add.append(q.buffer(.32,join_style=2))
    if add:
        own=a['g'];n_=uu([own]+add).buffer(.05).buffer(-.05)
        a['g']=n_ if n_.geom_type in('Polygon','MultiPolygon') else own;nj+=len(add);ar_+=sum(q.area for q in add);Z.append((add[0].centroid.x,add[0].centroid.y,'ground'))
print('bits of ground joined to a park',nj,round(ar_))
json.dump([(round(x),round(y),k) for x,y,k in Z],open('/tmp/x/z158.json','w'))
