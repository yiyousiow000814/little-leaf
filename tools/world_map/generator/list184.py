# the short cut through the platform of 东环公路 goes; four corners and a mouth drawn clean
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union,linemerge
_pp=lambda g,m=.05:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>m]
_ls=lambda g,m=.3:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>m]
def setm(m,D,fn):                      # new carriageway of material m inside D
    mi=[g for g in S['m'][m] if g.intersects(D)];M0=unary_union(mi);nm=unary_union([M0.difference(D),fn(M0).intersection(D.buffer(.02))]).buffer(.05).buffer(-.05);ids={id(g) for g in mi};S['m'][m][:]=[g for g in S['m'][m] if id(g) not in ids]+_pp(nm,.5)
    b=unary_union([g for v in S['m'].values() for g in v if g.distance(D)<1]).boundary.intersection(D);S['ed'][:]=[u for g in S['ed'] for u in (_ls(g.difference(D)) if g.intersects(D) else [g])]+_ls(linemerge(b) if b.geom_type=='MultiLineString' else b);return nm
def setw(D,fn):
    wi=[g for g in S['w'] if g.intersects(D)];W0=unary_union(wi);nw=unary_union([W0.difference(D),fn(W0).intersection(D.buffer(.02))]).buffer(.05).buffer(-.05);ids={id(g) for g in wi};S['w'][:]=[g for g in S['w'] if id(g) not in ids]+_pp(nw,.4)
def cars(D): return unary_union([g for v in S['m'].values() for g in v if g.distance(D)<4])
def bands(D,skip=()): return [(r,r['l'].buffer(r['w']/2)) for r in RD if not r.get('gone') and r['c'] not in('path','ped','trail','steps','track') and r is not skip and r['l'].distance(D)<30]
# 1 the short cut
r=RD[2045];assert r['c']=='ramp' and r['l'].distance(Point(9577,6957))<1
L=r['l'];print('short cut',round(L.length),[tuple(map(round,c)) for c in (L.coords[0],L.coords[-1])],[(q['c'],q.get('n'),round(q['w'])) for q in RD if q is not r and not q.get('gone') and q['l'].distance(L)<1]);Z=L.buffer(13)
big=unary_union([b for q,b in bands(Z,r) if q['c'] in('hw','main','ramp','street')]);strip=L.buffer(r['w']/2+1.2).difference(big.buffer(.6))
plat=unary_union([u for u in S['w'] if u.distance(Z)<1])
setm(5,Z,lambda M:(lambda q:unary_union([q.buffer(-1.7).buffer(1.7),M.intersection(big)]))(M.difference(strip)))
S['mk'][:]=[x for x in S['mk'] if x[1].intersection(L.buffer(1.3)).length<.8*x[1].length]
keepk=('bench','lamp','bs_','sign');zz=strip.buffer(.4);PT[:]=[t for t in PT if not(t[0] in('sp_30','sp_40','sp_50','giveway','arrow','grate','dash') and zz.contains(Point(t[1:3])))]
LN[:]=[l for l in LN if not(l['k'] in('guard','rail','parapet','hedge') and l['l'].distance(L)<6 and l['l'].length<60 and zz.buffer(3).covers(l['l']))]
r.update(l=LineString([(1,1),(2,1)]),gone=1,br=[])
# 2 asphalt left beside the pavement of 缆车路
D=Point(23344,6776).buffer(15);q=RD[3102];o_=[b for a,b in bands(D) if a is not q and a.get('n')=='眠风环路'];ln=q['l'].buffer(q['w']/2);T0=unary_union(o_+[ln]).buffer(5).buffer(-5)
t_=unary_union([g for g in S['m'][5] if g.intersects(D)]).intersection(D).difference(T0.buffer(.3));print('left over',round(t_.area,1))
setm(5,D,lambda M:M.difference(T0.buffer(.3).symmetric_difference(D).intersection(D)));cc=cars(D);setw(D,lambda w:unary_union([w.intersection(T0.buffer(2.1)),ln.buffer(2.1).intersection(t_.buffer(1.5))]).buffer(.4).buffer(-.4).difference(cc))
# 3 corners as wide as the pavement
for x,y,R in((5963,15824,13),(1877,8657,17)):
    D=Point(x,y).buffer(R);cc=cars(D);setw(D,lambda w:w.intersection(cc.buffer(2.05)))
