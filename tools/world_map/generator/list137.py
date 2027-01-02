# 雪山村庄: two roads ran side by side into 炉火街 and split again. One of them goes: 滑雪坡路 keeps its own way to the station, the loop its own way to 炉火街
import math
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union,substring,linemerge
_r=RD[2113];_s=RD[3186];assert _s['n']=='滑雪坡路' and abs(_r['l'].length-547)<3
_end=Point(_s['l'].coords[-1]);_s1=_r['l'].project(_end);_old=_r['l'];_A=substring(_old,0,_s1);_r['l']=substring(_old,_s1,_old.length)
_oa=[o for o in _r.get('oa') or [] if o.distance(_r['l'])<1 and o.intersection(_A.buffer(1)).length<.5*o.length];print('banks',len(_r['oa']),len(_oa));_r['oa']=_oa
if 'ov' in _r: _r['ov']=[o for o in _r['ov'] if o.distance(_r['l'])<1]
_kr=[r for r in RD if not r.get('gone') and r['c'] in('main','street','rural','lane') and r['l'].distance(_A)<14];print('kept',[(r['c'],r['n'],r['w']) for r in _kr])
_near=_A.buffer(16);_KM=unary_union([r['l'].buffer(r['w']/2,cap_style=2 if r is _r else 1) for r in _kr]+[Polygon([(11330.5,3386.4),(11335.8,3383.5),(11337,3390),(11331,3391)])]);_KM=unary_union([_KM.buffer(4.5).buffer(-4.5),_KM.intersection(_end.buffer(30)).buffer(13).buffer(-13)]);_KM=unary_union([Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>60]) for p in getattr(_KM,'geoms',[_KM])])
_far=Point(0,0).buffer(.1)
from shapely.geometry import box as _bx9
_G=_A.buffer(_r['w']/2+2.9,cap_style=2).union(Point(_A.coords[0]).buffer(1)).union(_bx9(11378,3349,11412,3370).difference(_s['l'].buffer(3.2)).difference(max([_s['l'].buffer(sd*30,single_sided=True,cap_style=2) for sd in(-1,1)],key=lambda g:g.distance(Point(11395,3385)))))
_hf=next(r for r in _kr if r['n']=='炉火街');_ml=_A.intersection(_hf['l'].buffer(30));_mg=unary_union([v.buffer(13) for v in getattr(_ml,'geoms',[_ml])]);_v=substring(_hf['l'],max(0,_hf['l'].project(Point(11440,3425))-90),_hf['l'].project(Point(11440,3425))+90)
_e2=[_v.buffer(sd*40,single_sided=True,cap_style=2) for sd in(-1,1)];_west=max(_e2,key=lambda g:g.distance(Point(11500,3425)));_G=_G.union(_mg.intersection(_west)).union(_mg.intersection(_v.buffer(4.5))).difference(unary_union([r['l'].buffer(r['w']/2+.1) for r in RD if r.get('n')=='羊栏路']))
_box=_G.bounds
_M0=unary_union([g.intersection(_G.buffer(12)) for m in S['m'] for g in S['m'][m] if g.intersects(_G)]);_Mn=_M0.intersection(_KM)
for _h in(_KM.intersection(_end.buffer(14)).difference(_M0),):                      # the inside of the bend becomes road
    _j=min(((m,i) for m in S['m'] for i in range(len(S['m'][m]))),key=lambda q:S['m'][q[0]][q[1]].distance(_end));S['m'][_j[0]][_j[1]]=S['m'][_j[0]][_j[1]].union(_h.difference(unary_union([g for g in S['w'] if g.distance(_end)<20])).buffer(.05))
_BL=unary_union([b['g'].buffer(.05) for b in BL if b['g'].distance(_A)<20]);_YD=unary_union([a['g'] for a in AR if a['k'] in('court','yard','snowlot','site','parking','plaza','platform') and a['g'].distance(_A)<20])
_out=_G.difference(_KM)
for m in S['m']: S['m'][m][:]=[p for g in S['m'][m] for p in (getattr(g.difference(_out),'geoms',[g.difference(_out)]) if g.intersects(_out) else [g]) if p.geom_type=='Polygon' and p.area>.3]
_wz=_out.intersection(_KM.buffer(2.2,join_style=1)).difference(_BL).difference(_YD).difference(_bx9(11300,3350,11357,3420));_w0=[(i,g) for i,g in enumerate(S['w']) if g.intersects(_G.buffer(.2))]
_w=unary_union([_wz.buffer(.05)]+[g.difference(_out) for _,g in _w0]);_w=_w.buffer(-.35).buffer(.35).buffer(.05).buffer(-.05);_hit={i for i,_ in _w0}
S['w'][:]=[g for i,g in enumerate(S['w']) if i not in _hit]+[Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>1.2]) for p in getattr(_w,'geoms',[_w]) if p.area>1.5]
_all=unary_union([g.intersection(_G.buffer(14)) for m in S['m'] for g in S['m'][m] if g.intersects(_G.buffer(10))]).buffer(.03).buffer(-.03)
_z=_G.buffer(.6)
for k in('ed','bo'):
    o=[]
    for l in S[k]:
        if l.intersects(_z): l=l.difference(_z)
        o+=[v for v in getattr(l,'geoms',[l]) if v.length>.6]
    S[k][:]=o
