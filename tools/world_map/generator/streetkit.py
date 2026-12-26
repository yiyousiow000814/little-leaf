# what stands on a pavement: lamps, benches with a bin, trees in their pits, the yellow strip on main streets. In every region its own lamp and tree, never in front of a door, a corner or a crossing. exec'd at the end of joints.py
_kn=collections.Counter();_WP=list(getattr(WKU,'geoms',[WKU]));_wt9=STRtree(_WP);_be9=[Point(p[1],p[2]) for p in PT if p[0] in('zebra','xing','zeb16','psign','signpost','bs_pole','grate') or p[0].startswith('bs_')];_bet=STRtree(_be9)
_LS={'小叶镇':'lamp','欧洲旧城区':'gaslamp','精灵森林':'glowlamp','森林小镇':'lantern','枫林城':'lantern','樱花小镇':'lantern','雾泉乡':'lantern','白鹤城':'lantern','鹿鸣原':'lantern','灯河港':'lantern','云端城市':'glowlamp','雪山村庄':'gaslamp'}
_TS={'小叶镇':'round','欧洲旧城区':'round','枫林城':'redmaple','樱花小镇':'sakura','热带岛屿':'palm','海边小镇':'palm','沙漠绿洲':'palm','雪山村庄':'pine','森林小镇':'pine','星川':'ginkgo','白鹤城':'jpine','灯河港':'ginkgo','鹿鸣原':'redmaple','雾泉乡':'redmaple','云端城市':'cloudtree','雪笠村':'pine'}
from pavespec import R as _PR9
def _reg9(x,y):
    b=min((r for r in _PR9.values() if r['中心']),key=lambda r:math.dist((x,y),r['中心'])/r['半径']);return b['名'] if math.dist((x,y),b['中心'])<b['半径']*1.5 else ''
_dr9=STRtree([b['g'] for b in BL if b['k'] not in keepk]);_old9=STRtree([Point(p[1],p[2]) for p in PT if p[0] in('lamp','gaslamp','lantern','glowlamp','bench','bin') or p[0] in TR]);_nw=[];_cell=collections.defaultdict(list)
def _near9(x,y,d):
    return any(math.dist((x,y),q)<d for a in(-1,0,1) for b in(-1,0,1) for q in _cell.get((int(x/12)+a,int(y/12)+b),()))
def _put9(k,x,y,a,z,room,free=2.2):
    P=Point(x,y)
    if not any(_WP[i].buffer(-room).contains(P) for i in _wt9.query(P,predicate='intersects')) : _kn['no room']+=1;return False
    if len(_bet.query(P,predicate='dwithin',distance=5.5)) or len(_old9.query(P,predicate='dwithin',distance=5)) or _near9(x,y,free) or len(_dr9.query(P,predicate='dwithin',distance=.7 if k!='tree' else 2.4)): return False
    _nw.append((k,x,y,a,z));_cell[(int(x/12),int(y/12))].append((x,y));_kn[k]+=1;return True
_nodes9=STRtree([Point(c) for r in RD if r['c'] in CAR for c in(r['l'].coords[0],r['l'].coords[-1])])
for r in RD:
    if r['c'] not in CAR or r.get('tn') or r.get('hwy'): continue
    sw=r.get('sw');fl=r.pop('fl',None) or []
    if not sw and not fl: continue
    l=r['l'];L=l.length;w=r['w']/2
    if L<14: continue
    m=l.interpolate(.5,normalized=True);rg=_reg9(m.x,m.y);lamp=_LS.get(rg,'lamp');tree=_TS.get(rg,'round');main=r['c'] in('main','street');h0=int(m.x*7+m.y*3)%9;st=26 if main else 34;i=0;s=7+h0
    while s<L-5:
        p=l.interpolate(s);t=dirat(l,s);sides=[1 if i%2 else -1] if sw else [1 if any(a<=s<=b and d for a,b,d in fl) else -1] if any(a<=s<=b for a,b,d in fl) else []
        if len(_nodes9.query(p,predicate='dwithin',distance=w+5)): s+=5;continue
        for sd in sides:
            f=lambda o,ds=0:(p.x-math.sin(t)*o*sd+math.cos(t)*ds,p.y+math.cos(t)*o*sd+math.sin(t)*ds)
            _put9(lamp,*f(w+.6),0,1 if main else .85,.3)
            if i%4==2 and (main or fl):
                if _put9('bench',*f(w+(1.15 if (sw or 2.4)>=2.4 else 1.),4.5),t+(math.pi if sd>0 else 0),.9,.55): _put9('bin',*f(w+.7,6.4),0,.8,.3,1.2)
            if main and (sw or 0)>=3 and r['c']=='main' and rg:
                for ds in(9,17): _put9('pottedtree' if rg in('云端城市','欧洲旧城区') else tree,*f(w+.95,ds),0,.42,.5,4)
        s+=st;i+=1
PT+=_nw;print('street furniture',dict(_kn),flush=True)
# the yellow strip on the pavement of main streets
_tl=[]
for r in RD:
    if r['c']!='main' or not r.get('sw') or r['l'].length<30 or r.get('hwy') or not _reg9(*r['l'].interpolate(.5,normalized=True).coords[0]): continue
    for sd in(1,-1):
        try: o=r['l'].parallel_offset(r['w']/2+1.9,'left' if sd>0 else 'right',join_style=1)
        except Exception: continue
        if not o.is_empty: _tl.append(o.buffer(.17,cap_style=2))
_tn9=0
for g in _tl:
    q=[_WP[i] for i in _wt9.query(g,predicate='intersects')]
    if not q: continue
    x=g.intersection(unary_union([u.intersection(box(*g.bounds).buffer(2)) for u in q]).buffer(-.5));b=[b_ for b_ in(_dr9.geometries[i].buffer(.4) for i in _dr9.query(g,predicate='dwithin',distance=.4))]
    if b: x=x.difference(unary_union(b))
    for u in poly(x):
        if u.area>1.5: AR.append(dict(k='tact',g=u.simplify(.04),pri=3.6));_tn9+=1
print('yellow strips',_tn9,flush=True)
