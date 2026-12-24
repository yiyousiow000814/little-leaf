# bus terminals, one for every region with roads, and rest stops on the long roads. Buses 10.8 x 2.9 m. exec'd in joints.py before the road surface -> hubs.json
lns_=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>1]
_HZ=np.load('/tmp/h/land.npz')['H'];_hz=lambda x,y:float(_HZ[min(2933,max(0,int(y/6))),min(4667,max(0,int(x/6)))]);_rh=__import__('random').Random(66);HUBS=[];BAYS=[];RESTS=[];LOTS=[]
_soft={'spot','meadow','longgrass','swath','graze','pasture','hayfield','wild','urban','gravel','grass','farm','oasis','glade','walk'}
def _obst():
    o=[b['g'].buffer(3) for b in BL]+[a['g'] for a in AR if a['k'] not in _soft]+WG+[l.buffer(10) for l in [u for r in W['rails'] for u in lns_(r['l'].difference(unary_union([b.buffer(6) for b in r['tn']])) if r.get('tn') else r['l'])]]+[l['l'].buffer(16) for l in LN if l['k']=='hv'];return o,STRtree(o)
_O,_OT=_obst();_rr=[r for r in RD if r['c'] in('hw','main','street','rural','lane') and not r.get('tn') and r['l'].length>40];_rrt=STRtree([r['l'] for r in _rr]);_allr=[r for r in RD if r['c']!='ghost'];_art=STRtree([r['l'] for r in _allr]);_land=C9['LAND'].buffer(-12);_taken=[]
def find(tx,ty,W_,D_,R,kinds,maxs=6,smin=0,far=None):
    best=None;T=Point(tx,ty)
    for i in _rrt.query(T.buffer(R)):
        r=_rr[i]
        if r['c'] not in kinds: continue
        l=r['l'];n=int(l.length/9)
        for k in range(1,n):
            p=l.interpolate(k*9);d=p.distance(T)
            if d>R or(best and d*.8>best[0]): continue
            if any(b.distance(p)<W_*.6 for f in('br','tn','ov') for b in(r.get(f) or [])): continue
            a=dirat(l,k*9);q1,q2=l.interpolate(max(0,k*9-W_*.45)),l.interpolate(min(l.length,k*9+W_*.45));bend=math.cos(math.atan2(q2.y-q1.y,q2.x-q1.x)-a)
            if bend<.985 or q1.distance(q2)<W_*.8: continue
            for sg in(1,-1):
                o=r['w']/2+5.2+D_/2;x,y=p.x-math.sin(a)*o*sg,p.y+math.cos(a)*o*sg;t=a if sg>0 else a+math.pi;c,s=math.cos(t),math.sin(t);F=lambda u,v:(x+u*c-v*s,y+u*s+v*c);g=Polygon([F(-W_/2,-D_/2),F(W_/2,-D_/2),F(W_/2,D_/2),F(-W_/2,D_/2)])
                if len(_OT.query(g,predicate='intersects')) or not _land.contains(g) or any(g.distance(z)<14 for z in _taken): continue
                if any(_allr[j] is not r and _allr[j]['l'].distance(g)<_allr[j]['w']/2+1.5 for j in _art.query(g.buffer(9))): continue
                z=[_hz(*F(u,v)) for u in(-W_/2,0,W_/2) for v in(-D_/2,0,D_/2)];sl=max(z)-min(z)
                if sl>maxs or min(z)<1.2: continue
                v=d+sl*22
                if best is None or v<best[0]: best=(v,x,y,t,r,g)
    return best
