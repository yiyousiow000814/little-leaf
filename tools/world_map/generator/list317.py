# three town parks (user, 2026-12-27 22:23): 塔影公园 in 星川, 枫溪公园 in 枫林城, 旧船坞公园 in 灯河港; 64 houses of 星川 move to two new streets north of 西一番
import json,math,shapely
from collections import Counter
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
from shapely import affinity as _af
_n7=Counter();_D7=json.load(open('/tmp/h/parks317.json'));S=W['surf']
_pp7=lambda g,a=.05:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>a]
def _ll7(g,a=.3):
    g=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>.01]
    if len(g)>1: g=linemerge(g);g=list(getattr(g,'geoms',[g]))
    return [u for u in g if u.length>a]
_py=lambda G:Polygon(G[0],G[1:]).buffer(0)
_Z={k:unary_union([Polygon(r).buffer(0) for r in v]) for k,v in _D7['清空范围'].items()}
_xc=box(25108.4,10024.1,25305.9,10238).buffer(-5).buffer(5)
def _clear(P,keep=lambda n,x,y:False,roads=True,kb=None):
    """takes yards, lanes, kerbs, fences and small things out of P"""
    hit=lambda g:g.intersects(P);o=[]
    for a in AR:
        if a['k'] in('urban','green') or not hit(a['g']): o.append(a);continue
        o+=[{**a,'g':u} for u in _pp7(a['g'].difference(P),.6)];_n7['ground']+=1
    AR[:]=o
    for v in [S['w'],S['f'],*S['m'].values()]: v[:]=[u for g in v for u in([g] if not hit(g) else _pp7(g.difference(P),.05))]
    for k in('ed','pa','bo','mo','fl'): S[k][:]=[u for g in S[k] for u in([g] if not hit(g) else _ll7(g.difference(P)))]
    S['mk'][:]=[(t[0],u,*t[2:]) for t in S['mk'] for u in([t[1]] if not hit(t[1]) else _ll7(t[1].difference(P)))]
    S['jz'][:]=[t for t in S['jz'] if not P.contains(Point(t[0],t[1]))]
    LN[:]=[{**l,'l':u} for l in LN for u in([l['l']] if not hit(l['l']) else _ll7(l['l'].difference(P)))]
    if roads:
        o=[]
        for r in RD:
            if r.get('gone') or not hit(r['l']): o.append(r);continue
            for u in _ll7(r['l'].difference(P),6): o.append({**r,'l':u,**{k:[q for q in(r.get(k) or []) if hasattr(q,'distance') and q.distance(u)<1] for k in('br','tn','bt','ov','un') if k in r},**({'ks':[],'bay9':[]} if 'ks' in r and u.length<r['l'].length-1 else {})});_n7['road piece']+=1
        RD[:]=o
    PT[:]=[p for p in PT if not P.contains(Point(p[1],p[2])) or keep(p[0],p[1],p[2])]
    W['marks'][:]=[m for m in W['marks'] if 'x' not in m or not P.contains(Point(m['x'],m['y']))];W['labels'][:]=[l for l in W['labels'] if not P.contains(Point(l['x'],l['y']))]
# ---- 1. which houses move, with what is fixed to their walls and roofs
_BG7=[b['g'] for b in BL];_mv={}
for o in _D7['搬走']:
    q=o['旧位置'][0];i=min((i for i,b in enumerate(BL) if b['k']==o['kind'] and i not in _mv),key=lambda i:math.dist(BL[i]['parts'][0][:2],q[:2]));e=math.dist(BL[i]['parts'][0][:2],q[:2]);assert e<8,(o['id'],e);_mv[i]=o
_fx={};_mT=STRtree([_BG7[i] for i in _mv]);_mk=list(_mv);_FIX={'gdoor','bstep','roofsun','roofgear','watertank','acfl','ladder'}
for k,p in enumerate(PT):
    if p[0] in _FIX or p[0][:4]=='neon' or p[0][:3]=='sr_':
        j=_mT.query(Point(p[1],p[2]),'dwithin',distance=.9)
        if len(j): _fx[k]=_mk[int(min(j,key=lambda t:_BG7[_mk[int(t)]].distance(Point(p[1],p[2]))))]
