# 云影水坝 and 滑雪坡, drawn from how they work (exec'd in build2.py in place of the old lines)
from shapely.ops import substring as _ss
def tag9(t,x,y,z=None): labels.append(dict(c='part',t=t,x=x,y=y,**({'z':z} if z else {})))
def wavy(g,A,L,seed): 
    r=rng_(seed);ph=[r.uniform(0,6) for _ in range(3)];e=g.exterior;n=max(12,int(e.length/4));P=[]
    for i in range(n):
        s=e.length*i/n;p,q=e.interpolate(s),e.interpolate((s+3)%e.length);t=math.atan2(q.y-p.y,q.x-p.x);o=A*(math.sin(s/L*6.28+ph[0])+.6*math.sin(s/L*13.1+ph[1])+.4*math.sin(s/L*29+ph[2]))/2;P.append((p.x-math.sin(t)*o,p.y+math.cos(t)*o))
    return Polygon(P).buffer(0)
# ================================================================ the dam
# frame: origin where the river leaves the lake, a to the east along the dam, b down the river
DX,DY=9089.5,4392.2;DA=.10
D=lambda a,b:off(DX,DY,DA,a,b)
AX=LineString(smooth([D(-88,32),D(-62,14),D(-32,1),D(0,-5),D(32,-1),D(62,12),D(92,35)],10))
def arc(o0,o1,s0=0,s1=None):          # a band along the dam between two offsets (down the river is positive)
    l=AX if s1 is None else LineString([AX.interpolate(s) for s in np.arange(s0,s1+.1,2)]);P=[];Q=[]
    n=int(l.length/3)
    for i in range(n+1):
        p,q=l.interpolate(i/n,normalized=True),l.interpolate(min(1,i/n+.01),normalized=True);q=q if i<n else p;t=math.atan2(q.y-p.y,q.x-p.x) if i<n else t;P.append((p.x-math.sin(t)*o0,p.y+math.cos(t)*o0));Q.append((p.x-math.sin(t)*o1,p.y+math.cos(t)*o1))
    return Polygon(P+Q[::-1]).buffer(0)
# the hollow behind the dam is filled with a grassed bank on both sides, so no lake is left below it
bankL=Polygon([D(-88,30),D(-60,14),D(-30,3),D(-24,20),D(-30,44),D(-62,52),D(-96,50)]);bankR=Polygon([D(26,2),D(60,13),D(94,37),D(96,58),D(58,52),D(30,46),D(23,20)])
for i,g in enumerate((bankL,bankR)): area('damgrass',Polygon(smooth(list(g.exterior.coords)[:-1],5,True)).buffer(0),pri=5)
L=AX.length;m=L/2
area('damgrass',arc(4,20),pri=5);area('dam',arc(-4.4,5),n='云影水坝');area('chute',arc(4.8,19,m-19,m+19),pri=6);area('foam',Polygon(smooth([D(-17,15),D(17,15),D(20,27),D(14,42),D(2,47),D(-13,42),D(-20,28)],6,True)).buffer(0),pri=6)
lines.append(dict(k='damcrest',l=LineString(list(AX.coords))))
for i in range(6): p=AX.interpolate(m-17.5+i*7);pt('damgate',p.x,p.y,DA,1)
[pt('lamp',*[(AX.interpolate(s).x,AX.interpolate(s).y)][0]) for s in np.arange(16,L-8,26)]
# training walls hold the white water, then gravel bars narrow the river
for sd in(-1,1): lines.append(dict(k='lowwall',l=LineString(smooth([D(sd*20,8),D(sd*22,24),D(sd*20,46)],5))))
_rv=max(RIVS,key=lambda g:g.area)
for sd,(b0,b1) in((-1,(56,150)),(1,(80,190))):
    P=[]
    for b in range(b0,b1,10):
        s=LineString([D(-90,b),D(90,b)]).intersection(_rv)
        if s.is_empty: continue
        s=max(getattr(s,'geoms',[s]),key=lambda z:z.length);e=max(s.coords,key=lambda c:sd*((c[0]-DX)*math.cos(DA)+(c[1]-DY)*math.sin(DA)));w=11*math.sin(math.pi*(b-b0+4)/(b1-b0+4));P.append((e,(e[0]-sd*w,e[1])))
    if len(P)>3: area('gravelbar',Polygon([a for a,_ in P]+[c for _,c in P][::-1]).buffer(0).buffer(1.2),pri=5)
