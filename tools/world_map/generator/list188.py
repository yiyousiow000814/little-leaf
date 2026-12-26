# signs and lamps stand on the pavement, not in the carriageway; nothing that belongs on land lies in water or on a roof
from shapely.ops import nearest_points
_m=[u for v in S['m'].values() for u in v];_mt=STRtree([u.buffer(-.4) for u in _m]);_f=S['w']+S['f'];_ft=STRtree(_f);_wt=STRtree([a['g'].buffer(-.4) for a in AR if a['k'] in('water','lake','pond')]);_bt=STRtree([b['g'].buffer(-.4) for b in BL if b['k'] not in('canopy','deck')]);_dk=STRtree([l['l'].buffer(3) for l in LN if l['k'] in('bridge',)] or [Point(1,1)])
_mv=[];_rm=[]
_k=[]
for t in PT:
    p=Point(t[1:3])
    if (t[0][:3]=='sp_' or t[0] in('noentry','oneway','lamp','stop','psign')) and len(_mt.query(p,predicate='intersects')):
        o=[_f[int(j)] for j in _ft.query(p.buffer(9),predicate='intersects')]
        if o:
            q=min((nearest_points(u.buffer(-.55),p)[0] for u in o if not u.buffer(-.55).is_empty),key=lambda v:v.distance(p),default=None)
            if q is not None and q.distance(p)<9: t=(t[0],round(q.x,2),round(q.y,2),*t[3:]);_mv.append((t[0],round(q.x),round(q.y)))
    elif t[0] in('tuft','fern','ladder','hay','barrel','crate','blooms','bush','shrub','laundry') and len(_wt.query(p,predicate='intersects')) and not len(_bt.query(p,predicate='intersects')): _rm.append((t[0],round(t[1]),round(t[2])));continue
    elif t[0]=='bollard' and len(_bt.query(p,predicate='intersects')): _rm.append((t[0],round(t[1]),round(t[2])));continue
    _k.append(t)
PT[:]=_k;print('moved',_mv,'gone',_rm)
PT[:]=[t for t in PT if not(t[0]=='car_g' and abs(t[1]-5862.6)<1.5 and abs(t[2]-5574.6)<1.5)]
# 织布街, the side gate of the school: the street edge runs straight, a paved landing before the gate
_z=Polygon([(24230,6679.5),(24238.72,6679.5),(24238.72,6692.2),(24230,6692.2)])
for k_ in S['m']: S['m'][k_]=[q for u in S['m'][k_] for q in ([u] if not u.intersects(_z) else [v for v in getattr(u.difference(_z),'geoms',[u.difference(_z)]) if v.geom_type=='Polygon' and v.area>.5])]
_p=unary_union([Polygon([(24236.68,6678.5),(24238.74,6678.5),(24238.74,6693),(24236.68,6693)]),Polygon([(24236.68,6682.8),(24236.68,6690.4),(24234.3,6690.4),(24234.3,6689),(24232.5,6686.2),(24232.5,6684.6),(24233.6,6683.4)])])
_h=[u for u in S['w'] if u.intersects(_p)];_old=[u for u in _h if u.intersects(_z)];_ids={id(u) for u in _old};S['w'][:]=[u for u in S['w'] if id(u) not in _ids];_g=unary_union([u.difference(_z) for u in _old]+[_p]).buffer(.03);S['w']+=[q for q in getattr(_g,'geoms',[_g])]
for a in AR:
    if a['k']=='walk' and a['g'].intersects(_z): a['g']=unary_union([a['g'].difference(_z),_p]).buffer(0) if a['g'].distance(Point(24237,6693))<.5 else a['g'].difference(_z)
for r in RD:
    if r['c']=='lane' and not r.get('n') and r['l'].length<8 and r['l'].distance(Point(24235,6685.2))<1: r['l']=LineString([(1,1),(2,1)]);r['gone']=1;r['br']=[]
import json;_all=[r for r in RD if not r.get('gone')];_rt=STRtree([r['l'] for r in _all]);_st=[]
for i,r in enumerate(_all):
    if r['c'] in('lane','street','ped') and r['l'].length<11:
        for e in(0,-1):
            p=Point(r['l'].coords[e])
            if not any(int(j)!=i and _all[int(j)]['l'].distance(p)<_all[int(j)]['w']/2+.5 for j in _rt.query(p.buffer(9),predicate='intersects')): _st.append([round(p.x),round(p.y),8]);break
print('stubs',len(_st),_st[:60]);json.dump(_st,open('/tmp/x/stub.json','w'))
# two gaps in small quays closed; the square of the snow village gets grey stone, a tall fir with a ring seat, a winter market and a snow figure
for a in AR:
    if a['k'] in('pier','quay') and a['g'].geom_type=='Polygon' and any(Polygon(h).area<14 for h in a['g'].interiors): a['g']=Polygon(a['g'].exterior,[h for h in a['g'].interiors if Polygon(h).area>=14])
