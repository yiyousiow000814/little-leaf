# the trams get depots that stand on their own lines: 灯河港 beside the station, 星川 at the north end of the avenue.  The old yard by the canal keeps only buses
import copy as _c84
def _s84(a,b,n=12):                                           # a smooth way between two points, each with its direction (x,y,ux,uy)
    d=math.dist(a[:2],b[:2])*.42;P=(a[:2],(a[0]+a[2]*d,a[1]+a[3]*d),(b[0]-b[2]*d,b[1]-b[3]*d),b[:2])
    return [tuple(sum(c*p[k] for c,p in zip(((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3),P)) for k in(0,1)) for t in [i/n for i in range(n+1)]]
def _depot84(name,lead,tracks,lot,shed,roof,cars,text,wy):
    T=[lead]+[LineString(t) for t in tracks];G=unary_union([t.buffer(2.2,cap_style=2) for t in T]);lot=lot.buffer(0)
    for a in AR[:]:                                           # what lies in the way of the tracks or under the yard gives way
        if a['k'] in('pkisle','court','garden','yard','green') and a['g'].intersects(G):
            g=a['g'].difference(G);AR.remove(a) if g.area<.5*a['g'].area else a.__setitem__('g',max(getattr(g,'geoms',[g]),key=lambda z:z.area))
    PT[:]=[p for p in PT if p[0] in('grate','zeb9','zeb6','dropk','tactile') or p[0][:3]=='bs_' or not(G.buffer(.7).contains(Point(p[1:3])) or lot.contains(Point(p[1:3])))]
    for l in LN[:]:
        if l['k'] in('fence','hedge','lowwall','whitewall') and l['l'].intersects(unary_union([G,lot])):
            g=l['l'].difference(unary_union([G,lot]));LN.remove(l)
            LN.extend({**l,'l':q} for q in getattr(g,'geoms',[g]) if q.length>1.5)
    hit=[b for b in BL if b['g'].intersects(unary_union([G,lot]))];print(name,'houses in the way',[(b['k'],[round(v) for v in b['g'].bounds]) for b in hit])
    AR.append({'k':'court','g':lot,'t':'电车场'});AR.append({'k':'gravelc','g':G.difference(unary_union([m for v in S['m'].values() for m in v if m.distance(G)<1]+[lot])).buffer(0),'pri':3.2})
    if AR[-1]['g'].is_empty: AR.pop()
    elif AR[-1]['g'].geom_type!='Polygon': q=AR.pop();AR.extend({**q,'g':z} for z in q['g'].geoms if z.area>2)
    for t in T: LN.append({'k':'tram1','l':t,'n':name})
    x0,y0,x1,y1=shed;b0=box(x0,y0,x1,y1)
    BL.append({'parts':[((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,0.,'gable',roof)],'k':'ware','n':name,'a':None,'h':1,'g':b0,'use':text,'public':1})
    e=LineString(lot.exterior.coords).difference(G.buffer(.6))
    for q in getattr(e,'geoms',[e]):
        if wy: q=q.difference(wy)
        for z in getattr(q,'geoms',[q]):
            if z.length>1.5: LN.append({'k':'fence','l':z})
    for x,y,r in cars: PT.append(('tramcar',x,y,r,1))
from shapely.geometry import box
for p in W['pois']:
    if p['n']=='灯河港电车库': p['n']='灯河港巴士库';p['d']='三辆巴士睡在这里，每个星期六一起擦玻璃。'
for b in BL:
    if b.get('n')=='灯河港电车库': b['n']='灯河港巴士库';b['use']='三辆巴士睡在这里，每个星期六一起擦玻璃。'
# 灯河港: off the line in front of the station, between the kiosk and the last house, to a yard on the meadow behind
_a=_s84((24421,13368.6,.99,-.14),(24442,13386,0,1),16)+[(24442,13396)]
_yd=[(24426,0),(24433.5,0),(24441,0),(24452,0)]
_depot84('灯河港电车库',LineString(_a),[_s84((24442,13396,0,1),(x,13411,0,1))+[(x,13430 if x<24445 else 13432)] for x,_ in _yd],box(24421,13399.2,24458,13437),(24421.8,13412,24445.4,13434),'#a9583f',[(24452,13421,math.pi/2),(24433.5,13407.5,math.pi/2+.0)],'电车夜里睡在这里，铃铛每个星期六上油。',box(24454,13398,24459,13401))
W['pois'].append({'i':'tram' if 0 else 'bus','n':'灯河港电车库','x':24433.6,'y':13423,'d':'电车夜里睡在这里，铃铛每个星期六上油。','lv':1})
PT.extend([('lamp',24456,13402.5,0,1),('crates',24455.5,13434.5,.1,1),('bench',24423,13401,0,1),('tools',24448,13434.6,0,1)] if 1 else [])
# 星川: the avenue line runs on over the crossing and turns into a yard behind the last houses
PT[:]=[p for p in PT if not(p[0] in('kbay','car','car2','car_w','car_r','car_g','car_y','car_v') and 25411<p[1]<25416 and 9764<p[2]<9780)]
_b=[(25407.85,9810),(25407.85,9782)]+_s84((25407.85,9782,0,-1),(25390,9750,-1,0),16)
_ty=(9721,9730,9739,9750,9760)
_depot84('星川电车库',LineString(_b),[_s84((25390,9750,-1,0),(25370,y,-1,0))+[(25334 if y<9745 else 25338,y)] for y in _ty],box(25328,9713,25397,9767),(25332,9715.5,25364,9744.5),'#6f7f8c',[(25350,9750,math.pi),(25347,9760,math.pi)],'两条电车线的车夜里回到这里，天亮前最后一辆才洗完。',box(25390,9764,25398,9768))
W['pois'].append({'i':'bus','n':'星川电车库','x':25348,'y':9730,'d':'两条电车线的车夜里回到这里，天亮前最后一辆才洗完。','lv':1})
PT.extend([('lamp',25393,9716,0,1),('lamp',25331,9765,0,1),('crates',25331,9748,.1,1),('bench',25394,9760,1.57,1),('tyres' if 0 else 'cablereel',25368,9716,0,1)])