# the power house: water comes down a pipe, goes through the turbines and back to the river
ph=D(-46,52);area('court',rect(*D(-46,56),46,30,DA),a=DA,pri=6);bld([(*ph,26,13,DA,'gable','#8f9aa0'),(*off(*ph,DA,-15,1),8,9,DA,'flat','#b9b2a4')],'ware','发电站',None,2)['use']='三台水轮机，平常只开两台'
lines.append(dict(k='pipe',l=LineString(smooth([D(-38,5),D(-41,24),D(-42,45)],6))));lines.append(dict(k='pipe',l=LineString(smooth([D(-33,4),D(-36,24),D(-37,45)],6))));area('water',LineString(smooth([D(-38,58),D(-32,68),D(-22,74),D(-12,82)],6)).buffer(2.6,cap_style=2),pri=6.2)
pt('fueltank',*D(-64,60),DA,.8);pt('transformer',*D(-62,50),DA,1);pt('transformer',*D(-62,54.5),DA,1)
bld([(*D(66,24),9,7,DA+.3,'hip','#a9553f')],'house')['use']='看水位的小屋';pt('bench',*D(74,30),.4);pt('signpost',*D(-86,38))
RES+=[arc(-6,22).buffer(3),bankL.buffer(3),bankR.buffer(3),rect(*D(-46,56),50,36,DA)]
poi('dam','云影水坝',*D(0,-1),'拱面朝着湖水，水越推它越紧。它拦住云影湖，也给整座岛供电。',1)
r=min((r for r in roads if r['c'] in('hw','rural','street')),key=lambda r:r['l'].distance(Point(D(-100,40))));q=r['l'].interpolate(r['l'].project(Point(D(-150,60))))
try: _l=list(route([(q.x,q.y),D(-104,44)],Hq,Ct,.12,60,1.,1).coords)[1:-1]
except Exception: _l=[]
r['l']=_ss(r['l'],0,r['l'].project(q)) if r['l'].project(q)>r['l'].length/2 else _ss(r['l'],r['l'].project(q),r['l'].length);roads.append(dict(c='rural',n='水坝路',l=LineString(smooth([(q.x,q.y)]+_l[::3]+[D(-104,44),D(-92,35),D(-88,32)],5)),w=4.6,isl=1,br=[],tn=[],fp=1));roads.append(dict(c='path',n=None,l=LineString(smooth([D(-104,45),D(-86,56),D(-70,58)],5)),w=3,isl=2,br=[],tn=[],fp=1))
# the footpath over the river below used to stand in the way of the water: it crosses on the crest instead
_w=smooth([D(-150,62),D(-190,86)],2);lines.append(dict(k='power',l=LineString([D(-62,52),D(-110,84),(q.x-10,q.y+26)]+[(p.x+16,p.y+16) for p in[r['l'].interpolate(r['l'].project(q)-s) for s in range(120,int(r['l'].project(q)),120)]])))
for t,a,b in(('坝顶路',-58,9),('泄洪闸',0,-9),('消力池',0,34),('发电站',-46,50),('引水管',-42,26),('尾水渠',-24,78),('看水位的小屋',66,22)): tag9(t,*D(a,b))
# ================================================================ the ski hill
from shapely.ops import substring as _ss
_sk=rng_(262)
def run(P,W,seed,n,col,deg):
    l=LineString(smooth(P,9));N=int(l.length/6);A=[];B=[]
    for i in range(N+1):
        t=i/N;p=l.interpolate(t,normalized=True);q=l.interpolate(min(1,t+.01),normalized=True) if i<N else p;a=math.atan2(q.y-p.y,q.x-p.x) if i<N else a;w=(W[0]+(W[1]-W[0])*t)/2*(1+.18*math.sin(i*.31+seed)+.12*math.sin(i*.83+seed*2));v=(W[0]+(W[1]-W[0])*t)/2*(1+.18*math.sin(i*.37+seed*3)+.12*math.sin(i*.71+seed));A.append((p.x-math.sin(a)*w,p.y+math.cos(a)*w));B.append((p.x+math.sin(a)*v,p.y-math.cos(a)*v))
    g=Polygon(A+B[::-1]).buffer(2).buffer(-2);g=max(getattr(g,'geoms',[g]),key=lambda u:u.area)
    for sd,E in((1,A),(-1,B)):
        for i in range(4,len(E)-3,7): pt('stake_'+col,*E[i],0,1)
    for z in range(3):                                  # curved tracks, wide turns on the easy runs and short ones on the steep one
        am=(4.5,6.5,3)['gbr'.index(col)];wl=(46,34,20)['gbr'.index(col)];T=[]
        s=_sk.uniform(8,30)
        while s<l.length-14: p=l.interpolate(s);q=l.interpolate(s+2);a=math.atan2(q.y-p.y,q.x-p.x);o=am*math.sin(s/wl*6.28+z*2.1)+(z-1)*4;T.append((p.x-math.sin(a)*o,p.y+math.cos(a)*o));s+=3
        lines.append(dict(k='skitrack',l=LineString(T)))
        for s in _sk.sample(range(6,len(T)-6),2): x,y=T[s];x2,y2=T[s+1];pt('skier',x,y,math.atan2(y2-y,x2-x),1)
    c=l.interpolate(.42,normalized=True);tag9(n+' · '+deg,c.x,c.y,1.6);return g,l
