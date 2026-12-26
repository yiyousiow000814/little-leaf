# lanes that no car could reach are joined to the road net; at farm yards the field track runs into the yard instead of ending at a lone bit of street
import shapely, math, copy as _cp
from shapely.ops import substring as _sub
def _ways():
    K=[(k,i) for k in S['m'] for i in range(len(S['m'][k]))];return K,[S['m'][k][i] for k,i in K]
def _kerb(z):
    ed=[]
    for q in S['ed']:
        if not q.intersects(z): ed.append(q);continue
        d=q.difference(z);ed+=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>.25]
    G2=[g for v in S['m'].values() for g in v if g.intersects(z)]
    if G2 and KE[0]:
        u=unary_union([g.buffer(.06,join_style=2) for g in G2]).buffer(-.06,join_style=2);q=u.boundary.intersection(z.buffer(.03));q=shapely.line_merge(q) if q.geom_type=='MultiLineString' else q
        ed+=[v for v in getattr(q,'geoms',[q]) if v.geom_type=='LineString' and v.length>.3]
    S['ed']=ed
KE=[1]
def join(r,l,w,like):
    K,G=_ways();T=STRtree(G);z0=l.buffer(w/2,cap_style=2);z0=z0.union(l.buffer(w/2).intersection(unary_union([G[int(j)].buffer(.3) for j in T.query(l.buffer(3),predicate='intersects')]).buffer(1)));near=[int(j) for j in T.query(l.buffer(9),predicate='intersects')]
    U0=unary_union([shapely.clip_by_rect(G[j],*l.buffer(14).bounds).buffer(.03,join_style=2) for j in near]);U=U0.union(z0);E_=unary_union([Point(l.coords[0]).buffer(11),Point(l.coords[-1]).buffer(11)]);U=U.union(U.buffer(3).buffer(-3).intersection(E_).difference(l.buffer(9).boundary.buffer(.01)))
    add=U.difference(U0);add=unary_union([q for q in getattr(add,'geoms',[add]) if q.geom_type=='Polygon' and q.area>.05 and q.distance(z0)<.3]);H=unary_union([x['g'].buffer(.3) for x in BL if x['g'].distance(l)<9]);add=add.difference(H)
    k=K[min(near,key=lambda j:G[j].distance(Point(like)))][0];S['m'][k]+=[q for q in getattr(add,'geoms',[add]) if q.geom_type=='Polygon' and q.area>.1]
    nw=[]
    for g in S['w']:
        if g.intersects(add): g=g.difference(add.buffer(.02));nw+=[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>.2]
        else: nw.append(g)
    S['w']=nw;nf=[]
    for g in S['f']:
        if g.intersects(add): g=g.difference(add);nf+=[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>.4]
        else: nf.append(g)
    S['f']=nf
    TK={'round','pine','palm','birch','redmaple','orange_t','bamboo_t','olive','rock','stone','bench','tuft','woodpost'};n0=len(PT);PT[:]=[t for t in PT if not(t[0] in TK and add.distance(Point(t[1],t[2]))<.6)]
    _kerb(add.buffer(.5));print('joined',r['n'],round(l.length),k,round(add.area),'things out',n0-len(PT))
at=lambda c,x,y:min((r for r in RD if not r.get('gone') and r['c'] in c),key=lambda r:r['l'].distance(Point(x,y)))
# 1 the lane to the car park behind 南灯站
r=at(('alley',),16440,12305);l=r['l'];s=l.project(Point(16379.5,12277.5));a,b=_sub(l,0,s),_sub(l,s,l.length);Z=_cp.deepcopy(r);r['l']=a;r['c']='lane';r['w']=4.6;r.pop('fp',None);Z['l']=b;RD.append(Z);join(r,a,4.6,(16379,12277))
for i,t in enumerate(PT):
    if t[0]=='xing' and abs(t[1]-16447)<3 and abs(t[2]-12312)<3: PT[i]=t[:4]+(1.35,)+tuple(t[5:])
