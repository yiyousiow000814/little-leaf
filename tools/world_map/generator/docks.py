# everything that stands in the sea: every harbour has its own shape (exec'd before villages.py)
_kr_=rng_(5150)
def dock(n,arms,boats=(),kind='pier',extra=()):       # arms: (points (a along the shore, b out to sea), half width)
    if n not in DOCK: return
    h0,ux,uy,kd=DOCK[n];t=math.atan2(uy,ux)-math.pi/2;F=lambda a,b:off(*h0,t,a,b)
    def edge(a):
        k=0
        while k<90 and LAND.contains(Point(F(a,k))) and not WP.contains(Point(F(a,k))): k+=2
        return k
    k0=edge(arms[0][0][0][0]);G=unary_union([LineString(smooth([F(a,b+k0) for a,b in p],6) if len(p)>2 and w<3 else [F(a,b+k0) for a,b in p]).buffer(w,cap_style=2,join_style=2) for p,w in arms]).buffer(.4,join_style=2).buffer(-.4,join_style=2)
    for g in getattr(G,'geoms',[G]): area(kind,g,a=t)
    for a,b,r,s in boats: 
        q=F(a,b+k0)
        if not LAND.contains(Point(q)): pt('boat',*q,t+r,s)
    for f in extra: f(lambda a,b:F(a,b+k0),t)
