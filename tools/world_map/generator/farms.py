# farmland by farm: every village tends the good ground nearest to it, every farm has its yard, its lane and its own fields (exec'd in fields.py)
from skimage.graph import MCP_Geometric as _MG
fr=rng_(2024);_G=12;_gH=H[::2,::2];_gN,_gM=_gH.shape;_gS=ndi.uniform_filter(SLOPE,5)[::2,::2]
def _gr(gs,w=1):
    im=Image.new('L',(_gM,_gN),0);d=ImageDraw.Draw(im)
    for g in gs:
        for u in getattr(g,'geoms',[g]):
            if u.geom_type=='Polygon' and not u.is_empty: d.polygon([(x/_G,y/_G) for x,y in u.exterior.coords],fill=1,outline=1)
            elif u.geom_type=='LineString': d.line([(x/_G,y/_G) for x,y in u.coords],fill=1,width=w)
    return np.asarray(im)>0
from PIL import ImageDraw
_bad=_gr([g for g in _ob]);_wat=_gr([WATER]);_wl9=_gr([l['l'] for l in lines if l['k'] in('brook','stream')],1);_rl9=_gr([r['l'] for r in rails],2);_zn9=_gr([Polygon([(z[1]*9+z[3]*9*1.02*math.cos(t),z[2]*9+z[4]*9*1.02*math.sin(t)) for t in np.linspace(0,6.28,40)]) for z in ZN9 if z[0] in('marsh','heath','maple','birch','bamboo','wood')])
_ok9=(Z['sd'][::2,::2][:_gN,:_gM]<-55)&(Z['des'][::2,::2][:_gN,:_gM]<.25)&(Z['elf'][::2,::2][:_gN,:_gM]<.3)&(_gH<330)&(_gS<.21)&~_bad&~_wat;_ok9&=~_gr([p.hull.buffer(40) for p in PL.values()]+[_TW.buffer(30)]);_taken=np.zeros_like(_ok9)
NAME9=dict(wheat=('小麦','已经熟了，再过几天就收。'),green=('苜蓿','收完麦子的地轮着种，割下来喂牛，也养地。'),veg=('蔬菜','白菜、萝卜和豆子，隔天早上送去早市。'),flower=('薰衣草','七月收，晒干做香包，也送去小叶镇的花店。'),fallow=('休耕地','歇一年，明年再种。'),bean=('大豆','秋天收，做豆腐和味噌。'))
SPEC=[('麦丘',hc['麦丘'],88,'wheat',('wheat','wheat','wheat','green')),('南麦村',hc['南麦村'],74,'wheat',('wheat','wheat','wheat','wheat')),('东岔口',hc['东岔口'],44,'veg',('veg','veg','green','fallow')),('落羽村',hc['落羽村'],26,'orch',('orch','orch','orch','green')),('桥头村',hc['桥头村'],26,'orch',('orch','orch','green','veg')),('西湾村',hc['西湾村'],20,'veg',('veg','veg','green','veg')),('小叶镇',(985*9,872*9),16,'veg',('veg','veg','flower2','green')),('渡口村',hc['渡口村'],10,'veg',('veg','veg','green','veg')),
 ('枫林城',(25420,6900),46,'veg',('veg','veg','green','veg')),('枫脚村',hc['枫脚村'],26,'orch',('orch','orch','veg','orch')),('星川',(26250,10060),34,'veg',('veg','flower2','veg','veg')),('灯河港',(23500,13560),34,'orch',('orch','orch','orch','green')),('白鹤城',(26150,12420),40,'wheat',('wheat','fallow','wheat','veg')),('鹿鸣原',(26900,8950),14,'veg',('veg','veg','green','veg')),('雾泉乡',(23500,7050),12,'veg',('veg','green','veg','veg')),('麦笛村',hc['麦笛村'],46,'wheat',('wheat','wheat','green','wheat')),('杉下村',hc['杉下村'],24,'orch',('orch','veg','green','orch')),('竹里村',hc['竹里村'],18,'veg',('veg','veg','green','orch')),('东角村',hc['东角村'],22,'orch',('orch','orch','veg','orch')),('染井村',hc['染井村'],14,'veg',('veg','flower2','veg','green')),('长桥镇',(21700,7750),30,'orch',('orch','veg','orch','green')),('风渡村',hc['风渡村'],16,'veg',('veg','green','veg','veg')),('雪笠村',(22250,6420),12,'veg',('veg','green','veg','veg')),
 ('风草村',hc['风草村'],40,'wheat',('green','wheat','green','fallow')),('青榄村',hc['青榄村'],70,'orch',('orch','orch','orch','green')),('长滩村',(14250,10900),44,'veg',('veg','bean','veg','green')),('鹭湾村',hc['鹭湾村'],40,'veg',('veg','green','veg','orch')),('南灯村',hc['南灯村'],40,'wheat',('wheat','green','orch','fallow')),('半岛中部',(15300,11300),60,'wheat',('wheat','wheat','flower','green'))]
