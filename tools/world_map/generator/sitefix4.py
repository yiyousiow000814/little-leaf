# fourth round of single places from the checking list. exec'd at the end of sitefix3.py
@fix(227)
def _(): joinup(area('yard',13620,8045)['g'],('rural',),'lane',7.,None,60)
@fix(273)
def _():                                                  # a floating landing between the two moles
    s=[(16599,5405),(16601,5424),(16600,5446)];D=LineString(s).buffer(1.9,cap_style=2)
    if D.intersection(SEA).area>8: raise ValueError('not on the water')
    U=[D]+[LineString([(16600.5,y),(16612,y+1)]).buffer(1.3,cap_style=2) for y in(5418,5430,5442)]+[LineString([(16600.5,y),(16590,y)]).buffer(1.2,cap_style=2) for y in(5424,5437)]
    ar('pier',unary_union(U));[pt(k,x,y,a) for k,x,y,a in(('rowboat',16608,5422,0),('sailer',16608,5435,0),('dinghy',16594,5428,3.1),('rowboat',16594,5441,3.1),('lifering',16600,5445,0))]
@fix(391)
def _():
    a=area('pasture',16928,7840);w=unary_union([g for g in WG if g.distance(a['g'])<1]).buffer(4);P=poly(a['g'].difference(w));g=max(P,key=lambda u:u.area);old=a['g'];a['g']=g
    for l in LN:
        if l['k']=='fence' and l['l'].distance(old)<2 and l['l'].length>60: l['l']=LineString(g.exterior.coords[:-1]);break
    PT[:]=[p for p in PT if not(p[0]=='sheep' and old.contains(Point(p[1],p[2])) and not g.buffer(-3).contains(Point(p[1],p[2])))]
    for i in range(12):
        x,y=R2.uniform(g.bounds[0],g.bounds[2]),R2.uniform(g.bounds[1],g.bounds[3]);g.buffer(-5).contains(Point(x,y)) and pt('sheep',x,y,R2.uniform(0,6))
@fix(441)
def _():
    g=area('gravelc',26320,9240)['g'];r=min((r for r in RD if r['c'] in('path','trail','ped','lane','track')),key=lambda r:r['l'].distance(g));e=g.exterior.interpolate(g.exterior.project(r['l'].interpolate(r['l'].project(g.centroid))));q=r['l'].interpolate(r['l'].project(e));m=((q.x+e.x)/2+6,(q.y+e.y)/2-6);rd('path',[(q.x,q.y),m,(e.x,e.y)],'鹿影塔参道',3.4);c=g.centroid;walk(g,[(e.x,e.y),(c.x,c.y)],1.8);pt('torii',e.x+(q.x-e.x)*.08,e.y+(q.y-e.y)*.08,math.atan2(q.y-e.y,q.x-e.x)+1.57);[pt('lantern',e.x+(q.x-e.x)*t+2.6,e.y+(q.y-e.y)*t) for t in(.2,.5,.8)];nopt(g.exterior.buffer(-1) if 0 else Point(0,0).buffer(1));[pt('jpine',x,y,0,.95) for x,y in(list(g.buffer(-4).exterior.coords)[:4])]
@fix(445)
def _():
    p=next(p for p in W['pois'] if p['n']=='鹿鸣原风车井');p['x'],p['y']=26744,9026;a=area('water',26771,9028);h=W['hwy']['l'];x=a['g'].difference(h.buffer(17));a['g']=max(poly(x),key=lambda u:u.area) if poly(x) and max(u.area for u in poly(x))>60 else blob(26748,9042,8,6,3)
@fix(533)
def _():                                                  # the view is at the edge, not in the wood
    a=area('deck',24394,14084);c=Point(24394,14084);land=[g for g in(getattr(SEA,'geoms',[SEA]))];L=min(land,key=lambda g:g.distance(c));e=L.exterior;best=None
    for s in np.arange(0,e.length,6):
        p=e.interpolate(s);d=p.distance(c)
        if d<170 and not any(b['g'].distance(p)<18 for b in BL) and not any(r['l'].distance(p)<14 for r in RD) and (best is None or d<best[0]): best=(d,p,s)
    d,p,s=best;t=math.atan2(p.y-c.y,p.x-c.x);old=a['g'];nopt(old);x,y=p.x-math.cos(t)*17,p.y-math.sin(t)*17;a['g']=Polygon([(x+13*math.cos(t+q),y+13*math.sin(t+q)) for q in np.linspace(-1.9,1.9,22)]);nopt(a['g'].buffer(5));ln('rope' if 0 else 'fence',[(x+12.6*math.cos(t+q),y+12.6*math.sin(t+q)) for q in np.linspace(-1.8,1.8,16)]);pt('telescope',x+10*math.cos(t),y+10*math.sin(t),t);pt('telescope',x+10*math.cos(t+.7),y+10*math.sin(t+.7),t+.7);[pt('bench',x+6*math.cos(t+q),y+6*math.sin(t+q),t+q+1.57) for q in(-.8,.8)]
    q=next(q for q in W['pois'] if q['n']=='东角望海台');q['x'],q['y']=x,y;r=min((r for r in RD if r['c']=='path'),key=lambda r:r['l'].distance(Point(24392,14107)));z=Point(24391,14107);n=[(24391,14107)];st=Point(x-11*math.cos(t),y-11*math.sin(t));k=6
    for i in range(1,k): f=i/k;n.append((24391+(st.x-24391)*f+5*math.sin(f*6.28),14107+(st.y-14107)*f+4*math.sin(f*6.28)))
    n.append((st.x,st.y));l=LineString(n);nopt(l.buffer(3.5),('lamp','bench'));rd('path',l,'望海小径',3.);print('  viewpoint now',round(x),round(y),'from the wood',round(d))
