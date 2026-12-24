# every small water comes from somewhere and goes somewhere: open ends of canals, drains, ditches and streams are led to the nearest river, pond, channel or the sea; no channel is squeezed by a road or runs under one lengthwise; every road over one has a bridge. exec'd in joints.py before square.py
exec(open('/tmp/h/brookfix.py').read(),dict(globals()))
WG=[u for a in AR if a['k'] in('water','canalw','moat','pool','pond','lake') for u in poly(a['g'])]+[u for g in C9['RIVS'] for u in poly(g)];WT=STRtree(WG)
from skimage.graph import MCP_Geometric as _MCP
from scipy import ndimage as _nd9
_KW={'brook':3.1,'stream':2.6,'canal':2.8,'drain':2.,'ditch':1.5,'rill':1.4,'leachditch':1.6};_C6=6;_WH=np.load('/tmp/h/land.npz')['H'];_wz=lambda x,y:float(_WH[min(_WH.shape[0]-1,max(0,int(y/6))),min(_WH.shape[1]-1,max(0,int(x/6)))])
_wn=collections.Counter();_wlog=[];_LAND9=C9['LAND'];_SB9=_LAND9.boundary
_bigk=('water','canalw','moat','pool','paddyw','paddy','paddyg','oasis','mirror','hotspring','brine0','saltpan','leachpond','pit');_fk9=lambda k:k in('farm','field','veg','wheat','orch','tea','teab','vine','flower','palmgrove','garden','herb','pasture','hayfield','green','bean','fallow') or k.startswith(('terr','fr_','date'))
_pavew=lambda r:r['w']/2+(3.2 if r['c'] in('main','street') else .8)
_rw9=[r for r in RD if r['c'] not in('ghost','trail') and not r.get('ov') and not r.get('tn') and r['l'].length>2];_rwt=STRtree([r['l'] for r in _rw9]);_mw=[W['hwy']['l']] if W.get('hwy') and hasattr(W['hwy'].get('l'),'coords') else []
_bd9=[b['g'] for b in BL];_bdt=STRtree(_bd9)
def _cuts(l,r,pad):                                      # stretches of l on the road r, told apart: crossing or lying along
    z=r['l'].buffer(r['w']/2+pad,cap_style=2);x=l.intersection(z);return [u for u in getattr(x,'geoms',[x]) if u.geom_type=='LineString' and u.length>.3]
# 0. no channel runs through a yard, a car park or a house: it goes round it; two that run side by side become one
_sitek=('court','court_d','yard','asphalt','parking','plaza','plaza_d','schoolyard','site','platform','gravelc','grass_p','sandcourt','turf','run','playground','cemetery','solarfield','slab','apron','forecourt','snowlot','sandlot','walk','garden','jgarden','testtrack')
_sg9=[(a['g'],a) for a in AR if a['k'] in _sitek and a['g'].area>30]+[(b['g'],b) for b in BL if b['k'] not in('funaya','canopy','footbridge','arcade','mill','watermill','bridgehouse')];_st9=STRtree([g for g,_ in _sg9]);_through=[]
def _detour(P,Q,l):
    x0,y0=min(P[0],Q[0])-150,min(P[1],Q[1])-150;S=3;nx,ny=int((max(P[0],Q[0])+150-x0)/S)+1,int((max(P[1],Q[1])+150-y0)/S)+1
    if nx*ny>4e5: return None
    bx=box(x0,y0,x0+nx*S,y0+ny*S);c=np.ones((ny,nx));from PIL import Image as _I,ImageDraw as _ID;im=_I.new('L',(nx,ny));d=_ID.Draw(im)
    def put(g,v):
        for u in getattr(g,'geoms',[g]):
            if u.geom_type=='Polygon' and not u.is_empty: d.polygon([((x-x0)/S,(y-y0)/S) for x,y in u.exterior.coords],fill=v)
    for i in _rwt.query(bx): put(_rw9[i]['l'].buffer(_pavew(_rw9[i])+2.5),2)
    for i in _st9.query(bx): put(_sg9[i][0].buffer(5),1)
    for r in W['rails']:
        if r['l'].intersects(bx): put(r['l'].buffer(5),2)
    m=np.asarray(im);c[m==2]=14;c[m==1]=600;a,b=(int((P[1]-y0)/S),int((P[0]-x0)/S)),(int((Q[1]-y0)/S),int((Q[0]-x0)/S));M=_MCP(c);cum,_=M.find_costs([a],[b])
    if cum[b]>900: return None
    q=np.array([((j+.5)*S+x0,(i+.5)*S+y0) for i,j in M.traceback(b)],float);q[0]=P;q[-1]=Q
    if len(q)>7: f=_nd9.gaussian_filter1d(q,2.2,axis=0,mode='nearest');f[0]=P;f[-1]=Q;q=f
    return list(LineString(q).simplify(.3).coords)
