# the shopping areas the user agreed to: in the core whole rows of narrow shops stand right at a wide pavement, in the
# transition band the ground floor is a shop and people live above it.  Zones: zones287.py
import random,json,copy,shapely
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
import sys;sys.path.insert(0,'/tmp/h')
from zones287 import zones
from collections import Counter
_pp=lambda g,a=0:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
def _lf(cx,cy,a):
    c,s=math.cos(a),math.sin(a)
    return (lambda x,y:((x-cx)*c+(y-cy)*s,-(x-cx)*s+(y-cy)*c)),(lambda u,v:(cx+u*c-v*s,cy+u*s+v*c))
def _rect(p):
    x,y,w,d,a=p[:5];_,g=_lf(x,y,a);return Polygon([g(-w/2,-d/2),g(w/2,-d/2),g(w/2,d/2),g(-w/2,d/2)])
_seed=lambda b:random.Random(int(b['g'].centroid.x*7)*1000003+int(b['g'].centroid.y*13)+287)
_Z=zones(BL,RD);HK={'machiya','house','stone','cabin','adobe','cloud','shop_b','tower_b','shop','chalet'}
OKU={None,'店铺','杂货店','餐厅','面包店','茶馆','小吃铺','修理铺','手工作坊','便当店','楼下店铺，楼上住家'}
# what a street of shops holds: many small ones, few of a kind side by side
USE={'枫林城':['餐厅','茶馆','点心铺','布店','杂货店','旧书店','药铺','陶器铺','小吃铺','花店','木匠铺','酱油铺'],'星川':['拉面店','小吃铺','唱片行','游戏厅','药妆店','便利店','服装店','书店','咖啡馆','餐厅','电器行','理发店','花店'],'白鹤城':['茶馆','点心铺','伞铺','布店','餐厅','旧书店','面馆','杂货店','梳子铺','花店'],'灯河港':['八音盒店','咖啡馆','面包店','餐厅','船具店','玻璃铺','杂货店','旧书店','帽子店','花店'],'樱花小镇':['点心铺','茶馆','餐厅','文具店','布店','花店','小吃铺','面馆','杂货店','木屐铺'],'旧城区':['面包店','咖啡馆','餐厅','钟表店','书店','帽子店','奶酪铺','花店','裁缝铺','药铺'],'海边小镇':['鱼铺','餐厅','贝壳铺','冰淇淋店','渔具店','面包店','咖啡馆','杂货店','花店','泳具店'],'沙漠绿洲':['香料铺','地毯铺','餐厅','茶馆','铜器铺','水果铺','布店','杂货店','陶器铺','椰枣铺'],'森林小镇':['木匠铺','餐厅','面包店','蘑菇铺','杂货店','书店','茶馆','乐器铺','玩具店','花店'],'云端城市':['羊毛铺','茶馆','餐厅','热汤店','风筝铺','杂货店','书店','面包店','帽子店'],'小叶镇':['餐厅','面包店','杂货店','花店','茶馆','旧书店','文具店','小吃铺','理发店','药铺','服装店','修理铺','点心铺','水果铺']}
_named={p['n'] for p in W['pois']};_PT0=shapely.STRtree([Point(p['x'],p['y']) for p in W['pois']])
CORE={};MIDS={}
for t,(c,m) in _Z.items():
    shapely.prepare(c);shapely.prepare(m)
    for i,b in enumerate(BL):
        if b['k'] not in HK or b.get('n') or not 40<b['g'].area<520 or b.get('use') not in OKU or b['parts'][0][5] in('cone','round','dome'): continue
        q=b['g'].centroid
        if len(_PT0.query(b['g'],'contains')): continue
        if c.contains(q): CORE[i]=t
        elif m.contains(q): MIDS[i]=t
_OLD=[b['g'] for b in BL];_BT=shapely.STRtree(_OLD);_WT=shapely.STRtree(S['w']);_MM=[z for k in S['m'] for z in S['m'][k]];_MT=shapely.STRtree(_MM);_FTn=shapely.STRtree(S['f'])
_RW=[r for r in RD if not r.get('gone')];_RT=shapely.STRtree([r['l'] for r in _RW]);_AT=shapely.STRtree([a['g'] for a in AR]);BADA={'water','river','lake','pond','canal','park','quay','pool','parking','station','stall_g','pkwalk','pkisle','plaza','sandlot','tram','track','busbay','bridge','field','paddy','rail'}
_LT=shapely.STRtree([l if not isinstance(l,dict) else l['l'] for l in W['rails']]);SHF=3.0
_pal={}
for _i,_t in {**CORE,**MIDS}.items(): _pal.setdefault((_t,BL[_i]['k']),[]).append(BL[_i]['parts'][0][6])
_done=[];_newb=[];LOT={};_STRP=[];why=Counter();_used=set()
def _hit(T,L,g,a): return any(L[int(j)].intersection(g).area>a for j in T.query(g,'intersects'))
_AL=[]
for r in _RW:                      # lanes on foot stay open at their full width (door steps do not count)
    if r['c']!='ghost' and r['l'].length>7.5 and not r.get('tn'):
        z=r['l'].buffer(max(r['w']/2+.9,2.2),cap_style=2)
        for j in _FTn.query(z,'intersects'): _AL+=[q for q in _pp(S['f'][int(j)].intersection(z),.5)] if S['f'][int(j)].geom_type else []
