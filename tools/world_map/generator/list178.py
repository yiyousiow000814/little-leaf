# the hospital of the first town: car park with a lane and marked places, a way for ambulances, a garden court before the main door
import math
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely.affinity import affine_transform
O_=(9107.5,6701.3);H_=math.atan2(26.7,37.4);cu,su=math.cos(H_),math.sin(H_)
F=lambda u,v:(O_[0]+u*cu-v*su,O_[1]+u*su+v*cu)
G=lambda g:affine_transform(g,[cu,-su,su,cu,O_[0],O_[1]])
rb=lambda a,b,c,d,r=0:(box(a,b,c,d).buffer(-r).buffer(r,quad_segs=8) if r else box(a,b,c,d))
Y=next(a for a in AR if a['k']=='yard' and a['g'].contains(Point(9128,6740)));yg=Y['g'];zone=yg.buffer(.4);bh=unary_union([b['g'] for b in BL if b['g'].distance(yg)<1 and b['k'] in('hospital','canopy')])
KEEP={'dropk'};n0=len(PT)
PT[:]=[t for t in PT if not(zone.contains(Point(t[1:3])) and t[0] not in KEEP) and t[0]!='__'];AR[:]=[a for a in AR if not(a['k']=='stall_g' and yg.contains(a['g'].centroid))]
car=unary_union([u for v in S['m'].values() for u in v if u.distance(yg)<30]);foot=unary_union([u for u in S['w']+S['f'] if u.distance(yg)<30])
def ar(k,g,pri):
    for q in getattr(g,'geoms',[g]):
        if q.geom_type=='Polygon' and q.area>.4: AR.append(dict(k=k,g=q,pri=pri))
own=lambda g:G(g).intersection(yg.buffer(.2)).difference(bh)
# lawn over the whole plot, then the hard ground on top
Y['k']='park';Y['t']='医院的院子';Y['d']='前院给病人散步，后面停车。';PTN=[]
pt=lambda k,u,v,a=0,s=1:PTN.append((k,)+tuple(round(c,2) for c in F(u,v))+(H_+a,s))
# car park: in at the west, out at the east, one lane between two rows
lot=unary_union([rb(1.2,20.6,48.4,37.2,1.6),box(1.6,34,6.2,43.5),box(43.4,34,48,43.5)])
fl=[Polygon([(c-2.3-1.4,40.6),(c+2.3+1.4,40.6),(c+2.3,38.8),(c-2.3,38.8)]) for c in(3.9,45.7)]
lotg=G(unary_union([lot]+fl)).difference(car).difference(bh);ar('parking',lotg.intersection(yg.buffer(4)),1.7);S['w'][:]=S['w']
for j,u in enumerate([9.2+3*i for i in range(4)]+[24.6+3*i for i in range(4)]): 
    if j<8:
        pt('bay',u,23.4,math.pi)
        if j in(0,2,3,5,6): pt(('car_b','car_w','car_r','car_g','car_y')[j%5],u,23.3,math.pi/2 if j%2 else -math.pi/2)
for u in(38.4,43.2): pt('bayh',u,23.9,math.pi)
pt('car_w',43.2,23.8,math.pi/2)
for j,u in enumerate([10.4+3*i for i in range(4)]+[25.8+3*i for i in range(4)]):
    pt('bay',u,34.4,0)
    if j in(1,2,4,7): pt(('car_g','car_y','car_b','car_w')[j%4],u,34.5,math.pi/2 if j%3 else -math.pi/2)
for a,b,c,d in((3.6,20.8,7.4,25.6),(19.9,20.8,22.9,25.6),(33.4,20.8,35.6,25.6),(6.9,31.9,8.7,37.1),(21.1,31.9,24.1,37.1),(36.5,31.9,42.6,37.1)):
    ar('pkisle',G(rb(a,b,c,d,.7)),1.9);pt('round',(a+c)/2,(b+d)/2,0,.48)
