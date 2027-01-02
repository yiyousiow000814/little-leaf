# Whole island: places + town + island roads/rails + hamlets + scenes + fields + vegetation -> world.pkl
from places import *
import numba as nb,heapq,time
t0=time.time();rnd=rng_(2024)
# ================================================================== 小叶镇
F=pickle.load(open('/tmp/h/full.pkl','rb'));OX,OY=7825,6360
tf=lambda g:affinity.translate(g,OX,OY)
TB=box(OX-10,OY-10,OX+2010,OY+1510)
hwt={'站前街':16,'环镇路':12};core=['早市街','匠人巷','旧楼巷','学堂坡','河岸路','灯火巷','公园路','林边小路']
TR=[]
for k,l in F['LS'].items():
    w=hwt.get(k,8.5 if k in('旧楼巷','林边小路','堤岸小路') else 11 if k not in core else 10);TR.append(road('main' if k in('站前街','环镇路','西大路','南桥路','新苗大街','东桥路','北站路') else 'street',k,list(tf(l).coords),False,w=w,town=1))
for l in F['minor']: TR.append(road('lane',None,list(tf(l).coords),False,w=5.6,town=1))
HWN=tf(F['hwy']);HWE=tf(F['hwE']);road('hw','环岛公路',list(HWN.coords),False,w=13,town=1);road('hw','东环公路',list(HWE.coords),False,w=12,town=1)
for p in [[(1716,596),(1772,520),(1791,440)],[(1745,590),(1800,650),(1812,740)],[(1880,590),(1815,520),(1794,440)],[(1864,590),(1822,650),(1816,740)]]: road('ramp',None,[(a+OX,b+OY) for a,b in p],w=5.5,town=1)
road('ghost','拾穗街（没有这条街）',list(tf(F['ph']).coords),False,w=9,town=1)
rails.append(dict(l=tf(F['rail']),w=4,n='小叶线',town=1))
_o=[c for c in tf(F['rail2']).coords if c[1]>7530]            # the old-town line has its own platform track, and leaves the main line north of the station
rails.append(dict(l=LineString(smooth([(9326.3,6900),(9327,6935),(9331,6972),(9338,7010),(9341.5,7050),(9341.5,7130),(9341.5,7210),(9339,7255),(9333,7300),(9327,7345),(9321.5,7400),(9320,7450),(9322,7500)],8)+_o),w=4,n='旧城线',town=1))
rails.append(dict(l=LineString(smooth([(9334.5,7290),(9341,7262),(9349,7228),(9352,7195),(9352,7120),(9352,7060),(9349.5,7015),(9341,6965),(9331,6915),(9327,6870)],8)),w=3.4,n=None,sd=1,town=1))
area('water',tf(F['brook'].difference(F['river'])));area('water',tf(F['pond']),n='叶心湖');area('water',tf(F['lake2']),n='林中湖')
bk=[(8585,6345),(8570,6180),(8620,5990),(8560,5800),(8640,5600),(8610,5420),(8680,5230)];area('water',unary_union([LineString(smooth(bk,8)[i:i+2]).buffer(5-i*.07) for i in range(48)]),n='')
area('park',tf(F['park']),n='叶心公园');_ring=next(r for r in roads if r['n']=='环镇路');_main=next(r for r in roads if r['n']=='站前街')
for _g in box(9263,7064,9311.4,7168).difference(unary_union([_ring['l'].buffer(6.6),_main['l'].buffer(8.6)])).geoms: area('court',_g,n='站前广场');area('plaza',tf(F['clock']),n='钟楼广场');area('yard',tf(F['school']));area('track',tf(F['field']),n='操场',a=-.12)
area('court',tf(F['market']));area('garden',tf(F['civic']));area('yard',tf(F['hosp']));area('cemetery',tf(F['grave']),n='镇墓园',a=.1);area('garden',tf(F['nurs']));area('camp',tf(F['camp']))
for p in [[(812,846),(870,860),(930,850),(975,880)],[(735,965),(775,1000),(850,1010),(920,990),(945,930),(930,850)],[(850,1010),(860,1055)],[(745,1040),(775,1000)]]: road('path',None,[(a+OX,b+OY) for a,b in p],w=3,town=1)
ADDR=json.load(open('/tmp/h/addr.json'));SHOP={'站前街':{5:'邮局',9:'修钟铺',11:'花店',12:'Little Leaf Café',13:'家具店',15:'裁缝铺',17:'照相馆',19:'理发店'},'早市街':{1:'面包店',4:'菜摊',6:'鱼铺',10:'杂货铺',12:'药铺'},'匠人巷':{1:'陶器铺',3:'木匠铺',5:'椅子铺',11:'锁匠铺',13:'旧书店',15:'乐器铺',19:'伞铺'},'灯火巷':{2:'点灯人小屋',10:'甜点房',12:'电台'},'河岸路':{11:'洗衣店'},'学堂坡':{1:'学校'}}
SI={'邮局':'mail','修钟铺':'clock','花店':'flower','家具店':'chair','裁缝铺':'thread','照相馆':'camera','理发店':'scissors','面包店':'bread','菜摊':'leaf','鱼铺':'fish','杂货铺':'basket','药铺':'cross','陶器铺':'pot','木匠铺':'hammer','椅子铺':'chair','锁匠铺':'key','旧书店':'book','乐器铺':'music','伞铺':'umbrella','点灯人小屋':'lamp','甜点房':'cake','电台':'radio','洗衣店':'drop'}
r2=rng_(31)
for b in F['B']:
    if b['name']=='小叶车站' or abs(b['p'].bounds[3]-b['p'].bounds[1]-120)<1: continue      # drawn by hand below
    g=tf(b['p']);c=list(g.exterior.coords);w,d=math.dist(c[0],c[1]),math.dist(c[1],c[2]);a=math.atan2(c[1][1]-c[0][1],c[1][0]-c[0][0]);z=b['zone'];m=g.centroid
    nm=b['name'] or None;ad=(b['st'],b['n']) if b['n'] else None;sh=SHOP.get(b['st'],{}).get(b['n']) if ad else None
    if sh=='学校': nm='学校';sh=None
    rf='flat' if z=='ind' and r2.random()<.3 else 'cone' if nm in('水塔','钟楼') else 'glass' if (nm=='温室' or b['col']=='#cfe6e2') else r2.choice(('gable','gable','gable','hip'))
    col=b['col'] or r2.choice(PALS['ind'] if z=='ind' else PALS['red']+PALS['mix']);pa=[(m.x,m.y,w,d,a,rf,col)]
    if z=='sub' and r2.random()<.35:
        q=rect(*off(m.x,m.y,a,w*.28*r2.choice((-1,1)),0)[:2],w*.36,d*1.35,a)
        pa.append((q.centroid.x,q.centroid.y,w*.36,d*1.35,a,rf,col))
    KN={'学校':'school','钟楼':'tower','镇公所':'public','图书馆':'public','医院':'hospital','温室':'greenhouse','水车磨坊':'public','水塔':'tower'}
    if b['col']=='#cfe6e2': nm='温室'
    if b['col']=='#6189ab': nm='学校'
    if b['col']=='#e8e4da': nm='医院'
    kd=KN.get(nm) or ('public' if sh else 'shop' if ad and ad[0]=='站前街' else None)
    B=bld(pa,kd or 'ware' if kd or z=='ind' else 'shed' if z=='shed' else 'house',nm or sh,ad,(3 if kd in('shop','school','hospital') else 4 if ad==('旧楼巷',1) else 2) if z=='core' else 1)
    B['town']=1
    if ad:
        q=ADDR.get(f"{ad[0]}|{ad[1]}")
        if q: B['who']=q
        if sh and sh in SI: poi(SI[sh],sh,m.x,m.y,f'{ad[0]} {ad[1]} 号',1)
        if sh and 'Café' in sh: poi('cafe','Little Leaf Café',m.x,m.y,'站前街 12 号。魔法只在这间店里有用。',3);pt('cafesign',m.x-14,m.y+15)
        if ad==('旧楼巷',1): B['n']='旧楼';B['k']='flats';poi('home','旧楼 1 号',m.x,m.y,'松饼、芝麻、海盐、小满和几位老房客住在这里。',2)