class Hub:
    def __init__(s,x,y,t,W_,D_,road): s.x,s.y,s.t,s.W,s.D,s.r=x,y,t,W_,D_,road;s.c,s.s=math.cos(t),math.sin(t)
    def F(s,u,v): return s.x+u*s.c-v*s.s,s.y+u*s.s+v*s.c
    def P(s,*q): return Polygon([s.F(*z) for z in q])
    def box(s,u,v,w,d,a=0): c,z=math.cos(a),math.sin(a);return s.P(*[(u+p*c-q*z,v+p*z+q*c) for p,q in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))])
    def ar(s,k,g,pri,**kw): AR.append(dict(k=k,g=g,pri=pri,**kw))
    def pt(s,k,u,v,a=0,z=1): x,y=s.F(u,v);PT.append((k,x,y,a+s.t,z))
    def b(s,u,v,w,d,rf,col,k,n=None,use=None,h=1,a=0): BL.append(dict(k=k,g=s.box(u,v,w,d,a),parts=[(*s.F(u,v),w,d,s.t+a,rf,col)],n=n,a=None,h=h,use=use))
    def clear(s):
        g=s.box(0,0,s.W+3,s.D+3);PT[:]=[p for p in PT if not(abs(p[1]-s.x)<s.W+s.D and abs(p[2]-s.y)<s.W+s.D and g.contains(Point(p[1],p[2])))];LN[:]=[l for l in LN if l['k'] in('hv',) or not l['l'].intersects(s.box(0,0,s.W-2,s.D-2)) or l['l'].length>400]
    def way(s,u,w=7.4):
        p=Point(s.F(u,-s.D/2-1.5));q=s.r['l'].interpolate(s.r['l'].project(p));RD.append(dict(c='lane',l=LineString([(q.x,q.y),s.F(u,-s.D/2+3)]),w=w,n='',town=0,bus=True,trk=False))
RS_=('#b5523c','hip'),('#6f8f8a','hip'),('#8a6a48','gable'),('#5a6470','hip'),('#c98b4a','gable'),('#87b3bf','flat'),('#7d8b94','gable'),('#d8bd8a','flat'),('#a9583f','hip'),('#8d99a3','flat')
def hall(h,u,v,w,d,i,n,use): c,rf=RS_[i%len(RS_)];h.b(u,v,w,d,rf,c,'public',n,use,h=1)
def shelter(h,u,v,w,d=2.6,a=0,i=0): h.b(u,v,w,d,'flat',('#8fb3b8','#c9b48a','#a9b7a0','#c4a08a')[i%4],'canopy',None,'候车棚',a=a)
def furn(h,u,v,n=0):
    h.pt('board',u,v);h.pt('bench',u+2.6,v);h.pt('bin',u+4.6,v)
