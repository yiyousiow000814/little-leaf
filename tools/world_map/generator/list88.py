# parks: one lawn instead of blocks with strips between them; no paved path that stops in the grass; the pond bridge reaches both shores
import collections as _co88
from shapely.ops import nearest_points as _np88
_n88=_co88.Counter()
_K8=[a for a in AR if a['k']=='park'];_t8=_T48([a['g'] for a in _K8]);_par=list(range(len(_K8)))
def _f8(i):
    while _par[i]!=i: _par[i]=_par[_par[i]];i=_par[i]
    return i
for i,a in enumerate(_K8):
    for j in _t8.query(a['g'],predicate='dwithin',distance=4.6):
        j=int(j)
        if j>i:
            x=a['g'].buffer(2.35).intersection(_K8[j]['g'].buffer(2.35)).area
            if x>7: _par[_f8(i)]=_f8(j)
_grp=_co88.defaultdict(list)
for i in range(len(_K8)): _grp[_f8(i)].append(i)
_rd8=[r['l'].buffer(r['w']/2+.6) for r in RD if r['c'] not in('trail',)];_rt8=_T48(_rd8);_MW=[g for v in S['m'].values() for g in v]+list(S['w']);_mw8=_T48(_MW)
_HD=[a['g'].buffer(.25) for a in AR if a['k'] in('garden','court','jgarden','water','veg','yard','sandlot','court_d','gravelc','farm','paddy','paddyw','paddyg','asphalt','parking','schoolyard','plaza','snowlot','moat','cemetery')];_ht8=_T48(_HD);_dead=set()
for ids in _grp.values():
    if len(ids)<2: continue
    ids.sort(key=lambda i:-_K8[i]['g'].area);g=unary_union([_K8[i]['g'].buffer(0) for i in ids]);u=g.buffer(2.4,join_style=2,mitre_limit=2).buffer(-2.4,join_style=2,mitre_limit=2);new=u.difference(g.buffer(.02))
    cut=[_rd8[int(k)] for k in _rt8.query(new,predicate='intersects')]+[_MW[int(k)] for k in _mw8.query(new,predicate='intersects')]+[_HD[int(k)] for k in _ht8.query(new,predicate='intersects')]
    if cut: new=new.difference(unary_union(cut))
    g=unary_union([g.buffer(.03),new.buffer(.05)]).buffer(-.02);P=sorted(getattr(g,'geoms',[g]),key=lambda q:-q.area)
    P=[Polygon(q.exterior,[h for h in q.interiors if Polygon(h).area>6]) for q in P if q.area>8]
    b=_K8[ids[0]];b['g']=P[0];AR.extend({**b,'g':q} for q in P[1:]);_dead|={id(_K8[i]) for i in ids[1:]};_n88['blocks']+=len(ids);_n88['lawns']+=len(P)
AR[:]=[a for a in AR if id(a) not in _dead]
# ---- ends of the paved paths
_SK={'garden','park','green','farm','lawn','grass_p','pkisle','meadow','jgarden','moss','mossbed','flower','fern','herb','glade','pasture','graze','reedbed','water','tact','vegbed','veg','longgrass','hayfield'}
_KP=[a for a in AR if a['k']=='pkwalk'];_kt=_T48([a['g'] for a in _KP]);_OW=[a['g'] for a in AR if a['k'] not in _SK and a['k']!='pkwalk' and a['g'].area<60000]+_MW+[g for g in S['f'] if hasattr(g,'area')]+[r['l'].buffer(r['w']/2) for r in RD];_ot=_T48(_OW)
_BG=[b['g'] for b in BL];_bt8=_T48(_BG);_goal=_T48([Point(p[1:3]) for p in PT if p[0] in('bench','sandpit','swing','well','statue','table','tableset','fountain','slide','umbrella','roundbed','stele','climb','seesaw','cafeset','board','mapboard','menhir','torii','toro')])
_NO=[a['g'] for a in AR if a['k'] in('garden','court','jgarden','water','veg','court_d','sandlot','yard','farm','paddy','paddyw','paddyg','moat')];_nt8=_T48(_NO)
_link=[];_disc=[];_drop=set();_wt8=_T48([Point(p[1:3]) for p in PT if p[0] in('tree','round','palm','sakura','redmaple','pine','ginkgo','cloudtree','birch','jpine','bush','orange_t','maple','olive','banana','shrub','lamp','flowerbed')])
for i,a in enumerate(_KP):
    g=a['g'];r=g.minimum_rotated_rectangle
    if g.area<4 or r.geom_type!='Polygon': continue
    c=list(r.exterior.coords);e=sorted([(math.dist(c[j],c[j+1]),j) for j in range(4)]);L_=e[2][0];w=min(3.4,max(1.6,e[0][0]))
    if L_<2.2*e[0][0]: 
        continue
    m=[((c[j][0]+c[j+1][0])/2,(c[j][1]+c[j+1][1])/2) for _,j in e[:2]];fr=0
    for p,q in((m[0],m[1]),(m[1],m[0])):
        if g.distance(Point(p))>1.2: continue
        d=math.dist(p,q);ux,uy=(p[0]-q[0])/d,(p[1]-q[1])/d;z=Point(p[0]+ux*.9,p[1]+uy*.9)
        if any(int(j)!=i for j in _kt.query(z.buffer(.8),predicate='intersects')) or len(_ot.query(z.buffer(.8),predicate='intersects')) or len(_bt8.query(z,predicate='dwithin',distance=2)) or len(_goal.query(z,predicate='dwithin',distance=2.6)): continue
        fr+=1;P=Point(p[0]-ux*.4,p[1]-uy*.4);best=None
        for t,gs in((_kt,None),(_ot,_OW)):
            for j in t.query(P,predicate='dwithin',distance=26):
                j=int(j)
                if gs is None and j==i: continue
                y=_np88(P,(_KP[j]['g'] if gs is None else gs[j]))[1];D=P.distance(y)
                if D<.5: continue
                co=((y.x-P.x)*ux+(y.y-P.y)*uy)/D
                if co<-.1: continue
                sc=D*(1.6-.6*co)
                if best and sc>=best[0]: continue
                l=LineString([P,(y.x+(y.x-P.x)/D*.7,y.y+(y.y-P.y)/D*.7)]);b=l.buffer(w/2,cap_style=2);bb=b.buffer(.35)
                if len(_bt8.query(bb,predicate='intersects')) or len(_nt8.query(LineString([P,y]).buffer(w/2-.1,cap_style=2),predicate='intersects')): continue
                best=(sc,b,D)
        if best: _link.append((i,unary_union([best[1],P.buffer(w/2)]),w));_n88['joined to the next path']+=1
        else:
            k=Point(p[0]+ux*1.2,p[1]+uy*1.2);dk=k.buffer(2.5)
            if L_<9 : _drop.add(id(a));_n88['stub taken out']+=1
            elif len(_bt8.query(dk,predicate='intersects')) or len(_nt8.query(dk,predicate='intersects')): _n88['ends at a hedge or water']+=1
            else: _disc.append((i,dk));PT.append(('bench',round(k.x+ux*1.6,2),round(k.y+uy*1.6,2),round(math.atan2(uy,ux)+math.pi/2,3),1));_n88['ends at a seat']+=1