# 2 the lane down to the jetty of 竹里村
r=at(('alley',),21788,14400);r['c']='lane';r['w']=3.6;r.pop('fp',None);join(r,r['l'],3.5,(21780,14412))
# 3 the lane to the hot spring plant of 雾泉乡
r=at(('track',),23450,6888);l=r['l'];s=l.project(Point(23488.6,6901));a=_sub(l,s,l.length);Z=_cp.deepcopy(r);r['l']=_sub(l,0,s);Z['l']=a;Z['c']='lane';Z['w']=4.2;RD.append(Z);join(Z,a,4.2,(23480,6907))
# 4 lone bits of street at farm yards
K,G=_ways();T=STRtree(G);dead=[];dw=[];zz=[];n=0;TR=[r for r in RD if not r.get('gone') and r['c']=='track']
for r in RD:
    if r.get('gone') or r['c']!='lane' or r['l'].length>14: continue
    J=[int(j) for j in T.query(r['l'],predicate='intersects')]
    if not J or max(G[j].area for j in J)>62: continue
    e0,e1=Point(r['l'].coords[0]),Point(r['l'].coords[-1]);t=min(TR,key=lambda q:q['l'].distance(r['l']))
    if t['l'].distance(r['l'])>2: continue
    c=t['l'].coords;ds=[(Point(c[i]).distance(e),i,e) for i in(0,-1) for e in(e0,e1)];d,i,e=min(ds,key=lambda q:q[0])
    dead+=J;zz.append(unary_union([G[j] for j in J]).buffer(3.2));r['l']=LineString([(1,1),(2,1)]);r['gone']=1;r['br']=[]
    if d<4:
        o=e1 if e is e0 else e0;t['l']=LineString(([tuple(o.coords[0])]+list(c)) if i==0 else (list(c)+[tuple(o.coords[0])]))
    q=list(t['l'].coords)
    if i==0: q=q[::-1]
    (ax,ay),(bx,by)=q[-2][:2],q[-1][:2];L=math.hypot(bx-ax,by-ay) or 1;YD=[a['g'] for a in AR if a['k'] in('yard','court','court_d','sandlot','snowlot','gravelc') and a['g'].distance(Point(bx,by))<4]
    BD=[a['g'] for a in AR if a['k'] in('vegbed','herb','moss','veg','farm','kitchen','plot','flowerbed','pond','pool') and a['g'].area<400 and a['g'].distance(Point(bx,by))<9];q0=q[:];bst=None
    for cut in(0,1,2,3,4.5,6):
        qq=q0
        if cut:
            L_=LineString(q0)
            if L_.length<cut+3: break
            qq=[c[:2] for c in _sub(L_,0,L_.length-cut).coords]
        (ax,ay),(bx,by)=qq[-2][:2],qq[-1][:2];h=math.atan2(by-ay,bx-ax)
        for w_ in(6.5,5,3.6,2.8,2.2,1.6):
            for da in(0,.25,-.25,.5,-.5,.8,-.8,1.1,-1.1,1.4,-1.4):
                z=Point(bx+w_*math.cos(h+da),by+w_*math.sin(h+da));m_=LineString([(bx,by),z])
                if any(g.buffer(-.8).contains(z) for g in YD) and not any(b['g'].distance(m_)<1.45 for b in BL) and not any(g.distance(m_)<1.4 for g in BD):
                    sc=abs(da)*2+cut*.8+abs(w_-3.6)*.6
                    if bst is None or sc<bst[0]: bst=(sc,qq+[(z.x,z.y)])
    if bst: q=bst[1]
    else: print('no way in',[round(v) for v in q[-1]])
    t['l']=LineString(q if i else q[::-1]);n+=1
Zs=STRtree(zz);ds=set(dead)
for x,(k,i) in enumerate(K):
    if x in ds: S['m'][k][i]=None
for k in S['m']: S['m'][k]=[g for g in S['m'][k] if g is not None]
S['w']=[g for g in S['w'] if not(g.area<110 and any(zz[int(j)].intersection(g).area>.45*g.area for j in Zs.query(g,predicate='intersects')))]
KE[0]=0
for z in zz: _kerb(z.buffer(-.4))
print('lone bits',n,[(round(z.centroid.x),round(z.centroid.y)) for z in zz])
json.dump([[round(z.centroid.x),round(z.centroid.y),9] for z in zz],open('/tmp/bt/z235.json','w'))

Z_=unary_union(zz);x_=[a for a in AR if a['k']=='walk' and a['g'].area<110 and a['g'].intersection(Z_).area>.15*a['g'].area];ids={id(a) for a in x_};AR[:]=[a for a in AR if id(a) not in ids]
S['mo']=[g for g in S['mo'] if not g.intersects(Z_)]
OT=[a for a in AR if a['k'] not in('farm','zone','land')]
for z in zz:
    z=z.buffer(3);F_=[a for a in AR if a['k']=='farm' and a['g'].area>1500 and a['g'].intersects(z)]
    if not F_: continue
    a=max(F_,key=lambda a:a['g'].intersection(z).area);h=z.buffer(3).difference(a['g']);u=a['g'].union(z).buffer(1.6,join_style=1).buffer(-1.6,join_style=1);u=u.intersection(z.buffer(5)).difference(unary_union([o['g'] for o in OT if o['g'].intersects(z.buffer(6))]+[o['g'] for o in F_ if o is not a]));g=a['g'].union(u).buffer(.02).buffer(-.02)
    if g.geom_type!='Polygon': g=max(g.geoms,key=lambda q:q.area)
    a['g']=g
print('pavement loops out',len(x_))
# nothing stands on the last bit of such a track; no leftover paving beside it
TL=unary_union([t['l'].intersection(z.buffer(9)).buffer(1.5) for z in zz for t in TR if t['l'].distance(z)<1])
n0=len(PT);PT[:]=[t for t in PT if not(t[0] in('barrow','cart','crate','basket','haybale','hay','logpile','plough','ladder','sack') and TL.contains(Point(t[1],t[2])))];print('off the tracks',n0-len(PT))
for a in AR:
    if a['k']=='walk' and a['g'].area<900 and a['g'].distance(Point(15220,9939))<14: print('walk near',round(a['g'].area),a['g'].bounds)
