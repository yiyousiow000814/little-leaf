# brooks without bumps; cars in long full rows thinned; two lone parking places and cars in odd spots taken away; an old mark in the grass
import shapely,math,json,numpy as np
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
wa_=[a for a in AR if a['k']=='water' and a.get('brook')];wt_=STRtree([a['g'] for a in wa_]);nb=[]
for l in LN:
    if l['k']!='brook' or l['l'].length<30: continue
    L=l['l'];qq=[wa_[int(i)] for i in wt_.query(L,predicate='intersects')]
    if not qq: continue
    a=max(qq,key=lambda a:a['g'].intersection(L).length);g=a['g'];n=int(L.length);W2=[];lf=np.full(n,np.nan);rt=np.full(n,np.nan);P0=[L.interpolate(i) for i in range(n)];sm=[L.interpolate(max(0,i-4)) for i in range(n)];sn=[L.interpolate(min(L.length,i+4)) for i in range(n)];nn=[]
    for i in range(n):
        dx,dy=sn[i].x-sm[i].x,sn[i].y-sm[i].y;h=math.hypot(dx,dy) or 1;nn.append((-dy/h,dx/h))
    for i in range(n):
        p=P0[i]
        if i%30==0: k_=[P0[j] for j in range(i,min(n,i+30))];gl=shapely.clip_by_rect(g,min(u.x for u in k_)-9,min(u.y for u in k_)-9,max(u.x for u in k_)+9,max(u.y for u in k_)+9)
        if not gl.contains(p): continue
        for arr,s in((lf,1),(rt,-1)):
            c=LineString([p,(p.x+nn[i][0]*s*7,p.y+nn[i][1]*s*7)]).intersection(gl);c=min(getattr(c,'geoms',[c]),key=lambda u:u.distance(p));arr[i]=c.length
    bad=[i for i in range(4,n-6) if all(np.isfinite(x[i-3:i+4]).all() and max(x[i-3:i+4])<5.5 for x in(lf,rt)) and max(abs(lf[i+2]-lf[i-1]),abs(rt[i+2]-rt[i-1]))>.42]
    if not bad: continue
    grp=[]
    for i in bad:
        if grp and i-grp[-1][1]<14: grp[-1][1]=i
        else: grp.append([i,i])
    for i0,i1 in grp:
        a0,a1=max(1,i0-14),min(n-2,i1+14)
        while a0<i0 and not(np.isfinite(lf[a0]) and np.isfinite(rt[a0])): a0+=1
        while a1>i1 and not(np.isfinite(lf[a1]) and np.isfinite(rt[a1])): a1-=1
        r=range(a0,a1+1);w=np.array([lf[i]+rt[i] for i in r]);m=np.array([(lf[i]-rt[i])/2 for i in r]);k=len(w)
        if not np.isfinite(w).all() or k<8: continue
        t=np.linspace(0,1,k);t=t*t*(3-2*t);w2=w[0]*(1-t)+w[-1]*t;m2=m[0]*(1-t)+m[-1]*t
        A_=[(P0[i].x+nn[i][0]*(m2[j]+w2[j]/2),P0[i].y+nn[i][1]*(m2[j]+w2[j]/2)) for j,i in enumerate(r)];B_=[(P0[i].x+nn[i][0]*(m2[j]-w2[j]/2),P0[i].y+nn[i][1]*(m2[j]-w2[j]/2)) for j,i in enumerate(r)]
        new=Polygon(A_+B_[::-1]).buffer(0);cut=Polygon([(P0[i].x+nn[i][0]*4.5,P0[i].y+nn[i][1]*4.5) for i in r]+[(P0[i].x-nn[i][0]*4.5,P0[i].y-nn[i][1]*4.5) for i in reversed(r)])
        if not cut.is_valid or new.geom_type!='Polygon' or any(Point(b['g'].representative_point()).distance(cut)<0 for b in[]): continue
        if any(BL[int(j)]['g'].intersects(new) for j in[]): continue
        G=unary_union([g.difference(cut),new.buffer(.03)]).buffer(.05).buffer(-.05)
        if G.geom_type=='MultiPolygon': G=max(G.geoms,key=lambda u:u.area) if max(u.area for u in G.geoms)>.985*G.area else None
        if G is None or abs(G.area-g.area)>60: continue
        g=G;nb.append((round(P0[(i0+i1)//2].x),round(P0[(i0+i1)//2].y)))
    a['g']=g
print('bumps',len(nb),nb[:60]);json.dump([[x,y,9] for x,y in nb],open('/tmp/x/z182.json','w'))
CK_=('car','car2','van','car_w','car_g','car_r','car_y','car_v','car_b','taxi')
ci=[t for t in PT if t[0] in CK_];ct=STRtree([Point(t[1:3]) for t in ci]);out=set();adj={}
for i,t in enumerate(ci):
    for j in ct.query(Point(t[1:3]).buffer(2.74)):
        j=int(j);u=ci[j]
        if j==i or math.hypot(ci[j][1]-t[1],ci[j][2]-t[2])>2.9: continue
        d=abs((t[3]-u[3]+math.pi/2)%math.pi-math.pi/2);la=abs(-math.sin(t[3])*(u[1]-t[1])+math.cos(t[3])*(u[2]-t[2]))
        if d<.25 and la>1.5: adj.setdefault(i,[]).append(j)
for i in sorted(adj,key=lambda i:(-len(adj[i]),ci[i][1])):
    if any(j not in out for j in adj[i]): out.add(i)
dead={id(ci[i]) for i in out}
# lone places
for x,y in((20844,12736),(25399.5,10761.5)):
    q=Point(x,y);aa=[a for a in AR if a['k'][:2]=='dv' and a['g'].distance(q)<2]
    for a in aa:
        z=a['g'].buffer(1.2);dead|={id(t) for t in PT if t[0] in CK_+('bay','dropk') and z.buffer(1.5).contains(Point(t[1:3]))};a['g']=Polygon([(1,1),(1.2,1),(1.2,1.2)])
    print('lone',len(aa))
dead|={id(t) for t in PT if t[0]=='car2' and Point(t[1:3]).distance(Point(10639.3,6777.7))<1}
PT[:]=[t for t in PT if id(t) not in dead];print('cars out',len(dead))
AR[:]=[a for a in AR if not(a['k']=='walk' and 300<a['g'].area<350 and a['g'].distance(Point(21608,12625))<4)]
# the forecourt of the oasis station belongs to people on foot: no cars before the doors, bollards where the street ends
PT[:]=[t for t in PT if not(14190<t[1]<14266 and 8163<t[2]<8177 and t[0] in CK_+('bayg',))]+[('bollard',14191.2,8163.6+i*1.7,0,1) for i in range(6)]
# drive of the clinic in 长滩: one clean shape from the street to the ambulance
q=Point(14160,10708);a=min((a for a in AR if a['k'][:2]=='dv' and a['g'].area>14 and a['g'].distance(q)<6),key=lambda a:a['g'].distance(q));cw=unary_union([u for v in S['m'].values() for u in v if u.distance(q)<30]);wk=unary_union([u for u in S['w']+S['f'] if u.distance(q)<30]+[Polygon()])
t=a['g'].buffer(-1.35,join_style=2).buffer(1.35,join_style=2);t=max(getattr(t,'geoms',[t]),key=lambda u:u.area);rr=t.minimum_rotated_rectangle;m=cw.intersection(rr.buffer(3.2)).buffer(0);h=unary_union([rr,m]).convex_hull if not m.is_empty else rr
wl_=unary_union([l['l'].buffer(.35) for l in LN if 'wall' in l['k'] and l['l'].distance(q)<20]+[Polygon()]);g=h.difference(unary_union([cw.buffer(-.02),wk,wl_])).buffer(-.3).buffer(.3);g=max(getattr(g,'geoms',[g]),key=lambda u:u.area);print('clinic',round(a['g'].area),round(g.area),round(m.area));a['g']=g
# the last notches in the banks
for i_ in (12,18,30,36,48,70,96,97,103,105):
    q=Point(nb[i_]);ds=q.buffer(13)
    for a in wa_:
        if a['g'].distance(q)>3: continue
        loc=a['g'].intersection(q.buffer(20));wd=2*loc.area/max(1,loc.length);r_=min(1.1,wd*.33)
        s_=loc.buffer(3).buffer(-3).buffer(-r_).buffer(r_).intersection(ds);G=unary_union([a['g'].difference(ds),s_]).buffer(.04).buffer(-.04)
        if G.geom_type=='MultiPolygon': G=max(G.geoms,key=lambda u:u.area) if max(u.area for u in G.geoms)>.97*G.area else None
        if G is not None: a['g']=G
for x,y in (nb[48],nb[70],nb[103],(nb[97][0]+6,nb[97][1]+11)):
    rq=4 if y==nb[97][1]+11 else 7.5
    q=Point(x,y);aa=[a for a in wa_ if a['g'].distance(q)<4];u=unary_union([a['g'] for a in aa]).intersection(q.buffer(rq));u=max(getattr(u,'geoms',[u]),key=lambda v:v.area)
    if aa: b=max(aa,key=lambda a:a['g'].intersection(q.buffer(7.5)).area);G=unary_union([b['g'],u.convex_hull]);b['g']=G if G.geom_type=='Polygon' else b['g'];print('taper',x,y,round(u.area),round(u.convex_hull.area))