NAME9['flower2']=('切花','向日葵和洋桔梗，剪下来送到小叶镇的花店。');FARM9=[];_F9=0
YARD=[lambda S,C:(S.ar('yard',[(-19,-13),(17,-15),(19,9),(8,14),(-18,12)]),S.b(-10,-7,12,8,0,'gable',C[0],'house',C[4]),S.b(9,2,10,17,0,'gable',C[1],'barn','谷仓'),S.b(-9,8,14,5.5,0,'gable',C[2],'shed','农具棚')),
 lambda S,C:(S.ar('yard',[(-17,-14),(14,-13),(16,12),(-15,14)]),S.b(-3,-8,17,7.5,0,'gable',C[0],'house',C[4],wing=((-6,7,6,8,'gable',C[0]),)),S.b(9,8,13,8,0,'gable',C[1],'barn','牛棚和草料'),S.b(-19,3,6.4,6.4,0,'dome','#c3ccd1','silo','粮仓')),
 lambda S,C:(S.ar('yard',[(-22,-9),(20,-11),(22,6),(4,11),(-21,9)]),S.b(-14,0,9,12,0,'hip',C[0],'house',C[4]),S.b(5,-3,20,8,0,'gable',C[1],'barn','谷仓'),S.b(14,7,8,5,0,'flat',C[2],'shed','工具间')),
 lambda S,C:(S.ar('yard',ell(0,0,20,15,14,0,.07,3)),S.b(-8,-8,13,8,.12,'thatch',C[3],'house',C[4]),S.b(10,-4,8,12,-.1,'gable',C[1],'barn','羊圈和草料'),S.b(-4,9,16,6,.04,'gable',C[2],'barn','晒场旁的大棚')),
 lambda S,C:(S.ar('yard',[(-18,-16),(18,-14),(17,14),(-18,13)]),S.b(-11,0,8,20,0,'gable',C[0],'house',C[4]),S.b(4,-9,18,7,0,'gable',C[1],'barn','谷仓'),S.b(9,8,12,8,0,'gable',C[2],'barn','拖车和犁停在这里'))]
def _areas_of(g,l): return [u for u in _polys(g) if u.area>l]
def _split(P,a,fr_):
    """cut polygon P across direction a into pieces with the given shares"""
    R=affinity.rotate(P,-math.degrees(a),origin=(0,0));x0,y0,x1,y1=R.bounds;A=R.area;o=[];lo=y0;tot=0
    for f in fr_[:-1]:
        tot+=f;a_,b_=y0,y1
        for _ in range(18):
            m=(a_+b_)/2
            if R.intersection(box(x0,y0,x1,m)).area<tot*A: a_=m
            else: b_=m
        o.append(R.intersection(box(x0,lo,x1,a_)));lo=a_
    o.append(R.intersection(box(x0,lo,x1,y1)));return [affinity.rotate(u,math.degrees(a),origin=(0,0)) for u in o]