def term(name,site,kind,nb,i,note,W_,D_,region):
    """kind: how the buses stand"""
    full=site;full.clear();nw=17 if nb>=5 else 0;FW,FD=W_,D_
    if nw:                                                 # the night side lies away from the way in
        x,y=full.F(-nw/2,0);site=Hub(x,y,full.t,W_-nw,D_,full.r)
    h=site;g=full.box(0,0,W_,D_);W_=W_-nw;co=min(6,D_*.16);g=g.buffer(-co).buffer(co,quad_segs=6) if i%3 else g.buffer(-2).buffer(2);h.ar('parking',g,1.7);lo,hi=-D_/2,D_/2;hx=W_/2;SP=[]
    if kind=='锯齿':                                       # one long platform with teeth, noses in at 40 degrees
        L=nb*7.6+6;x0=-hx+(W_-L)/2;y0=hi-17;pl=[(x0-3,hi-3),(x0-3,y0)]
        for j in range(nb): pl+=[(x0+3+j*7.6,y0),(x0+3+j*7.6+5.2,y0-4.6)]
        pl+=[(x0+L+1,y0),(x0+L+1,hi-3)];h.ar('pkwalk',h.P(*pl),1.85);hall(h,x0+L*.5,hi-8,min(L-4,34),9,i,name,'候车室、售票、行李、厕所，墙上有整个地区的时刻表')
        for j in range(nb): SP.append((x0+3+j*7.6+1.2,y0-6.2,.72+math.pi/2+math.pi-.0));h.pt('bs_pole',x0+3+j*7.6+1.2,y0+1.3)
        shelter(h,x0+L/2,y0+1.6,L-6,3,i=i);[h.pt('bench',x0+6+j*7.6,y0+4) for j in range(nb)]
    elif kind=='岛式':                                     # long islands, buses stop on both sides
        n=max(1,min(nb//4,int((D_-25)//13.5+1)));nb=n*4;Lp=min(W_-26,30 if n>1 else 34)
        for j in range(n):
            v=lo+13+j*13.5;h.ar('pkwalk',h.box(-3,v,Lp,4.2).buffer(-1.5).buffer(1.5),1.85);shelter(h,-3,v,Lp-4,2.8,i=i+j);furn(h,-Lp/2+2,v+1.6)
            for sd in(-1,1):
                for q in(0,1): SP.append((-3-Lp/4+q*Lp/2,v+sd*3.9,0 if sd<0 else math.pi))
            if j: h.pt('zebra',-3+Lp/2-2,v-6.6,0,.45)
        w=hx+(-3+Lp/2);hall(h,0,hi-6.5,min(W_-14,30),8,i,name,'候车室、售票、小卖部、厕所');h.ar('pkwalk',h.box(0,hi-6.6,W_-8,12),1.8)
    elif kind=='圆环':                                     # the hall in the middle, buses go round it
        a,b=hx-11.5,D_/2-11.5;el=[(a*math.cos(q/18*math.pi),b*math.sin(q/18*math.pi)) for q in range(36)];h.ar('pkwalk',h.P(*el),1.85);h.b(0,0,min(a*1.05,22),min(b*1.05,15),'round' if i%2 else 'hip',RS_[i%10][0],'public',name,'圆厅，四面都有门，下车转身就是另一路车');shelter(h,0,-b*.78,a*.95,2.4,i=i);shelter(h,0,b*.78,a*.95,2.4,i=i)
        for j in range(nb): q=2*math.pi*(j+.5)/nb;SP.append(((a+3.2)*math.cos(q),(b+3.2)*math.sin(q),math.atan2((b+3.2)*math.cos(q),-(a+3.2)*math.sin(q))));h.pt('bs_pole',(a-1)*math.cos(q),(b-1)*math.sin(q))
    elif kind=='扇形':                                     # a half round platform, buses stand like the ribs of a fan
        R=min(D_*.34,16);h.ar('pkwalk',h.P(*[(R*math.cos(math.pi+q*math.pi/18),hi-3+R*math.sin(math.pi+q*math.pi/18)) for q in range(19)]),1.85);hall(h,0,hi-6.6,R*1.35,7.5,i,name,'候车室、售票、厕所')
        for j in range(nb): q=math.pi*(1+(j+.7)/(nb+.4));SP.append(((R+6.4)*math.cos(q),hi-3+(R+6.4)*math.sin(q),q));h.pt('bs_pole',(R-.8)*math.cos(q),hi-3+(R-.8)*math.sin(q))
        for q in(-1,0,1): h.pt('bench',q*5,hi-R*.8+1)
    elif kind=='大棚':                                     # one great roof over all the lanes
        n=max(2,nb//2);wd=n*8.2+4
        for j in range(n+1): h.ar('pkwalk',h.box(-6,lo+11+j*8.2,34,3.2).buffer(-1).buffer(1),1.85);furn(h,-20,lo+11+j*8.2)
        for j in range(n):
            for q in(0,1): SP.append((-15+q*17,lo+15.1+j*8.2,0 if j%2 else math.pi))
        for j in range(n+1): shelter(h,-6,lo+11+j*8.2,30,3.8,i=i)
        hall(h,hx-9,1,12,min(D_-16,24),i,name,'候车室、售票、便当店、厕所');h.ar('pkwalk',h.box(hx-9,1,16,min(D_-12,28)),1.8);h.pt('zebra',hx-19.5,lo+11+n*4.1,0,.4)
    else:                                                  # 路边湾: a long bay beside the road for two or three buses
        h.ar('pkwalk',h.box(0,lo+D_*.62,W_-10,D_*.5),1.85);hall(h,0 if i%2 else -W_*.16,hi-6,14+i%3*3,7.5,i,name,'候车室、售票窗口、厕所');shelter(h,0,lo+D_*.45,W_-20,2.6,i=i)
        for j in range(nb): SP.append((-W_/2+13+j*13.2,lo+D_*.37-2.6+0,0));h.pt('bs_pole',-W_/2+13+j*13.2,lo+D_*.37+.9)
        furn(h,-6,lo+D_*.45+2.4)
    e=hx-7.5 if W_>40 else hx-6;h.way(-e);h.way(e)
    h.pt('arrow',-e,lo+3.4,math.pi/2);h.pt('arrow',e,lo+3.4,-math.pi/2);h.pt('arrow',-e,lo+9,math.pi/2)
    if nw:
        zx=W_/2+nw/2-1;n9=int((D_-23)//4.3);slope=.26 if i%2 else 0
        for j in range(n9):
            v=lo+9.5+j*4.3+2;h.pt('bayb',zx,v,slope)
            if (j*7+i)%5!=0: h.pt('bus',zx,v,slope)
        h.ar('pkisle',h.box(W_/2-.3,lo+9+n9*2.15,1.4,n9*4.3).buffer(-.5).buffer(.5),1.8);[h.pt(('round','redmaple','pine','birch','palm')[i%5] if region[0] not in '热沙' else 'palm',W_/2-.3,lo+11+j*8.6,0,.5) for j in range(max(1,n9//2))]
        hall(h,zx,hi-5.2,11,6.6,i+4,None,'司机休息室：六张床、一口大锅、一块写着明早谁开哪一班的黑板');h.pt('bin',zx-6.4,hi-3);h.pt('hydrant' if 0 else 'barrel',zx+6.4,hi-3.2)
        if D_>50: h.b(zx,hi-12.2,12.5,4.8,'flat','#a9c3cb','canopy',None,'洗车的棚，一次洗一辆')
    BAYS.append((name,nb,sum(1 for z in SP if math.hypot(z[0]/(W_/2),z[1]/(D_/2))<1.42)))
    for u,v,a in SP:
        h.pt('bayb',u,v,a)
        if _rh.random()<.62: h.pt('bus',u,v,a)
    for u in(-hx+2.2,hx-2.2):
        for v in(lo+D_*.35,lo+D_*.8): h.pt('lamp',u,v)
    pr={'枫':'redmaple','樱':'sakura','沙':'palm','热':'palm','雪':'pine'}.get(region[0],'round')
    for u in(-hx+3.2,hx-3.2): h.pt(pr,u,hi-3.4,0,.6)
    for j in range(3): h.pt('blooms',-4+j*4,lo+1.6,0,.7)
    h.pt('signpost',-e+6,lo+1.2);h.pt('bikerack',e-10,hi-1.8,0,.8)
    W['pois'].append(dict(i='bus',n=name,x=h.x,y=h.y,d=note,lv=1,set=1));HUBS.append(dict(名=name,地区=region,x=round(h.x),y=round(h.y),月台=len(SP),过夜车位=n9 if nw else 0,样子=kind,宽=round(FW),深=round(FD),说明=note));_taken.append(full.box(0,0,FW,FD));NT['bus terminal']+=1
def oldyard(n):                                          # the old bus yard of that town goes; the terminal stands in its place
    p=next((p for p in W['pois'] if p['n']==n),None)
    if not p: return None
    a=min((a for a in AR if a['k'] in('asphalt','court','court_d') and a['g'].distance(Point(p['x'],p['y']))<2),key=lambda a:a['g'].area,default=None)
    if a is None: return None
    r=list(a['g'].minimum_rotated_rectangle.exterior.coords);c=a['g'].centroid;rd=min((r_ for r_ in _rr if r_['l'].distance(a['g'])<30),key=lambda r_:r_['l'].distance(c),default=None)
    if rd is None: return None
    e=min(range(4),key=lambda i:rd['l'].distance(Point((r[i][0]+r[i+1][0])/2,(r[i][1]+r[i+1][1])/2)));t=math.atan2(r[e+1][1]-r[e][1],r[e+1][0]-r[e][0]);m=((r[e][0]+r[e+1][0])/2,(r[e][1]+r[e+1][1])/2)
    if -(math.sin(t))*(c.x-m[0])+math.cos(t)*(c.y-m[1])<0: t+=math.pi
    W_,D_=math.dist(r[e],r[e+1]),math.dist(r[(e+1)%4],r[(e+2)%4]);g=a['g']
    AR[:]=[q for q in AR if q is not a and not(g.buffer(.5).contains(q['g']))];BL[:]=[b for b in BL if not g.contains(b['g'].centroid)];W['pois'][:]=[q for q in W['pois'] if q is not p];W['labels'][:]=[l for l in W['labels'] if not(l['c']=='part' and g.contains(Point(l['x'],l['y'])))]
    RD[:]=[q for q in RD if not(q['c'] in('lane','street') and q['l'].length<45 and min(Point(q['l'].coords[0]).distance(g),Point(q['l'].coords[-1]).distance(g))<3)];LN[:]=[l for l in LN if not g.buffer(2).contains(l['l'])]
    return Hub(c.x,c.y,t,W_,D_,rd),W_,D_
_i=0
def _old(n):                                              # the old bus yard goes and its ground becomes a small green with benches
    q=oldyard(n)
    if not q: print('no old yard',n);return None
    h,w,d=q;return h,w,d
_PL=[('小叶镇','小叶巴士总站','小叶巴士总站',(9235,7334),'锯齿',12,124,58,'全初晴最大的巴士总站，十二个月台。广播报站的人会把每一个地名念得像菜名。'),
('欧洲旧城区','旧城巴士场','旧城巴士总站',(10065,10408),'扇形',6,72,46,'大巴士进不了老城，都停在这里，剩下的路用走的。'),
('沙漠绿洲','绿洲巴士场','绿洲巴士总站',(14215,8139),'大棚',8,92,58,'整个站都在大棚底下，中午也不烫脚。每辆车出发前先检查水桶。'),
('海边小镇','海边巴士场','海边巴士总站',(6053,10911),'锯齿',6,82,50,'候车室的窗玻璃每天早上都要擦一遍盐。'),
('枫林城','枫林巴士场','枫林巴士总站',(24860,7230),'岛式',12,92,68,'屋顶做得和老房子一样高，从街上看不出里面停着巴士。'),
('星川','星川巴士场','星川巴士总站',(25700,10560),'大棚',12,96,76,'跨区夜车都从这里出发。末班车回来的时候，头班车正好出门。'),
('长桥镇','长桥巴士场','长桥巴士总站',(21154,7737),'锯齿',6,80,52,'开往雪笠和雾泉的车，冬天要先绑链条。'),
('森林小镇',None,'森林巴士总站',(3941,7776),'圆环',6,82,54,'木头搭的圆厅，屋顶中间有一个洞，下雨的时候雨落进中间的水缸。'),
('雪山村庄',None,'雪山巴士总站',(11520,3500),'大棚',5,80,48,'大棚的顶很斜，雪自己会滑下来。候车室的炉子从十月烧到四月。'),
('红岩峡谷',None,'东望巴士总站',(16330,5530),'路边湾',3,62,30,'一天只有几班车，所以司机都认得每一个客人。'),
('灯河港',None,'灯河巴士总站',(24470,13310),'岛式',8,88,56,'跟着渡轮的时间开车，船晚到，车就等。'),
('白鹤城',None,'白鹤巴士总站',(25900,12150),'扇形',6,82,52,'站在城墙外面。末班车开走以后，白鹤会下来占位子。'),
('雾泉乡',None,'雾泉巴士总站',(23200,6830),'路边湾',4,72,28,'长椅底下通着温泉水管，等车的人都不急着上车。'),
('雪笠村',None,'雪笠巴士总站',(21950,6350),'路边湾',3,62,30,'滑雪板可以插在门口的架子上，没有人会拿错。'),
('鹿鸣原',None,'鹿鸣巴士总站',(26420,9330),'圆环',5,78,52,'进站之前要慢慢开，因为鹿常常睡在圆环中间。'),
('千层湾',None,'千层湾巴士总站',(23150,14480),'路边湾',4,72,30,'从候车棚看得见一层一层的田。'),
('樱花小镇',None,'樱花巴士总站',(21440,13180),'锯齿',6,80,50,'春天的时候，每辆巴士出站都会带走一层花瓣。'),
('热带岛屿',None,'椰风转乘处',(6847,14900),'路边湾',3,60,28,'岛上只有两辆小巴士，一辆往东绕，一辆往西绕，船到了就开。')]
for reg,old,name,(tx,ty),kind,nb,W_,D_,note in _PL:
    if old:
        q=_old(old)
        if q: h_,w_,d_=q;g_=h_.box(0,0,w_-1,d_-1).buffer(-2).buffer(2);AR.append(dict(k='park',g=g_,t=old+'旧址',d='巴士搬走以后种了树，老司机还是习惯坐在这里等车。'));[PT.append((k,*h_.F(u*w_,v*d_),h_.t,1)) for k,u,v in(('round',-.3,-.25),('round',.32,.28),('redmaple',-.34,.3),('birch',.3,-.3),('bench',0,-.12),('bench',0,.16),('blooms',.12,0),('statue',-.08,.02))]
        _O,_OT=_obst()
    big=reg in('雪山村庄','雪笠村','雾泉乡','千层湾','红岩峡谷');f=None
    for R,ms in((420,8),(420,16),(640,24),(1300,18)) if big else ((500,5),(1000,7),(1600,9)):
        for q_ in((1,1),(.86,.94)) if big else ((1,1),):
            f=find(tx,ty,W_*q_[0],D_*q_[1],R,('main','street','rural','lane','hw'),maxs=ms)
            if f: W_*=q_[0];D_*=q_[1];break
        if f: break
    if not f: print('no room for the terminal of',reg);continue
    term(name,Hub(f[1],f[2],f[3],W_,D_,f[4]),kind,nb,_i,note,W_,D_,reg);_i+=1;print('terminal',reg,round(f[1]),round(f[2]),'off by',round(math.dist((tx,ty),f[1:3])),'on',f[4]['c'],f[4].get('n'));_O,_OT=_obst()
print('bays',BAYS)
# ---------------------------------------------------------------- rest stops: about halfway along the long empty roads
def rest(name,site,i,W_,D_,note,road,fuel,theme):
    h=site;h.clear();lo,hi=-D_/2,D_/2;hx=W_/2;sd=1 if i%2 else -1;cw=W_*(.4+.04*(i%3));base=h.box(0,0,W_,D_).buffer(-5).buffer(5,quad_segs=5);h.ar('grass_p',base,1.6)
    cu=-sd*(hx-cw/2-1);cd=D_*.62;h.ar('parking',h.box(cu,lo+cd/2+1,cw,cd),1.7);LOTS.append(dict(a=AR[-1],n0=40,st=None,ex=h.F(cu+sd*(0),lo+cd+1),rest=name));h.way(cu-sd*cw*.18,7)      # cars
    tw=W_-cw-7;tu=sd*(hx-tw/2-1.5);td=D_*.56;h.ar('asphalt',h.box(tu,lo+td/2+1,tw,td),1.7);h.way(tu-tw/2+6,7.6);h.way(tu+tw/2-6,7.6)                     # buses and lorries drive straight through
    g_=AR[-1]['g'];AR[-1]['g']=g_.buffer(-3).buffer(3);fx=13. if fuel else 0;n=max(3,int((tw-16-fx)/5.6));a=math.radians(58)*(1 if i%2 else -1)+(math.pi/2-math.radians(58) if 0 else 0)
    for j in range(n):
        u=tu-(n-1)*2.8+j*5.6-fx*.5;v=lo+td/2+2.6;bus=j<max(2,n//2);h.pt('bayb',u,v,math.pi/2+(.42 if i%2 else -.42))
        if _rh.random()<.6: h.pt('bus' if bus else 'lorry',u,v,math.pi/2+(.42 if i%2 else -.42))
    mv=hi-D_*.17;hw_=W_*.34;h.ar('pkwalk',h.P((-hx+4,mv-6.5),(hx-4,mv-6.5),(hx-4,mv-3.2),(hw_/2+5,mv-3.2),(hw_/2+5,hi-3),(-hw_/2-5,hi-3),(-hw_/2-5,mv-3.2),(-hx+4,mv-3.2)),1.85)
    c,rf=RS_[(i*3+1)%10];h.b(0,mv+2.5,hw_,11,rf,c,'public',name,theme[0]);h.b(hw_/2+8 if i%2 else -hw_/2-8,mv+1.6,8,7,'gable','#8a7a5a','cabin',None,'司机休息的小屋，六张床，闹钟由掌柜负责')
    h.b(-hw_/2-8 if i%2 else hw_/2+8,mv+1.6,9,6.5,'hip','#7d9a95','public',None,'厕所和洗脸的地方，有给小孩和翅膀大的人用的隔间')
    for q in(-1,1): h.ar('pkisle',h.box(tu-fx*.5+q*((n-1)*2.8+5.4),lo+td/2+2.6,2.4,11,0.).buffer(-.9).buffer(.9),1.8);h.pt(theme[1],tu-fx*.5+q*((n-1)*2.8+5.4),lo+td/2+1,0,.5);h.pt('arrow',tu+q*(tw/2-9),lo+5.2,0)
    h.pt('arrow',tu,lo+td-2.6,math.pi);h.ar('pkwalk',h.box(tu,lo+td+2.4,3,3.4),1.85);h.pt('zebra',tu,lo+td-3.4,0,.4)
    if fuel: u=tu+tw/2-9.5;v=lo+td/2+2;h.b(u,v,9,12,'flat','#f0ece0','canopy',None,'加油和充电的棚');[h.pt('pump',u,v-3+q*6) for q in(0,1)];h.pt('fuelsign',tu+tw/2-2,lo+1.8)
    gu=-sd*(hx-9);[h.pt('table',gu+q*sd*4.6,hi-5-(q%2)*3) for q in range(3)];[h.pt(theme[1],-hx+5+q*(W_-10)/6,hi-2.6-(q%2)*2,0,.75) for q in range(7)];h.pt('telescope',gu,hi-2.2);h.pt('vending',hw_/2+2.5,mv-2.6);h.pt('vending',hw_/2+4,mv-2.6);[h.pt('bench',q*6-9,mv-5) for q in range(4)];h.pt('board',-hw_/2-2,mv-4.4)
    [h.pt('lamp',-hx+6+q*(W_-12)/4,mv-7.4) for q in range(5)];_taken.append(base)
    W['pois'].append(dict(i='cup' if any(p['i']=='cup' for p in W['pois']) else 'shop',n=name,x=h.x,y=h.y,d=note,lv=1,set=1));RESTS.append(dict(名=name,路=road,x=round(h.x),y=round(h.y),巴士和货车位=n,加油=bool(fuel),说明=note,巴士停几分钟=12));NT['rest stop']+=1
for i,(road,fr,name,note,fuel,tree,food) in enumerate((('环林公路',.45,'林中休息站','公路最长的一段，前后五公里都没有人家。热汤二十四小时都有，掌柜说是给迷路的人留的。',1,'pine','吃饭的大厅，菜单只有四样，全部是汤'),('雪口公路',.5,'风雪休息站','墙有一米厚。大雪封路的时候，司机们在这里打牌等天亮。',1,'pine','吃饭的大厅，炉子在正中间'),('西湾公路',.48,'望海休息站','平台朝西，傍晚的时候整个停车场的人都站着不走。',0,'round','吃饭的大厅，窗户朝海'),('南半岛公路',.42,'榄树休息站','院子里的老榄树比公路还老，路是绕着它修的。',1,'olive','吃饭的大厅，卖榄和烤饼'),('东岬公路',.5,'海风休息站','过了这里就是大桥，很多人在这里给家里打一通电话。',0,'round','吃饭的大厅，卖炸鱼'),('云端公路',.42,'半云休息站','有时候云比停车场还低。上山的车在这里等刹车凉下来。',0,'pine','吃饭的大厅，窗外常常是一片白'),('峡湾公路',.5,'紫潮休息站','夏天对面整片山坡是紫色的，所以相机电池卖得最好。',0,'birch','吃饭的大厅，卖蓝莓派'),('眠风环路',.62,'枫影休息站','环岛巴士在这里停十二分钟，刚好够吃一碗荞麦面。',1,'redmaple','吃面的大厅，汤一直滚着'))):
    L_=[r for r in RD if r['c']=='hw' and r['n']==road];r=max(L_,key=lambda r:r['l'].length);p=r['l'].interpolate(fr,normalized=True);W_,D_=(104,58) if i%3==0 else (92,54) if i%3==1 else (98,62);f=None
    for q_,ms in((1,6),(1,9),(.85,11),(.8,15)):
        f=find(p.x,p.y,W_*q_,D_*q_,r['l'].length*.3,('hw',),maxs=ms)
        if f and f[4]['n']==road: W_*=q_;D_*=q_;break
    if not f: print('no room for a rest stop on',road);continue
    rest(name,Hub(f[1],f[2],f[3],W_,D_,f[4]),i,W_,D_,note,road,fuel,(food,tree));print('rest stop',name,round(f[1]),round(f[2]),'slope',round(f[0]))
json.dump(dict(巴士总站=HUBS,长途休息站=RESTS,没有公路的地方=[dict(地方='云端城市',用什么='山脚的缆车站，下了巴士走一条有顶的走道上缆车'),dict(地方='精灵森林',用什么='森林口下车，之后只能走路'),dict(地方='小岛',用什么='渡轮码头')],规则=['长途巴士每开大约四十分钟就在休息站停 12 分钟','巴士位和货车位直进直出，不用倒车','两个方向的车都从同一个院子进出','总站的巴士只往前走，乘客不用穿过正在倒车的巴士']),open('/tmp/h/hubs.json','w'),ensure_ascii=False,indent=1)