@fix(551)
def _(): AR[:]=[a for a in AR if not(a['k'] in('sandbar','shoal') and a['g'].distance(Point(7265,15360))<3)];PT[:]=[p for p in PT if not(p[0] in('palm','crow') and math.dist(p[1:3],(7262,15360))<22)]
@fix(550)
def _():
    p=(7224,15187);best=None
    for r in RD:
        if r['c'] in('street','rural','lane','main','hw') and r['l'].distance(Point(p))<190:
            for s in np.arange(0,r['l'].length,5):
                z=r['l'].interpolate(s);l=LineString([p,(z.x,z.y)])
                if l.length<190 and l.intersection(SEA).length>l.length-2 and freeway(l,2.2) and (best is None or l.length<best.length): best=l
    if best is None: raise ValueError('no way inland')
    c=list(best.coords);m=((c[0][0]+c[1][0])/2+5,(c[0][1]+c[1][1])/2-6);l=LineString([c[0],m,c[1]]);nopt(l.buffer(3),('lamp',));rd('path',l,'水上屋小路',3.2)
@fix(712)
def _():
    h=W['hwy']['l'].buffer(24);b=Point(13680,6640);n=0
    for a in AR:
        if a['k'] in('dumpyard','capped','quarry','dumpfill','compactor') and a['g'].distance(h)<2:
            P=poly(a['g'].difference(h));k=[u for u in P if u.distance(b)<140 and u.centroid.distance(b)<W['hwy']['l'].distance(b)+130 and not LineString([u.centroid,b]).crosses(W['hwy']['l'])]
            if k: a['g']=max(k,key=lambda u:u.area)
            else: a['k']='meadow_' if 0 else 'capped' if a['k']=='capped' else 'gone9'
            n+=1
    AR[:]=[a for a in AR if a['k']!='gone9'];print('  dump clear of the motorway',n)
@fix(214)
def _():                                                  # what the long canal waters: date gardens on both sides
    C=[(14450,7990),(14520,8180),(14590,8370),(14660,8560)];w=area('water',14450,7990)['g'];n=0
    for i,(x,y) in enumerate(C):
        q=w.exterior.interpolate(w.exterior.project(Point(x,y)));s=w.exterior.project(q);t=dirat(w.exterior,s)
        for sd in(-1,1):
            if (i+sd)%4==3: continue
            W_,H_=(62,30) if (i+sd)%2 else (44,36);cx,cy=q.x-math.sin(t)*sd*(H_/2+14),q.y+math.cos(t)*sd*(H_/2+14);g=Polygon([(cx+u*W_/2*math.cos(t)-v*H_/2*math.sin(t),cy+u*W_/2*math.sin(t)+v*H_/2*math.cos(t)) for u,v in((-1,-1),(1,-.92),(.94,1),(-1,.9))])
            if any(b['g'].distance(g)<6 for b in BL) or any(r['l'].distance(g)<5 for r in RD) or any(u['l'].distance(g)<8 for u in W['rails']) or g.distance(w)<2: continue
            ar('veg' if (i+sd)%2 else 'grass_p',g,pri=.9);ln('mudwall',list(g.buffer(.8).exterior.coords)[1:]);n+=1
            for a in range(3):
                for b_ in range(5): u,v=-.8+.4*b_,-.7+.7*a;pt('palm',cx+u*W_/2*math.cos(t)-v*H_/2*math.sin(t)+R2.uniform(-1,1),cy+u*W_/2*math.sin(t)+v*H_/2*math.cos(t)+R2.uniform(-1,1),0,R2.uniform(.75,1.05))
    print('  date gardens',n)
print('sitefix4',len(_fx),flush=True)
exec(open('/tmp/h/sitefix5.py').read(),dict(globals()))
