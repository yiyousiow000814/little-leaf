# three places where an old magic still works by itself. The map stops at the mist (exec'd in civic.py)
LOST=[]
def lost(n,x,y,R,r,a,d,ent,ok):
    """mist with a radius r near (x,y); the way in leaves the nearest path, goes into the mist and comes out beside itself"""
    best=None
    for i in range(-int(R/60),int(R/60)+1):
        for j in range(-int(R/60),int(R/60)+1):
            X,Y_=x+i*60,y+j*60;p=Point(X,Y_)
            if math.hypot(i,j)*60>R or not LAND.contains(p.buffer(r*1.15)) or not ok(X,Y_): continue
            g=p.buffer(r)
            if any(b_['g'].intersects(g) for b_ in [blds[k] for k in _bs9.query(g)]) or any(q['l'].distance(p)<r*1.05 for q in rails if q['n']) or any(z['l'].intersects(g) for z in [_ar9[k] for k in _ra9.query(g)]) or any(l[0].distance(p)<r*.9 for l in RIVL): continue
            c=math.hypot(i,j)
            if best is None or c<best[0]: best=(c,X,Y_)
    if best is None: print('LOST no room',n);return
    _,X,Y_=best;rn=rng_(int(X+Y_));H_=[(X+r*(1+.16*math.sin(3*t+X)+.11*math.sin(5*t+Y_))*math.cos(t)*1.12,Y_+r*(1+.13*math.sin(2*t+Y_)+.1*math.sin(4*t+X))*math.sin(t)*.92) for t in np.arange(0,6.28,.2)];M=Polygon(smooth(H_,4,True)).buffer(0)
    areas.append(dict(k='mist',g=M,a=0,pri=30));CLEAR.append(Point(X,Y_).buffer(r*.3))
    z=min((q for q in roads if q['c'] in('path','trail','lane','rural','street','track') and not q.get('tn') and q['l'].length>40),key=lambda q:q['l'].distance(Point(X,Y_)));q=z['l'].interpolate(z['l'].project(Point(X,Y_)));t=math.atan2(q.y-Y_,q.x-X)
    E_=(X+r*1.18*math.cos(t),Y_+r*1.18*math.sin(t))
    try: l=route([(q.x,q.y),E_],Hq,Ct,.16,120,1.,1);l=[(q.x,q.y)]+list(l.coords)[1:-1]+[E_]
    except Exception: l=[(q.x,q.y),E_]
    roads.append(dict(c='trail',n=None,l=LineString(l),w=3.,br=[],tn=[],isl=2));f=lambda u,v:(X+r*(u*math.cos(t)-v*math.sin(t)),Y_+r*(u*math.sin(t)+v*math.cos(t)))
    roads.append(dict(c='trail',n=None,l=LineString(smooth([E_,f(.95,.12),f(.62,.36),f(.2,.42),f(-.14,.18),f(-.05,-.22),f(.32,-.4),f(.66,-.3),f(.94,-.1),E_],8)),w=3.,br=[],tn=[],isl=2))
    for u,v,k,s_ in a: pts.append((k,*f(u,v),rn.uniform(0,6),s_))
    pts.append(('stele',*f(1.26,.07),t,1));pois.append(dict(i='mist',n=n,x=E_[0],y=E_[1],d=d,lv=1,set=1));LOST.append(dict(名=n,入口=[round(E_[0]),round(E_[1])],雾的大小=round(r*2),怎么进去=ent));print('lost',n,round(X),round(Y_),'path',round(LineString(l).length))
_bs9=STRtree([b['g'] for b in blds]);_ar9=[r for r in roads if r['c']!='ghost'];_ra9=STRtree([r['l'] for r in _ar9])
_L=lambda k,n,R:[(R*math.cos(i*2.4)*math.sqrt((i+.5)/n),R*math.sin(i*2.4)*math.sqrt((i+.5)/n),k,1.1) for i in range(n)]
lost('旧光谷',1900,4300,1500,190,_L('glowlamp',13,.62)+[(-.3,.05,'greattree',.12),(.1,.0,'archway',1.2)],'路走进雾里，走着走着又回到这块石头前面。住在附近的精灵说，里面的灯没有油，也没有人点，可是一直亮着。长老不许大家数有几盏。','没有人说得清。进去过的人都说自己没有找路，是在想别的事情',lambda X,Y_:X<4400 and 2600<Y_<6400)
lost('听雪坳',12350,2050,1500,170,_L('glowlamp',8,.55)+[(-.2,.1,'bs_snow',1),(.15,-.1,'snowheap',1.4)],'末班车的司机说，雪夜里这边看得见一排窗户，窗户里是暖的，屋顶上没有烟囱。早上来看，只有自己的脚印，绕了一圈。','只有下雪的晚上，而且要是真的没有地方可去的人',lambda X,Y_:hz(X,Y_)>90)
lost('回头坡',22650,6250,1300,160,_L('glowlamp',7,.5)+[(-.1,-.05,'well',1.3),(.2,.15,'lantern',1.2)],'上坡的人会在同一棵树下遇见自己刚放的石头。坡后面有一口井，水永远是热的，底下没有火。雾泉的水每年凉半度，它一点也没有凉。','听说要倒着走。也有人倒着走了一个下午，回到了旅馆',lambda X,Y_:X>21500 and Y_<7600)
json.dump(dict(说明='这三个地方的灯和水都靠失传的魔法，不用电。魔法是整片地方落下来时一起带来的，自己在动，没有人会用；要用魔法，还是只有 café 里可以。',地图='只画到雾的边上，雾里面不标路。做场景时，走进雾里的人会从入口旁边走出来。',地方=LOST),open('/tmp/h/lost.json','w'),ensure_ascii=False,indent=1)
