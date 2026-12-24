def ed(f,L):
    t=open(f).read()
    for a,b in L:
        assert a in t,(f,a[:70]); t=t.replace(a,b,1)
    open(f,'w').write(t)
t=open('terrain.py').read()
a=t.index("rep('land=MultiPolygon('");b=t.index("exec(src)\n",a)
t=t[:a]+"""SAK=[(9990,12350),(10110,11990),(10370,11690),(10650,11640),(10900,11570),(11400,11470),(12000,11440),(12500,11500),(12850,11740),(13030,12050),(13010,12330),(13050,12620),(12880,12960),(12560,13090),(12250,13230),(11700,13200),(11250,13280),(10800,13230),(10480,13120),(10180,12920),(10070,12640)]
rep('land=MultiPolygon(','isl=list(isl)[:-1]+[%r]     # the cherry-blossom island takes the place of a bare islet\\nland=MultiPolygon('%[(a/9,b/9) for a,b in SAK])
rep("Gw(1700,860,80,60)*.25","Gw(1700,860,80,60)*.25+Gw(1362,1330,34,26)*.24+Gw(1184,1386,20,22)*.09")
STREAM=[(12190,12090),(12120,12160),(12010,12225),(11880,12250),(11760,12240),(11580,12220),(11460,12205),(11336,12187),(11230,12153),(11118,12187),(10960,12196),(10800,12220),(10660,12250),(10480,12300),(10300,12340),(10120,12370),(9900,12390)]
rep("(wig(R7,1.5,10),.9),","(wig(R7,1.5,10),.9),(smooth(%r,10),.95),"%[(a/9,b/9) for a,b in STREAM])
"""+t[b:]
open('terrain.py','w').write(t)
ed('terrain.py',[("((1254,1385),66)","((1265,1362),50)"),("Gw(1254,1386,80,66)","Gw(1284,1373,150,74)")])
t=open('places.py').read()
a=t.index("_st=LineString(");b=t.index("av=P.road('main','花见大道'");t=t[:a]+"P.gate('S',-440,680);P.gate('W',-700,90);P.gate('N',290,-215)\n"+t[b:]
open('places.py','w').write(t)
ed('places.py',[("'樱花小镇',1276.7,1374.4","'樱花小镇',11560/9,12190/9"),("[(-438,505),(-436,480)","[(-440,680),(-436,480)"),("[(-640,40),(-600,30)","[(-700,90),(-600,30)"),("range(-700,-300,4)","range(-900,-300,4)"),
("P.st=(P.x-150,P.y+520,0)\n","""P.st=(P.x-150,P.y+520,0)
station(P,'千树樱站',1180,110,math.pi/2,80,1,'hip','#5f6b75',1,'下车就是上山看花的石阶。',18);station(P,'茶山站',-1090,-70,math.pi/2,80,-1,'hip','#5f6b75',1,'站台外面就是茶田。',18)
""")])
t=open('build.py').read()
a=t.index("SAKRAIL=[");b=t.index("roads_for_rail=",a)
t=t[:a]+"SAKRAIL=[(9560,10450),(9690,10760),(9860,11060),(10090,11360),(10260,11580)];SAKLOOP=[(10260,11580),(10390,11760),(10460,11920),(10470,12040),(10470,12120),(10470,12200),(10490,12360),(10580,12560),(10760,12690),(10960,12710),(11150,12710),(11410,12710),(11680,12710),(11950,12740),(12240,12790),(12500,12740),(12680,12590),(12740,12420),(12740,12300),(12740,12180),(12700,11990),(12560,11800),(12290,11690),(11900,11660),(11500,11700),(11150,11755),(10850,11800),(10600,11790),(10400,11700),(10260,11580)];"+t[b:]
a=t.index("_sk=[(_k.x");b=t.index("for i,(n,p,pl,e) in enumerate(roads_for_rail):   # passing")
t=t[:a]+"""for _n,_sk in(('跨海线',[(_k.x,_k.y),(_j.x,_j.y)]+SAKRAIL),('樱花环线',SAKLOOP)):     # one bridge, then a loop right round the island
    _l=LineString(smooth(_sk,10));_l=LineString([_l.interpolate(i/int(_l.length/12),normalized=True).coords[0] for i in range(int(_l.length/12)+1)]);_c=np.array(_l.coords);_g=ndi.gaussian_filter1d(_c,4,axis=0,mode='nearest');_g[0],_g[-1]=_c[0],_c[-1]
    r=dict(l=LineString(_g),w=4,n=_n,isl=1);structures(r,45,13,7)
    _hs=[Point(PL['樱花小镇'].x+a,PL['樱花小镇'].y+b).buffer(150) for a,b in((1180,110),(-1090,-70))]
    _sea=r['l'].difference(LAND.buffer(-14));_sea=[u for u in getattr(_sea,'geoms',[_sea]) if u.length>40];_su=unary_union(_sea).buffer(20);r['br']=[u for u in r['br'] if not u.intersects(_su) and not any(u.intersects(h_) for h_ in _hs)]+_sea;r['tn']=[u for u in r['tn'] if not u.intersects(_su) and not any(u.intersects(h_) for h_ in _hs)];rails.append(r);print(_n,'sea bridge',[round(u.length) for u in _sea])
"""+t[b:]
open('build.py','w').write(t)
ed('build.py',[(",('苔径口',240,700,'line','wood')",",('苔径口',240,700,'line','wood'),('潮见村',1202,1437,'harbour','sak'),('染井村',1360,1394,'green','sak')"),
("[TT(1660,1520),TT(1862,1590)]]","[TT(1660,1520),TT(1862,1590)],[G('樱花小镇','S'),h['潮见村']],[h['潮见村'],(11650,13030),(12100,12960),h['染井村']],[h['染井村'],(12860,12500),(12880,12080),(12700,11720),(12300,11590),(11950,11570),G('樱花小镇','N')],[G('樱花小镇','W'),(10560,12130),(10340,12420),(10420,12800),h['潮见村']]]")])
ed('build2.py',[("(8600,12380),(9500,11800),(10300,11660),(10950,11380)","(8600,12380),(9300,11780),(9900,11480),(10500,11400),(10950,11330)"),("[A,(A[0]+420,A[1]+500),(11800,11350),(_S[0]+60,_S[1]-150),_S]","[A,(A[0]+350,A[1]+400),(_S[0]+20,_S[1]-220),_S]"),
("LM={","LM={'潮见村':('渔市小栈','fish','涨潮的时候，能看见水里的鸟居。'),'染井村':('染布坊','ribbon','布在溪水里漂过，再挂到樱花树下晾干。'),"),
("('北角灯塔',655,96)","('花岬灯塔',1450,1398),('北角灯塔',655,96)"),
("x,y=spot(455,560);","""x,y=spot(1362,1330,120);bld([(x,y-8,18,13,0,'hip','#5f6b75')],'temple','眠风神社',None,2);bld([(x-20,y+4,9,14,0,'hip','#6f7d86')],'temple');area('court',rect(x,y+2,62,46,0));SHR=(x,y);RES.append(rect(x,y+2,66,50,0));poi('temple','眠风神社',x,y-8,'整座岛最高的地方，四月的时候山坡全是粉的。',2)
_q=(12716,12262);_st=LineString(smooth([(x,y+24),(x+60,y+90),(x+170,y+130),(x+290,y+190),_q],10));roads.append(dict(c='trail',n='千树樱石阶',l=_st,w=3,isl=2,br=[],tn=[]));[pt('torii',*(lambda p:(p.x,p.y))(_st.interpolate(d)),1.9,1) for d in range(14,int(_st.length)-20,34)]
for d in range(8,int(_st.length)-8,11):
    p=_st.interpolate(d);[pt('sakura',p.x+R_.uniform(-3,3),p.y+s_*R_.uniform(8,13),0,R_.uniform(.9,1.3)) for s_ in(-1,1)]
_c=min((g for g in coast),key=lambda g:g.distance(Point(11700,13200)));q=_c.interpolate(_c.project(Point(11760,13260)));pt('torii',q.x,q.y+52,0,3.2);poi('gate','海门',q.x,q.y+52,'退潮的时候可以走到它下面。',2);L_('浅葱滨',(q.x+190)/9,(q.y-40)/9,'dist',0);yardroad(q.x-20,q.y-30,700)
for i in range(8):
    for u in(-1,0): area('tea',affinity.translate(Polygon(smooth([(-62,i*14),(0,i*14-9),(62,i*14+4)],6)+smooth([(62,i*14+11),(0,i*14-2),(-62,i*14+7)],6)),10600,12290+u*230+(60 if u==0 else 0)),late=1)
x,y=10680,12410;bld([(x,y,18,12,.1,'hip','#8a5f63')],'machiya','制茶小屋',None,1);poi('leaf','茶山',x,y,'春天采第一批茶叶，剩下的留给店里做抹茶。',1);yardroad(x,y,500)
x,y=spot(455,560);""")])
ed('export.py',[("ty[(Yg>1160*9)&(Xg>1400*9)]=5","ty[(sak>.1)&(ga(12250,12000,430,340)+ga(11400,12200,620,400)<.35)&(rg<.7)]=1;ty[(Yg>1160*9)&(Xg>1400*9)&(sak<.1)]=5"),("+sak*.5","+sak*.42+ga(12250,12000,420,320)*.75")])
