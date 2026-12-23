# what runs under the ground: water, sewage, rain water, electricity, telephone. world.pkl + site/height.png -> site/under.json, gamedata/地下管线.json
import pickle,json,math,collections,sys,numpy as np,shapely
from shapely.geometry import *
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
from PIL import Image
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
W=pickle.load(open('world.pkl','rb'));a_=np.asarray(Image.open('site/height.png')).astype(int);HH=(a_[...,0]*256+a_[...,1])/20.
def hz(x,y):
    u=min(HH.shape[1]-1.001,max(0,(x-3)/12));v=min(HH.shape[0]-1.001,max(0,(y-3)/12));i,j=int(u),int(v);f,g=u-i,v-j
    return (HH[j,i]*(1-f)+HH[j,i+1]*f)*(1-g)+(HH[j+1,i]*(1-f)+HH[j+1,i+1]*f)*g
WAT=json.load(open('gamedata/饮水和污水.json'));POW=json.load(open('gamedata/电力.json'))
import os
if os.path.exists('solar_tropic.json') and not any(d['名']=='椰风太阳能场' for d in POW['来源']): POW['来源'].append(json.load(open('solar_tropic.json')));json.dump(POW,open('gamedata/电力.json','w'),ensure_ascii=False,indent=1)
RD=[r for r in W['roads'] if r['c'] in('hw','main','street','rural','lane','alley','ped','steps','ramp','path') and r['l'].length>3]
BL=W['blds'];SKIPB={'canopy','arcade','footbridge','cloud','tree_house','ruin','shed','silo','barn','greenhouse','wheel'}
for r in RD:
    a,b=r['l'].coords[0],r['l'].coords[-1];dx,dy=b[0]-a[0],b[1]-a[1]
    if (dx<0 if abs(dx)>abs(dy)*.35 else dy<0): r['l']=r['l'].reverse()
# ---- which places have no wires or pipes
SP=[(3000,4300,1550,'精灵森林')];
try: from under_no import NO; SP+=NO
except ImportError: pass
def special(x,y): return next((n for a,b,r,n in SP if math.dist((a,b),(x,y))<r),None)
cl=[b for b in BL if b['k']=='cloud']
NOEL=[(11464,3165,900,'雪山村庄')]
# ---- the road graph, noded where roads meet on the same level
ls=[];src=[]
for i,r in enumerate(RD): ls.append(r['l']);src.append(i)
U=unary_union([shapely.set_precision(l,.05) for l in ls]);segs=list(U.geoms) if hasattr(U,'geoms') else [U]
RT=STRtree(ls);nid={};N=[];E=[]
def node(p):
    k=(round(p[0]*4),round(p[1]*4))
    for d in((0,0),(1,0),(0,1),(-1,0),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):
        q=nid.get((k[0]+d[0],k[1]+d[1]))
        if q is not None: return q
    nid[k]=len(N);N.append((p[0],p[1]));return nid[k]
for g in segs:
    if g.length<.6: 
        p,q=g.coords[0],g.coords[-1];a=node(p);nid[(round(q[0]*4),round(q[1]*4))]=a;continue
    m=g.interpolate(.5,normalized=True);j=int(RT.query_nearest(m)[0]);r=RD[j];n=max(1,round(g.length/40));C=[g.interpolate(k/n,normalized=True) for k in range(1,n)]
    if r['l'].project(Point(g.coords[0]))>r['l'].project(Point(g.coords[-1])): g=g.reverse()
    br=any(b.buffer(1).intersects(m) for b in(r.get('br') or []) if b is not None and not b.is_empty) if r.get('br') else False
    E.append(dict(a=node(g.coords[0]),b=node(g.coords[-1]),l=g,r=j,w=r['w'],br=br,L=g.length,h=0))
# long pieces are cut so that depths follow the ground
E2=[]
for e in E:
    n=max(1,math.ceil(e['L']/70));prev=e['a'];
    for k in range(n):
        p=shapely.ops.substring(e['l'],k/n,(k+1)/n,normalized=True);b=e['b'] if k==n-1 else (N.append((p.coords[-1][0],p.coords[-1][1])) or len(N)-1)
        E2.append(dict(e,a=prev,b=b,l=p,L=p.length));prev=b
