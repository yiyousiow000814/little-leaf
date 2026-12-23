# 盐田 (pans fed by the sea, with a works) and the natural 干盐滩 of 盐湾 (exec'd in facil.py after markets.py)
KEEP9=[]
def _wipe(g,ks=None,pk=None,rd=1):            # take away what an earlier step put here
    areas[:]=[a for a in areas if not((ks is None or a['k'] in ks) and a['g'].centroid.within(g))]
    blds[:]=[b for b in blds if not b['g'].centroid.within(g)]
    pts[:]=[p for p in pts if not((pk is None or p[0] in pk) and g.contains(Point(p[1],p[2])))]
    if rd: roads[:]=[r for r in roads if not(r['c']=='path' and r['l'].within(g))]
def reach(P0,P1,w=4.5,c='rural',n=None,k=.12,extra=()):   # a road that follows the ground from P0 to P1, then along extra
    try: l=list(route([P0,P1],Hq,Ct,k,60,1.,1).coords)[1:-1]
    except Exception as e: print('reach',e);l=[]
    q=LineString(smooth([P0]+l[::4]+[P1]+list(extra),5)).simplify(.25);roads.append(dict(c=c,n=n,l=q,w=w,isl=1 if c!='path' else 2,br=[],tn=[],fp=1));return q