def _terrc(g,a,k,t):                          # steps that follow the slope, one crop on all of them
    x0,y0,x1,y1=[int(v) for v in g.bounds];S=5;X,Y=np.meshgrid(np.arange(x0-15,x1+20,S),np.arange(y0-15,y1+20,S));h=ndi.map_coordinates(_Hs9,[Y/6-.5,X/6-.5],order=1);gd=float(np.mean(np.hypot(*np.gradient(h,S))));dz=max(1.2,19*gd);i=0;n=0
    for z in np.arange(math.floor(h.min()/dz)*dz,h.max()+dz,dz):
        f=np.pad(np.minimum(h-z,z+dz-h),1,constant_values=-9);i+=1
        for q in _ms.find_contours(f,0):
            if len(q)<7: continue
            for u in _areas_of(Polygon([(x0-15+(c-1)*S,y0-15+(r-1)*S) for r,c in q]).buffer(0).buffer(-1.2).intersection(g).buffer(-2.5).buffer(2.5),260): area(k[i%len(k)],u.simplify(.4),a=a,fd=1,t=t[0],d=t[1]);n+=1
    return n
_Hs9=ndi.gaussian_filter(H,7);_yb=[]
for vi,(vn,c0,ha,kind,mix) in enumerate(SPEC):
    i0,j0=int(c0[0]/_G),int(c0[1]/_G);y0,y1,x0,x1=max(0,j0-190),min(_gN,j0+190),max(0,i0-190),min(_gM,i0+190);W9=(slice(y0,y1),slice(x0,x1));ok=_ok9[W9]&~_taken[W9]
    if kind!='orch': ok&=~_zn9[W9]
    cst=np.where(ok,1+_gS[W9]*14,np.where(_wat[W9],40,2.2))+_wl9[W9]*5+_rl9[W9]*7+fbm(ok.shape,9,3,40+vi).clip(-.5,1)*.8+.3;cum,_=_MG(np.maximum(.25,cst)).find_costs([(j0-y0,i0-x0)]);v=np.where(ok,cum,1e9);need=int(ha*1e4/_G**2);th=np.sort(v.ravel())[min(need,(v<1e8).sum()-1)];m=v<=th
    m=ndi.binary_opening(ndi.binary_closing(m,iterations=2)&ok,iterations=3);lb,n_=ndi.label(m);sz=ndi.sum(m,lb,range(1,n_+1));m=np.isin(lb,[i+1 for i in range(n_) if sz[i]*_G**2>14000]);_taken[W9]|=m
    f=np.pad(ndi.gaussian_filter(m.astype(float),1.1),1);R9=[Polygon([((c-1+x0+.5)*_G,(r-1+y0+.5)*_G) for r,c in q]).buffer(0) for q in _ms.find_contours(f,.5) if len(q)>9];R9.sort(key=lambda g:-g.area);REG=Polygon()
    for g in R9: REG=REG.difference(g) if REG.contains(g.representative_point()) else REG.union(g)
    REG=unary_union([REG.buffer(6).buffer(-6)]);cut=unary_union([_ob[i] for i in _ot_.query(REG) if _ob[i].intersects(REG)]+[l['l'].buffer(7) for l in lines if l['k'] in('brook','stream') and l['l'].intersects(REG)]+[r['l'].buffer(11) for r in rails if r['l'].intersects(REG)]);REG=REG.difference(cut).intersection(_LL).buffer(-5).buffer(5)
    ps=np.argwhere(m)[:,::-1]*_G+np.array([x0*_G+6,y0*_G+6])
    if not len(ps): print('no land',vn);continue
    k=max(1,round(REG.area/1e4/(10.5 if ha>30 else 7)));r9=np.random.default_rng(70+vi);C=ps[r9.choice(len(ps),k,replace=False)].astype(float)
    for _ in range(25):
        lab=np.argmin(((ps[:,None]-C[None])**2).sum(2),1);C=np.array([ps[lab==i].mean(0) if (lab==i).any() else C[i] for i in range(k)])
    V=voronoi_diagram(MultiPoint([tuple(c) for c in C]),envelope=box(x0*_G-900,y0*_G-900,x1*_G+900,y1*_G+900)) if k>1 else MultiPolygon([box(x0*_G,y0*_G,x1*_G,y1*_G)]);cells=[];ways=[r for r in roads if r['c'] in('hw','rural','lane','street','track') and not r.get('town')];wt=STRtree([r['l'] for r in ways])
    order=sorted(V.geoms,key=lambda q:math.dist(q.representative_point().coords[0],c0));nfarm=0
    for fi,cell in enumerate(order):
        L9=REG.intersection(cell.buffer(-1.6)).buffer(-3).buffer(3)
        if L9.area<12000: continue
        i=wt.query_nearest(L9)[0];rl=ways[i];ct=L9.centroid;best=None
        for _ in range(420):                  # the yard: level ground inside the farm, close to a road
            u=max(_polys(L9),key=lambda g:g.area);bx=u.bounds;q=(fr.uniform(bx[0],bx[2]),fr.uniform(bx[1],bx[3]));g=Point(q)
            if not u.contains(g) or slp(*q)>.2: continue
            i=wt.query_nearest(g)[0];d=ways[i]['l'].distance(g)
            if d<32: continue
            sc=d+slp(*q)*300+math.dist(q,c0)*.02
            if (best is None or sc<best[0]) and not OCC.hit(g.buffer(24)) and not WP.intersects(g.buffer(26)): best=(sc,q,i)
        if best is None: continue
        _,q,i=best;rl=ways[i]['l'];s=rl.project(Point(q));p=rl.interpolate(s);w=rl.interpolate(min(rl.length,s+4)) if s<rl.length-4 else rl.interpolate(s-4);th=math.atan2(w.y-p.y,w.x-p.x)
        if (p.x-q[0])*-math.sin(th)+(p.y-q[1])*math.cos(th)>0: th+=math.pi      # front (-v) towards the road
        S=_Site(*q,th,vn);pl=fr.choice((PALS['red'],PALS['mix']));what=dict(wheat='种麦子的人家',veg='种菜的人家',orch='种果树的人家')[kind];C5=(fr.choice(pl),fr.choice(PALS['wood']+['#b0593f','#9a5a44']),fr.choice(PALS['wood']),'#c9a45c',what);n0=len(blds);YARD[(fi*2+vi)%5](S,C5);yd=Point(q).buffer(29);OCC.add(yd);RES.append(yd)
        for b in blds[n0:]: b['lone']='farm'
        it=dict(wheat=('hay','tiller','cart','hay'),veg=('crate','barrow','basket','cart'),orch=('crate','ladder','basket','cart'))[kind];[pt(n_,*S(fr.uniform(-15,15),fr.choice((-1,1))*fr.uniform(14,17)),fr.uniform(0,3),1) for n_ in it];pt('round',*S(fr.choice((-22,22)),fr.uniform(-10,10)),0,1.7);pt('well' if fi%3==0 else 'dog',*S(fr.uniform(-6,6),1.5),0,1)
        e=S(0,-16);roads.append(dict(c='lane',n=None,l=_winding((p.x,p.y),math.atan2(q[1]-p.y,q[0]-p.x),e,th,fr),w=2.8,isl=2,br=[],tn=[]));ln9=roads[-1]['l']
        L9=L9.difference(yd).difference(ln9.buffer(4.5)).difference(unary_union([Point(q).buffer(12)]))
        gx=_Hs9[int(ct.y/6),min(H.shape[1]-1,int(ct.x/6)+8)]-_Hs9[int(ct.y/6),int(ct.x/6)-8];gy=_Hs9[min(H.shape[0]-1,int(ct.y/6)+8),int(ct.x/6)]-_Hs9[int(ct.y/6)-8,int(ct.x/6)];sl=math.hypot(gx,gy)/96
        ax=math.atan2(gy,gx)+math.pi/2 if sl>.035 else th       # rows run level across a slope, or along the road
        big=max(_polys(L9),key=lambda g:g.area);rr=big.minimum_rotated_rectangle.exterior.coords;sh=list(mix);sh=sh if not(vn=='东岔口' and fi==1) else ['flower','flower','flower','green'];fw=[fr.uniform(.8,1.2) for _ in sh];fw=[v/sum(fw) for v in fw]
        # a farm track up the middle, from the yard to the far fields
        far=max(big.exterior.coords,key=lambda c:math.dist(c,q)*(1+.5*abs(math.cos(math.atan2(c[1]-q[1],c[0]-q[0])-ax-math.pi/2))));bk=S(0,17);tl=LineString(smooth([bk,((bk[0]*.6+big.centroid.x*.4)+fr.uniform(-9,9),(bk[1]*.6+big.centroid.y*.4)+fr.uniform(-9,9)),(big.centroid.x*.5+far[0]*.5,big.centroid.y*.5+far[1]*.5),(big.centroid.x*.02+far[0]*.98,big.centroid.y*.02+far[1]*.98)],8))
        if WATER.intersects(tl) or any(l.intersects(tl) for l in _rl if l.distance(tl)<1) or not LAND.contains(tl): tl=None
        else: roads.append(dict(c='track',n=None,l=tl,w=2.6,isl=2,br=[],tn=[]));L9=L9.difference(tl.buffer(3))
        for sc_,(ck,part) in enumerate(zip(sh,_split(L9,ax,fw))):
            t=NAME9.get(ck) or ({'落羽村':('苹果','十月红，合作社一起收。'),'桥头村':('樱桃','五月底熟，只有十来天。'),'青榄村':('青榄','银绿色的叶子，十月打果榨油。'),'鹭湾村':('梨','八月熟，鹭鸟比人先知道哪一棵甜。'),'南灯村':('无花果','海风里长得慢，也因此特别甜。'),'杉下村':('栗子','十月落地，早上去捡，下午就没了。'),'竹里村':('柚子','冬至那天每家澡盆里都漂着几颗。'),'东角村':('梅子','二月开花，六月腌梅。'),'枫脚村':('柿子','叶子掉光了，果子还挂在树上，做成柿饼挂满屋檐。'),'灯河港':('蜜柑','十一月熟，海风吹得到的坡最甜。')}.get(vn,('苹果','十月红。')) if ck=='orch' else NAME9['veg'])
            kk='flower' if ck=='flower2' else ck
            for u in _areas_of(part.buffer(-2.4).buffer(2),500):
                c_=u.representative_point();su=np.mean([slp(u.centroid.x+a_,u.centroid.y+b_) for a_ in(-30,0,30) for b_ in(-30,0,30)])
                if su>.13 and ck!='orch': FT=_terrc(u,ax,('terr2',) if ck=='wheat' else ('terr1','terr1','terr3'),t);_F9+=FT;continue
                if ck=='orch': area('orch',u.simplify(.5),a=ax,fd=1,t=t[0],d=t[1]);_F9+=1;continue
                wd=dict(wheat=34,green=46,veg=17,flower=20,fallow=50,bean=19)[kk]*fr.uniform(.9,1.15);R=affinity.rotate(u,-math.degrees(ax),origin=(0,0));b_=R.bounds;n=max(1,round((b_[3]-b_[1])/wd))
                for i in range(n):
                    z=R.intersection(box(b_[0],b_[1]+(b_[3]-b_[1])*i/n+.55,b_[2],b_[1]+(b_[3]-b_[1])*(i+1)/n-.55))
                    for v_ in _areas_of(z.buffer(-2).buffer(2),240): area(kk,affinity.rotate(v_,math.degrees(ax),origin=(0,0)).simplify(.4),a=ax,fd=1,t=t[0],d=t[1]);_F9+=1
        for u in _polys(REG.intersection(cell.buffer(-1.6))):
            area('farm',u.simplify(.5));e=u.exterior;d=0                       # hedges with trees on some boundaries
            while d<e.length:
                if math.sin(d/140+fi)>.25: z=e.interpolate(d);pt('hedge' if fr.random()<.86 else 'round',z.x,z.y,0,fr.uniform(.8,1.15)) if not hits_road(z.buffer(1.5)) else 0
                d+=fr.uniform(3,4.2)
        if kind=='veg' and sl<.12 and nfarm%2==0: IRQ.append((S(-24,4),max(big.exterior.coords,key=lambda c:-hz(*c)),vn))
        FARM9.append((vn,q));tr_.append(q);nfarm+=1
    print('farms',vn,nfarm,'ha',round(REG.area/1e4),round(time.time()-t0))
road_index()
