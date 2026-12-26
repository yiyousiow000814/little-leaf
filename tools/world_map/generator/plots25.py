# houses that stood bare on the grass get their own piece of ground: a yard behind and beside them, shared out half way between neighbours, with a fence, a way to the door and things chosen for the house. exec'd by late26.py
import random as _r25,time as _t25
from shapely.geometry import Polygon,box,LineString,Point,MultiPolygon,MultiLineString
from shapely.ops import unary_union,nearest_points,linemerge
from shapely import STRtree
_n25=collections.Counter()
_WIDE25={'urban','zone','swath','grass','meadow','graze','longgrass','hayfield','mown','_nofall','lawnbig','moor','heath','mist','snowfield','fern','glacier','grass_p','clar','clar2','shoal','sandbar','gravel','knoll','oasis'}
_HAVE25={'court','court_d','garden','yard','jgarden','sandlot','gravelc','plaza','deck','lawn','asphalt','schoolyard'}
_TH25={'小叶镇':((9050,7000),1350,('hedge','fence','hedge','lowwall'),('round','orange_t','birch','round')),'海边小镇':((6700,11300),1000,('fence','hedge','fence'),('palm','orange_t','round','palm')),'东岔口':((10650,6800),420,('fence','hedge'),('round','orange_t','birch')),'落羽村':((6450,7000),420,('fence','hedge'),('round','birch','orange_t'))}
_KD25={'machiya':(('whitewall','fence','hedge'),('redmaple','jpine','round','sakura')),'gassho':(('fence','hedge'),('redmaple','round','jpine')),'stone':(('lowwall','fence','hedge'),('round','orange_t','birch')),'cabin':(('fence','fence','hedge'),('pine','birch','round')),'adobe':(('mudwall',),('palm','orange_t','palm')),'hut':(('hedge','fence'),('palm','orange_t','palm')),'house':(('fence','hedge','lowwall'),('round','orange_t','birch'))}
_LB25=[(l['t'],l['x'],l['y']) for l in W['labels'] if l['c'] in('town','place','village','dist')]
_ad25=[b['g'].centroid for b in BL if b['k']=='adobe'];_at25=STRtree(_ad25);_AD25=lambda c:len(_at25.query(c,predicate='dwithin',distance=70))>0
def _town25(c,k='house'):
    for n,(p,r,f,t) in _TH25.items():
        if math.dist(p,(c.x,c.y))<r and k=='house': return n,f,t
    n=min(_LB25,key=lambda l:math.dist(l[1:],(c.x,c.y)))
    if k not in _KD25 or n[0] in('精灵森林','云端城市','上环','中环','下环','忘归谷','雪山村庄','极光湾','白绒山','松灯一带','上坡') or 1400<c.x<4900 and 1000<c.y<5300: return None
    if k=='house' and (12800<c.x<15400 and 6900<c.y<8700 or n[0] in('井边里','市集里') and _AD25(c)): k='adobe'
    return (n[0],)+_KD25[k]