# 4 the closed end in 小叶镇 gets its paving
D=Point(8762,7065).buffer(9);cc=cars(D);setw(D,lambda w:unary_union([w,w.buffer(4.5).buffer(-4.5)]).difference(cc).difference(unary_union([b['g'] for b in BL if b['g'].distance(D)<1]+[Polygon()])))
# 5 mouth of the lane in 鹭湾村
D=Point(16726,10783.5).buffer(11);bb=unary_union([b for a,b in bands(D)]);nw_=bb.buffer(3.5).buffer(-3.5)
for k in('mo','bo'): S[k][:]=[g for g in S[k] if not(hasattr(g,'distance') and g.distance(Point(16726,10784))<7)]
setm(1,D,lambda M:nw_);cc=cars(D);setw(D,lambda w:unary_union([w,nw_.buffer(2)]).buffer(.3).buffer(-.3).difference(cc))
json_=[[9577,6957,5],[9610,6990,5],[23344,6776,8],[5963,15824,8],[1877,8657,8],[8762,7065,8],[16726,10783,10]]
import json;json.dump(json_,open('/tmp/x/z184.json','w'))
# the slot an old path left in the lawn beside the river closes
D=Point(21606,12622).buffer(16);u=min((a for a in AR if a['k']=='urban'),key=lambda a:a['g'].distance(Point(21608,12620)));o0=u['g'].area
cov=unary_union([a['g'].intersection(D) for a in AR if a['g'].distance(D)<.1]+[g.intersection(D) for g in S['w']+S['f'] if g.intersects(D)]+[g.intersection(D) for v in S['m'].values() for g in v if g.intersects(D)])
from shapely.geometry import box as _bx
gap=D.difference(cov).intersection(_bx(21600,12621.2,21616,12636));print('slot',[round(p.area,1) for p in _pp(gap)]);u['g']=unary_union([u['g'],gap.buffer(.05)]);print(round(u['g'].area-o0,1))
# old paving under the pavements that sticks out where a pavement was cut goes
from shapely.strtree import STRtree
import shapely
_C=S['w']+S['f']+[g for v in S['m'].values() for g in v]+[a['g'] for a in AR if a['k'] not in('walk','urban','park','lawn','green','grass_p','meadow') and a['g'].area<30000]+[b['g'] for b in BL];_T=STRtree(_C);k=0
for x,y in((1875,8654),(5960,15829),(21614,12625),(22809,7040),(10127,10572),(26248,12029),(26247,12044),(10838,9104),(8334,5613),(23080,7042),(6098,10891),(22029,6980),(17125,7935),(6111,10895),(21613,12645),(22024,6992),(6043,6026),(8331,5603)):
    D=Point(x,y).buffer(14)
    for a in AR:
        if a['k']!='walk' or a['g'].distance(D)>0: continue
        c=unary_union([_C[int(j)].buffer(.02).intersection(D) for j in _T.query(D,predicate='intersects')]);g=a['g'];l=g.intersection(D).difference(c.buffer(.1));l=l.buffer(-.1).buffer(.14)
        if l.area>1: a['g']=g.difference(l);k+=1
AR[:]=[a for a in AR if not(a['k']=='walk' and a['g'].area<.5)];print('left over paving',k)
# the brook that stopped on the beach west of 星川 runs on into the sea
import json as _js,math,numpy as np
from shapely.ops import nearest_points
b=min((l for l in LN if l['k']=='brook'),key=lambda l:l['l'].distance(Point(25216,11409)) if l['l'].length>100 else 1e9);w=min((a for a in AR if a['k']=='water' and a.get('m')),key=lambda a:a['g'].distance(Point(25217,11408)))
e=Point(b['l'].coords[-1]);print('brook end',e.wkt)
def _dec(r):
    x,y=r[0],r[1];P=[(x/10,y/10)]
    for i in range(2,len(r)-1,2): x+=r[i];y+=r[i+1];P.append((x/10,y/10))
    return P