_ca=2.9736-math.pi;_sl=lambda u,v:off(8884.58,7133.74,_ca,13.08+u,v)      # the slit between the tailor's and the corner house: u across (0..3.3), v from the street inwards
_cr=_sl(2.0,-6.6)
for x,y,k,n,lv,d in [(1479,755,'train','小叶车站',2,'往雪山村庄、樱花小镇、海边小镇和旧城区。'),(1231,768,'clock','钟楼',2,''),(795,655,'school','学校',2,''),(655,625,'run','操场',1,''),(846,935,'tree','叶心公园',2,''),(1246,628,'market','早市集',2,''),(1012,500,'flag','镇公所和图书馆',1,''),(1306,372,'cross','医院',2,''),(480,335,'leaf','苗圃温室',1,''),(588,462,'drop','水塔',1,''),(700,1112,'grave','镇墓园',1,''),(905,1124,'gear','水车磨坊',1,''),(1190,1110,'anchor','河岸码头',1,''),(337,425,'tent','露营地',1,''),(1640,690,'factory','货场仓库',1,''),(_cr[0]-OX,_cr[1]-OY,'box','烂菜箱',2,'两栋房子中间的窄缝里，垃圾桶后面那一箱，一直没有人来换。')]: poi(k,n,x+OX,y+OY,d,lv)