_s=min((a for a in AR if a['k']=='plaza' and a['g'].distance(Point(11445,2979))<1),key=lambda a:-a['g'].area);print('square',[round(v) for v in _s['g'].bounds],round(_s['g'].area),[(t[0],round(t[1]),round(t[2])) for t in PT if _s['g'].contains(Point(t[1:3]))])
_s['k']='flagst'
_c=(11445,2975);PT[:]=[t for t in PT if not(t[0] in('bench','fire') and _s['g'].contains(Point(t[1:3])))]
PT+=[('pine',*_c,.3,2.1)]+[('bench',round(_c[0]+6*math.cos(v*math.pi/3+.3),2),round(_c[1]+6*math.sin(v*math.pi/3+.3),2),round(v*math.pi/3+.3+math.pi/2,2),1) for v in range(6)]
for i,(k_,x,y,r) in enumerate((('st_hot',11427,2968,1.57),('st_sweet',11427,2974.5,1.57),('st_cloth',11427,2981,1.57),('st_bread',11427,2987.5,1.57),('st_hot',11434,2968,-1.57),('st_junk',11434,2974.5,-1.57),('st_sweet',11434,2981,-1.57),('st_pickle',11434,2987.5,-1.57))): PT.append((k_,x,y,r,1))
PT+=[('fire',11455,2991,0,1),('bench',11455,2994.6,0,1),('bench',11451.6,2990,1.57,1),('bench',11458.6,2990,1.57,1),('fire',11456,2963,0,1),('bench',11452.6,2962.4,1.57,1),('bench',11459.4,2963.4,1.57,1),('snowheap',11426,2958,.4,1.2),('snowheap',11440,3000,-.3,1.1),('sled',11442.5,2998,.6,1),('sledge',11437,2957.5,.2,1),('tableset',11441,2990,0,1),('tableset',11446,2994.5,0,1),('lantern',11430.5,2962.5,0,1),('lantern',11430.5,2993,0,1)]
_s['k']='slab'
for k_ in('ed','mo','bo'): S[k_][:]=[q for u in S[k_] for q in ([u] if not u.intersects(_z) else [v for v in getattr(u.difference(_z),'geoms',[u.difference(_z)]) if v.geom_type=='LineString' and v.length>.6])]
S['ed']+=[LineString([(24238.72,6679.4),(24238.72,6692.3)])]
# 枫林大街: a scrap of grass with an old yellow strip beside the bus platform becomes road again
_q=Polygon([(24886.4,7112.7),(24895,7112.7),(24894.6,7115.35),(24886.4,7115.35)]);_q=_q.difference(unary_union([u for u in S['w'] if u.intersects(_q)]).buffer(.01));_k4=max(S['m'],key=lambda k:sum(u.intersection(_q.buffer(.4)).area for u in S['m'][k]));S['m'][_k4].append(max(getattr(_q,'geoms',[_q]),key=lambda u:u.area).buffer(.02));AR[:]=[a for a in AR if not(a['g'].area<6 and a['g'].distance(Point(24890,7113.4))<1)]
# 东环公路·货场路: the bay in front of the bus platform is road, not grass
_b=Point(9574,6955).buffer(45);_ku=[(k,i) for k in S['m'] for i,u in enumerate(S['m'][k]) if u.intersects(_b)];_U=unary_union([S['m'][k][i].buffer(.03) for k,i in _ku]+[u.buffer(.03) for u in S['w'] if u.intersects(_b)])
_hh=[Polygon(h) for g in getattr(_U,'geoms',[_U]) for h in g.interiors if Polygon(h).distance(Point(9574,6955))<2 and 10<Polygon(h).area<40];_kk=max(S['m'],key=lambda k:sum(u.intersection(_b).area for u in S['m'][k]));S['m'][_kk]+=[h.buffer(.06) for h in _hh];_e=unary_union(_hh).buffer(.3)
for k_ in('ed',): S[k_][:]=[q for u in S[k_] for q in ([u] if not u.intersects(_e) else [v for v in getattr(u.difference(_e),'geoms',[u.difference(_e)]) if v.geom_type=='LineString' and v.length>.6])]
S['ed']+=[v for h in _hh for u in S['w'] if u.distance(h)<.2 for v in getattr(h.exterior.intersection(u.buffer(.25)),'geoms',[h.exterior.intersection(u.buffer(.25))]) if v.geom_type=='LineString' and v.length>.6];print('bay',len(_hh),[round(h.area) for h in _hh])
# 缆车路 at 眠风环路: one pavement along the road instead of two with a wedge of asphalt between
_q=Polygon([(23342.95,6774.65),(23345.3,6775.62),(23350.6,6777.35),(23356.1,6779.22),(23360.85,6781.6),(23362.05,6781.3),(23363.6,6780),(23363.4,6776.5),(23356,6770),(23342.9,6771.5)])
S['w'][:]=[v for u in S['w'] for v in ([u] if not u.intersects(_q) else [p for p in getattr(u.difference(_q),'geoms',[u.difference(_q)]) if p.geom_type=='Polygon' and p.area>.5])]
for k in S['m']: S['m'][k]=[v for u in S['m'][k] for v in ([u] if not u.intersects(_q) else [p for p in getattr(u.difference(_q),'geoms',[u.difference(_q)]) if p.geom_type=='Polygon' and p.area>.5])]
for a in AR:
    if a['k']=='walk' and a['g'].intersects(_q): a['g']=a['g'].difference(_q)
_e=_q.buffer(.25)
for k_ in('ed','mo'): S[k_][:]=[v for u in S[k_] for v in ([u] if not u.intersects(_e) else [p for p in getattr(u.difference(_e),'geoms',[u.difference(_e)]) if p.geom_type=='LineString' and p.length>.6])]
PT[:]=[t for t in PT if not(t[0]=='grate' and _q.contains(Point(t[1:3])))]
