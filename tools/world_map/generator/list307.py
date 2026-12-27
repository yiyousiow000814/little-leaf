# ten lone houses far from a road: their place is beside the road, where their path comes out
import json,math
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
import shapely
_N=[(14779.5,4907.5),(14655.5,4161.8),(15194.7,12527.4),(11322.6,7759.4),(5660.7,7177.8),(15187.3,11979.3)];_M=[]
_car_c={'lane','street','main','rural','hw','track'};_pth=[r for r in RD if r['c'] in('path','trail','alley','steps') and not r.get('gone')];_rds=[r for r in RD if r['c'] in _car_c and not r.get('gone')]
_mm=[u for v in S['m'].values() for u in v]
for i,(x,y) in enumerate(_N):
    q=Point(x,y);b=min(BL,key=lambda b:b['g'].distance(q));near=[r for r in _pth if r['l'].distance(b['g'])<9];wk=near[:]        # walk along joined paths to the road
    for _ in range(6): wk+=[r for r in _pth if all(r is not w for w in wk) and r['l'].distance(q)<420 and any(r['l'].distance(w['l'])<1.5 for w in wk)]
    js=[]
    for w in wk:
        for r in _rds:
            if r['l'].distance(w['l'])<r['w']/2+2.5 and r['l'].distance(q)<420: a=shapely.ops.nearest_points(r['l'],w['l'])[1];js.append((q.distance(a)+(60 if r['c']=='track' else 0),a.x,a.y,r))
    if js: d,jx,jy,r=min(js,key=lambda t:t[0]);J=Point(jx,jy)
    else: r=min((r for r in _rds if r['c']!='track'),key=lambda r:r['l'].distance(q));J=r['l'].interpolate(r['l'].project(q));d=J.distance(q)
    if i==0: J=Point(14696,4766)        # the path meets the road on a short viaduct: the place is where the road is level with the ground again
    Z=J.buffer(75);car=unary_union([u for u in _mm if u.distance(J)<70]+[k['l'].buffer(k['w']/2) for k in _rds if k['c']=='track' and k['l'].distance(J)<70]).intersection(Z)
    ob=unary_union([u['g'].buffer(1) for u in BL if u['g'].distance(J)<70]+[a['g'].buffer(.5) for a in AR if a['g'].distance(J)<70 and a['k'] in('water','pond','paddy','paddyw','paddyg','vine','field','orchard','parking','court','garden','yard')]+[k['l'].buffer(k['w']/2+.6) for k in _pth if k['l'].distance(J)<70]+[k['l'].buffer(3.4) for k in W['rails'] if k['l'].distance(J)<70]+[l['l'].buffer(1) for l in LN if l['k'] in('brook','ditch','canal','rail') and l['l'].distance(J)<70])
    st=[Point(t[1:3]) for t in PT if abs(t[1]-jx)<75 and abs(t[2]-jy)<75 and (t[0][:3] in('zeb','bs_','sta') or t[0] in('busbox','tactile','wtower'))];tr=[Point(t[1:3]) for t in PT if abs(t[1]-jx)<75 and abs(t[2]-jy)<75 and t[0] in('oak','olive','round','pine','jpine','birch','redmaple','sakura','palm','maple')]
    end=[Point(k['l'].coords[e]) for k in _rds if k['l'].distance(J)<80 for e in(0,-1)];best=None;L=11 if r['w']>9 else 8.4
    for poly in getattr(car,'geoms',[car]):
        if poly.geom_type!='Polygon': continue
        for ring in [poly.exterior]+list(poly.interiors):
            for s in range(0,int(ring.length)):
                p=ring.interpolate(s)
                if p.distance(J)>60 or p.distance(Z.exterior)<2 or any(z.distance(p)<14 for z in st) or any(z.distance(p)<13 for z in end): continue
                a=ring.interpolate(max(0,s-1));e=ring.interpolate(min(ring.length,s+1));A_=ring.interpolate(max(0,s-7));E_=ring.interpolate(min(ring.length,s+7))
                if A_.distance(E_)<13.9 or LineString([A_,E_]).distance(p)>.25: continue
                t=math.atan2(e.y-a.y,e.x-a.x)
                for sg in(-1,1):
                    h=t+sg*math.pi/2;ux,uy=math.cos(h),math.sin(h)
                    if poly.contains(Point(p.x+ux*1.2,p.y+uy*1.2)): continue
                    z=LineString([(p.x+ux*.4,p.y+uy*.4),(p.x+ux*L,p.y+uy*L)]).buffer(1.9,cap_style=2)
                    if z.intersects(ob) or z.intersection(car).area>1.5: continue
                    v=p.distance(J)+6*sum(z.distance(k)<1.8 for k in tr)+(0 if Point(p.x+ux*4,p.y+uy*4).distance(q)<p.distance(q)+1 else 30)
                    if best is None or v<best[0]: best=(v,p,ux,uy,z)
    if not best: print('none',x,y,round(d),r['c']);continue
    v,p,ux,uy,z=best;nx,ny=-uy,ux
    bay=LineString([(p.x+ux*(L-6),p.y+uy*(L-6)),(p.x+ux*L,p.y+uy*L)]).buffer(1.95,cap_style=2).buffer(-.4).buffer(.4)
    fl=Polygon([(p.x+nx*3.4-ux*.1,p.y+ny*3.4-uy*.1),(p.x-nx*3.4-ux*.1,p.y-ny*3.4-uy*.1),(p.x-nx*1.9+ux*2.4,p.y-ny*1.9+uy*2.4),(p.x+nx*1.9+ux*2.4,p.y+ny*1.9+uy*2.4)])
    g=unary_union([LineString([(p.x,p.y),(p.x+ux*(L-3),p.y+uy*(L-3))]).buffer(1.9,cap_style=2),bay,fl]).difference(unary_union([car]+[u for u in S['w']+S['f'] if u.distance(z)<3]));g=max(getattr(g,'geoms',[g]),key=lambda q_:q_.area)
    pd=min((a for a in AR if a['k'] in('dvs','dvc','dvb','dvp','dvf') and a['g'].area>9),key=lambda a:a['g'].distance(q));AR.append(dict(k=pd['k'],g=g,a=math.atan2(uy,ux),pri=pd.get('pri',3.3)))
    for l in list(LN):
        if l['k'] in('fence','hedge','lowwall','stonewall','guard','guardrail') and l['l'].intersects(g): e=[u for u in getattr(l['l'].difference(g.buffer(.3)),'geoms',[l['l'].difference(g.buffer(.3))]) if u.length>.6];l['l']=e[0] if e else LineString([(1,1),(1,1.01)]);LN.extend(dict(l,l=u) for u in e[1:])
    G=g.buffer(.9);PT[:]=[t for t in PT if not(abs(t[1]-p.x)<18 and abs(t[2]-p.y)<18 and G.contains(Point(t[1:3])) and t[0] not in('dropk','dropw','grate','lid'))]
    c=(p.x+ux*(L-3.1),p.y+uy*(L-3.1));PT.append((('car_b','car_w','car_r','car_g','car_y')[i%5],round(c[0],2),round(c[1],2),math.atan2(uy,ux)+(math.pi if i%2 else 0),1.0));_M.append([x,y,round(c[0],1),round(c[1],1)])
    print('bay',(round(x),round(y)),'at',(round(c[0]),round(c[1])),r['c'],'from path end',round(p.distance(J)),'walk about',round(q.distance(Point(c))*1.25),'paths',len(wk))
