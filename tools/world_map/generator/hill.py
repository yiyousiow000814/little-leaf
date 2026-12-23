# 白绒山 with its cable car from 雾泉乡, and the lake 雁来湖 (exec'd after backs.py)
_h=rng_(1000)
RW9=[(23200,6760,'雾泉缆车站','出了缆车站，往下走五分钟就是温泉街。',-1.5),(23270,6290,'半山站','从这里换第二段缆车，也可以沿着登山道自己走。',-1.45),(23168,5836,'白绒山顶站','全岛最高的站。风太大的日子不开，牌子上会写着：今天山想一个人待着。',-1.8)]
def _clear9(x,y,r=60):
    for q in sorted(((x+i*8,y+j*8) for i in range(-r//4,r//4+1) for j in range(-r//4,r//4+1)),key=lambda q:math.dist(q,(x,y))):
        g=Point(q).buffer(17)
        if not WP.intersects(g) and not any(b['g'].intersects(g) for b in blds if math.dist(b['parts'][0][:2],q)<60) and not any(r_['l'].distance(Point(q))<r_['w']/2+11 for r_ in roads if r_['c']!='trail') and not any(r_['l'].distance(Point(q))<22 for r_ in rails): return q
    print('NO CLEAR SPOT',x,y);return (x,y)
RW9=[(*_clear9(x,y,140 if i==0 else 60),n,d,a) for i,(x,y,n,d,a) in enumerate(RW9)]
for i,(x,y,n,d,a) in enumerate(RW9):
    area('gravelc',rect(x,y,30,24,a),a=a);bld([(x,y,17,12,a,('hip','gable','gable')[i],('#5a5f66','#7a6a5a','#8b3f35')[i]),(*off(x,y,a,0,8),10,6,a,'flat','#c9c1b2')],'chalet',n,None,2);poi('cable',n,x,y,d,2);pt('bench',*off(x,y,a,-12,8),a);pt('lamp',*off(x,y,a,12,9))
    if i<2: yardroad(x+16*math.cos(a),y+16*math.sin(a),500,'path')
lines.append(dict(k='cable',l=LineString([q[:2] for q in RW9])));lines.append(dict(k='cable',l=LineString([off(q[0],q[1],0,3.4,0) for q in RW9])))
X,Y=23150,5780;_ht=round(hz(X,Y));area('deck',rect(X+16,Y-10,20,11,.6),a=.6);area('gravelc',blob([(X-22,Y-14),(X+4,Y-20),(X+26,Y-6),(X+20,Y+16),(X-10,Y+18),(X-26,Y+4)]));bld([(X-6,Y-2,9,7,.3,'gable','#6b625a')],'cabin','白绒山小屋')['use']='只在夏天开门的避风屋';pt('rocks',X+8,Y-8);pt('flag',X-14,Y+8);poi('peak','白绒山',X,Y,f'海拔{_ht}米。只有山顶那一小片雪留到初夏，从远处看像一顶白绒帽。',2)
print('peak',_ht)
for u,v,n,d in((23240,6060,'听风小屋','登山的人在这里等天亮。热汤一碗，付钱随意。'),(23230,6500,'一里茶屋','开始爬以前最后一次喝到热茶。'),(23240,5330,'北坡小屋','从海边走上来，到这里刚好一半。')):
    r=min((r for r in roads if r['c']=='trail'),key=lambda r:r['l'].distance(Point(u,v)));q=r['l'].interpolate(r['l'].project(Point(u,v)));bld([(q.x+8,q.y+7,11,8,_h.uniform(0,.6),'gable',_h.choice(('#6e4f41','#7d6a52','#5f6b63')))],'cabin',n)['use']='山屋';pt('bench',q.x+1,q.y+6);pt('flag',q.x+14,q.y+2);poi('eye',n,q.x+8,q.y+7,d)
# the lake: a landing on the shore nearest to the road from 鹿鸣原, a path along the water, boats
_wl8=min(getattr(LAKES,'geoms',[LAKES]),key=lambda g:g.distance(Point(26720,10200)));_lx=_wl8.exterior
_r8=min((r for r in roads if r['c'] in('hw','rural','street','lane')),key=lambda r:r['l'].distance(_wl8));_e8=_lx.interpolate(_lx.project(_r8['l'].interpolate(_r8['l'].project(_wl8.centroid))));_s8=_lx.project(_e8);_x8,_y8=_e8.x,_e8.y
_n8=min(((_x8+math.cos(t)*10,_y8+math.sin(t)*10) for t in np.arange(0,6.28,.1)),key=lambda q:_wl8.centroid.distance(Point(q)) if _wl8.contains(Point(q)) else 9e9);_t8=math.atan2(_n8[1]-_y8,_n8[0]-_x8);f8=lambda a,b:off(_x8,_y8,_t8,b,a)          # a along the shore, b out over the water
c=[]
for d in range(-320,321,14):
    p,q=_lx.interpolate((_s8+d-6)%_lx.length),_lx.interpolate((_s8+d+6)%_lx.length);t=math.atan2(q.y-p.y,q.x-p.x);z=[off((p.x+q.x)/2,(p.y+q.y)/2,t,0,s*8) for s in(1,-1)];c.append(next((v for v in z if not _wl8.contains(Point(v))),z[0]))
roads.append(dict(c='path',n='雁来小径',l=LineString(smooth(c,3)),w=2.4,isl=2,fp=1,br=[],tn=[]))
for i,p in enumerate(c[2::4]): pt('bench',p[0],p[1],_h.uniform(0,3)) if i%2 else pt('lamp',p[0],p[1])
q=_r8['l'].interpolate(_r8['l'].project(Point(_x8,_y8)));roads.append(dict(c='path',n=None,l=LineString([(q.x,q.y),f8(0,-8)]),w=2.6,isl=2,fp=1,br=[],tn=[]))
area('deck',rect(*f8(0,10),32,4.2,_t8),a=_t8);area('deck',rect(*f8(0,25),5,22,_t8),a=_t8)
for i in range(4): pt('rowboat',*f8(-9+i*6,31),_t8,1)
bld([(*f8(17,-14),7,10,_t8+.05,'hip','#5a5f66')],'shop','雁来船屋')['use']='租船，天黑以后免费，只要答应慢慢划';poi('boat','雁来船屋',*f8(17,-14),'秋天雁群落在湖心，船要绕着它们慢慢划。',2)