for l in LN:
    if l['k'] not in _KW: continue
    for _ in range(4):
        g=l['l'];w=_KW[l['k']];I=[]
        for i in _st9.query(g,predicate='intersects'):
            x=g.intersection(_sg9[i][0])
            if x.length<2.5: continue
            I.append((i,x))
        if not I: break
        i,x=max(I,key=lambda v:v[1].length);t=[g.project(Point(c)) for u in getattr(x,'geoms',[x]) if hasattr(u,'coords') for c in u.coords];a,b=max(0,min(t)-14),min(g.length,max(t)+14)
        while a>0 and len(_st9.query(g.interpolate(a),predicate='dwithin',distance=6)): a=max(0,a-6)
        while b<g.length and len(_st9.query(g.interpolate(b),predicate='dwithin',distance=6)): b=min(g.length,b+6)
        P,Q=g.interpolate(a).coords[0],g.interpolate(b).coords[0];n=None
        if a>0 and b<g.length: n=_detour(P,Q,l)
        k_=_sg9[i][1]
        if n is None:                                  # it ends inside: cut it back to the edge, the open end is led on below
            u=g.difference(_sg9[i][0].buffer(4));u=max((v for v in getattr(u,'geoms',[u]) if v.geom_type=='LineString'),key=lambda v:v.length,default=None)
            if u is None or u.length<4: l['l']=LineString();break
            l['l']=u;_through.append(('cut back',l['k'],k_['k'],k_.get('n'),*[round(v) for v in x.centroid.coords[0]]));continue
        pre=list(substring(g,0,a).coords);post=list(substring(g,b,g.length).coords);l['l']=LineString(pre[:-1]+n+post[1:]);_through.append(('led round',l['k'],k_['k'],k_.get('n'),*[round(v) for v in x.centroid.coords[0]]))
LN[:]=[l for l in LN if not l['l'].is_empty];_wn['channels through a yard or house']=len(_through)
_cl9=[l for l in LN if l['k'] in _KW and l['l'].length>1];_cT=STRtree([l['l'] for l in _cl9]);_dead=set()
for i in sorted(range(len(_cl9)),key=lambda i:_cl9[i]['l'].length):
    l=_cl9[i]
    if l['k'] in('ditch','brook'): continue
    for j in _cT.query(l['l'],predicate='dwithin',distance=7):
        m=_cl9[j]
        if j==i or j in _dead or m['k']=='ditch': continue
        z=m['l'].buffer(7.5,cap_style=2);x=l['l'].intersection(z).length
        if x<30: continue
        r_=[u for u in getattr(l['l'].difference(z),'geoms',[l['l'].difference(z)]) if u.geom_type=='LineString' and u.length>25];_wn['double channel made one']+=1;_wlog.append(('double',l['k'],*[round(v) for v in l['l'].intersection(z).centroid.coords[0]],round(x)))
        if not r_: _dead.add(i);l['l']=LineString();break
        o=[]
        for u in r_:
            c=list(u.coords)
            for e in(0,-1):
                p=Point(c[e])
                if m['l'].distance(p)<8.5 and min(p.distance(Point(l['l'].coords[0])),p.distance(Point(l['l'].coords[-1])))>1: q=m['l'].interpolate(m['l'].project(p));c=[(q.x,q.y)]+c if e==0 else c+[(q.x,q.y)]
            o.append(LineString(c))
        l['l']=o[0];LN.extend({**l,'l':u} for u in o[1:])