_e=_all.boundary.intersection(_z);_e=linemerge(_e) if _e.geom_type=='MultiLineString' else _e;S['ed']+=[v for v in getattr(_e,'geoms',[_e]) if v.geom_type=='LineString' and v.length>.5];print('kerbs',len(getattr(_e,'geoms',[_e])))
_kl=unary_union([r['l'].buffer(.9) for r in _kr]);_mz=_G.difference(_kl);o=[]
for t,l in S['mk']:
    if l.intersects(_mz): l=l.difference(_mz)
    o+=[(t,v) for v in getattr(l,'geoms',[l]) if v.length>1.5]
S['mk'][:]=o
for r in _kr:                                           # centre lines run on where the mouth was
    if r['c']=='lane': continue
    x=r['l'].intersection(_G.buffer(9));t='m' if r['c']=='main' else 'r';h=unary_union([l.buffer(1.2) for _,l in S['mk'] if l.distance(_G)<12]);x=x.difference(h).difference(unary_union([q['l'].buffer(q['w']/2+3) for q in _kr if q is not r]))
    for v in getattr(x,'geoms',[x]):
        if v.length>3: S['mk'].append((t,v));print('centre line',r['n'],round(v.length))
_gone=_out.difference(_w).buffer(.3);n=len(PT);PT[:]=[p for p in PT if not (p[0] in('gaslamp','grate','bench','bin','tactile','sp_50','sp_30','busbox') and (_out.buffer(.6)).contains(Point(p[1:3])))];print('things off',n-len(PT))
_ln=[(l['k'],round(l['l'].length)) for l in LN if l['l'].intersects(_G)];print('lines there',_ln)
for l in LN:                                            # what is left of a ditch beside the road that went
    if l['k']=='swale' and l['l'].intersects(_G) and l['l'].intersection(_G).length<=.5*l['l'].length:
        q=l['l'].difference(_G.buffer(1));l['l']=max(getattr(q,'geoms',[q]),key=lambda v:v.length);print('ditch cut',round(l['l'].length))
LN[:]=[l for l in LN if not(l['k'] in('swale','guard','rail','verge','ditch','drain','lowwall','parapet','snowwall') and l['l'].intersection(_G).length>.5*l['l'].length)]
for a in AR:
    if a['k'] in('walk','tact','verge','grass') and a['g'].intersects(_out): a['g']=a['g'].difference(_out)
print('areas there',[(a['k'],round(a['g'].area)) for a in AR if a['g'].intersects(_out) and a['g'].area<9e4])
# lamps along the new edge, trees on the freed snow
import random;_q=random.Random(137);_g9=_out.difference(_KM.buffer(5.5)).buffer(2);_h=[p for p in PT if p[0]=='pine' and Point(p[1:3]).distance(_A)<70];_no=unary_union([r['l'].buffer(4) for r in W['rails'] if r['l'].distance(_A)<30]+[Point(p[1:3]).buffer(3.4) for p in _h]+[b['g'].buffer(3) for b in BL if b['g'].distance(_A)<30]);n=0
for _ in range(400):
    b=_g9.bounds;x,y=_q.uniform(b[0],b[2]),_q.uniform(b[1],b[3]);P=Point(x,y)
    if n>=11 or not _g9.contains(P) or _no.contains(P): continue
    m=_q.choice(_h);PT.append(('pine',round(x,2),round(y,2),round(_q.uniform(0,6.28),2),round(m[4]*_q.uniform(.85,1.12),2),*m[5:]));_no=_no.union(P.buffer(4.6 if _q.random()<.6 else 9));n+=1
print('pines',n)

_c=_s['l'].interpolate(_s['l'].project(Point(11361.5,3369.5)));_u=_s['l'].project(_c);a,b=_s['l'].interpolate(_u-2),_s['l'].interpolate(_u+2);t=math.atan2(b.y-a.y,b.x-a.x);nn=(-math.sin(t),math.cos(t))
PT.append(('zeb6',_c.x,_c.y,t+math.pi/2,_s['w']/6))
for k in(-1,1): PT.append(('tactile',_c.x+nn[0]*k*(_s['w']/2+.85),_c.y+nn[1]*k*(_s['w']/2+.85),t,.5))
_zq=Point(_c).buffer(4);_o=[]
for q,l in S['mk']:
    if l.intersects(_zq) and l.distance(_c)<1.5: l=l.difference(_zq)
    _o+=[(q,v) for v in getattr(l,'geoms',[l]) if v.length>1.5]
S['mk'][:]=_o
_h=_bx9(11296,3380,11307,3398);S['w'][:]=[p for g in S['w'] for p in (getattr(g.difference(_h),'geoms',[g.difference(_h)]) if g.intersects(_h) else [g]) if p.area>.4]
_g=[(m,i) for m in S['m'] for i,g in enumerate(S['m'][m]) if g.intersects(_h)]
for m,i in _g:
    q=S['m'][m][i].intersection(_h.buffer(16));q=q.buffer(-1.3).buffer(1.3);q=q.buffer(7).buffer(-7).intersection(_h);S['m'][m][i]=S['m'][m][i].difference(_h).union(q.buffer(.02))
for m in S['m']: S['m'][m][:]=[p for g in S['m'][m] for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>.3]
for k in('ed','bo'):
    S[k][:]=[v for l in S[k] for v in (getattr(l.difference(_h),'geoms',[l.difference(_h)]) if l.intersects(_h) else [l]) if v.length>.5]
_e=unary_union([S['m'][m][i].intersection(_h.buffer(3)) for m in S['m'] for i in range(len(S['m'][m])) if S['m'][m][i].intersects(_h)]).boundary.intersection(_h.buffer(-.01));S['ed']+=[v for v in getattr(linemerge(_e) if _e.geom_type=='MultiLineString' else _e,'geoms',[_e]) if v.geom_type=='LineString' and v.length>.5]