_ALT=shapely.STRtree(_AL)
def _free(g,skip):
    if _hit(_ALT,_AL,g.buffer(.1,join_style=2),.1): return 'alley'
    if _hit(_WT,S['w'],g,.15) or _hit(_MT,_MM,g,.02): return 'road'
    if len(_LT.query(g,'dwithin',distance=5)): return 'rail'
    if any(_RW[int(j)]['c']!='path' or _RW[int(j)]['l'].intersection(g).length>3 for j in _RT.query(g,'intersects') if not _RW[int(j)].get('tn')): return 'line'
    if any(int(j) not in skip and _OLD[int(j)].intersection(g).area>.25 for j in _BT.query(g,'intersects')): return 'house'
    if any(AR[int(j)]['k'] in BADA and AR[int(j)]['g'].intersection(g).area>1.5 for j in _AT.query(g,'intersects')): return 'area'
    if any(q.intersection(g).area>.2 for q in _done if q.distance(g)<.01): return 'row'
    return None
def _frontage(i):
    """frame at the pavement edge before the house: u along the pavement, v away from the street"""
    b=BL[i];g=b['g'];best=None
    for a0 in {round(p[4]%(math.pi/2),4) for p in b['parts'][:1]}:
        cx,cy=g.centroid.coords[0]
        for q in range(4):
            a=a0+q*math.pi/2;f,gg=_lf(cx,cy,a);P=[f(*c) for c in g.exterior.coords];v0=min(p[1] for p in P);u0=min(p[0] for p in P);u1=max(p[0] for p in P);um=(u0+u1)/2
            ray=LineString([gg(um,v0+.3),gg(um,v0-9)]);js=_WT.query(ray,'intersects')
            if not len(js): continue
            d=min(Point(gg(um,v0)).distance(S['w'][int(j)].intersection(ray)) for j in js)
            if any(_OLD[int(j)].intersection(ray).length>.3 for j in _BT.query(ray,'intersects') if int(j)!=i): continue
            s=d+(0 if b.get('door') and abs(f(*b['door'])[1]-v0)<.8 else 3.2)
            if best is None or s<best[0]: best=(s,a,f,gg,u0,u1,v0,max(p[1] for p in P),d)
    return best
