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
