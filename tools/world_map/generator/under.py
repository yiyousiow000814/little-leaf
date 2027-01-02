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
_C9=pickle.load(open('/tmp/h/coast9.pkl','rb'));_pp=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty]
_WG=[u for a in W['areas'] if a['k'] in('water','canalw','moat','pond','lake') for u in _pp(a['g'])]+[u for g in _C9['RIVS'] for u in _pp(g)];_WGT=STRtree(_WG);_LD=_pp(_C9['LAND']);_LDA=MultiPolygon(_LD);shapely.prepare(_LDA)
_sh=[LineString(c[i:i+13]) for g in _LD for ring in [g.exterior,*g.interiors] for c in [list(ring.coords)] for i in range(0,len(c)-1,12)];_SHT=STRtree(_sh)
_LC={}
def _land(l):                                              # metres on land; the coast is only cut out where the line meets it
    if not len(_SHT.query(l,predicate='intersects')): return l.length if shapely.contains_xy(_LDA,*l.coords[0]) else 0
    x0,y0,x1,y1=l.bounds;tot=0
    for i in range(int(x0//300),int(x1//300)+1):
        for j in range(int(y0//300),int(y1//300)+1):
            if (i,j) not in _LC: _LC[i,j]=shapely.clip_by_rect(_LDA,i*300,j*300,i*300+300,j*300+300).buffer(0)
            tot+=_LC[i,j].intersection(l).length
    return tot
def wet(l):                                                # metres of this line that lie over the sea, a river or a lake
    a=l.length-_land(l);q=[_WG[i].intersection(l) for i in _WGT.query(l,predicate='intersects')]
    return max(0,a)+(unary_union(q).length if q else 0)
def inwater(x,y): p=Point(x,y);return not shapely.contains_xy(_LDA,x,y) or bool(len(_WGT.query(p,predicate='intersects')))
def overwater(l): return wet(l)>9
_hs0=STRtree([b['g'].centroid for b in BL if b['k'] not in('canopy','arcade','footbridge','ruin','shed','wheel','silo','barn')]);_bg0=[b['g'] for b in BL if b['k'] not in('canopy','arcade','footbridge')];_bt0=STRtree(_bg0)
def under9(l): return sum(_bg0[i].intersection(l).length for i in _bt0.query(l,predicate='intersects'))
def round9(p,q,free=None,far=1.):
    """from p to q straight if nothing stands there, otherwise with one or two corners round houses and water"""
    s0=LineString([p,q])
    if s0.length<3: return s0,0,0
    dx,dy=q[0]-p[0],q[1]-p[1];C=[s0];o_=(-1.1,-.75,-.5,-.3,-.15,.15,.3,.5,.75,1.1)
    f=lambda t,m:(p[0]+dx*t-dy*m*far,p[1]+dy*t+dx*m*far)
    b0=(under9(s0),wet(s0))
    if b0[0]<.3 and b0[1]<3: return s0,*b0
    for m in o_:
        for t in(0.,.25,.5,.75,1.): C.append(LineString([p,f(t,m),q]))
        C.append(LineString([p,f(0.,m),f(1.,m),q]));C.append(LineString([p,f(.2,m),f(.8,m),q]))
    best=None
    for l in C:
        h=under9(l);w=wet(l);v=l.length+h*30+w*(0 if free else 12)+(len(l.coords)-2)*3
        if best is None or v<best[0]: best=(v,l,h,w)
    return best[1:]
# ---- houses and cranes that stand over the water: the pipes hang below the boardwalk and follow it
_wk=[u for a in W['areas'] if a['k'] in('pier','deck','plaza_d','quay','jetty','breakwater') for u in getattr(a['g'],'geoms',[a['g']])]
_wu=[g for g in getattr(unary_union([g.buffer(.8) for g in _wk]),'geoms',[]) if g.area>25];_wut=STRtree(_wu);_tg=collections.defaultdict(list)
def _dry9(x,y): return shapely.contains_xy(_LDA,x,y) and not len(_WGT.query(Point(x,y),predicate='intersects'))
for b in BL:
    if b['k'] in('canopy','arcade','footbridge','ruin','wheel','cloud','tree_house') or b['g'].area<14: continue
    c=b['g'].centroid
    if _dry9(c.x,c.y): continue
    q=_wut.query(b['g'],predicate='dwithin',distance=2)
    if len(q): j=min(q,key=lambda j:_wu[j].distance(b['g']));_tg[int(j)].append(shapely.shortest_line(_wu[j],b['g']).coords[0])
for p in W['pts']:
    if p[0] in('stscrane','gantry','portcrane','pump','evpost') and not _dry9(p[1],p[2]):
        q=_wut.query(Point(p[1],p[2]),predicate='dwithin',distance=6)
        if len(q) and all(math.dist(p[1:3],z)>26 for z in _tg[int(q[0])]): _tg[int(q[0])].append((p[1],p[2]))
_rl0=STRtree([r['l'] for r in RD]);_n9=0
for j,T9 in _tg.items():
    C=_wu[j];st=max(1.5,math.sqrt(C.area/6000));x0,y0,x1,y1=C.bounds;gx,gy=np.meshgrid(np.arange(x0,x1+st,st),np.arange(y0,y1+st,st));shapely.prepare(C);m=shapely.contains_xy(C.buffer(-.25),gx,gy);ix=-np.ones(m.shape,int);ix[m]=np.arange(m.sum());X,Y=gx[m],gy[m]
    if len(X)<3: continue
    I,K,V=[],[],[]
    for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
        a=ix[:ix.shape[0]-dy,max(0,-dx):ix.shape[1]-max(0,dx)];b=ix[dy:,max(0,dx):ix.shape[1]+min(0,dx)];q=(a>=0)&(b>=0);I.append(a[q]);K.append(b[q]);V.append(np.full(q.sum(),st*math.hypot(dx,dy)))
    # the middle of the boardwalk costs less than its edge
    ed=shapely.distance(shapely.points(X,Y),C.boundary);I,K,V=map(np.concatenate,(I,K,V));V=V*(1+.8/(.5+np.minimum(ed[I],ed[K])));G=csr_matrix((np.r_[V,V],(np.r_[I,K],np.r_[K,I])),shape=(len(X),len(X)))
    pts=shapely.points(X,Y);nr,ds=_rl0.query_nearest(pts,return_distance=True,all_matches=False);an=int(nr[0][int(np.argmin(ds))]);dm=float(ds.min())
    if dm>90: continue
    p0=(float(X[an]),float(Y[an]));r0=_rl0.geometries[int(nr[1][int(np.argmin(ds))])];q0=r0.interpolate(r0.project(Point(p0)));L0=LineString([p0,(q0.x,q0.y)])
    if wet(L0)>14: continue
    d9,pr9=dijkstra(G,indices=an,return_predecessors=True);use=collections.defaultdict(set);end=set()
    for t in T9:
        i=int(np.argmin((X-t[0])**2+(Y-t[1])**2));
        if not np.isfinite(d9[i]): continue
        end.add(i)
        while pr9[i]>=0: use[i].add(int(pr9[i]));use[int(pr9[i])].add(i);i=int(pr9[i])
    key={i for i in use if len(use[i])!=2}|end|{an};done=set();Cb=C.buffer(.35)
    for i in key:
        for n in use.get(i,()):
            if (i,n) in done: continue
            ch=[i,n];done.add((i,n))
            while ch[-1] not in key: ch.append(next(z for z in use[ch[-1]] if z!=ch[-2]))
            done.add((ch[-1],ch[-2]));P=[(float(X[z]),float(Y[z])) for z in ch];o=[P[0]];u=0
            while u<len(P)-1:                               # pulled straight as far as the planks allow
                v=len(P)-1
                while v>u+1 and not Cb.contains(LineString([P[u],P[v]])): v=u+max(1,(v-u)*2//3) if v-u>3 else v-1
                o.append(P[v]);u=v
            l=LineString(o)
            if l.length>.5: RD.append(dict(c='path',n='栈道',l=l,w=2.4,br=[l.buffer(2)],tn=[],ov=[],deck9=1));_n9+=1
    if L0.length>.3: RD.append(dict(c='path',n='栈道',l=L0,w=2.4,br=[],tn=[],ov=[],deck9=1))
print('boardwalks that carry pipes',len(_tg),'pieces',_n9)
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
_sw9=[l['l'] for l in W['lines'] if l['k']=='swale'];_swt=STRtree(_sw9)
E2=[]
for e in E:
    prev=e['a'];cs9=[]
    if RD[e['r']]['c'] in('rural','hw'):
        for i in _swt.query(e['l'],predicate='dwithin',distance=e['w']/2+2.2):
            for c in(_sw9[i].coords[0],_sw9[i].coords[-1]):
                q=Point(c)
                if e['l'].distance(q)<e['w']/2+2.2: cs9.append(e['l'].project(q)/e['L'])
    fr=[0.]
    for f in sorted(cs9):
        if f*e['L']>3 and (1-f)*e['L']>3 and (f-fr[-1])*e['L']>3: fr.append(f)
    fr.append(1.);f2=[]
    for a9,b9 in zip(fr,fr[1:]): m9=max(1,math.ceil((b9-a9)*e['L']/70));f2+=[a9+(b9-a9)*i/m9 for i in range(m9)]
    f2.append(1.);n=len(f2)-1
    for k in range(n):
        p=shapely.ops.substring(e['l'],f2[k],f2[k+1],normalized=True);b=e['b'] if k==n-1 else (N.append((p.coords[-1][0],p.coords[-1][1])) or len(N)-1)
        m9=p.interpolate(.5,normalized=True);E2.append(dict(e,a=prev,b=b,l=p,L=p.length,br=any(z is not None and not z.is_empty and z.buffer(1).intersects(m9) for q9 in('br','ov') for z in(RD[e['r']].get(q9) or [])) or p.length>8 and wet(p)>p.length*.55));prev=b
E=[e for e in E2 if e['a']!=e['b']]
from scipy.sparse.csgraph import connected_components
def link(D,dryonly=0):                                             # pieces of road that nearly touch are one net for the pipes
    global N,E
    for _ in range(4):
        n=len(N);G=csr_matrix((np.ones(len(E)),([e['a'] for e in E],[e['b'] for e in E])),shape=(n,n));m,lab=connected_components(G,directed=False);sz=np.bincount(lab,weights=np.bincount([e['a'] for e in E],weights=[e['L'] for e in E],minlength=n),minlength=m)
        P=shapely.points(np.array(N));T=STRtree(P);ad=0;big=int(sz.argmax());done=set()
        ln=[e['l'] for e in E];LT=STRtree(ln);EC=collections.defaultdict(list)
        for l_,e_ in zip(ln,E): EC[int(lab[e_['a']])].append(l_)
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
            if l.length>14:
                l,u_,w_=round9(tuple(N[i]),tuple(N[k]))
                if w_>9 or u_>6: SKIP['over water' if w_>9 else 'below houses']+=1;continue
            if l.length>130:                               # a long trench beside no road is dug for a hamlet, not for one hut
                n_=len({int(z) for l_ in EC[int(c)][:300] for z in _hs0.query(l_,predicate='dwithin',distance=55)})
                if n_<l.length/45: SKIP['long trench for a hut']+=1;continue
            if l.length>.05: E.append(dict(a=int(i),b=int(k),l=l,r=e['r'],w=min(4,e['w']),br=False,L=l.length,h=0,ov=l.length>6));ad+=1
            else: E.append(dict(a=int(i),b=int(k),l=LineString([N[i],(N[k][0]+.06,N[k][1])]),r=e['r'],w=4,br=False,L=.06,h=0))
        E=[e for e in E if not e.get('gone')]
        print('components',m,'links',ad)
        if not ad: break
SKIP=collections.Counter();link(70,1);link(450,1);print('links not dug',dict(SKIP));Z=np.array([hz(*p) for p in N]);print('nodes',len(N),'edges',len(E))
def _side(e):                                              # which sides of this piece have an open ditch: 1 left, 2 right
    if e['r']<0 or e.get('ov') or e['L']<2 or RD[e['r']]['c'] not in('rural','hw'): return 0
    a,b,m=[e['l'].interpolate(t,normalized=True) for t in(.45,.55,.5)];dx,dy=b.x-a.x,b.y-a.y;d=math.hypot(dx,dy) or 1;h=e['w']/2+.95;o=0
    for bit,sg in((1,-1),(2,1)):
        q=Point(m.x-dy/d*h*sg,m.y+dx/d*h*sg)
        if len(_swt.query(q,predicate='dwithin',distance=1.2)): o|=bit
    return o
for e in E: e['sw']=_side(e)
print('pieces with a ditch',sum(1 for e in E if e['sw']),'of',len(_sw9),'ditches')
ET=STRtree([e['l'] for e in E]);BB=[b['g'] for b in BL];BT=STRtree(BB)
# ---- houses
CW=dict(hw=1.6,main=1,street=1,rural=1.1,lane=1,alley=1.1,ped=1,steps=1.3,ramp=3,path=1.6)
_n0=len(N);_m0,_lb0=connected_components(csr_matrix((np.ones(len(E)),([e['a'] for e in E],[e['b'] for e in E])),shape=(_n0,_n0)),directed=False);_sz=np.bincount(_lb0,weights=None,minlength=_m0);_big=_sz[_lb0]>=60
H=[];lone=[];bad=0;WHY=['','墙上的塔楼和角楼，里面没有人，不接水电','石像和小堂只供灯烛，不接水电','草棚和亭子四面通风，不接水电','堆柴放工具的小屋，不接水电','烧柴的窑，不接电','废墟','柱子上的粮仓和料仓，只接电','挂在树上的屋，点树脂灯，用树根泉','云上的屋用接来的云水，点星灯','牲口棚，要用水从农家提过来','离最近的管子太远，自己打井、挖三格池、装两块太阳能板','小岛自己接雨水，屋顶装太阳能板','雪山村庄烧柴点油灯，不拉电线','村里的井和三格池，每季抽一次','脏水进屋后的三格池，每季抽一次','屋子在海底管线到不了的地方','温室的水浇进土里，没有脏水要排','灯塔只接电，水和饭由守灯人从家里带']
WHY.append('后面的小屋，水和灯从前面的屋子接过来');WHY.append('水上的木屋，底下没有土可挖：用水从岸边的水井提，脏水装进密封桶由收桶船运走，屋顶装太阳能板');WHY.append('全厂的废水先流进这里处理，干净了再排进街上的污水管');import re as re9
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
    if '废水' in u: return 5,21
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
                h=sum(BB[k].intersection(l).length for k in BT.query(l,predicate='intersects') if BB[k] is not g);w=wet(l)*(8 if kind=='hut' else 25)
                v=l.length+h*25+w+ (8 if len(l.coords)>2 else 0)
                if best is None or v<best[0]: best=(v,l,j,h)
        if best and best[0]<D*1.6: break
    if best is None or best[0]>620: return False
    if kind!='hut' and (wet(best[1])>6 or best[1].length>240 and g.area<400): SKIP['house keeps its own well']+=1;return False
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
    if g.area<150 and re9.search('土仓|小书房|厕所|后巷|小屋',str(b.get('use') or '')) and not len(ET.query(g,predicate='dwithin',distance=40)): NONEED.append((i,c.x,c.y,0,19));continue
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
_far=[h for h in H if math.dist(h['h'],h['f'])>40 and BL[h['b']]['g'].area<330]
_fs={id(h) for h in _far};_T9=STRtree([BL[h['b']]['g'] for h in H if id(h) not in _fs]);_drop={id(h) for h in _far if len(_T9.query(BL[h['b']]['g'],predicate='dwithin',distance=30))}
for h in H:
    if id(h) in _drop: NONEED.append((h['b'],h['x'],h['y'],0,19))
H[:]=[h for h in H if id(h) not in _drop];print('long pipes to a hut now from the house in front',len(_drop),'of',len(_far))
_SV=STRtree([BL[h['b']]['g'] for h in H]);_nby=0
for i,x,y,nd in _todo:                                   # a small house behind another one far from the street hangs on the pipes of that house
    g=BL[i]['g']
    if g.area<330 and nd[0] and float(shapely.distance(g,ET.geometries[int(ET.query_nearest(g)[0])]))>38 and len(_SV.query(g,predicate='dwithin',distance=30)): NONEED.append((i,x,y,0,19));_nby+=1;continue
    if not service(i,BL[i],nd,''): lone.append((i,x,y,nd))
print('houses hanging on the one in front',_nby)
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
_plzT=STRtree([a['g'] for a in W['areas'] if a['k'] in('plaza','court','walk')]);_wa9=[a['g'].boundary for a in W['areas'] if a['k'] in('water','canalw','paddyw') and a['g'].area>300 and not len(_plzT.query(a['g'].representative_point(),predicate='intersects'))]+[u.boundary for g in _C9['RIVS'] for u in _pp(g) if u.area>200];RIV+=_wa9;RVT=STRtree(RIV)
_pnd=[a['g'] for a in W['areas'] if a.get('soak')];_pndT=STRtree(_pnd) if _pnd else [];NEWP=[]
_gr9=STRtree([Point(p[1],p[2]) for p in W['pts'] if p[0]=='grate']);_deg=collections.Counter();_rn9=set()
for k,e in enumerate(E):
    if e.get('sw') or (e['r']>=0 and RD[e['r']]['c'] in('main','street','hw','lane','rural') and len(_gr9.query(e['l'],predicate='dwithin',distance=e['w']/2+.6))): _rn9|={e['a'],e['b']}
for i,p in enumerate(N):
    q=Point(p);z=Z[i];j=RVT.query_nearest(q,max_distance=60 if i in _rn9 else 34)
    if len(_pndT) and i in _rn9:
        d9=_pndT.query_nearest(q,max_distance=75)
        if len(d9): OUT.append(('渗水塘',i,tuple(shapely.shortest_line(q,_pnd[int(d9[0])]).coords[-1])));continue
    if len(j):
        xy=shapely.shortest_line(q,RIV[int(j[0])]).coords[-1]
        if hz(*xy)<z+.8: OUT.append(('河',i,xy));continue
    if z<4.5:
        for r9 in(36,70):
            f=next(((x,y) for t in range(16) for x,y in[(p[0]+r9*math.cos(t*.3927),p[1]+r9*math.sin(t*.3927))] if hz(x,y)<=.02),None)
            if f: OUT.append(('海',i,f));break
# one outlet for a stretch of street, at its lowest place: not five pipes side by side to one pond
_o9=[];_kp=[]
for o in sorted(OUT,key=lambda o:(Z[o[1]],math.dist(N[o[1]],o[2]))):
    if any(o[0]==u[0] and math.dist(o[2],u[2])<60 and math.dist(N[o[1]],N[u[1]])<85 for u in _kp): continue
    _kp.append(o)
print('rain outlets side by side joined',len(OUT)-len(_kp));OUT=_kp
PAVED={'main','street','ped','alley','lane','hw'};townE=collections.Counter()
for h in H: townE[h['e']]+=1
_cs=np.bincount(_cl,minlength=_mc);_dense=set();
for h,c_ in zip(H,_cl):
    if _cs[c_]>=12: _dense.add(h['e'])
Hr=[dict(e=k,t=e['L']/2,d=max(1,round(e['L']*e['w']/220)),x=0,y=0) for k,e in enumerate(E) if RD[e['r']]['c'] in PAVED and not e['br'] and townE[k]>=1 and k in _dense and not special(*N[e['a']])]
_hv9={h['e'] for h in Hr};Hr+=[dict(e=k,t=e['L']/2,d=max(1,round(e['L']*e['w']/220)),x=0,y=0) for k,e in enumerate(E) if k not in _hv9 and e['L']>2 and not e['br'] and not e.get('ov') and not special(*N[e['a']]) and (e.get('sw') or e['a'] in _rn9 and e['b'] in _rn9 and e['r']>=0 and RD[e['r']]['c'] in('main','street','hw','rural','lane'))]
MAIN9=MAIN
def crn(e,a,b): return e['L']*CW[RD[e['r']]['c']]*(1.6 if e['br'] else 1)*(5 if e.get('ov') else 1)+max(0,Z[b]*0+Z[a]-Z[b])*60      # walked from the water upstream: going down on this walk means pumping up, so it costs a lot
def tree9(srcs,cost,limit):
    NPn=len(N);S=[(i,k,*N[i],0) for k,i,_ in srcs];D={}
    for k,e in enumerate(E):
        for a,b in((e['a'],e['b']),(e['b'],e['a'])):
            w=cost(e,a,b)
            if w<D.get((a,b),(1e18,))[0]: D[(a,b)]=(w,k)
    I=np.array([k[0] for k in D]);J=np.array([k[1] for k in D]);V=np.array([v[0] for v in D.values()]);G=csr_matrix((V,(I,J)),shape=(NPn,NPn))
    dist,pred,sr=dijkstra(G,indices=[s[0] for s in S],return_predecessors=True,min_only=True,limit=limit);nm={};[nm.setdefault(s[0],s) for s in S];return dist,pred,sr,nm,{k:v[1] for k,v in D.items()},S
Tr=Ur=None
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
Gs=gravity(Ts,Us,2.2,lambda q:.002 if q>600 else .004 if q>30 else .006,'s');np_=len(PUMP);
_dep9=lambda p,i:.6 if E[Tr[4].get((p,i),Tr[4].get((i,p)))].get('sw') else 1.4
def grav9():                                               # water runs down all the way: a ditch follows the ground, a pipe goes deeper where the ground rises
    dist,pred,sr,nm,EK,S=Tr;use=Ur[0];inn=collections.defaultdict(float);seg={}
    for i in sorted(use,key=lambda i:-dist[i]):
        p=int(pred[i]);e=E[EK.get((p,i),EK.get((i,p)))];d=max(_dep9(p,i),inn[i]);t9=_dep9(p,i);seg[i]=(t9,max(t9,min(8.7,t9+.003*e['L']-(Z[i]-Z[p])))) if i in RPUMP else (d,max(t9,d+.003*e['L']-(Z[i]-Z[p])));inn[p]=max(inn[p],seg[i][1])
    return seg
_dn9=STRtree([Point(h['h']) for h in H]);_ob9=STRtree([b_['g'] for b_ in BL]+[r['l'].buffer(max(2.5,r['w']/2)+3.5) for r in RD if r['c']!='ghost']+[r['l'].buffer(5) for r in W['rails']]+[a['g'] for a in W['areas'] if a['k'] not in('pasture','knoll','graze','longgrass','meadow','urban','heath','glade')]);RPUMP={}
def _spot(i):                                              # room for a small pond beside the road, as low as the road or lower
    for d in(16,22,30,40,52,75,100):
        c=[(hz(N[i][0]+d*math.cos(t*.5236),N[i][1]+d*math.sin(t*.5236)),N[i][0]+d*math.cos(t*.5236),N[i][1]+d*math.sin(t*.5236)) for t in range(12)]
        for z,x,y in sorted(c):
            if .2<z<Z[i]+.3 and not inwater(x,y) and not len(_ob9.query(Point(x,y).buffer(8.5),predicate='intersects')) and all(math.dist((x,y),p[:2])>60 for p in NEWP): return x,y
for _it in range(45):                                      # where a hollow has no way out: a small pond beside the road where there is room, a pump in the town
    Tr=tree9(OUT,crn,60000);Ur=flows(Hr,Tr);Gr=grav9();deep=[i for i in Gr if Gr[i][1]>8.8 and Gr[i][0]<=8.8];off=[h for h in Hr if np.isinf(Tr[0][E[h['e']]['a']]) and np.isinf(Tr[0][E[h['e']]['b']])];ch=0;seen=[];_pn9=[]
    if not deep and not off: break
    if off:
        G9=collections.defaultdict(list)
        for h in off: e=E[h['e']];G9[round(e['l'].centroid.x/700),round(e['l'].centroid.y/700)]+=[e['a'],e['b']]
        deep+=[min(v,key=lambda i:Z[i]) for v in G9.values()]
    for i in sorted(deep,key=lambda i:Z[i]):
        if any(math.dist(N[i],N[j])<110 for j in seen): continue
        seen.append(i);sp=None
        if i in RPUMP: continue
        sp=_spot(i)
        if sp: NEWP.append((*sp,N[i][0],N[i][1]));OUT.append(('渗水塘',i,sp))
        elif np.isinf(Tr[0][i]): OUT.append(('渗水塘',i,(N[i][0]+7,N[i][1]+7)));NEWP.append((N[i][0]+7,N[i][1]+7,*N[i]));
        elif all(math.dist(N[i],N[j])>420 for j in _pn9): RPUMP[i]=Gr[i][0];_pn9.append(i)      # few at a time: one pump often helps the streets around it
_np9=len(RPUMP)                                          # one deep main does the work of several pumps: a pump goes when the water then runs away by itself no deeper than 12 m
for i in sorted(RPUMP,key=lambda i:Gr[i][0] if i in Gr else 0):
    v=RPUMP.pop(i);g=grav9()
    if max(q[1] for q in g.values())>12.: RPUMP[i]=v
Gr=grav9();print('rain pumps',_np9,'-> with deep mains',len(RPUMP))
json.dump([[round(v,1) for v in p] for p in NEWP]+[[round(p.centroid.x,1),round(p.centroid.y,1),0,0] for p in _pnd],open('soak.json','w'));print('ponds from the map',len(_pnd),'new',len(NEWP),'rain pumps',len(RPUMP))
print('rain outlets',collections.Counter(k for k,_,_ in OUT),'pieces',len(Hr),'reach water',len(Ur[1]),'rounds',_it+1,'deepest',round(max(v[1] for v in Gr.values()),1),'over 6.5 m',sum(v[1]>6.5 for v in Gr.values()));print('sewage pumps',np_)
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
    lim=170 if key in 'we' else 0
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
def widen(key,T):
    dist,pred,sr,nm,EK,S=T;mx=collections.defaultdict(int);n9=0
    for k,r in REC.items():
        if key in r:
            for a,b in((E[k]['a'],E[k]['b']),(E[k]['b'],E[k]['a'])):
                if EK.get((int(pred[a]),a) if pred[a]>=0 else None)!=k and EK.get((int(pred[b]),b) if pred[b]>=0 else None)!=k:
                    n=a if dist[a]<=dist[b] else b;mx[n]=max(mx[n],r[key][0])
    for i in sorted((i for i in range(len(N)) if pred[i]>=0 and np.isfinite(dist[i])),key=lambda i:-dist[i]):
        p=int(pred[i]);k=EK.get((p,i),EK.get((i,p)))
        if key not in REC.get(k,{}): continue
        v=REC[k][key]
        if v[0]<mx[i]: v[0]=mx[i];n9+=1
        mx[p]=max(mx[p],v[0])
    print('pipe made as wide as the one above it',key,n9)
put('w',Tw,Uw,dw,lambda i,p:(cold(p),cold(p)));put('s',Ts,Us,ds,lambda i,p:(Gs[i][0],Gs[i][1]) if i is not None and i in Gs else (2.2,2.2));put('r',Tr,Ur,dr,lambda i,p:Gr[i] if i is not None and i in Gr else (.6,.6) if 0 else (1.4,1.4));put('e',Te,Ue,ke,lambda i,p:(.8,.8))
widen('s',Ts);widen('r',Tr)
# the few pipes outside the tree of streets: where one would lead away from a wider pipe it runs the other way, or is made as wide
for _k9 in 'sr':
    for _ in range(6):
        _i9=collections.defaultdict(int);_o9=collections.defaultdict(int);_n9=0
        for k,r in REC.items():
            if _k9 in r: v=r[_k9];a_,b_=(E[k]['a'],E[k]['b']) if not v[1] else (E[k]['b'],E[k]['a']);_o9[a_]=max(_o9[a_],v[0]);_i9[b_]=max(_i9[b_],v[0])
        for k,r in REC.items():
            if _k9 not in r: continue
            v=r[_k9];a_,b_=(E[k]['a'],E[k]['b']) if not v[1] else (E[k]['b'],E[k]['a'])
            if v[0]<_i9[a_] and _o9[a_]<_i9[a_]: v[0]=_i9[a_];_n9+=1
        if not _n9: break
        print('pipe out of the tree widened',_k9,_n9)
# ---- one net for power and telephone on each island: the cables of neighbouring places are joined along the road, so that power and calls also come from the other side
def join_net(key,limit=9000):
    par=list(range(len(N)))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]];i=par[i]
        return i
    on=set()
    for k in REC:
        if key in REC[k]: a,b=E[k]['a'],E[k]['b'];on|={a,b};par[f(a)]=f(b)
    # joints that lie on one another count as one
    P=sorted(on);t=STRtree(shapely.points(np.array([N[i] for i in P])));q=t.query(shapely.points(np.array([N[i] for i in P])),predicate='dwithin',distance=.6)
    for u,v in zip(*q): par[f(P[u])]=f(P[v])
    before=len({f(i) for i in on});W_={}
    for k,e in enumerate(E):
        if special(*N[e['a']]) or special(*N[e['b']]): continue
        for u,v in((e['a'],e['b']),(e['b'],e['a'])):
            w=.001 if k in REC and key in REC[k] else e['L']*(1.25 if e['br'] else 1)*(1.3 if e['r']>=0 and RD[e['r']]['c'] in('path','steps','trail') else 1)
            if w<W_.get((u,v),(1e18,))[0]: W_[(u,v)]=(w,k)
    I=np.array([x[0] for x in W_]);J_=np.array([x[1] for x in W_]);V=np.array([x[0] for x in W_.values()]);d,pr,sr=dijkstra(csr_matrix((V,(I,J_)),shape=(len(N),len(N))),indices=P,return_predecessors=True,min_only=True)
    X=sorted((d[u]+d[v]+w,u,v,k) for (u,v),(w,k) in W_.items() if u<v and np.isfinite(d[u]) and np.isfinite(d[v]) and sr[u]!=sr[v]);n=0;tot=0
    for c,u,v,k in X:
        if c>limit or f(int(sr[u]))==f(int(sr[v])): continue
        par[f(int(sr[u]))]=f(int(sr[v]));way=[k]
        for m in(u,v):
            while pr[m]>=0: way.append(W_[(int(pr[m]),m)][1]);m=int(pr[m])
        s0=next((REC[z][key][3] for z in REC if key in REC[z]),'')
        for z in way:
            if key in REC[z]: REC[z][key][6]=1;REC[z][key][0]=max(REC[z][key][0],10)
            else: REC[z][key]=[10,1,0,s0,.8,.8,1,1];tot+=E[z]['L'];KEEP.add((key,z))
        n+=1
    left=collections.Counter(f(i) for i in on);print('one net',key,'parts before',before,'joined',n,'new cable',round(tot),'m; parts left',[(c,round(N[i][0]),round(N[i][1])) for i,c in left.most_common(20)])
KEEP=set();join_net('e')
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
for k,i,xy in OUT:
    if k=='渗水塘' and inwater(*xy): k='河' if shapely.contains_xy(_LDA,*xy) else '海'
    OK_[i]=(k,xy)
nr=0;BENT=collections.Counter()
for i,(k,xy) in OK_.items():
    q=Ur[2].get(i,0)+Ur[3].get(i,0)
    if q>0 and math.dist(N[i],xy)>1:
        extra(xy,int(i),'r',[dr(q),1,round(q),k,1.5,1.5,0,1]);nr+=1;l9,u9,w9=round9(tuple(N[i]),tuple(xy),free=True)
        if len(l9.coords)>2: E[-1]['l']=l9.reverse();E[-1]['L']=l9.length;BENT['round a house']+=1
        if u9>1: BENT['still below a house']+=1
print('rain pipes that end in water',nr,dict(BENT))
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
        d=max([REC[j][k][5] for k in REC[j] if k!='x'])+.6
        if top<d and top>-3: hit.append((round(p.x),round(p.y),n,round(top,1),round(d,1)));REC[j]['x']=min(REC[j].get('x',99),round(top,1))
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
# no pipe and no cable below somebody else's house: what is still there goes round it
def _foreign(l):
    a,b=Point(l.coords[0]),Point(l.coords[-1]);return sum(_bg0[i].intersection(l).length for i in _bt0.query(l,predicate='intersects') if _bg0[i].distance(a)>1 and _bg0[i].distance(b)>1)
_rd9=collections.Counter();_hk9=collections.defaultdict(list)
for h in H: _hk9[h['e']].append(h)
for k in REC:
    e=E[k];l=e['l']
    if l.length<4 or l.length>420: continue
    m=_foreign(l)
    if m<1.5: continue
    n9=None
    for f9 in((1.,.6,1.6) if l.length<60 else (1.,.6,.2,.06)):         # beside a long quay a step of a few metres is enough
        q9=round9(l.coords[0],l.coords[-1],far=f9)[0];m9=_foreign(q9)
        if n9 is None or m9<n9[0]-.3: n9=(m9,q9)
    if n9[0]<m-1:
        s0=e['L'];e['l']=n9[1];e['L']=n9[1].length;_rd9['led round']+=1
        for h in _hk9[k]: h['t']=min(e['L'],max(0,e['l'].project(Point(h['f'] if h.get('f') is not None else h['h']))))
    else: _rd9['no way round']+=1
# a line that runs just inside the wall of a long shed is moved out beside the wall
for k in list(REC):
    e=E[k];l=e['l']
    for i in _bt0.query(l,predicate='intersects'):
        G=_bg0[int(i)];l=e['l']
        if G.geom_type!='Polygon' or G.intersection(l).length<5: continue
        for z_,n_ in((0,e['a']),(-1,e['b'])):                    # a junction of pipes below a shed is moved out before its wall, with every pipe that meets there
            P_=Point(l.coords[z_])
            if G.contains(P_) or G.distance(P_)<.05:
                R_=G.buffer(.9,join_style=2).exterior;q_=R_.interpolate(R_.project(P_));N[n_]=(q_.x,q_.y);_rd9['junction moved out']+=1
                for k_ in REC:
                    y_=E[k_]
                    if n_ in(y_['a'],y_['b']):
                        c_=list(y_['l'].coords)
                        if y_['a']==n_: c_[0]=N[n_]
                        if y_['b']==n_: c_[-1]=N[n_]
                        y_['l']=LineString(c_);y_['L']=y_['l'].length
        l=e['l'];a_,b_=Point(l.coords[0]),Point(l.coords[-1])
        if G.contains(a_) or G.contains(b_): _rd9['begins inside']+=1;continue
        d_=min(.9,.9*min(a_.distance(G),b_.distance(G)))
        if d_<.05: _rd9['begins at the wall']+=1;continue
        R=G.buffer(d_,join_style=2).exterior;x_=l.intersection(R);P_=[q for q in getattr(x_,'geoms',[x_]) if q.geom_type=='Point']
        if len(P_)<2: continue
        P_.sort(key=l.project);p_,q_=P_[0],P_[-1];u_,v_=sorted((R.project(p_),R.project(q_)));A_=shapely.ops.substring(R,u_,v_);B_=LineString(list(shapely.ops.substring(R,v_,R.length).coords)+list(shapely.ops.substring(R,0,u_).coords)[1:])
        c_=[]
        for z_ in(A_,B_):
            if z_.length<.01: continue
            w_=list(z_.coords)
            if Point(w_[0]).distance(p_)>Point(w_[-1]).distance(p_): w_.reverse()
            n_=LineString(list(shapely.ops.substring(l,0,l.project(p_)).coords)+w_+list(shapely.ops.substring(l,l.project(q_),l.length).coords));c_.append((sum(inwater(*z_.interpolate(t,normalized=True).coords[0]) for t in(.2,.35,.5,.65,.8))*40+n_.length+5*under9(n_),n_))
        if not c_: continue
        n_=min(c_,key=lambda t:t[0])[1]
        if under9(n_)<under9(l)-3:
            e['l']=n_;e['L']=n_.length;_rd9['out beside the wall']+=1
            for h in _hk9[k]: h['t']=min(e['L'],max(0,n_.project(Point(h['f'] if h.get('f') is not None else h['h']))))
print('below a house that is not theirs',dict(_rd9))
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
        if _ut.get((q,k)) or E[k]['r']<0 or (q,k) in KEEP: continue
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
    OE.append([enc(e['l'].simplify(.05).coords),round(e['w'],1),1 if e['br'] else 2 if e.get('ov') else 0,r,e['a'],e['b'],REC[k].get('x',0),(e.get('sw') or 0)+(4 if 'r' in REC[k] and e.get('sw') and max(REC[k]['r'][4:6])<=1.35 else 0) if 'r' in REC[k] else 0])
OH=[[round(h['h'][0]*10),round(h['h'][1]*10),idx[h['e']],round(h['t']*10),(h['b'] in sw)+2*(h['b'] in ss)+4*(h['b'] in se),h['b']] for h in H if h['e'] in idx and (h['b'] in sw or h['b'] in ss or h['b'] in se)]
def why(h):
    if _onwater(h['b']): return 20
    m=(h['b'] in sw)+2*(h['b'] in ss)+4*(h['b'] in se);nd,r=h['nd'];miss=nd&~m
    if not miss: return r or 15
    x,y=h['x'],h['y']
    if miss&4 and not noel(h): return 13
    if x>4800 and x<9300 and y>14000: return 12
    if miss&4: return 11
    return 14 if miss&1 else 15
_DK=STRtree([a['g'].buffer(1) for a in W['areas'] if a['k'] in('deck','pier')]);_onwater=lambda i:BL[i]['k'] in('cabin','stilt','funaya','hut','house') and len(_DK.query(BL[i]['g'].centroid,predicate='intersects'))>0
own=[[round(h['x']),round(h['y']),(h['b'] in sw)+2*(h['b'] in ss)+4*(h['b'] in se),h['b'],why(h)] for h in H if h['b']>=0 and (_onwater(h['b']) or not(h['b'] in sw and h['b'] in ss and h['b'] in se))]+[[round(x),round(y),0,i,nd[1] or(16 if hz(x,y)<=.05 else 20 if _onwater(i) else 11)] for i,x,y,nd in lone]+[[round(x),round(y),0,i,r] for i,x,y,_,r in NONEED]
def _shore9(own):                                          # no well and no pit under a house that stands in the lake: a shared well and a shared pit on the bank for every few houses
    P=[];n=0
    for o in own:
        if o[3]<0 or (o[2]&3)==3 or not inwater(o[0],o[1]): continue
        b=None
        for d in range(4,90,4):
            c=[(o[0]+d*math.cos(t*.3927),o[1]+d*math.sin(t*.3927)) for t in range(16)];c=[q for q in c if not inwater(*q) and hz(*q)>.4]
            if c: b=max(c,key=lambda q:hz(*q));break
        if b is None: continue
        n+=1;f=o[2];o[2]|=3
        if not any(math.dist(b,p[:2])<70 for p in P): P.append((round(b[0]),round(b[1]),(f&3)|4,-100-len(P),o[4]))
    print('houses in the water',n,'shared wells and pits on the bank',len(P));return own+[list(p) for p in P]
own=_shore9(own)
import wind;_wl,_wp,_ws,_=wind.farm(W)
raw=[[l['k'],enc(l['l'].coords)] for l in W['lines'] if l['k'] in('upipe','hv','seacable') and not(l['k']=='upipe' and l['l'].distance(Point(26760,9200))<120)]+[['seacable',enc(wind.ISLAND)]]
_sb=next(((d['x'],d['y']) for d in POW['来源'] if d['名']=='白鹤滨海变电站'),None);_ld=min((c for l in W['lines'] if l['k']=='seacable' for c in l['l'].coords),key=lambda c:math.dist(c,(27119,12528)))
if _sb and math.dist(_ld,_sb)<700: raw.append(['seacable',enc(round9(_ld,_sb)[0].coords)])      # ashore the cable of the wind farm goes on under the ground to the substation
_uo={int(Tr[2][i]) for i in Ur[0]}|{n for n,v in Ur[3].items() if v>0}
_qo=[[round(N[i][0]*10),round(N[i][1]*10),round(xy[0]*10),round(xy[1]*10),0 if k=='河' else 1 if k=='海' else 2] for i,(k,xy) in OK_.items() if i in _uo]
_zz=[[q,round(x),round(y),n] for q,T,U in(('w',Tw,Uw),('s',Ts,Us),('e',Te,Ue)) for j,n,x,y,d in T[5] if U[2].get(j,0)+U[3].get(j,0)>0]
J=dict(z=_zz,q=_qo,n=SN,why=WHY,e=OE,h=OH,o=own,p=[[round(a),round(b),round(d*10)] for a,b,_,d in PUMP],rp=[[round(N[i][0]),round(N[i][1]),round(d*10)] for i,d in RPUMP.items() if i in Ur[0]],t=[[enc(l.simplify(.3).coords),[round(z*10) for z in v],n,t] for l,v,n,t in TN],l=raw)
json.dump(J,open('site/under.json','w'),ensure_ascii=False,separators=(',',':'));import os;print('under.json',os.path.getsize('site/under.json'),'edges',len(OE),'houses',len(OH),'on their own',len(own))