LN[:]=[l for l in LN if not l['l'].is_empty]
# 1. a channel beside a road keeps a bank between the two
def _pushed(l,w):
    n=max(2,int(l.length/4));P=np.array([l.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]);ch=False
    for _ in range(5):
        D=np.zeros_like(P);line=LineString(P);hit=False
        for i in _rwt.query(line,predicate='dwithin',distance=14):
            r=_rw9[i];need=_pavew(r)+w/2+1.7;X=[(line.project(Point(u.coords[0])),line.project(Point(u.coords[-1])),u.length) for u in _cuts(line,r,0)];cr=[(min(a,b)-need*1.5,max(a,b)+need*1.5) for a,b,m in X if m<r['w']*1.9+5 and r['l'].crosses(line)]
            S=np.linspace(0,line.length,len(P))
            for k,p in enumerate(P):
                q=Point(p);d=r['l'].distance(q)
                if d>=need or any(a<=S[k]<=b for a,b in cr): continue
                e=r['l'].interpolate(r['l'].project(q));u=(p-np.array([e.x,e.y]));m=np.hypot(*u)
                if m<.4:
                    a_=dirat(r['l'],r['l'].project(q));u=np.array([-math.sin(a_),math.cos(a_)]);m=1
                if r['l'].project(q)<.5 or r['l'].project(q)>r['l'].length-.5: continue
                v=u/m*(need-d+.3)
                if np.hypot(*v)>np.hypot(*D[k]): D[k]=v
                hit=True
        if not hit: break
        ch=True;D=_nd9.maximum_filter1d(np.abs(D),3,axis=0)*np.sign(_nd9.gaussian_filter1d(D,1.5,axis=0)) if 0 else _nd9.gaussian_filter1d(D,1.3,axis=0,mode='nearest')*1.25;D[0]*=.0;D[-1]*=.0;P=P+D
    if not ch: return None
    P=_nd9.gaussian_filter1d(P,1.,axis=0,mode='nearest') if len(P)>6 else P;P[0]=l.coords[0];P[-1]=l.coords[-1];g=LineString(P).simplify(.15)
    return g if g.is_simple and not any(_bd9[j].intersects(g.buffer(w/2)) and not _bd9[j].intersects(l.buffer(w/2)) for j in _bdt.query(g.buffer(w/2))) else None
def _near9(l,w): return any(_cuts(l,_rw9[i],w/2+.2) for i in _rwt.query(l,predicate='dwithin',distance=12))
for l in LN:
    if l['k'] not in _KW or l['l'].length<12: continue
    w=_KW[l['k']]
    if not _near9(l['l'],w): continue
    g=_pushed(l['l'],w)
    if g is not None and g.distance(l['l'])<1 and g.hausdorff_distance(l['l'])>.4: _wlog.append(('moved off the road',l['k'],*[round(v) for v in l['l'].centroid.coords[0]]));l['l']=g;_wn['channel moved off a road']+=1
# 2. open ends
def _ras9(gs,x0,y0,nx,ny,v,buf,arr,op=np.maximum):
    from PIL import Image as _I,ImageDraw as _ID
    im=_I.new('L',(nx,ny));d=_ID.Draw(im)
    for g in gs:
        for u in getattr(g,'geoms',[g]):
            if u.is_empty: continue
            q=[((x-x0)/_C6,(y-y0)/_C6) for x,y in (u.exterior.coords if u.geom_type=='Polygon' else u.coords)]
            if u.geom_type=='Polygon' and len(q)>2: d.polygon(q,fill=1,outline=1)
            elif len(q)>1: d.line(q,fill=1)
    m=np.asarray(im)>0;arr[m]=op(arr[m],v);return m