E=[e for e in E2 if e['a']!=e['b']]
from scipy.sparse.csgraph import connected_components
def overwater(l): n=max(2,int(l.length/8));return sum(hz(*l.interpolate(i/n,normalized=True).coords[0])<=.03 for i in range(n+1))*l.length/n>40
def link(D,dryonly=0):                                             # pieces of road that nearly touch are one net for the pipes
    global N,E
    for _ in range(4):
        n=len(N);G=csr_matrix((np.ones(len(E)),([e['a'] for e in E],[e['b'] for e in E])),shape=(n,n));m,lab=connected_components(G,directed=False);sz=np.bincount(lab,weights=np.bincount([e['a'] for e in E],weights=[e['L'] for e in E],minlength=n),minlength=m)
        P=shapely.points(np.array(N));T=STRtree(P);ad=0;big=int(sz.argmax());done=set()
        ln=[e['l'] for e in E];LT=STRtree(ln)
        for c in np.argsort(-sz):
            if c==big or sz[c]<=0: continue
            I=np.where(lab==c)[0];best=None
            for i in I[:400]:
                for d in(8,30,D):
                    js=[j for j in LT.query(P[i],predicate='dwithin',distance=d) if lab[E[j]['a']]!=c]
                    if js: j=min(js,key=lambda j:ln[j].distance(P[i]));q=ln[j].distance(P[i]);best=(q,i,j) if best is None or q<best[0] else best;break
                if best and best[0]<3: break
            if best is None: continue
            q,i,j=best;e=E[j];k=e['a'] if math.dist(N[e['a']],N[i])<math.dist(N[e['b']],N[i]) else e['b']
            if (min(c,lab[k]),max(c,lab[k])) in done: continue
            done.add((min(c,lab[k]),max(c,lab[k])));s=e['l'].project(P[i])
            if 4<s<e['L']-4 and not e.get('gone'):
                p=e['l'].interpolate(s);N.append((p.x,p.y));k=len(N)-1;a_,b_=shapely.ops.substring(e['l'],0,s),shapely.ops.substring(e['l'],s,e['L']);e['gone']=1;E+=[dict(e,b=k,l=a_,L=a_.length,gone=0),dict(e,a=k,l=b_,L=b_.length,gone=0)]
            l=LineString([N[i],N[k]])
            if dryonly and overwater(l): continue
            if l.length>.05: E.append(dict(a=int(i),b=int(k),l=l,r=e['r'],w=min(4,e['w']),br=False,L=l.length,h=0,ov=l.length>6));ad+=1
            else: E.append(dict(a=int(i),b=int(k),l=LineString([N[i],(N[k][0]+.06,N[k][1])]),r=e['r'],w=4,br=False,L=.06,h=0))
        E=[e for e in E if not e.get('gone')]
        print('components',m,'links',ad)
        if not ad: break
link(70);link(450,1);Z=np.array([hz(*p) for p in N]);print('nodes',len(N),'edges',len(E))
ET=STRtree([e['l'] for e in E]);BB=[b['g'] for b in BL];BT=STRtree(BB)
# ---- houses
CW=dict(hw=1.6,main=1,street=1,rural=1.1,lane=1,alley=1.1,ped=1,steps=1.3,ramp=3,path=1.6)
_n0=len(N);_m0,_lb0=connected_components(csr_matrix((np.ones(len(E)),([e['a'] for e in E],[e['b'] for e in E])),shape=(_n0,_n0)),directed=False);_sz=np.bincount(_lb0,weights=None,minlength=_m0);_big=_sz[_lb0]>=60
H=[];lone=[];bad=0;WHY=['','墙上的塔楼和角楼，里面没有人，不接水电','石像和小堂只供灯烛，不接水电','草棚和亭子四面通风，不接水电','堆柴放工具的小屋，不接水电','烧柴的窑，不接电','废墟','柱子上的粮仓和料仓，只接电','挂在树上的屋，点树脂灯，用树根泉','云上的屋用接来的云水，点星灯','牲口棚，要用水从农家提过来','离最近的管子太远，自己打井、挖三格池、装两块太阳能板','小岛自己接雨水，屋顶装太阳能板','雪山村庄烧柴点油灯，不拉电线','村里的井和三格池，每季抽一次','脏水进屋后的三格池，每季抽一次','屋子在海底管线到不了的地方','温室的水浇进土里，没有脏水要排','灯塔只接电，水和饭由守灯人从家里带']
def needs(b):                                            # bits: 1 water, 2 sewer, 4 electricity; and the reason if something is left out
    k=b['k'];u=str(b.get('use') or '')+str(b.get('n') or '');A=b['g'].area
    if k in('canopy','arcade','footbridge','wheel'): return None
    if k=='ruin': return 0,6
    if k=='tree_house': return 0,8
    if k=='cloud': return (4,9) if '缆车' in u else (0,9)
    if '城墙' in u or '角楼' in u: return 0,1
    if k=='temple' and (A<45 or '石像' in u or '石狐狸' in u): return 0,2
    if '草棚' in u or '亭' in u or '走廊' in u: return 0,3
    if k=='kiln' and '烤' not in u: return 0,5
    if k=='silo': return 4,7
    if k=='shed': return (4,4) if u and A>=30 else (0,4)
    if k=='barn': return (0,10)
    if k in('greenhouse',): return 5,17
    if k=='lighthouse' or '灯塔' in u: return 4,18
    return 7,0
