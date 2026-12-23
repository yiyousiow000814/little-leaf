# 果园谷: rows that follow the valley, one fruit to a section, lanes that meet (exec'd in scenic.py)
FRUIT={'apple':('苹果','十月红，合作社一起收。'),'pear':('梨','九月摘，放软了才好吃。'),'plum':('李子','叶子也是紫红的，远远就认得出来。'),'cherry':('樱桃','五月底熟，只有十来天。'),'peach':('桃子','七月熟，怕碰，要用手心托着摘。'),'apricot':('杏','六月熟，一半新鲜吃，一半晒干。'),
 'persimmon':('柿子','叶子掉光了，果子还挂在树上。'),'chestnut':('栗子','树最高大，九月带着刺壳掉下来。'),'grape':('葡萄','爬在木架上，一排一排通风。'),'young':('新苗','前年才种下，还要等三年。'),'coco':('椰子','每四十五天摘一轮。')}
_x,_y=ORV;_BL=blob([(_x+a,_y+b) for a,b in((-330,-120),(-150,-250),(90,-230),(300,-160),(340,40),(200,210),(-30,250),(-260,170))]);_or=rng_(121)
_ob=unary_union([b['g'].buffer(9) for b in blds if b['g'].distance(_BL)<5]+[q['l'].buffer(q['w']/2+3.4) for q in roads if q['l'].intersects(_BL) and q['c']!='ghost']+[a['g'].buffer(3) for a in areas if a['k']!='urban' and a['g'].intersects(_BL)]+[g for g in RES if g.intersects(_BL)]+[WATER.intersection(_BL.buffer(50)).buffer(12)]+[l['l'].buffer(8) for l in lines if l['k'] in('canal','stream','drain','rill') and l['l'].intersects(_BL)])
# the grid leans with the road into the valley and bends a little, so lanes run on from one section to the next
_rd=min((r for r in roads if r['c']=='rural'),key=lambda r:r['l'].distance(Point(ORV)));_a0=_rd['l'].coords[0];_a1=_rd['l'].coords[-1];_th=math.atan2(_a1[1]-_a0[1],_a1[0]-_a0[0])-math.pi/2
_wv=lambda u,v:off(_x,_y,_th,u+10*math.sin(v/88+.7)+5*math.sin(v/41),v+13*math.sin(u/104+1.1)+5*math.sin(u/47))
_U=[-372,-286,-196,-104,-5,82,176,268,360];_V=[-280,-206,-132,-70,-4,66,128,196,270]
_MAP=[  # what grows where, west to east, north to south: neighbours keep the same fruit so that one picker can walk through
 'chestnut chestnut apple apple cherry cherry cherry persimmon',
 'chestnut pear apple apple cherry cherry peach persimmon',
 'pear pear apple young peach peach peach persimmon',
 'pear pear apple yard yard peach apricot apricot',
 'plum plum young apple yard apricot apricot apricot',
 'plum plum bees apple apple pear grape grape',
 'plum chestnut apple apple pear pear grape grape',
 'chestnut chestnut apple apple pear pear grape grape']
_got={}
for j,rw in enumerate(_MAP):
    for i,f in enumerate(rw.split()):
        a0,a1,b0,b1=_U[i],_U[i+1],_V[j],_V[j+1];n=6;L=[(a0+(a1-a0)*t/n,b0) for t in range(n)]+[(a1,b0+(b1-b0)*t/n) for t in range(n)]+[(a1-(a1-a0)*t/n,b1) for t in range(n)]+[(a0,b1-(b1-b0)*t/n) for t in range(n)]
        g=Polygon([_wv(*q) for q in L]).intersection(_BL).difference(_ob).buffer(-6).buffer(3.4)
        for u in _sq(g,520):
            m=u.centroid;h=[hz(m.x+20*math.cos(t),m.y+20*math.sin(t)) for t in np.arange(0,6.28,.392)];gx=slp(m.x,m.y)
            p0,p1=_wv((a0+a1)/2-12,(b0+b1)/2),_wv((a0+a1)/2+12,(b0+b1)/2);ax=math.atan2(p1[1]-p0[1],p1[0]-p0[0])
            if f in('yard','bees'): area('meadow',u.simplify(.4),a=ax);_got.setdefault(f,[]).append((u,ax));continue
            area('orch',u.simplify(.4),a=ax+(math.pi/2 if f in('grape','cherry','plum') else 0),fr=f,t=FRUIT[f][0],d=FRUIT[f][1]);_got.setdefault(f,[]).append((u,ax))
print('orchard sections',{k:len(v) for k,v in _got.items()})
for f,L in _got.items():                       # work going on: ladders, baskets, crates under the ripe trees
    for u,ax in L:
        m=u.representative_point()
        if f=='bees':
            for i in range(4):
                for j in range(3):
                    q=off(m.x,m.y,ax,(i-1.5)*8+_or.uniform(-1,1),(j-1)*9+_or.uniform(-1,1))
                    if u.buffer(-3).contains(Point(q)): pt('hive',*q,ax,1)
            labels.append(dict(c='part',t='蜂箱',x=m.x,y=m.y-14,z=1.7))
        elif f in('apple','peach','pear') and _or.random()<.5: q=off(m.x,m.y,ax,2.7,0);pt('ladder',*q,ax+_or.uniform(0,3),1);pt('basket',q[0]+2,q[1]+1,0,.9);pt('crate',q[0]-2,q[1]+1.4,ax,.7)