_ponds=[]
def _solve():
    L=[l for l in LN if l['k'] in _KW and l['l'].length>1];T=STRtree([l['l'] for l in L]);big=[u for a in AR if a['k'] in _bigk for u in poly(a['g'])]+[u for g in C9['RIVS'] for u in poly(g)];BT=STRtree(big);farm=[a['g'] for a in AR if _fk9(a['k'])];FT=STRtree(farm);O=[]
    for i,l in enumerate(L):
        w=_KW[l['k']];z=[_wz(*l['l'].coords[e]) for e in(0,-1)]
        for e in(0,-1):
            p=Point(l['l'].coords[e])
            if len(BT.query(p,predicate='dwithin',distance=w/2+1.5)) or not _LAND9.contains(p) or p.distance(_SB9)<6 or any(j!=i for j in T.query(p,predicate='dwithin',distance=w/2+2)): continue
            if l['k'] in('ditch','rill') and len(FT.query(p,predicate='dwithin',distance=6)) : continue
            O.append((l,e,p,z[0 if e==0 else 1]>z[1 if e==0 else 0]+.05))
    return L,T,big,BT,O
def _route(p,l,up,L,T,big,BT):
    R=66;x0,y0=p.x-R*_C6,p.y-R*_C6;n=2*R+1;c=np.ones((n,n));bx=box(x0,y0,x0+n*_C6,y0+n*_C6);z0=_wz(p.x,p.y);j0,i0=int(y0/6),int(x0/6);Hs=np.full((n,n),z0)
    a0,b0=max(0,j0),max(0,i0);sub=_WH[a0:j0+n,b0:i0+n];Hs[a0-j0:a0-j0+sub.shape[0],b0-i0:b0-i0+sub.shape[1]]=sub
    c+=np.maximum(0,(z0-Hs) if up else (Hs-z0))*2.2+_nd9.generic_gradient_magnitude(Hs,_nd9.sobel)/8*.35
    _ras9([r['l'].buffer(r['w']/2) for r in(_rw9[k] for k in _rwt.query(bx))],x0,y0,n,n,9,0,c);_ras9([g.buffer(6) for g in(_bd9[k] for k in _bdt.query(bx))],x0,y0,n,n,900,0,c);_ras9([r['l'].buffer(5) for r in W['rails'] if r['l'].intersects(bx)],x0,y0,n,n,40,0,c);_ras9([a['g'] for a in AR if a['k'] in('yard','court','court_d','plaza','plaza_d','parking','asphalt','schoolyard','cemetery','platform','garden','site','quay') and a['g'].intersects(bx)],x0,y0,n,n,500,0,c)
    t=np.zeros((n,n));G=[big[k] for k in BT.query(bx) if big[k].area>60];_ras9(G,x0,y0,n,n,1,0,t);_ras9([L[k]['l'] for k in T.query(bx) if L[k] is not l and L[k]['l'].length>25 and L[k]['k']!='ditch'],x0,y0,n,n,1,0,t);sea=[u for u in poly(bx.difference(_LAND9))];_ras9(sea,x0,y0,n,n,1,0,t);t=t>0;t&=(Hs>z0-1.5) if up else (Hs<z0+.6)
    if not t.any(): return None
    m=_MCP(c);cum,_=m.find_costs([(R,R)]);cu=np.where(t,cum,1e9);k=np.unravel_index(cu.argmin(),cu.shape)
    if cu[k]>150: return None
    q=np.array([((b+.5)*_C6+x0,(a+.5)*_C6+y0) for a,b in m.traceback(k)],float);q[0]=(p.x,p.y)
    if len(q)<2: q=np.vstack([q,q+.01])
    if len(q)>5: s=_nd9.gaussian_filter1d(q,2,axis=0,mode='nearest');s[0]=q[0];s[-1]=q[-1];q=s
    e=Point(q[-1]);near=min(((g.distance(e),0,g) for g in G+sea),default=(1e9,0,None),key=lambda v:v[0]);nl=min(((L[k]['l'].distance(e),1,L[k]['l']) for k in T.query(e.buffer(12)) if L[k] is not l),default=(1e9,1,None),key=lambda v:v[0]);b=min(near,nl,key=lambda v:v[0])
    if b[2] is None: return None
    if b[1]: z=b[2].interpolate(b[2].project(e));q=np.vstack([q[:-1],[(z.x,z.y)]])
    else:
        x=LineString(q).difference(b[2].buffer(-1.2)) if len(q)>1 else None
        if x is not None and not x.is_empty:
            f=min(getattr(x,'geoms',[x]),key=lambda u:u.distance(p));q=np.array(f.coords);z=b[2].exterior.interpolate(b[2].exterior.project(Point(q[-1])));q=np.vstack([q,[(z.x,z.y)]]) if math.dist(q[-1],(z.x,z.y))>.2 else q
    g=LineString(q).simplify(.4);return g if g.length>.8 else None
