from shapely.ops import nearest_points
# a footpath over a road has a zebra, a footpath over a railway has boards and a pair of little gates. exec'd in mend16.py before the world is saved
def _geo17(r): return [g for k in('br','tn','ov','oa','un','bk','cu') for g in(r.get(k) or []) if hasattr(g,'distance')]
_W7=[r for r in RD if r['c'] in('path','trail','track','ped') and not r.get('us') and r['l'].length>12];_T7=STRtree([r['l'] for r in _W7]);_DK=[g for r in RD if r.get('hwy') or r.get('exp') or r['c']=='ramp' for g in[r['l'].buffer(r['w']/2+2)]];_DT=STRtree(_DK) if _DK else None;_HB=W['hwy'];_HL=[h['l'].buffer(h['w']/2+8) for h in(_HB if isinstance(_HB,list) else [_HB]) if h.get('l') is not None]
_Z7=[Point(p[1],p[2]) for p in PT if p[0].startswith('zeb')];_ZT=STRtree(_Z7);_new=[];_at=[]
for r in RD:
    if r['c'] not in('hw','main','rural','street') or not 5.4<=r['w']<=16 or r['l'].length<60: continue
    hits=[]
    for j in _T7.query(r['l'],predicate='dwithin',distance=r['w']/2+3.2):
        o=_W7[int(j)]
        if o['c']=='track': continue
        x=o['l'].intersection(r['l'])
        for q in getattr(x,'geoms',[x]):
            if not q.is_empty and q.geom_type=='Point': hits.append((r['l'].project(q),q,o,0))
        for e in(0,-1):
            c=o['l'].coords[e];P=Point(c);s=r['l'].project(P);q=r['l'].interpolate(s)
            if .5<q.distance(P)<r['w']/2+3.2:
                a,b=r['l'].interpolate(max(0,s-1)),r['l'].interpolate(min(r['l'].length,s+1));hits.append((s,q,o,1 if (b.x-a.x)*(P.y-q.y)-(b.y-a.y)*(P.x-q.x)>0 else -1))
            elif q.distance(P)<=.5:
                d=o['l'].interpolate(12 if e==0 else o['l'].length-12);a,b=r['l'].interpolate(max(0,s-1)),r['l'].interpolate(min(r['l'].length,s+1));hits.append((s,q,o,1 if (b.x-a.x)*(d.y-q.y)-(b.y-a.y)*(d.x-q.x)>0 else -1))
    for s,q,o,sd in hits:
        if not 9<s<r['l'].length-9: continue
        if sd and not any(sd*b[3]<0 and abs(b[0]-s)<11 for b in hits): continue
        if any(q.distance(z)<34 for z in _at) or len(_ZT.query(q,predicate='dwithin',distance=30)): continue
        if any(g.distance(q)<7 for g in _geo17(r)+_geo17(o)) or any(h.contains(q) for h in _HL): C['path under or over a road, no zebra']+=1;continue
        a,b=r['l'].interpolate(s-1.5),r['l'].interpolate(s+1.5);t=math.atan2(b.y-a.y,b.x-a.x);w=r['w'];m=max(4,min(16,round(w)));_new.append((f'zeb{m}',q.x,q.y,t+math.pi/2,w/m));_at.append(q);C['zebras where a footpath crosses']+=1
PT+=_new
_RR7=W['rails'];_RT7=STRtree([r['l'] for r in _RR7]);_X7=STRtree([Point(p[1],p[2]) for p in PT if p[0]=='xing'] or [Point(0,0)]);_xa=[]
for o in RD:
    if o['c'] not in('path','trail','track','lane','rural') or o.get('us'): continue
    for j in _RT7.query(o['l'],predicate='intersects'):
        R=_RR7[int(j)];x=o['l'].intersection(R['l'])
        for q in getattr(x,'geoms',[x]):
            if q.is_empty or q.geom_type!='Point': continue
            if len(_X7.query(q,predicate='dwithin',distance=4)) or any(q.distance(z)<2.4 for z in _xa): continue
            if any(g.distance(q)<4 for g in _geo17({k:v for k,v in R.items() if k not in('bk','cu')})+_geo17(o)): C['path under or over the rails']+=1;continue
            k=R['l'].project(q);a,b=R['l'].interpolate(max(0,k-3)),R['l'].interpolate(min(R['l'].length,k+3));PT.append(('xing',q.x,q.y,math.atan2(b.y-a.y,b.x-a.x),max(.5,min(1.2,(o['w']+1)/8))));_xa.append(q);C['boards where a way crosses the rails']+=1;_at.append(q)