def _shed(a,b,w,d,col,use,roof='gable'): return lambda F,t:bld([(*F(a,b),w,d,t,roof,col)],'ware').__setitem__('use',use)
def _pt(k,a,b,r=0,s=1): return lambda F,t:pt(k,*F(a,b),t+r,s)
dock('渡口村',[([(0,-6),(0,9)],3)],[(7,8,1.5,.7)])
dock('西湾村',[([(0,-7),(2,30),(-3,64)],3.2),([(-3,60),(-27,66)],2.4),([(1,24),(15,27)],1.6)],[(9,46,1.6,1.7),(-16,58,.1,1.2),(20,20,1.2,.7)],extra=[_pt('crane',-2,50,0,.9)])
dock('石滩',[([(0,-6),(3,10),(-2,22),(5,34)],1.7)],[(11,28,1.2,.6)],extra=[_pt('boat',-22,-13,2.2,.8),_pt('boat',-31,-15,1.9,.65),_pt('boat',24,-12,1.1,.7)])
dock('北角渔港',[([(0,-7),(0,58)],3.4),([(0,20),(-30,20)],2),([(0,40),(-22,40)],2),([(0,56),(26,56)],2.6),([(0,30),(17,30)],1.7)],[(-15,27,0,1),(-24,13,3.1,.8),(-13,47,.1,1.1),(16,48,0,1.3),(10,24,3.1,.7)],extra=[_shed(0,48,5,9,'#5f93ab','称鱼的小棚')])
dock('极光湾',[([(0,-7),(0,20)],2)],[])
dock('东望港',[([(-34,-8),(-38,34),(-22,60),(10,62)],3.6),([(34,-8),(40,30),(34,46)],3.6),([(-37,24),(-22,26)],1.5),([(38,20),(24,18)],1.5)],[(-20,38,.4,.9),(4,50,.1,1.2),(20,28,1.9,.8),(-6,24,1.1,.7)],'mole',[_pt('lamp',10,62,0,2),_pt('lamp',34,46,0,2)])
dock('盐湾',[([(-8,-7),(-8,12)],9),([(-8,10),(-14,52)],2.2),([(-26,50),(-4,54)],2.4)],[(-24,42,1.5,.7),(3,44,1.7,.8)],extra=[_pt('crate',-12,4),_pt('crate',-6,2),_pt('crate',-9,7)])
dock('椰影岛',[([(0,-6),(6,18),(-6,34),(4,56)],1.8),([(4,54),(18,60)],3)],[(16,50,.8,.8),(-12,40,2.2,.55),(12,24,1.7,.5)],extra=[_shed(18,60,6,6,'#d9b56e','等船的草棚','thatch')])
dock('贝壳岛',[([(0,-6),(-4,18),(-20,34),(-44,40)],1.9),([(-42,36),(-50,48)],3.4)],[(-34,48,.3,.8),(-12,18,2.4,.5),(8,14,1.4,.5)],extra=[_pt('umbrella',-46,42)])
dock('南角',[([(0,-6),(0,22)],2.8),([(0,20),(-22,48)],2.1),([(0,20),(26,40)],2.1)],[(-20,34,2.2,.9),(-8,48,2.2,.8),(12,42,.7,.9),(26,28,.7,.7)],extra=[_pt('net',0,12,1.57,.6)])
dock('潮见村',[([(0,-6),(0,14)],1.7),([(-1.7,14),(16,14)],1.7),([(16,12.3),(16,34)],1.7),([(17.7,34),(-4,34)],1.7),([(-4,32.3),(-4,58)],1.7),([(-10,60),(4,60)],4)],[(10,48,1.5,.7),(-14,52,1.6,.6)],extra=[_shed(-3,60,6,6,'#6f7d86','看海苔的小屋','hip'),_pt('lantern',2,60)])
dock('长滩村',[([(0,-6),(0,46)],2.6),([(0,44),(-40,58)],2.2),([(0,24),(30,30)],1.8)],[(-22,42,.2,1.3),(10,40,1.6,.9),(-38,68,.1,1.5),(26,40,.2,.8)],extra=[_shed(-4,18,6,10,'#c0704f','称鱼和记账的棚子'),_pt('net',2,34,1.5,.7),_pt('crate',3,10)])
dock('鹭湾村',[([(0,-6),(-8,16),(6,38),(-2,62)],1.6)],[(8,54,1.4,.6),(-10,40,1.9,.7)],extra=[_pt('bench',-1,58),_pt('lamp',0,62)])
dock('风渡村',[([(-9,-7),(-9,50)],2.4),([(11,-7),(11,34)],2.4),([(-11,48),(-28,62)],2.8)],[(2,30,1.55,1),(22,24,1.6,.7),(-20,42,1.4,.8)],extra=[_shed(-9,8,7,8,'#5a5f66','候船的棚子','hip'),_pt('lantern',-9,48),_pt('lantern',11,33)])
# ---- 水上屋: a boardwalk that follows the bay, three arms, no two huts placed alike
P=PL['热带岛屿'];_W=lambda q:(P.x+q[0],P.y+q[1]);_wet=LAND.buffer(5);BAY=[]
_shore=[g for g in LAND.geoms if g.distance(Point(P.x,P.y))<5][0]
_mn=smooth([(120,130),(131,176),(158,218),(208,242),(262,252),(314,262),(350,252),(372,216),(378,196)],8)
_br=[smooth([(158,218),(140,254),(106,280),(84,318),(92,352)],8),smooth([(262,252),(272,296),(256,342),(212,372),(164,376)],8),smooth([(314,262),(342,296),(392,316),(434,306)],8),smooth([(256,342),(292,372),(322,410)],8)]
_wk=[(_mn,1.9)]+[(b,1.35) for b in _br];_u=unary_union([LineString([_W(q) for q in p]).buffer(w,cap_style=2) for p,w in _wk]+[Point(_W(q)).buffer(r) for q,r in(((262,252),8.5),((158,218),4.2),((256,342),5),((314,262),4))]);area('pier',_u)
road('path',None,[_W((120,97)),_W((122,114)),_W((120,133))],True,w=2.6);road('path',None,[_W((378,199)),_W((372,170)),_W((345,143))],True,w=2.4)
def whut(x,y,a,z):                          # a points from the walk out to the sea
    w,d={'s':(7,6.5),'m':(9,8),'l':(13,8.5)}[z];c=(x,y);g=rect(x,y,w+5,d+8,a-math.pi/2)
    if _wet.intersects(g) or any(b.intersects(g.buffer(2.5)) for b in BAY) or _u.intersects(rect(x,y,w+1,d+1,a-math.pi/2)): return False
    BAY.append(g);t=a-math.pi/2;area('deck',rect(*off(x,y,t,0,d/2+1.6),w+(3 if z!='s' else 0),4.6,t),a=t);area('deck',rect(x,y,w+1.6,d+1.6,t),a=t);pp=[(x,y,w,d,t,'thatch' if z!='l' else 'hip',_kr_.choice(('#c9a45c','#d9b56e','#b98f52','#6aa99b')))]
    if z=='l': pp.append((*off(x,y,t,-w*.25,-d*.55),w*.45,d*.5,t,'thatch',pp[0][6]))
    bld(pp,'hut')['use']={'s':'水上小屋','m':'水上屋','l':'一家人住的水上屋'}[z];sd=_kr_.choice((-1,1));pt('ladder',*off(x,y,t,sd*w*.3,d/2+5),t);r=_kr_.random()
    if r<.45: pt('umbrella',*off(x,y,t,-sd*w*.28,d/2+2),t,.8)
    if _kr_.random()<.42: pt('boat',*off(x,y,t,sd*(w/2+4),d/2),t+_kr_.uniform(1.1,2),_kr_.uniform(.35,.5))
    return True