NONEED=[];ROUTE=[]
def service(i,b,nd,kind=0,own=True):
    """a building away from the street: a trench of its own from the nearest pipe route, straight or with one corner, round other houses"""
    global ET
    g=b['g'] if isinstance(b,dict) else b;c=g.centroid;best=None;tr=STRtree([e['l'] for e in E]) if service.T is None else service.T;service.T=tr
    for D in(90,200,450):
        js=[j for j in tr.query(g,predicate='dwithin',distance=D) if not E[j].get('gone') and _big[E[j]['a']]]
        js+=[j for j in range(service.n,len(E)) if not E[j].get('gone') and E[j]['l'].distance(g)<D]
        for d,j in sorted((E[j]['l'].distance(g),j) for j in js)[:14]:
            s0=shapely.shortest_line(g,E[j]['l']);p,q=Point(s0.coords[0]),Point(s0.coords[-1])
            C=[s0]
            for t in(.25,.5,.75):
                for o in(-1,1):
                    for m in(.35,.8): x=p.x+(q.x-p.x)*t-(q.y-p.y)*m*o;y=p.y+(q.y-p.y)*t+(q.x-p.x)*m*o;C.append(LineString([p,(x,y),q]))
            for l in C:
                if l.length<.4: continue
                h=sum(BB[k].intersection(l).length for k in BT.query(l,predicate='intersects') if BB[k] is not g);w=0 if kind=='hut' else overwater(l)*200
                v=l.length+h*25+w+ (8 if len(l.coords)>2 else 0)
                if best is None or v<best[0]: best=(v,l,j,h)
        if best and best[0]<D*1.6: break
    if best is None or best[0]>620: return False
    _,l,j,h=best;e=E[j];q=Point(l.coords[-1]);t=e['l'].project(q)
    if 1.5<t<e['L']-1.5:
        N.append((q.x,q.y));k=len(N)-1;a_,b_=shapely.ops.substring(e['l'],0,t),shapely.ops.substring(e['l'],t,e['L']);old=j;e['gone']=1;E.append(dict(e,b=k,l=a_,L=a_.length,gone=0));E.append(dict(e,a=k,l=b_,L=b_.length,gone=0));MOVE[old]=(len(E)-2,len(E)-1,t)
    else: k=e['a'] if t<e['L']/2 else e['b'];l=LineString([*l.coords[:-1],N[k]])
    N.append(l.coords[0]);m=len(N)-1;E.append(dict(a=k,b=m,l=l.reverse(),r=e['r'],w=3.2,br=False,L=l.length,h=0,ov=True,srv=1));NEWH.append(dict(b=i,h=l.coords[0],f=l.coords[0],e=len(E)-1,t=l.length,d=max(1,round(g.area/90)),x=c.x,y=c.y,ov=0,nd=nd));_big_add(k,m);return True
service.T=None;MOVE={};NEWH=[]
def _big_add(k,m):
    global _big
    while len(_big)<len(N): _big.append(True)
_big=list(_big)
for i,b in enumerate(BL):
    nd=needs(b)
    if nd is None: continue
    g=b['g'];c=g.centroid
    if g.area<14 and not b.get('n'): continue
    sp=special(c.x,c.y)
    if sp: NONEED.append((i,c.x,c.y,0,8));continue
    if not nd[0]: NONEED.append((i,c.x,c.y,0,nd[1]));continue
    if hz(c.x,c.y)<=.05 or b['k']=='cloud': lone.append((i,c.x,c.y,nd));continue
    best=None
    js=ET.query(g,predicate='dwithin',distance=70)
    for d,j in sorted((ET.geometries[j].distance(g)+E[j]['w']*0+(28 if E[j]['r']>=0 and RD[E[j]['r']]['c'] in('path','trail','alley','steps') else 0)+(0 if _big[E[j]['a']] else 60),j) for j in js)[:7]:
        l=E[j]['l'];s=shapely.shortest_line(g,l)
        if s.length<.3: s=LineString([c,l.interpolate(l.project(c))])
        o=[k for k in BT.query(s,predicate='intersects') if k!=i and BL[k]['k'] not in('canopy','arcade','footbridge') and BB[k].intersection(s).length>.4]
        q=(len(o)*60+d,s,j,len(o))
        if best is None or q[0]<best[0]: best=q
        if not o: break
    if best is None or best[3]: lone.append((i,c.x,c.y,nd));bad+=bool(best);continue
    s=best[1];e=E[best[2]];H.append(dict(b=i,h=s.coords[0],f=s.coords[-1],e=best[2],t=e['l'].project(Point(s.coords[-1])),d=max(1,round((b.get('h') or 1)*g.area/90)),x=c.x,y=c.y,ov=best[3],nd=nd))
service.n=len(E);print('houses at the street',len(H),'set back',len(lone))
_todo=sorted(lone,key=lambda t:float(shapely.distance(BB[t[0]],ET.geometries[int(ET.query_nearest(BB[t[0]])[0])])));lone=[]
for i,x,y,nd in _todo:
    if not service(i,BL[i],nd,BL[i]['k']): lone.append((i,x,y,nd))
MACH=[]                                                  # cranes, petrol pumps and charging posts need electricity too
for p in W['pts']:
    if p[0] in('stscrane','gantry','portcrane','pump','evpost') and not special(p[1],p[2]): MACH.append(p)
_mb=STRtree(BB);_mg=[]
for p in MACH:
    q=Point(p[1],p[2])
    if any(z.distance(q)<26 and n==p[0] for z,n in _mg): continue
    _mg.append((q,p[0]))
for q,n in _mg: service(-1-len(NEWH),q.buffer(.6),(4,0),'hut')
for h in H+NEWH:                                         # pieces that were cut in two
    while h['e'] in MOVE:
        a_,b_,t=MOVE[h['e']]
        if h['t']<=t: h['e']=a_
        else: h['e']=b_;h['t']-=t
H+=NEWH;_ren={};_E=[]
for j,e in enumerate(E):
    if not e.get('gone'): _ren[j]=len(_E);_E.append(e)