print('  mend17',[(round(p.x),round(p.y)) for p in _at][:60],len(_new),len(_xa))
# ---- a ditch that runs to the sea reaches it; trees stand on land; no scrap of revetment alone on a beach
_L7=pickle.load(open('/tmp/h/coast9.pkl','rb'))['LAND'];_ex=STRtree([g.exterior for g in _L7.geoms]);_eg=[g.exterior for g in _L7.geoms];shapely_prepare=__import__('shapely').prepare;shapely_prepare(_L7)
for l in LN:
    if l['k'] not in('drain','ditch','brook','canal'): continue
    c=list(l['l'].coords);ch=0
    for e in(0,-1):
        p=Point(c[e]);i=int(_ex.query_nearest(p)[0]);d=_eg[i].distance(p)
        if not 1.5<d<45 or not _L7.contains(p): continue
        if any(a['g'].distance(p)<4 for a in AR if a['k'] in('water','canalw','moat','brine0') and a['g'].distance(p)<5) or any(o['l'].distance(p)<4 for o in LN if o is not l and o['k'] in('drain','ditch','brook','canal')): continue
        if l['k']=='brook' and d>22: continue
        z=nearest_points(_eg[i],p)[0];u=((z.x-p.x)/d,(z.y-p.y)/d);q=c[1 if e==0 else -2];v=(p.x-q[0],p.y-q[1])
        if v[0]*u[0]+v[1]*u[1]<0: continue               # it comes from the sea side: that is its upper end
        n=[(p.x+u[0]*d*.5+v[0]/(math.hypot(*v) or 1)*d*.12,p.y+u[1]*d*.5+v[1]/(math.hypot(*v) or 1)*d*.12),(z.x+u[0]*1.2,z.y+u[1]*1.2)];c=n[::-1]+c if e==0 else c+n;ch=1;C['ditches led to the sea']+=1
    if ch: l['l']=LineString(c)
_TK=('palm','round','pine','sakura','redmaple','birch','ginkgo','cypress','cedar','shrub','jpine','olive','bamboo','bush');k0=len(PT);_in=[p for p in PT if p[0] in _TK];import numpy as _np7;import shapely as _sh7
_ok=_sh7.dwithin(_L7,_sh7.points(_np7.array([p[1:3] for p in _in])),0.1);_bad={id(p) for p,o in zip(_in,_ok) if not o};PT[:]=[p for p in PT if id(p) not in _bad];C['trees out of the sea']+=k0-len(PT)
# ---- a path stops at the wall of a house, it does not run on under the roof
from shapely.ops import substring as _ss7
_B7=W['blds'];_BT7=STRtree([b['g'] for b in _B7]);_dead=[]
for r in RD:
    if r['c'] not in('path','trail','alley','lane','track') or r.get('us'): continue
    for i in _BT7.query(r['l'],predicate='intersects'):
        b=_B7[int(i)];g=b['g'].buffer(-.3);x=r['l'].intersection(g)
        if x.length<2.5 or b['k'] in('footbridge','canopy','arcade','ruin','gate','gatehouse','station','temple'): continue
        s=[r['l'].project(Point(c)) for u in getattr(x,'geoms',[x]) if u.geom_type=='LineString' for c in u.coords];n=r['l'].length;a,e=min(s),max(s)
        if a<6 and n-e>5: r['l']=_ss7(r['l'],e+.4,n);C['paths end at the wall']+=1
        elif n-e<6 and a>5: r['l']=_ss7(r['l'],0,a-.4);C['paths end at the wall']+=1
        elif b['g'].area<200 and r['c'] in('alley','lane') and not b.get('n'): _dead.append(b);C['houses out of the lane']+=1
_B7[:]=[b for b in _B7 if not any(b is d for d in _dead)]
# ---- the windpump of 鹿鸣原, its tank and its pond stand together, clear of the motorway
_q=next((q for q in W['pois'] if q['n'].startswith('鹿鸣原风车井')),None)
if _q:
    _hz7=unary_union(_HL).buffer(6);_w=[a for a in AR if a['k']=='water' and a['g'].area<600 and a['g'].distance(Point(_q['x'],_q['y']))<45]
    if _w and _w[0]['g'].intersects(_hz7):
        for _d in range(4,60,2):
            _t=__import__('shapely.affinity',fromlist=['x']).translate(_w[0]['g'],-_d,_d*.25)
            if not _t.intersects(_hz7): _w[0]['g']=_t;break
    if _w:
        _c=_w[0]['g'].centroid;_x,_y=_c.x-4,_c.y-13;PT[:]=[p for p in PT if not(p[0]=='windpump' and math.dist(p[1:3],(_q['x'],_q['y']))<70)]+[('windpump',_x,_y,.4,1)]
        PT[:]=[(p[0],_x+7,_y+1,*p[3:]) if p[0] in('tank','woodtank') and math.dist(p[1:3],(_q['x'],_q['y']))<40 else p for p in PT];_q['x'],_q['y']=_x,_y;C['windpump beside its pond']+=1;print('  windpump',round(_x),round(_y),[round(v) for v in _w[0]['g'].bounds])
