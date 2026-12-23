# 千层湾: a thousand small paddies that follow the hill down to the sea; 雪笠村: small paddies between the houses
_sm=rng_(1000);P=PL['千层湾'];_Hsm=ndi.gaussian_filter(H,1.8)
def terraces(cx,cy,pol,dz_px,cut_,seed):
    R=rng_(seed);ob=unary_union([b['g'].buffer(5) for b in blds if b['g'].distance(pol)<8]+[r['l'].buffer(r['w']/2+2.2) for r in roads if r['l'].distance(pol)<8 and r['c']!='ghost']+[r['l'].buffer(8) for r in rails if r['l'].distance(pol)<10]+[a['g'].buffer(2) for a in areas if a['k'] not in('urban','farm') and a['g'].distance(pol)<4]+[g for g in getattr(WATER,'geoms',[WATER]) if g.distance(pol)<5]+[g for g in RES if g.distance(pol)<3]);F=pol.difference(ob.buffer(.01)).intersection(LAND.buffer(-22)).buffer(-4).buffer(4);F=unary_union([u for u in _polys(F) if u.area>1500]);n=0
    x0,y0,x1,y1=[int(v) for v in pol.bounds];S=3;X,Y=np.meshgrid(np.arange(x0-15,x1+18,S),np.arange(y0-15,y1+18,S));h=ndi.gaussian_filter(ndi.map_coordinates(_Hsm,[Y/6-.5,X/6-.5],order=3),2.5);gy,gx=np.gradient(h,S)
    G_=pol.difference(unary_union([g for g in getattr(WATER,'geoms',[WATER]) if g.distance(pol)<5]+[r['l'].buffer(4) for r in rails if r['l'].distance(pol)<10])).intersection(LAND.buffer(-22))
    for u in _polys(G_): area('farm' if 1 else '',u.simplify(.6))
    z=float(h.min());FB=F.buffer(-1.6)
    while z<h.max():
        ring=np.abs(h-z)<1.5;gd=float(np.median(np.hypot(gx,gy)[ring])) if ring.any() else .1;dz=max(.5,gd*dz_px*R.uniform(.8,1.25));f=np.pad(np.minimum(h-z,z+dz-h),1,constant_values=-9);z+=dz
        for q in _ms.find_contours(f,0):
            if len(q)<9: continue
            g=Polygon([(x0-15+(c-1)*S,y0-15+(r-1)*S) for r,c in q]).buffer(0).buffer(-.55).intersection(FB)
            for u in _polys(g):
                if u.area<60: continue
                # cut across the slope every so often, each time a different length
                c=np.array(u.exterior.coords);a=math.atan2(*(c[np.argmax(c@[1,0])]-c[np.argmin(c@[1,0])])[::-1]) if np.ptp(c[:,0])>np.ptp(c[:,1]) else math.pi/2;D=np.array([math.cos(a),math.sin(a)]);t=c@D;s=t.min()+R.uniform(4,cut_[1]);cu=[]
                while s<t.max()-8:
                    m=D*s+np.array([-D[1],D[0]])*float(c.mean(0)@[-D[1],D[0]]);i=min(max(int((m[1]-y0+15)/S),0),h.shape[0]-1);j=min(max(int((m[0]-x0+15)/S),0),h.shape[1]-1);v=np.array([gx[i,j],gy[i,j]]);v=v/(np.hypot(*v)+1e-9) if np.hypot(*v)>1e-6 else np.array([-D[1],D[0]]);cu.append(LineString([tuple(m-v*90),tuple(m+v*90)]).buffer(.55));s+=R.uniform(*cut_)
                for w in _polys(u.difference(unary_union(cu)) if cu else u):
                    w=w.buffer(-.7).buffer(.7)
                    for w in _polys(w):
                        if w.area>38: area(R.choice(('paddyw','paddyw','paddy','paddy','paddyg') if seed!=3 else ('paddyg','paddyg','paddy','paddyg','paddyw')),w.simplify(.15),a=0,fd=1);n+=1
    return n
_r55=lambda b:affinity.translate(affinity.rotate(b,P.turn,origin=(0,0)),P.x,P.y);_pol=_r55(blob([(-460,-150),(-330,-250),(-150,-215),(-70,-120),(-30,-20),(-60,110),(-130,200),(-240,190),(-390,130),(-470,0)]));_pol=_pol.union(_r55(blob([(20,-230),(120,-250),(230,-270),(180,-200),(90,-120),(30,-130)])));print('terraces',terraces(P.x,P.y,_pol,7.5,(16,46),1))
poi('leaf','千层田',_pol.centroid.x,_pol.centroid.y,'从山上一直叠到海边，最小的一块只种得下七株秧。插秧那天全村的人都下田。',2)
P=PL['雪笠村'];print('snow paddies',terraces(P.x,P.y,affinity.translate(blob([(-235,-60),(-150,-120),(0,-140),(150,-110),(230,0),(190,150),(60,210),(-90,190),(-210,90)]),P.x,P.y),15,(20,44),3))