E=_E
for h in H: h['e']=_ren[h['e']]
_p=list(range(len(N)))                                   # nodes that lie on one another are one node
def _r(i):
    while _p[i]!=i: _p[i]=_p[_p[i]];i=_p[i]
    return i
_at=collections.defaultdict(list)
for j,e in enumerate(E):
    if e['L']>=.35: _at[e['a']].append(j);_at[e['b']].append(j)
for h in H:                                              # no house hangs on a piece without length
    e=E[h['e']]
    if e['L']<.35:
        q=[(j,n) for n in(e['a'],e['b']) for j in _at[n]]
        if q: j,n=max(q,key=lambda t:E[t[0]]['L']);h['e']=j;h['t']=0. if E[j]['a']==n else E[j]['L']
_hs={h['e'] for h in H}
for j,e in enumerate(E):
    if e['L']<.35 and j not in _hs: _p[_r(e['b'])]=_r(e['a']);e['gone']=1
for e in E: e['a'],e['b']=_r(e['a']),_r(e['b'])
_ren={};_E=[]
for j,e in enumerate(E):
    if not e.get('gone') and e['a']!=e['b']: _ren[j]=len(_E);_E.append(e)
E=_E;H=[h for h in H if h['e'] in _ren]
for h in H: h['e']=_ren[h['e']]
Z=np.array([hz(*p) for p in N]);ET=STRtree([e['l'] for e in E]);print('service trenches',len(NEWH),round(sum(e['L'] for e in E if e.get('srv'))),'m; machines',len(_mg))
print('houses on a road',len(H),'far from any road',len(lone),'branch passes under another house',bad)
_n=len(N);_m,_lab=connected_components(csr_matrix((np.ones(len(E)),([e['a'] for e in E],[e['b'] for e in E])),shape=(_n,_n)),directed=False);_hc=np.bincount([_lab[E[h['e']]['a']] for h in H],minlength=_m);MAIN=_hc[_lab]>=25
print('components with houses',sorted(_hc[_hc>0])[::-1][:30])
# ---- trees over the graph
def tree(srcs,cost,limit,conn=140):
    """srcs [(name,x,y)] -> parent edge, source, dist per node"""
    S=[];
    NP=shapely.points(np.array(N));nt=STRtree(NP)
    for n,x,y in srcs:
        js=nt.query(Point(x,y),predicate='dwithin',distance=700);js=[j for j in js if MAIN[j]];j=int(min(js,key=lambda j:math.dist(N[j],(x,y)))) if len(js) else int(nt.query_nearest(Point(x,y))[0]);S.append((j,n,x,y,math.dist(N[j],(x,y))))
    n=len(N);D={}
    for k,e in enumerate(E):
        for a,b in((e['a'],e['b']),(e['b'],e['a'])):
            w=cost(e,a,b);
            if w is not None and w<D.get((a,b),(1e18,))[0]: D[(a,b)]=(w,k)
    I=np.array([k[0] for k in D]);J=np.array([k[1] for k in D]);V=np.array([v[0] for v in D.values()]);G=csr_matrix((V,(I,J)),shape=(n,n))
    dist,pred,sr=dijkstra(G,indices=[s[0] for s in S],return_predecessors=True,min_only=True,limit=limit)
    nm={};[nm.setdefault(s[0],s) for s in S]
    return dist,pred,sr,nm,{k:v[1] for k,v in D.items()},S
def flows(H_,T,need=lambda h:True):
    """demand on every edge, cumulated towards the source"""
    dist,pred,sr,nm,EK,S=T;w=collections.Counter();ok=[];part={}
    for h in H_:
        e=E[h['e']];a,b=e['a'],e['b'];da,db=dist[a],dist[b]
        if not need(h) or (np.isinf(da) and np.isinf(db)): continue
        n=a if da+h['t']<db+e['L']-h['t'] else b;h['_n']=n;ok.append(h);w[n]+=h['d']
        part[id(h)]=(h['e'],n)
    order=sorted((i for i in range(len(N)) if not np.isinf(dist[i])),key=lambda i:-dist[i]);use={};up=collections.defaultdict(float)
    for i in order:
        q=w[i]+up[i]
        if q<=0 or pred[i]<0: continue
        use[i]=q;up[pred[i]]+=q
    return use,ok,up,w,part
def out(T,use,ok,D0):                                      # node -> edge records
    dist,pred,sr,nm,EK,S=T;R={}
    for i,q in use.items(): k=EK[(pred[i],i)] if (pred[i],i) in EK else EK[(i,pred[i])];R[k]=[q,pred[i],i]
    st={}
    for h in ok:
        if h['e'] not in R:
            k,n=D0[id(h)];e=E[k];far=(h['t'] if n==e['a'] else e['L']-h['t'])/e['L'];z=st.setdefault((k,n),[0,0]);z[0]+=h['d'];z[1]=max(z[1],far)
    return R,st