_wh='#e7e2d3';_bl='#6f93a3';_wd='#8b6a4b'
if SALT:
    c0,_=SALT;s=_frame(*c0,.3,480,220);S9=affinity.rotate(rect(*c0,380,215,.3),0);_wipe(rect(*c0,370,200,.343))
    pois[:]=[p for p in pois if p['n']!='盐田'];roads[:]=[r for r in roads if not(r['c']=='path' and r['l'].distance(Point(*s(0,-79)))<30 and r['l'].length>300)]
    W9=lambda a,b:s(a+3.4*math.sin(b/31+.6)+2*math.sin(a/47),b+4.2*math.sin(a/52+.4)+1.6*math.sin((a+b)/23))
    def cell(k,a0,b0,a1,b1,g=1.3,t=None,d=None,r=1.6):
        a0+=g;a1-=g;b0+=g;b1-=g;n=5;L=[(a0+(a1-a0)*i/n,b0) for i in range(n)]+[(a1,b0+(b1-b0)*i/n) for i in range(n)]+[(a1-(a1-a0)*i/n,b1) for i in range(n)]+[(a0,b1-(b1-b0)*i/n) for i in range(n)]
        q=Polygon([W9(*z) for z in L]).buffer(-r).buffer(r);area(k,q,a=s.a,pri=3,**({'t':t,'d':d} if t else {}));return q
    # the ground of the whole field: low earth walls you can walk on
    site=Polygon(smooth([W9(*z) for z in((-124,18),(-122,-46),(-60,-52),(20,-50),(80,-52),(84,-10),(150,-12),(166,-6),(166,104),(120,112),(84,104),(60,98),(-10,98),(-26,92),(-60,97),(-104,96),(-122,70))],4,True)).buffer(0)
    area('bund',site,pri=2.4);KEEP9+=[rect(*s(60,30),410,190,.3)]
    # 1 sea gate and the pond that takes in the spring tide
    tide=Polygon(smooth([W9(*z) for z in((-116,66),(-115,36),(-92,24),(-52,27),(-24,36),(-22,66),(-34,84),(-62,90),(-98,90))],6,True)).buffer(0);area('brine0',tide,a=s.a,pri=3,t='纳潮池',d='大潮的时候打开闸门，让海水自己流进来，再关上闸门等泥沙沉下去。')
    lines.append(dict(k='canal',l=LineString(smooth([W9(-88,86),s(-86,99),s(-84,112),s(-83,128)],5))));s.pt('sluice',-85.6,101,0,1.5);s.bl([(-76,100,5,4.5,'gable',_bl)],'看潮水开闸门的小屋',k='shed')
    s.ln('wall',[(-120,99),(-90,100)]);s.ln('wall',[(-81,101),(-70,104),(-40,102)])
    # 2 evaporation ponds: large and pale, each a little shallower and saltier than the one before
    E1=('蒸发池','海水在这里一格一格往前流，越晒越咸，要走两个多星期。')
    for k,a0,b0,a1,b1 in(('brine1',-120,-16,-84,20),('brine1',-84,-18,-50,22),('brine1',-120,-46,-76,-16),('brine1',-76,-50,-34,-18),('brine1',-50,-18,-14,24),('brine2',-34,-50,6,-16),('brine2',-14,-16,22,18),('brine2',6,-48,44,-16),('brine2',22,-16,52,20),('brine2',44,-49,80,-14),('brine2',52,-14,81,16),
        ('brine2',-18,24,16,58),('brine3',16,20,50,56),('brine3',50,18,81,48),('brine2',-20,60,18,94),('brine3',18,58,52,95),('brine3',50,50,81,76),('brine3',52,78,81,102)): cell(k,a0,b0,a1,b1,t=E1[0],d=E1[1])
    # sluice boards between them, and three wind pumps where the water has to be lifted
    s.ps('sluice',[(*[ (q[0]-s.x)*math.cos(s.a)+(q[1]-s.y)*math.sin(s.a) for q in[W9(a,b)]],*[-(q[0]-s.x)*math.sin(s.a)+(q[1]-s.y)*math.cos(s.a) for q in[W9(a,b)]],r) for a,b,r in((-98,20,0),(-84,2,1.57),(-98,-16,0),(-76,-34,1.57),(-50,4,1.57),(-34,-34,1.57),(-14,4,1.57),(6,-32,1.57),(22,2,1.57),(44,-30,1.57),(66,-14,0),(2,58,0),(16,40,1.57),(34,57,0),(50,36,1.57),(66,49,0),(66,77,0))],z=.55)
    for a,b,z,k in((-123,22,1.25,'windmill'),(-16,22,1.05,'windmill_b'),(97,-27,1.3,'windmill')): pt(k,*W9(a,b),.4+a*.01,z)
    # 3 crystallising ponds: small, close to the works; two blocks on both sides of the salt track
    _sr=rng_(91);C9=[];_t2=('结晶池','最后这几格最小。水晒到发红的时候，池底就开始结盐，要赶在下雨以前耙起来。')
    for bi,(b0,b1,ro) in enumerate(((-6,40,3),(50,104,3))):
        for r in range(ro):
            a=88
            while a<160:
                w=_sr.uniform(10.5,14.5);w=min(w,164-a) if 164-a-w>8 else 164-a;h=(b1-b0)/ro;C9.append((a,b0+r*h,a+w,b0+(r+1)*h));a+=w
    ST9=['saltpan','pink1','saltpan','pink2','brine3','saltpan','pink1','drypan','pink2','saltpan','pink1','brine3','drypan']
    for i,(a0,b0,a1,b1) in enumerate(C9):
        k=ST9[(i*5+i//6)%13];cell(k,a0,b0,a1,b1,.9,*_t2,r=.8);m=(a0+a1)/2
        if k=='drypan':
            for j in range(3): pt('saltheap',*W9(a0+3+j*(a1-a0-6)/2,b1-4+_sr.uniform(-1,1)),0,_sr.uniform(.55,.8))
        if k=='saltpan' and i%3==0: pt('saltrow',*W9(m,b1-3.4),s.a,.9);pt('person',*W9(m+1,b1-6.5),1,1)
    _ra=min(rails,key=lambda r:r['l'].distance(Point(*s(222,-46))))['l'];_rp=_ra.interpolate(_ra.project(Point(*s(212,-46))));_r2=_ra.interpolate(_ra.project(Point(*s(212,-46)))+3);_rt=math.atan2(_r2.y-_rp.y,_r2.x-_rp.x);_sd=min((1,-1),key=lambda z:math.dist(off(_rp.x,_rp.y,_rt,0,z*9),s(205,0)))
    L9=lambda a,b:off(_rp.x,_rp.y,_rt,a,_sd*b)
    area('platform',rect(*L9(0,8),30,6,_rt),a=_rt,pri=3.2);bld([(*L9(-10,8.4),7,4,_rt,'gable','#8f9aa0')],'shed')['use']='货运线等车的小棚';[pt('crate',*L9(a,8),_rt+a) for a in(-3,-.4,2.4,7)];pt('signpost',*L9(14,7),0);pt('wagon',*L9(5,12.4),_rt);LP9=L9(2,12.4);s.pt('hoist',0,0) if 0 else None
    s.ln('narrow',[(88,45),(168,45),(186,38),(196,22)],1);s.ln('narrow',[(196,22),(197,-10),(203,-26)],1);lines[-1]['l']=LineString(smooth([s(196,22),s(196,-8),LP9 and s(199,-20),L9(-9,12.4),L9(2,12.4),L9(12,12.4)],6));s.ps('wagon',[(112,45.2,0),(115.4,45.2,0),(118.8,45.2,0),(196.6,2,1.57),(196.8,-1.4,1.57)])
    # 4 the works
    yd=Polygon(smooth([s(*z) for z in((176,58),(174,10),(180,-30),(196,-50),(214,-44),(240,-18),(240,24),(238,58),(206,66))],4,True)).difference(_ra.buffer(4.6));yd=max(getattr(yd,'geoms',[yd]),key=lambda g:g.area);labels.append(dict(c='part',t='装车点',x=L9(4,8)[0],y=L9(4,8)[1]-3));area('court',yd,pri=3,a=s.a);RES.append(rect(*s(208,4),76,116,.3))
    s.bl([(222,34,15,34,'gable',_wh),(211,42,8,13,'gable',_wh)],'洗盐和磨盐的盐厂','盐厂',3,'ware');s.pt('chimney',228,16);s.bl([(222,6,13,18,'gable','#d8d2c2')],'盐仓，木地板垫高了一截','ware' and None,2,'ware')
    s.bl([(186,-22,8,14,'gable',_bl)],'晒盐工人的休息屋',None,1,'ware');s.ps('tableset',[(195,-26,.2)]);s.ps('taps',[(181,-12,0)]);s.bl([(181,54,6,8,'gable',_wd)],'放木耙和木板的工具棚',k='shed');s.ps('barrow',[(186,48,.4),(188.6,49,.8)]);s.ps('greens',[(183,-33)],z=.6)
    for a,b,z in((184,28,2.5),(187,14,2.1),(183,2,1.7),(203,54,2.3),(195,58,1.5)): s.pt('saltheap',a,b,0,z)
    s.bl([(205,44,3,6,'flat','#a9b2b5')],'把盐送进厂里的提斗',k='shed');s.ps('crate',[(212,20,.1),(212,22.4,.2),(212,-2,0)]);s.pt('cart',206,12,1.4);s.bikes(180,-32,5)
    # 5 the loading place at the railway, and the road
    _q=min((g['l'].interpolate(g['l'].project(Point(*s(-140,-64)))) for g in roads if g['c'] in('hw','rural','lane','street') and g['l'].length>30),key=lambda z:z.distance(Point(*s(-140,-64))))
    reach((_q.x,_q.y),s(-96,-72),4.2,'rural','晒盐路',extra=[s(-60,-62),s(-10,-59),s(40,-59),s(110,-58),s(160,-46),s(184,-38),s(206,-20)])
    s.way([W9 and (84,-50),(84,20),(84,45),(84,104)],2.2,'path',1);s.way([(168,45),(178,40)],3)
    for n,a,b in(('海水闸门',-85,106),('纳潮池',-70,58),('蒸发池',-20,2),('结晶池',124,22),('洗盐磨盐',222,40),('盐仓',222,6),('休息屋',186,-22),('运盐小轨道',140,47.5)): s.tag((n,a,b))
    s.poi('salt','盐田','大潮的时候开闸放海水进来，一格一格晒到结盐。做工的人都住在盐田村，沿着晒盐路走来上工。',30,16,2);road_index()
# ---- 盐湾: a dry flat that the wind and the rain made, nobody dug it
_c9=(15672,8490);_wipe(rect(15705,8490,160,150),ks=('saltcrust','water'),pk=('saltheap',),rd=0);pois[:]=[p for p in pois if p['n']!='干盐滩']
_out=Polygon(smooth([(15583,8452),(15572,8380),(15592,8318),(15640,8262),(15676,8186),(15742,8138),(15818,8146),(15852,8204),(15862,8290),(15824,8356),(15770,8398),(15742,8462),(15712,8528),(15660,8546),(15606,8520)],7,True)).buffer(0)
_k9=next((b for b in blds if b.get('use')=='骆驼卸货的仓'),None)
if _k9:
    _kz=_k9['g'].centroid.buffer(48);blds.remove(_k9);pts[:]=[p for p in pts if not(p[0] in('camel','crate') and _kz.contains(Point(p[1],p[2])))];areas[:]=[a for a in areas if not(a['k']=='court_d' and a['g'].contains(_k9['g'].centroid))];RES[:]=[g for g in RES if not(g.contains(_k9['g'].centroid) and g.area<9000)];roads[:]=[r for r in roads if not(r['c']=='path' and r['l'].distance(_k9['g'])<34 and r['l'].length<140)]
_hr9=unary_union([r['l'].buffer(r['w']/2+13) for r in roads if r['c'] in('hw','rural','lane','street') and r['l'].distance(_out)<60]+[b['g'].buffer(9) for b in blds if b['g'].distance(_out)<40]+[a['g'].buffer(5) for a in areas if a['k'] in('court_d','sandlot','garden') and a['g'].distance(_out)<30])
_fl=_out.intersection(LAND.buffer(-24)).difference(_hr9).buffer(-14).buffer(14);_fl=max(getattr(_fl,'geoms',[_fl]),key=lambda g:g.area)
def _wav(g,A,L,seed):                       # a natural edge: the outline pushed in and out
    r=rng_(seed);ph=[r.uniform(0,6) for _ in range(3)];e=g.exterior;n=int(e.length/5);P=[]
    for i in range(n):
        s=i*5;p,q=e.interpolate(s),e.interpolate((s+3)%e.length);t=math.atan2(q.y-p.y,q.x-p.x);o=A*(math.sin(s/L*6.28+ph[0])+.6*math.sin(s/L*13.1+ph[1])+.4*math.sin(s/L*29+ph[2]))/2;P.append((p.x-math.sin(t)*o,p.y+math.cos(t)*o))
    return Polygon(P).buffer(0)
_fl=_wav(_fl,7,120,5).intersection(LAND.buffer(-16));_fl=max(getattr(_fl,'geoms',[_fl]),key=lambda g:g.area);KEEP9.append(_fl.buffer(15));print('salt flat ha',round(_fl.area/1e4,1))
_wipe(_fl.buffer(6),rd=0)
area('saltrim',_wav(_fl.buffer(11),6,70,8),pri=2.2);area('saltflat',_fl,pri=2.4,t='干盐滩',d='雨后会积一层很浅的水，能照见整片天。水干了，地上就多一层新的盐。')
_S=lambda a,b:(a,b)
for i,L in enumerate((((15700,8215),(15748,8178),(15800,8190),(15822,8236),(15808,8292),(15764,8300),(15722,8268)),((15690,8352),(15712,8336),(15734,8352),(15728,8392),(15702,8400)),((15640,8470),(15672,8458),(15700,8476),(15682,8506),(15650,8504)))):
    g=_wav(Polygon(smooth(list(L),6,True)).buffer(0),6,60,20+i).intersection(_fl.buffer(-9));g=max(getattr(g,'geoms',[g]),key=lambda u:u.area);area('mirror',g,pri=2.6,t='天镜水',d='只有脚踝那么深。没有风的时候，云在脚下走。')
_vr9=rng_(93)
# salt is scraped into low rows in the driest corner, then left to drain in small heaps along them
for j in range(5):
    x0,y0=15592+j*7,8376-j*18;n=0
    for i in range(7):
        q=(x0+i*9.5+_vr9.uniform(-1.4,1.4),y0+math.sin(i*.5+j)*3+_vr9.uniform(-1,1))
        if _fl.buffer(-6).contains(Point(q)) and not(j>2 and i>4) and _vr9.random()<.86: pt('saltheap',*q,0,_vr9.uniform(.6,1.15) if j<4 else .5);n+=1
    if _fl.contains(Point(x0+30,y0+5)): pt('saltrow',x0+24,y0+7,.05,1.6);pt('person',x0+44,y0+7,j,1)
for q,r in(((15634,8386),.4),((15650,8346),-.5)): pt('cart',*q,r);
[pt('camel',15606+i*9,8440+i*2.4,.25) for i in range(4)]
bld([(15600,8472,9,6,.3,'flat','#d8bd8a')],'shed')['use']='放盐铲和水壶的棚子';pt('tent',15618,8478,.4,1);pt('barrel',15609,8477);pt('barrel',15611,8478.6)
trk=[(15548,8468),(15574,8462),(15604,8452),(15632,8436),(15650,8410),(15640,8380),(15632,8330),(15660,8300),(15690,8290)]
q=min((g['l'].interpolate(g['l'].project(Point(trk[0]))) for g in roads if g['c'] in('rural','lane','street') and g['l'].length>20),key=lambda z:z.distance(Point(trk[0])));lines.append(dict(k='salttrack',l=LineString(smooth(trk[2:],6))));roads.append(dict(c='path',n='盐道',l=LineString(smooth([(q.x,q.y)]+trk[:3],6)),w=3.2,isl=2,fp=1,br=[],tn=[]))
area('deck',rect(15694,8292,9,7,.5),a=.5,pri=2.8);pt('bench',15694,8292,.5);area('deck',LineString([(15690,8290),(15680,8294)]).buffer(1,cap_style=2),pri=2.8);labels.append(dict(c='part',t='看天镜的木台',x=15694,y=8285));labels.append(dict(c='part',t='收盐的人',x=15632,y=8330));labels.append(dict(c='part',t='盐道',x=15626,y=8440))
e=_fl.buffer(5).exterior
for i in range(int(e.length/6)):                                                          # red salt plants and stones around the rim
    p=e.interpolate(i*6+_vr9.uniform(-2,2));o=_vr9.uniform(-3,9);a=_vr9.uniform(0,6.28)
    if _vr9.random()<.72: pt('glasswort',p.x+math.cos(a)*o,p.y+math.sin(a)*o,a,_vr9.uniform(.7,1.5))
    elif _vr9.random()<.3: pt('pebbles',p.x+math.cos(a)*o,p.y+math.sin(a)*o,a,.8)
poi('salt','干盐滩',15745,8240,'天然的盐滩，没有人挖过。雨后像一面镜子，晴上十几天，村里人才进去刮盐。',1);RES.append(_fl.buffer(4))
# the village: a square round the well, the salt store, a camel yard, a boat shed, nets drying
v=Y('盐湾',-20,36,34,28,'plaza_d',R=170,sm=.3);v.pt('well',0,0,0,.6);[v.pt('palm',a,b,0,.8) for a,b in((-13,-9),(13,9),(-12,10))];v.pt('bench',6,-6,.6);v.pt('trough',-6,4,.3);v.pt('st_spice',9,-9,0);v.poi('drop','井边广场','全村只有这一口甜水井，井绳换过很多次，井沿磨出了深深的槽。',0,0,2)
v=Y('盐湾',-120,34,44,30,'court_d',R=230,sm=.3);v.b(-8,-6,24,12,'flat','#e6d2a8','ware','村里的盐仓',h=2);v.grid('saltheap',4,1,6,0,0,1.3,.6,0,8);v.pt('cart',16,-6,1.2);v.poi('salt','盐湾盐仓','骆驼队把盐块运到沙漠绿洲，换回椰枣和布。',-8,-6,2)
v=Y('盐湾',40,90,36,26,'court_d',R=230,sm=.3);v.b(-8,-4,16,10,'flat','#d8bd8a','ware','缝盐袋和修骆驼鞍的作坊');v.grid('rug',3,1,5,0,0,.8,.5,6,7);v.ps if 0 else None;v.pt('awning',10,-4)
v=Y('盐湾',130,30,46,22,'sandlot',R=230,sm=.3);v.grid('rack',5,2,8,8,0,1,.4)
v=Y('盐湾',150,46,60,40,'court_d',R=260,sm=.3);v.grid('camel',5,2,10,12,.2,1.1,1.5,-6,-2);v.grid('crate',6,1,5,0,0,1,1,0,14);v.b(22,-8,12,16,'flat','#d8bd8a','ware','骆驼卸货的仓')