_fxp=[(PT[k],i) for k,i in _fx.items()];PT[:]=[p for k,p in enumerate(PT) if k not in _fx]
_twr=unary_union([_BG7[i] for i,b in enumerate(BL) if _xc.contains(b['g'].centroid) and i not in _mv and b['k'] in('tower','kiosk')])
_park=_Z['星川公园'];_new=_Z['星川新街'];_feng=_Z['枫溪公园'];_deng=_Z['旧船坞公园']
_mch=unary_union([box(25201,10023,25215.2,10027),box(25201,10235,25215.2,10239),box(25107,10122.8,25112,10137.4),box(25302.5,10122.8,25307,10137.4)])
_pk0=unary_union([_py(o['g']) for o in _D7['地面'] if o['kind']=='park' and o['地区']=='星川'])
_ptw=[dict(m) for m in W['marks'] if m.get('t')=='ptw' and _park.contains(Point(m['x'],m['y']))]
_clear(_park,lambda n,x,y:n in('skytower','roofgear','roofsun') and _twr.buffer(6).contains(Point(x,y)) or (not _pk0.contains(Point(x,y)) and not _mch.contains(Point(x,y)) and (n in('dropk','lamp','tactile','yield','signal','bench','bins2','hydrant') or n[:3]=='zeb') and n!='dropk'))
_clear(_feng);_clear(_deng)
# ---- 2. the two new streets
_nl=[('北二番',[(25410,9694),(25449,9694),(25722,9694),(25722,9752),(25722,9798.4),(25697,9798.4)]),('北一番',[(25449,9694),(25449,9752),(25722,9752)])]
_old3=[g for g in S['m'][3] if g.distance(box(25405,9685,25730,9806))<1];_oth=unary_union([g for v in S['m'].values() for g in v if g.distance(box(25400,9680,25730,9810))<12]);_pwO=unary_union([g for g in S['w']+S['f'] if g.distance(box(25400,9680,25730,9810))<2])
_ax=unary_union([LineString(q).buffer(3,cap_style=2,join_style=2) for _,q in _nl]);_wd=box(25395,9640,25760,9812)
_full=unary_union([_ax,_oth.intersection(_wd)]).buffer(.03).buffer(3.4).buffer(-3.43);_asp=_full.difference(_oth.buffer(.001)).intersection(_ax.buffer(6));_asp=unary_union(_pp7(_asp,.6))
_pv=unary_union([_asp.buffer(2.9,join_style=1),box(25452,9755,25719,9759.4),box(25452,9744.6,25719,9749),box(25452,9697,25719,9701.4),box(25452,9686.6,25719,9691)])
_zone=unary_union([_pv,box(25452,9668,25719,9745),box(25452,9759,25719,9775)])
_gar=[b for b in BL if b['g'].intersects(_zone)];print('houses in the way of the new streets',[(b['k'],b.get('a'),[round(t) for t in b['g'].centroid.coords[0]]) for b in _gar if BL.index(b) not in _mv])
_clear(_zone.difference(_oth.buffer(3.2)),roads=False);S['w'][:]=[u for g in S['w'] for u in([g] if not g.intersects(_asp) else _pp7(g.difference(_asp)))];S['f'][:]=[u for g in S['f'] for u in([g] if not g.intersects(_asp) else _pp7(g.difference(_asp)))]
for k in('ed','fl','bo'): S[k][:]=[u for g in S[k] for u in([g] if not g.intersects(_asp.buffer(.3)) else _ll7(g.difference(_asp.buffer(.3)).difference(_ax.buffer(.2)),.6))]
PT[:]=[p for p in PT if not _asp.buffer(.3).contains(Point(p[1],p[2]))]
for a in AR:
    if a['k'] in('walk','garden','court') and a['g'].intersects(_asp): a['g']=max(_pp7(a['g'].difference(_asp)) or [a['g']],key=lambda g:g.area)