pt('crate_rot',*_sl(2.0,-6.6),_ca+1.5708,1);[pt('bin',*_sl(u,v),0,z) for u,v,z in((.85,-9.3,1.05),(.8,-7.9,.95),(.85,-4.6,1.1),(2.4,-3.6,.9),(.8,-3.2,.95))];pt('fern',*_sl(2.6,1.5),0,.5);pt('fern',*_sl(.7,6),0,.6);area('court',Polygon([_sl(3.3,-11.8),_sl(25,-11.8),_sl(33.5,-13.2),_sl(32.5,-6),_sl(24.3,-3),_sl(24.3,-9.9),_sl(3.3,-9.9)]));pt('bench',*_sl(26.5,-8),_ca);pt('blooms',*_sl(28.8,-9.5),_ca,.8);pt('bike',*_sl(25.6,-5),_ca+1.57)     # the corner by the bins
[pt('stall',1246+OX+a*9-13,628+OY+b*9-9,1) for a in range(4) for b in range(3)];pt('fountain',9271.5,7142,0,1.2)
[pt('round',x,y,0,.8) for x,y in((9268,7072),(9276,7072),(9268,7084),(9268,7158),(9276,7158))];[pt('bench',x,y,1.57) for x,y in((9277,7135),(9277,7149),(9276.5,7078))];pt('lamp',9266,7094);pt('lamp',9266,7128)
_s=bld([(9304.6,7115,13,74,0,'gable','#b5533f'),(9302.5,7115,17,16,0,'hip','#b5533f')],'station','小叶车站',None,2)
area('platform',box(9311.4,7060,9321.8,7205));area('platform',box(9328.3,7060,9338.2,7205))
bld([(9317,7112,6,78,0,'flat','#8fa1aa')],'canopy',None,None,1);bld([(9333.2,7112,6,78,0,'flat','#8fa1aa')],'canopy',None,None,1)
bld([(9325,7172,20,4.2,0,'gable','#7d8b94')],'footbridge',None,None,2);bld([(9316.4,7180,3.4,13,0,'flat','#a9b2b5')],'footbridge',None,None,1);bld([(9333.6,7180,3.4,13,0,'flat','#a9b2b5')],'footbridge',None,None,1)
for y_ in range(7066,7205,14): pt('lamp',9313,y_);pt('lamp',9336.8,y_)
for y_ in(7158,7192,7067): pt('bench',9314.5,y_,1.57)
area('platform',box(9355,7082,9372,7152));bld([(9361.5,7117,9,62,0,'gable','#8d99a0')],'freight','货运站台',None,1);area('yard',Polygon([(9372,7088),(9376,7088),(9384,7120),(9386,7148),(9372,7148)]))
# the corner: a side lane meets 站前街 across from the café, paved, with the bins on it
TR.append(road('lane','菜篮巷',[(8934.5,7106),(8932.5,7118),(8928.5,7134),(8922.5,7148),(8919.5,7160),(8921,7171)],True,w=5.6,town=1))
bld([(8944.6,7125.5,13.5,20,-.1,'hip','#c98f62')],'shop',None,None,3)['town']=1
_cb=_sl(3.3+10.5,.2)      # next to the tailor's: the corner house, and between the two a slit three metres wide
bld([(*_cb,21,20.2,_ca,'gable','#b9715a')],'shop',None,None,3)['town']=1;blds[-1]['use']='转角的老房子，楼下修伞，楼上出租'
area('court',Polygon([_sl(0,-11.6),_sl(3.3,-11.6),_sl(3.3,10.4),_sl(0,10.4)]))
pt('zebra',8931.8,7119,.1,1);pt('zebra',8941.5,7105,-.12+1.5708,1.9)
gh=next(r for r in roads if r['c']=='ghost');gh['l']=LineString([_sl(1.65,-9.5),_sl(1.65,-2),_sl(1.65,9.8),_sl(4.2,17)]+[c for c in gh['l'].coords if c[1]>7160])
area('pier',tf(rect(1180,1118,5,30,.1)));area('pier',tf(rect(1200,1116,5,30,-.1)));pt('boat',1186+OX,1140+OY,1.4,.8);pt('boat',1206+OX,1136+OY,1.7,.7)
for k,step in [('站前街',19),('环镇路',22),('新苗大街',20),('西大路',22),('公园路',20)]:
    l=tf(F['LS'][k]);h_=(hwt.get(k,11 if k not in core else 10))/2+1.6;oth=unary_union([tf(F['LS'][j]).buffer(9) for j in F['LS'] if j!=k]+[tf(q).buffer(4) for q in F['minor']])
    for d in np.arange(8,l.length-3,step):
        p=l.interpolate(d);e=l.interpolate(d+2);th=math.atan2(e.y-p.y,e.x-p.x)
        for sd in(1,-1):
            q=Point(p.x-math.sin(th)*sd*h_,p.y+math.cos(th)*sd*h_)
            if not oth.contains(q) and not OCC.hit(q.buffer(1.5)): pt('round',q.x,q.y,0,.75)
        q=(p.x-math.sin(th)*(h_-1.2),p.y+math.cos(th)*(h_-1.2))
        if step<22: pt('lamp',*off(*q,th,step/2,0),th)
for g,k in F['FD']:
    continue
    c=list(g.minimum_rotated_rectangle.exterior.coords);area(k,tf(g),a=math.atan2(c[1][1]-c[0][1],c[1][0]-c[0][0]),fd=1)
for b in list(blds):
    if b.get('town') and b['k']=='house' and r2.random()<.75:
        p=b['parts'][0];q=off(p[0],p[1],p[4],r2.uniform(-.4,.4)*p[2],r2.choice((-1,1))*(p[3]/2+r2.uniform(2.6,6)));Q=Point(q).buffer(2.1)
        if not OCC.hit(Q) and not any(r['l'].distance(Point(q))<r['w']/2+2 for r in TR if r['l'].envelope.distance(Point(q))<9): pt('round',*q,0,r2.uniform(.55,.95))