# the yard: sorting shed, jam kitchen, fruit stand by the road, drying racks for apricots and persimmons
for a,b,w,d,rf,c,k,u in((38,-22,30,13,'gable','#a57c55','ware','挑果子、装箱的分拣棚'),(-34,14,15,10,'gable','#e7e2d3','ware','果酱作坊，夏天从早煮到晚'),(-17,-26,8,5,'gable','#c0453a','shop','路边的水果摊')):
    g=rect(*off(_x,_y,_th,a,b),w,d,_th)
    if OCC.hit(g.buffer(1)) or hits_road(g): 
        for z in((0,14),(0,28),(16,14),(-16,10),(0,-16),(24,30),(-24,30)):
            g2=rect(*off(_x,_y,_th,a+z[0],b+z[1]),w,d,_th)
            if not OCC.hit(g2.buffer(1)) and not hits_road(g2): a+=z[0];b+=z[1];g=g2;break
        else: print('NO PLACE orchard',u);continue
    areas[:]=[z for z in areas if not(z['k']=='orch' and z['g'].intersects(g.buffer(4)) and z['g'].area<900)]
    for z in areas:
        if z['k']=='orch' and z['g'].intersects(g.buffer(5)): q=z['g'].difference(g.buffer(5,join_style=2));z['g']=max(getattr(q,'geoms',[q]),key=lambda v:v.area)
    area('court_d',g.buffer(3.4,join_style=2),a=_th);bld([(*off(_x,_y,_th,a,b),w,d,_th,rf,c)],k)['use']=u;RES.append(g.buffer(4));q=off(_x,_y,_th,a,b+d/2+2);[pt('crate',*off(*q,_th,t*2.1,0),_th+t*.1,.8) for t in range(-2,3)]
    if '摊' in u: pt('st_fruit',*off(*q,_th,0,3),_th,1)
    if '果酱' in u: pt('barrel',*off(*q,_th,7,-2),0,1);pt('barrel',*off(*q,_th,7,.4),0,1)
    labels.append(dict(c='part',t='分拣棚' if '分' in u else '果酱作坊' if '果酱' in u else '水果摊',x=off(_x,_y,_th,a,b)[0],y=off(_x,_y,_th,a,b)[1]-2,z=2.6))
# 椰子园: straight lines of palms, blocks of different age, cart lanes, and the place where the nuts are husked and dried
_q=PL['热带岛屿'];_cx,_cy=_q.x+128,_q.y-262;_ta=.08;_c=lambda a,b:off(_cx,_cy,_ta,a,b);_all=rect(_cx,_cy,350,230,_ta)
areas[:]=[a for a in areas if not(a['k']=='palmgrove' and a['g'].intersects(_all))];RES[:]=[g for g in RES if not(g.area<6000 and g.centroid.within(_all) and abs(g.area-(66*58+3*62+7))<500)]
_ob=unary_union([r['l'].buffer(r['w']/2+4) for r in roads if r['l'].intersects(_all)]+[b['g'].buffer(6) for b in blds if b['g'].intersects(_all)]+[a['g'].buffer(4) for a in areas if a['k'] in('paddy','paddyw','paddyg','water') and a['g'].intersects(_all)]+[WATER.intersection(_all).buffer(8)])
_nc=0
for i,(a0,a1) in enumerate(((-166,-96),(-90,-10),(-2,58),(64,150))):
    for j,(b0,b1) in enumerate(((-104,-46),(-40,28),(34,84))):
        if (i,j)==(1,2): continue
        g=affinity.rotate(rect(*_c((a0+a1)/2,(b0+b1)/2),a1-a0,b1-b0,0),math.degrees(_ta)).difference(_ob)
        for u in _sq(g.buffer(-1).buffer(1),900): area('palmgrove',u,a=_ta,fr='cocoy' if (i,j) in((3,0),(0,2)) else None);RES.append(u);_nc+=1
_y9=rect(*_c(-50,59),72,44,_ta).difference(_ob);area('court_d',_y9,a=_ta);RES.append(_y9)
if not _y9.is_empty:
    bld([(*_c(-70,50),22,11,_ta,'thatch','#c9a45c')],'ware')['use']='剥椰子壳的棚子';[area('copra',rect(*_c(-44+i*15,52),11,20,_ta),a=_ta,pri=3) for i in range(3)];[pt('husk',*_c(-78+i*6,64),i,1) for i in range(3)];pt('cart',*_c(-56,68),.4);[pt('barrow',*_c(-30,70),1,1)];bld([(*_c(-26,72),8,6,_ta,'thatch','#a57c55')],'hut')['use']='看椰子园的小屋'
    [labels.append(dict(c='part',t=t,x=_c(a,b)[0],y=_c(a,b)[1],z=2.4)) for t,a,b in(('剥壳棚',-70,49),('晒椰肉',-29,52))]
_nr=min((r['l'].interpolate(r['l'].project(Point(_c(-93,31)))) for r in roads if r['c'] in('hw','street','rural','lane','main') and r['l'].distance(Point(_cx,_cy))<400),key=lambda z:z.distance(Point(_c(-93,31))))
roads.append(dict(c='lane',n=None,l=LineString(smooth([(_nr.x,_nr.y),_c(-93,31),_c(-20,31),_c(61,31)],1) if 0 else [(_nr.x,_nr.y),_c(-93,31),_c(61,31),_c(150,31)]),w=3.4,isl=2,br=[],tn=[],fp=1));roads.append(dict(c='path',n=None,l=LineString([_c(-6,-104),_c(-6,31)]),w=2.4,isl=2,br=[],tn=[],fp=1));print('coconut blocks',_nc);road_index()
