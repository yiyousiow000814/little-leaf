# bare grounds get what their name promises; yards get a way in. exec'd at the end of sitefix7.py
_n8=collections.Counter()
def _spot(g,step,inset=4):                               # a slanted grid inside a ground
    R=g.minimum_rotated_rectangle;m=list(R.exterior.coords);a=math.atan2(m[1][1]-m[0][1],m[1][0]-m[0][0]);c=g.centroid;r=math.dist(m[0],m[2])/2;h=g.buffer(-inset);o=[]
    for i in range(-int(r//step),int(r//step)+1):
        for j in range(-int(r//step),int(r//step)+1):
            x=c.x+math.cos(a)*i*step-math.sin(a)*j*step;y=c.y+math.sin(a)*i*step+math.cos(a)*j*step
            if h.contains(Point(x,y)): o.append((i,j,x,y))
    return a,o
def _free8(x,y,r): P=Point(x,y);return all(b['g'].distance(P)>r for b in BL if abs(b['g'].centroid.x-x)<40) and all(q['l'].distance(P)>q['w']/2+r for q in RD if q['l'].distance(P)<30)
def _mead(x,y): return min((a for a in AR if a['k']=='meadow' and a['g'].geom_type=='Polygon' and a['g'].area<20000),key=lambda a:a['g'].distance(Point(x,y)))
for no,(x,y,nm,tr) in {265:(7820,5192,'蜂箱园','round'),385:(3075,7790,'蜂房园','pine')}.items():
    @fix(no)
    def _(x=x,y=y,tr=tr,no=no):                          # hives in short rows facing the morning sun, flowers between, a hut for the honey press, a low hedge round it
        g=_mead(x,y)['g'];a,S=_spot(g,5.2,7);c=g.centroid;h=g.buffer(-2.2)
        bx_,by_=max(((q[2],q[3]) for q in S if _free8(q[2],q[3],6)),key=lambda q:math.dist(q,(c.x,c.y))*(1 if q[1]<c.y else .4));bl(bx_,by_,8,5.6,a,'gable','#8a6a48','shed',None,'摇蜜的小屋，门口总有人舔手指');nopt(Point(bx_,by_).buffer(6))
        for i,j,u,v in S:
            if math.dist((u,v),(bx_,by_))<9 or not _free8(u,v,1.2): continue
            t=(i+3*(no==385))%6
            if j%3==0 and t in(0,1,2): pt('hive',u,v,a,1.);_n8['hives']+=1
            elif j%3==1 and (i*5+j)%4: pt(('blooms','flowerbed','blooms')[(i+j)%3],u,v,i*.7,.9)
            elif j%3==2 and (i*7+j*3)%11==0: pt(tr,u,v,i,.8)
        for k,e in enumerate(h.exterior.coords[:-1]) if no==385 else []: k%3==0 and pt('bush',*e,k,.8)
        if no==265: LN.append(dict(k='fence',l=LineString(h.exterior.coords).difference(unary_union([q['l'].buffer(3) for q in RD if q['l'].distance(g)<1]+[Point(0,0)])))) if not any(q['l'].intersects(h) for q in RD if q['l'].distance(g)<1) else None
@fix(264)
def _():                                                  # the village green: a goal at either end, benches under the trees, the pole for the May ribbons
    m=_mead(7615,5010);g=m['g'];c=g.centroid;R=list(g.minimum_rotated_rectangle.exterior.coords);a=math.atan2(R[1][1]-R[0][1],R[1][0]-R[0][0])
    if math.dist(R[0],R[1])<math.dist(R[1],R[2]): a+=math.pi/2
    F=_loc((c.x,c.y),a,1);ar('playground' if 0 else 'grass_p',Polygon([F(-21,-12),F(21,-12),F(21,12),F(-21,12)]),t='桥头村的草场',d='下午踢球，夏天晚上放露天电影。球门是木匠用旧门框改的。',pri=2.2)
    for u in(-21,21): pt('goal',*F(u,0),a+(math.pi if u>0 else 0),1.)
    for i in range(12):
        t=i/12*2*math.pi;p=(c.x+(g.exterior.distance(c)-3)*math.cos(t),c.y+(g.exterior.distance(c)-3)*math.sin(t));q=g.buffer(-3.2).exterior;p=q.interpolate(i/12,normalized=True);_free8(p.x,p.y,2) and pt(('round','bench','orange_t')[i%3],p.x,p.y,a if i%3==1 else i,.85)
    joinup(g,c='path',w=3.,limit=120)
@fix(326)
def _(): joinup(min((a for a in AR if a['k']=='court_d' and a['g'].distance(Point(15010,6780))<5),key=lambda a:a['g'].area)['g'],c='lane',w=5.,limit=120)
@fix(379)
def _(): joinup(yardat('yard',3645,7580),c='lane',w=5.5,limit=160,n='锯木场路')
@fix(346)
def _():                                                  # the road for the timber lorries goes on through the gate
    y=yardat('yard',6000,7325);E=[(Point(r['l'].coords[e]).distance(y),r,e) for r in RD if r['c'] in CAR for e in(0,-1) if Point(r['l'].coords[e]).distance(y)<30];d,r,e=min(E,key=lambda q:q[0]);p=Point(r['l'].coords[e])
    for b in [b for b in BL if b['g'].distance(LineString([p,shapely.shortest_line(p,y).coords[1]]))<3.5 and b['g'].area<160]: BL.remove(b)
    q=shapely.shortest_line(p,y.buffer(-9)).coords[1];r['l']=LineString(([q]+list(r['l'].coords)) if e==0 else list(r['l'].coords)+[q])
    for z in [z for z in RD if z['c'] in('path','walk') and z['l'].length<25 and z['l'].distance(p)<8]: RD.remove(z)
@fix(418)
def _():                                                  # the way goes round the tea yard, and the second yard is laid out by another hand
    for P in(Point(11290,8430),):
        z=min((a for a in AR if a['k'] in('gravelc','court_d','yard','court','step') and 300<a['g'].area<9000),key=lambda a:a['g'].distance(P));g=z['g'].buffer(3.4)
        for r in [r for r in RD if r['c'] in('path','track') and r['l'].intersection(z['g']).length>12]:
            i=r['l'].intersection(g);s=sorted(r['l'].project(Point(q)) for l in getattr(i,'geoms',[i]) if l.geom_type=='LineString' for q in(l.coords[0],l.coords[-1]))
            if len(s)<2 or s[0]<4 or s[-1]>r['l'].length-4: continue
            A,B=r['l'].interpolate(s[0]),r['l'].interpolate(s[-1]);x=LineString(g.exterior.coords);u,v=x.project(A),x.project(B);w1=substring(x,min(u,v),max(u,v));w2=LineString(list(substring(x,max(u,v),x.length).coords)+list(substring(x,0,min(u,v)).coords)[1:]);w=min((w1,w2),key=lambda l:l.length)+0 if 0 else min((w1,w2),key=lambda l:l.length)
            w=list(w.coords);w=w if Point(w[0]).distance(A)<Point(w[-1]).distance(A) else w[::-1];r['l']=LineString(list(substring(r['l'],0,s[0]).coords)+w[1:-1]+list(substring(r['l'],s[-1],r['l'].length).coords));_n8['way led round the yard']+=1
@fix(3001)
def _():                                                  # 眠风 was the home of the great magicians: every house there stands square to its street
    R=[r for r in RD if r['c'] in('main','street','lane') and r['l'].centroid.x>20000];T=STRtree([r['l'] for r in R]);H=[b for b in BL if b['g'].centroid.x>20000];B=STRtree([b['g'] for b in H]);G=[b['g'] for b in H]
    for i,b in enumerate(H):
        if not b.get('a') or b['g'].area>420: continue
        c=b['g'].centroid;l=R[T.nearest(c)]['l'];s=l.project(c)
        if not 6<s<l.length-6 or l.distance(c)>32: continue
        u,v=l.interpolate(s-5),l.interpolate(s+5);t=math.atan2(v.y-u.y,v.x-u.x);d=((t-b['parts'][0][4]+math.pi/4)%(math.pi/2))-math.pi/4
        if abs(d)<.1: continue
        _n8['askew on 眠风']+=1
        for f in(1,.93,.86):
            g=affinity.scale(affinity.rotate(b['g'],d,origin=c,use_radians=True),f,f,origin=c)
            if any(j!=i and G[j].intersection(g).area>G[j].intersection(b['g']).area+.3 for j in B.query(g)) or any(R[j]['l'].distance(g)<R[j]['w']/2+(R[j].get('sw') or 0) for j in T.query(g.buffer(9))): continue
            q=[]
            for p in b['parts']:
                x,y=p[0]-c.x,p[1]-c.y;q.append((c.x+f*(x*math.cos(d)-y*math.sin(d)),c.y+f*(x*math.sin(d)+y*math.cos(d)),p[2]*f,p[3]*f,p[4]+d,*p[5:]))
            b['parts']=q;b['g']=G[i]=g;_n8['set square']+=1;break
print('sitefix8',len(_fx),dict(_n8),flush=True)
exec(open('/tmp/h/sitefix9.py').read())