S['m'][3]+=_pp7(_asp.buffer(.03));_gp=unary_union([_pv,_pwO,_oth.intersection(_wd),*[g for g in _BG7 if g.distance(box(25695,9796,25725,9806))<3]]).buffer(1.8,join_style=2).buffer(-1.8,join_style=2).intersection(box(25690,9797,25727,9808));_pv=unary_union([_pv,_gp]);_pw=_pv.difference(_asp).difference(_oth).difference(_pwO.buffer(-.02));_pw=_pw.difference(unary_union([b['g'] for b in BL if b['g'].intersects(_pw) and BL.index(b) not in _mv]));S['w']+=_pp7(_pw,1)
_edl=_asp.boundary.difference(_oth.buffer(.15));S['ed']+=_ll7(_edl,1)
for n,q in _nl: RD.append(dict(c='street',n=n,l=LineString(q),w=6.,br=[],tn=[],bt=[],ov=[],oa=[],un=[],bus=False,trk=False,sw=2.9))
AR+= [dict(k='court',g=u,d='楼后面的院子，几栋楼合用。') for r in(box(25452,9668,25719,9686.6),box(25452,9701.4,25719,9744.6),box(25452,9759.4,25719,9775)) for u in _pp7(r)]
# ---- 3. the houses go there
_hn={'北一番':[1,2],'北二番':[1,2]};_ord=sorted(_mv,key=lambda i:_mv[i]['新位置'][0][0]);_sh=[]
for i in _ord:
    o=_mv[i];b=BL[i];a=b['parts'][0];c=o['新位置'][0];q=o['旧位置'][0];t=c[4]-q[4];C_,S_=math.cos(t),math.sin(t);T=lambda x,y:(c[0]+(x-q[0])*C_-(y-q[1])*S_,c[1]+(x-q[0])*S_+(y-q[1])*C_)
    if math.dist(a[:2],q[:2])>.05: T0=T;ox,oy=a[0]-q[0],a[1]-q[1];T=lambda x,y,T0=T0,ox=ox,oy=oy:T0(x-ox,y-oy)
    b['parts']=[(*T(*p[:2]),p[2],p[3],p[4]+t,*p[5:]) for p in b['parts']]
    if b.get('door'): d=b['door'];b['door']=(*T(*d[:2]),*d[2:])
    if b.get('dr'): b['dr']=(math.atan2(math.sin(b['dr'][0]+t),math.cos(b['dr'][0]+t)),*b['dr'][1:])
    b['g']=unary_union([_af.rotate(box(p[0]-p[2]/2,p[1]-p[3]/2,p[0]+p[2]/2,p[1]+p[3]/2),p[4],origin=(p[0],p[1]),use_radians=True) for p in b['parts']])
    for p,j in _fxp:
        if j==i: PT.append((p[0],*T(p[1],p[2]),p[3]+t,*p[4:]));_n7['fixed thing moved']+=1
    if o['地区'] if '地区' in o else c[0]>25400:
        if b.get('a') and b.get('door'):
            y=b['door'][1];st='北一番' if y>9723 else '北二番';sd=0 if y<(9752 if st=='北一番' else 9694) else 1;b['a']=(st,_hn[st][sd]);_hn[st][sd]+=2
    elif b.get('a'): b['a']=None if False else b['a']
    _n7['house moved']+=1
print('moved',[(round(b['door'][0]),round(b['door'][1]),b['a']) for b in(BL[i] for i in _ord) if b.get('door')][:4])
# ---- 4. ground, water, trees and houses of the parks
_wt=unary_union([_py(o['g']) for o in _D7['地面'] if o['kind']=='water'])
S['f']+=_pp7(_park.difference(_pk0),.3)
for g in(_park,): S['ed']+=[LineString(u.exterior.coords) for u in _pp7(g)]
_P7={'park':0,'water':2.1,'walk':2.2,'plaza':2.25,'pkwalk':2.2,'gravelc':2.15,'sandp':2.15,'court':2.2,'deck':3.2}
for o in _D7['地面']:
    if o['kind']=='urban' or (o['kind']=='court' and o['地区']=='星川'): continue
    g=_py(o['g'])
    for u in _pp7(g,.4):
        a=dict(k=o['kind'],g=u);
        if o.get('name'): a['n']=o['name']
        if o['kind']!='park': a['pri']=_P7[o['kind']]
        if o['kind']=='water' and o.get('name')=='塔影湖': a['shal']=1.2
        if o['kind']=='water' and not o.get('name'): a.pop('pri');a['brook']=1
        AR.append(a);_n7['park ground']+=1