TOP=(10872,2388);BASE=(11034,2934)
G1,l1=run([(10876,2392),(10950,2432),(11040,2492),(11092,2570),(11060,2652),(11088,2734),(11066,2816),(11046,2912)],(24,34),1,'松影道','g','初级')
G2,l2=run([(10874,2394),(10906,2468),(10966,2556),(10992,2646),(10968,2738),(11002,2828),(11032,2910)],(26,34),2,'长哨道','b','中级')
G3,l3=run([(10868,2392),(10846,2476),(10862,2576),(10898,2676),(10914,2768),(10968,2850),(11018,2912)],(18,26),3,'老鹰道','r','高级')
G4=wavy(Polygon(smooth([(10944,2874),(10968,2868),(11004,2912),(11016,2948),(10984,2956),(10954,2916)],6,True)),3,40,7);plz=wavy(Polygon(smooth([(10992,2912),(11040,2898),(11080,2908),(11090,2950),(11050,2974),(11000,2966)],6,True)),4,60,9);top=wavy(Point(TOP).buffer(24),4,50,3)
PS=unary_union([G1,G2,G3,G4,plz,top]).buffer(3).buffer(-3);PS=Polygon(PS.exterior,[i for i in PS.interiors if Polygon(i).area>500]);area('piste',PS);RES.append(PS.buffer(3));tag9('雪兔坡 · 儿童',10982,2912,1.6)
lines.append(dict(k='lift',l=LineString([(11024,2926),(10884,2398)]),n='chair'));lines.append(dict(k='lift',l=LineString([(11004,2944),(10962,2888)]),n='tow'))
for (x,y),n,z in(((11027,2937),'吊椅站',1),((10881,2387),'山顶站',1)): bld([(x,y,9,7,-1.31,'gable','#5f7f93')],'chalet')['use']=n;tag9(n,x,y+7)
# at the foot: tickets and hire, a warm room with a stove, racks, the first-aid sledge, a groomer in its shed
bld([(11066,2922,18,10,.12,'gable','#b7664e'),(11079,2925,8,8,.12,'gable','#b7664e')],'chalet','滑雪小屋',None,2)['use']='买票，也出租滑雪板和雪鞋';bld([(11064,2952,15,11,.12,'gable','#8b5a3f')],'chalet','热汤暖房',None,2)['use']='中间有一个大火炉，湿手套可以挂在上面烤'
bld([(11098,2938,9,7,.12,'gable','#8f9aa0')],'shed')['use']='压雪车的车库';pt('groomer',11088,2934,.2,1);[pt('skirack',11054+i*4,2930,.12,1) for i in range(3)];pt('sled',11046,2948,.3);pt('sled',11048,2951,.5);pt('fire',11050,2960,0,.8);pt('bench',11046,2963,.5);pt('bench',11055,2963,-.5);pt('board',11046,2926,.1);pt('flag',11042,2918)
lines.append(dict(k='safenet',l=LineString(smooth([(10990,2912),(11010,2930),(11018,2950)],5))));lines.append(dict(k='safenet',l=LineString(smooth([(10834,2470),(10846,2560),(10878,2660)],6))));lines.append(dict(k='safenet',l=LineString(smooth([(11106,2560),(11080,2652),(11104,2730)],6))))
for l,s0 in((l2,.3),(l3,.55)):
    for i in range(7): p=l.interpolate(s0+i*.035,normalized=True);pt('gate_r' if i%2 else 'gate_b',p.x+(3 if i%2 else -3),p.y,0,1)
poi('ski','滑雪坡',11034,2912,'从村里搭谷口缆车过来，再换吊椅上山。三条雪道，绿的绕远路，红的直着下来。',1)
# how people get here: a cable car over the ravine from 松灯巷, and a winding road for the shuttle and the groomer
CV=(11352,2806);bld([(CV[0]-4,CV[1],14,10,.1,'gable','#8f6f5a')],'chalet','谷口缆车站',None,2)['use']='过了峡谷就是滑雪坡';bld([(11106,2918,13,9,.35,'gable','#8f6f5a')],'chalet')['use']='缆车的滑雪坡站';lines.append(dict(k='cable',l=LineString([(CV[0]-10,CV[1]),(11111,2916)])));poi('cable','谷口缆车站',CV[0]-4,CV[1],'往滑雪坡，六分钟一趟。',2);RES.append(Point(CV).buffer(12))
q=min((r['l'].interpolate(r['l'].project(Point(CV))) for r in roads if r['c'] in('lane','street','main')),key=lambda z:z.distance(Point(CV)));roads.append(dict(c='lane',n=None,l=LineString([(q.x,q.y),(CV[0]+4,CV[1]+3)]),w=4,isl=2,br=[],tn=[],fp=1))
r=min((r for r in roads if r['n']=='炉火街'),key=lambda r:r['l'].distance(Point(11444,2983)));q=r['l'].interpolate(r['l'].project(Point(11446,3365)))
try: _l=list(route([(q.x,q.y),(11104,2968)],Hq,Ct,.10,90,1.,1).coords)[1:-1];roads.append(dict(c='rural',n='滑雪坡路',l=LineString(smooth([(q.x,q.y)]+_l[::3]+[(11104,2968),(11082,2966),(11074,2962)],5)),w=5,isl=1,br=[],tn=[]));print('ski road',round(roads[-1]['l'].length))
except Exception as e: print('ski road',e)
area('snowlot',rect(11096,2979,30,13,.1),a=.1);[pt('car2',11088+i*5,2978,1.67) for i in range(3)];pt('van',11104,2980,1.67);pt('signpost',11096,2968)