nh=0
for bi,(p,st,seq) in enumerate(((_mn,70,'ms'),(_br[0],16,'smls'),(_br[1],20,'mslm'),(_br[2],14,'lsm'),(_br[3],14,'ms'))):
    l=LineString([_W(q) for q in p]);s=st;i=0
    while s<l.length-(70 if bi==0 else 0):
        a,b=l.interpolate(max(0,s-2)),l.interpolate(min(l.length,s+2));q=l.interpolate(s);t=math.atan2(b.y-a.y,b.x-a.x);end=s>l.length-15 and bi
        z=seq[i%len(seq)];i+=1;ok=False
        for sd in _kr_.sample((1,-1),2):
            o=_kr_.uniform(9,19);a_=t+sd*(math.pi/2+_kr_.uniform(-.35,.35));c=(q.x+o*math.cos(a_),q.y+o*math.sin(a_))
            if whut(*c,a_+_kr_.uniform(-.25,.25),z): area('pier',LineString([(q.x,q.y),c]).buffer(.8,cap_style=2));nh+=1;ok=True;break
        s+=_kr_.choice((11,16,19,27,34)) if ok else 6
print('water huts',nh)
bld([(*_W((262,252)),9,9,.4,'hip','#d2ac62')],'hut','听浪亭');[pt('bench',*_W((262+7*math.cos(a),252+7*math.sin(a))),a+1.57,.8) for a in(.6,2.2,3.8,5.4)]
area('deck',ell(*_W((158,378)),13,10,14));bld([(*_W((156,377)),13,9,.2,'thatch','#c9a45c')],'hut')['use']='水上的小食堂';[pt('umbrella',*_W((158+11*math.cos(a),378+8*math.sin(a))),0,.8) for a in(2.4,3.3,4.2)]
for i,(a,b,r1,r2,t) in enumerate(((36,372,34,13,-.5),(300,330,15,8,.3),(420,372,40,15,.25),(196,300,12,6,-.2))):  # sandbanks with a pale rim
    area('shoal',ell(*_W((a,b)),r1*1.7,r2*2.1,20,t,.1,i));area('sandbar',ell(*_W((a,b)),r1,r2,20,t,.14,i+5));BAY.append(ell(*_W((a,b)),r1*1.1,r2*1.2,12,t))
    if r1>30: [pt('palm',*_W((a+u,b+u*math.tan(t)*.8)),0,_kr_.uniform(.7,1.1)) for u in(-9,-3,5)];pt('boat',*_W((a+r1*.5,b-r2)),t+.3,.6);pt('shells',*_W((a+14,b+4)))
_c=0
for _ in range(900):
    a,b=_kr_.uniform(20,460),_kr_.uniform(200,470);q=_W((a,b));n_=math.sin(a*.045)+math.cos(b*.06+a*.02)
    if _c<85 and n_>.55 and not _wet.intersects(Point(q).buffer(5)) and not _u.buffer(3).contains(Point(q)) and not any(g.buffer(3).contains(Point(q)) for g in BAY): pt('coral',*q,_kr_.uniform(0,6),_kr_.uniform(.5,1.5));_c+=1
for a,b in((70,300),(230,410),(380,280),(330,460),(130,430)): pt('boat',*_W((a,b)),_kr_.uniform(0,6),_kr_.uniform(.5,1.1))
# ---- 椰风码头 and 樱花码头: a roof to wait under, steps down to the water, moorings
area('pier',LineString([_W((-88,356)),_W((-66,362)),_W((-62,378))]).buffer(1.6,cap_style=2));bld([(*_W((-96,412)),14,6,0,'thatch','#c9a45c')],'hut')['use']='等船的草棚';[pt('boat',*_W(q),r,z) for q,r,z in(((-55,372),1.5,.6),((-112,388),1.7,.7),((-68,352),.4,.5))]
P=PL['樱花小镇'];_y=P.ferry[1]-P.y+8;bld([(P.x-8,P.y+_y,12,5.5,0,'hip','#6f7d86')],'machiya')['use']='等船的亭子';area('pier',LineString([(P.x-20,P.y+_y+22),(P.x-42,P.y+_y+27),(P.x-46,P.y+_y+14)]).buffer(1.5,cap_style=2));[pt('boat',P.x+a,P.y+_y+b,r,z) for a,b,r,z in((-51,20,1.5,.7),(-36,18,.4,.5))];[pt('lantern',P.x-20+a,P.y+_y+b,0,1) for a,b in((-14,0),(-3,30),(3,30))]
road_index()
