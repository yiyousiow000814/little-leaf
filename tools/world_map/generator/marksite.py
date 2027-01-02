# The gates of the old town and the petrol stations, made anew (drawn by site/marks.js). exec'd at the end of sitefix7.py
W['marks']=[];_gn=[]
def _loc(o,a,f): return lambda u,v:(o[0]+u*math.cos(a)-v*f*math.sin(a),o[1]+u*math.sin(a)+v*f*math.cos(a))
@fix(2001)
def _():
    """Where a street goes through the town wall stands a gate: a block with two arches and a roof, a tower on either side, and the wall grows out of the towers.
    As at the bars of York the block stands forward of the wall, so that the lane inside the wall passes behind it."""
    WL=[l for l in LN if l['k']=='wall' and l['l'].distance(Point(10130,10110))<420 and l['l'].length>25];c=unary_union([l['l'] for l in WL]).envelope.centroid
    for n,p,st,big,col,flag in(('北门',(10021,9936),'r',1,'#5f7488','#b5483c'),('东门',(10438,10224),'q',1,'#8d5a45','#3f6f9a'),('西门',(9809,10183),'o',1,'#6d7f5c','#d29a3a'),('学者门',(9906,10001),'q',0,'#a9573f','#4f8a5a'),('小墙门',(9878,10031),'r',0,'#5f7488','#8a5a94')):
        P=Point(p);r=min((r for r in RD if r['c'] in CAR and r['l'].length>25),key=lambda r:r['l'].distance(P)-(3 if r['c']=='main' else 0));EN=sorted((Point(l['l'].coords[e]).distance(P),i,e) for i,l in enumerate(WL) for e in(0,-1));a_=EN[0];b_=next(q for q in EN[1:] if q[1]!=a_[1] or q[2]!=a_[2]);A,B=(Point(WL[i]['l'].coords[e]) for _,i,e in(a_,b_))
        x=LineString([A,B]).buffer(.1).intersection(r['l']);s=r['l'].project(x.centroid if not x.is_empty else r['l'].interpolate(r['l'].project(LineString([A,B]).centroid)));q=r['l'].interpolate(s);u,v=r['l'].interpolate(max(0,s-6)),r['l'].interpolate(min(r['l'].length,s+6));t=math.atan2(v.y-u.y,v.x-u.x)
        a=t+math.pi/2;f=1
        if (math.cos(a+math.pi/2)*(q.x-c.x)+math.sin(a+math.pi/2)*(q.y-c.y))<0: f=-1
        rw=r['w']/2+.45;hw=rw+((r.get('sw') or 2.2) if big else 1.3);X=hw+(4.4 if big else 2);F=_loc((q.x,q.y),a,f);foot=Polygon([F(-X-3,-4.2),F(X+3,-4.2),F(X+3,8.2 if big else 5),F(-X-3,8.2 if big else 5)])
        for d,i,e in(a_,b_):                              # the wall ends in the tower next to it
            l=WL[i]['l'];l=l if e else LineString(list(l.coords)[::-1]);E=Point(l.coords[-1]);z=min((F(X,1),F(-X,1)),key=lambda z:math.dist(z,l.interpolate(max(0,l.length-14)).coords[0]));s1=l.project(Point(z))
            while s1>3 and l.interpolate(s1).distance(Point(z))<4 and s1>l.length-40: s1-=1.5
            WL[i]['l']=LineString(list(substring(l,0,min(s1,l.length)).coords)+[z])
        gone=[b for b in BL if any(p_[5]=='cone' for p_ in b['parts']) and not b.get('a') and b['g'].distance(q)<27];hit=[b for b in BL if b not in gone and b['g'].intersects(foot.buffer(-.6))]
        for b in gone+hit: BL.remove(b)
        nopt(foot.buffer(1.5));[AR.remove(z) for z in list(AR) if z['k'] in('garden','jgarden','park') and z['g'].area<400 and z['g'].intersects(foot)]
        for z in AR:
            if z['k'] in('garden','jgarden','veg','park','lawn','grass_p','flower','herb') and z['g'].intersects(foot): z['g']=z['g'].difference(foot.buffer(1.5))
        AR[:]=[z for z in AR if not z['g'].is_empty]
        for l in list(LN):
            if l['k'] in('hedge','fence','lowwall','stonewall','whitewall') and l['l'].intersects(foot.buffer(1.5)):
                y=l['l'].difference(foot.buffer(1.5));y=max((k_ for k_ in getattr(y,'geoms',[y]) if k_.geom_type=='LineString'),key=lambda k_:k_.length,default=None)
                if y is None or y.length<2: LN.remove(l)
                else: l['l']=y
        for o in RD:                                       # the lane inside the wall meets the street behind the gate, not in its arch
            if o.get('n')=='城墙根' and o is not r:
                for e in(0,-1):
                    if o['l'].distance(q)<16 and Point(o['l'].coords[e]).distance(q)<16:
                        k0=o['l'] if e else LineString(list(o['l'].coords)[::-1]);k0=substring(k0,0,max(4,k0.length-9));h=Point(k0.coords[-1]);in_=F(0,-9.5 if big else -7.2);y=r['l'].interpolate(r['l'].project(Point(in_)));o['l']=LineString(list(k0.coords)+[(y.x,y.y)])
        W['marks'].append(dict(t='gate',n=n,x=round(q.x,2),y=round(q.y,2),a=round(a,4),f=f,big=big,hw=round(hw,2),rw=round(rw,2),st=st,col=col,flag=flag,r=26));_gn.append((n,r.get('n'),round(q.x),round(q.y),'width',round(hw*2,1),'houses gone',[(b.get('n'),b.get('a')) for b in hit]))
        if big: poi('eye',{'北门':'旧城北门','东门':'旧城东门','西门':'旧城西门'}[n],*[round(v,1) for v in F(0,.8)],{'北门':'两座圆塔。门洞里说话有回声，小孩子每天放学都要喊一声。','东门':'塔是方的，因为造它的人不会砌圆的，他自己在石头上承认了。','西门':'八角塔，每一面朝着一条老路。最后一面朝着现在没有路的地方。'}[n],2)
    print('gates',_gn,flush=True)
