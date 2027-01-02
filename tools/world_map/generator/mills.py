# windmills along the crest, grass instead of trees, a path beside them with a short branch to every door
_mr=rng_(909);KN=[]
def millhill(name,crest,step,rows,desc,lv,seed,knoll):
    c=LineString(smooth(crest,10));K=c.buffer(knoll,cap_style=1).simplify(3);K=Polygon([(x+9*math.sin(x*.05+y*.03),y+9*math.sin(y*.06)) for x,y in K.segmentize(18).exterior.coords]).buffer(0).difference(unary_union([r['l'].buffer(9) for r in roads if r['l'].intersects(K)]));K=max(getattr(K,'geoms',[K]),key=lambda g:g.area);K=K.intersection(LAND.buffer(-18));area('knoll',K);KN.append(K);RES.append(K)
    P=lambda s,o:(lambda q,a,b:off(q.x,q.y,math.atan2(b.y-a.y,b.x-a.x),0,o))(c.interpolate(s),c.interpolate(max(0,s-3)),c.interpolate(min(c.length,s+3)))
    walk=LineString(smooth([P(s,-27+5*math.sin(s*.05)) for s in np.arange(0,c.length+1,24)],5));roads.append(dict(c='path',n=name+'步道' if lv==2 else None,l=walk,w=2.2,isl=2,br=[],tn=[]));M=[]
    for o,g_,s0 in rows:
        s=s0;i=0
        while s<c.length-6:
            q=P(s,o+_mr.uniform(-6,6))
            if K.buffer(-8).contains(Point(q)) and all(math.dist(q,m)>31 for m in M) and walk.distance(Point(q))>14:
                z=_mr.choice((1.1,1.35,1.6,1.9)) if o==0 else _mr.choice((.95,1.15,1.3));pt(_mr.choice(('windmill','windmill','windmill_b','windmill_c')) if o==0 else _mr.choice(('windmill_b','windmill_c','windmill')),*q,.35+_mr.uniform(-.22,.22),z);M.append(q)
                e=walk.interpolate(walk.project(Point(q)));d=e.distance(Point(q));l=LineString([(e.x,e.y),(q[0]+(e.x-q[0])*4.2*z/d,q[1]+(e.y-q[1])*4.2*z/d)])
                if d<70 and all(l.distance(Point(m))>8 for m in M[:-1]): roads.append(dict(c='path',n=None,l=l,w=1.3,isl=2,br=[],tn=[]))
            s+=g_*_mr.uniform(.82,1.25)
    print(name,'mills',len(M));wayto(*walk.coords[0],900,2.4)
    def put(s,o,w,d,k,use,col,roof='gable'):
        for ds in range(0,int(c.length),9):
            q=P(min(c.length,s+ds),o)
            if all(math.dist(q,m)>17+w/2 for m in M) and walk.distance(Point(q))>w/2+4 and LAND.buffer(-12).contains(Point(q)) and not OCC.hit(rect(*q,w+4,d+4,.2)): bld([(*q,w,d,.35,roof,col)],k)['use']=use;return q
    q=put(c.length*.25,-46,14,9,'ware','磨坊','#e9dcc0')
    if q: pt('cart',q[0]+11,q[1]+5,.4);[pt('barrel',q[0]-9,q[1]+i*2.4) for i in range(3)]
    q=put(c.length*.7,-44,10,8,'hut','看风车的人住的小屋','#c9a45c','thatch')
    e=walk.interpolate(walk.length*.52);k=walk.interpolate(walk.length*.52+3);t=math.atan2(k.y-e.y,k.x-e.x);v=off(e.x,e.y,t,0,-9);area('deck',rect(*v,16,10,t),a=t);[pt('bench',*off(*v,t,a,-1),t) for a in(-5,0,5)];poi('wind',name,*v,desc,lv);pois[-1]['set']=1
    for _ in range(22):
        s=_mr.uniform(0,c.length);q=P(s,_mr.uniform(-60,75))
        if K.buffer(-6).contains(Point(q)) and all(math.dist(q,m)>9 for m in M): pt('sheep',*q,_mr.uniform(0,6),1)
    pts[:]=[p for p in pts if not(p[0] in('palm','round') and K.contains(Point(p[1],p[2])))]
millhill('风车山',[(x-13404,y+750) for x,y in((19878,13886),(19855,13961),(19808,14034),(19776,14096),(19766,14148),(19732,14202),(19676,14252))],37,((0,37,8),(46,48,20),(88,60,60)),'山脊正对着海风，大大小小的风车排成几行。没有风的日子，它们也会转。',2,1,112)
millhill('东风车坡',[(x-13404,y+750) for x,y in((20636,14016),(20662,14072),(20686,14124),(20730,14166),(20792,14202))],40,((0,40,10),(42,52,30)),'岛上最老的几座风车在这里，磨椰子粉，也抽井水。',1,2,82)
road_index()