_ad=_co88.defaultdict(list)
for i,g,_ in _link: _ad[i].append(g)
for i,g in _disc: _ad[i].append(g)
_new=unary_union([g for v in _ad.values() for g in v]) if _ad else Point(0,0)
for i,v in _ad.items():
    g=unary_union([_KP[i]['g'].buffer(0)]+v);_KP[i]['g']=max(getattr(g,'geoms',[g]),key=lambda q:q.area)
AR[:]=[a for a in AR if id(a) not in _drop]
_tk={'tree','round','palm','sakura','redmaple','pine','ginkgo','cloudtree','birch','jpine','bush','orange_t','maple','olive','banana','shrub','flowerbed','blooms','stone','rock','rocks'}
_sh=_new.buffer(.5);_c=len(PT);_shp=__import__('shapely').prepared.prep(_sh);PT[:]=[p for p in PT if p[0] not in _tk or not _shp.contains(Point(p[1:3]))];_n88['plants moved out']+=_c-len(PT)
for l in LN:                                                 # the bridge over the pond in the maple garden
    if l['k']=='bridge' and l['l'].distance(Point(24794,6847))<3:
        c=list(l['l'].coords);x=LineString(c);d=x.length;ux,uy=(c[-1][0]-c[0][0])/d,(c[-1][1]-c[0][1])/d;l['l']=LineString([(c[0][0]-ux*6,c[0][1]-uy*6),(c[-1][0]+ux*5,c[-1][1]+uy*5)]);_n88['bridge']+=1
print('parks',dict(_n88))
# paths that touch become one surface with round corners: no lines across the joints, no steps
_KP=[a for a in AR if a['k']=='pkwalk'];_kt=_T48([a['g'] for a in _KP]);_par=list(range(len(_KP)))
for i,a in enumerate(_KP):
    for j in _kt.query(a['g'],predicate='dwithin',distance=.25):
        if int(j)>i and a.get('pri')==_KP[int(j)].get('pri'): _par[_f8(i)]=_f8(int(j))
_grp=_co88.defaultdict(list)
for i in range(len(_KP)): _grp[_f8(i)].append(i)
_dead=set();_m8=0
for ids in _grp.values():
    ids.sort(key=lambda i:-_KP[i]['g'].area);g=unary_union([_KP[i]['g'].buffer(.13) for i in ids]).buffer(.8).buffer(-1.43).buffer(.5)
    P=[Polygon(q.exterior,[h for h in q.interiors if Polygon(h).area>2]) for q in getattr(g,'geoms',[g]) if q.area>1.5]
    if not P or sum(q.area for q in P)<.8*unary_union([_KP[i]['g'] for i in ids]).area: continue
    b=_KP[ids[0]];b['g']=P[0].simplify(.03);AR.extend({**b,'g':q.simplify(.03)} for q in P[1:]);_dead|={id(_KP[i]) for i in ids[1:]};_m8+=len(ids)>1
AR[:]=[a for a in AR if id(a) not in _dead];print('paths in one piece',_m8,len(_KP),'->',sum(a['k']=='pkwalk' for a in AR))