def _car(k,F,u,v,a,fa,f): pt(k,*F(u,v),fa+a*f)
ST9=[ # name, roads it may stand on, length, depth, how it is laid out
 ('城口加油站',('main','rural','hw','street'),50,34,'tile','#565b60','枫林的老规矩：雨棚要盖瓦，招牌不能比门口的灯笼高。'),
 ('河端加油站',('street','main'),42,31,'city','#3f6f9a','二十四小时。半夜来的多半是出租车，司机们在这里交换今天听到的故事。'),
 ('半岛加油站',('hw','street','rural','lane'),48,32,'sail','#3f9aa3','雨棚是旧船帆改的，风大的日子会自己哼歌。'),
 ('东岬加油站',('hw','street','rural'),44,31,'round','#d2793c','三把水泥大伞。海门的人约见面，都说“第二把伞下”。'),
 ('南口加油站',('hw','rural'),52,34,'twin','#6f9a7a','去南边以前最后一个加满油的地方，老板会顺手帮你擦玻璃。'),
 ('岔口加油站',('hw','rural'),54,34,'solar','#e2b34a','三条路的司机都在这里停。棚顶的太阳能板够整座站用。'),
 ('半山加油站',('hw','rural'),46,32,'timber','#8a5a3c','上山前加满，下山后检查刹车。木棚是山上的木匠搭的。'),
 ('雪口加油站',('hw','rural','street'),44,32,'snow','#a9553f','斜屋顶，雪自己滑下来。冬天加油机都穿着棉套。')]