# ---- the landing stages lie right against the bridge: no gap to jump over
_rl7=[r['l'] for r in W['rails']]
for _n,_p in enumerate(PT):
    if _p[0]!='landstage': continue
    _P=Point(_p[1],_p[2]);_l=min(_rl7,key=lambda l:l.distance(_P));_c=_l.interpolate(_l.project(_P));_d=_c.distance(_P)
    if _d>3: PT[_n]=('landstage',_c.x+(_P.x-_c.x)*1.6/_d,_c.y+(_P.y-_c.y)*1.6/_d,*_p[3:]);C['landing stages against the bridge']+=1
# ---- the oasis brook has its spring on the highest ground of its course, and runs from there both ways: to the lake and to the sea
from shapely.ops import substring
for _l in [l for l in LN if l['k']=='brook' and l['l'].length>1500 and l['l'].distance(Point(13473,7855))<8 and l['l'].distance(Point(14190,7507))<30]:
    _s=_l['l'].project(Point(13473,7855));_a,_b=substring(_l['l'],_s,0),substring(_l['l'],_s,_l['l'].length);_c=_l['l'].interpolate(_s)
    if _a.length>60 and _b.length>60:
        LN.append(dict(_l,l=_a));_l['l']=_b;C['spring of the oasis brook']+=1;print('  spring',round(_c.x),round(_c.y),round(_a.length),round(_b.length))
# ---- a path never lies on the sea: it goes round by the land behind the shore, over brooks on a small bridge
def _way7(a,b,L,obs,wat):
    x0,x1=sorted((a[0],b[0]));y0,y1=sorted((a[1],b[1]));m=140;x0-=m;y0-=m;s=4.;nx,ny=int((x1+m-x0)/s)+1,int((y1+m-y0)/s)+1;X,Y=np.meshgrid(x0+s*np.arange(nx),y0+s*np.arange(ny));z=box(x0-20,y0-20,x0+nx*s+20,y0+ny*s+20);S9=__import__('shapely');K=L.intersection(z);w=np.full(X.shape,1.);w[~S9.contains_xy(K,X,Y)]=400;w[(w<400)&~S9.contains_xy(K.buffer(-7),X,Y)]=7
    for g,c in((wat,26),(obs,300)):
        g=g.intersection(z)
        if not g.is_empty: h=S9.contains_xy(g.buffer(1.5),X,Y);w[h]=np.maximum(w[h],c)
    q=lambda p:(int(round((p[1]-y0)/s)),int(round((p[0]-x0)/s)));P={};D=np.full(X.shape,1e18);A,B=q(a),q(b);D[A]=0;import heapq;H=[(0.,A)]
    while H:
        d,u=heapq.heappop(H)
        if u==B: break
        if d>D[u]: continue
        for di in(-1,0,1):
            for dj in(-1,0,1):
                v=(u[0]+di,u[1]+dj)
                if (di or dj) and 0<=v[0]<ny and 0<=v[1]<nx:
                    e=d+math.hypot(di,dj)*(w[u]+w[v])/2
                    if e<D[v]: D[v]=e;P[v]=u;heapq.heappush(H,(e,v))
    o=[B]
    while o[-1] in P: o.append(P[o[-1]])
    c=list(LineString([a]+[(x0+j*s,y0+i*s) for i,j in o[::-1]][1:-1]+[b]).simplify(3.2).coords)
    for _ in range(3): c=[c[0]]+[v for p,r in zip(c,c[1:]) for v in((p[0]*.75+r[0]*.25,p[1]*.75+r[1]*.25),(p[0]*.25+r[0]*.75,p[1]*.25+r[1]*.75))]+[c[-1]]
    return LineString(c).simplify(.3)