for p in _D7['东西']: PT.append((p[0],p[1],p[2],p[3],p[4] if len(p)>4 else 1))
for o in _D7['新房子']:
    P=[(*p[:5],p[5],p[6]) for p in o['parts']];p=P[0];g=_af.rotate(box(p[0]-p[2]/2,p[1]-p[3]/2,p[0]+p[2]/2,p[1]+p[3]/2),p[4],origin=(p[0],p[1]),use_radians=True)
    wk=unary_union([_py(z['g']) for z in _D7['地面'] if z['kind'] in('pkwalk','plaza','deck','walk') and z['地区']==o['地区']]);es=[LineString([g.exterior.coords[k],g.exterior.coords[k+1]]) for k in range(4)];e=min(es,key=lambda e:e.centroid.distance(wk)-.02*e.length);m=e.centroid;f=math.atan2(m.y-p[1],m.x-p[0])
    BL.append(dict(parts=P,k=o['kind'],n=o['name'],a=None,h=1,door=(m.x,m.y),use=o['use'],dr=(f,2),town=None,g=g))
    q=Point(m.x+math.cos(f)*.3,m.y+math.sin(f)*.3);d=wk.distance(q)
    if d>.4:
        n=shapely.ops.nearest_points(q,wk)[1];u=LineString([(m.x,m.y),(n.x+(n.x-m.x)/max(d,1)*.5,n.y+(n.y-m.y)/max(d,1)*.5)]).buffer(.7,cap_style=2).difference(g);AR.append(dict(k='pkwalk',g=max(_pp7(u),key=lambda z:z.area),pri=2.2));_n7['path to a park house']+=1
for n,x,y,t in(('塔影公园',25218,10211,'塔的影子每天中午前后落进湖里。划船的人喜欢在影子里停桨。'),('枫溪公园',25030,6426,'山上的泉水一级一级落下来，过完公园就去东边的稻田。红叶落在哪一级，孩子们会打赌。'),('旧船坞公园',24062,12966,'从前修船的地方。涨潮时石阶少三级，退潮时又露出来，坐在上面的人要记得把鞋子拿高。')): W['pois'].append(dict(i='leaf',n=n,x=x,y=y,d=t,lv=2))
W['pois'].append(dict(i='boat',n='塔影湖',x=25211,y=10149,d='湖水是附近楼顶收来的雨水，不够的时候由星川净水厂补。',lv=2))
W['labels'][:]=[l for l in W['labels'] if l['t']!='停车塔 36 位' or not(25100<l['x']<25310)]
# the dock is one water with 灯河
_bs=unary_union([Polygon(r).buffer(0) for r in _D7['船坞水面']]);_cw=min((a for a in AR if a['k'] in('canalw','water') and not a.get('shal')),key=lambda a:a['g'].distance(_bs));print('dock joins',_cw['k'],round(_cw['g'].distance(_bs),2),round(_cw['g'].area))
_cw['g']=max(_pp7(unary_union([_cw['g'].buffer(.02),_bs.buffer(.02)]).buffer(-.02)),key=lambda g:g.area)
for a in AR:
    if a['k']=='park' and a.get('n')=='旧船坞公园': a['g']=a['g'].difference(_bs)
for a in AR:
    if a['k']=='park' and a.get('n') in('塔影公园','枫溪公园'): a['g']=a['g'].difference(_wt)