@fix(2002)
def _():
    for n,cl,L,D,ty,col,say in ST9:
        p0=next(p for p in W['pois'] if p['n']==n);O=Point(p0['x'],p0['y'])
        # what was there goes: canopy, pumps, shop; the whole yard where the station had one to itself
        own=[a for a in AR if a['k'] in('asphalt','snowlot') and a['g'].area<2700 and a['g'].distance(O)<3];mixed=n in('岔口加油站','半山加油站','雪口加油站');lot=unary_union([a['g'] for a in own]) if own else O.buffer(1)
        rm=[b for b in BL if b['k']=='canopy' and b['g'].distance(O)<26 or b.get('n')==n or b['k'] in('shop','shop_b','shed') and b['g'].distance(O)<4 or not mixed and own and b['g'].intersection(lot).area>.6*b['g'].area and not b.get('a')]
        for b in rm: BL.remove(b)
        PT[:]=[q for q in PT if not(q[0] in('pump','fuelsign','fueltank') and O.distance(Point(q[1],q[2]))<34)]
        if own and not mixed:
            nopt(lot.buffer(2.2));LN[:]=[l for l in LN if not(l['k'] in('hedge','fence','lowwall') and l['l'].length<200 and l['l'].intersection(lot.buffer(2.5)).length>.6*l['l'].length)];[AR.remove(a) for a in own]
            for r in [r for r in RD if r['c'] in('lane','path','alley') and r['l'].length<75 and not r.get('n') and r['l'].intersection(lot).length>.35*r['l'].length]: RD.remove(r)
        W['labels'][:]=[z for z in W['labels'] if not(('洗车' in z['t'] or '加油' in z['t']) and O.distance(Point(z['x'],z['y']))<90)]
        if own and not mixed:                              # and the short ways that led in
            for r in [r for r in RD if r['c'] in('lane','path','alley') and r['l'].length<24 and not r.get('n') and r['l'].distance(lot)<9 and not any(b['g'].distance(r['l'])<5 for b in BL)]: RD.remove(r)
        bt=STRtree([b['g'] for b in BL]);hard=[a['g'] for a in AR if a['k'] in('water','canalw','moat','plaza','parking','asphalt','court','platform','quay','pier','cemetery','schoolyard','snowlot','gravelc','site','playground','step','yard','court_d') and a['g'].distance(O)<500]+[g for g in WG if g.distance(O)<500]+[q['l'].buffer(7) for q in W['rails'] if q['l'].distance(O)<500];ht=STRtree(hard);RN=[r for r in RD if r['c']!='ghost' and not r.get('tn') and r['l'].distance(O)<500];rt=STRtree([r['l'] for r in RN]);best=None;LND=C9['LAND'].intersection(O.buffer(600)).buffer(-26);shapely.prepare(LND);soft=STRtree([a['g'] for a in AR if a['k'] in('garden','jgarden','veg','orch','tea','paddy','wheat','farm') ]);HW9=W['hwy']['l'].buffer(24)
        for i,r in enumerate(RN):
            if r['c'] not in cl or r.get('hwy') or r['l'].length<L+20 or r.get('rb'): continue
            for s in np.arange(L/2+8,r['l'].length-L/2-8,5):
                q=r['l'].interpolate(s);dd=q.distance(O)
                if dd>330 or best and dd>best[0]+25: continue
                u,v=r['l'].interpolate(s-L/2),r['l'].interpolate(s+L/2);t=math.atan2(v.y-u.y,v.x-u.x)
                if math.dist(u.coords[0],v.coords[0])<L*.985: continue
                dev=max(LineString([u,v]).distance(r['l'].interpolate(s+k)) for k in(-L/4,0,L/4))
                if dev>2.2 or any(b.distance(q)<L/2+6 for k in('br','ov','tn') for b in(r.get(k) or [])): continue
                for sg in(1,-1):                           # traffic keeps left: the forecourt lies on the left of those who drive in
                    a=t if sg<0 else t+math.pi;off=r['w']/2+(r.get('sw') or 0)+.35;F=_loc((q.x,q.y),a,-1);G=Polygon([F(-L/2,off),F(L/2,off),F(L/2,off+D),F(-L/2,off+D)]);G2=G.buffer(2.2)
                    if len(bt.query(G2,predicate='intersects')) or len(ht.query(G,predicate='intersects')) or not LND.contains(G2) or HW9.intersects(G2): continue
                    if any(RN[j] is not r and RN[j]['l'].distance(G)<RN[j]['w']/2+.8 for j in rt.query(G2,predicate='intersects')): continue
                    sc=dd+28*len(soft.query(G,predicate='intersects'))+{'hw':0,'main':0,'street':6,'rural':14,'lane':30}[r['c']]
                    if best is None or sc<best[0]: best=(sc,r,s,a,off,F,G,q)
        if best is None: raise ValueError('no room for '+n)
        sc,r,s,a,off,F0,G,q=best;o=F0(0,off);F=_loc(o,a,-1);ff=-1;P=lambda u,v:F(u,v);bx=lambda x,y,w,d:Polygon([F(x-w/2,y-d/2),F(x+w/2,y-d/2),F(x+w/2,y+d/2),F(x-w/2,y+d/2)])
        nopt(G.buffer(1.5))
        for l in list(LN):
            if l['k'] in('hedge','fence','lowwall','stonewall','drain','ditch','swale') and l['l'].intersects(G):
                y=l['l'].difference(G.buffer(1));y=max((k_ for k_ in getattr(y,'geoms',[y]) if k_.geom_type=='LineString'),key=lambda k_:k_.length,default=None)
                if y is None or y.length<3: LN.remove(l)
                else: l['l']=y
        for z in list(AR):
            if z['k'] not in('meadow','urban','green','pasture','longgrass') and z['g'].intersects(G) and z['g'].area<60000:
                y=z['g'].difference(G.buffer(1));y=max(poly(y),key=lambda k_:k_.area,default=None)
                if y is None or y.area<30: AR.remove(z)
                else: z['g']=y
        ar('snowlot' if 0 else 'asphalt',G.buffer(-1.5).buffer(1.5),pri=1.9);x=L/2-6.5
        for e in(-1,1):                                    # way in, way out
            c0=Point(F(e*x,-off+.0));c0=r['l'].interpolate(r['l'].project(c0));rd('lane',[(c0.x,c0.y),F(e*x,1.),F(e*x,5.5)],None,6.4)
        M=dict(t='fuel',n=n,x=round(o[0],2),y=round(o[1],2),a=round(a,4),f=-1,r=L,isl=[],roof=[],bays=[],arr=[(-x,1.2,math.pi/2,1),(x,1.2,-math.pi/2,1)],txt=[('进口',-x,4.6),('出口',x,4.6)],fill=[],walk=[],stop=[[x-2.9,.1,x+2.9,.1]])
        # strip between the two drives: low hedge, flowers, the sign with the prices
        w0=2*x-9;ar('grass_p',bx(0,1.7,w0,3),pri=2.6);[pt(('bush','blooms','flowerbed')[i%3],*F(-w0/2+1.6+i*2.7,1.7+(i%2)*.5),i,.62) for i in range(int((w0-2)//2.7)) if abs(-w0/2+1.6+i*2.7+w0/4)>2.2];pt('fuelsign',*F(-w0/4,1.7),a,1.)
        # a hedge round the three other sides, trees in the two far corners
        c4=[F(-L/2+.5,6.5),F(-L/2+.5,D-.5),F(L/2-.5,D-.5),F(L/2-.5,6.5)];LN.append(dict(k={'tile':'whitewall','city':'lowwall','snow':'fence','timber':'fence','sail':'lowwall'}.get(ty,'hedge'),l=LineString(c4)))
        tr={'tile':'redmaple','sail':'palm','snow':'pine','city':'ginkgo','timber':'pine'}.get(ty,'round')
        by=D-5.2;sw_,sd_=(22,8);sx=-L/2+15.5;roof_='gable';sc_=col;K='shop'
        two=lambda y1,y2,l,k_,m=0:M['isl'].extend([dict(x=m,y=y1,l=l,n=k_),dict(x=m,y=y2,l=l,n=k_)])
        if ty=='tile': two(10.2,17.4,13,2);M['roof'].append(dict(x=0,y=13.8,w=23,d=14.5,t='tile',col='#5b6167'));sd_=7.6;roof_='hip';sc_='#565b60';extra=('lantern','lantern')
        elif ty=='city': two(9.6,16.4,16,3,-2);M['roof'].append(dict(x=-2,y=13,w=25,d=13.6,t='flat',col='#3f6f9a'));roof_='flat';sc_='#8d99a3';K='shop_b';sd_=6.8;sw_=19;sx=-L/2+12.5;by=D-4.5
        elif ty=='sail': two(10,17,12,2);M['roof']+=[dict(x=-6.1,y=13.4,w=11.8,d=14,t='sail',col='#3f9aa3'),dict(x=6.1,y=13.4,w=11.8,d=14,t='sail',col='#5fb0a8')];sw_=17;sd_=7.5;sc_='#6fa3a8'
        elif ty=='round': M['isl']+=[dict(x=u,y=v,l=5,n=1) for u,v in((-8.5,11),(0,15.6),(8.5,11))];M['roof']+=[dict(x=u,y=v,w=9.5,d=9.5,t='round',col=k_) for u,v,k_ in((-8.5,11,'#d2793c'),(0,15.6,'#e0b04a'),(8.5,11,'#4f8f9a'))];sw_=18;sd_=6.8;sc_='#7f8f99'
        elif ty=='twin': two(10.4,18.4,14,2);M['roof']+=[dict(x=0,y=10.4,w=21,d=6.6,t='flat',col='#6f9a7a'),dict(x=0,y=18.4,w=21,d=6.6,t='flat',col='#c98a5a')];sc_='#c0704f'
        elif ty=='solar': two(10.2,17.6,18,3);M['roof'].append(dict(x=0,y=13.9,w=27,d=15,t='solar',col='#e2b34a'));sc_='#d9d2c2';roof_='flat'
        elif ty=='timber': two(9.8,16.8,11,2,-1);M['roof'].append(dict(x=-1,y=13.3,w=19,d=14,t='gable',col='#8a5a3c'));sc_='#b0593f'
        else: M['isl']+=[dict(x=0,y=12.6,l=17,n=3)];M['roof'].append(dict(x=0,y=12.6,w=23,d=10.5,t='gable',col='#a9553f',snow=1));sc_='#8f5b46'
        g_=bx(sx,by,sw_,sd_);bl(*F(sx,by),sw_,sd_,a,roof_,sc_,K,n,'付钱、买热饮、借厕所');M['walk'].append((sx,by-sd_/2-1.2,sw_+1.5,2.4))
        # right-hand back corner: parking and charging; beside the way out: air and water
        nb=4 if L>=46 else 3;M['bays'].append(dict(x=L/2-2-nb*1.7,y=D-7.2,n=nb));M['bays'][-1]['ev']=0
        M['bays'].append(dict(x=L/2-1-5.6-.6,y=D/2+1.2,n=2,a=-math.pi/2,ev=1)) if L>=48 else None
        M['fill'].append((-L/2+3.3,14.6,3.4,8.5) if 0 else (-L/2+3.2,D/2-1.5,3.6,7))
        M['arr']+=[(-x,8.4,.9,.8),(x,8.6,-.9,.8)];M['arr']+=[(-L/2+10.2,min(q_['y'] for q_ in M['isl'])-2.4,0,.7)]
        pt('tyres',*F(L/2-2.2,8.6),a);pt('bin',*F(sx+sw_/2+1.4,by-2),a);pt('vending',*F(sx-sw_/2+2,by-sd_/2-.6),a);pt('bench',*F(sx+3,by-sd_/2-.7),a,.8);pt('icebox',*F(sx+sw_/2-2.5,by-sd_/2-.6),a,.7)
        pt(tr,*F(L/2-1.8,D-1.6),0,.75);pt(tr,*F(-L/2+1.9,D-1.6),1,.8);pt(tr,*F(-L/2-4,D-8),2,.95)
        I=M['isl'];_car('car',F,I[0]['x']-I[0]['l']/4,I[0]['y']-2.5,a,0,1);_car('car_g',F,I[-1]['x']+I[-1]['l']/4*(1 if I[-1]['n']>1 else 0),I[-1]['y']+2.5,a,0,1);_car('car_r' if ty!='snow' else 'van',F,L/2-2-nb*1.7+1.7*(nb-3)-1.7*0+(.0 if nb%2 else 1.7)-1.7,D-4.4,a+math.pi/2,0,1)
        M['x'],M['y']=round(o[0],2),round(o[1],2);W['marks'].append(M);p0['x'],p0['y']=[round(v,1) for v in F(sx,by)];p0['d']=say;_gn.append((n,r.get('n'),r['c'],round(o[0]),round(o[1]),'moved',round(O.distance(Point(o)))));print('station',_gn[-1],flush=True)
print('marksite',len(_fx),len(W['marks']),flush=True)