def _pond9(p,l,e,name,d):                              # a pool of its own at the end of the channel
    o=l['l'].interpolate(min(12,l['l'].length*.8) if e==0 else max(l['l'].length*.2,l['l'].length-12));a=math.atan2(p.y-o.y,p.x-o.x)
    for rr,ex in((11,0),(8.5,0),(6.5,0),(8,12),(6.5,24),(6,38),(5,8),(5.5,55),(5.5,75)):
        for da in(0,.35,-.35,.8,-.8,1.3,-1.3,1.8,-1.8,2.4,-2.4):
            if not ex and abs(da)>1.4: continue
            c=(p.x+math.cos(a+da)*(rr*.86+ex),p.y+math.sin(a+da)*(rr*.86+ex));k=int(p.x)%7;g=Polygon([(c[0]+rr*(1+.13*math.sin(2*t+k)+.07*math.sin(3*t+k*2))*math.cos(t),c[1]+rr*.82*(1+.1*math.cos(2*t+k))*math.sin(t)) for t in np.arange(0,6.283,.22)]).buffer(0);h=g.buffer(3)
            if any(_rw9[i]['l'].distance(g)<_pavew(_rw9[i])+2 for i in _rwt.query(h.buffer(9))) or len(_bdt.query(h,predicate='intersects')) or len(WT.query(h,predicate='intersects')) or not _LAND9.contains(h) or any(r['l'].distance(h)<5 for r in W['rails']): continue
            if ex:
                n=LineString([p,(p.x+math.cos(a+da)*(ex+1),p.y+math.sin(a+da)*(ex+1))])
                if len(_bdt.query(n.buffer(1.5),predicate='intersects')): continue
                l['l']=LineString(list(n.coords)[::-1]+list(l['l'].coords)[1:]) if e==0 else LineString(list(l['l'].coords)[:-1]+list(n.coords))
            AR.append(dict(k='water',g=g,n=name,d=d,small=1));WG.append(g)
            for t in np.arange(k,6.28+k,.7): PT.append(('reeds',c[0]+(rr+.6)*math.cos(t),c[1]+(rr*.82+.6)*math.sin(t),0,.8))
            _ponds.append((round(p.x),round(p.y)));return True
    return False
_left=[]
for _round in range(3):
    L,T,big,BT,O=_solve();_wn[f'open ends, round {_round+1}']=len(O)
    if not O: break
    for l,e,p,up in O:
        if _round: 
            q=Point(l['l'].coords[e])
            if q.distance(p)>.5: continue
        g=_route(p,l,up,L,T,big,BT)
        if g is None and _round==0: g=_route(p,l,not up,L,T,big,BT) if l['l'].length<60 else None
        if g is not None:
            c=list(g.coords)[1:];l['l']=LineString(c[::-1]+list(l['l'].coords)) if e==0 else LineString(list(l['l'].coords)+c);_wn['channel led on to water']+=1;_wlog.append(('led on',l['k'],round(p.x),round(p.y),round(g.length)));T=STRtree([q['l'] for q in L]);continue
        ok=_pond9(p,l,e,'蓄水塘' if up else '渗水塘','天不下雨的时候，田里的水就从这里放。' if up else '田里流下来的水停在这里，慢慢渗进土里。')
        if ok: _wn['pond at the end of a channel']+=1;WT=STRtree(WG)
        elif _round==2: _left.append((l['k'],round(p.x),round(p.y),round(l['l'].length)))