def runs(R,st,EK=None): pass
def src_xy(L,skip=()): return [(d['名'],d['x'],d['y']) for d in L if d.get('x') and d['名'] not in skip]
def cw(e,a,b): return e['L']*CW[RD[e['r']]['c']]*(1.3 if e['br'] else 1)+max(0,Z[b]-Z[a])*3
_xy=np.array([(h['x'],h['y']) for h in H]);_qt=STRtree(shapely.points(_xy));_pr=_qt.query(shapely.points(_xy),predicate='dwithin',distance=75)
_mc,_cl=connected_components(csr_matrix((np.ones(_pr.shape[1]),(_pr[0],_pr[1])),shape=(len(H),len(H))),directed=False)      # a town: houses less than 75 m from one another
def whole(T,near):                                       # whole towns or whole villages, never half a street
    d=np.array([min(T[0][E[h['e']]['a']],T[0][E[h['e']]['b']]) for h in H]);q=np.bincount(_cl,weights=(d<near),minlength=_mc)/np.maximum(1,np.bincount(_cl,minlength=_mc));return q>=.35
Tw=tree(src_xy(WAT['饮水'],('雪山融雪池',) if 0 else ()),cw,11000);_near=whole(Tw,4200)
for h,c_ in zip(H,_cl): h['_wat']=_near[c_]
def again(T,key,bit,near,need):
    for _ in range(6):
        use=flows(H,T,need)[0];pr=T[1];on=set()
        for i in use: on.add(T[4].get((pr[i],i),T[4].get((i,pr[i]))))
        n=0;q=[E[k]['l'] for k in on];qt=STRtree(q)
        for h in H:
            if h['nd'][0]&bit and not h[key] and not np.isinf(min(T[0][E[h['e']]['a']],T[0][E[h['e']]['b']])) and len(qt.query(Point(h['x'],h['y']),predicate='dwithin',distance=near)): h[key]=True;n+=1
        print('joined because a pipe passes',key,n)
        if not n: break
again(Tw,'_wat',1,160,lambda h:h['_wat'] and h['nd'][0]&1)
Uw=flows(H,Tw,lambda h:h['_wat'] and h['nd'][0]&1)
def cs(e,a,b): return e['L']*CW[RD[e['r']]['c']]*(1.6 if e['br'] else 1)+max(0,Z[a]-Z[b])*34       # walked from the plant upstream: a is lower on the way of the water; b must be higher
Ts=tree(src_xy(WAT['污水']),cs,14000);_near=whole(Ts,5000)
for h,c_ in zip(H,_cl): h['_sew']=_near[c_]>=.35            # whole towns or whole villages, never half a street
again(Ts,'_sew',2,110,lambda h:h['_sew'] and h['nd'][0]&2)
Us=flows([h for h in H],Ts,lambda h:h['_sew'] and h['nd'][0]&2);print('towns on the sewer',int((_near>=.35).sum()),'of',_mc)
def ce(e,a,b): return e['L']*(1.4 if RD[e['r']]['c'] in('path','steps') else 1)
noel=lambda h:not any(math.dist((a,b),(h['x'],h['y']))<r for a,b,r,_ in NOEL)
Te=tree([(d['名'],d['x'],d['y']) for d in POW['来源'] if d.get('类') in('变电站','地热站','太阳能场') and d.get('x')],ce,17000);Ue=flows(H,Te,lambda h:noel(h) and h['nd'][0]&4)
# rain: from every paved street to the nearest water
land=unary_union([a['g'] for a in W['areas'] if a['k'] in('water','lake','sea')][:400]) if 0 else None
RIV=[r['l'] if 'l' in r else None for r in W['rivers']];RIV=[r for r in RIV if r is not None]+[l['l'] for l in W['lines'] if l['k'] in('stream','canal','brook')];RVT=STRtree(RIV);OUT=[]
for i,p in enumerate(N):
    q=Point(p);z=Z[i];j=RVT.query_nearest(q,max_distance=34)
    if len(j): OUT.append(('河',i,shapely.shortest_line(q,RIV[int(j[0])]).coords[-1]));continue
    if z<3.2:
        for t in range(12):
            x,y=p[0]+36*math.cos(t*.5236),p[1]+36*math.sin(t*.5236)
            if hz(x,y)<=.02: OUT.append(('海',i,(x,y)));break
PAVED={'main','street','ped','alley','lane','hw'};townE=collections.Counter()
for h in H: townE[h['e']]+=1
_cs=np.bincount(_cl,minlength=_mc);_dense=set();
for h,c_ in zip(H,_cl):
    if _cs[c_]>=12: _dense.add(h['e'])
