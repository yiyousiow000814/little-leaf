# the open middle of blocks: every block of houses, in whatever town, whose inside is still bare grass gets family plots, an orchard, a drying ground or a court. exec'd at the end of sitefix5.py (layouts as in backyards.py)
from shapely.ops import polygonize as _pz5
_yn=collections.Counter()
def _parts9(g): return [u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>1]
_REG9={'热带岛屿':'椰风村','椰影岛':'椰风村','贝壳岛':'椰风村','雪山村庄':'snow','云端城市':'snow','沙漠绿洲':'sand','风沙驿':'sand','红岩村':'sand','盐湾':'sand','海边小镇':'sea','西湾村':'sea','南角':'sea','北角渔港':'sea','鹭湾村':'sea','长滩村':'sea','青榄村':'sea','潮见村':'sea','东角村':'sea','海门村':'sea'}
def _region9(u,reg,n):                                   # the ground of the region stays; what stands on it is what people there keep behind their houses
    m=list(u.minimum_rotated_rectangle.exterior.coords);i=0 if math.dist(m[0],m[1])>math.dist(m[1],m[2]) else 1;a=math.atan2(m[i+1][1]-m[i][1],m[i+1][0]-m[i][0]);L=math.dist(m[i],m[i+1])/2;D=math.dist(m[i+1],m[i+2] if i+2<len(m) else m[1])/2;c=u.minimum_rotated_rectangle.centroid;F=lambda x,y:(c.x+math.cos(a)*x-math.sin(a)*y,c.y+math.sin(a)*x+math.cos(a)*y);inn=u.buffer(-2.2)
    kit={'snow':((('logs','rack','logs','sled','snowheap','bench','logs'),'踩实的雪地，柴堆得比人高。谁家的柴先用完，隔壁就先借。'),(('pine','snowheap','fire','bench','pine','lantern','sledge'),'雪地中间留一个火塘，冬天夜里大家围着烤土豆。'),(('jars','barrel','crate','woodcan','logs','pine','snowheap'),'腌菜缸埋在雪里，插一根红筷子做记号。')),
     'sand':((('jars','rug','palm','stall','jars','rug_b','palm'),'地毯洗好铺在沙地上晒，晒到傍晚自己就卷起来了。'),(('palm','pumpwell','camel','trough','palm','hay','jars'),'骆驼歇脚的院子，水槽先给骆驼，再给人。'),(('pot','potstack','jars','fire','pot','palm','barrel'),'陶罐按大小排着晾，最小的那排是孩子捏的。')),
     'sea':((('netrack','net','fishbox','ropecoil','netrack','buoy','bench'),'网晾在木架上，补网的人坐在下面听收音机。'),(('boat','lumber','paintpots','oars','boat','sawhorse','crate'),'小船翻过来刷漆，颜色由孩子投票。'),(('round','bench','table','greens','round','fishtable','flowerbed'),'几棵海边耐风的树，树下杀鱼，猫在排队。'))}[reg][n%3]
    AR.append(dict(k={'snow':'snowlot','sand':'court_d','sea':'yard'}[reg],g=u.buffer(-1.5).buffer(1.2,quad_segs=3),t={'snow':'屋后的柴场' if n%3!=1 else '烤火的空地','sand':('晒毯子的院子','骆驼院','晾陶罐的院子')[n%3],'sea':('补网的空地','修船的空地','树下的空地')[n%3]}[reg],d=kit[1],yd=1));w=LineString([F(-L,-D*.1),F(L,D*.1)]).buffer(1.2,cap_style=2).intersection(u)
    q=0
    for ix in range(-int(L//6.5),int(L//6.5)+1):
        for iy in range(-int(D//6),int(D//6)+1):
            h=(ix*7+iy*11+n*3)%13;p=F(ix*6.5+(h%5-2)*.5,iy*6+(h%3-1)*.8)
            if h>7 or w.distance(Point(p))<1.8 or not inn.contains(Point(p)): continue
            PT.append((kit[0][h%7],*p,a+(h%4)*(math.pi/2 if h%2 else .15),.95));q+=1
    _yn['yards '+reg]+=1
def _common9(U,town,lanes):
    town=_REG9.get(town,town)
    if town in('snow','sand','sea'):
        for n,u in enumerate(U):
            if u.area>90: _region9(u,town,n+int(u.centroid.x)//50)
        return
    for u in U:
        if u.area<70: continue
        m=list(u.minimum_rotated_rectangle.exterior.coords);a=math.atan2(m[1][1]-m[0][1],m[1][0]-m[0][0]);inn=u.buffer(-1.6);big=u.area>420;c=u.representative_point();num9=0
        AR.append(dict(k='garden' if big else 'park',g=u,a=a,t='街坊的公用菜园' if big else '街坊的小绿地',d='整个街区的人一起种，谁家做饭缺葱都来这里拔。' if big else '几棵树，一张长椅。',yd=1));R_=max(math.dist(m[0],m[1]),math.dist(m[1],m[2]))/2;cx,cy=u.minimum_rotated_rectangle.centroid.coords[0]
        kd=(int(abs(c.x)*3+abs(c.y)*7)//11)%4 if u.area<2600 else 3
        if town=='星川': kd=4
        if town=='椰风村': kd=1
        A9=AR[-1];ca,sa=math.cos(a),math.sin(a);G9=lambda x_,y_:(cx+ca*x_-sa*y_,cy+sa*x_+ca*y_);WD=min(math.dist(m[0],m[1]),math.dist(m[1],m[2]))/2 or 1;L9=R_
        if math.dist(m[0],m[1])<math.dist(m[1],m[2]): a+=math.pi/2;ca,sa=math.cos(a),math.sin(a);G9=lambda x_,y_:(cx+ca*x_-sa*y_,cy+sa*x_+ca*y_)
        ok9=lambda p,r=1.:inn.contains(Point(p)) and not any(Point(p).distance(l)<2.4+r for l in lanes)
        def way9(q,w=1.1):
            for z in _parts9(LineString([G9(*t) for t in q]).buffer(w,cap_style=2).intersection(u)):
                if z.area>4: AR.append(dict(k='pkwalk',g=z,pri=2.3))
        if not big:
            for iu in range(-int(R_//4),int(R_//4)+1):
                for iv in range(-int(R_//3),int(R_//3)+1):
                    p=G9(iu*4.2,iv*2.6)
                    if ok9(p) and (iu*7+iv*5)%9==0: PT.append((('orange_t','round','palm' if town=='椰风村' else 'redmaple' if town in('枫林城','鹿鸣原') else 'round')[(iu+iv)%3],*p,iu,.8))
        elif kd in(0,3):                          # plots of single families: a path through the middle, hedges between, every plot sown differently
            if kd==3: A9['k']='grass_p' if 0 else 'garden'
            way9([(-L9,0),(L9,0)]);n9=max(2,int(2*L9/10.5));st=2*L9/n9
            A9['t'],A9['d']='几家人分着种的园子','中间一条小路，每块地插着一根写名字的木牌。种得最好的那块，牌子上只写着「谢谢」。'
            for i9 in range(n9):
                for sd in(1,-1):
                    x0=-L9+i9*st;h9=(i9*5+(sd>0)*3+int(c.x))%6;mid9=G9(x0+st/2,sd*(WD*.55+.6))
                    z=Polygon([G9(x0+.7,sd*1.8),G9(x0+st-.7,sd*1.8),G9(x0+st-.7,sd*(WD-.6)),G9(x0+.7,sd*(WD-.6))]).intersection(u.buffer(-1.))
                    z=max(_parts9(z),key=lambda q:q.area,default=None)
                    if z is None or z.area<22 or any(z.distance(l)<2.2 for l in lanes): continue
                    if i9: 
                        e9=LineString([G9(x0,sd*2),G9(x0,sd*(WD-.5))]).intersection(u)
                        if e9.geom_type=='LineString' and e9.length>3: LN.append(dict(k='hedge',l=e9))
                    if h9 in(0,1,4): AR.append(dict(k={0:'veg',1:'flower',4:'herb'}[h9],g=z.buffer(-.4),a=a+(math.pi/2 if i9%2 else 0),pri=2.6))
                    elif h9==2:
                        for q9 in range(5):
                            p=G9(x0+2+(q9%2)*(st-4),sd*(3.2+q9//2*3.6)); ok9(p) and z.contains(Point(p)) and PT.append(('orange_t',*p,q9,.7))
                    elif h9==3:
                        b9=G9(x0+st/2,sd*max(3.6,WD-3.2));bb=affinity.rotate(box(b9[0]-1.6,b9[1]-1.3,b9[0]+1.6,b9[1]+1.3),a,use_radians=True)
                        if u.contains(bb): BL.append(dict(parts=[(*b9,3.2,2.6,a,'gable','#8b7d68')],k='shed',n=None,a=None,h=1,g=bb,use='放锄头和水壶的小棚'))
                        for q9 in range(4): p=G9(x0+2+q9%2*(st-4),sd*(3+q9//2*2.4)); ok9(p) and PT.append(('greens',*p,a,.8))
                    else:
                        for q9 in range(6): p=G9(x0+2+q9%3*(st-4)/2,sd*(3+q9//3*3)); ok9(p) and PT.append((('blooms','flowerbed','greens')[q9%3],*p,a,.8))
        elif kd==1:                                # an orchard in the grass
            tr=('palm','palm','orange_t') if town=='椰风村' else ('sakura','orange_t','round') if town=='樱花小镇' else ('orange_t','round','orange_t')
            A9.update(k='park',t='街坊的椰子园' if town=='椰风村' else '街坊的果园',d='果子熟了，先敲三下竹筒，再一起摘。');way9([(-L9,-WD*.3),(0,WD*.15),(L9,-WD*.2)])
            for iu in range(-int(L9//6.4),int(L9//6.4)+1):
                for iv in range(-int(WD//6),int(WD//6)+1):
                    p=G9(iu*6.4+(iv%2)*3.2,iv*6+(iu*7%3-1)*.6)
                    if ok9(p,2) and abs(iv*6+WD*.1)>2.6: PT.append((tr[(iu*3+iv)%3],*p,iu+iv,.72+.09*((iu+iv*2)%3)))
            for x_ in(-L9*.4,L9*.4): p=G9(x_,WD*.5); ok9(p) and PT.append(('bench',*p,a,.9))
        elif kd==2:                                # drying ground and a place to play
            A9.update(k='park',t='街坊的晒场',d='晴天晒被子，晚上晒月亮。孩子在被子中间捉迷藏。');way9([(-L9,0),(L9,0)])
            for i9 in range(-int(L9//7),int(L9//7)+1):
                p=G9(i9*7,WD*.45);q9=G9(i9*7,-WD*.5)
                ok9(p,1.5) and PT.append((('cloth','orange_t','round','swing','bench','table','sandpit')[i9%7],*p,a,.9));ok9(q9,1.5) and PT.append((('round','table','flowerbed','bench','orange_t','rug' if 0 else 'greens','round')[i9%7],*q9,a,.85))
        else:                                      # in the big city: paving, bicycles, planters, a tree or two
            A9.update(k='court',t='楼后的小广场',d='白天停单车和送货的小车，晚上有人把椅子搬出来吃面。');way9([(-L9,0),(L9,0)],1.6)
            for i9 in range(-int(L9//4.4),int(L9//4.4)+1):
                for sd in(1,-1):
                    p=G9(i9*4.4,sd*max(2.8,WD*.55)); ok9(p,1.2) and PT.append((('planter','bike','bike','ginkgo','bench','pottedtree','vending','bikerack')[(i9*3+(sd>0)*5)%8],*p,a+(math.pi/2 if (i9*3+(sd>0)*5)%8 in(1,2) else 0),.9))
        PT.append(('well' if big and town!='星川' else 'bench',c.x,c.y,a,.9));_yn['kitchen gardens' if big else 'small greens']+=1
_pt5={l['t']:(l['x'],l['y']) for l in W['labels'] if l['c'] in('town','place','ham')};_rr5=[r for r in RD if r['c'] in CAR and not r.get('tn')];_fr5=[b for b in BL if b.get('a')];_F5=STRtree([b['g'].representative_point() for b in _fr5])
_SOFT5={'meadow','urban','green','pasture','longgrass','knoll','lawn','glade','heath'};_oa5=[a for a in AR if a['k'] not in _SOFT5 and a['g'].area<60000];_O5=STRtree([b['g'].buffer(2.6) for b in BL]+[a['g'].buffer(.8) for a in _oa5]+[r['l'].buffer(r['w']/2+(3.2 if r['c'] in CAR else 1.2)) for r in RD if r['c']!='ghost' and not r.get('tn')]+[r['l'].buffer(7) for r in W['rails']]+[g.buffer(3) for g in WG]+[l['l'].buffer(5 if l['k'] in('adobewall','wall','wall2') else 1) for l in LN if l['k'] in('whitewall','lowwall','fence','hedge','wall','stonewall','mudwall','adobewall','wall2','brook','ditch','canal')]);_big=0
_wet5=[a for a in AR if a['k'] in('reedbed','marsh','bog')]
def _cut5(u):                                            # nothing larger than some gardens side by side, with a way between them
    if u.area<1500: return [u]
    m=list(u.minimum_rotated_rectangle.exterior.coords);e=max(((math.dist(m[i],m[i+1]),i) for i in(0,1)));a,b=m[e[1]],m[e[1]+1];c=u.minimum_rotated_rectangle.centroid;t=math.atan2(b[1]-a[1],b[0]-a[0])+math.pi/2;R=2*e[0];k=.44+.12*((int(c.x)+int(c.y))%7)/6;q=(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k);z=LineString([(q[0]-math.cos(t)*0-math.cos(t)*R,q[1]-math.sin(t)*R),(q[0]+math.cos(t)*R,q[1]+math.sin(t)*R)])
    # the cut runs across the middle of the longest side
    x=u.difference(z.buffer(1.7));return [v for p in _parts9(x) for v in _cut5(p)] if x.area<u.area-5 else [u]
_J5=[];_yn5=[];FLD5={'wheat','veg','farm','paddy','paddyg','terr1','hayfield','bean','vine'}
for g in _pz5(unary_union([r['l'] for r in _rr5])):
    if not 1500<g.area<130000 or len(_F5.query(g,predicate='contains'))<6: continue
    f=g.difference(unary_union([_O5.geometries[i] for i in _O5.query(g,predicate='intersects')]));f=f.buffer(-4.5).buffer(4.5)
    U=[u for u in _parts9(f) if u.area>330]
    if not U or sum(u.area for u in U)<700: continue
    c=g.centroid;town=min(_pt5,key=lambda k:math.dist(_pt5[k],(c.x,c.y)))
    if any(a['g'].intersection(g).area>.3*g.area for a in _wet5 if a['g'].distance(g)<1): continue
    V=[v for u in U for v in _cut5(u) if v.area>150]
    _J5.append((V,town));_yn['blocks']+=1;_yn['square metres']+=int(sum(v.area for v in V))
# blocks whose streets do not close the ring, but whose houses do
_h5=[b['g'] for b in BL if b['g'].area>25];_sh5=unary_union([g.buffer(10,quad_segs=2) for g in _h5]+[r['l'].buffer(4,quad_segs=2) for r in _rr5]);_had5=STRtree([v for V,_ in _J5 for v in V] or [Point(0,0)])
for p in _parts9(_sh5):
    for i in p.interiors:
        g=Polygon(i).buffer(9)
        if not 700<g.area<60000 or len(_F5.query(g.buffer(16),predicate='contains'))<7: continue
        f=g.difference(unary_union([_O5.geometries[k] for k in _O5.query(g,predicate='intersects')]));f=f.buffer(-4.5).buffer(4.5)
        U=[u for u in _parts9(f) if u.area>330 and not any(_had5.geometries[k].intersection(u).area>20 for k in _had5.query(u,predicate='intersects'))]
        if not U or sum(u.area for u in U)<500: continue
        c=g.centroid;town=min(_pt5,key=lambda k:math.dist(_pt5[k],(c.x,c.y)))
        if any(a['g'].intersection(g).area>.3*g.area for a in _wet5 if a['g'].distance(g)<1) or any(a['k'] in FLD5 and a['g'].intersection(g).area>.3*g.area for a in _oa5): continue
        V=[v for u in U for v in _cut5(u) if v.area>150];_J5.append((V,town));_yn['blocks closed by houses']+=1;_yn['square metres']+=int(sum(v.area for v in V));_yn5.append((round(c.x),round(c.y),round(sum(v.area for v in V))))
if _J5:
    _v5=STRtree([v.buffer(-.5) for V,_ in _J5 for v in V]);_xy=shapely.points([(p[1],p[2]) for p in PT]);_in=set(_v5.query(_xy,predicate='within')[0].tolist());PT[:]=[p for i,p in enumerate(PT) if i not in _in or p[0] in('lamp','bench')]
    for V,t_ in _J5: _common9(V,t_,[])
print('open middles',dict(_yn),_yn5,flush=True)