def _lm25(L): return linemerge(MultiLineString(L)) if len(L)>1 else (L[0] if L else LineString())
def plots25(limit=None):
    t0=_t25.time();pol=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>.5];lin=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>.6]
    HV=STRtree([a['g'] for a in AR if a['k'] in _HAVE25]);HG=[b['g'] for b in BL];HT=STRtree(HG)
    ob=[a['g'] for a in AR if a['k'] not in _WIDE25 and a['g'].area<60000]+[r['l'].buffer(r['w']/2+.7) for r in RD]+[r['l'].buffer(6) for r in W['rails'] if not r.get('tn')]+[g for g in W['surf']['f']]+[g for g in W['surf']['w']];OT=STRtree(ob)
    LT=STRtree([l['l'] for l in LN if l['k'] in('brook','ditch','canal','swale','hv','lift')] or [Point(0,0)]);LL=[l['l'] for l in LN if l['k'] in('brook','ditch','canal','swale','hv','lift')]
    ST_=[r for r in RD if r['c'] in('street','main','lane','hw','rural','alley','ped')];SL=STRtree([r['l'] for r in ST_]);PP=STRtree([Point(p[1:3]) for p in PT]);SOL=[p[0] not in('grate','roofgear','lamp') for p in PT]
    todo=[(i,b) for i,b in enumerate(BL) if b['k'] in _KD25 and b.get('parts') and not b.get('public') and not b.get('n') and _town25(b['g'].centroid,b['k']) and not len(HV.query(b['g'].buffer(.5),predicate='intersects'))];fen=[];made=[]
    for i,b in todo[:limit]:
        x,y,w,d,a=max(b['parts'],key=lambda p:p[2]*p[3])[:5];c=b['g'].centroid;name,FK,TR=_town25(c,b['k']);dry=b['k'] in('adobe','hut');jp=b['k'] in('machiya','gassho');U=(math.cos(a),math.sin(a));V=(-U[1],U[0]);R=_r25.Random(int(x*13+y*7))
        s=SL.query_nearest(c,max_distance=45);door=b.get('door')
        if not len(s) and not door: continue
        q=Point(door) if door else ST_[int(s[0])]['l'].interpolate(ST_[int(s[0])]['l'].project(c));dx,dy=q.x-x,q.y-y;pu,pv=dx*U[0]+dy*U[1],dx*V[0]+dy*V[1]
        if abs(pu)/w>abs(pv)/d: B_=(-math.copysign(U[0],pu),-math.copysign(U[1],pu)) if pu else U;B_=(-U[0]*math.copysign(1,pu),-U[1]*math.copysign(1,pu))
        else: B_=(-V[0]*math.copysign(1,pv),-V[1]*math.copysign(1,pv))
        A_=(-B_[1],B_[0]);co=[((p-x)*A_[0]+(r-y)*A_[1],(p-x)*B_[0]+(r-y)*B_[1]) for p,r in b['g'].exterior.coords] if b['g'].geom_type=='Polygon' else [(-w/2,-d/2),(w/2,d/2)]
        u0,u1,v0,v1=min(p[0] for p in co),max(p[0] for p in co),min(p[1] for p in co),max(p[1] for p in co);at=lambda u,v:(x+A_[0]*u+B_[0]*v,y+A_[1]*u+B_[1]*v)
        rc=lambda a0,a1,b0,b1:Polygon([at(a0,b0),at(a1,b0),at(a1,b1),at(a0,b1)]);side=R.uniform(3.5,6.5);g=rc(u0-side,u1+side,v0+.6,v1+R.uniform(9.5,14.5))
        for j in HT.query(g.buffer(2)):                       # half way to each neighbour
            j=int(j)
            if j==i or BL[j]['k'] in('shed',): continue
            n=HG[j];p,r=nearest_points(b['g'],n);e=p.distance(r)
            if e>30: continue
            if e<.4: k=((n.centroid.x-c.x)*A_[0]+(n.centroid.y-c.y)*A_[1],(n.centroid.x-c.x)*B_[0]+(n.centroid.y-c.y)*B_[1]);z=(A_ if abs(k[0])>=abs(k[1]) else B_);m=math.copysign(1,k[0] if abs(k[0])>=abs(k[1]) else k[1]);nx,ny=z[0]*m,z[1]*m
            else:
                nx,ny=(r.x-p.x)/e,(r.y-p.y)/e
                for z in(A_,B_):                               # boundaries run square to the house where they nearly do anyway
                    t=nx*z[0]+ny*z[1]
                    if abs(t)>.86: nx,ny=z[0]*math.copysign(1,t),z[1]*math.copysign(1,t);break
            mx,my=(p.x+r.x)/2,(p.y+r.y)/2;g=g.difference(Polygon([(mx-ny*80,my+nx*80),(mx+ny*80,my-nx*80),(mx+ny*80+nx*80,my-nx*80+ny*80),(mx-ny*80+nx*80,my+nx*80+ny*80)]))
            if g.is_empty: break
        if g.is_empty: _n25['no room']+=1;continue
        cut=unary_union([ob[int(j)].buffer(.25) for j in OT.query(g,predicate='intersects')]+[HG[int(j)].buffer(.1) for j in HT.query(g,predicate='intersects') if int(j)!=i]+([LL[int(j)].buffer(3) for j in LT.query(g,predicate='intersects')] if LL else []));g=g.difference(cut)
        g=g.union(b['g'].buffer(.05)).buffer(-1.1,join_style=2).buffer(1.1,join_style=2).difference(cut);ps=[p for p in pol(g) if p.distance(b['g'])<.1]
        if not ps: _n25['no room']+=1;continue
        g=max(ps,key=lambda p:p.area);g=Polygon(g.exterior).simplify(.15) if g.geom_type=='Polygon' else g;yd=g.difference(b['g'].buffer(.02))
        if yd.area<26: _n25['no room']+=1;continue
        fr=v0+1.2;back=g.difference(rc(-99,99,-99,v1+.4));bk=max(pol(back),key=lambda p:p.area) if pol(back) else None;f=_lm25(lin(g.exterior.difference(b['g'].buffer(.5)).difference(rc(-99,99,-99,fr))))
        kind=R.choice(FK);fen.append((kind,f));free=[yd.buffer(-.9)];pt=[]
        for j in PP.query(yd,predicate='intersects'):
            if SOL[int(j)]: free[0]=free[0].difference(Point(PT[int(j)][1:3]).buffer(1.6))
        def put(k,u,v,ro=0,z=.85,r=.9):
            p=at(u,v);k_=Point(p).buffer(r)
            if not free[0].contains(k_): return False
            free[0]=free[0].difference(k_);pt.append((k,p[0],p[1],math.atan2(A_[1],A_[0])+ro,z));return True
        def spot(k,r,z=.85,n=1,ro=0,where=None):
            m=0
            for _ in range(26):
                if m>=n: break
                x0,x1,y0,y1=(u0-side,u1+side,v0,v1+14) if where is None else where
                m+=put(k,R.uniform(x0,x1),R.uniform(y0,y1),ro,z,r)
            return m
        bw=(v1+1.4,v1+14);T=R.randrange(12);W_=u1-u0;D=(max((p[0]-x)*B_[0]+(p[1]-y)*B_[1] for p in bk.exterior.coords)-v1) if bk else 0;gd,tx='garden','种花的院子'
        if D<4.5 or not bk or bk.area<30: spot('pottedtree',.7,.8,2);spot('flowerbed',1.1,.75,1);gd,tx=R.choice((('garden','窄窄的一圈，种了几丛花'),('court','只够放单车和花盆的小院')));spot('bike',.9,.85,1)
        elif T in(0,1,2):                                      # kitchen garden: beds in rows square to the house
            n=0;vv=v1+2.6
            while vv<v1+D-1.2 and n<8:
                for uu in ((u0+1.5,u0+4.3) if T<2 else (u1-1.5,u1-4.3,u1-7.1)): n+=put('greens',uu,vv,0,.85,1.05)
                vv+=2.15
            spot('barrel',.5,.75);spot(R.choice(TR),2.2,.7,1,0,(u0-side,u1+side,*bw));spot('flowerbed',1.1,.8);spot('barrow',.8,.85);tx=R.choice(('自己种菜的院子','菜种得很整齐，水桶接着雨水','一半种菜，一半留给果树'))
        elif T==3: spot(TR[0],2.6,.8,1,0,(u0,u1,*bw));spot('swing',1.7,.85);spot('sandpit',1.4,.8);spot('bench',.9,.8);tx='孩子玩的院子，有秋千和沙坑'
        elif T==4: [spot(TR[k%len(TR)],2.1,.68) for k in range(4)];spot('table',1.2,.8);spot('ladder',.7,.8);tx='小果园，树下放着一张桌子'
        elif T==5: spot('cloth',1.6,.85,2,0,(u0,u1,*bw));spot('bench',.9,.8);spot('pottedtree',.6,.8,3);gd,tx='court','晒衣服的院子'
        elif T==6: spot('flowerbed',1.1,.85,4);spot('blooms',1.,.85,4);spot('bench',.9,.8);spot('birch' if 'birch' in TR else TR[0],2.1,.7);tx=R.choice(('种满花的院子','花从围栏边一直种到门口'))
        elif T==7: spot('hive',.7,.85,3);spot('blooms',1.,.85,4);spot(TR[0],2.3,.75);tx='养蜂的院子，花开得最早'
        elif T==8:
            p=at((u0+u1)/2+R.uniform(-1.5,1.5),v1+D*.55);r=min(2.6,D*.22,W_*.24);po=Polygon([(p[0]+math.cos(q*.35)*r*(1+.16*math.sin(2*q*.35+T)),p[1]+math.sin(q*.35)*r*.8*(1+.13*math.cos(3*q*.35))) for q in range(18)]).buffer(.3)
            if r>1.2 and free[0].contains(po): AR.append(dict(k='water',g=po,s=0,small=1));free[0]=free[0].difference(po.buffer(.6));spot('stone',.7,.7,3);spot('lily',.1,.6,0);tx='挖了一个小水塘，养着几条鱼'
            else: spot('stone',.7,.7,2);tx='放着几块石头的院子'
            spot(TR[1%len(TR)],2.2,.72);spot('bush',.9,.8,2);gd='jgarden'
        elif T==9: spot('crate',.6,.8,3);spot('barrel',.5,.8,2);spot('rack',1.1,.8);spot('table',1.2,.8);gd,tx='court','做木工的院子，刨花扫成一堆'
        elif T==10: spot('tableset',1.6,.85);spot(TR[0],2.5,.8);spot('pottedtree',.6,.85,3);spot('flowerbed',1.1,.8,2);tx='大树底下放着桌椅，傍晚全家在这里吃饭'
        else: spot(TR[0],2.5,.8,2);spot('bush',.9,.85,4);spot('bench',.9,.8);gd,tx=R.choice((('lawn','修得很短的草地'),('garden','草长得有点高，猫喜欢躲在里面')))
        if T%3==1 and D>7:                                     # a shed in a back corner
            for uu in(u1-1.6,u0+1.6):
                p=at(uu,v1+D-2.1);an=math.atan2(A_[1],A_[0]);z=Polygon([(p[0]+k*1.3*math.cos(an)-m*1.05*math.sin(an),p[1]+k*1.3*math.sin(an)+m*1.05*math.cos(an)) for k,m in((-1,-1),(1,-1),(1,1),(-1,1))])
                if free[0].buffer(.4).contains(z): BL.append(dict(parts=[(*p,2.6,2.1,an,'gable',R.choice(('#8b7d68','#7d6d58','#8f8a80')))],k='shed',n=None,a=None,h=1,g=z,use=R.choice(('工具棚','放单车的小棚','放花盆和铲子的小棚'))));_n25['sheds']+=1;break
        if dry and gd in('garden','court','lawn'): gd='sandlot' if b['k']=='hut' else 'court'
        if jp and gd in('garden','lawn') and T%2: gd='jgarden'
        nm=f"{b['a'][0]} {b['a'][1]} 号的院子" if b.get('a') else name+'人家的院子';AR.append(dict(k=gd,g=yd,a=math.atan2(A_[1],A_[0]),t=nm,d=tx+'。',yd=1));PT.extend(pt);_n25['yards']+=1;_n25['things']+=len(pt);made.append(yd)
        gap=rc(-.65,.65,v0-14,v0+.8).difference(b['g']).difference(cut);z=[p for p in pol(gap) if p.distance(b['g'])<.4 and p.area<12]                # the way from the street to the door
        if not door and z and not any(ob[int(j)].distance(z[0])<.01 and ob[int(j)].intersects(rc(-1.5,1.5,v0-3,v0)) for j in OT.query(rc(-1.5,1.5,v0-3,v0))): AR.append(dict(k='pkwalk',g=z[0],pri=2.3));_n25['ways to the door']+=1
    done=[]                                                    # one fence between two neighbours, not two
    FT=STRtree([f for k,f in fen]) if fen else None
    for i,(k,f) in enumerate(fen):
        nb=[fen[int(j)][1] for j in FT.query(f.buffer(.8)) if int(j)<i];g=f.difference(unary_union([q.buffer(.7) for q in nb])) if nb else f
        for q in lin(_lm25(lin(g))): LN.append(dict(k=k,l=q));_n25['fences']+=1
    _n25['seconds']=round(_t25.time()-t0);print('plots25',dict(_n25));return made
