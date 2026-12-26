# lonely houses whose car stood nowhere or a long walk away get a place of their own beside the house
import math,shapely
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
pp_=lambda g,m=.3:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>m]
DROP={'oak','olive','round','pine','jpine','birch','redmaple','sakura','palm','bush','shrub','tuft','stone','rock','blooms','lamp','bench','bin','table','umbrella','barrel','flowerbed','pot','round2','grass','clothes','laundry','boat','trough','barrow','cart'}
import json
HP=json.load(open('/tmp/bt/homepark_181.json'))['每户'];CL=[dict(x=h['x'],y=h['y'],n=str((round(h['x']),round(h['y'])))) for h in HP if h['停在'].startswith(('没有画出','车停在村口')) or h['走']>420];KP={tuple(k) for k in json.load(open('/tmp/bt/keep181.json'))};CL=[c for c in CL if (c['x'],c['y']) in KP];print('homes',len(CL));MADE=[];NOR=[];CK=('car_b','car_w','car_r','car_g','car_y')
for c in CL:
    q=Point(c['x'],c['y']);b=min(BL,key=lambda u:u['g'].distance(q));B=b['g'];zone=B.buffer(62)
    bl=unary_union([u['g'] for u in BL if u['g'].distance(B)<60]);car=unary_union([u for v in S['m'].values() for u in v if u.distance(B)<62]+[r['l'].buffer(r['w']/2) for r in RD if not r.get('gone') and r['c']=='track' and r['l'].distance(B)<62]).buffer(.02).intersection(zone)
    if car.is_empty: NOR.append(c['n']);continue
    ped=unary_union([r['l'].buffer(r['w']/2+1) for r in RD if not r.get('gone') and r['c'] in('ped','steps','path','trail','alley') and r['l'].distance(B)<62]+[Polygon()])
    wt=unary_union([a['g'] for a in AR if a['k'] in('water','paddy','paddyw','paddyg','pond','parking','asphalt','platform') and a['g'].distance(B)<60]+[a['g'].buffer(.4) for a in AR if a['k'][:2]=='dv' and a['g'].distance(B)<60]+[l['l'].buffer(1) for l in LN if l['k'] in('brook','canal','ditch') and l['l'].distance(B)<60]+[Polygon()])
    own=[a for a in AR if a['k'] in('yard','court','garden','jgarden','snowlot','cloud','green','lawn','sandlot','court_d','gravelc','terrace','moss','park') and a['g'].distance(B)<60 and a['g'].area<6000];mine=unary_union([a['g'] for a in own if a['g'].intersection(B).area>.3*B.area]+[B.buffer(5)]);others=unary_union([a['g'] for a in own if a['g'].intersection(B).area<=.3*B.area]+[Polygon()]).difference(mine)
    zs=[Point(t[1:3]) for t in PT if (t[0][:3]=='zeb' or t[0] in('tactile','xing','stopline','giveway')) and zone.contains(Point(t[1:3]))];st=[Point(t[1:3]) for t in PT if t[0][:3]=='bs_' and zone.contains(Point(t[1:3]))];tr=[Point(t[1:3]) for t in PT if t[0] in('oak','olive','round','pine','jpine','birch','redmaple','sakura','palm','treepit') and zone.contains(Point(t[1:3]))];hy=[Point(t[1:3]) for t in PT if t[0] in('hydrant','signal','car','van','lamp','gaslamp') and zone.contains(Point(t[1:3]))]
    bigt=[t for t in PT if zone.contains(Point(t[1:3])) and t[0] in('oak','olive','round','pine','jpine','birch','redmaple','sakura','palm','maple','bigsakura','maple_r') or t[0][:4] in('mapl','red_','bigs') and zone.contains(Point(t[1:3]))]
    wl=[l for l in LN if l['k'] in('whitewall','lowwall','fence','hedge','mudwall','stonewall','adobewall','hoard') and l['l'].distance(B)<60]
    ends=[Point(r['l'].coords[e]) for r in RD if not r.get('gone') and r['c'] in('lane','street','main','rural','avenue') and r['l'].distance(B)<62 for e in(0,-1)]
    best=None;ob=unary_union([bl.buffer(.7),wt]+[Point(t[1:3]).buffer(2.6) for t in PT if t[0][:3] in('awn','sta','par','sha','clo') and zone.contains(Point(t[1:3]))])
    for poly,re_,dm in [(u,9,11) for u in pp_(car,20)]+[(u,5,24) for u in pp_(car,20)]:
        if dm>11 and best: break
        for ring in [poly.exterior]+list(poly.interiors):
            for s in range(0,int(ring.length)):
                p=ring.interpolate(s)
                if p.distance(B)>40 or zone.exterior.distance(p)<1: continue
                a=ring.interpolate(max(0,s-1));d=ring.interpolate(min(ring.length,s+1));t=math.atan2(d.y-a.y,d.x-a.x)
                if any(z.distance(p)<5.6 for z in zs) or any(z.distance(p)<10 for z in st) or any(z.distance(p)<re_ for z in ends) : continue
                for sg in(-1,1):
                    for dg in(0,-12,12):
                        h=t+sg*math.pi/2+math.radians(dg);ux,uy=math.cos(h),math.sin(h)
                        if poly.contains(Point(p.x+ux*1.2,p.y+uy*1.2)): continue
                        for L in [7]+list(range(9,48,2)):
                            l=LineString([(p.x+ux*.4,p.y+uy*.4),(p.x+ux*L,p.y+uy*L)]);z=l.buffer(1.5,cap_style=2)
                            if z.intersects(ob) or z.intersection(car).area>1.6: break
                            e=Point(p.x+ux*(L-2.8),p.y+uy*(L-2.8));db=e.distance(B)
                            if db<1.9 or db>dm or not mine.buffer(4).contains(e): continue
                            v=L*.9+db*1.1+others.intersection(z).area*1.2+3*sum(z.distance(x)<2.4 for x in tr)+(0 if mine.contains(e) else 4)+8*sum(z.distance(x)<.5 for x in hy)+1.2*len([1 for w in wl if w['l'].intersects(z)])+ped.intersection(z).area*.8+abs(dg)*.15+6*any(w['l'].distance(e)<3 for w in wl)+4*any(Point(t_[1:3]).distance(e)<5.6 for t_ in bigt)
                            if best is None or v<best[0]: best=(v,p,ux,uy,L,z)
    if not best: NOR.append(c['n']);continue
    v,p,ux,uy,L,z=best;pd=min((a for a in AR if a['k'] in('dvs','dvc','dvb','dvp','dvf') and a['g'].area>9),key=lambda a:a['g'].distance(q))
    bay=LineString([(p.x+ux*(L-6),p.y+uy*(L-6)),(p.x+ux*L,p.y+uy*L)]).buffer(1.75,cap_style=2).buffer(-.4).buffer(.4);bay=bay.difference(bl.buffer(.3));nx,ny=-uy,ux
    fl=Polygon([(p.x+nx*2.6-ux*.1,p.y+ny*2.6-uy*.1),(p.x-nx*2.6-ux*.1,p.y-ny*2.6-uy*.1),(p.x-nx*1.5+ux*1.7,p.y-ny*1.5+uy*1.7),(p.x+nx*1.5+ux*1.7,p.y+ny*1.5+uy*1.7)])
    g=unary_union([z,bay,fl]).difference(unary_union([car]+[u for u in S['w']+S['f'] if u.distance(z)<3]))
    AR.extend(dict(k=pd['k'],g=u,a=math.atan2(uy,ux),pri=pd.get('pri',3.3)) for u in pp_(g))
    for w in wl:
        if w['l'].intersects(z.union(bay)):
            r=w['l'].difference(z.union(bay).buffer(.3));r=[u for u in getattr(r,'geoms',[r]) if u.length>.6];w['l']=r[0] if r else LineString([(1,1),(2,1)]);LN.extend(dict(w,l=u) for u in r[1:])
    Z=unary_union([z,bay]).buffer(.7);PT[:]=[t for t in PT if not((Z.contains(Point(t[1:3])) and t[0] in DROP))]
    cx_,cy_=p.x+ux*(L-3.1),p.y+uy*(L-3.1);cb_=LineString([(cx_-ux*2.2,cy_-uy*2.2),(cx_+ux*2.2,cy_+uy*2.2)]).buffer(1.6)
    if (int(q.x)*7+int(q.y))%4 and not any(cb_.contains(Point(t[1:3])) for t in PT if abs(t[1]-cx_)<5 and abs(t[2]-cy_)<5 and t[0] not in('tuft','grass','dropk','bay')): PT.append((CK[(int(q.x)+int(q.y))%5],p.x+ux*(L-3.1),p.y+uy*(L-3.1),math.atan2(uy,ux)+(math.pi if int(q.x)%2 else 0),1.0))
    MADE.append([c['x'],c['y'],round(p.x+ux*(L-3),1),round(p.y+uy*(L-3),1)])
json.dump(MADE,open('/tmp/bt/made181.json','w'));print('made',len(MADE),'none',len(NOR),NOR);print([m[2:] for m in MADE])