Hr=[dict(e=k,t=e['L']/2,d=max(1,round(e['L']*e['w']/220)),x=0,y=0) for k,e in enumerate(E) if RD[e['r']]['c'] in PAVED and not e['br'] and townE[k]>=1 and k in _dense and not special(*N[e['a']])]
Tr=tree([(k,*N[i]) for k,i,_ in OUT],cs,1500);Ur=flows(Hr,Tr);print('rain outlets',len(OUT),'streets',len(Hr),'reach water',len(Ur[1]))
# ---- sizes and depths
def dw(q): return next(d for m,d in((6,50),(40,100),(160,150),(600,250),(2200,400),(1e18,600)) if q<=m)
def ds(q): return next(d for m,d in((30,200),(150,300),(600,400),(1800,600),(5000,900),(1e18,1200)) if q<=m)
def dr(q): return next(d for m,d in((3,300),(12,400),(40,600),(140,900),(1e18,1200)) if q<=m)
def ke(q): return next(d for m,d in((120,1),(1e18,10)) if q<=m)
PUMP=[]
def gravity(T,U,top,slope,name,lift=True):
    """depth of the pipe bottom at each node: falls all the way to the end"""
    dist,pred,sr,nm,EK,S=T;use=U[0];dep={};order=sorted(use,key=lambda i:-dist[i]);inn=collections.defaultdict(float);seg={};pr={}
    for i in order:
        p=int(pred[i]);k=EK.get((p,i),EK.get((i,p)));e=E[k];d=max(top,inn[i]);fall=slope(use[i])*e['L'];q=d+fall-(Z[i]-Z[p])
        if e['br']: q=max(top,min(q,top+.6))
        if lift and i in pr and pr[i]<900 and Z[p]>Z[i]-.4: seg[i]=(top,top,2);inn[p]=max(inn[p],top);pr[p]=pr[i]+e['L'];continue
        if q>7.5 and lift:
            PUMP.append((N[i][0],N[i][1],name,round(d,1)));pr[p]=e['L'];d0=d;q=max(top,q-d+top) if q-d+top<7.5 else top;seg[i]=(d,q,1)
        else: seg[i]=(d,max(top,q),0)
        inn[p]=max(inn[p],seg[i][1])
    return seg
Gs=gravity(Ts,Us,2.2,lambda q:.002 if q>600 else .004 if q>30 else .006,'s');np_=len(PUMP);Gr=gravity(Tr,Ur,1.5,lambda q:.004,'r',False);print('sewage pumps',np_)
# rain pipes that would lie too deep become a ditch
# ---- records per edge
REC=collections.defaultdict(dict)
CLOSED=collections.Counter()
def put(key,T,U,size,dep):
    """each piece of road that has a house on it gets the pipe over its whole length; a short gap between two pipes is closed; the way from the works to every village is marked as trunk"""
    R,st=out(T,U[0],U[1],U[4]);dist,pred,sr,nm,EK,S=T;src=lambda n:(nm.get(int(sr[n])) or (0,''))[1]
    for k,(q,p,i) in R.items(): REC[k][key]=[size(q),1 if E[k]['a']==p else 0,round(q),src(i),*dep(i,p),0,1]
    for (k,n),(q,f) in st.items():
        if key in REC[k]: v=REC[k][key];v[2]+=round(q);v[0]=max(v[0],size(v[2]))
        else: REC[k][key]=[size(q),1 if E[k]['a']==n else 0,round(q),src(n),*dep(None,n),0,1]
    on=collections.Counter()
    for k in REC:
        if key in REC[k]: on[E[k]['a']]+=1;on[E[k]['b']]+=1
    inc=collections.defaultdict(list)
    for k,e in enumerate(E):
        if not(k in REC and key in REC[k]) and not special(*N[e['a']]): inc[e['a']].append(k);inc[e['b']].append(k)
    lim=170 if key!='r' else 0
    for n0 in [n for n in on if n in inc]:                 # a walk over empty pieces, shortest first, until another pipe is met
        if on[n0]>1: continue                              # only from loose ends
        pq=[(0.,n0,())];seen=set()
        while pq:
            pq.sort(key=lambda t:-t[0]);d,n,path=pq.pop()
            if n in seen: continue
            seen.add(n)
            if path and on[n]>0:
                for k in path:
                    REC[k][key]=[size(1),1,0,src(n0),*dep(None,n0),0,1];on[E[k]['a']]+=1;on[E[k]['b']]+=1
                CLOSED[key]+=1;break
            for k in inc.get(n,()):
                if k in path or key in REC.get(k,{}): continue
                e=E[k];m=e['b'] if e['a']==n else e['a']
                if d+e['L']<=lim: pq.append((d+e['L'],m,path+(k,)))
    cnt=collections.defaultdict(list)
    if key!='r':
        for h in U[1]: cnt[h['_c']].append(h)
        for hs in cnt.values():
            if len(hs)<8: continue
            cx,cy=np.mean([h['x'] for h in hs]),np.mean([h['y'] for h in hs]);h=min(hs,key=lambda h:math.dist((h['x'],h['y']),(cx,cy)));e=E[h['e']];n=e['a'] if dist[e['a']]<dist[e['b']] else e['b']
            if key in REC[h['e']]: REC[h['e']][key][6]=1
            while pred[n]>=0: k=EK.get((pred[n],n),EK.get((n,pred[n])));REC[k][key][6]=1;n=int(pred[n])
for h,c_ in zip(H,_cl): h['_c']=int(c_)
cold=lambda n:1.8 if Z[n]>330 or (N[n][0]<13500 and N[n][1]<4300 and Z[n]>200) else 1.2
put('w',Tw,Uw,dw,lambda i,p:(cold(p),cold(p)));put('s',Ts,Us,ds,lambda i,p:(Gs[i][0],Gs[i][1]) if i is not None and i in Gs else (2.2,2.2));put('r',Tr,Ur,dr,lambda i,p:(min(5,Gr[i][0]),min(5,Gr[i][1])) if i is not None and i in Gr else (1.5,1.5));put('e',Te,Ue,ke,lambda i,p:(.8,.8))
for name,U in(('water',Uw),('sewage',Us),('electric',Ue)): print(name,'houses served',len(U[1]),'of',len(H))
c=collections.Counter()
for r in REC.values():
    for k,v in r.items(): c[k,v[0]]+=1