import numpy as np
from shapely.ops import substring as _ss7
_bd7=[a['g'] for a in AR if a['k'] in('pier','quay','mole','deck','boardwalk','riprap','shingle')]
for r in RD:
    if r['c'] not in('path','trail','ped','alley','track') or r.get('us') or r['l'].length<20 or r['l'].within(_L7): continue
    _s=r['l'].difference(_L7);_k=[u.buffer(1) for u in (r.get('br') or [])+(r.get('tn') or [])+(r.get('ov') or [])]+[g for g in _bd7 if g.distance(_s)<1]
    if _k: _s=_s.difference(unary_union(_k))
    if _s.length<12: continue
    _p=sorted(r['l'].project(Point(c)) for u in getattr(_s,'geoms',[_s]) for c in(u.coords[0],u.coords[-1]));_a,_b=max(0,_p[0]-26),min(r['l'].length,_p[-1]+26);_A,_B=r['l'].interpolate(_a),r['l'].interpolate(_b);_z=LineString([_A,_B]).buffer(200)
    _wt=unary_union([a['g'] for a in AR if a['k'] in('water','canalw','brine0','brine1','brine2','brine3','leachpond','leachpond2','reedbed') and a['g'].intersects(_z)]+[l['l'].buffer(2) for l in LN if l['k'] in('brook','canal','drain','ditch','swale') and l['l'].intersects(_z)]);_ob=unary_union([b['g'] for b in W['blds'] if b['g'].intersects(_z)])
    _n=_way7((_A.x,_A.y),(_B.x,_B.y),_L7,_ob,_wt)
    if _n.difference(_L7).length>.4*_s.length: print('  sea path stays',round(_A.x),round(_A.y));continue
    _h=list(_ss7(r['l'],0,_a).coords)[:-1] if _a>1 else [];_t=list(_ss7(r['l'],_b,r['l'].length).coords)[1:] if _b<r['l'].length-1 else [];r['l']=LineString(_h+list(_n.coords)+_t);_x=r['l'].intersection(_wt.buffer(.8));r['br']=[u for u in getattr(_x,'geoms',[_x]) if u.geom_type=='LineString' and u.length>1.5]
    for f in('tn','ov','oa','un','bt'): r[f]=[]
    PT[:]=[p for p in PT if p[0] in('lamp','bench','board') or Point(p[1],p[2]).distance(r['l'])>1.9];C['path taken off the sea']+=1;print('  path off the sea',round(_A.x),round(_A.y),round(_n.length),[round(u.length) for u in r['br']])
# ---- the lake walk ends at the crown of the dam and does not run on through the falling water
for r in RD:
    if r['n']=='云影湖步道' and r['l'].length>2000 and r['l'].distance(Point(9014,4375))<8 and r['l'].distance(Point(9090,4412))<12:
        _s=r['l'].project(Point(9014,4375));_c=list(_ss7(r['l'],0,_s).coords);r['l']=LineString(_c[:-1]+[(9014,4375)]);r['br']=[u for u in r['br'] if u.centroid.distance(r['l'])<1];C['lake walk over the crown of the dam']+=1
# ---- the gatehouse of the monastery stands in its own wall
for b in W['blds']:
    if b.get('use')=='修道院的门房':
        _c=b['g'].centroid;_G=min((a['g'] for a in AR if a['k'] in('garden','green','lawn') and a['g'].area>1200),key=lambda g:g.distance(Point(10182,10412)));_e=_G.buffer(-3.2);_e=max(getattr(_e,'geoms',[_e]),key=lambda u:u.area).exterior;_q=_e.interpolate(_e.project(Point(10204,10430)))
        _dx,_dy=_q.x-_c.x,_q.y-_c.y
        if math.hypot(_dx,_dy)>2: b['g']=__import__('shapely.affinity',fromlist=['x']).translate(b['g'],_dx,_dy);b['parts']=[(p[0]+_dx,p[1]+_dy,*p[2:]) for p in b['parts']];C['gatehouse in its wall']+=1;print('  gatehouse',round(_q.x),round(_q.y))
for r in RD:
    if r['n']=='红栏桥' and r.get('br'): r['bt']=[8]*len(r['br']);C['the red bridge is red']+=1
_nw=len(LN);LN[:]=[l for l in LN if not(l['k']=='wall' and l['l'].length<60 and l['l'].distance(Point(10280,11420))<14)];C['scrap of wall in the grass']+=_nw-len(LN)
PT[:]=[p for p in PT if math.dist(p[1:3],(25600.6,11851))>7];PT.append(('castlegate',25600.6,11851.,-.117,1.));C['gate of the castle']+=1
exec(open('/tmp/h/late24.py').read())
exec(open('/tmp/h/yards24.py').read())
exec(open('/tmp/h/late25.py').read())
exec(open('/tmp/h/late26.py').read())