_pz=unary_union([a['g'] for a in areas if a['k']=='plaza']+[Point(1108+OX,769+OY).buffer(9)]);pts[:]=[p for p in pts if not(p[0]=='round' and _pz.contains(Point(p[1],p[2])))]
_bg=unary_union([b['g'].buffer(.3) for b in blds if b.get('town') and b['g'].distance(_main['l'])<14]);_wk=_main['l'].buffer(11.4,cap_style=2).difference(unary_union([_bg]+[r['l'].buffer(r['w']/2) for r in roads if r.get('town') and r['c']!='ghost' and r['l'].distance(_main['l'])<12]+[a['g'] for a in areas if a['k']=='court' and a['g'].distance(_main['l'])<12]+[tf(F['river']),tf(F['brook'])]))
[area('court',g) for g in getattr(_wk,'geoms',[_wk]) if g.area>6]        # pavement on both sides of 站前街
pts[:]=[p for p in pts if not(p[0]=='round' and (math.dist(p[1:3],_sl(1.6,-12))<7 or any(p[1]-3<x<p[1]+3 and 7100<p[2]<7160 for x in(8944,)) or next(r for r in roads if r['n']=='菜篮巷')['l'].distance(Point(p[1:3]))<5))]
print('town',len(blds),round(time.time()-t0))
# ================================================================== island roads
q_=18;NYX=(H.shape[0]*6//q_,H.shape[1]*6//q_)
Hq=ndi.zoom(ndi.uniform_filter(H,3)[1::3,1::3],1)[:NYX[0],:NYX[1]].astype(np.float64);sdq=SD[1::3,1::3][:NYX[0],:NYX[1]]
def rast(g,v,arr):
    from PIL import ImageDraw
    im=Image.new('L',(NYX[1],NYX[0]),0);d=ImageDraw.Draw(im)
    for u in getattr(g,'geoms',[g]):
        if u.geom_type=='Polygon': d.polygon([(x/q_,y/q_) for x,y in u.exterior.coords],fill=1)
    m=np.asarray(im)>0;arr[m]=arr[m]*v if v>0 else -v;return m
base=np.ones(NYX);noise=fbm(NYX,14,3,5);base+=noise.clip(-.5,1)*.35
rast(LAKES.buffer(25),60,base);wm=rast(unary_union(RIVS).buffer(6),9,base);base[sdq>-34]*=6;base[sdq>-12]=1e6
rast(TB.buffer(-20),40,base)
for p in PL.values(): rast(p.hull.buffer(20),25,base)
rast(Point(PL['精灵森林'].x,PL['精灵森林'].y).buffer(1500),4,base)   # no highway near the old tree
@nb.njit(cache=True)
def dijk(H,C,s,t,q,g0,k):
    N,M=H.shape;D=np.full(N*M,1e18);P=np.full(N*M,-1);heap=[(0.,s)];D[s]=0
    mv=[(0,1),(1,0),(0,-1),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1),(1,2),(2,1),(-1,2),(2,-1),(1,-2),(-2,1),(-1,-2),(-2,-1)]
    while heap:
        d,u=heapq.heappop(heap)
        if d>D[u]: continue
        if u==t: break
        i=u//M;j=u%M
        for a,b in mv:
            y=i+a;x=j+b
            if y<0 or x<0 or y>=N or x>=M: continue
            l=np.sqrt(a*a+b*b)*q;g=abs(H[y,x]-H[i,j])/l;e=max(0.,g-g0)
            n=d+l*(C[i,j]+C[y,x])*.5*(1+g*2+k*e*e)
            v=y*M+x
            if n<D[v]: D[v]=n;P[v]=u;heapq.heappush(heap,(n,v))
    o=[t]
    while o[-1]!=s:
        o.append(P[o[-1]])
        if o[-1]<0: break
    return o[::-1]