for l in [l for l in LN if l['k'] in('canal','drain','ditch','rill') and l['l'].length<16]:
    if any((q[0],round(l['l'].length))==(l['k'],q[3]) for q in _left): LN[:]=[m for m in LN if m is not l];_wn['stub of a channel gone']+=1
# 3. the same once more for what was led on, then a bridge wherever a road crosses
for l in LN:
    if l['k'] in _KW and l['l'].length>12 and _near9(l['l'],_KW[l['k']]):
        g=_pushed(l['l'],_KW[l['k']])
        if g is not None and g.hausdorff_distance(l['l'])>.4: l['l']=g;_wn['channel moved off a road']+=1
_cl9=[l for l in LN if l['k'] in _KW];_cT=STRtree([l['l'] for l in _cl9])
for r in RD:
    if r['c']=='ghost' or r.get('tn') : continue
    old=[b.buffer(5) for f in('br','ov') for b in(r.get(f) or [])]
    for i in _cT.query(r['l'],predicate='intersects'):
        w=_KW[_cl9[i]['k']]
        if r['c']=='trail' and w<2: continue
        for u in getattr(r['l'].intersection(_cl9[i]['l'].buffer(w/2+1.6)),'geoms',[r['l'].intersection(_cl9[i]['l'].buffer(w/2+1.6))]):
            if u.geom_type!='LineString' or u.length<1.5 or not u.buffer(.1).intersects(_cl9[i]['l']) or any(b.intersects(u) for b in old): continue
            r['br']=list(r.get('br') or [])+[u];old.append(u.buffer(3));_wn['bridge over a channel']+=1
WG=[u for a in AR if a['k'] in('water','canalw','moat','pool','pond','lake') for u in poly(a['g'])]+[u for g in C9['RIVS'] for u in poly(g)];WT=STRtree(WG)
# nothing small stands in a channel, and short side cuts whose channel moved away go
_cl9=[l for l in LN if l['k'] in _KW];_cT=STRtree([l['l'] for l in _cl9]);_keep=[]
for l in LN:
    if l['k']=='notch' and not any(_cl9[i]['l'].distance(l['l'])<1.5 for i in _cT.query(l['l'],predicate='dwithin',distance=1.5)): _wn['side cut without a channel gone']+=1;continue
    if l['k']=='notch' and len(_st9.query(l['l'],predicate='intersects')): _wn['side cut without a channel gone']+=1;continue
    _keep.append(l)
LN[:]=_keep
_wetok={'reeds','sluice','plank','lily','pondpump','egret','boat','raft','waterwheel','fern','stone','stepstone','boulder','fall','pondlily','rush','duck','bridge','heron','net'};_n0=len(PT);PT[:]=[p for p in PT if p[0] in _wetok or not len(_cT.query(Point(p[1],p[2]),predicate='dwithin',distance=1.1))];_wn['things standing in a channel gone']=_n0-len(PT)
_n0=len(PT);PT[:]=[p for p in PT if p[0] not in('sluice','plank') or len(_cT.query(Point(p[1],p[2]),predicate='dwithin',distance=4))];_wn['sluice or plank without a channel gone']=_n0-len(PT)
json.dump(_through,open('/tmp/h/waterthrough.json','w'),ensure_ascii=False)
print('small waters',dict(_wn),'left open',_left);json.dump(_wlog,open('/tmp/h/waterways.json','w'));NT['channel ends led on']=_wn['channel led on to water']
