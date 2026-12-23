# 长桥镇水站: on the slope above the town, beside the river that comes down from the snow; water runs through it and down to the town by itself (exec'd in joints.py)
_o=Point(21480,7520)
BL[:]=[b for b in BL if b['g'].centroid.distance(_o)>26];AR[:]=[a for a in AR if not(a['k']=='court' and a['g'].distance(_o)<2 and a['g'].area<1600)]
RD[:]=[r for r in RD if not(r['c']=='lane' and r['l'].length<60 and Point(r['l'].coords[-1]).distance(_o)<26)];LN[:]=[l for l in LN if not(l['k'] in('fence','wall') and l['l'].distance(_o)<30 and l['l'].length<200)]
_X,_Y=22142.,7316.;_f=lambda u,v:(_X+u,_Y+v);_P=lambda *c:Polygon([_f(*q) for q in c]);_bx=lambda u,v,w,d:_P((u-w/2,v-d/2),(u+w/2,v-d/2),(u+w/2,v+d/2),(u-w/2,v+d/2))
_plot=_P((-37,-17),(-22,-25),(30,-25),(37,-18),(37,13),(31,20),(-29,20),(-37,14));AR[:]=[a for a in AR if not(a['g'].centroid.within(_plot) and a['g'].area<600)];PT[:]=[p for p in PT if not _plot.buffer(2).contains(Point(p[1],p[2]))]
AR.append(dict(k='court',g=_plot,pri=1.5))
for u,w in((22.5,25),(-3,21)): AR.append(dict(k='lawn',g=_bx(u,-2.5,w,40),pri=1.55))      # three terraces, each lower than the one before
LN+=[dict(l=LineString([_f(9.2,-24.5),_f(9.2,19.5)]),k='stonewall',pr=1),dict(l=LineString([_f(-14.2,-24.5),_f(-14.2,19.5)]),k='stonewall',pr=1)]
for v in(-12,8): AR.append(dict(k='clar',g=Point(_f(23,v)).buffer(7.6,quad_segs=12),pri=3));PT.append(('clararm',*_f(23,v),.6+v*.1,.72))
for i in range(4): AR.append(dict(k='filterbed',g=_bx(-2.6,-18+i*10.4,17,8.4),pri=3,a=0.))
def _bld(u,v,w,d,rf,col,k,n=None,use=None,h=1): BL.append(dict(k=k,g=_bx(u,v,w,d),parts=[(*_f(u,v),w,d,0.,rf,col)],n=n,a=None,h=h,use=use))
_bld(-25,-13.5,15,14,'grassroof','#8fb56c','ware',None,'半埋在坡里的清水池，水从这里自己流下山，不用泵')
_bld(-25,5,12,8,'hip','#6f8f8a','ware','分水房','水在这里分成三条管：镇上、车站、过海的火车')
_bld(-31.5,14.5,6,4.6,'gable','#8a6a48','cabin',None,'守水的人住的小屋')
_gt=(-37,-3);LN+=[dict(l=LineString([_f(-37,-5.6),_f(-37,-17),_f(-22,-25),_f(30,-25),_f(37,-18),_f(37,13),_f(31,20),_f(-29,20),_f(-37,14),_f(-37,-.2)]).simplify(0),k='fence',pr=1)]
_rr=min((r for r in RD if r['c']=='rural' and r['l'].distance(Point(_X,_Y))<90),key=lambda r:r['l'].distance(Point(_f(*_gt))));_q=_rr['l'].interpolate(_rr['l'].project(Point(_f(-50,8))));RD.append(dict(c='lane',l=LineString([(_q.x,_q.y),_f(-46,-2.6),_f(-35.6,-3)]),w=4.6,n='',town=0,bus=False,trk=False))
_rv=min((u for g in C9['RIVS'] for u in poly(g)),key=lambda u:u.distance(Point(_X,_Y)));_in=_rv.exterior.interpolate(_rv.exterior.project(Point(_f(60,-30))));_ix,_iy=_in.x,_in.y;_t=math.atan2(_iy-_f(37,-14)[1],_ix-_f(37,-14)[0])
AR.append(dict(k='slab',g=Point(_ix-math.cos(_t)*4,_iy-math.sin(_t)*4).buffer(4.2,cap_style=3),pri=2.7));PT.append(('damgate',_ix-math.cos(_t)*.8,_iy-math.sin(_t)*.8,_t+math.pi/2,.45));LN.append(dict(l=LineString([(_ix-math.cos(_t)*7,_iy-math.sin(_t)*7),_f(37,-14),_f(31,-13)]),k='rill',pr=1))
for u,v,s in((-20,16,.7),(4,17,.6),(33,16,.6),(-34,-13,.55)): PT.append(('pine' if s<.65 else 'birch',*_f(u,v),0,s))
PT+= [('lamp',*_f(-34,-6),0,1),('lamp',*_f(-16.5,16),0,1),('bench',*_f(-31,10),0,1),('barrel',*_f(-27.5,12),0,1)]
for p in W['pois']:
    if p['n']=='长桥镇水站': p['x'],p['y'],p['d']=_X,_Y,'盖在镇子上面的山坡，河水从雪山下来，先沉淀，再走过四块沙床，最后自己流下山去，不用一台泵。过海的火车加的也是这里的水。'
W['intake']=(_ix,_iy);NT['waterworks moved up to the river']=1