pt('arrow',16,28.7,0);pt('arrow',33,28.7,0);pt('arrow',3.9,36.5,-math.pi/2);pt('arrow',45.7,36.5,math.pi/2);pt('sign_p',7.4,39.2)
# paved edge along the house, to the pavement of the street
walk=unary_union([box(-3.2,18,49,20.5),rb(48.6,18,50,20.5)]);ar('pkwalk',own(walk),2.3)
# ambulances: straight off the street, under the roof that is always lit, out again
amb=unary_union([rb(51.8,29.6,72.6,37.6,2.2),box(52.4,33,57,43.5),box(67.4,33,72,43.5)]+[Polygon([(c-3.7,40.6),(c+3.7,40.6),(c+2.3,38.8),(c-2.3,38.8)]) for c in(54.7,69.7)])
ar('asphalt',G(amb).difference(car).difference(bh.difference(unary_union([b['g'] for b in BL if b['k']=='canopy']))).intersection(yg.buffer(5)),1.7)
ar('pkisle',G(rb(58.4,38.4,66,40.1,.6)),1.9);pt('ambulance',57,33.4,0);pt('bush',60.4,39.2,0,.8);pt('bush',64,39.2,0,.8)
# front court: straight way from the street to the main door, round place with a tree, seats on both sides
rnd=Point(23,-9.4).buffer(5.6,quad_segs=16);ways=unary_union([box(21.4,-19.5,24.6,-1),rnd,box(-3.2,-2.9,49,-.0),LineString([(49,-1.5),(52,-6.6),(58,-9.5),(67,-9.5),(72.5,-5),(72.5,26),(70.6,29.4)]).buffer(1.05,cap_style=2,join_style=1,quad_segs=8),box(-3.2,-2.9,-1,20.5)]).buffer(1.2).buffer(-1.2)
ways=ways.difference(Point(23,-9.4).buffer(1.5));W_=own(ways).difference(car).union(G(box(21.4,-20.5,24.6,-15)).difference(car).difference(foot).intersection(yg.buffer(3)));ar('pkwalk',W_,2.3)
ar('pkisle',G(Point(23,-9.4).buffer(1.5)),2.4);pt('round',23,-9.4,0,.75)
for a in(0,math.pi): pt('bench',23+4.6*math.cos(a),-9.4+4.6*math.sin(a),math.pi/2)
for u,v,s in((3,-9,1.),(10,-12.5,.85),(33,-12.2,.9),(41,-8,1.05),(56,-14.5,.8),(63.5,-13.8,.95),(77,-12,.9),(76.8,3,1),(77,17,.85),(76.6,31,.95),(-2.6,30,.8),(-1.8,38,.6)): pt(('round','birch','round','redmaple')[int(u*7+v)%4] if s>.7 else 'round',u,v,0,s)
for u in(6,12,31,37,43): pt('flowerbed',u,-4.6)
for u,v in((61,-7.9),(74.2,8),(74.2,20)): pt('bench',u,v,0 if v<0 else math.pi/2)
for u,v in((20.2,-15),(25.8,-4.6),(66,-11.2),(74,0),(74,25),(22,38.6),(50,36),(-2,24)): pt('lamp',u,v)
pt('bikerack',30.5,-2,0,.8);pt('bin',26,-3.6);pt('planter',19.6,-1);pt('planter',26.8,-.8)
# the west street ends at a small yard for deliveries
del_=rb(-7.6,5.2,-1.4,16.4,1);ar('asphalt',G(del_).union(G(box(-9,7.2,-4,13.4))).difference(car).difference(bh).intersection(yg.buffer(2)),2.35);pt('van',-4.2,13.4,0) if 0 else None
PT.extend(PTN);print('hospital',n0,len(PT),'bays',sum(t[0] in('bay','bayh') for t in PTN))
# street signs of paint are left as they are; the patch of alley stone lying in the main street of 星川
q=Point(25690,10290).buffer(9);main=[r for r in RD if not r.get('gone') and r.get('n')=='站西街' and r['l'].distance(q)<3];z=unary_union([r['l'].buffer(r['w']/2-.05,cap_style=2) for r in main])
ms={m:[g for g in v if g.distance(Point(25690,10290))<12] for m,v in S['m'].items()};print({m:[round(g.area) for g in v] for m,v in ms.items() if v},[ (r.get('n'),r['w']) for r in main])
big=max(((m,max(g.intersection(z).area for g in v)) for m,v in ms.items() if v),key=lambda t:t[1])[0]
for m,v in ms.items():
    if m==big: continue
    for g in v:
        c=g.intersection(z).intersection(Point(25690,10290).buffer(14))
        if c.area>1:
            S['m'][m][:]=[u for u in S['m'][m] if u is not g]+[u for u in getattr(g.difference(c.buffer(.02)),'geoms',[g.difference(c.buffer(.02))]) if u.geom_type=='Polygon' and u.area>1]
            b=max((u for u in S['m'][big] if u.distance(c)<.6),key=lambda u:u.area);x=unary_union([b,c.buffer(.06)]).buffer(.04).buffer(-.04)
            S['m'][big][:]=[u for u in S['m'][big] if u is not b]+list(getattr(x,'geoms',[x]));print('patch',round(c.area,1),m,'->',big)