print(sorted(c.items()))
sw=set(h['b'] for h in Uw[1]);ss=set(h['b'] for h in Us[1]);se=set(h['b'] for h in Ue[1])
pickle.dump(dict(N=N,E=E,REC=dict(REC),H=H,sw=sw,ss=ss,se=se,PUMP=PUMP,lone=lone,OUT=OUT,Z=Z,Tw=Tw[5],Ts=Ts[5],Te=Te[5],used_out={int(Tr[2][i]) for i in Ur[0]}),open('under.pkl','wb'))
P_=[(q['properties']['name'],*q['geometry']['coordinates']) for q in json.load(open('gamedata/地名.geojson'))['features'] if q['properties'].get('kind') in('town','village')]
c=collections.defaultdict(lambda:[0,0,0,0]);
for h in H:
    n=min(P_,key=lambda p:math.dist(p[1:],(h['x'],h['y']))) ;z=c[n[0]];z[0]+=1;z[1]+=h['b'] in sw;z[2]+=h['b'] in ss;z[3]+=h['b'] in se
print('town [houses, water, sewage, power]',{k:v for k,v in sorted(c.items(),key=lambda z:-z[1][0])})
for n,S in(('w',Tw[5]),('s',Ts[5]),('e',Te[5])): print(n,[(s[1],round(s[4])) for s in S if s[4]>60])

# ---- trunk pipes from the works to the first street, outlets of the rain pipes
def extra(a,b,key,rec,w=3): N.append(tuple(a));_nb=b;b=N[b];E.append(dict(a=len(N)-1,b=_nb,l=LineString([a,b]),r=-1,w=w,br=False,L=math.dist(a,b),h=0,ov=True));REC[len(E)-1][key]=rec
for key,T,U,dep,size in(('w',Tw,Uw,1.5,dw),('s',Ts,Us,3.,ds),('e',Te,Ue,.9,ke)):
    for j,n,x,y,d in T[5]:
        q=U[2].get(j,0)+U[3].get(j,0)
        if d>3 and q>0: extra((x,y),int(j),key,[size(q),1,round(q),n,dep,dep,1,1]) if key!='s' else extra((x,y),int(j),key,[size(q),1,round(q),n,dep,dep,1,1])
OK_={}
for k,i,xy in OUT: OK_[i]=(k,xy)
nr=0
for i,(k,xy) in OK_.items():
    q=Ur[2].get(i,0)+Ur[3].get(i,0)
    if q>0 and math.dist(N[i],xy)>1: extra(xy,int(i),'r',[dr(q),1,round(q),k,1.5,1.5,0,1]);nr+=1
print('rain pipes that end in water',nr)
# ---- does a pipe run into a tunnel?
HJ=json.load(open('site/heights.json'));WJ=json.load(open('site/world.json'));TN=[]
for r,z in zip(WJ['rails'],HJ['rail']):
    if not z: continue
    p=r['p'];X=[];x=y=0
    for i in range(0,len(p),2): x+=p[i];y+=p[i+1];X.append((x/10,y/10))
    l=LineString(X);v=np.cumsum(z[0])/10;t=z[1]
    if not any(c in '67' for c in t): continue
    n=len(t);i=0
    while i<n:
        if t[i] in '67':
            j=i
            while j+1<n and t[j+1] in '67': j+=1
            if j>i: TN.append((shapely.ops.substring(l,i/(n-1),j/(n-1),normalized=True),[float(v[min(len(v)-1,round(q/(n-1)*(len(v)-1)))]) for q in range(i,j+1)],r.get('n') or '支线',t[i]))
            i=j+1
        else: i+=1
print('tunnels',len(TN),round(sum(t[0].length for t in TN)));EL=STRtree([e['l'] for e in E]);hit=[];cross=0
for l,v,n,t in TN:
    for j in EL.query(l,predicate='intersects'):
        if j not in REC or 's' not in REC[j] and 'w' not in REC[j]: continue
        p=l.intersection(E[j]['l']).centroid;z=v[min(len(v)-1,round(l.project(p)/l.length*(len(v)-1)))];top=hz(p.x,p.y)-(z+6.3);cross+=1
        d=max([REC[j][k][5] for k in REC[j]])+.6
        if top<d and top>-3: hit.append((round(p.x),round(p.y),n,round(top,1),round(d,1)));REC[j]['x']=round(top,1)
print('pipes over tunnels',cross,'too little room',hit[:20])
# ---- out
SN=[];
def sn(n):
    if n not in SN: SN.append(n)
    return SN.index(n)
def enc(c):
    o=[];x=y=0
    for u,v in c: a,b=int(round(u*10)),int(round(v*10));o+=[a-x,b-y];x,y=a,b
    return o
for k in REC:                                            # both ends of a piece lie exactly on its nodes
    e=E[k];c=list(e['l'].coords);c[0]=tuple(N[e['a']]);c[-1]=tuple(N[e['b']])
    if e['r']>=0 and math.dist(c[0],c[-1])>.02 or len(c)>2: e['l']=LineString(c);e['L']=e['l'].length