import math as _m
_ord=sorted(CORE,key=lambda i:(CORE[i],round(BL[i]['g'].centroid.x/60),BL[i]['g'].centroid.y))
_FR={i:_frontage(i) for i in _ord}
for i in _ord:
    b=BL[i];F=_FR[i]
    if not F: why['no pavement']+=1;continue
    s,a,f,g,u0,u1,v0,v1,d=F;rng=_seed(b);P0=v0-d;fr=P0+min(SHF,max(1.2,v1-P0-9))                    # P0: edge of the pavement, fr: new shop front
    if v1-fr<7.2 or b['k']=='tower_b' and b['g'].area>260: why['shallow or tall']+=1;continue
    # the row grows into the gap beside the house, up to half way to the next one
    for sg in(-1,1):
        for st in range(14):
            e=(u0-.5 if sg<0 else u1+.5);bx=Polygon([g(min(e,u0 if sg<0 else u1),fr),g(max(e,u0 if sg<0 else u1),fr),g(max(e,u0 if sg<0 else u1),fr+8.5),g(min(e,u0 if sg<0 else u1),fr+8.5)])
            nb=[int(j) for j in _BT.query(bx.buffer(.0),'dwithin',distance=.5*(st+1)) if int(j)!=i and _OLD[int(j)].area>30]
            if _free(bx,{i}) or any(j in CORE for j in nb) and st>0: break
            strip=Polygon([g(min(e,u0 if sg<0 else u1),P0+.1),g(max(e,u0 if sg<0 else u1),P0+.1),g(max(e,u0 if sg<0 else u1),fr),g(min(e,u0 if sg<0 else u1),fr)])
            if _hit(_MT,_MM,strip,.02): break
            if sg<0: u0=e
            else: u1=e
    L=u1-u0;m=max(1,round(L/(rng.uniform(6.4,7.6) if b['k']!='tower_b' else 10)));ws=[1+rng.uniform(-.13,.13) for _ in range(m)];q=sum(ws);ws=[w/q*L for w in ws];dmax=v1-fr;out=[];t=u0;main=None
    base={k:b[k] for k in('k','n','a','town','who') if b.get(k)};fl=[b['h'],b['h'],max(1,b['h']-1),b['h']+1] if b['h']<4 else [b['h'],b['h']-1,b['h']+1,b['h']]
    rf=b['parts'][0][5];rf='gable' if rf=='hip' and m>1 else rf
    for n_,w in enumerate(ws):
        dd=min(dmax,rng.choice([10,10.5,11,12,13]));bad=1
        while dd>=6.5:
            p=(*g(t+w/2,fr+dd/2),w,dd,a,rf,b['parts'][0][6]);r=_rect(p);bad=_free(r,{i})
            if not bad or bad in('road','line'): break
            dd-=.8
        if not bad and dd>=6.5: out.append((t+w/2,w,dd,p,r))
        else: why['unit '+str(bad)]+=1
        t+=w
    if not out: why['nothing fits']+=1;continue
    c0=min(range(len(out)),key=lambda k:abs(out[k][0]-(f(*b['door'])[0] if b.get('door') else 0)));U=[];us=USE[CORE[i]]
    for k,(cu,w,dd,p,r) in enumerate(out):
        _pc=_pal[(CORE[i],b['k'])];cl_=p[6] if k==c0 else rng.choice(_pc)
        for _ in range(6):
            if U and cl_==U[-1]['parts'][0][6]: cl_=rng.choice(_pc)
        p=(*p[:6],cl_);bs=base if k==c0 else {q:base[q] for q in('k','town') if q in base};o=dict(bs,parts=[p],g=r,h=min(fl) if False else (b['h'] if k==c0 else rng.choice(fl)))
        u_=rng.choice(us)
        while U and u_==U[-1]['use']: u_=rng.choice(us)
        o['use']='楼下店铺，楼上住家' if b.get('who') and k==c0 else u_;o['door']=g(cu+rng.choice([-.2,0,.2])*w,fr);o['dr']=(a-math.pi/2,rng.choice([7,7,1,3]));U.append(o)
    _newb.append((i,U));LOT[i]=(a,g,u0,u1,fr,v1,P0);_done+=[u['g'] for u in U]
    lo,hi=min(o_[0]-o_[1]/2 for o_ in out),max(o_[0]+o_[1]/2 for o_ in out);_STRP.append(Polygon([g(lo,P0-.4),g(hi,P0-.4),g(hi,fr+.02),g(lo,fr+.02)]))
_rows={q[0] for q in _newb};print('core',len(CORE),'rows',len(_newb),'units',sum(len(q[1]) for q in _newb),dict(why))
# houses of the core that stay as they are, and the ground floors of the transition band, become shops where they are
sh=0
for i,t in list(CORE.items())+list(MIDS.items()):
    if i in _rows: continue
    b=BL[i];rng=_seed(b)
    if b.get('use') is None and (i in CORE or rng.random()<.62): b['use']='楼下店铺，楼上住家' if b.get('who') or i in MIDS and rng.random()<.45 else rng.choice(USE[t]);sh+=1
print('shops in place',sh)
# ---- the pavement goes on to the shop fronts
_uu=shapely.STRtree(_done);wid=0;_bl2=[g for j,g in enumerate(_OLD) if j not in _rows];_b2=shapely.STRtree(_bl2);_SU=_pp(unary_union([p.buffer(3.2,join_style=2) for p in _STRP]).buffer(-3.2,join_style=2),2);_strip=[]
for q in _SU:
    h=[_done[int(j)].buffer(.02,join_style=2) for j in _uu.query(q)]+[_bl2[int(j)].buffer(.05) for j in _b2.query(q)]+[_MM[int(j)] for j in _MT.query(q)]+[AR[int(j)]['g'] for j in _AT.query(q) if AR[int(j)]['k'] in('water','river','lake','pond','canal','pool')]
    q=q.difference(unary_union(h)) if h else q
    for q in _pp(q,1):
        js=[int(j) for j in _WT.query(q,'dwithin',distance=.3)]
        if not js: continue
        _strip.append(q);j=max(js,key=lambda j:S['w'][j].intersection(q.buffer(.3)).area);g=unary_union([S['w'][j],q.buffer(.02,join_style=2)]).buffer(.3,join_style=2).buffer(-.3,join_style=2);oth=[S['w'][k] for k in js if k!=j]+[_MM[int(z)] for z in _MT.query(q.buffer(1))]
        g=g.difference(unary_union(oth)) if oth else g;S['w'][j]=max(_pp(g),key=lambda z:z.area);wid+=1
_SP=unary_union(_strip);_ST=shapely.STRtree(_strip);_UN=unary_union([u.buffer(.02,join_style=2) for u in _done]);_TAKE=unary_union([_UN,_SP.buffer(.02)]);shapely.prepare(_TAKE)