_L=[Polygon(_dec(l[0])).buffer(0) for l in _js.load(open('/tmp/cand/cand27/world.json'))['land']];ld=min(_L,key=lambda g:g.distance(e));sh=nearest_points(e,ld.exterior)[1];d=e.distance(sh);print('to the sea',round(d,1))
c=b['l'].coords;v0_=np.array(c[-1])-np.array(b['l'].interpolate(b['l'].length-8).coords[0]);v0_/=np.hypot(*v0_);v1_=np.array(sh.coords[0])-np.array(c[-1]);v1_/=np.hypot(*v1_)
P0=np.array(c[-1])-v0_*7;P3=np.array(sh.coords[0])+v1_*6;P1=P0+v0_*13;P2=P3-v1_*13;S_=[tuple((1-u)**3*P0+3*(1-u)**2*u*P1+3*(1-u)*u*u*P2+u**3*P3) for u in np.linspace(0,1,24)]
B_=b['l'];z0=B_.length-24;base=[B_.interpolate(v).coords[0] for v in np.linspace(z0,B_.length-9,10)]+S_[1:];bl_=LineString(base);bl_=LineString([bl_.interpolate(v,normalized=True) for v in np.linspace(0,1,40)]);w0=min(w['g'].intersection(Point(base[0]).buffer(6)).area/12*1.02,2*w['g'].exterior.distance(Point(base[0]))+1.6);w0=min(max(w0,2.5),7);pc=list(bl_.coords);pl=[LineString([p,q]).buffer((w0+i/39*.6)/2) for i,(p,q) in enumerate(zip(pc,pc[1:]))]
half=LineString([(B_.interpolate(z0).x,B_.interpolate(z0).y),B_.coords[-1]]).buffer(9,cap_style=2).union(e.buffer(7));w['g']=unary_union([w['g'].difference(half)]+pl).buffer(3).buffer(-3);w['g']=max(getattr(w['g'],'geoms',[w['g']]),key=lambda g:g.area);b['l']=LineString([B_.interpolate(v) for v in np.linspace(0,z0-1,50)]+pc[1:]);m0=np.array(sh.coords[0])-v1_*9;m1=np.array(sh.coords[0])+v1_*3;w['m']=(m0[0],m0[1],m1[0],m1[1])
zz=unary_union(pl).buffer(2.2);n0=len(PT);PT[:]=[t for t in PT if not(abs(t[1]-e.x)<60 and abs(t[2]-e.y)<60 and zz.contains(Point(t[1:3])))];print('trees off',n0-len(PT),w['g'].geom_type,round(w0,1))

# where a farm yard had a footpath and a track side by side to the same road, the track stays
def _pq(g): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>4]
def _drop(r):
    z=r['l'].buffer(r['w']/2+.5);keep=unary_union([q['l'].buffer(q['w']/2+.05) for q in RD if q is not r and not q.get('gone') and q['l'].distance(z)<1]+[Polygon()]);o=[]
    for g in S['f']: o+=_pq(g.difference(z.difference(keep))) if g.intersects(z) else [g]
    S['f'][:]=o
nd=0
for i,c,x,y in((811,'alley',23460,6888),(800,'alley',23670,14377),(768,'alley',3327,10882),(862,'alley',14582,10304),(821,'alley',25642,13032),(853,'alley',15163,9267),(731,'alley',7899,8472),(727,'alley',7474,8681),(817,'alley',27042,9515),(3163,'track',12888,7489)):
    r=RD[i]
    if r['c']!=c or r['l'].distance(Point(x,y))>12: print('not found',i,r['c'],round(r['l'].distance(Point(x,y))));continue
    q0=r['l'];_drop(r);r.update(l=LineString([(1,1),(2,1)]),gone=1,br=[]);nd+=1
print('double ways',nd)
# the crossing on 南半岛公路 reaches a pavement on both sides
D=Point(16674.5,11037).buffer(9);cc=cars(D);z=[t for t in PT if t[0]=='tactile' and Point(t[1:3]).distance(Point(16673,11038))<3][0];pp=[u for u in S['w'] if u.distance(Point(16677,11043))<7];print('pavement near',len(pp),[round(u.area) for u in pp])
if pp:
    u_=max(pp,key=lambda u:u.area);np_=nearest_points(Point(z[1:3]),u_)[1];dx,dy=np_.x-z[1],np_.y-z[2];h=math.hypot(dx,dy) or 1;st=unary_union([LineString([z[1:3],(np_.x+dx/h*2.5,np_.y+dy/h*2.5)]).buffer(1.1),Point(z[1:3]).buffer(1.5)]);st=unary_union([st,u_.intersection(D)]).buffer(2.5).buffer(-2.5)
    setm(5,D,lambda M:M.difference(st).buffer(-.6).buffer(.6));cc=cars(D);setw(D,lambda w:unary_union([w,st]).difference(cc));print('step',round(st.area,1))
# stone bands lying askew across 仓前坊二巷
Q=Point(25138,9934)
for k in('mo','bo','pa'):
    n_=len(S[k]);S[k][:]=[g for g in S[k] if not(hasattr(g,'distance') and g.distance(Q)<7 and g.length<16)];print(k,n_-len(S[k]))
print([(l['k'],round(l['l'].length)) for l in LN if l['l'].distance(Q)<6][:12])