_Q18=q_
def route(pts_,HH,C,g0,k,sm,re,again=2):
    q_=_Q18
    P00=list(pts_);out=[];ends=[];pin0,pin1=pts_[0],pts_[-1];pts_=list(pts_)
    if pin0 in GATE: pts_[0]=GATE[pin0]
    if pin1 in GATE: pts_[-1]=GATE[pin1]
    C2=C.copy()
    for A,B in zip(pts_,pts_[1:]):
        a=int(A[1]//q_)*NYX[1]+int(A[0]//q_);b=int(B[1]//q_)*NYX[1]+int(B[0]//q_);o=dijk(HH,C2,a,b,float(q_),g0,k)
        out+=o if not out else o[1:];ends.append(len(out)-1)
        for c in o[-16:-2]: C2[c//NYX[1],c%NYX[1]]*=6   # do not leave a village the way we came in
    xy=lambda i:((out[i]%NYX[1]+.5)*q_,(out[i]//NYX[1]+.5)*q_)
    if again:                      # a village reached by a spur: move the bend back onto the through line
        for w_,i in enumerate(ends[:-1]):
            if 8<i<len(out)-9:
                a,b,c=xy(i-8),xy(i),xy(i+8);u=((b[0]-a[0])*(c[0]-b[0])+(b[1]-a[1])*(c[1]-b[1]))/(math.dist(a,b)*math.dist(b,c)+1)
                if u<.35: P00[w_+1]=((a[0]+c[0]+b[0]*.4)/2.4,(a[1]+c[1]+b[1]*.4)/2.4);return route(P00,HH,C,g0,k,sm,re,again-1)
    P=np.array([((o%NYX[1]+.5)*q_,(o//NYX[1]+.5)*q_) for o in out])
    for o in out: C[o//NYX[1],o%NYX[1]]=max(.3,C[o//NYX[1],o%NYX[1]]*re) if C[o//NYX[1],o%NYX[1]]<30 else C[o//NYX[1],o%NYX[1]]
    # resample at 12 m, then smooth
    l=LineString([pin0]+([pts_[0]] if pin0 in GATE else [])+list(P[1:-1])+([pts_[-1]] if pin1 in GATE else [])+[pin1]);n=int(l.length/12);Q=np.array([l.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)])
    for d in range(5,23):          # cut out little kinks: short detours that come back to almost the same spot
        i=1
        while i+d<len(Q)-1:
            if math.dist(Q[i],Q[i+d])<.42*d*12 and i+d<len(Q)-2:
                a_,b_=Q[i],Q[i+d];m_=max(1,int(math.dist(a_,b_)/12));Q=np.vstack([Q[:i]]+[[a_+(b_-a_)*t/m_] for t in range(m_)]+[Q[i+d:]])
            i+=1
    n=len(Q)-1
    m=min(n-1,int(sm*4));E_=np.vstack([2*Q[0]-Q[m:0:-1],Q,2*Q[-1]-Q[-2:-2-m:-1]]);Q=ndi.gaussian_filter1d(E_,sm,axis=0,mode='nearest')[m:m+n+1]
    return LineString(Q).simplify(.8)
GATE={}
def G(n,g):
    x,y=PL[n].gates[g];b=min(((math.dist(r['l'].coords[e],(x,y)),r['l'],e) for r in roads for e in(0,-1)),key=lambda z:z[0]);l=b[1];q=l.interpolate(30) if b[2]==0 else l.interpolate(l.length-30);d=math.dist((x,y),(q.x,q.y)) or 1;GATE[(x,y)]=(x+(x-q.x)/d*85,y+(y-q.y)/d*85);return (x,y)
U=lambda x,y:(x*9,y*9)
TT=lambda x,y:(x+OX,y+OY)
def good(x,y,r=230,coast=60,hb=False):
    """move a hamlet centre to the flattest dry spot nearby"""
    b=None
    for dx in range(-r,r+1,30):
        for dy in range(-r,r+1,30):
            X_,Y_=x+dx,y+dy;m=np.mean([slp(X_+a*60,Y_+c*60) for a in(-1,0,1) for c in(-1,0,1)]);p=Point(X_,Y_)
            if not LP.contains(p.buffer(coast)) or WP.intersects(p.buffer(coast)): continue
            s_=m*900+math.hypot(dx,dy)*.35+(abs(-SD[int(Y_/6),int(X_/6)]-105)*.8 if hb else 0)
            if b is None or s_<b[0]: b=(s_,X_,Y_)
    return b[1:] if b else (x,y)
HAM=[('麦丘',820,962,'green','red'),('半山驿',560,838,'line','wood'),('渡口村',1130,960,'ferry','red'),('东岔口',1200,760,'cross','red'),('风沙驿',1380,742,'line','des'),('南麦村',640,980,'cross','red'),('盐田村',1010,1195,'salt','sea'),('西湾村',420,1180,'harbour','sea'),('石滩',230,960,'harbour','sea'),('北角渔港',600,132,'harbour','sea'),('雾松哨',230,335,'line','wood'),('极光湾',1130,108,'harbour','snow'),('茶坡',1268,940,'tea','red'),('桥头村',850,562,'cross','red'),('红岩村',1690,762,'green','des'),('东望港',1810,565,'harbour','sea'),('盐湾',1690,928,'harbour','des'),('松林牧场',1330,562,'pasture','wood'),('湖尾村',660,655,'line','wood'),('雪口驿',742,150,'line','wood'),('椰影岛',2450-1489.33,1679+83.33,'harbour','isl'),('贝壳岛',2140-1489.33,1689+83.33,'harbour','isl'),('南角',500,1300,'harbour','sea'),('落羽村',720,790,'green','red'),('苔径口',240,700,'line','wood'),('潮见村',1202+SX/9,1437+SY/9,'harbour','sak'),('染井村',1360+SX/9,1394+SY/9,'green','sak'),
 ('风草村',16900/9,8020/9,'pasture','des'),('海门村',18560/9,7360/9,'line','sea'),('青榄村',14950/9,9740/9,'green','des'),('长滩村',13880/9,10800/9,'harbour','sea'),('鹭湾村',16560/9,10800/9,'harbour','sea'),('南灯村',15950/9,12950/9,'line','sea'),
 ('风渡村',21330/9,7990/9,'harbour','sak'),('枫脚村',25950/9,6450/9,'line','sak'),('麦笛村',27050/9,9350/9,'cross','sak'),('杉下村',26520/9,12560/9,'line','sak'),('竹里村',22050/9,14150/9,'cross','sak'),('东角村',24480/9,14330/9,'line','sak')]
hc={n:good(x*9,y*9,360 if k=='harbour' else 230,hb=k=='harbour') for n,x,y,k,_ in HAM}
print({n:(round(hc[n][0]-x*9),round(hc[n][1]-y*9),round(slp(*hc[n]),2)) for n,x,y,_,_ in HAM})
Cr=base.copy();h=hc;hill=(690*9,330*9)
for a_,b_,dx_,dy_ in((-20,812,-1,0),(860,1520,0,1),(1870,1520,0,1),(2030,560,1,0),(885,-20,0,-1),(1760,-20,0,-1),(1420,1520,0,1),(1330,-20,0,-1),(1660,1520,0,1)): GATE[TT(a_,b_)]=TT(a_+dx_*85,b_+dy_*85)     # leave the town plan straight ahead
HW=[('西线公路',[TT(-20,812),h['落羽村'],h['半山驿'],G('森林小镇','E')]),('南线公路',[TT(860,1520),h['麦丘'],G('海边小镇','N')]),('旧城公路',[TT(1870,1520),(10085,8440),h['渡口村'],G('欧洲旧城区','N')]),('滨海公路',[G('海边小镇','E'),h['盐田村'],G('欧洲旧城区','W')]),('东线公路',[TT(2030,560),h['东岔口'],h['风沙驿'],G('沙漠绿洲','W')]),('峡湾公路',[G('沙漠绿洲','S'),U(1470,960),G('欧洲旧城区','E')]),('西湾公路',[G('森林小镇','S'),h['西湾村'],G('海边小镇','W')]),('镜湖公路',[TT(885,-20),h['桥头村'],U(689,500)]),('环林公路',[U(689,500),h['雾松哨'],h['苔径口'],G('森林小镇','N')]),('雪山公路',[TT(1760,-20),G('雪山村庄','S')]),('雪口公路',[U(689,500),h['雪口驿'],h['极光湾']]),('东望公路',[G('沙漠绿洲','N'),h['红岩村'],h['东望港']]),('云端公路',[h['红岩村'],G('云端城市','S')]),('东岬公路',[h['红岩村'],(16150,7180),h['风草村'],h['海门村']]),('南半岛公路',[(13270,8640),h['青榄村'],(15500,10250),h['鹭湾村'],(16500,11900),h['南灯村']])]
SMR=[[h['半山驿'],U(600,720),h['湖尾村']],[h['湖尾村'],U(689,500)],[h['麦丘'],h['南麦村'],U(520,1030),h['西湾村']],[h['渡口村'],h['茶坡'],U(1420,950)],[h['东岔口'],h['松林牧场']],[h['南麦村'],G('海边小镇','N')],[h['石滩'],U(330,1000),U(388,1005)],[h['北角渔港'],U(520,240)],[h['风沙驿'],U(1448,650),U(1555,592)],[h['红岩村'],h['盐湾']],[TT(1420,1520),U(1012,980),h['盐田村']],[h['东岔口'],U(1262,850),h['茶坡']],[h['落羽村'],h['桥头村']],[h['南角'],h['西湾村']],[h['东望港'],U(1862,475)],[U(1470,960),U(1262+290,950)],[TT(1330,-20),U(1290,455)],[h['南角'],U(505,1339)],[h['北角渔港'],U(655,106)],[h['桥头村'],U(1005.3,491)],[TT(1660,1520),TT(1862,1590)],[h['长滩村'],h['青榄村']],[h['青榄村'],(15250,9150),h['盐湾']],[h['风草村'],(17600,8450),(18250,8300),h['海门村']],[h['长滩村'],(14700,11500),(15250,12500),h['南灯村']],[G('樱花小镇','S'),h['潮见村']],[h['潮见村'],SK(11650,13030),SK(12100,12960),h['染井村']],[h['染井村'],SK(12860,12500),SK(12880,12080),SK(12700,11720),SK(12300,11590),SK(11950,11570),G('樱花小镇','N')],[G('樱花小镇','W'),SK(10560,12130),SK(10340,12420),SK(10420,12800),h['潮见村']]]
net=[]
def addroute(c,n,l,A,B):
    """trim where it runs along an existing road; snap loose ends"""
    if net:
        ex=unary_union(net);d=l.difference(ex.buffer(15));ps=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>70]
    else: ps=[l]
    for u in ps:
        if net and u.length<700 and all(ex.distance(Point(u.coords[e]))<40 for e in(0,-1)) and min(Point(u.coords[0]).distance(Point(A)),Point(u.coords[-1]).distance(Point(B)))>60: continue   # a needless second road beside an existing one
        co=list(u.coords)
        for e,end in((0,A),(-1,B)):
            p=Point(co[e])
            if net and p.distance(Point(end))>2:
                q=ex.interpolate(ex.project(p)) if ex.geom_type=='LineString' else min((g.interpolate(g.project(p)) for g in ex.geoms),key=lambda z:z.distance(p))
                if q.distance(p)<40: co.insert(0,(q.x,q.y)) if e==0 else co.append((q.x,q.y))
        u=LineString(co);roads.append(dict(c=c,n=n,l=u,w=RW[c] if c=='hw' else 6,isl=1));net.append(u)
for n,p in HW: addroute('hw',n,route(p,Hq,Cr,.06,700,3.4,.3),p[0],p[-1])
RW['rural']=6
def onnet(q):
    q=Point(q);b=min((g.interpolate(g.project(q)) for g in net),key=lambda z:z.distance(q));return (b.x,b.y) if 0<b.distance(q)<260 else (q.x,q.y)
SMR=[[onnet(q) if not any(math.dist(q,(TT(*e)))<3 for e in((1420,1520),(1330,-20),(1660,1520))) else q for q in p] for p in SMR]
for p in SMR: addroute('rural',None,route(p,Hq,Cr,.085,420,2.6,.3),p[0],p[-1])
for _p in PL.values():
    if hasattr(_p,'jp'): [G(_p.n,_g) for _g in _p.gates]
for _q in STJ.values(): rast(Point(_q[0],_q[1]).buffer(110),20,Cr)
BRG=[('跨岛大桥',[(25850,7690),(25840,7900),(25800,8200),(25790,8500)]),('南桥',[(25560,13060),(25330,13170),(25050,13300),(24800,13330)])]          # the two road bridges between the islands
for n,p in BRG: l=LineString(smooth(p,8));roads.append(dict(c='hw',n=n,l=l,w=RW['hw'],isl=1));net.append(l);GATE[p[0]]=(p[0][0]*2-p[1][0],p[0][1]*2-p[1][1]);GATE[p[-1]]=(p[-1][0]*2-p[-2][0],p[-1][1]*2-p[-2][1])
A1_,A2_,B1_,B2_=BRG[0][1][0],BRG[0][1][-1],BRG[1][1][0],BRG[1][1][-1]
JHW=[[G('长桥镇','S'),h['风渡村']],[h['风渡村'],(22300,7620),(22600,7260),G('雾泉乡','W')],[G('雾泉乡','E'),(23750,6850),G('枫林城','W')],[G('枫林城','S'),(25000,7560),(25450,7560),A1_],[A2_,(25800,8900),G('鹿鸣原','W')],[G('鹿鸣原','S'),(26100,9720),(25600,9620),G('星川','W')],[G('星川','E'),(25500,11350),G('白鹤城','N')],[G('白鹤城','S'),(25900,12760),B1_],[B2_,(24650,13500),G('灯河港','E')],[G('灯河港','S'),(23300,13900),(22500,13550),h['染井村']]]
for p in JHW: addroute('hw','眠风环路',route(p,Hq,Cr,.06,700,3.4,.3),p[0],p[-1])
JSM=[[h['风渡村'],(21200,7100),(21450,6900),G('雪笠村','S')],[G('雪笠村','S'),(22250,6950),G('雾泉乡','W')],[G('雪笠村','N'),(21750,5600),(22400,5000),(23300,4900),(24200,5050),(25000,5500),h['枫脚村']],[h['枫脚村'],G('枫林城','E')],[G('枫林城','N'),(25100,5900),h['枫脚村']],[G('鹿鸣原','E'),h['麦笛村']],[h['麦笛村'],(26900,9880),(26450,9950),G('星川','N')],[G('星川','N'),(26500,10650),(26700,11000)],[G('白鹤城','E'),(26650,12250),h['杉下村']],[h['杉下村'],G('白鹤城','S')],[G('灯河港','S'),(23750,14050),G('千层湾','N')],[G('千层湾','S'),h['竹里村']],[h['竹里村'],(22250,13500),h['染井村']],[G('灯河港','E'),(24620,13900),h['东角村']],[h['东角村'],(23800,14450),G('千层湾','N')],[h['竹里村'],(21400,13900),h['潮见村']]]
for p in JSM: q_9=[onnet(q) for q in p];addroute('rural',None,route(q_9,Hq,Cr,.085,420,2.6,.3),q_9[0],q_9[-1])
PK=good(1612*9,248*9,160,20)
TRL=[('观星步道',[(PL['雪山村庄'].x+300,PL['雪山村庄'].y-300),U(1300,290),U(1390,262)]),('精灵小径',[TT(545,110),U(760,690),U(600,640),U(455,560),G('精灵森林','S')]),(None,[G('精灵森林','E'),U(420,470),U(430,380),U(520,300)]),('苔石小径',[G('精灵森林','N'),h['雾松哨']]),('白顶峰登山道',[(PL['云端城市'].x+170,PL['云端城市'].y-240),PK]),('滑雪坡小径',[(PL['雪山村庄'].x+300,PL['雪山村庄'].y-300),U(1200,265)]),('镜湖步道',[h['湖尾村'],U(690,600),U(700,540),U(620,505),U(575,560)]),('杉岭步道',[h['杉下村'],(26800,12250),(26860,11800),(26820,11300),(26780,10900),(26600,10480)]),('白绒山登山道',[(22020,6120),(22300,6000),(22700,5900),(23140,5800)]),('雾泉登山道',[(23160,6700),(23290,6340),(23240,6080),(23150,5800)]),('北岸步道',[(23200,4920),(23260,5250),(23200,5520),(23150,5780)]),('海崖步道',[h['石滩'],U(200,900),U(215,820),U(250,760)])]
Ct=base.copy();RW['trail']=1.8
for n,p in TRL: roads.append(dict(c='trail',n=n,l=route(p,Hq,Ct,.18,60,1.8,.6),w=1.8,isl=1))
print('roads',len(net),round(sum(l.length for l in net)/1000),'km',round(time.time()-t0))
# rails: gentle ground first, then cut tunnels and viaducts from the profile
Hs=ndi.gaussian_filter(Hq,9);Cl=base.copy()
def sta(n,e,d=75): x,y,a=PL[n].st;return (x+math.cos(a)*d*e,y+math.sin(a)*d*e)
rast(unary_union(net).buffer(40),3.5,Cl);exec(open('/tmp/h/railplan.py').read())
def runs(mask):
    o=[];i=0
    while i<len(mask):
        if mask[i]:
            j=i
            while j<len(mask) and mask[j]: j+=1
            o.append((i,j));i=j
        else: i+=1
    return o
def structures(r,sig,up,dn,step=6):
    l=r['l'];n=max(2,int(l.length/step));P=[l.interpolate(i*l.length/n) for i in range(n+1)];z=np.array([hz(p.x,p.y) for p in P]);s=ndi.gaussian_filter1d(z,sig,mode='nearest')
    sta_=[Point(q.st[:2]) for q in PL.values() if hasattr(q,'st')];nost=np.array([min(p.distance(s_) for s_ in sta_)<230 for p in P]) if up<14 else np.zeros(len(P),bool);wet=np.array([WP.contains(p) for p in P]);wet=ndi.binary_dilation(wet,iterations=2)
    tn=(z>s+up)&~nost;tn=ndi.binary_opening(ndi.binary_closing(tn,iterations=4),iterations=3)&~wet;br=(z<s-dn)&~tn&~nost;br=ndi.binary_opening(ndi.binary_closing(br,iterations=3),iterations=2)|wet
    f=lambda m:[LineString([(p.x,p.y) for p in P[max(0,a-1):min(n+1,b+1)]]) for a,b in runs(m) if min(n+1,b+1)-max(0,a-1)>1]
    r['tn'],r['br']=f(tn&~br),f(br)
_AC=(9524,9776);_ARC=[(_AC[0]-180*math.cos(t),_AC[1]+180*math.sin(t)) for t in np.linspace(0,1.92,30)]     # the long curve into 旧城车站
for n,p,pl,e in roads_for_rail:
    if n=='旧城线':
        l=route([p[0],(9344,9640)],Hs,Cl,.02,2500,7,.25);A_=[tuple(c) for c in np.array([l.interpolate(i*12).coords[0] for i in range(int(l.length/12))])];x_,y_,a_=PL[pl].st;S_=[(9344,9700),(9344,9740)]+_ARC+[(x_+math.cos(a_)*d*e,y_+math.sin(a_)*d*e) for d in range(int(math.dist(_ARC[-1],(x_,y_)))-12,-63,-12)];q_=LineString(A_+S_);co=np.array([q_.interpolate(i*12).coords[0] for i in range(int(q_.length/12)+1)]);g_=ndi.gaussian_filter1d(co,4,axis=0,mode='nearest');g_[0]=co[0];g_[-14:]=co[-14:];r=dict(l=LineString(g_),w=4,n=n,isl=1);structures(r,45,13,7);rails.append(r);continue
    l=route(p,Hs,Cl,.02,2500,7,.25);co=np.array([l.interpolate(i*12).coords[0] for i in range(int(l.length/12))]+[sta(pl,e,d) for d in range(552 if pl=='雪山村庄' else 412,-63,-12)]);g_=ndi.gaussian_filter1d(co,6,axis=0,mode='nearest');w_=np.clip(np.minimum(np.arange(len(co)),(np.arange(len(co))[::-1]-14))/18,0,1)[:,None];co=[tuple(v) for v in co*(1-w_)+g_*w_]
    if n=='樱花线':
        prev=rails[-3]['l'] if 0 else [r for r in rails if r['n']=='雪山线'][0]['l'];d=LineString(co).difference(prev.buffer(9));d=max(getattr(d,'geoms',[d]),key=lambda u:u.length);q=prev.interpolate(prev.project(Point(d.coords[0])));co=[(q.x,q.y)]+list(d.coords)
    r=dict(l=LineString(co),w=4,n=n,isl=1);structures(r,45,13,7);rails.append(r)
from shapely.ops import substring as _sst
for _a,_b in((next(r for r in rails if r['n']=='小叶线'),next(r for r in rails if r['n']=='海边线')),(next(r for r in rails if r['n']=='旧城线' and r.get('town')),next(r for r in rails if r['n']=='旧城线' and r.get('isl')))):   # no corner where the town line meets the country line
    la,lb=_a['l'],_b['l'];R_f=330;c0,c1,c2=la.interpolate(la.length-R_f),Point(la.coords[-1]),lb.interpolate(R_f);bz=[((1-t)**2*c0.x+2*t*(1-t)*c1.x+t*t*c2.x,(1-t)**2*c0.y+2*t*(1-t)*c1.y+t*t*c2.y) for t in np.linspace(0,1,41)]
    _a['l']=LineString(list(_sst(la,0,la.length-R_f).coords)[:-1]+bz[:21]);_b['l']=LineString(bz[20:]+list(_sst(lb,R_f,lb.length).coords)[1:]);structures(_b,45,13,7)
exec(open('/tmp/h/snap.py').read())
_snap('rail',globals(),'build.py')
exec(open('/tmp/h/newrails.py').read())
if __import__('os').path.exists('/tmp/h/STOPRAIL'): pickle.dump(dict(roads=roads,rails=rails,LAND=LAND,WATER=WATER,DEPOT=DEPOT,HALT=HALT,ST={n:p.st for n,p in PL.items() if getattr(p,'st',None)},blds=[b['g'] for b in blds],pts=[p for p in pts if p[0]=='railcar']),open('/tmp/h/rail_test.pkl','wb'));raise SystemExit
for i,(n,p,pl,e) in enumerate(roads_for_rail):   # passing siding at each station
    x,y,a=PL[pl].st;s_=lambda u,v:off(x,y,a,u,v);rails.append(dict(l=LineString(smooth([s_(e*110,0),s_(e*75,-4*(1 if pl!='雪山村庄' else -1)*0+0),s_(e*40,0)],2)),w=3.4,n=None,sd=1)) if 0 else None
for r in roads:
    if r.get('isl') and r['c']!='trail': structures(r,14,17,10)
    elif not r.get('town') or r['c'] in('main','street','hw','lane'):
        x=r['l'].intersection(unary_union([WATER.intersection(r['l'].envelope.buffer(50))]+[a['g'] for a in areas if a['k']=='water' and a['g'].area>300 and a['g'].intersects(r['l'])]).buffer(5));r['br']=[u for u in getattr(x,'geoms',[x]) if u.geom_type=='LineString' and u.length>4];r['tn']=[]
for r in rails:
    if r.get('town') and 'vz' not in r: x=r['l'].intersection(tf(F['river']).buffer(5));r['br']=[u for u in getattr(x,'geoms',[x]) if u.geom_type=='LineString' and u.length>4];r['tn']=[]
print('rails',[(r['n'],round(r['l'].length),[round(u.length) for u in r['tn']],len(r['br'])) for r in rails if r.get('isl')],round(time.time()-t0))
print('road tunnels',[(r['n'],round(u.length)) for r in roads for u in r.get('tn',[])])
exec(open('/tmp/h/build2.py').read())