print('317',dict(_n7))
# ---- 5. the two town houses of 枫林城 stand by 枫川西岸, each with its yard
_us={b['a'][1] for b in BL if b.get('a') and b['a'][0]=='枫川西岸'};_tw=sorted((i for i in _mv if _mv[i]['kind']=='machiya'),key=lambda i:BL[i]['door'][1]);_nr=[n for n in range(1,400,2) if n not in _us and n>max((m for m in _us if m%2),default=0)][:2];print('枫川西岸 numbers in use',len(_us),'new',_nr,[[round(t,1) for t in BL[i]['g'].bounds] for i in _tw])
_near7=unary_union([g for g in S['w'] if g.distance(Point(24725,6118))<12]);_xw=max(g[0] for g in [(_near7.intersection(box(24700,6100,24730,6130)).bounds[2],)])
_ym=(BL[_tw[0]]['g'].bounds[3]+BL[_tw[1]]['g'].bounds[1])/2;_y0,_y1=BL[_tw[0]]['g'].bounds[1]-1.2,BL[_tw[1]]['g'].bounds[3]+1.2
_oy=unary_union([a['g'] for a in AR if a['k'] in('garden','court','court_d','jgarden') and a['g'].distance(Point(24735,6118))<25]+[_near7])
for i,n,(a_,b_) in zip(_tw,_nr,((_y0,_ym),(_ym,_y1))):
    b=BL[i];b['a']=('枫川西岸',n);x1=b['g'].bounds[2]+7;Y=max(_pp7(box(_xw,a_,x1,b_).difference(_oy.buffer(.3))),key=lambda g:g.area);AR.append(dict(k='garden',g=Y.difference(b['g']) if Y.difference(b['g']).geom_type=='Polygon' else max(_pp7(Y.difference(b['g'])),key=lambda g:g.area)))
    d=b['door'];u=box(_xw-.05,d[1]-.65,d[0],d[1]+.65);AR.append(dict(k='pkwalk',g=u,pri=2.3))
    LN+=[dict(k='hedge',l=v) for v in _ll7(LineString(Y.exterior.coords).difference(u.buffer(.05)).difference(b['g'].buffer(.1)),.6) if i==_tw[0] or v.intersection(LineString([(_xw,_ym),(x1,_ym)]).buffer(.05)).length<v.length*.9]
_yy=box(_xw,_y0,_xw+36,_y1);PT[:]=[p for p in PT if not(p[0] in('round','redmaple','birch','pine','bush') and _yy.contains(Point(p[1],p[2])))]
PT.append(('redmaple',BL[_tw[0]]['g'].bounds[2]+4.6,_ym-2.4,0,.8));PT.append(('bench',BL[_tw[1]]['g'].bounds[2]+3.5,_ym+3,0,1))

# ---- 6. levels: the dock belongs to the sea, 枫溪 is a brook with a still pond
AR.append(dict(k='water',g=_bs.buffer(-.05),n='旧船坞',shal=2.4,sealv=0,pri=2.1))
_l7=LineString(_D7['枫溪中心线']);LN.append(dict(k='brook',l=_l7,w=2.6))

# ---- 7. crossings, give-way line and the car tower at the new streets
for x,y in((25424,9694),(25585,9694),(25585,9752)):
    PT.append(('zeb6',x,y,math.pi/2,1));PT+=[('tactile',x,y-3.6,0,1),('tactile',x,y+3.6,0,1)]
    PT[:]=[p for p in PT if not(p[0] in('round','lamp','dropk') and abs(p[1]-x)<2.6 and abs(p[2]-y)<7)]
PT.append(('zeb6',25722,9785,0,1));PT+=[('tactile',25718.4,9785,math.pi/2,1),('tactile',25725.6,9785,math.pi/2,1)]
PT.append(('yield',25417.2,9695.5,3*math.pi/2,1))
for m in _ptw: m.update(x=25692.7,y=9685.1);W['marks'].append(m);W['labels'].append(dict(t='停车塔 %d 位'%m['cap'],x=25692.7,y=9684,c='bay'));PT.append(('dropk',25692.7,9691,-math.pi/2,1));_n7['car tower']+=1
_ds7=unary_union([box(25690.4,9685,25695,9691.1)]);AR.append(dict(k='dvs',g=_ds7,a=math.pi/2,pri=3.31))
# the car tower stands behind the pavement, its turntable too
for m in W['marks']:
    if m.get('t')=='ptw' and m['x']==25692.7: m['y']=9678.8
for l in W['labels']:
    if l['x']==25692.7 and l['y']==9684: l['y']=9677.7
from shapely import affinity as _af7
for b in BL:
    if b['k']=='pdeck' and abs(b['g'].centroid.x-25692.7)<.2 and abs(b['g'].centroid.y-9682.2)<.2:
        b['g']=_af7.translate(b['g'],0,-6.3);b['parts']=[(p[0],p[1]-6.3,*p[2:]) for p in b['parts']];b['door']=(b['door'][0],b['door'][1]-6.3,*b['door'][2:])