# a pipe ends at its last user: empty ends are taken away, the last piece stops just behind the last branch
_srcn={q:{t[0] for t in T[5]} for q,T in(('w',Tw),('s',Ts),('e',Te),('r',Tr))};CAP={};TRIM={};_ut=collections.defaultdict(list);PR=collections.Counter()
for h in H:
    for q,S_ in(('w',sw),('s',ss),('e',se)):
        if h['b'] in S_: _ut[q,h['e']].append(h['t'])
for q in 'wsre':
    dg=collections.defaultdict(set)
    for k in REC:
        if q in REC[k]: dg[E[k]['a']].add(k);dg[E[k]['b']].add(k)
    todo=[n for n in dg if len(dg[n])==1]
    while todo and q!='r':
        n=todo.pop()
        if len(dg[n])!=1 or n in _srcn[q]: continue
        k=next(iter(dg[n]))
        if _ut.get((q,k)) or E[k]['r']<0: continue
        del REC[k][q];PR[q]+=1;m=E[k]['b'] if E[k]['a']==n else E[k]['a'];dg[n].discard(k);dg[m].discard(k)
        if len(dg[m])==1: todo.append(m)
    for n,ks in dg.items():
        if len(ks)==1:
            k=next(iter(ks))
            if E[k]['r']<0 and N[n]==tuple(E[k]['l'].coords[0]) : continue        # the works itself
            if n in _srcn[q] and q!='r': continue
            CAP[q,n]=True
            t=_ut.get((q,k))
            if t and q!='r':
                L=E[k]['L'];TRIM[q,k]=(max(0,min(t)-3) if E[k]['a']==n else 0,max(0,L-max(t)-3) if E[k]['b']==n else 0)
                o=E[k]['b'] if E[k]['a']==n else E[k]['a']
                if len(dg[o])==1 and o not in _srcn[q]: TRIM[q,k]=(max(0,min(t)-3),max(0,L-max(t)-3))
print('gaps closed',dict(CLOSED),'empty ends taken away',dict(PR),'ends with a cap',collections.Counter(q for (q,n),v in CAP.items() if v))
idx={};OE=[]
for k in sorted(k for k in REC if any(q in 'wsre' for q in REC[k])):
    e=E[k];idx[k]=len(OE);r={q:[v[0],v[1],v[2],sn(v[3]),round(v[4]*10),round(v[5]*10),v[6]+(2 if CAP.get((q,e['a'])) else 0)+(4 if CAP.get((q,e['b'])) else 0)]+([round(x*10) for x in TRIM[q,k]] if (q,k) in TRIM else []) for q,v in REC[k].items() if q!='x'}
    OE.append([enc(e['l'].simplify(.05).coords),round(e['w'],1),1 if e['br'] else 2 if e.get('ov') else 0,r,e['a'],e['b']]+([REC[k]['x']] if 'x' in REC[k] else []))
OH=[[round(h['h'][0]*10),round(h['h'][1]*10),idx[h['e']],round(h['t']*10),(h['b'] in sw)+2*(h['b'] in ss)+4*(h['b'] in se),h['b']] for h in H if h['e'] in idx and (h['b'] in sw or h['b'] in ss or h['b'] in se)]
def why(h):
    m=(h['b'] in sw)+2*(h['b'] in ss)+4*(h['b'] in se);nd,r=h['nd'];miss=nd&~m
    if not miss: return r or 15
    x,y=h['x'],h['y']
    if miss&4 and not noel(h): return 13
    if x>4800 and x<9300 and y>14000: return 12
    if miss&4: return 11
    return 14 if miss&1 else 15
own=[[round(h['x']),round(h['y']),(h['b'] in sw)+2*(h['b'] in ss)+4*(h['b'] in se),h['b'],why(h)] for h in H if h['b']>=0 and not(h['b'] in sw and h['b'] in ss and h['b'] in se)]+[[round(x),round(y),0,i,nd[1] or(16 if hz(x,y)<=.05 else 11)] for i,x,y,nd in lone]+[[round(x),round(y),0,i,r] for i,x,y,_,r in NONEED]
import wind;_wl,_wp,_ws,_=wind.farm(W)
raw=[[l['k'],enc(l['l'].coords)] for l in W['lines'] if l['k'] in('upipe','hv')]+[['seacable',enc(l)] for l in _wl+([_ws] if _ws else [])+[wind.ISLAND]]
_uo={int(Tr[2][i]) for i in Ur[0]}|{n for n,v in Ur[3].items() if v>0}
_qo=[[round(N[i][0]*10),round(N[i][1]*10),round(xy[0]*10),round(xy[1]*10),0 if k=='河' else 1] for i,(k,xy) in OK_.items() if i in _uo]
J=dict(q=_qo,n=SN,why=WHY,e=OE,h=OH,o=own,p=[[round(a),round(b),round(d*10)] for a,b,_,d in PUMP],t=[[enc(l.simplify(.3).coords),[round(z*10) for z in v],n,t] for l,v,n,t in TN],l=raw)
json.dump(J,open('site/under.json','w'),ensure_ascii=False,separators=(',',':'));import os;print('under.json',os.path.getsize('site/under.json'),'edges',len(OE),'houses',len(OH),'on their own',len(own))