json.dump(_M,open('/tmp/bt/made307.json','w'))
# lowered kerbs before the new places, ditches open at the new drives
_al=json.load(open('/tmp/bt/made304.json'))+_M;_k=0;_sw=0
for x,y,cx,cy in _al:
    c=Point(cx,cy);dv=min((a for a in AR if a['k'][:2]=='dv'),key=lambda a:a['g'].distance(c));h=dv['a'];ray=LineString([(cx,cy),(cx-math.cos(h)*55,cy-math.sin(h)*55)]);cr=[u for u in _mm if u.intersects(ray)]
    if cr:
        d=min(u.distance(c) if u.intersection(ray).is_empty else c.distance(u.intersection(ray)) for u in cr);e=(cx-math.cos(h)*(d-1.45),cy-math.sin(h)*(d-1.45));pe=Point(cx-math.cos(h)*(d-.6),cy-math.sin(h)*(d-.6))
        if any(g.contains(pe) for g in S['w'] if g.distance(pe)<.1) and not any(t[0] in('dropk','dropw') and math.hypot(t[1]-e[0],t[2]-e[1])<1.5 for t in PT): PT.append(('dropk',round(e[0],2),round(e[1],2),round(h,3),1));_k+=1
    for l in list(LN):
        if l['k'] in('swale','ditch','gutter') and l['l'].intersects(dv['g']): u=l['l'].difference(dv['g'].buffer(.5));u=[q for q in getattr(u,'geoms',[u]) if q.length>.6];l['l']=u[0] if u else LineString([(1,1),(1,1.01)]);LN.extend(dict(l,l=q) for q in u[1:]);_sw+=1
print('kerbs',_k,'ditches opened',_sw)
